"""Family B: FP8 E4M3/E5M2 and INT8 scaling. Host-compiled CUDA kernels, native Python, exact rationals."""
import ctypes
import math
from fractions import Fraction

import torch

from common import DT, SEEDS, all_patterns, detects, ka
import native as N
import upstream as up

E4M3 = torch.float8_e4m3fn
FU = "vllm/model_executor/layers/quantization/utils/fp8_utils.py"
QU = "vllm/model_executor/layers/quantization/utils/quant_utils.py"
IQ = "vllm/model_executor/layers/quantization/input_quant_fp8.py"
CU, CUH = "csrc/quantization/w8a8/fp8/common.cu", "csrc/quantization/w8a8/fp8/common.cuh"
GR, I8 = "csrc/quantization/w8a8/fp8/per_token_group_quant.cu", "csrc/quantization/w8a8/int8/scaled_quant.cu"
CPU = "csrc/cpu/fp8_quant.cpp"


def ptr(t):
    return ctypes.c_void_p(t.data_ptr())


def aligned(rows, d, dtype, fill=0):
    """Rows x d tensor on a 64-byte boundary, so upstream's vector paths are taken."""
    n = rows * d
    size = torch.empty(0, dtype=dtype).element_size()
    raw = torch.zeros(n * size + 64, dtype=torch.uint8)
    off = (-raw.data_ptr()) % 64
    t = raw[off:off + n * size].view(dtype).view(rows, d)
    t.fill_(fill)
    return t


def like(x):
    t = aligned(*x.shape, x.dtype)
    t.copy_(x)
    return t


def name(dtype):
    return next(k for k, v in DT.items() if v == dtype)


def dynamic_tensor(lib, x, arch):
    x, out, s = like(x), aligned(*x.shape, torch.uint8), torch.zeros(1)
    getattr(lib, f"fp8_dynamic_tensor_{name(x.dtype)}")(ptr(out), ptr(x), ptr(s), *x.shape, arch)
    return out.view(E4M3), s


def dynamic_token(lib, x, arch):
    x, out, s = like(x), aligned(*x.shape, torch.uint8), torch.zeros(x.shape[0], 1)
    getattr(lib, f"fp8_dynamic_token_{name(x.dtype)}")(ptr(out), ptr(x), ptr(s), *x.shape, arch)
    return out.view(E4M3), s


def static(lib, x, scale, group_n, arch, per_col=False):
    x, out = like(x), aligned(*x.shape, torch.uint8)
    getattr(lib, f"fp8_static_{name(x.dtype)}")(ptr(out), ptr(x), ptr(scale), *x.shape, group_n, arch, int(per_col))
    return out.view(E4M3)


def group(lib, x, gs, ue8m0, eps=1e-10):
    x = like(x)
    g = x.numel() // gs
    out, s = aligned(1, x.numel(), torch.uint8), torch.zeros(g)
    getattr(lib, f"fp8_group_{name(x.dtype)}")(ptr(out), ptr(x), ptr(s), g, gs, ctypes.c_float(eps), int(ue8m0))
    return out.view(E4M3).view(x.shape), s


def int8_azp(lib, x):
    x, out = like(x), aligned(*x.shape, torch.int8)
    s, z = torch.zeros(x.shape[0]), torch.zeros(x.shape[0], dtype=torch.int32)
    getattr(lib, f"int8_dynamic_azp_{name(x.dtype)}")(ptr(out), ptr(x), ptr(s), ptr(z), *x.shape)
    return out, s, z


def int8_sym(lib, x):
    x, out, s = like(x), aligned(*x.shape, torch.int8), torch.zeros(x.shape[0])
    getattr(lib, f"int8_dynamic_{name(x.dtype)}")(ptr(out), ptr(x), ptr(s), *x.shape)
    return out, s


def rows_for(amax):
    """One row per amax value: zero, +-amax, simple fractions of it, zero padding."""
    amax = amax.view(-1, 1)
    f = torch.tensor([0, 1, -1, .5, -.25, .75, 0, .125, 0, 1, -.5, .0625, 0, 0, 0, 0], dtype=torch.float64)
    return (amax.double() * f).to(amax.dtype)


def positive(dt):
    x = all_patterns(dt)
    return torch.unique(x[x > 0])


def exact_rne(x, scale, fmt="fp8_e4m3fn"):
    """Exact x / scale (rationals), rounded once, saturating."""
    kind, v = ka.LOW_PREC_SPECS[fmt].round_fraction_rne(Fraction(x) / Fraction(scale), overflow_mode="saturate")
    return float(v)


