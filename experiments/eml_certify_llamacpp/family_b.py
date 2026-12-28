"""Family B: block quantizers, dequantizers, vec_dot, mul_mat. Findings F1 (scale underflow), F2 (Q8_1 sum), F5 (huge weights)."""
import numpy as np
from flint import arb

from common import BLOCK, Q, SEEDS

WEIGHT_TYPES = ["q4_0", "q4_1", "q5_0", "q5_1", "q8_0", "q2_K", "q3_K", "q4_K", "q6_K"]
MULMAT_TYPES = ["fp32", "fp16", "bf16"] + WEIGHT_TYPES
Q24 = 2.0 ** -24  # smallest positive fp16


def relrms(y, x):
    y, x = np.asarray(y, np.float64), np.asarray(x, np.float64)
    return float(np.sqrt(((y - x) ** 2).sum() / (x ** 2).sum()))


def arb_relrms(y, x):
    num = sum(((arb(float(a)) - arb(float(b))) ** 2 for a, b in zip(y, x)), arb(0))
    return float((num / sum((arb(float(b)) ** 2 for b in x), arb(0))).sqrt())


def unit_block(seed=1, n=256):
    """randn clipped to 3 sigma, scaled so that max |x| is exactly 1."""
    u = np.clip(np.random.default_rng(seed).standard_normal(n), -3, 3)
    return u / np.abs(u).max()


# ---- probes over all quantizers
def probes():
    g, alt, one = unit_block(), np.where(np.arange(256) % 2, -1.0, 1.0), np.ones(256)
    return {"zero": 0 * one, "negative_zero": -0.0 * one, "const_1": one, "const_-1": -one, "const_0.3": 0.3 * one,
            "alternating": alt, "alternating_1e5": 1e5 * alt, "one_hot": np.eye(1, 256)[0],
            "positive": np.abs(g), "negative": -np.abs(g), "offset_1000": 1000 + g, "offset_-1000": -1000 + g,
            "half_zero": np.where(np.arange(256) < 128, 0, g), "randn": g, "1e-2": 1e-2 * g, "1e-4": 1e-4 * g, "1e-5": 1e-5 * g,
            "subnormal_1e-40": 1e-40 * g, "1e-36": 1e-36 * g, "1e5": 1e5 * g, "1e7": 1e7 * g, "1e15": 1e15 * g,
            "flt_max": 3.4e38 * g, "alternating_flt_max": 3.4e38 * alt}


def probe_table(libs):
    out = {}
    for q in WEIGHT_TYPES + ["q8_K"]:
        for name, x in probes().items():
            x = x.astype(np.float32)
            blob = libs["native"].quantize(q, x)
            y = libs["native"].dequantize(q, blob)
            same = all(np.array_equal(blob, b) for b in (libs["native"].quantize(q, x, "cpu"), libs["scalar"].quantize(q, x, "cpu")))
            bad = int((~np.isfinite(y)).sum())
            out.setdefault(q, {})[name] = {
                "nonfinite": bad, "erased": bool(x.any() and not y.any()),
                "rel_rms": None if bad or not x.any() else relrms(y, x),
                "validator_accepts": None if q == "q8_K" else libs["native"].valid(q, blob), "ref_simd_baseline_bytes_equal": same}
    return out


def quantizer_paths_agree(libs, trials=200):
    """ref vs AVX2 vs baseline-x86 from_float. q8_0/q8_1 ref rounds halves away from zero, SIMD to even."""
    out = {}
    for q in WEIGHT_TYPES + ["q8_1", "q8_K"]:
        diff, worst = 0, 0.0
        for t in range(trials):
            x = (np.random.default_rng(t).standard_normal(256) * 10.0 ** (t % 7 - 3)).astype(np.float32)
            if t % 4 == 0:  # grid data makes exact halves common
                x = np.round(x / np.abs(x).max() * 254) / 2
                x = x.astype(np.float32)
            a, b = libs["native"].quantize(q, x), libs["native"].quantize(q, x, "cpu")
            diff += not np.array_equal(a, b)
            worst = max(worst, abs(relrms(libs["native"].dequantize(q, a), x) - relrms(libs["native"].dequantize(q, b), x)))
        out[q] = {"trials": trials, "blocks_with_different_bytes": diff, "max_change_in_rel_rms": worst}
    return out


