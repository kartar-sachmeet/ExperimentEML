"""Family A: fp16/bf16 conversion, unary ops, GLU ops. Finding F3 (expm1)."""
import numpy as np

from common import (F64_FN, GLU, SEEDS, UNARY, all_u16, arb_ref, exact_widen, f64_ref, round_to)

# PyTorch assert_close defaults per dtype, plus an absolute floor. Used only to rank results, not as an upstream contract.
TOL = {"fp32": (1.3e-6, 1e-5), "fp16": (1e-3, 1e-5), "bf16": (1.6e-2, 1e-5)}
GATES = (1.0, -2.5, 0.0078125)


def check_conversions(lib):
    """Every bit pattern widened; every rounding midpoint, its neighbours and 2M random fp32 bit patterns narrowed."""
    out = {}
    rand = np.random.default_rng(0).integers(0, 2 ** 32, 2_000_000, dtype=np.uint32).view(np.float32)
    special = np.array([65504, 65519.996, 65520, 65536, 3.4028235e38, -3.4028235e38, 1e-45, -1e-45, 0.0, -0.0, np.inf, -np.inf, np.nan], np.float32)
    for dt in ("fp16", "bf16"):
        exact = exact_widen(all_u16(), dt)
        fin = np.unique(exact[np.isfinite(exact)])
        mid = ((fin[1:] + fin[:-1]) / 2).astype(np.float32)
        x = np.concatenate([mid, np.nextafter(mid, np.float32(np.inf)), np.nextafter(mid, np.float32(-np.inf)), fin.astype(np.float32), special, rand])
        with np.errstate(invalid="ignore"):
            want = round_to(x.astype(np.float64), dt)
        for path in ("ref", "cpu"):
            with np.errstate(invalid="ignore"):
                w = lib.widen(all_u16(), dt, path).astype(np.float64)
            g = exact_widen(lib.narrow(x, dt, path), dt)
            same = lambda a, b: ((a == b) & (np.signbit(a) == np.signbit(b))) | (np.isnan(a) & np.isnan(b))
            out[f"{dt}_{path}"] = {"widened": 65536, "widen_wrong": int((~same(w, exact)).sum()),
                                   "narrowed": int(x.size), "narrow_wrong": int((~same(g, want)).sum())}
    return out


def inputs(dt):
    """(encoded, float64 value): all finite fp16/bf16 values, or for fp32 the union of both grids."""
    if dt != "fp32":
        x = exact_widen(all_u16(), dt)
        k = np.isfinite(x)
        return all_u16()[k], x[k]
    x = np.concatenate([exact_widen(all_u16(), d) for d in ("fp16", "bf16")])
    x = np.unique(x[np.isfinite(x)]).astype(np.float32)
    return x, x.astype(np.float64)


def _decode(y, dt):
    return y.astype(np.float64) if dt == "fp32" else exact_widen(y, dt)


def _classify(got, exact, dt):
    r, a = TOL[dt]
    want = round_to(exact, dt)
    with np.errstate(all="ignore"):
        err = np.abs(got - want)
        bad = np.isfinite(want) & np.isfinite(got) & (err > a + r * np.abs(want))
    return {"B1": int((np.isfinite(want) & ~np.isfinite(got)).sum()), "outside_tol": int(bad.sum()),
            "max_abs_err_below_100": float(np.nanmax(np.where(np.isfinite(err) & (np.abs(want) < 100), err, 0)))}


def check_unary(libs, op, dt, stride=1):
    enc, x = inputs(dt)
    enc, x = enc[::stride], x[::stride]
    n = len(enc) // 8 * 8
    enc, x = enc[:n], x[:n]
    exact, f64 = arb_ref(op, x), f64_ref(op, x)
    got = {"simd": _decode(libs["native"].unary(op, enc, dt, 8), dt),
           "tail": _decode(libs["native"].unary(op, enc, dt, 1), dt),   # rows of 1 use the scalar remainder loop
           "baseline_x86": _decode(libs["scalar"].unary(op, enc, dt, 8), dt)}
    row = {"inputs": n, "f64_vs_arb_rounding_differences": int((round_to(f64, dt) != round_to(exact, dt)).sum())}
    for k, g in got.items():
        row[k] = _classify(g, exact, dt)
        row[k]["same_verdict_with_f64_reference"] = _classify(g, f64, dt)["outside_tol"] == row[k]["outside_tol"]
    s, t = got["simd"], got["tail"]
    with np.errstate(all="ignore"):
        d = np.abs(s - t) / np.maximum(np.abs(t), 1.2e-38)
    row["simd_vs_tail_max_rel"] = float(np.nanmax(np.where(np.abs(t) > 1e-30, d, 0)))
    return row