def check_cvt(lib):
    """The cvt model and PyTorch's casts against exact nearest-even, every in-range fp16/bf16 pattern."""
    res = {}
    for dt in ("bf16", "fp16"):
        x = all_patterns(dt).float()
        out = torch.zeros(x.numel(), dtype=torch.uint8)
        lib.cvt_fp8(ptr(x), ptr(out), ctypes.c_int64(x.numel()))
        for fmt, dtype, mx in (("fp8_e4m3fn", E4M3, 448.0), ("fp8_e5m2", torch.float8_e5m2, 57344.0)):
            want = torch.tensor([exact_rne(v, 1, fmt) for v in x.tolist()])
            res[f"torch_cast_{fmt}_{dt}"] = int((x.clamp(-mx, mx).to(dtype).float() != want).sum())
            if fmt == "fp8_e4m3fn":
                res[f"cvt_model_{fmt}_{dt}"] = int((out.view(E4M3).float() != want).sum())
        res[f"n_{dt}"] = x.numel()
    return res


def check_input_to_float8(dt):
    """Every positive amax: 0, +-amax and fractions of it. Spurious NaN and round-trip error."""
    f = N.fp8_utils["input_to_float8"]
    amax = positive(dt)
    x = rows_for(amax)
    nan = torch.zeros(len(x), dtype=torch.bool)
    zero_scale = nan.clone()
    nan64 = nan.clone()
    for i, r in enumerate(x):
        q, s = f(r, E4M3)
        nan[i], zero_scale[i] = q.isnan().any(), s == 0
        nan64[i] = f(r.double(), E4M3)[0].isnan().any()
    z = torch.zeros(16, dtype=DT[dt])
    bad = amax[nan | zero_scale]
    rnd = []
    for seed in SEEDS:
        torch.manual_seed(seed)
        t = torch.randn(10000).to(DT[dt])
        q, s = f(t, E4M3)
        q64, s64 = f(t.double(), E4M3)
        rnd.append(bool(q.isnan().any()) or not torch.isclose(s, s64, rtol=1e-2) or
                   bool(((q.float() * s - q64.float() * s64).abs() > 0.15 * t.float().abs() + 0.15).any()))
    return {"amax_patterns": len(amax), "rows_with_nan": int(nan.sum()), "rows_with_scale_0": int(zero_scale.sum()),
            "largest_bad_amax": float(bad.max()) if len(bad) else None,
            "all_zero_tensor": [float(f(z, E4M3)[0][0]), float(f(z, E4M3)[1])],
            "float64_reference_nan_rows": int(nan64.sum()), "random_20seed": detects(rnd)}


def check_scaled_quantize(dt, compute):
    amax = positive(dt)
    x = rows_for(amax)
    q, s = N.quant_utils["scaled_quantize"](x, N.GroupShape(1, 16), E4M3, compute)
    bad = q.isnan().any(-1) | (s.view(-1) == 0)
    return {"rows": len(x), "bad_rows": int(bad.sum()), "largest_bad_amax": float(amax[bad].max()) if bad.any() else None}


def check_dynamic_tensor(lib, dt):
    """Per-tensor dynamic kernel, one tensor per amax pattern; both conversion branches."""
    amax, res = positive(dt), {}
    x = rows_for(amax)
    native = N.quant_fp8(N.GroupShape.PER_TENSOR)
    for arch in (800, 1000):
        zero_wrong, nan, mism, worst = [], 0, 0, 0.0
        for i, r in enumerate(x):
            q, s = dynamic_tensor(lib, r.view(1, -1), arch)
            q = q.float().view(-1)
            wrong = bool((q[r == 0] != 0).any())
            nan += int(q.isnan().any())
            if wrong:
                zero_wrong.append(float(amax[i]))
            if arch == 800 and i % 16 == 0 and not wrong:
                qn, sn = native(r.view(1, -1))
                a, b = q * s, qn.float().view(-1) * sn
                mism += int(not torch.allclose(a, b, atol=1e-3, rtol=0.125))
                worst = max(worst, float((a - r.float()).abs().max() / max(float(amax[i]), 1e-3)))
        res[f"arch{arch}"] = {"tensors": len(x), "zero_input_not_zero": len(zero_wrong), "tensors_with_nan": nan,
                              "largest_bad_amax": max(zero_wrong, default=None)}
        if arch == 800:
            res[f"arch{arch}"]["native_roundtrip_mismatch_sampled"] = mism
    z = torch.zeros(1, 16, dtype=DT[dt])
    res["all_zero"] = {a: [float(v[0].float().abs().max()), float(v[1])] for a, v in
                       ((a, dynamic_tensor(lib, z, a)) for a in (800, 1000))}
    rnd = []
    for seed in SEEDS:
        torch.manual_seed(seed)
        t = torch.randn(1, 10000).to(DT[dt])
        q, s = dynamic_tensor(lib, t, 1000)
        rnd.append(bool(q.isnan().any()))
    res["random_20seed"] = detects(rnd)
    return res


