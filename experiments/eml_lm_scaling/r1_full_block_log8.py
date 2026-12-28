"""Offline Track B S3. Integer decoder blocks for Qwen2, Llama and GPT-NeoX."""
import argparse
import json
import math
import time
from functools import lru_cache
from pathlib import Path

import torch

from . import r1_q14_model as q, r1_q14_multi_model as multi
from .qwen_integer import Integer, ONE

ROOT = q.pilot.ROOT
ROM = ROOT / "hardware/qwen_hbm/exp36.hex"
REF = ROOT / "docs/research"
LADDER = ("BF16", "Log8-Q14", "norm", "attention", "mlp", "full", "INT8-full")
CONTROLS = ("wide", "qk2", "guard", "center8")
EXTRA = {"FULL": ("q2", "k2"), "PYTHIA": ("wide-qk2", "center"), "SMOLLM2": ()}
MODES = LADDER + ("res8",) + CONTROLS


FIXES = ("center8", "k2", "center8-k2")


def load(folder, tag):
    from transformers import AutoModelForCausalLM, AutoTokenizer

    prior = json.loads((REF / f"R1_Q14_{tag}.json").read_text())
    plan = prior["plan"]
    if tag == "FULL":
        q.pilot.r1.check(folder)
        model, tok = q.pilot.r1.load(folder, torch.bfloat16)
        layers = [p for p in model.modules() if isinstance(p, torch.nn.Linear)]
        logits = q.deepseek_logits
    else:
        if any(multi.digest(folder / k) != v for k, v in plan["checkpoint"].items()):
            raise ValueError("checkpoint mismatch")
        model = AutoModelForCausalLM.from_pretrained(
            folder, local_files_only=True, dtype=torch.float32, attn_implementation="eager")
        layers = multi.prepare(model, plan["projections"])
        tok = multi.OpeningTokenizer(AutoTokenizer.from_pretrained(folder, local_files_only=True),
                                     plan["bos"])
        logits = multi.causal_logits
    docs, ids = q.pinned_corpus(tok)
    if len(layers) != plan["projections"] or docs != [
            {k: v for k, v in d.items() if k != "scores"} for d in prior["documents"]]:
        raise ValueError("unexpected layout or corpus")
    return model, layers, logits, docs, ids


F = 20
UNIT = 1 << F
ZERO = -100_000_000
EXP = torch.tensor([32768 + ((int(v, 16) >> 15) & 32767) for v in ROM.read_text().split()])
# Offline log Phi(x) ROM for GELU, [-8,8] in steps of 1/512.
CDF = torch.tensor([round(math.log2(math.erfc(-i / (512 * math.sqrt(2))) / 2) * ONE)
                    for i in range(-4096, 4097)])


def fixed(x):
    return x if x.dtype == torch.long else (x.double() * UNIT).round().long()


def shift(x, n):
    """Signed shift right by n with ties away from zero. Negative n shifts left."""
    right = n.clamp(0, 62)
    mag = x.abs() << (-n).clamp_min(0)
    return x.sign() * ((mag + ((1 << right) >> 1)) >> right)


def drain(dot, peak, fraction=F):
    return shift(dot.long() * EXP[(peak >> 9) & 511], 29 - fraction - (peak >> 18))


def exp2(log):
    return shift(EXP[(log >> 9) & 511], 15 - F - (log >> 18))


def log_codes(distance, negative):
    # Round 1 + distance / 2^15 to even, including exact half-bin cases.
    base = 1 + (distance >> 15)
    mag = (base + (((distance & 32767) + 16383 + (base & 1)) >> 15)).clamp(1, 127)
    return (mag + negative * 128).masked_fill(distance > 134 * 32768, 0).byte()


@lru_cache(maxsize=1)
def encoder(threads):
    return Integer(threads)


