"""Selective per-(layer, KV head) second key byte and its exact R2 energy.

``SelectiveBlock`` is the unchanged ``center8-k2`` full block. The only change:
for (layer, KV head) pairs outside the selection, the second key byte (the
re-encoded centering residual) is zero codes. A zero code contributes an exact
zero to the PE dot, so the extra QK pass adds nothing for those heads. With every
head selected the logits equal ``center8-k2`` and with none they equal
``center8``, bit for bit (tested).

Scoring runs on the calibration split only. Each pair is scored by the post-RoPE
centered key residual that the first Log8 byte leaves (relative energy, the
pre-registered ranking metric) and, for reference, by the RMS of the exact
score correction q . r / sqrt(d) that k2 approximates.

Energy uses ``hardware/r2_tile/system_energy.py`` unchanged. In that model every
term that depends on the second key byte is linear in ``passes`` per (layer, KV
head): QK matrices, K payload and scales, attention reads, drains and key
encodes. A fraction f of selected pairs is therefore exactly passes = 1 + f, and
the energy is the affine interpolation between the ``center8`` and
``center8+k2`` estimates whenever both endpoints sit on the same side of the
compute/bandwidth ``max`` (checked; the tests also re-evaluate the model at
fractional passes directly). The modeled workload is the R2 DeepSeek-R1-
Distill-Qwen-1.5B decode step (28 layers x 2 KV heads = 56 pairs); a fraction
selected on a 7B/8B model is transferred as a fraction.
"""
import argparse
import json
import math
from pathlib import Path

import torch

from experiments.eml_lm_scaling import r1_full_block_log8 as s
from hardware.r2_tile import system_energy as se

FRACTIONS = (0.0, 0.125, 0.25, 0.5, 1.0)
METRIC = "key_rel_residual"
R2_PAIRS = 28 * 2


class SelectiveBlock(s.Block):
    def __init__(self, dots, mode, cache, heads=None, recorder=None):
        if mode.partition("@")[0] != "center8-k2":
            raise ValueError("selective k2 wraps center8-k2[@bits]")
        super().__init__(dots, mode, cache)
        self.heads = None if heads is None else {int(k): set(v) for k, v in heads.items()}
        self.recorder = recorder

    def forward(self, model, ids):
        cfg = model.config
        self.layer = -1
        self.groups = cfg.num_attention_heads // getattr(cfg, "num_key_value_heads",
                                                        cfg.num_attention_heads)
        return super().forward(model, ids)

    def attention(self, query, key, value):
        self.layer += 1
        self.query = query
        return super().attention(query, key, value)

    def error(self, x, c, peak):
        codes, p = super().error(x, c, peak)
        if self.recorder is not None:
            self.recorder(self.layer, self.query, x, c, peak, self.groups)
        if self.heads is not None:
            keep = torch.zeros(codes.size(1), dtype=torch.bool, device=codes.device)
            for h in self.heads.get(self.layer, ()):
                keep[h * self.groups:(h + 1) * self.groups] = True
            codes = codes.masked_fill(~keep[:, None, None], 0)
        return codes, p