def vec_dot_paths_agree(libs, trials=1000):
    """Random and extreme weight codes against extreme activations: AVX2 vs generic C vs exact dot of the dequantized rows."""
    one, neg = np.array([0x2C00], np.uint16).view(np.uint8), np.array([0xB000], np.uint16).view(np.uint8)
    scale_at = {"q2_K": [80, 82], "q3_K": [108], "q4_K": [0, 2], "q6_K": [208]}
    lib, rng, out = libs["native"], np.random.default_rng(0), {}
    for q in WEIGHT_TYPES:
        size, at, simd_gen, simd_exact = lib.c.au_row_size(Q[q], 256), lib.act_type(q), 0.0, 0.0
        for t in range(trials):
            w = rng.integers(0, 256, size, dtype=np.uint8)
            if t % 3 == 1:
                w[:] = rng.choice([0, 255, 0x7F, 0x80, 0xF0, 0x0F])
            for o in scale_at.get(q, []):
                w[o:o + 2] = one
            if q not in scale_at:
                bs = size // 8
                for b in range(8):
                    w[b * bs:b * bs + 2] = one
                    if q in ("q4_1", "q5_1"):
                        w[b * bs + 2:b * bs + 4] = neg
                    if q == "q8_0":  # -128 is never produced by the quantizer; tracked upstream in #29351
                        z = w[b * bs + 2:b * bs + 34].view(np.int8)
                        z[z == -128] = -127
            x = [rng.standard_normal(256), rng.choice([-1.0, 1.0], 256), np.ones(256), -np.ones(256)][t % 4].astype(np.float32)
            a = lib.quantize(at, x, "cpu")
            v, g = lib.vec_dot(q, w, a, 256), lib.vec_dot(q, w, a, 256, generic=True)
            wd, ad = lib.dequantize(q, w).astype(np.float64), lib.dequantize(at, a).astype(np.float64)
            nrm = np.linalg.norm(wd) * np.linalg.norm(ad) + 1e-300
            simd_gen, simd_exact = max(simd_gen, abs(v - g) / nrm), max(simd_exact, abs(v - float(wd @ ad)) / nrm)
        out[q] = {"trials": trials, "simd_vs_generic": simd_gen, "simd_vs_exact": simd_exact}
    return out


def mul_mat_table(libs):
    """Largest |error| / (|w||x|) of real ggml_mul_mat per weight type and activation shape."""
    rng = np.random.default_rng(1)
    W = (rng.standard_normal((8, 512)) * 0.05).astype(np.float32)
    acts = {"randn": rng.standard_normal((8, 512)), "const_2048": np.full((8, 512), 2048.0), "randn_1e5": 1e5 * rng.standard_normal((8, 512)),
            "randn_1e7": 1e7 * rng.standard_normal((8, 512)), "const_1e-6": np.full((8, 512), 1e-6)}
    out = {}
    for name, X in acts.items():
        X = X.astype(np.float32)
        ref = X.astype(np.float64) @ W.astype(np.float64).T
        nrm = np.outer(np.linalg.norm(X.astype(np.float64), axis=1), np.linalg.norm(W.astype(np.float64), axis=1))
        for q in MULMAT_TYPES:
            row = {}
            for path, lib, rp in (("simd", libs["native"], False), ("repack", libs["native"], True), ("baseline_x86", libs["scalar"], False)):
                y = lib.mul_mat(q, W, X, rp)
                if y is not None:
                    bad = int((~np.isfinite(y)).sum())
                    row[path] = {"nonfinite": bad, "of": y.size, "max_err": None if bad else float((np.abs(y - ref) / nrm).max())}
            out.setdefault(name, {})[q] = row
    return out


# ---- F1
def encode_q6_K(x):
    """A valid Q6_K block for tiny weights with the block scale fixed at 2^-24. Shows what the format can hold."""
    L, sc = np.zeros(256, int), np.zeros(16, int)
    for i in range(16):
        s = np.asarray(x[16 * i:16 * i + 16], np.float64)
        sc[i] = int(np.clip(round(-s[np.argmax(np.abs(s))] / 32 / Q24), -128, 127))
        if sc[i]:
            L[16 * i:16 * i + 16] = np.clip(np.rint(s / (sc[i] * Q24)), -32, 31)
    L += 32
    b = np.zeros(210, np.uint8)
    for h in range(2):
        a = L[128 * h:128 * h + 128].reshape(4, 32)
        b[64 * h:64 * h + 32], b[64 * h + 32:64 * h + 64] = (a[0] & 15) | ((a[2] & 15) << 4), (a[1] & 15) | ((a[3] & 15) << 4)
        b[128 + 32 * h:160 + 32 * h] = (a[0] >> 4) | ((a[1] >> 4) << 2) | ((a[2] >> 4) << 4) | ((a[3] >> 4) << 6)
    b[192:208] = sc.astype(np.int8).view(np.uint8)
    b[208:210] = np.array([1], np.uint16).view(np.uint8)
    return b


