"""Family C: RMSNorm, fused add + RMSNorm, GemmaRMSNorm, LayerNorm. Reference: exact sums in 256-bit Arb."""
import ctypes
import math
from fractions import Fraction

import flint
import torch
import torch.nn.functional as F

from common import DT, SEEDS, SPECS, all_patterns, close, detects, ka
from family_b import like, name, ptr
import native as N
import upstream as up

CU, PY, IR = "csrc/layernorm_kernels.cu", "vllm/model_executor/layers/layernorm.py", "vllm/ir/ops/layernorm.py"
EPS = 1e-5
# vllm/ir/ops/layernorm.py overrides fp16; bf16/fp32 use vllm/ir/tolerances.py. (atol, rtol)
TOL = {"fp16": (1e-2, 2e-3), "bf16": (1e-3, 1.6e-2), "fp32": (1e-5, 1.3e-6)}
D = 64


def rms_norm_cuda(lib, x, w):
    x, w, out = like(x), like(w.view(1, -1)), like(torch.zeros_like(x))
    getattr(lib, f"rms_norm_{name(x.dtype)}")(ptr(x), ptr(w), ptr(out), *x.shape, ctypes.c_float(EPS))
    return out


def fused_cuda(lib, x, r, w, variant="vec8"):
    x, r, w = like(x), like(r), like(w.view(1, -1))
    getattr(lib, f"fused_add_rms_norm_{variant}_{name(x.dtype)}")(ptr(x), ptr(r), ptr(w), *x.shape, ctypes.c_float(EPS))
    return x, r


def _round(v, spec):
    k, r = ka._round_arb_ball_fast(v, spec) or (None, None)
    assert k, "undecided rounding"
    return float(r) if k == "FINITE" else math.copysign(math.inf, r)


def exact_norm(x, w, dt, r=None, center=False):
    """Correctly rounded norm: exact rational sums, Arb rsqrt. eps is the fp32 value the kernels use."""
    old, flint.ctx.prec = flint.ctx.prec, 256
    out = []
    try:
        for i, row in enumerate(x.double().tolist()):
            v = [Fraction(a) for a in row]
            if r is not None:
                v = [a + Fraction(b) for a, b in zip(v, r[i].double().tolist())]
            if center:
                m = sum(v) / len(v)
                v = [a - m for a in v]
            var = sum(a * a for a in v) / len(v) + Fraction(float(torch.tensor(EPS, dtype=torch.float32)))
            s = ka._arb_from_fraction(var).rsqrt()
            out.append([_round(ka._arb_from_fraction(a * Fraction(b)) * s, SPECS[dt])
                        for a, b in zip(v, w.double().tolist())])
    finally:
        flint.ctx.prec = old
    return torch.tensor(out, dtype=torch.float64)


def f64_norm(x, w, r=None):
    x = x.double() + (0 if r is None else r.double())
    return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + EPS) * w.double()


