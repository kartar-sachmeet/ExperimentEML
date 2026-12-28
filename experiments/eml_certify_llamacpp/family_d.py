"""Family D: ggml_rope_ext. Finding F6 (fp32 angle recurrence; already tracked upstream)."""
import math

import numpy as np
from flint import arb

from common import SEEDS, exact_widen


def arb_cache(pos, nd, base, scale=1.0, ext=0.0, attn=1.0, beta_fast=32.0, beta_slow=1.0, ctx_orig=0, factors=None):
    """cos/sin tables [npos, nd/2] from the published RoPE/YaRN formulas at 256 bits."""
    b, fs = arb(float(np.float32(base))), arb(float(np.float32(scale)))
    lo = hi = None
    m = arb(float(np.float32(attn)))
    if ext:
        dim = lambda rot: nd * math.log(ctx_orig / (rot * 2 * math.pi)) / (2 * math.log(base))
        lo, hi = max(0, math.floor(dim(beta_fast))), min(nd - 1, math.ceil(dim(beta_slow)))
        m *= 1 + arb("0.1") * (1 / fs).log()
    c, s = np.empty((len(pos), nd // 2)), np.empty((len(pos), nd // 2))
    for j in range(nd // 2):
        f = b ** (arb(-2 * j) / nd)
        if factors is not None:
            f /= arb(float(np.float32(factors[j])))
        if ext:
            r = (1 - arb(min(1, max(0, j - lo))) if hi == lo else 1 - min(arb(1), max(arb(0), arb(j - lo) / (hi - lo)))) * arb(float(ext))
            f = f * fs * (1 - r) + f * r
        else:
            f = f * fs
        for i, p in enumerate(pos):
            t = f * int(p)
            c[i, j], s[i, j] = float(t.cos() * m), float(t.sin() * m)
    return c, s


def ggml_cache(lib, pos, nd, base, **k):
    """Read the table by rotating (1, 0) pairs."""
    x = np.zeros((len(pos), nd), np.float32)
    x[:, ::2] = 1
    y = lib.rope(x, pos, nd, base=base, **k).astype(np.float64)
    return y[:, ::2], y[:, 1::2]


def direct_f32_cache(pos, nd, base):
    """The Hugging Face formula in fp32: pos * base^(-2j/d), no recurrence."""
    inv = np.float32(1) / np.float32(base) ** (np.arange(0, nd, 2, dtype=np.float32) / np.float32(nd))
    t = np.asarray(pos, np.float32)[:, None] * inv[None]
    return np.cos(t).astype(np.float64), np.sin(t).astype(np.float64)


def f64_cache(pos, nd, base):
    t = np.asarray(pos, np.float64)[:, None] * float(np.float32(base)) ** (-np.arange(0, nd, 2) / nd)
    return np.cos(t), np.sin(t)


def err(a, b):
    return float(max(np.abs(a[0] - b[0]).max(), np.abs(a[1] - b[1]).max()))


def angle_drift(libs):
    out = {}
    for nd, base in ((64, 1e4), (128, 1e4), (128, 1e6)):
        for p in (511, 4095, 32767, 131071, 1048576):
            pos = [p]
            e = arb_cache(pos, nd, base)
            out[f"d={nd},base={base:g},pos={p}"] = {
                "ggml": err(ggml_cache(libs["native"], pos, nd, base), e), "ggml_baseline_x86": err(ggml_cache(libs["scalar"], pos, nd, base), e),
                "direct_fp32": err(direct_f32_cache(pos, nd, base), e), "float64": err(f64_cache(pos, nd, base), e)}
    return out


def check_yarn(libs):
    out = {}
    for name, kw in {"yarn_4x": dict(scale=0.25, ext=1.0, ctx_orig=4096), "yarn_8x_attn": dict(scale=0.125, ext=1.0, ctx_orig=32768, attn=0.9),
                     "linear_4x": dict(scale=0.25), "attn_only": dict(attn=1.19),
                     "factors": dict(factors=np.linspace(1, 8, 64, dtype=np.float32))}.items():
        g = {("n_ctx_orig" if k == "ctx_orig" else k): v for k, v in kw.items()}
        pos = [0, 1, 7, 100, 1000]
        out[name] = {v: err(ggml_cache(libs[v], pos, 128, 1e4, **g), arb_cache(pos, 128, 1e4, **kw)) for v in ("native", "scalar")}
    return out


def check_layouts(lib):
    """NeoX is Normal with permuted channels; fp16/bf16 equal fp32 rotation rounded once; unrotated channels are copied."""
    r = np.random.default_rng(0)
    x, pos = r.standard_normal((16, 64)).astype(np.float32), np.arange(16) * 37
    perm = np.concatenate([np.arange(0, 64, 2), np.arange(1, 64, 2)])
    out = {"neox_equals_permuted_normal": bool(np.array_equal(lib.rope(x, pos, 64, "neox")[:, np.argsort(perm)][:, :], lib.rope(x[:, perm.argsort()], pos, 64, "normal")))}
    for dt in ("fp16", "bf16"):
        h = lib.narrow(x, dt)
        out[f"{dt}_equals_rounded_fp32"] = bool(np.array_equal(lib.rope(h, pos, 64, "normal", dt), lib.narrow(lib.rope(lib.widen(h, dt), pos, 64), dt)))
        big = lib.narrow(np.full((1, 64), 4e4, np.float32), dt)
        out[f"{dt}_4e4_nonfinite"] = int((~np.isfinite(exact_widen(lib.rope(big, [1], 64, "normal", dt), dt))).sum())
    out["partial_rotation_copies_rest"] = bool(np.array_equal(lib.rope(x, pos, 32)[:, 32:], x[:, 32:]))
    out["position_2^24+1_equals_2^24"] = bool(np.array_equal(ggml_cache(lib, [2 ** 24 + 1], 64, 1e4)[0], ggml_cache(lib, [2 ** 24], 64, 1e4)[0]))
    return out


def random_rope(lib):
    """randn inputs at positions 0..31 (short) and random positions below 131072 (long), tolerance 1e-5 relative to float64."""
    short = long = 0
    for s in SEEDS:
        r = np.random.default_rng(s)
        x = r.standard_normal((32, 128)).astype(np.float32)
        for which in ("short", "long"):
            pos = np.arange(32) if which == "short" else r.integers(0, 131072, 32)
            c, sn = f64_cache(pos, 128, 1e4)
            a, b = x[:, ::2].astype(np.float64), x[:, 1::2].astype(np.float64)
            y = lib.rope(x, pos, 128)
            e = max(np.abs(y[:, ::2] - (a * c - b * sn)).max(), np.abs(y[:, 1::2] - (a * sn + b * c)).max())
            if which == "short":
                short += bool(e > 1e-5)
            else:
                long += bool(e > 1e-5)
    return {"seeds_flagging": short, "of": 20, "with_positions_below_131072": long}


def run(libs):
    return {"yarn_and_variants": check_yarn(libs), "layouts": check_layouts(libs["native"]),
            "F6": {**angle_drift(libs), "random": random_rope(libs["native"])}}
