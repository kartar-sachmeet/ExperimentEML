"""Both baselines for the rows that passed in families B to D (family A records its own).

    .venv/bin/python experiments/eml_certify_vllm/pass_baselines.py   # also merges into the JSON report
"""
import json

import torch
import torch.nn.functional as F

import common
from common import DT, SEEDS, close, detects
import family_a as fa
import family_b as fb
import family_c as fc
import family_d as fd
import native as N


def quantized_ok(x, back, scale):
    """Round trip within E4M3 nearest rounding: |x|/16 or half a subnormal step."""
    return bool(((back - x.double()).abs() <= x.double().abs() / 16 * (1 + 1e-6) + scale * 2.0**-10 * (1 + 1e-6)).all())


def audit(lib):
    res = {}
    for dt in ("bf16", "fp16"):
        flags = {k: [] for k in ("fp8_per_token", "fp8_per_group", "fp8_per_group_ue8m0", "rope_native", "rope_cuda", "gemma_rms_norm", "layer_norm_native")}
        for seed in SEEDS:
            torch.manual_seed(seed)
            x = torch.randn(80, 128).to(DT[dt])  # 10,240 draws
            w = torch.randn(128).to(DT[dt])
            for key, (q, s) in (("fp8_per_token", fb.dynamic_token(lib, x, 1000)), ("fp8_per_group", fb.group(lib, x, 128, False)),
                                ("fp8_per_group_ue8m0", fb.group(lib, x, 128, True))):
                s = s.view(-1, 1).double()
                flags[key].append(not quantized_ok(x, q.double() * s, s))
            rope = N.rope["RotaryEmbedding"](128, 128, 4096, 1e4, True, DT[dt])
            c, s = rope.cos_sin_cache[torch.randint(0, 4096, (80,))].chunk(2, -1)
            want = fd.rotate_f64(x, c, s, True).to(DT[dt])
            flags["rope_native"].append(not close(N._rotate(x.unsqueeze(1), c, s, True).squeeze(1), want, *fd.TOL[dt]))
            flags["rope_cuda"].append(not close(fd.rotate_cuda(lib, x, c, s, True), want, *fd.TOL[dt]))
            gemma = N.ir_ops.rms_norm(x, w.float() + 1.0, fc.EPS)  # GemmaRMSNorm.forward_native
            flags["gemma_rms_norm"].append(not close(gemma, fc.f64_norm(x, 1 + w.double()).to(DT[dt]), *fc.TOL[dt]))
            ln = F.layer_norm(x, (128,), w, None, fc.EPS)
            flags["layer_norm_native"].append(not close(ln, F.layer_norm(x.double(), (128,), w.double(), None, fc.EPS).to(DT[dt]), *fc.TOL[dt]))
        res[dt] = {"random_20seed": {k: detects(v) for k, v in flags.items()}, "float64_on_adversarial_inputs": f64_adversarial(lib, dt)}
    return res


def f64_adversarial(lib, dt):
    """Baseline 2 on the inputs the Arb or exact-rational reference was run on: does it change a verdict?"""
    x = fb.rows_for(fb.positive(dt))
    out = {}
    for key, (q, s) in (("fp8_per_token", fb.dynamic_token(lib, x, 1000)), ("fp8_per_group", fb.group(lib, x, 16, False)),
                        ("fp8_per_group_ue8m0", fb.group(lib, x, 16, True))):
        s = s.view(-1, 1).double()
        out[key + "_ok"] = quantized_ok(x, q.double() * s, s)
    pick = torch.arange(0, len(x), 97)
    q, s = fb.dynamic_token(lib, x[pick], 1000)
    k = (x[pick].double() / s.double()).clamp(-448, 448)
    f64 = torch.tensor([[common.ka.LOW_PREC_SPECS["fp8_e4m3fn"].round_fraction_rne(common.Fraction(v))[1] for v in r] for r in k.tolist()], dtype=torch.float64)
    exact = torch.tensor([[fb.exact_rne(v, sc) for v in r] for r, sc in zip(x[pick].double().tolist(), s[:, 0].double().tolist())], dtype=torch.float64)
    out["fp8_bytes_where_float64_and_exact_differ"] = int((f64 != exact).sum())
    _, a, w = fc.cases(dt)
    ref = fc.exact_norm(a, w, dt, center=True)
    ln64 = F.layer_norm(a.double(), (fc.D,), w.double(), None, fc.EPS).to(DT[dt])
    out["layer_norm_float64_vs_arb"] = fc.score(ln64, ref, dt)
    gemma_ref = fc.exact_norm(a, 1 + w.double(), dt)
    out["gemma_native_vs_arb"] = fc.score(N.ir_ops.rms_norm(a, w.float() + 1.0, fc.EPS), gemma_ref, dt)
    out["gemma_float64_vs_arb"] = fc.score(fc.f64_norm(a, 1 + w.double()).to(DT[dt]), gemma_ref, dt)
    return out


if __name__ == "__main__":
    from run_audit import OUT, clean
    r = audit(fa.libs()[0])
    report = json.loads(OUT.read_text())
    report["pass_row_baselines_b_to_d"] = clean(r)
    OUT.write_text(json.dumps(report, indent=1, allow_nan=False) + "\n")
    print(json.dumps(r, indent=1))