def cases(dt):
    """Adversarial rows; every entry is finite with |x| <= 65504."""
    g = torch.Generator().manual_seed(7)
    n = torch.randn(8, D, generator=g)
    rows = {"randn": n[0], "zeros": n[0] * 0, "tiny_1e-7": n[1] * 1e-7, "above_256": n[2].sign() * (300 + n[2].abs()),
            "max_fp16": n[3].sign() * 65504, "one_hot_max": torch.eye(D)[3] * 65504, "mixed_1e4": n[4] * 1e4,
            "alternating": torch.tensor([1.0, -1.0]).repeat(D // 2)}
    x = torch.stack(list(rows.values())).clamp(-65504, 65504).to(DT[dt])
    return list(rows), x, (torch.randn(D, generator=g)).to(DT[dt])


def score(out, ref, dt):
    atol, rtol = TOL[dt]
    fin = torch.isfinite(ref)
    o = out.double()
    return {"B1": int((fin & ~torch.isfinite(o)).sum()),
            "outside_tol": int((fin & torch.isfinite(o) & ((o - ref).abs() > atol + rtol * ref.abs())).sum()),
            "max_abs_err": float(torch.where(fin & torch.isfinite(o), (o - ref).abs(), 0.0).max())}


def check_rms(libs):
    res = {}
    for dt in DT:
        names, x, w = cases(dt)
        ref = exact_norm(x, w, dt)
        nat = N.ir_ops.rms_norm(x, w, EPS)
        x_low = (x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + EPS)) * w  # what storage-dtype math would do
        rnd = []
        for seed in SEEDS:
            torch.manual_seed(seed)
            t, u = torch.randn(1, 10000).to(DT[dt]), torch.randn(10000).to(DT[dt])
            rnd.append(not close(rms_norm_cuda(libs[0], t, u), f64_norm(t, u).to(DT[dt]), *TOL[dt]))
        res[dt] = {"cases": names, "native": score(nat, ref, dt), "cuda": score(rms_norm_cuda(libs[0], x, w), ref, dt),
                   "cuda_fma": score(rms_norm_cuda(libs[1], x, w), ref, dt),
                   "float64_reference": score(f64_norm(x, w).to(DT[dt]), ref, dt),
                   "hypothetical_storage_dtype_variance": score(x_low, ref, dt), "random_20seed": detects(rnd)}
    return res


def check_fused(libs):
    """x + residual: the CUDA kernels add in the storage dtype, the native op in fp32."""
    res = {}
    for dt in ("fp16", "bf16"):
        names, x, w = cases(dt)
        g = torch.Generator().manual_seed(11)
        r = torch.randn(x.shape, generator=g).to(DT[dt])
        # In-contract inputs whose sum leaves fp16: 40000 + 40000 at one position.
        over_x, over_r = x[:1].clone(), r[:1].clone()
        over_x[0, 5], over_r[0, 5] = 40000.0, 40000.0
        cancel = -x[6:7] + r[:1]
        sets = {"ordinary": (torch.cat([x[:4], x[6:]]), torch.cat([r[:4], r[6:]])),
                "cancellation": (x[6:7], cancel), "sum_exceeds_65504": (over_x, over_r)}
        res[dt] = {}
        for label, (a, b) in sets.items():
            ref = exact_norm(a, w, dt, b)
            nat, nat_r = N.ir_ops.fused_add_rms_norm(a, b, w, EPS)
            row = {"native": score(nat, ref, dt), "float64_reference": score(f64_norm(a, w, b).to(DT[dt]), ref, dt)}
            for lib, tag in zip(libs, ("", "_fma")):
                for variant in ("vec8", "generic"):
                    o, o_r = fused_cuda(lib, a, b, w, variant)
                    row[f"cuda_{variant}{tag}"] = score(o, ref, dt)
                    assert torch.equal(o_r, nat_r), "residual output differs"
            row["cuda_vs_native_outside_tol"] = int((~torch.isclose(o.double(), nat.double(), atol=TOL[dt][0], rtol=TOL[dt][1], equal_nan=True)).sum())
            if label == "sum_exceeds_65504":
                row["cuda_output"] = {"nan": int(o.isnan().sum()), "zero": int((o == 0).sum()), "of": o.numel(),
                                      "native_finite": int(torch.isfinite(nat).sum())}
            res[dt][label] = row
        rnd = []
        for seed in SEEDS:
            torch.manual_seed(seed)
            t, s, u = (torch.randn(1, 10000).to(DT[dt]) for _ in range(3))
            rnd.append(not close(fused_cuda(libs[0], t, s, u.view(-1))[0], N.ir_ops.fused_add_rms_norm(t, s, u.view(-1), EPS)[0], *TOL[dt]))
        res[dt]["random_20seed_cuda_vs_native"] = detects(rnd)
    return res


def check_gemma():
    """1 + weight: vLLM adds in fp32. Compare with adding in the weight's own dtype, all patterns."""
    res = {}
    for dt in ("bf16", "fp16"):
        w = all_patterns(dt)
        exact = 1 + w.double()
        rel = lambda v: float(((v.double() - exact).abs() / exact.abs())[exact != 0].max())
        near = w.double().abs() <= 1
        res[dt] = {"n": w.numel(), "max_rel_err_vllm_fp32": rel(w.float() + 1.0),
                   "max_abs_err_if_added_in_dtype_absw_le1": float(((w + 1.0).double() - exact).abs()[near].max())}
    return res


def check_layer_norm(rows=8):
    """LayerNorm.forward_native is F.layer_norm; CPU PyTorch only. The Triton fused kernel is not run."""
    res = {}
    for dt in DT:
        _, x, w = cases(dt)
        ref = exact_norm(x, w, dt, center=True)
        res[dt] = score(F.layer_norm(x, (D,), w, None, EPS), ref, dt)
    return res


def cites():
    c = up.cite
    return {"rms_norm_cuda": c(CU, "__global__ void rms_norm_kernel(", "s_variance = rsqrtf("),
            "fused_add_vec": c(CU, "temp += residual_v[id];"),
            "fused_add_generic": c(CU, "z += residual[blockIdx.x * residual_stride + idx];"),
            "native_rms_norm": c(IR, "def rms_norm(", "return x.to(orig_dtype)"),
            "native_fused_add": c(IR, "x = x + x_residual.to(torch.float32)"),
            "gemma": c(PY, "weight = self.weight.float() + 1.0"),
            "layer_norm_native": c(PY, "def forward_native(", after="class LayerNorm(")}


def audit(libs):
    return {"cites": cites(), "tolerance_atol_rtol": TOL, "rms_norm": check_rms(libs),
            "fused_add_rms_norm": check_fused(libs), "gemma_1_plus_w": check_gemma(), "layer_norm_cpu": check_layer_norm()}


if __name__ == "__main__":
    import json
    from family_a import libs
    print(json.dumps(audit(libs()), indent=1))
