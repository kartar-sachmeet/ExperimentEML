"""Family D: RoPE tables, scaling formulas and rotation. References: 256-bit Arb, then float64."""
import ctypes
import math

import flint
import torch

from common import DT, SEEDS, close, detects
from family_b import like, name, ptr
import native as N
import upstream as up

DIR = "vllm/model_executor/layers/rotary_embedding"
CU, IR = "csrc/pos_encoding_kernels.cu", "vllm/ir/ops/rotary_embedding.py"
TOL = {"fp16": (5e-3, 2e-3), "bf16": (3e-2, 2e-2), "fp32": (1e-5, 1.3e-6)}  # rotary_embedding.override_tolerance
POSITIONS = [0, 1, 2, 7, 100, 1023, 4095, 8191, 32767, 32768, 65535, 99999, 131071]


def exact_theta(i, dim, base, kind="base", factor=1.0, orig=None, beta=(32, 1), A=flint.arb):
    """Inverse frequency of pair i for each scaling formula: an Arb ball, or a double with A=float."""
    log = (lambda v: v.log()) if A is flint.arb else math.log
    pi = flint.arb.pi() if A is flint.arb else math.pi
    p = A(2 * i) / dim
    if kind == "ntk":
        return 1 / (A(base) * A(factor)) ** p / A(factor) ** (A(2) / dim)
    freq = 1 / A(base) ** p
    if kind == "base":
        return freq
    corr = lambda rot: (dim * log(A(orig) / (rot * 2 * pi))) / (2 * log(A(base)))
    low, high = max(math.floor(float(corr(beta[0]))), 0), min(math.ceil(float(corr(beta[1]))), dim - 1)
    ramp = min(max(A(i - low) / A(high - low), A(0)), A(1))
    return freq / factor * ramp + freq * (1 - ramp)