def check_glu(libs, op, dt, stride=1):
    base = {"geglu": "gelu", "swiglu": "silu", "geglu_erf": "gelu_erf", "geglu_quick": "gelu_quick"}[op]
    enc, x = inputs(dt)
    enc, x = enc[::stride], x[::stride]
    n = len(enc) // 8 * 8
    enc, x = enc[:n], x[:n]
    act = arb_ref(base, x)
    row = {"inputs": n * len(GATES)}
    for name, lib, ne0 in (("simd", libs["native"], 8), ("tail", libs["native"], 1), ("baseline_x86", libs["scalar"], 8)):
        tot = {"B1": 0, "outside_tol": 0, "max_abs_err_below_100": 0.0}
        for g in GATES:
            b = np.full(n, g, np.float32)
            got = _decode(lib.glu(op, enc, b if dt == "fp32" else lib.narrow(b, dt), dt, ne0), dt)
            c = _classify(got, act * g, dt)
            tot = {"B1": tot["B1"] + c["B1"], "outside_tol": tot["outside_tol"] + c["outside_tol"],
                   "max_abs_err_below_100": max(tot["max_abs_err_below_100"], c["max_abs_err_below_100"])}
        row[name] = tot
    return row


def check_minus_inf(lib):
    """Not finite input, so not a finding: which paths return NaN at x = -inf."""
    x = np.full(8, -np.inf, np.float32)
    return {op: {"fp32": float(lib.unary(op, x)[0]), "fp16": float(exact_widen(lib.unary(op, lib.narrow(x, "fp16"), "fp16"), "fp16")[0])}
            for op in UNARY}


def check_monotone(lib):
    """tanh, sigmoid, elu, softplus, exp and expm1 are increasing; check it on every fp16 and bf16 value."""
    out = {}
    for op in ("tanh", "sigmoid", "elu", "softplus", "exp", "expm1"):
        for dt in ("fp16", "bf16"):
            enc, x = inputs(dt)
            o = np.argsort(x, kind="stable")
            y = _decode(lib.unary(op, enc[o], dt), dt)
            out[f"{op}_{dt}"] = int((y[1:] < y[:-1]).sum())
    return out


# ---- F3
def expm1_cancellation(lib):
    x = np.float32([2.0 ** -25, 1e-7, 1e-5, 1e-3, -2.0 ** -26])
    y = lib.unary("expm1", x).astype(np.float64)
    e = arb_ref("expm1", x)
    b = np.unique(np.abs(np.random.default_rng(0).integers(0, 2 ** 31, 400000, dtype=np.uint32).view(np.float32)))
    b = b[np.isfinite(b) & (b > 0) & (b < 2.0 ** -25)]
    return {"x": x.astype(float).tolist(), "ggml": y.tolist(), "exact": e.tolist(),
            "relative_error": (np.abs(y - e) / np.abs(e)).tolist(),
            "zero_outputs_for_nonzero_x_below_2^-25": [int((lib.unary("expm1", b) == 0).sum()), int(b.size)],
            "elu_same_x": lib.unary("elu", -np.abs(x)).astype(float).tolist()}


def random_expm1(lib):
    """Two usual test criteria on 4096 randn inputs: numpy allclose defaults, and test-backend-ops' NMSE limit 1e-7."""
    close = nmse = 0
    for s in SEEDS:
        x = np.random.default_rng(s).standard_normal(4096).astype(np.float32)
        y, e = lib.unary("expm1", x).astype(np.float64), F64_FN["expm1"](x.astype(np.float64))
        close += not np.allclose(y, e)
        nmse += bool(((y - e) ** 2).sum() / (e ** 2).sum() > 1e-7)
    return {"seeds_flagging_nmse_1e-7": nmse, "seeds_flagging_allclose": close, "of": 20}


def run(libs, stride=1):
    return {
        "conversions": {k: check_conversions(v) for k, v in libs.items()},
        "unary": {op: {dt: check_unary(libs, op, dt, stride) for dt in ("fp32", "fp16", "bf16")} for op in UNARY},
        "glu": {op: {dt: check_glu(libs, op, dt, stride) for dt in ("fp32", "fp16", "bf16")} for op in GLU},
        "monotone_violations": check_monotone(libs["native"]),
        "at_minus_inf": check_minus_inf(libs["native"]),
        "F3": {**expm1_cancellation(libs["native"]), "random": random_expm1(libs["native"])},
    }
