"""Shared oracle, taxonomy and baseline code. Reuses the frozen eml-certify product unmodified."""
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import flint
import torch

HERE = Path(__file__).resolve().parent
PRODUCT = HERE.parents[1] / "EML-based Products" / "eml-certify"
for p in (str(PRODUCT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import kernel_adapter as ka  # noqa: E402

torch.set_num_threads(1)  # small tensors: more threads only add contention
SEEDS = json.loads((PRODUCT / "seeds.json").read_text())["baseline1b_random_20_seeds"]
MAX_ABS_X, B3_MAX_ABS_X = ka.SAFE_MAX_ABS_X, ka.DEFAULT_B3_MAX_ABS_X  # 65504, 20

FP32 = ka.LowPrecSpec(name="fp32", torch_dtype=torch.float32, bit_width=32, p=24, emin=-126, emax=127,
                      has_inf=True, max_finite=(2 - Fraction(1, 2**23)) * 2**127,
                      min_subnormal=Fraction(1, 2**149), default_rtol=1.3e-6, default_atol=1e-5)
SPECS = {"bf16": ka.LOW_PREC_SPECS["bf16"], "fp16": ka.LOW_PREC_SPECS["fp16"], "fp32": FP32}
DT = {k: v.torch_dtype for k, v in SPECS.items()}
# tests/kernels/allclose_default.py and vllm/ir/tolerances.py agree on these.
DEFAULT_TOL = {"bf16": (1e-3, 1.6e-2), "fp16": (1e-3, 1e-3), "fp32": (1e-5, 1.3e-6)}  # (atol, rtol)


def all_patterns(dt):
    """All finite bf16/fp16 patterns with |x| <= 65504. For fp32: every bf16 pattern plus its fp32
    neighbours and a random mantissa tail (a sample, not exhaustive)."""
    if dt == "fp32":
        base = all_patterns("bf16").to(torch.float32)
        g = torch.Generator().manual_seed(0)
        jitter = (base.view(torch.int32) + torch.randint(0, 1 << 16, base.shape, generator=g, dtype=torch.int32))
        x = torch.cat([base, jitter.view(torch.float32)])
    else:
        x = torch.arange(1 << 16, dtype=torch.int32).to(torch.uint16).view(DT[dt])
    f = x.double()
    return x[torch.isfinite(f) & (f.abs() <= MAX_ABS_X)].contiguous()


def round_double(d, spec):
    """Round doubles to `spec`, nearest-even. Also flag exact ties, where the double itself may
    have been rounded onto the midpoint and so cannot decide the direction."""
    m, e = torch.frexp(d)
    q = torch.ldexp(torch.ones_like(d), torch.clamp(e - 1, min=spec.emin) - (spec.p - 1))
    k = d / q
    r = torch.round(k)  # half to even; k is exact because q is a power of two
    out = r * q
    out = torch.where(out.abs() > float(spec.max_finite), torch.copysign(torch.tensor(math.inf), d), out)
    return out, (k - r).abs() == 0.5, q


_BALLS = {}
UNDECIDED_TIES = []


def arb_table(expr, xs, dt, scale=None):
    """Correctly single-rounded reference as a float64 tensor, from 256-bit Arb balls.

    A ball is far narrower than a double's ulp, so its midpoint as a double fixes the rounding
    except on a tie, which the sign of (ball - midpoint) decides. Anything still undecided goes to
    the product's own path, which escalates from 256 to 2048 bits.
    """
    e, spec = ka.parse_contract_expr(expr), SPECS[dt]
    fn, old = ka._compile_arb_fn(e), flint.ctx.prec
    flint.ctx.prec = 256
    try:
        key = (expr, dt, len(xs), hash(tuple(xs)))
        if key not in _BALLS:
            if len(_BALLS) > 2:
                _BALLS.clear()
            _BALLS[key] = [fn(flint.arb(x), x) for x in xs]
        balls = _BALLS[key]
        if scale is not None:
            s = ka._arb_from_fraction(Fraction(scale))
            balls = [b * s for b in balls]
        d = torch.tensor([float(b) for b in balls], dtype=torch.float64)
        out, tie, q = round_double(d, spec)
        tiny = flint.arb(2.0 ** (spec.emin - spec.p))  # below half the smallest subnormal
        slow = [i for i, b in enumerate(balls)
                if not (b.is_exact() or b.rel_accuracy_bits() > 80 or abs(b) < tiny)]
        for i in torch.nonzero(tie).flatten().tolist():
            side = balls[i] - flint.arb(float(d[i]))
            if side > 0:
                out[i] = torch.ceil(d[i] / q[i]) * q[i]
            elif side < 0:
                out[i] = torch.floor(d[i] / q[i]) * q[i]
            elif not side.is_zero():
                slow.append(i)
        out[out.abs() > float(spec.max_finite)] *= math.inf
    finally:
        flint.ctx.prec = old
    prec = 256
    for i in slow:
        kind, val, used = ka.arb_eval_single_rounded(
            e, Fraction(xs[i]), spec, scale_factor=None if scale is None else Fraction(scale), _compiled_fn=fn)
        if kind == "UNRESOLVED":
            # f(x)*scale sits within 2^-2048 of a midpoint (saturated tanh/erf/sigmoid). Keep the
            # half-even neighbour; the two candidates differ by one ulp, far inside every tolerance.
            assert abs(balls[i] - flint.arb(float(d[i]))) < flint.arb(2.0 ** -200)
            UNDECIDED_TIES.append((expr, dt, scale, xs[i]))
            continue
        out[i] = math.nan if kind == "NAN" else math.copysign(math.inf, val) if kind == "INF" else float(val)
        prec = max(prec, used)
    return out, prec


def f64_table(expr, xs, dt, scale=None):
    """Baseline 2: the same expression in torch.float64, rounded once to the output dtype."""
    y = ka._compile_torch_f64_fn(ka.parse_contract_expr(expr))(torch.tensor(xs, dtype=torch.float64))
    y = y if scale is None else y * float(scale)
    return round_double(y, SPECS[dt])[0]


def classify(x, out, ref, atol, rtol):
    """Vectorised kernel_adapter._check_single_point: codes 0 pass, 1 B1, 2 B2, 3 B3."""
    x, out, ref = x.double().abs(), out.double(), ref.double()
    err = (out - ref).abs()
    tol = atol + rtol * ref.abs()
    code = torch.zeros(x.shape, dtype=torch.int8)
    fin = torch.isfinite(ref)
    sat = x > B3_MAX_ABS_X
    code[fin & torch.where(sat, (ref.abs() > atol) & (err > torch.maximum(tol, ref.abs() / 2)), err > tol)] = 3
    code[fin & sat & (code == 3)] = 2
    code[fin & (ref * out < 0) & (ref.abs() > atol)] = 2
    code[fin & ~torch.isfinite(out)] = 1
    code[torch.isinf(ref) & (out != ref)] = 2
    code[torch.isnan(ref) & ~torch.isnan(out)] = 2
    return code


def summarize(x, out, ref, atol, rtol):
    code = classify(x, out, ref, atol, rtol)
    err = (out.double() - ref.double()).abs()
    ok = torch.isfinite(err) & (x.double().abs() <= B3_MAX_ABS_X)
    i = int(torch.where(ok, err, torch.zeros_like(err)).argmax())
    r = {"n": x.numel(), **{f"B{k}": int((code == k).sum()) for k in (1, 2, 3)},
         "max_abs_err_le20": float(err[i]), "at_x": float(x[i]), "got": float(out[i]), "ref": float(ref[i])}
    bad = torch.nonzero(code)
    if len(bad):
        j = int(bad[0]) if not (code == 3).any() else int(torch.where(code == 3, err / (atol + rtol * ref.double().abs()), 0.0).argmax())
        r["worst_violation"] = {"x": float(x[j]), "got": float(out[j]), "ref": float(ref[j]), "class": f"B{int(code[j])}"}
        r["violation_abs_x"] = [float(x[code > 0].double().abs().min()), float(x[code > 0].double().abs().max())]
    return r, code


def parity(a, b, atol, rtol):
    """B5: count of pairs outside tolerance (matching NaN/Inf are equal), and of unequal pairs."""
    a, b = a.double(), b.double()
    close = torch.isclose(a, b, atol=atol, rtol=rtol, equal_nan=True)
    same = (a == b) | (a.isnan() & b.isnan())
    fin = torch.isfinite(a) & torch.isfinite(b)
    d = torch.where(fin, (a - b).abs(), 0.0)
    return {"outside_tol": int((~close).sum()), "not_equal": int((~same).sum()), "max_abs_diff": float(d.max())}


def detects(fails):
    """Frozen rule: a random baseline detects iff at least 10 of the 20 seeds flag."""
    n = sum(map(bool, fails))
    return {"seeds_flagging": n, "of": len(fails), "detected": n >= 10}


def close(a, b, atol, rtol):
    try:
        torch.testing.assert_close(a, b, atol=atol, rtol=rtol, equal_nan=True)
        return True
    except AssertionError:
        return False