def reference(dim, base, positions, kind="base", factor=1.0, orig=None):
    """cos and sin tables (times the YaRN attention factor) as float64, plus the same built in float64."""
    old, flint.ctx.prec = flint.ctx.prec, 256
    try:
        m = 0.1 * flint.arb(factor).log() + 1 if kind == "yarn" else flint.arb(1)
        th = [exact_theta(i, dim, base, kind, factor, orig) for i in range(dim // 2)]
        cos = [[float((t * p).cos() * m) for t in th] for p in positions]
        sin = [[float((t * p).sin() * m) for t in th] for p in positions]
        th = [float(t) for t in th]
    finally:
        flint.ctx.prec = old
    return torch.tensor(cos, dtype=torch.float64), torch.tensor(sin, dtype=torch.float64), torch.tensor(th, dtype=torch.float64)


def check_tables():
    res = {}
    n = max(POSITIONS) + 1
    pos = torch.tensor(POSITIONS)
    configs = [("base_dim64_1e4", "base", 64, 1e4, 1.0, None), ("base_dim128_1e6", "base", 128, 1e6, 1.0, None),
               ("yarn_x4_dim64", "yarn", 64, 1e6, 4, 32768), ("ntk_x8_dim64", "ntk", 64, 1e4, 8.0, None)]
    for label, kind, dim, base, factor, orig in configs:
        if kind == "base":
            r = N.rope["RotaryEmbedding"](dim, dim, n, base, True, torch.float32)
            inv = r._compute_inv_freq(base)
        elif kind == "yarn":
            r = N.rope["YaRNScalingRotaryEmbedding"](dim, dim, orig, base, True, factor, torch.float32)
            inv = r._compute_inv_freq(factor)
        else:
            r = N.rope["NTKScalingRotaryEmbedding"](dim, dim, n, base, True, factor, torch.float32)
            inv = r._compute_inv_freq(base)
        assert r.cos_sin_cache.shape[0] >= n
        cos, sin, th = reference(dim, base, POSITIONS, kind, factor, orig)
        ref = torch.cat([cos, sin], -1)
        got = r.cos_sin_cache[pos]
        err = (got.double() - ref).abs()
        # Baseline 2: the same formula in float64.
        th64 = torch.tensor([exact_theta(i, dim, base, kind, factor, orig, A=float) for i in range(dim // 2)], dtype=torch.float64)
        m = 0.1 * math.log(factor) + 1 if kind == "yarn" else 1.0
        t64 = pos.double()[:, None] * th64
        f64_gap = float((torch.cat([t64.cos(), t64.sin()], -1) * m - ref).abs().max())
        by_pos = {p: float(err[i].max()) for i, p in enumerate(POSITIONS) if p in (4095, 32768, 131071)}
        casts = {dt: float((got.to(DT[dt]).double() - got.double()).abs().max()) for dt in ("bf16", "fp16")}
        res[label] = {"inv_freq_max_rel_err": float(((inv.double() - th) / th).abs().max()),
                      "fp32_table_max_abs_err_by_position": by_pos, "extra_err_from_storing_in": casts,
                      "float64_minus_arb_max": f64_gap}
    return res


def rotate_cuda(lib, x, cos, sin, neox):
    x, c, s = like(x), like(cos), like(sin)
    getattr(lib, f"rope_{name(x.dtype)}_{name(c.dtype)}")(ptr(x), ptr(c), ptr(s), *x.shape, int(neox))
    return x


def rotate_f64(x, cos, sin, neox):
    return N._rotate(x.double().unsqueeze(1), cos.double(), sin.double(), neox).squeeze(1)


def check_rotation(libs):
    """Rotation only, against the exact rotation by the table each path reads (float64 is exact enough:
    products of <= 24-bit significands are exact and one addition is rounded at 2^-53)."""
    res = {}
    dim, rows = 64, 512
    r = N.rope["RotaryEmbedding"](dim, dim, 131072, 1e4, True, torch.float32)
    g = torch.Generator().manual_seed(3)
    pos = torch.randint(0, 131072, (rows,), generator=g)
    table = r.cos_sin_cache[pos]
    for dt in ("bf16", "fp16"):
        atol, rtol = TOL[dt]
        x = torch.randn(rows, dim, generator=g).to(DT[dt])
        for neox in (True, False):
            c, s = table.to(DT[dt]).chunk(2, -1)
            c32, s32 = table.chunk(2, -1)
            nat = N._rotate(x.unsqueeze(1), c, s, neox).squeeze(1)
            cu, cu32 = rotate_cuda(libs[0], x, c, s, neox), rotate_cuda(libs[0], x, c32, s32, neox)
            ex = rotate_f64(x, c32, s32, neox)
            out = lambda a, b: int((~torch.isclose(a.double(), b.double(), atol=atol, rtol=rtol)).sum())
            res[f"{dt}_{'neox' if neox else 'gptj'}"] = {
                "n": x.numel(), "native_vs_cuda_outside_tol": out(nat, cu),
                "native_max_err": float((nat.double() - ex).abs().max()), "native_outside_tol": out(nat, ex),
                "cuda_max_err": float((cu.double() - ex).abs().max()), "cuda_fp32_table_max_err": float((cu32.double() - ex).abs().max())}
        perm = torch.stack([torch.arange(dim // 2), torch.arange(dim // 2) + dim // 2], -1).flatten()
        c, s = table.to(DT[dt]).chunk(2, -1)
        a = N._rotate(x.unsqueeze(1), c, s, True).squeeze(1)[:, perm]
        b = N._rotate(x[:, perm].unsqueeze(1), c, s, False).squeeze(1)
        res[f"{dt}_neox_equals_permuted_gptj"] = torch.equal(a, b)
    return res


def fresh_and_reused(dtype_first=torch.bfloat16, seed=0, n=16, size=4096):
    """fp32 query error from a fresh fp32 RoPE module, and from one that has served one bf16 query."""
    torch.manual_seed(seed)
    dim = 64
    pos = torch.arange(size - n, size)
    q = torch.randn(n, dim)
    ref = N.rope["RotaryEmbedding"](dim, dim, size, 1e4, True, torch.float32)
    want = rotate_f64(q, *ref.cos_sin_cache[pos].chunk(2, -1), True)
    fresh = ref.forward_native(pos, q)[0]
    used = N.rope["RotaryEmbedding"](dim, dim, size, 1e4, True, torch.float32)
    used.forward_native(pos, q.to(dtype_first))
    reused = used.forward_native(pos, q)[0]
    return want, fresh, reused, used.cos_sin_cache


def check_sticky_cache():
    res = {}
    for first in ("bf16", "fp16"):
        want, fresh, reused, _ = fresh_and_reused(DT[first])
        rnd = [not close(fresh_and_reused(DT[first], s)[2].double(), fresh_and_reused(DT[first], s)[0], *TOL["fp32"]) for s in SEEDS]
        res[f"after_one_{first}_query"] = {
            "fp32_query_max_err_fresh": float((fresh - want).abs().max()), "fp32_query_max_err_after": float((reused - want).abs().max()),
            "outside_fp32_tol": int((~torch.isclose(reused.double(), want, atol=1e-5, rtol=1.3e-6)).sum()), "n": want.numel(),
            "random_20seed_mixed_dtype_sequence": detects(rnd)}
    # The usual single-dtype test never exercises the sequence.
    res["random_20seed_single_dtype"] = detects([not close(fresh_and_reused(DT["bf16"], s)[1].double(), fresh_and_reused(DT["bf16"], s)[0], *TOL["fp32"]) for s in SEEDS])
    return res


def check_yarn_fp16_overflow(lib):
    """YaRN's attention factor (> 1) lets one fp16 product overflow while the exact rotation is finite."""
    size, factor = 4096, 4
    r = N.rope["YaRNScalingRotaryEmbedding"](4, 4, size, 1e4, True, factor, torch.float16)
    c, s = r.cos_sin_cache.chunk(2, -1)
    # A real table row whose first pair is a small positive angle with cos * 60000 > 65504.
    row = next(p for p in range(1, size) if float(c[p, 0]) * 60000 > 65504 and
               float(c[p, 0]) * 60000 - float(s[p, 0]) * 60000 < 65000)
    c, s = c[row:row + 1], s[row:row + 1]
    x = torch.tensor([[60000.0, 1.0, 60000.0, 1.0]], dtype=torch.float16)
    nat = r.forward_native(torch.tensor([row]), x)[0]
    rnd = []
    for seed in SEEDS:
        torch.manual_seed(seed)
        t = torch.randn(2500, 4).half()
        p = torch.randint(0, size, (2500,))
        rnd.append(not close(r.forward_native(p, t)[0], rotate_f64(t, *r.cos_sin_cache[p].chunk(2, -1), True).half(), *TOL["fp16"]))
    return {"random_20seed": detects(rnd), "attention_factor": r.mscale, "position": row, "x": x[0].tolist(), "native": nat[0].tolist(),
            "cuda": rotate_cuda(lib, x, c, s, True)[0].tolist(), "exact": rotate_f64(x, c, s, True)[0].tolist()}


def cites():
    c = up.cite
    return {"inv_freq": c(f"{DIR}/base.py", "def _compute_inv_freq(", "return inv_freq"),
            "cos_sin_cache": c(f"{DIR}/base.py", "def _compute_cos_sin_cache(", "return cache"),
            "match_dtype": c(f"{DIR}/base.py", "def _match_cos_sin_cache_dtype(", "self.cos_sin_cache = cos_sin_cache\n        return"),
            "sticky_assignment": c(f"{DIR}/base.py", "        self.cos_sin_cache = cos_sin_cache\n        return"),
            "cuda_device_mismatch": c(f"{DIR}/base.py", "if cos_sin_cache.device != query.device:", "cos_sin_cache = self._match_cos_sin_cache_dtype(query)"),
            "native_rotate": c(IR, "def _rotate(", "return torch.stack((o1, o2)"),
            "cuda_rotate": c(CU, "inline __device__ void apply_token_rotary_embedding(", "arr[y_index] = static_cast<scalar_t>"),
            "yarn": c(f"{DIR}/yarn_scaling_rope.py", "def _compute_inv_freq(", "return inv_freq"),
            "yarn_cache": c(f"{DIR}/yarn_scaling_rope.py", "def _compute_cos_sin_cache(", "return cache"),
            "yarn_ramp": c(f"{DIR}/common.py", "def yarn_linear_ramp_mask(", "return ramp_func"),
            "ntk": c(f"{DIR}/ntk_scaling_rope.py", "def _compute_inv_freq(", "return inv_freq")}


def audit(libs):
    return {"cites": cites(), "tolerance_atol_rtol": TOL, "tables": check_tables(), "rotation": check_rotation(libs),
            "sticky_cache": check_sticky_cache(), "yarn_fp16_overflow_probe": check_yarn_fp16_overflow(libs[0])}


if __name__ == "__main__":
    import json
    from family_a import libs
    print(json.dumps(audit(libs()), indent=1))