def encode_q4_K(x):
    """Same idea for Q4_K: scale and min scale are the smallest multiples of 2^-24 that fit the 6-bit fields."""
    g = np.asarray(x, np.float64).reshape(8, 32)
    mn = np.minimum(g.min(1), 0)
    want = (g.max(1) - mn) / 15
    kd = max(1, int(np.ceil(want.max() / Q24 / 63)))
    ls = np.clip(np.rint(want / (kd * Q24)), 0, 63).astype(int)
    k = max(1, int(np.ceil(-mn.min() / Q24 / 63)))
    lm = np.clip(np.rint(-mn / (k * Q24)), 0, 63).astype(int)
    L = np.clip(np.rint((g + (lm * k * Q24)[:, None]) / np.maximum(ls * kd * Q24, 1e-300)[:, None]), 0, 15).astype(int)
    s = np.zeros(12, int)
    for j in range(4):
        s[j], s[j + 4] = ls[j] | ((ls[j + 4] >> 4) << 6), lm[j] | ((lm[j + 4] >> 4) << 6)
        s[j + 8] = (ls[j + 4] & 15) | ((lm[j + 4] & 15) << 4)
    b = np.zeros(144, np.uint8)
    b[0:4] = np.array([kd, k], np.uint16).view(np.uint8)
    b[4:16] = s
    b[16:] = np.concatenate([L[2 * i] | (L[2 * i + 1] << 4) for i in range(4)])
    return b


def scale_underflow(lib):
    amax = [1.0, 1e-2, 1e-3, 3e-4, 1.3e-4, 1.2e-4, 1e-4, 5e-5, 1e-5, 5e-6, 1e-6]
    table = {q: {f"{a:g}": relrms(lib.roundtrip(q, (unit_block() * a).astype(np.float32)), (unit_block() * a).astype(np.float32))
                 for a in amax} for q in WEIGHT_TYPES}
    hand = {}
    for q, enc in (("q6_K", encode_q6_K), ("q4_K", encode_q4_K)):
        for a in (1e-4, 5e-5, 1e-5, 5e-6):
            x = (unit_block() * a).astype(np.float32)
            blob, up = enc(x), lib.quantize(q, x)
            y, yu = lib.dequantize(q, blob), lib.dequantize(q, up)
            hand.setdefault(q, {})[f"{a:g}"] = {
                "upstream_rel_rms": relrms(yu, x), "upstream_rel_rms_arb": arb_relrms(yu, x), "same_format_rel_rms": relrms(y, x),
                "upstream_distinct_values": int(len(np.unique(yu))), "both_validate": lib.valid(q, blob) and lib.valid(q, up)}
    return {"rel_rms_by_max_abs": table, "same_format_better_encoding": hand, "erasure_threshold": erasure_threshold(lib)}


def erasure_threshold(lib, blocks=50):
    """Largest max|x| at which the whole block becomes 0, bisected on random blocks: (min, max) over blocks."""
    out = {}
    for q in WEIGHT_TYPES:
        ts = []
        for s in range(blocks):
            u, lo, hi = unit_block(s), 1e-9, 1.0
            for _ in range(30):
                m = (lo * hi) ** 0.5
                if lib.roundtrip(q, (u * m).astype(np.float32)).any():
                    hi = m
                else:
                    lo = m
            ts.append(lo)
        out[q] = [min(ts), max(ts)]
    return out


# ---- F2
def q8_1_sum_overflow(libs):
    out = {}
    for q in ("q4_1", "q5_1", "q4_0", "q4_K"):
        W = (np.random.default_rng(3).standard_normal((1, 256)) * 0.05).astype(np.float32)
        for a in (2046.0, 2048.0):
            X = np.full((1, 256), a, np.float32)
            row = {k: float(lib.mul_mat(q, W, X)[0, 0]) for k, lib in libs.items() if k != "debug"}
            row["generic_c"] = lib_dot(libs["native"], q, W[0], X[0], True)
            row["f32_exact"] = float(X.astype(np.float64)[0] @ W.astype(np.float64)[0])
            out.setdefault(q, {})[f"{a:g}"] = row
    return out


def lib_dot(lib, q, w, x, generic=False):
    return lib.vec_dot(q, lib.quantize(q, w), lib.quantize(lib.act_type(q), x, "cpu"), len(w), generic)


# ---- F5
def huge_weights(lib):
    out = {}
    for q in ("q2_K", "q3_K", "q4_K", "q6_K", "q4_0", "q8_0"):
        for a in (1e6, 1e10, 1e15, 1e20, 3.4e38):
            x = (unit_block() * a).astype(np.float32)
            b = lib.quantize(q, x)
            y = lib.dequantize(q, b)
            out.setdefault(q, {})[f"{a:g}"] = {"result": "zeros" if not y.any() else "finite" if np.isfinite(y).all() else "nonfinite",
                                              "validator_accepts": lib.valid(q, b)}
    return out