def check_per_token_and_group(lib):
    """Per-token and per-group kernels against QuantFP8.forward_native and exact rationals."""
    res = {}
    for dt in ("bf16", "fp16"):
        amax = positive(dt)
        x = rows_for(amax)
        for mode in ("token", "group", "group_ue8m0"):
            if mode == "token":
                q, s = dynamic_token(lib, x, 1000)
                q8, _ = dynamic_token(lib, x, 800)
                assert torch.equal(q.view(torch.uint8), q8.view(torch.uint8))
                qn, sn = N.quant_fp8(N.GroupShape.PER_TOKEN)(x)
            else:
                q, s = group(lib, x, 16, mode == "group_ue8m0")
                qn, sn = N.quant_fp8(N.GroupShape(1, 16), use_ue8m0=mode == "group_ue8m0")(x)
            s, sn = s.view(-1, 1), sn.view(-1, 1)
            want = torch.tensor([[exact_rne(v, sc) for v in r] for r, sc in
                                 zip(x[::7].double().tolist(), s[::7, 0].double().tolist())])
            back, backn = q.float() * s, qn.float() * sn
            err = (back - x.float()).abs()
            res[f"{mode}_{dt}"] = {
                "rows": len(x), "nan": int(q.isnan().sum()), "native_nan": int(qn.isnan().sum()),
                "bytes_differ_from_exact_sampled": int((q[::7].float() != want).sum()), "sampled": want.numel(),
                "native_scale_differs": int((s != sn).sum()),
                "native_roundtrip_max_abs_diff": float((back - backn).abs().max()),
                "native_roundtrip_outside_atol1e-3_rtol0.15": int((~torch.isclose(back, backn, atol=1e-3, rtol=.15)).sum()),
                # nearest-even at 4 significant bits, or half a subnormal step of the scale
                "roundtrip_bound_violations": int((err.double() > x.double().abs() / 16 * (1 + 1e-6) + s.double() * 2.0**-10 * (1 + 1e-6)).sum())}
    return res


def check_ue8m0(lib):
    """exp2f(ceilf(log2f(y))) against the exponent bump; upstream calls the two bit-exact."""
    res = {}
    k = torch.arange(-20, 100)
    edge = (448.0 * 2.0 ** k.double()).float()
    bits = edge.view(torch.int32)
    near = torch.cat([(bits + d).view(torch.float32) for d in range(-3, 4)])
    for label, a in (("bf16", positive("bf16").float()), ("fp16", positive("fp16").float()), ("fp32_near_powers", near)):
        a = a.contiguous()
        sm, rg, pk = torch.zeros_like(a), torch.zeros_like(a), torch.zeros(a.numel(), dtype=torch.uint8)
        lib.ue8m0_all(ptr(a), ptr(sm), ptr(rg), ptr(pk), ctypes.c_int64(a.numel()))
        pkf = (pk.to(torch.int32) << 23).view(torch.float32)
        tri = torch.clamp(a, min=1e-10) * torch.tensor(1.0 / 448.0, dtype=torch.float32)  # fp8_utils.py Triton form
        tri_bits = (tri.view(torch.int32) >> 23) + ((tri.view(torch.int32) & 0x7fffff) != 0).int()
        inside = a / 448.0 >= 1e-10
        res[label] = {"n": a.numel(), "smem_vs_register": int((sm != rg).sum()), "register_vs_packed": int((rg != pkf).sum()),
                      "triton_reciprocal_vs_register": int(((tri_bits << 23).view(torch.float32) != rg)[inside].sum())}
    return res