class Recorder:
    """Accumulates per-(layer, KV head) residual statistics over calibration batches."""

    def __init__(self):
        self.sums = {}

    def __call__(self, layer, query, key, codes, peak, groups):
        mag = codes.long() & 127
        y = s.exp2(peak - (mag - 1) * 32768).masked_fill(mag == 0, 0)
        r = (key - torch.where(codes >= 128, -y, y)).double() / s.UNIT
        k = key.double() / s.UNIT
        qf = query.double() / s.UNIT
        d = key.size(-1)
        t = key.size(-2)
        causal = torch.ones(t, t, dtype=torch.bool, device=key.device).tril()
        causal[:, 0] = False  # the reference key is exactly zero after centering
        corr = (qf @ r.transpose(-1, -2)) / math.sqrt(d)
        for kv in range(key.size(1) // groups):
            heads = slice(kv * groups, (kv + 1) * groups)
            row = self.sums.setdefault((layer, kv), [0.0, 0.0, 0.0, 0])
            # Keys repeat across the group; count each stored key once.
            row[0] += r[:, kv * groups].square().sum().item()
            row[1] += k[:, kv * groups].square().sum().item()
            row[2] += corr[:, heads][..., causal].square().sum().item()
            row[3] += int(causal.sum()) * corr.size(0) * groups

    def stats(self):
        out = []
        for (layer, kv), (res, energy, sq, n) in sorted(self.sums.items()):
            out.append(dict(layer=layer, kv_head=kv, key_residual_energy=res,
                            key_rel_residual=res / energy if energy else 0.0,
                            score_correction_rms=math.sqrt(sq / n) if n else 0.0))
        return out


def select(stats, fraction, metric=METRIC):
    """Top round-half-up(fraction x pairs) by metric, ties by (layer, head)."""
    n = math.floor(fraction * len(stats) + 0.5)
    ranked = sorted(stats, key=lambda r: (-r[metric], r["layer"], r["kv_head"]))[:n]
    heads = {}
    for r in ranked:
        heads.setdefault(r["layer"], []).append(r["kv_head"])
    return {k: sorted(v) for k, v in sorted(heads.items())}, n


def rank_agreement(stats, a="key_rel_residual", b="score_correction_rms"):
    """Spearman correlation between the two scores (no ties expected)."""
    def ranks(key):
        order = sorted(range(len(stats)), key=lambda i: stats[i][key])
        out = [0] * len(stats)
        for r, i in enumerate(order):
            out[i] = r
        return torch.tensor(out, dtype=torch.float64)
    x, y = ranks(a), ranks(b)
    x, y = x - x.mean(), y - y.mean()
    return float((x @ y) / (x.norm() * y.norm())) if len(stats) > 1 else 1.0


def selections(stats, fractions=FRACTIONS, metric=METRIC):
    out = {}
    for f in fractions:
        heads, n = select(stats, f, metric)
        out[f"{f:g}"] = dict(fraction=f, pairs=n, total=len(stats), heads=heads)
    return out


# ---------------------------------------------------------------- R2 energy

def _measured():
    return json.loads(se.ARTIFACT.read_text())["v2"]["measured"]


def _bandwidth_bound(result, cfg):
    return sum(result["traffic_bytes"].values()) / cfg.bandwidth_GBs >= 10 * result["elapsed_cycles"]


def r2_energy(fraction, cfg=None, measured=None):
    """Modeled R2 v2 mJ/token with a fraction of (layer, KV head) pairs on k2."""
    if not 0 <= fraction <= 1:
        raise ValueError("fraction")
    cfg = cfg or se.Config()
    measured = measured or _measured()
    lo = se.estimate(measured, "center8", cfg)
    hi = se.estimate(measured, "center8+k2", cfg)
    if _bandwidth_bound(lo, cfg) != _bandwidth_bound(hi, cfg):
        raise ArithmeticError("endpoints straddle the bandwidth bound; interpolation not exact")
    return (lo["pJ_token"] + fraction * (hi["pJ_token"] - lo["pJ_token"])) / 1e9


def energy_report(fractions=FRACTIONS, batches=(1, 4), dram="HBM2", sram="45nm"):
    measured = _measured()
    read, write = se.SRAM[sram]
    out = dict(source="hardware/r2_tile/system_energy.py --v2 (unchanged)", dram=dram,
               sram=sram, context=se.Config().context, workload_pairs=R2_PAIRS, batches={})
    for batch in batches:
        cfg = se.Config(batch=batch, read_pj_bit=read, write_pj_bit=write, dram_pj_bit=se.DRAM[dram])
        ref = {m: se.estimate(measured, m, cfg)["pJ_token"] / 1e9 for m in ("int8", "bf16")}
        lo, hi = r2_energy(0, cfg, measured), r2_energy(1, cfg, measured)
        crossover = {m: (ref[m] - lo) / (hi - lo) for m in ref}
        both = min(crossover.values())
        rows = []
        for f in fractions:
            e = r2_energy(f, cfg, measured)
            rows.append(dict(k2_fraction=f, mJ_token=e, vs_int8_pct=100 * (e / ref["int8"] - 1),
                             vs_bf16_pct=100 * (e / ref["bf16"] - 1),
                             beats_int8=e < ref["int8"], beats_bf16=e < ref["bf16"]))
        out["batches"][str(batch)] = dict(
            int8_mJ=ref["int8"], bf16_mJ=ref["bf16"], center8_mJ=lo, center8_k2_mJ=hi,
            crossover_int8=crossover["int8"], crossover_bf16=crossover["bf16"],
            beats_both_below=both, max_pairs_beating_both=math.ceil(both * R2_PAIRS) - 1
            if both < 1 else R2_PAIRS, rows=rows)
    return out


def energy_markdown(report):
    lines = []
    for batch, b in report["batches"].items():
        if b["beats_both_below"] >= 1:
            verdict = (f"Log8 beats both at every k2 fraction (the INT8 line would cross at "
                       f"{b['crossover_int8']:.6f}, BF16 at {b['crossover_bf16']:.6f}).")
        else:
            verdict = (f"Log8 beats INT8 while the k2 fraction is below **{b['crossover_int8']:.6f}** "
                       f"and BF16 below {b['crossover_bf16']:.6f}, so it beats both below "
                       f"{b['beats_both_below']:.6f} (at most {b['max_pairs_beating_both']} of "
                       f"{report['workload_pairs']} R2 pairs).")
        lines += [f"**B={batch}, {report['dram']}, {report['sram']} SRAM.** INT8 {b['int8_mJ']:.4f}, "
                  f"BF16-input {b['bf16_mJ']:.4f} mJ/token. " + verdict, "",
                  "| k2 fraction | mJ/token | vs INT8 | vs BF16 | beats both |",
                  "|---:|---:|---:|---:|---|"]
        for r in b["rows"]:
            lines.append(f"| {r['k2_fraction']:.3f} | {r['mJ_token']:.4f} | {r['vs_int8_pct']:+.2f}% | "
                         f"{r['vs_bf16_pct']:+.2f}% | {'yes' if r['beats_int8'] and r['beats_bf16'] else 'no'} |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("energy", help="print the fractional-k2 R2 energy table")
    e.add_argument("--json", type=Path)
    c = sub.add_parser("calibrate", help="score heads on the calibration split (see eval_7b)")
    c.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.cmd == "energy":
        rep = energy_report()
        print(energy_markdown(rep))
        if args.json:
            args.json.write_text(json.dumps(rep, indent=2) + "\n")
    else:
        from . import eval_7b
        eval_7b.main(["--calibrate-only", *args.args])