def huge_weight_threshold(lib):
    """Smallest max|x| (bisected on one block) at which Q3_K and Q6_K output all zeros instead of non-finite values."""
    out = {}
    for q in ("q3_K", "q6_K"):
        lo, hi = 1e15, 3.4e38
        for _ in range(60):
            m = (lo * hi) ** 0.5
            if lib.roundtrip(q, (unit_block() * m).astype(np.float32)).any():
                lo = m
            else:
                hi = m
        out[q] = hi
    return out


def imatrix_paths(lib):
    """Q6_K with a constant importance matrix: the same underflow (F1), but non-finite output for huge weights (F5)."""
    out = {}
    for a in (1e-3, 1e-4, 1e-5, 1e20):
        x = (unit_block() * a).astype(np.float32)
        b = lib.quantize_imatrix("q6_K", x, np.ones(256, np.float32))
        y = lib.dequantize("q6_K", b)
        out[f"{a:g}"] = {"result": "zeros" if not y.any() else "finite" if np.isfinite(y).all() else "nonfinite", "validator_accepts": lib.valid("q6_K", b)}
    return out


_DEBUG_CHILD = """
import sys; sys.path.insert(0, {here!r})
import numpy as np
from common import Lib
from family_b import unit_block
Lib("debug").quantize({q!r}, (unit_block() * {a!r}).astype(np.float32))
"""


def debug_build_aborts():
    """Which blocks trip an upstream assert() in a Debug build. Each runs in its own process."""
    import os
    import subprocess
    import sys
    here, out = os.path.dirname(os.path.abspath(__file__)), {}
    for q in ("q2_K", "q3_K", "q4_K", "q6_K", "q8_K", "q8_0"):
        for a in (1e-38, 1.0, 1e9, 1e20):
            p = subprocess.run([sys.executable, "-c", _DEBUG_CHILD.format(here=here, q=q, a=a)], capture_output=True, text=True)
            hit = [l.split("Assertion")[-1].strip() for l in p.stderr.splitlines() if "Assertion" in l]
            out.setdefault(q, {})[f"{a:g}"] = (hit or ["aborted"])[0] if p.returncode else "ok"
    return out


def activation_range(lib):
    """Format limits of fp16-scaled activations (not findings)."""
    out = {}
    for a in (1e-7, 1e-6, 3.7e-6, 4e-6, 8.3e6, 8.4e6):
        y = lib.roundtrip("q8_0", np.full(32, a, np.float32), "cpu")
        out[f"{a:g}"] = {"q8_0": float(y[0]), "q8_K": float(lib.roundtrip("q8_K", np.full(256, a, np.float32), "cpu")[0])}
    return out


# ---- random baselines: a round trip or product on unit-scale randn, checked against float64
def random_baselines(lib):
    lim = {"q6_K": 0.05, "q4_K": 0.2, "q3_K": 0.3}
    f1 = f2 = f5 = f1_scaled = f2_scaled = 0
    for s in SEEDS:
        g = np.random.default_rng(s).standard_normal(4096).astype(np.float32)
        bad = lambda x: any(not relrms(lib.roundtrip(q, x), x) < t for q, t in lim.items())
        f1 += bad(g)
        f1_scaled += bad(g * np.float32(1e-5))
        r = np.random.default_rng(s + 100)
        W = (r.standard_normal((4, 256)) * 0.05).astype(np.float32)
        X = r.standard_normal((4, 256)).astype(np.float32)
        nf = lambda X: any(not np.isfinite(lib.mul_mat(q, W, X)).all() for q in ("q4_1", "q5_1"))
        f2 += nf(X)
        f2_scaled += nf(X * np.float32(3e4))
    f5 = f1  # same round trip, same inputs
    return {"F1": {"seeds_flagging": f1, "of": 20, "with_1e-5_scaled_randn": f1_scaled},
            "F2": {"seeds_flagging": f2, "of": 20, "with_3e4_scaled_randn": f2_scaled},
            "F5": {"seeds_flagging": f5, "of": 20}}


def run(libs):
    n = libs["native"]
    return {"probes": probe_table(libs), "quantizer_paths": quantizer_paths_agree(libs), "vec_dot_paths": vec_dot_paths_agree(libs),
            "mul_mat": mul_mat_table(libs), "activation_range": activation_range(n), "random": random_baselines(n),
            "imatrix_q6_K": imatrix_paths(n), "debug_build": debug_build_aborts(),
            "F1": scale_underflow(n), "F2": q8_1_sum_overflow(libs), "F5": {"table": huge_weights(n), "zeros_from": huge_weight_threshold(n)}}