def check_static_zero_scale(lib):
    """scale == 0 with zero data: guarded and unguarded paths of one kernel."""
    res = {}
    for d, gn, per_col in ((32, 32, False), (24, 24, False), (32, 16, True), (32, 8, True)):
        x = torch.zeros(1, d, dtype=torch.bfloat16)
        s = torch.zeros(max(d // gn, 1))
        q = [float(static(lib, x, s, gn, a, per_col).float()[0, 0]) for a in (800, 1000)]
        path = "scalar path, 1/scale" if (d % 16 or gn % 16) else "vector path, fp8_reciprocal_scale"
        res[f"hidden={d},group_n={gn}"] = {"path": path, "zero_quantizes_to": q}
    rnd = []
    for seed in SEEDS:  # ordinary data and scale on the unguarded path
        torch.manual_seed(seed)
        t = torch.randn(417, 24)
        s = t.abs().max().view(1) / 448
        back = static(lib, t, s, 24, 1000).float() * s
        rnd.append(not torch.allclose(back, t, rtol=0.0626, atol=float(s) / 1024))
    res["random_20seed"] = detects(rnd)
    return res


def check_int8(lib):
    res = {}
    for c in (0.0, 1.0, 3.5, -2.0):
        x = torch.full((1, 32), c)
        q, s, z = int8_azp(lib, x)
        back = (q.double() - z.double()) * s.double()
        res[f"constant_row={c}"] = {"scale": float(s), "azp": int(z), "q": int(q[0, 0]), "dequantized": float(back[0, 0])}
    q, s = int8_sym(lib, torch.zeros(1, 32))
    res["symmetric_zero_row"] = [int(q.abs().max()), float(s)]
    rnd, worst = [], 0.0
    for seed in SEEDS:
        torch.manual_seed(seed)
        t = torch.randn(1, 10000)
        q, s, z = int8_azp(lib, t)
        err = ((q.double() - z.double()) * s.double() - t.double()).abs().max() / s.double()
        worst = max(worst, float(err))
        rnd.append(bool(err > 1.01))
    res["random_20seed"] = detects(rnd) | {"max_roundtrip_error_in_steps": worst}
    return res


def cites():
    c = up.cite
    return {
        "input_to_float8": c(FU, "def input_to_float8(", "return x_scl_sat.to(dtype)"),
        "scaled_quantize": c(QU, "def scaled_quantize(", "return x_scl_sat.to(quant_dtype)"),
        "quant_fp8_native": c(IQ, "def forward_native(", "return out, scale"),
        "quant_group_native": c(IQ, "def _quantize_group_native(", "return x_quant, scales"),
        "fp8_reciprocal_scale": c(CUH, "// Reciprocal scale for scaled_fp8_conversion_vec", "return scale == 0.0f"),
        "scaled_fp8_conversion": c(CUH, "__device__ __forceinline__ fp8_type scaled_fp8_conversion(", "return fp8::vec_conversion"),
        "scaled_fp8_conversion_vec": c(CUH, "__device__ __forceinline__ void scaled_fp8_conversion_vec("),
        "unguarded_inverse_scale": c(CU, "cached_inv_scale = 1.0f / scale["),
        "dynamic_tensor_scale_flat": c(CU, "atomicMaxFloat(scale, block_max", after="absmax_reduction_flat("),
        "dynamic_tensor_scale": c(CU, "atomicMaxFloat(scale, block_max", after="segmented_max_reduction_strided("),
        "dynamic_tensor_quant": c(CU, "__global__ void scaled_fp8_quant_kernel_strided_dynamic("),
        "dynamic_token": c(CU, "__global__ void dynamic_per_token_scaled_fp8_quant_kernel_strided("),
        "group_scale": c(GR, "__device__ __forceinline__ float ComputeGroupScale("),
        "ue8m0_comment": c(GR, "// Bit-exact with exp2f("),
        "ue8m0_packed": c(GR, "  y_s = fmaxf(y_s, 1e-10f);"),
        "int8_azp": c(I8, "float s = (mm.max - mm.min) / 255.f;", "const float inv_s = 1.f / scale_sh;"),
        "fnuz_max": c("csrc/quantization/utils.cuh", "// Using the default max value from pytorch (240.0"),
        "fnuz_max_python": c(QU, "return -224.0, 224.0"),
        "cpu_backend_unguarded": c(CPU, "quant_row<false>(row_out, row_in, hidden_size, 1.0f / row_scale[0]);",
                                   "1.0f / row_scale[(n / group_n) * scale_stride_j]);"),
    }


def audit(lib):
    return {"cites": cites(), "cvt": check_cvt(lib),
            "input_to_float8": {dt: check_input_to_float8(dt) for dt in ("fp16", "bf16")},
            "scaled_quantize": {f"{dt}_compute_{c}": check_scaled_quantize(dt, c and DT[c]) for dt in ("fp16", "bf16") for c in (None, "fp32")},
            "dynamic_tensor": {dt: check_dynamic_tensor(lib, dt) for dt in ("bf16", "fp16")},
            "per_token_and_group": check_per_token_and_group(lib), "ue8m0": check_ue8m0(lib),
            "static_zero_scale": check_static_zero_scale(lib), "int8_dynamic_azp": check_int8(lib)}


if __name__ == "__main__":
    import json
    from family_a import libs
    r = [audit(l) for l in libs()]
    print(json.dumps(r[0], indent=1))
    print("same under fma:", r[0] == r[1])