class Block:
    def __init__(self, dots, mode, cache):
        mode, _, width = mode.partition("@")
        known = FIXES + MODES[2:] + EXTRA["FULL"] + EXTRA["PYTHIA"]
        if mode not in known and mode not in {f"res{i}" for i in range(F)}:
            raise ValueError(mode)
        self.dots, self.mode, self.cache = dots, mode, cache
        self.fmt = "INT8" if mode == "INT8-full" else "Log8"
        self.guarded = mode in ("guard", "center")
        self.full = mode not in ("norm", "attention", "mlp")
        self.bits = int(mode[3:]) if mode.startswith("res") else F
        if width:
            if mode not in FIXES or not 0 <= int(width) <= F:
                raise ValueError(width)
            self.bits = int(width)
        self.bounds = []
        self.encoder = encoder(torch.get_num_threads())
        self.calls = []

    def log(self, x, fraction=F):
        y = self.encoder.encode(x.contiguous()).long()
        return (y + (32 - fraction) * ONE).masked_fill(x == 0, ZERO)

    def codes(self, logs, negative):
        peak = logs.amax(-1, keepdim=True)
        d = peak - logs
        if self.fmt == "INT8":
            mag = (exp2(-d) + 4096) >> 13
            c = torch.where(negative, -mag, mag).clamp(-128, 127).byte()
        else:
            c = log_codes(d, negative)
        return c.masked_fill(logs <= ZERO // 2, 0), peak.clamp_min(-64 * ONE)

    def encode(self, x):
        return self.codes(self.log(x), x < 0)

    def error(self, x, c, peak):
        """Encode a second signed byte relative to its own row peak."""
        mag = c.long() & 127
        y = exp2(peak - (mag - 1) * 32768).masked_fill(mag == 0, 0)
        return self.encode(x - torch.where(c >= 128, -y, y))

    def down_input(self, logs, negative):
        if self.guarded:
            return exp2(logs) * (1 - 2 * negative.long())
        return self.codes(logs, negative)

    def norm(self, layer, x):
        x = fixed(x)
        width = x.size(-1)
        centered = isinstance(layer, torch.nn.LayerNorm)
        if centered:
            x = x - (x.sum(-1, keepdim=True) + width // 2) // width
        # Keep at most 25 magnitude bits before squaring (width <= 1536).
        s = ((self.log(x.abs().amax(-1, keepdim=True), 0) >> 18) - 24).clamp_min(0)
        var = shift(x, s).square().sum(-1, keepdim=True) // width
        eps = layer.eps if centered else layer.variance_epsilon
        var += round(eps * UNIT**2) >> (2 * s)
        rms = (self.log(var, 2 * F) >> 1) + s * ONE
        g = fixed(layer.weight)
        if self.guarded or self.mode in ("wide", "wide-qk2"):
            # Control: carry Q18 logarithms through gamma, round once at the PE.
            logs = self.log(x) + self.log(g) - rms
            neg = (x < 0) ^ (g < 0)
            if not centered:
                return self.down_input(logs, neg)
            y = exp2(logs) * (1 - 2 * neg.long()) + fixed(layer.bias)
            return y if self.guarded else self.encode(y)
        a, pa = self.encode(x)
        b, pb = self.encode(g)
        if self.fmt == "Log8":
            # Add two 7-bit distances in an 8-bit temporary before rebasing.
            dist = (a.long() & 127) + (b.long() & 127) - 2
            logs = (pa + pb - rms - dist * 32768).masked_fill(
                ((a & 127) == 0) | ((b & 127) == 0), ZERO)
            neg = (a ^ b) >= 128
            if not centered:
                return self.codes(logs, neg)
            y = exp2(logs) * (1 - 2 * neg.long())
        else:
            y = drain(a.view(torch.int8).long() * b.view(torch.int8), pa + pb - rms)
        return self.encode(y + fixed(layer.bias) if centered else y)

    def project(self, layer, x):
        self.calls.append(layer)
        if isinstance(x, tuple):
            u, peak = x
            scale = None
        elif self.full:
            u, peak = self.encode(x)
            scale = None
        else:
            u, scale = q.encode(x, self.fmt)
        out = torch.empty((*u.shape[:-1], layer.out_features),
                          dtype=torch.long if self.full else torch.float32)
        flat = u.flatten(0, -2).contiguous()
        if self.guarded:
            du, pu = self.error(x, u, peak)
            du = du.flatten(0, -2).contiguous()
        for start in range(0, layer.out_features, 1024):
            sl = slice(start, start + 1024)
            key = (layer, start, self.fmt)
            if key not in self.cache:
                w, sw = q.encode(layer.weight[sl].float(), self.fmt)
                self.cache[key] = q.pack_weights(w, self.fmt), sw.T, (sw.T.log2()*ONE).round().long()
            w, sw, pw = self.cache[key]
            if self.guarded:
                extra = (layer, start, "guard")
                if extra not in self.cache:
                    original = ((w.codes + 1) & 127) | (w.codes & 128)
                    dw, pd = self.error(fixed(layer.weight[sl]), original, pw.T)
                    self.cache[extra] = q.pack_weights(dw, self.fmt), pd.T
                dw, pd = self.cache[extra]
            z = self.dots(flat, w, self.fmt).view_as(out[..., sl])
            if self.full:
                y = drain(z, peak + pw)
                if self.guarded:
                    y += drain(self.dots(du, w, self.fmt).view_as(z), pu + pw)
                    y += drain(self.dots(flat, dw, self.fmt).view_as(z), peak + pd)
                if layer.bias is not None:
                    y += fixed(layer.bias[sl])
            else:
                sx = scale if scale is not None else exp2(peak).float() / UNIT
                y = z.float().mul_(1/16384).mul_(sx).mul_(sw)
                if layer.bias is not None:
                    y += layer.bias[sl].float()
            out[..., sl] = y
        return out

    def nonlinearity(self, gate, up=None):
        x = fixed(gate)
        if up is None:
            index = ((x + 1024) >> 11).clamp(-4096, 4096)
            return self.down_input(self.log(x) + CDF[index + 4096], x < 0)
        # log sigmoid(x) = min(t,0) - log2(1+2^-abs(t)), t=x log2(e).
        t = (x * 378194 + (UNIT >> 1)) >> F
        sigmoid = t.clamp(-64 * ONE, 0) - self.log(UNIT + exp2(-t.abs()))
        return self.down_input(self.log(x) + self.log(fixed(up)) + sigmoid, (x < 0) ^ (up < 0))

    def batched(self, a, b):
        return torch.stack([self.dots(x.contiguous(), y.contiguous(), self.fmt)
                            for x, y in zip(a.flatten(0, 1), b.flatten(0, 1), strict=True)]
                           ).view(*a.shape[:-1], b.size(-2))

    def softmax(self, scores):
        mask = torch.ones(scores.shape[-2:], dtype=torch.bool).triu(1)
        maximum = scores.masked_fill(mask, -(1 << 62)).amax(-1, keepdim=True)
        t = (((scores - maximum) * 378194 + (UNIT >> 1)) >> F).masked_fill(mask, ZERO)
        return t - self.log(exp2(t).sum(-1, keepdim=True))

    def attention(self, query, key, value):
        if self.mode in ("center", "center8", "center8-k2"):
            # A causal common offset cancels in real softmax, before rounding.
            key = key - key[..., :1, :]
        a, pa = self.encode(query)
        b, pb = self.encode(key)
        temp = round(ONE * math.log2(query.size(-1)) / 2)
        scores = drain(self.batched(a, b), pa + pb.transpose(-1, -2) - temp)
        both = self.guarded or self.mode in ("qk2", "wide-qk2")
        if both or self.mode == "q2":
            da, sa = self.error(query, a, pa)
            scores += drain(self.batched(da, b), sa + pb.transpose(-1, -2) - temp)
        if both or self.mode in ("k2", "center8-k2"):
            db, sb = self.error(key, b, pb)
            scores += drain(self.batched(a, db), pa + sb.transpose(-1, -2) - temp)
        logp = self.softmax(scores)
        # Absorb per-token V peaks into P. No scale looks ahead in time.
        v, pv = self.encode(value)
        p, pp = self.codes(logp + pv.transpose(-1, -2), torch.zeros_like(logp, dtype=torch.bool))
        result = drain(self.batched(p, v.transpose(-1, -2)), pp)
        if self.guarded:
            dv, sv = self.error(value, v, pv)
            pv_logs = logp + pv.transpose(-1, -2)
            dp, sp = self.error(exp2(pv_logs), p, pp)
            pd, sd = self.codes(logp + sv.transpose(-1, -2), False)
            result += drain(self.batched(dp, v.transpose(-1, -2)), sp)
            result += drain(self.batched(pd, dv.transpose(-1, -2)), sd)
        return result

    def residual(self, x):
        if not self.full:
            return x
        n = F - self.bits
        register = (x + ((1 << n) >> 1)) >> n if n else x
        self.bounds.append(torch.aminmax(register))
        return register << n if n else register

    def forward(self, model, ids):
        neo = model.config.model_type == "gpt_neox"
        body = model.gpt_neox if neo else model.model
        x = model.get_input_embeddings()(ids).float()
        cos, sin = body.rotary_emb(x, torch.arange(x.size(1))[None])
        cos, sin = cos[:, None], sin[:, None]
        if self.mode != "norm":
            cos, sin = fixed(cos), fixed(sin)
        if self.full:
            x = self.residual(fixed(x))

        def rotate(z):
            if self.mode != "norm":
                z = fixed(z)
            r = z[..., :cos.size(-1)]
            lo, hi = r.chunk(2, -1)
            y = r * cos + torch.cat((-hi, lo), -1) * sin
            if self.mode != "norm":
                y = (y + (UNIT >> 1)) >> F
            return torch.cat((y, z[..., cos.size(-1):]), -1)

        d = model.config.hidden_size // model.config.num_attention_heads
        for layer in body.layers:
            norm = self.norm(layer.input_layernorm, x)
            if neo:
                att = layer.attention
                fused = self.project(att.query_key_value, norm)
                a, b, v = fused.view(*x.shape[:2], -1, 3*d).transpose(1, 2).chunk(3, -1)
            else:
                att = layer.self_attn
                a, b, v = [self.project(p, norm).view(*x.shape[:2], -1, d).transpose(1, 2)
                           for p in (att.q_proj, att.k_proj, att.v_proj)]
            groups = a.size(1) // b.size(1)
            a = rotate(a)
            b = rotate(b).repeat_interleave(groups, 1)
            v = v.repeat_interleave(groups, 1)
            if self.mode == "norm":
                score = (a @ b.transpose(-1, -2)) * att.scaling
                mask = torch.ones(score.shape[-2:], dtype=torch.bool).triu(1)
                context = score.masked_fill(mask, -torch.inf).softmax(-1) @ v
            else:
                context = self.attention(a, b, fixed(v))
                if not self.full:
                    context = context.float() / UNIT
            context = context.transpose(1, 2).reshape_as(x)
            delta = self.project(att.dense if neo else att.o_proj, context)
            if not neo:
                x = self.residual(x + delta)
            u = self.norm(layer.post_attention_layernorm, x)
            mlp = layer.mlp
            gate = self.project(mlp.dense_h_to_4h if neo else mlp.gate_proj, u)
            up = None if neo else self.project(mlp.up_proj, u)
            if self.mode in ("norm", "attention"):
                h = torch.nn.functional.gelu(gate) if neo else torch.nn.functional.silu(gate) * up
            else:
                h = self.nonlinearity(gate, up)
            down = self.project(mlp.dense_4h_to_h if neo else mlp.down_proj, h)
            x = self.residual(x + delta + down if neo else x + down)
        final = self.norm(body.final_layer_norm if neo else body.norm, x)
        logits = self.project(model.get_output_embeddings(), final)
        return logits.float() / UNIT if self.full else logits


def evaluate(model, layers, ids, mode, dots, cache, gold):
    block = Block(dots, mode, cache)
    logits = block.forward(model, ids[:, :-1])
    if len(block.calls) != len(layers) or set(block.calls) != set(layers):
        raise ValueError("incomplete coverage")
    rows = []
    bounds = None
    if block.bounds:
        bounds = [min(int(lo) for lo, _ in block.bounds), max(int(hi) for _, hi in block.bounds)]
    for output, target, baseline in zip(logits, ids[:, 1:], gold, strict=True):
        score, pred = q.study.measure(output, target, torch.tensor(baseline))
        rows.append(dict(**score, pred=pred.tolist(), batch_bounds=bounds))
    return rows


def summarize(docs, modes):
    """Shared whole-document draws. Agreement and accuracy use fractions."""
    import numpy as np

    rng = np.random.default_rng(q.study.SEED)
    strata = []
    for domain in ("wiki", "python"):
        pool = [i for i, d in enumerate(docs) if d["domain"] == domain]
        if pool:
            strata.append(rng.choice(pool, (q.study.DRAWS, len(pool))))
    idx = np.concatenate(strata, axis=1)
    scores, samples = {}, {}
    for mode in modes:
        rows = [d["scores"][mode] for d in docs]
        values = np.array([[r[k] for k in ("loss", "agree", "correct")] for r in rows])
        counts = np.array([d["tokens"] for d in docs])
        point = values.sum(0) / counts.sum()
        draws = values[idx].sum(1) / counts[idx].sum(1)[:, None]
        keys = ("nll", "agreement", "accuracy", "ppl")
        point = np.append(point, np.exp(point[0]))
        draws = np.column_stack((draws, np.exp(draws[:, 0])))
        samples[mode] = draws
        row = scores[mode] = dict(zip(keys, point.tolist()))
        row["ci95"] = dict(zip(keys, np.quantile(draws, [.025, .975], axis=0).T.tolist()))
        ref = {"norm": "Log8-Q14", "attention": "norm", "mlp": "attention",
               "full": "mlp", "INT8-full": "full", "center": "guard",
               "wide-qk2": "qk2"}.get(mode, "full")
        bases = ("BF16", ref, "qk2") if mode in ("q2", "k2") else ("BF16", ref)
        if "center8-k2" in modes:
            bases += ("Log8-Q14", *FIXES)
        for base in dict.fromkeys(bases):
            if base not in samples or mode == base:
                continue
            ci = np.quantile(draws - samples[base], [.025, .975], axis=0).T
            row["minus_" + base] = {
                k: dict(delta=row[k] - scores[base][k], ci95=c.tolist()) for k, c in zip(keys, ci)}
    return scores


def plan(tag, indices):
    import transformers

    prior = json.loads((REF / f"R1_Q14_{tag}.json").read_text())
    paths = [Path(__file__), Path(q.__file__), Path(multi.__file__), q.CPP, q.RTL, ROM,
             Path(q.study.__file__), Path(q.pilot.r1.__file__),
             *(ROOT / "experiments/eml_lm_scaling" / f"qwen_integer.{ext}" for ext in ("py", "cc")),
             *(ROOT / "hardware/qwen_fixed" / f"{fn}.hex" for fn in ("exp", "log"))]
    return dict(reference=f"R1_Q14_{tag}.json", checkpoint=prior["plan"]["checkpoint"],
                projections=prior["plan"]["projections"], torch=str(torch.__version__),
                transformers=transformers.__version__, threads=torch.get_num_threads(),
                sources={p.name: multi.digest(p) for p in paths}, indices=indices,
                batch_size=4, wiki_revision=q.study.REV, code_revision=q.study.COMMIT,
                seed=q.study.SEED, draws=q.study.DRAWS,
                reference_sha256=multi.digest(REF / f"R1_Q14_{tag}.json"))


def evidence(tag, indices, runs):
    prior = json.loads((REF / f"R1_Q14_{tag}.json").read_text())
    docs = [prior["documents"][i] for i in indices]
    for i, doc in enumerate(docs):
        doc["scores"] = {}
        for mode, rows in runs.items():
            if len(rows) != len(indices):
                raise ValueError("incomplete mode")
            r = rows[i]
            if len(r["pred"]) != doc["tokens"] or r["agree"] != sum(
                    a == b for a, b in zip(r["pred"], runs["BF16"][i]["pred"], strict=True)):
                raise ValueError("invalid scores")
            doc["scores"][mode] = {k: r[k] for k in ("loss", "agree", "correct")}
    result = plan(tag, indices)
    result.update(documents=docs, summary=summarize(docs, runs))
    result["domains"] = {d: summarize([r for r in docs if r["domain"] == d], runs)
                         for d in ("wiki", "python")}
    return result


def resume(path, expected):
    if not path.exists():
        return {}
    state = json.loads(path.read_text())
    if state["plan"] != expected:
        raise ValueError("progress plan mismatch")
    return state["runs"]


def register_range(rows):
    lo = min(r["batch_bounds"][0] for r in rows)
    hi = max(r["batch_bounds"][1] for r in rows)
    return dict(minimum=lo, maximum=hi, signed_bits=1 + max(~lo, hi, 0).bit_length())


@torch.inference_mode()
def run(folder, tag, output, pairs, residual, validation=False):
    q.ready()
    model, layers, logits, _, ids = load(folder, tag)
    indices = list(range(64)) if not pairs else list(range(pairs)) + list(range(48, 48+pairs))
    widths = sorted(set(residual))
    modes = (LADDER[:2] + FIXES + ("INT8-full",) if validation else
             LADDER + tuple(f"res{b}" for b in widths if b < F) + CONTROLS + EXTRA[tag])
    progress = output.with_name(output.name + ".progress.json")
    expected = dict(plan(tag, indices), modes=list(modes), widths=widths)
    runs = resume(progress, expected)
    dots, cache, baseline_cache = q.kernel(), {}, {}

    def stage(names):
        for start in range(0, len(indices), 4):
            batch = ids[indices[start:start+4]]
            end = start + len(batch)
            for mode in names:
                saved = runs.setdefault(mode, [])
                if len(saved) >= end:
                    continue
                if len(saved) != start:
                    raise ValueError("partial batch")
                before = time.monotonic()
                gold = None if mode == "BF16" else [r["pred"] for r in runs["BF16"][start:end]]
                if mode in MODES[:2]:
                    rows = q.evaluate(model, layers, batch, mode, dots, gold, baseline_cache, logits)
                else:
                    rows = evaluate(model, layers, batch, mode, dots, cache, gold)
                saved.extend(rows)
                q.study.save(progress, dict(plan=expected, runs=runs))
                print(tag, end, mode, time.monotonic()-before, flush=True)

    stage(modes)
    if validation:
        winner = min(FIXES, key=lambda m: sum(r["loss"] for r in runs[m]))
        baseline_cache.clear()
        for key in list(cache):
            if key[-1] == "INT8":
                del cache[key]
        stage([f"{winner}@{b}" for b in widths if b != F])
    result = evidence(tag, indices, runs)
    if validation:
        result.update(winner=winner, registers={m: register_range(rows) for m, rows in runs.items()
                                               if m not in MODES[:2]})
    q.study.save(output, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("tag", choices=("FULL", "SMOLLM2", "PYTHIA"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--pairs", type=int, choices=range(17), default=2, help="0 for all 64")
    parser.add_argument("--residual", type=int, nargs="*", choices=range(F+1))
    parser.add_argument("--validation", action="store_true", help="compare fixes and sweep winner")
    args = parser.parse_args()
    if args.residual is None:
        args.residual = [8, 10, 12, 14, 16, 20] if args.validation else [8]
    run(**vars(args))
