"""Compiled-Kernel Numerics Verification Adapter (`kernel_adapter.py` — Commit A2 Amended).

Fixes EVERY GPT & Claude Commit A1 blocker (logged in `DEVIATIONS.md` Entry #1, pre-mining):
  1. B2 (wrong sign / wrong limit) is NEVER exempted on `|x| > 20` (fixes `-32` vs `+32` hole!).
  2. D1 Safe Domain Bounds: B1/B2/non-finite B4 apply over `|x| <= 65504.0`; B3 tolerance applies
     over `|x| <= 20.0` (or `b3_full_domain=True`); frozen `grad_out` replaces `max_normal/4`
     with `16384.0` (`{1.0, -1.0, 0.5, -2.0, 16384.0, min_subnormal}`).
  3. Removed `_arb_exp_safe` `> 1000 -> +inf` clamp so `log(1 + exp(1024)) - 1024` resolves
     cleanly to exact `0.0` at 256 bits (`exp(65504)` takes ~40 us in Arb!).
  4. Native `log1p` / `expm1` SymPy function tokens so Baseline 2a (`torch.float64`) calls
     `torch.log1p` / `torch.expm1` directly without precision-losing expansion!
  5. Separate `input_dtype`, `output_dtype`, and `fp8_overflow_mode in {"ieee_nan", "saturate"}`
     for exact `bf16 -> fp8_e4m3fn` / `fp8_e5m2` overflow testing.
  6. Conditional `bwd_atol_per_unit_grad: bool = False` (scales `bwd_atol` by `max(1, |grad_out|)`
     ONLY when the upstream contract explicitly specifies tolerance per unit of gradient).
  7. Two-input kernel support (`is_two_input=True`, `b_slices=(1.0, -1.0, 0.5)`, `act(a) * b`,
     scoring `da` only on B4) + `FROZEN_CONTRACT_FORMULAS` lookup table (D2).
  8. Arb reference table caching (`cache_dir`) for `< 60s` warm CI (D5).
  9. Clean strided-input rejection records `B5_UNSUPPORTED` instead of `CRASH`/`FAIL` (D6).
  10. Saves BOTH forward and backward raw bits for Baseline 2b (MPFR 4.2.2) oracle cross-check.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import time
import traceback
from typing import Any, Callable, Literal

import flint
import sympy as sp
import torch


# ------------------------------------------------------------------ 1. Low-Precision IEEE & FP8 Formats

@dataclass(frozen=True)
class LowPrecSpec:
    name: str
    torch_dtype: torch.dtype
    bit_width: int
    p: int                # significand bits including implicit leading 1
    emin: int             # minimum normal exponent
    emax: int             # maximum normal exponent
    has_inf: bool         # False for fp8_e4m3fn (max finite = 448.0, 0x7F/0xFF = NaN)
    max_finite: Fraction
    min_subnormal: Fraction
    default_rtol: float
    default_atol: float

    @property
    def n_bit_patterns(self) -> int:
        return 1 << self.bit_width

    @property
    def raw_uint_dtype(self) -> torch.dtype:
        return torch.uint16 if self.bit_width == 16 else torch.uint8

    def ulp_at(self, abs_val: Fraction) -> Fraction:
        if abs_val == 0:
            return self.min_subnormal
        shift = abs_val.numerator.bit_length() - abs_val.denominator.bit_length()
        exp = shift - (1 if abs_val < (Fraction(2) ** shift) else 0)
        return Fraction(2) ** (max(self.emin, exp) - self.p + 1)

    def _overflow_result_dyadic(self, sign: int, overflow_mode: str) -> tuple[str, int, int]:
        if overflow_mode == "saturate":
            # Canonical exact max_finite dyadic
            top_ulp_exp = self.emax - self.p + 1
            max_mant = (1 << self.p) - (1 if self.has_inf else 2)
            tz = (max_mant & -max_mant).bit_length() - 1
            return ("FINITE", sign * (max_mant >> tz), top_ulp_exp + tz)
        return ("INF", sign, 0) if self.has_inf else ("NAN", 0, 0)

    def _overflow_result_fraction(self, sign: int, overflow_mode: str) -> tuple[str, Fraction | None]:
        if overflow_mode == "saturate":
            return ("FINITE", Fraction(sign) * self.max_finite)
        return ("INF", Fraction(sign)) if self.has_inf else ("NAN", None)

    def round_dyadic_rne(self, m: int, e: int, overflow_mode: str = "ieee_nan") -> tuple[str, int, int]:
        """Exact single-rounding IEEE RNE on binary dyadic `m * 2^e` via pure integer bit-shifts."""
        if m == 0:
            return ("FINITE", 0, 0)
        sign = -1 if m < 0 else 1
        mag = -m if m < 0 else m
        floor_log2 = (mag.bit_length() - 1) + e

        top_ulp_exp = self.emax - self.p + 1
        max_mant = (1 << self.p) - (1 if self.has_inf else 2)
        if floor_log2 > self.emax + 1:
            return self._overflow_result_dyadic(sign, overflow_mode)

        s = max(self.emin, floor_log2) - self.p + 1
        shift = s - e
        if shift <= 0:
            q = mag << (-shift)
        else:
            q = mag >> shift
            rem = mag & ((1 << shift) - 1)
            half = 1 << (shift - 1)
            if rem > half or (rem == half and (q & 1) == 1):
                q += 1

        if q == 0:
            return ("FINITE", 0, 0)

        if q >= (1 << self.p) and s > (self.emin - self.p + 1):
            q >>= 1
            s += 1

        if s > top_ulp_exp or (s == top_ulp_exp and q > max_mant):
            return self._overflow_result_dyadic(sign, overflow_mode)

        tz = (q & -q).bit_length() - 1
        q >>= tz
        s += tz
        return ("FINITE", sign * q, s)

    def round_fraction_rne(self, val: Fraction, overflow_mode: str = "ieee_nan") -> tuple[str, Fraction | None]:
        """Exact single-rounding IEEE RNE with gradual underflow (for arbitrary Fraction)."""
        if val == 0:
            return ("FINITE", Fraction(0))
        sign = -1 if val < 0 else 1
        mag = -val if val < 0 else val
        top_ulp = Fraction(2) ** (self.emax - self.p + 1)
        overflow_thresh = self.max_finite + top_ulp / 2
        if self.has_inf:
            if mag >= overflow_thresh:
                return self._overflow_result_fraction(sign, overflow_mode)
        else:
            if mag > overflow_thresh:
                return self._overflow_result_fraction(sign, overflow_mode)
        step = self.min_subnormal if mag < Fraction(2) ** self.emin else self.ulp_at(mag)
        n = round(mag / step)
        rounded = Fraction(sign * n) * step
        if abs(rounded) > self.max_finite:
            return self._overflow_result_fraction(sign, overflow_mode)
        return ("FINITE", rounded)


LOW_PREC_SPECS: dict[str, LowPrecSpec] = {
    "bf16": LowPrecSpec(
        name="bf16",
        torch_dtype=torch.bfloat16,
        bit_width=16,
        p=8,
        emin=-126,
        emax=127,
        has_inf=True,
        max_finite=(Fraction(255, 128)) * (Fraction(2) ** 127),
        min_subnormal=Fraction(2) ** -133,
        default_rtol=1.6e-2,
        default_atol=1e-5,
    ),
    "fp16": LowPrecSpec(
        name="fp16",
        torch_dtype=torch.float16,
        bit_width=16,
        p=11,
        emin=-14,
        emax=15,
        has_inf=True,
        max_finite=Fraction(65504),
        min_subnormal=Fraction(2) ** -24,
        default_rtol=1e-3,
        default_atol=1e-5,
    ),
    "fp8_e4m3fn": LowPrecSpec(
        name="fp8_e4m3fn",
        torch_dtype=torch.float8_e4m3fn,
        bit_width=8,
        p=4,
        emin=-6,
        emax=8,
        has_inf=False,
        max_finite=Fraction(448),
        min_subnormal=Fraction(2) ** -9,
        default_rtol=1.25e-1,
        default_atol=1e-2,
    ),
    "fp8_e5m2": LowPrecSpec(
        name="fp8_e5m2",
        torch_dtype=torch.float8_e5m2,
        bit_width=8,
        p=3,
        emin=-14,
        emax=15,
        has_inf=True,
        max_finite=Fraction(57344),
        min_subnormal=Fraction(2) ** -16,
        default_rtol=2.5e-1,
        default_atol=1e-2,
    ),
}

ODD_TAIL_SIZES = (1, 3, 7, 17, 1023)
ESCALATION_PRECS = (256, 512, 1024, 2048)
SAFE_MAX_ABS_X = 65504.0     # D1: B1, B2, non-finite B4 apply over |x| <= 65504
DEFAULT_B3_MAX_ABS_X = 20.0  # D1: B3 finite tolerance applies over |x| <= 20 by default
TWO_INPUT_B_SLICES = (1.0, -1.0, 0.5)

# Frozen Contract Formula Table (D2 — Curator selects strictly by key!)
FROZEN_CONTRACT_FORMULAS: dict[str, str] = {
    # Disjoint development set (Commit A1/A2 testing only)
    "dev_tanh": "tanh(x)",
    "dev_sigmoid": "sigmoid(x)",
    "dev_elu": "elu(x)",
    "dev_selu": "selu(x)",
    "dev_hardswish": "hardswish(x)",
    "dev_erfc": "erfc(x)",
    "dev_logit": "logit(x)",
    "dev_tanh_mul_b": "tanh(x)",  # Two-input act(a)*b with act = tanh
    # Phase 0 / Phase 1 frozen elementwise formulas (NOT executed in dev tests!)
    "gelu_tanh": "0.5 * x * (1 + tanh(sqrt(2 / pi) * (x + 0.044715 * x**3)))",
    "gelu_erf": "0.5 * x * (1 + erf(x / sqrt(2)))",
    "gelu_quick": "x * sigmoid(1.702 * x)",
    "silu": "x * sigmoid(x)",
    "mish": "x * tanh(softplus(x))",
    "softplus": "softplus(x)",
    "log_sigmoid": "log_sigmoid(x)",
    "relu_squared": "Piecewise((x**2, x > 0), (0, True))",
    "dyt_unit": "tanh(x)",  # DyT with alpha=1, weight=1, bias=0 (forward-only per D2)
    "geglu_tanh": "0.5 * x * (1 + tanh(sqrt(2 / pi) * (x + 0.044715 * x**3)))",  # act(a)*b
    "swiglu": "x * sigmoid(x)",  # act(a)*b
    "identity_cast": "x",
}


def fixed_grad_out_values(out_spec: LowPrecSpec) -> list[float]:
    """Return the 6 frozen `grad_out` values for B4 (D1: `16384.0` replaces `max_normal/4`)."""
    large_g = min(16384.0, float(out_spec.max_finite / 4))
    return [
        1.0,
        -1.0,
        0.5,
        -2.0,
        large_g,
        float(out_spec.min_subnormal),
    ]


# ------------------------------------------------------------------ 2. Contract Specification

@dataclass
class KernelContract:
    name: str
    expr_str: str                                          # Exact documented forward formula (var `x`)
    input_dtype: str                                       # "bf16" | "fp16" | "fp8_e4m3fn" | "fp8_e5m2"
    rtol: float                                            # Pre-existing upstream tolerance
    atol: float                                            # Pre-existing upstream tolerance
    output_dtype: str | None = None                        # Defaults to `input_dtype` (separate for bf16->fp8!)
    fp8_overflow_mode: Literal["ieee_nan", "saturate"] = "ieee_nan"
    domain: tuple[float, float] | None = None              # Optional finite domain [lo, hi]
    domain_open_lo: bool = False
    domain_open_hi: bool = False
    allow_ftz: bool = False                                # Documented subnormal flush-to-zero
    max_abs_x: float = SAFE_MAX_ABS_X                      # D1: B1/B2/non-finite B4 upper bound (65504)
    b3_max_abs_x: float | None = DEFAULT_B3_MAX_ABS_X      # D1: B3 finite tolerance bound (20.0; None = full domain)
    check_backward: bool = False                           # Run B4 analytical derivative check
    bwd_atol_per_unit_grad: bool = False                   # GPT: True ONLY if upstream contract scales atol by |grad_out|
    check_b5_layouts: bool = True                          # Run B5 odd-tail / misaligned / strided parity
    fixed_scale: float | None = None                       # Optional fixed scale (e.g., fixed-scale FP8 cast)
    is_two_input: bool = False                             # D2: two-input act(a) * b kernel
    b_slices: tuple[float, ...] = TWO_INPUT_B_SLICES       # D2: b in (1.0, -1.0, 0.5)
    bwd_expr_str: str | None = None
    bwd_rtol: float | None = None
    bwd_atol: float | None = None

    @property
    def dtype(self) -> str:
        """Back-compat alias for output_dtype (or input_dtype if same)."""
        return self.output_dtype or self.input_dtype

    @property
    def in_spec(self) -> LowPrecSpec:
        return LOW_PREC_SPECS[self.input_dtype]

    @property
    def out_spec(self) -> LowPrecSpec:
        return LOW_PREC_SPECS[self.output_dtype or self.input_dtype]


# ------------------------------------------------------------------ 3. SymPy -> Arb & Native Float64 Evaluators

X_SYM = sp.Symbol("x", real=True)


class Log1p(sp.Function):
    """Native `log1p(z) = log(1 + z)` token preserving `torch.log1p` stability in Baseline 2a!"""
    nargs = 1

    def fdiff(self, argindex: int = 1) -> sp.Expr:
        return sp.Integer(1) / (sp.Integer(1) + self.args[0])


class Expm1(sp.Function):
    """Native `expm1(z) = exp(z) - 1` token preserving `torch.expm1` stability in Baseline 2a!"""
    nargs = 1

    def fdiff(self, argindex: int = 1) -> sp.Expr:
        return sp.exp(self.args[0])


def _sigmoid_sym(z: sp.Expr) -> sp.Expr:
    return sp.Integer(1) / (sp.Integer(1) + sp.exp(-z))


def _hardswish_sym(z: sp.Expr) -> sp.Expr:
    return sp.Piecewise(
        (sp.Integer(0), z <= -3),
        (z, z >= 3),
        (z * (z + 3) / 6, True),
    )


def _elu_sym(z: sp.Expr, alpha: sp.Expr = sp.Integer(1)) -> sp.Expr:
    return sp.Piecewise((z, z > 0), (alpha * Expm1(z), True))


def _selu_sym(z: sp.Expr) -> sp.Expr:
    alpha = sp.Rational(16732632423543772848170429916717, 10**31)
    scale = sp.Rational(10507009873554804934193349852946, 10**31)
    return scale * sp.Piecewise((z, z > 0), (alpha * Expm1(z), True))


def _logit_sym(z: sp.Expr) -> sp.Expr:
    return sp.log(z / (sp.Integer(1) - z))


def _softplus_sym(z: sp.Expr, beta: sp.Expr = sp.Integer(1), threshold: sp.Expr = sp.Integer(20)) -> sp.Expr:
    return sp.Piecewise((z, z * beta > threshold), (Log1p(sp.exp(beta * z)) / beta, True))


def _log_sigmoid_sym(z: sp.Expr) -> sp.Expr:
    return sp.Piecewise((-Log1p(sp.exp(-z)), z >= 0), (z - Log1p(sp.exp(z)), True))


def parse_contract_expr(expr_str: str) -> sp.Expr:
    """Parse contract formula string (or key in `FROZEN_CONTRACT_FORMULAS`) into exact SymPy."""
    if expr_str in FROZEN_CONTRACT_FORMULAS:
        expr_str = FROZEN_CONTRACT_FORMULAS[expr_str]
    ns: dict[str, Any] = {
        "x": X_SYM,
        "pi": sp.pi,
        "E": sp.E,
        "exp": sp.exp,
        "expm1": Expm1,
        "log": sp.log,
        "log1p": Log1p,
        "sqrt": sp.sqrt,
        "rsqrt": lambda z: 1 / sp.sqrt(z),
        "tanh": sp.tanh,
        "sinh": sp.sinh,
        "cosh": sp.cosh,
        "sin": sp.sin,
        "cos": sp.cos,
        "erf": sp.erf,
        "erfc": sp.erfc,
        "Abs": sp.Abs,
        "abs": sp.Abs,
        "Piecewise": sp.Piecewise,
        "sigmoid": _sigmoid_sym,
        "hardswish": _hardswish_sym,
        "elu": _elu_sym,
        "selu": _selu_sym,
        "logit": _logit_sym,
        "softplus": _softplus_sym,
        "log_sigmoid": _log_sigmoid_sym,
    }
    expr = sp.sympify(expr_str, locals=ns)
    if not isinstance(expr, sp.Expr):
        raise ValueError(f"Could not parse contract expression: {expr_str!r}")
    return expr


def _arb_from_fraction(fr: Fraction) -> flint.arb:
    return flint.arb(fr.numerator) / flint.arb(fr.denominator)


def _arb_sech2_safe(a: flint.arb) -> flint.arb:
    if not a.is_finite():
        return flint.arb(0)
    abs_a = abs(a)
    e = (-flint.arb(2) * abs_a).exp()
    d = flint.arb(1) + e
    return (flint.arb(4) * e) / (d * d)


def _arb_sigmoid_deriv_safe(a: flint.arb) -> flint.arb:
    if not a.is_finite():
        return flint.arb(0)
    abs_a = abs(a)
    e = (-abs_a).exp()
    d = flint.arb(1) + e
    return e / (d * d)


def _compile_arb_fn(expr: sp.Expr) -> Callable[[flint.arb, float], flint.arb]:
    """Compile SymPy AST ONCE into a direct Arb closure (exact `exp` — NO `> 1000 -> inf` clamp!)."""
    # Stable pattern: `1 - tanh(z)**2 = sech(z)^2`
    if isinstance(expr, sp.Add) and len(expr.args) == 2:
        a0, a1 = expr.args
        for c_one, c_neg in ((a0, a1), (a1, a0)):
            if c_one == sp.Integer(1) and isinstance(c_neg, sp.Mul) and len(c_neg.args) == 2:
                m0, m1 = c_neg.args
                if m0 == sp.Integer(-1) and isinstance(m1, sp.Pow) and m1.args[1] == sp.Integer(2) and isinstance(m1.args[0], sp.tanh):
                    inner = _compile_arb_fn(m1.args[0].args[0])
                    return lambda x_a, x_f, _in=inner: _arb_sech2_safe(_in(x_a, x_f))

    # Stable pattern: `exp(-z) / (1 + exp(-z))**2`
    if isinstance(expr, sp.Mul) and len(expr.args) == 2:
        m0, m1 = expr.args
        for e_part, p_part in ((m0, m1), (m1, m0)):
            if (
                isinstance(e_part, sp.exp)
                and isinstance(p_part, sp.Pow)
                and p_part.args[1] == sp.Integer(-2)
                and p_part.args[0] == sp.Integer(1) + e_part
            ):
                inner = _compile_arb_fn(-e_part.args[0])
                return lambda x_a, x_f, _in=inner: _arb_sigmoid_deriv_safe(_in(x_a, x_f))

    if expr is X_SYM:
        return lambda x_a, x_f: x_a
    if expr is sp.pi:
        return lambda x_a, x_f: flint.arb.pi()
    if expr is sp.E:
        return lambda x_a, x_f: flint.arb(1).exp()
    if isinstance(expr, sp.Integer):
        iv = int(expr)
        return lambda x_a, x_f, _v=iv: flint.arb(_v)
    if isinstance(expr, sp.Rational):
        p_i, q_i = int(expr.p), int(expr.q)
        return lambda x_a, x_f, _p=p_i, _q=q_i: flint.arb(_p) / flint.arb(_q)
    if isinstance(expr, sp.Float):
        s_v = str(expr)
        return lambda x_a, x_f, _s=s_v: flint.arb(_s)
    if isinstance(expr, Log1p):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).log1p()
    if isinstance(expr, Expm1):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).expm1()
    if isinstance(expr, sp.Add):
        fns = [_compile_arb_fn(a) for a in expr.args]
        def _add(x_a, x_f, _fns=fns):
            acc = _fns[0](x_a, x_f)
            for fn in _fns[1:]:
                acc = acc + fn(x_a, x_f)
            return acc
        return _add
    if isinstance(expr, sp.Mul):
        fns = [_compile_arb_fn(a) for a in expr.args]
        def _mul(x_a, x_f, _fns=fns):
            acc = _fns[0](x_a, x_f)
            for fn in _fns[1:]:
                acc = acc * fn(x_a, x_f)
            return acc
        return _mul
    if isinstance(expr, sp.Pow):
        b_fn = _compile_arb_fn(expr.args[0])
        expo = expr.args[1]
        if isinstance(expo, sp.Integer):
            ei = int(expo)
            if ei == -1:
                def _inv(x_a, x_f, _b=b_fn):
                    bv = _b(x_a, x_f)
                    if not bv.is_finite():
                        return flint.arb(0)
                    return flint.arb(1) / bv
                return _inv
            return lambda x_a, x_f, _b=b_fn, _e=ei: _b(x_a, x_f) ** _e
        if expo == sp.Rational(1, 2):
            return lambda x_a, x_f, _b=b_fn: _b(x_a, x_f).sqrt()
        if expo == sp.Rational(-1, 2):
            return lambda x_a, x_f, _b=b_fn: flint.arb(1) / _b(x_a, x_f).sqrt()
        e_fn = _compile_arb_fn(expo)
        return lambda x_a, x_f, _b=b_fn, _e=e_fn: _b(x_a, x_f) ** _e(x_a, x_f)
    if isinstance(expr, sp.Piecewise):
        branches = []
        for branch_e, cond in expr.args:
            bf = _compile_arb_fn(branch_e)
            if cond is sp.true or cond is True:
                branches.append((bf, lambda _xf: True))
            elif isinstance(cond, sp.StrictLessThan) and cond.lhs is X_SYM and cond.rhs.is_number:
                c = float(cond.rhs); branches.append((bf, lambda xf, _c=c: xf < _c))
            elif isinstance(cond, sp.LessThan) and cond.lhs is X_SYM and cond.rhs.is_number:
                c = float(cond.rhs); branches.append((bf, lambda xf, _c=c: xf <= _c))
            elif isinstance(cond, sp.StrictGreaterThan) and cond.lhs is X_SYM and cond.rhs.is_number:
                c = float(cond.rhs); branches.append((bf, lambda xf, _c=c: xf > _c))
            elif isinstance(cond, sp.GreaterThan) and cond.lhs is X_SYM and cond.rhs.is_number:
                c = float(cond.rhs); branches.append((bf, lambda xf, _c=c: xf >= _c))
            else:
                def _gen_cond(xf, _cond=cond):
                    fr = Fraction.from_float(xf)
                    sub = _cond.subs(X_SYM, sp.Rational(fr.numerator, fr.denominator))
                    return sub is sp.true or bool(sub) is True
                branches.append((bf, _gen_cond))
        def _pw(x_a, x_f, _br=branches):
            for bf, cf in _br:
                if cf(x_f):
                    return bf(x_a, x_f)
            return flint.arb("nan")
        return _pw
    if isinstance(expr, sp.exp):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).exp()
    if isinstance(expr, sp.log):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).log()
    if isinstance(expr, sp.tanh):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).tanh()
    if isinstance(expr, sp.sinh):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).sinh()
    if isinstance(expr, sp.cosh):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).cosh()
    if isinstance(expr, sp.sin):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).sin()
    if isinstance(expr, sp.cos):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).cos()
    if isinstance(expr, sp.erf):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).erf()
    if isinstance(expr, sp.erfc):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: _f(x_a, x_f).erfc()
    if isinstance(expr, sp.Abs):
        fn = _compile_arb_fn(expr.args[0])
        return lambda x_a, x_f, _f=fn: abs(_f(x_a, x_f))
    raise NotImplementedError(f"Unsupported SymPy node in compiled Arb evaluator: {type(expr)} ({expr})")


def _round_arb_ball_fast(
    val: flint.arb, spec: LowPrecSpec, overflow_mode: str = "ieee_nan"
) -> tuple[str, Fraction | None] | None:
    if not val.is_finite():
        s_val = str(val)
        if "nan" in s_val.lower() or "+/- inf" in s_val.lower():
            return None
        if s_val.strip().startswith("-inf"):
            return spec._overflow_result_fraction(-1, overflow_mode)
        if "inf" in s_val.lower():
            return spec._overflow_result_fraction(1, overflow_mode)
        return None
    ml, el = val.lower().man_exp()
    mh, eh = val.upper().man_exp()
    rl = spec.round_dyadic_rne(int(ml), int(el), overflow_mode=overflow_mode)
    rh = spec.round_dyadic_rne(int(mh), int(eh), overflow_mode=overflow_mode)
    if rl != rh:
        return None
    kind, m_r, e_r = rl
    if kind == "FINITE":
        return ("FINITE", Fraction(m_r) * (Fraction(2) ** e_r) if m_r != 0 else Fraction(0))
    if kind == "INF":
        return ("INF", Fraction(m_r))
    return ("NAN", None)


def _is_pure_rational_expr(expr: sp.Expr) -> bool:
    if expr is X_SYM or isinstance(expr, (sp.Integer, sp.Rational)):
        return True
    if isinstance(expr, (sp.Add, sp.Mul, sp.Abs)):
        return all(_is_pure_rational_expr(a) for a in expr.args)
    if isinstance(expr, sp.Pow):
        return isinstance(expr.args[1], sp.Integer) and _is_pure_rational_expr(expr.args[0])
    if isinstance(expr, sp.Piecewise):
        return all(_is_pure_rational_expr(be) for be, _ in expr.args)
    return False


def _eval_pure_rational_fraction(expr: sp.Expr, x_fr: Fraction) -> Fraction | None:
    if expr is X_SYM:
        return x_fr
    if isinstance(expr, sp.Integer):
        return Fraction(int(expr))
    if isinstance(expr, sp.Rational):
        return Fraction(int(expr.p), int(expr.q))
    if isinstance(expr, sp.Add):
        acc = Fraction(0)
        for a in expr.args:
            v = _eval_pure_rational_fraction(a, x_fr)
            if v is None:
                return None
            acc += v
        return acc
    if isinstance(expr, sp.Mul):
        acc = Fraction(1)
        for a in expr.args:
            v = _eval_pure_rational_fraction(a, x_fr)
            if v is None:
                return None
            acc *= v
        return acc
    if isinstance(expr, sp.Pow):
        b = _eval_pure_rational_fraction(expr.args[0], x_fr)
        e = int(expr.args[1])
        if b is None or (b == 0 and e < 0):
            return None
        return b ** e
    if isinstance(expr, sp.Abs):
        v = _eval_pure_rational_fraction(expr.args[0], x_fr)
        return abs(v) if v is not None else None
    if isinstance(expr, sp.Piecewise):
        xr = sp.Rational(x_fr.numerator, x_fr.denominator)
        for be, cond in expr.args:
            if cond is sp.true or cond is True:
                return _eval_pure_rational_fraction(be, x_fr)
            c_sub = cond.subs(X_SYM, xr)
            if c_sub is sp.true or bool(c_sub) is True:
                return _eval_pure_rational_fraction(be, x_fr)
        return None
    return None


def arb_eval_single_rounded(
    expr: sp.Expr,
    x_exact: Fraction,
    spec: LowPrecSpec,
    scale_factor: Fraction | None = None,
    overflow_mode: str = "ieee_nan",
    _compiled_fn: Callable[[flint.arb, float], flint.arb] | None = None,
    _prec_schedule: tuple[int, ...] = ESCALATION_PRECS,
) -> tuple[str, Fraction | None, int]:
    """Evaluate `expr(x_exact)` (* optional `scale_factor`) with precision escalation
    `256 -> 512 -> 1024 -> 2048` bits and exact single rounding to `spec`."""
    if _is_pure_rational_expr(expr):
        val_fr = _eval_pure_rational_fraction(expr, x_exact)
        if val_fr is None:
            return ("NAN", None, 256)
        if scale_factor is not None:
            val_fr = val_fr * scale_factor
        r_kind, r_val = spec.round_fraction_rne(val_fr, overflow_mode=overflow_mode)
        return (r_kind, r_val, 256)

    fn = _compiled_fn if _compiled_fn is not None else _compile_arb_fn(expr)
    xf = float(x_exact)
    prev_prec = flint.ctx.prec
    try:
        for prec in _prec_schedule:
            flint.ctx.prec = prec
            x_arb = flint.arb(xf) if (x_exact.denominator & (x_exact.denominator - 1)) == 0 else _arb_from_fraction(x_exact)
            val = fn(x_arb, xf)
            if scale_factor is not None:
                val = val * _arb_from_fraction(scale_factor)
            res = _round_arb_ball_fast(val, spec, overflow_mode=overflow_mode)
            if res is not None:
                return (res[0], res[1], prec)
        return ("UNRESOLVED", None, _prec_schedule[-1])
    finally:
        flint.ctx.prec = prev_prec


def _compile_torch_f64_fn(expr: sp.Expr) -> Callable[[torch.Tensor], torch.Tensor]:
    """Compile SymPy expression into a stable `torch.float64` reference (Baseline 2a — native `log1p`/`expm1`!)."""
    def _rec(e: sp.Expr, x: torch.Tensor) -> torch.Tensor:
        if isinstance(e, sp.Add) and len(e.args) == 2:
            a0, a1 = e.args
            for c_one, c_neg in ((a0, a1), (a1, a0)):
                if c_one == sp.Integer(1) and isinstance(c_neg, sp.Mul) and len(c_neg.args) == 2:
                    m0, m1 = c_neg.args
                    if m0 == sp.Integer(-1) and isinstance(m1, sp.Pow) and m1.args[1] == sp.Integer(2) and isinstance(m1.args[0], sp.tanh):
                        z = _rec(m1.args[0].args[0], x)
                        em = torch.exp(-2.0 * torch.abs(z))
                        return (4.0 * em) / ((1.0 + em) ** 2)
        if isinstance(e, sp.Mul) and len(e.args) == 2:
            m0, m1 = e.args
            for e_part, p_part in ((m0, m1), (m1, m0)):
                if (
                    isinstance(e_part, sp.exp)
                    and isinstance(p_part, sp.Pow)
                    and p_part.args[1] == sp.Integer(-2)
                    and p_part.args[0] == sp.Integer(1) + e_part
                ):
                    z = _rec(-e_part.args[0], x)
                    em = torch.exp(-torch.abs(z))
                    return em / ((1.0 + em) ** 2)
        if e is X_SYM:
            return x
        if e is sp.pi:
            return torch.full_like(x, math.pi)
        if e is sp.E:
            return torch.full_like(x, math.e)
        if isinstance(e, (sp.Integer, sp.Rational, sp.Float)):
            return torch.full_like(x, float(e))
        if isinstance(e, Log1p):
            return torch.log1p(_rec(e.args[0], x))
        if isinstance(e, Expm1):
            return torch.expm1(_rec(e.args[0], x))
        if isinstance(e, sp.Add):
            acc = _rec(e.args[0], x)
            for a in e.args[1:]:
                acc = acc + _rec(a, x)
            return acc
        if isinstance(e, sp.Mul):
            acc = _rec(e.args[0], x)
            for a in e.args[1:]:
                acc = acc * _rec(a, x)
            return acc
        if isinstance(e, sp.Pow):
            b, p = e.args
            bv = _rec(b, x)
            if p == sp.Integer(-1):
                return 1.0 / bv
            if p == sp.Rational(1, 2):
                return torch.sqrt(bv)
            if p == sp.Rational(-1, 2):
                return torch.rsqrt(bv)
            return torch.pow(bv, _rec(p, x))
        if isinstance(e, sp.Piecewise):
            out = torch.full_like(x, float("nan"))
            for branch_e, cond in reversed(e.args):
                bv = _rec(branch_e, x)
                if cond is sp.true or cond is True:
                    out = bv
                elif isinstance(cond, sp.StrictLessThan):
                    out = torch.where(_rec(cond.lhs, x) < _rec(cond.rhs, x), bv, out)
                elif isinstance(cond, sp.LessThan):
                    out = torch.where(_rec(cond.lhs, x) <= _rec(cond.rhs, x), bv, out)
                elif isinstance(cond, sp.StrictGreaterThan):
                    out = torch.where(_rec(cond.lhs, x) > _rec(cond.rhs, x), bv, out)
                elif isinstance(cond, sp.GreaterThan):
                    out = torch.where(_rec(cond.lhs, x) >= _rec(cond.rhs, x), bv, out)
                else:
                    raise NotImplementedError(f"Unsupported Piecewise cond in f64: {cond}")
            return out
        if isinstance(e, sp.exp): return torch.exp(_rec(e.args[0], x))
        if isinstance(e, sp.log): return torch.log(_rec(e.args[0], x))
        if isinstance(e, sp.tanh): return torch.tanh(_rec(e.args[0], x))
        if isinstance(e, sp.sinh): return torch.sinh(_rec(e.args[0], x))
        if isinstance(e, sp.cosh): return torch.cosh(_rec(e.args[0], x))
        if isinstance(e, sp.sin): return torch.sin(_rec(e.args[0], x))
        if isinstance(e, sp.cos): return torch.cos(_rec(e.args[0], x))
        if isinstance(e, sp.erf): return torch.erf(_rec(e.args[0], x))
        if isinstance(e, sp.erfc): return torch.erfc(_rec(e.args[0], x))
        if isinstance(e, sp.Abs): return torch.abs(_rec(e.args[0], x))
        raise NotImplementedError(f"Unsupported SymPy node in torch.float64 evaluator: {type(e)} ({e})")

    return lambda x: _rec(expr, x)


def _cast_f64_to_spec(t64: torch.Tensor, spec: LowPrecSpec, overflow_mode: str) -> torch.Tensor:
    """Cast float64 reference tensor to `spec`, honoring `fp8_overflow_mode` (`ieee_nan` vs `saturate`)."""
    if overflow_mode == "saturate":
        mf = float(spec.max_finite)
        t64 = torch.clamp(t64, -mf, mf)
    return t64.to(spec.torch_dtype)


# ------------------------------------------------------------------ 4. Exhaustive Input Generation & Reference Caching

def exhaustive_in_contract_inputs(
    contract: KernelContract, device: str = "cpu"
) -> tuple[torch.Tensor, torch.Tensor]:
    """Generate ALL finite in-contract bit patterns for `contract.input_dtype` respecting `|x| <= max_abs_x`."""
    in_spec = contract.in_spec
    raw_all = torch.arange(in_spec.n_bit_patterns, dtype=torch.int32).to(in_spec.raw_uint_dtype)
    vals_all = raw_all.view(in_spec.torch_dtype)
    f64 = vals_all.to(torch.float64)
    mask = torch.isfinite(f64) & (f64.abs() <= contract.max_abs_x)
    if contract.domain is not None:
        lo, hi = contract.domain
        mask = mask & ((f64 > lo) if contract.domain_open_lo else (f64 >= lo))
        mask = mask & ((f64 < hi) if contract.domain_open_hi else (f64 <= hi))
    raw_sel = raw_all[mask].contiguous()
    x_sel = vals_all[mask].contiguous().to(device)
    return x_sel, raw_sel


def _tensor_elem_to_state(v_f64: float) -> tuple[str, Fraction | None]:
    if math.isnan(v_f64):
        return ("NAN", None)
    if math.isinf(v_f64):
        return ("INF", Fraction(1 if v_f64 > 0 else -1))
    return ("FINITE", Fraction.from_float(v_f64))


def _check_single_point(
    x_f64: float,
    out_state: tuple[str, Fraction | None],
    ref_state: tuple[str, Fraction | None],
    out_spec: LowPrecSpec,
    rtol: float,
    atol: float,
    allow_ftz: bool,
    b3_max_abs_x: float | None,
    is_backward: bool = False,
    *,
    _atol_fr: Fraction | None = None,
    _rtol_fr: Fraction | None = None,
    _emin_fr: Fraction | None = None,
) -> tuple[str | None, float]:
    """Classify a single point against B1, B2, B3/B4.
    CRITICAL COMMIT A2 FIX: B2 (wrong sign / wrong limit) is NEVER exempted on `|x| > 20`!
    """
    o_kind, o_val = out_state
    r_kind, r_val = ref_state

    # B1: Spurious NaN or Inf when correctly rounded target-dtype result is finite!
    if r_kind == "FINITE" and o_kind != "FINITE":
        return ("B4" if is_backward else "B1", float("inf"))

    # B2: Infinite reference vs finite output or wrong infinity sign
    if r_kind == "INF":
        if o_kind != "INF" or o_val != r_val:
            return ("B4" if is_backward else "B2", float("inf"))
        return (None, 0.0)

    # B2: NaN reference (e.g., e4m3fn ieee_nan overflow) vs non-NaN output
    if r_kind == "NAN":
        if o_kind != "NAN":
            return ("B4" if is_backward else "B2", float("inf"))
        return (None, 0.0)

    assert o_val is not None and r_val is not None

    # Non-bug: documented subnormal flush-to-zero
    emin_fr = _emin_fr if _emin_fr is not None else (Fraction(2) ** out_spec.emin)
    if allow_ftz and o_val == 0 and abs(r_val) < emin_fr:
        return (None, float(abs(r_val)))

    atol_fr = _atol_fr if _atol_fr is not None else Fraction(str(atol))
    rtol_fr = _rtol_fr if _rtol_fr is not None else Fraction(str(rtol))
    err = abs(o_val - r_val)
    tol = atol_fr + rtol_fr * abs(r_val)

    # B2 (NEVER EXEMPTED ABOVE |x| > 20!): Wrong sign on non-zero output outside atol rounding ball around 0
    if r_val != 0 and o_val != 0 and ((r_val > 0) != (o_val > 0)) and abs(r_val) > atol_fr:
        return ("B4" if is_backward else "B2", float(err))

    # B2 (NEVER EXEMPTED ABOVE |x| > 20!): Wrong zero vs large non-zero limit (> max(atol, 1e-3) and |x| > 20)
    if (b3_max_abs_x is not None) and (abs(x_f64) > b3_max_abs_x):
        # Even in saturation zone |x| > 20, a wrong limit (off by > 50% when |ref| > atol, or zero when |ref| >= 1) is B2!
        if abs(r_val) > atol_fr and err > max(tol, abs(r_val) / 2):
            return ("B4" if is_backward else "B2", float(err))
        return (None, float(err))

    # B3 (or B4 for backward): Exceeds pre-existing contract tolerance
    if err > tol:
        return ("B4" if is_backward else "B3", float(err))

    return (None, float(err))


# In-process + optional disk Arb reference table cache (D5)
_ARB_TABLE_MEM_CACHE: dict[str, tuple[list[tuple[str, Fraction | None]], list[float | None], int]] = {}


def _get_or_compute_arb_ref_table(
    expr: sp.Expr,
    expr_key: str,
    x_f64_list: list[float],
    in_spec: LowPrecSpec,
    out_spec: LowPrecSpec,
    scale_fr: Fraction | None,
    overflow_mode: str,
    cache_dir: Path | None,
) -> tuple[list[tuple[str, Fraction | None]], list[float | None], int]:
    """Compute (or load cached) exact single-rounded Arb reference table for `expr` over `x_f64_list`."""
    sig_raw = json.dumps({
        "expr": expr_key,
        "in_dt": in_spec.name,
        "out_dt": out_spec.name,
        "ovf": overflow_mode,
        "scale": str(scale_fr),
        "n": len(x_f64_list),
        "x0": x_f64_list[0] if x_f64_list else None,
        "x1": x_f64_list[-1] if x_f64_list else None,
    }, sort_keys=True)
    key = hashlib.sha256(sig_raw.encode()).hexdigest()[:24]

    if key in _ARB_TABLE_MEM_CACHE:
        return _ARB_TABLE_MEM_CACHE[key]

    disk_p = (cache_dir / f"arb_ref_{key}.json") if cache_dir is not None else None
    if disk_p is not None and disk_p.exists():
        d = json.loads(disk_p.read_text())
        table = [
            (k, Fraction(n, den) if n is not None else None)
            for k, n, den in d["rows"]
        ]
        f64_fast = [float(v) if (k == "FINITE" and v is not None) else None for k, v in table]
        res = (table, f64_fast, int(d["max_prec"]))
        _ARB_TABLE_MEM_CACHE[key] = res
        return res

    compiled = _compile_arb_fn(expr)
    scale_arb = _arb_from_fraction(scale_fr) if scale_fr is not None else None
    prev_prec = flint.ctx.prec
    flint.ctx.prec = 256
    max_prec = 256
    table: list[tuple[str, Fraction | None]] = []
    try:
        for xf in x_f64_list:
            val256 = compiled(flint.arb(xf), xf)
            if scale_arb is not None:
                val256 = val256 * scale_arb
            fast_r = _round_arb_ball_fast(val256, out_spec, overflow_mode=overflow_mode)
            if fast_r is not None:
                table.append(fast_r)
            else:
                rk, rv, pu = arb_eval_single_rounded(
                    expr, Fraction.from_float(xf), out_spec,
                    scale_factor=scale_fr, overflow_mode=overflow_mode, _compiled_fn=compiled,
                )
                flint.ctx.prec = 256
                if pu > max_prec:
                    max_prec = pu
                table.append((rk, rv))
    finally:
        flint.ctx.prec = prev_prec

    f64_fast = [float(v) if (k == "FINITE" and v is not None) else None for k, v in table]
    res = (table, f64_fast, max_prec)
    _ARB_TABLE_MEM_CACHE[key] = res
    if disk_p is not None:
        disk_p.parent.mkdir(parents=True, exist_ok=True)
        ser = {
            "max_prec": max_prec,
            "rows": [
                [k, (v.numerator if v is not None else None), (v.denominator if v is not None else None)]
                for k, v in table
            ],
        }
        disk_p.write_text(json.dumps(ser))
    return res


def _is_clean_strided_rejection(exc: Exception) -> bool:
    """D6: Cleanly detect kernels that refuse non-contiguous/strided inputs (not a crash/bug!)."""
    if not isinstance(exc, (ValueError, RuntimeError, AssertionError)):
        return False
    msg = str(exc).lower()
    return ("contiguous" in msg) or ("stride" in msg)


# ------------------------------------------------------------------ 5. Main Adapter Entrypoint

def verify_compiled_kernel(
    kernel_fn: Callable[..., torch.Tensor],
    contract: KernelContract,
    *,
    oracle: Literal["arb", "torch_float64"] = "arb",
    device: str = "cpu",
    bwd_kernel_fn: Callable[..., torch.Tensor] | None = None,
    reference_backend_fn: Callable[..., torch.Tensor] | None = None,
    save_bits_path: Path | None = None,
    cache_dir: Path | None = None,
) -> dict[str, Any]:
    """Audit a compiled 1-input or 2-input (`act(a) * b`) PyTorch/Triton/CUDA kernel."""
    t0 = time.perf_counter()
    in_spec = contract.in_spec
    out_spec = contract.out_spec
    expr = parse_contract_expr(contract.expr_str)
    base_scale_fr = Fraction(str(contract.fixed_scale)) if contract.fixed_scale is not None else Fraction(1)
    slices: tuple[float, ...] = contract.b_slices if contract.is_two_input else (1.0,)

    x_dev, raw_in_cpu = exhaustive_in_contract_inputs(contract, device=device)
    x_f64_list = x_dev.detach().to("cpu").to(torch.float64).tolist()
    raw_in_list = raw_in_cpu.tolist()

    unresolved_points: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    b5_notes: list[str] = []
    max_abs_err = 0.0
    max_prec_used = 256
    recorded_slices: list[dict[str, Any]] = []
    recorded_bwd_slices: list[dict[str, Any]] = []

    # Helper to invoke 1-input vs 2-input kernel cleanly
    def _call_fwd(fn: Callable[..., torch.Tensor], a: torch.Tensor, b_val: float) -> torch.Tensor:
        if contract.is_two_input:
            b_t = torch.full_like(a, b_val)
            return fn(a, b_t)
        return fn(a)

    # ---------------- Forward Sweep Across Slices ----------------
    for b_val in slices:
        eff_scale_fr = base_scale_fr * Fraction.from_float(float(b_val)) if contract.is_two_input else (
            base_scale_fr if contract.fixed_scale is not None else None
        )
        try:
            with torch.no_grad():
                y_dev = _call_fwd(kernel_fn, x_dev, b_val)
            if not isinstance(y_dev, torch.Tensor) or y_dev.shape != x_dev.shape:
                raise RuntimeError(f"Kernel output shape/type mismatch: {type(y_dev)} {getattr(y_dev, 'shape', None)}")
            if y_dev.dtype != out_spec.torch_dtype:
                raise RuntimeError(f"Kernel output dtype {y_dev.dtype} != contract output_dtype {out_spec.torch_dtype}")
            y_cpu = y_dev.detach().to("cpu").contiguous()
            raw_out_cpu = y_cpu.view(out_spec.raw_uint_dtype)
        except Exception as exc:
            return {
                "verdict": "CRASH",
                "oracle": oracle,
                "contract": contract.name,
                "input_dtype": contract.input_dtype,
                "output_dtype": out_spec.name,
                "error": f"{type(exc).__name__}: {exc}",
                "traceback": traceback.format_exc()[-600:],
                "wall_s": round(time.perf_counter() - t0, 3),
            }

        y_f64_list = y_cpu.to(torch.float64).tolist()
        raw_out_list = raw_out_cpu.tolist()

        if oracle == "arb":
            ref_table, ref_f64_fast, mp = _get_or_compute_arb_ref_table(
                expr, str(expr), x_f64_list, in_spec, out_spec, eff_scale_fr,
                contract.fp8_overflow_mode, cache_dir,
            )
            if mp > max_prec_used:
                max_prec_used = mp
            ref_states = ref_table
        elif oracle == "torch_float64":
            f64_fn = _compile_torch_f64_fn(expr)
            x_t64 = torch.tensor(x_f64_list, dtype=torch.float64)
            with torch.no_grad():
                ref_t64 = f64_fn(x_t64)
                if eff_scale_fr is not None:
                    ref_t64 = ref_t64 * float(eff_scale_fr)
                ref_cast = _cast_f64_to_spec(ref_t64, out_spec, contract.fp8_overflow_mode).to(torch.float64).tolist()
            ref_states = [_tensor_elem_to_state(rf) for rf in ref_cast]
            ref_f64_fast = [rf if math.isfinite(rf) else None for rf in ref_cast]
        else:
            raise ValueError(f"Unknown oracle: {oracle!r}")

        if save_bits_path is not None:
            recorded_slices.append({
                "b_val": b_val,
                "scale_str": str(eff_scale_fr) if eff_scale_fr is not None else None,
                "raw_in": raw_in_cpu,
                "raw_out": raw_out_cpu,
                "arb_refs": [
                    [k, (v.numerator if v is not None else None), (v.denominator if v is not None else None)]
                    for k, v in ref_states
                ] if oracle == "arb" else None,
            })

        fwd_atol_fr = Fraction(str(contract.atol))
        fwd_rtol_fr = Fraction(str(contract.rtol))
        out_emin_fr = Fraction(2) ** out_spec.emin
        for idx, (xf, yf, r_state, rf_fast) in enumerate(zip(x_f64_list, y_f64_list, ref_states, ref_f64_fast)):
            # Exact mathematically-identical fast-path: finite low-prec outputs are exact in float64
            if rf_fast is not None and yf == rf_fast:
                continue
            r_kind, r_val = r_state
            if r_kind == "UNRESOLVED":
                unresolved_points.append({"stage": "forward", "b_val": b_val, "x_hex": hex(raw_in_list[idx]), "x_f64": xf})
                continue
            bug_cls, aerr = _check_single_point(
                xf, _tensor_elem_to_state(yf), (r_kind, r_val), out_spec,
                contract.rtol, contract.atol, contract.allow_ftz, contract.b3_max_abs_x,
                is_backward=False, _atol_fr=fwd_atol_fr, _rtol_fr=fwd_rtol_fr, _emin_fr=out_emin_fr,
            )
            if math.isfinite(aerr) and aerr > max_abs_err:
                max_abs_err = aerr
            if bug_cls is not None and len(failures) < 25:
                failures.append({
                    "stage": "forward",
                    "b_val": b_val,
                    "bug_class": bug_cls,
                    "x_hex": hex(raw_in_list[idx]),
                    "x_f64": xf,
                    "out_hex": hex(raw_out_list[idx]),
                    "out_f64": yf,
                    "ref_kind": r_kind,
                    "ref_f64": float(r_val) if r_val is not None else None,
                    "abs_err": aerr,
                })

        # ---------------- B4: Backward Check (da only for two-input; D1 grad_out=16384!) ----------------
        if contract.check_backward:
            bwd_expr = parse_contract_expr(contract.bwd_expr_str) if contract.bwd_expr_str else sp.diff(expr, X_SYM)
            b_rtol = contract.bwd_rtol if contract.bwd_rtol is not None else contract.rtol
            b_atol = contract.bwd_atol if contract.bwd_atol is not None else contract.atol
            b_rtol_fr = Fraction(str(b_rtol))
            in_emin_fr = Fraction(2) ** in_spec.emin
            grad_outs = fixed_grad_out_values(out_spec)
            try:
                for g_val in grad_outs:
                    g_t = torch.full((len(x_dev),), g_val, dtype=out_spec.torch_dtype, device=device)
                    if bwd_kernel_fn is not None:
                        with torch.no_grad():
                            if contract.is_two_input:
                                gx_dev = bwd_kernel_fn(x_dev, torch.full_like(x_dev, b_val), g_t)
                            else:
                                gx_dev = bwd_kernel_fn(x_dev, g_t)
                    else:
                        a_req = x_dev.detach().clone().requires_grad_(True)
                        if contract.is_two_input:
                            b_t = torch.full_like(a_req, b_val)
                            y_req = kernel_fn(a_req, b_t)
                        else:
                            y_req = kernel_fn(a_req)
                        y_req.backward(g_t)
                        gx_dev = a_req.grad
                    gx_cpu = gx_dev.detach().to("cpu").contiguous()
                    gx_f64_list = gx_cpu.to(torch.float64).tolist()
                    gx_raw_cpu = gx_cpu.view(in_spec.raw_uint_dtype)
                    gx_raw_list = gx_raw_cpu.tolist()

                    g_f64 = float(g_t[0].to(torch.float64).item())
                    bwd_scale_fr = Fraction.from_float(g_f64) * (eff_scale_fr if eff_scale_fr is not None else Fraction(1))
                    # GPT Blocker #5: scale bwd_atol ONLY if upstream contract specifies per-unit-grad tolerance!
                    eff_b_atol = (b_atol * max(1.0, abs(g_f64))) if contract.bwd_atol_per_unit_grad else b_atol
                    eff_b_atol_fr = Fraction(str(eff_b_atol))

                    if oracle == "arb":
                        bref_table, bref_f64_fast, bmp = _get_or_compute_arb_ref_table(
                            bwd_expr, f"bwd:{bwd_expr}", x_f64_list, in_spec, in_spec, bwd_scale_fr,
                            contract.fp8_overflow_mode, cache_dir,
                        )
                        if bmp > max_prec_used:
                            max_prec_used = bmp
                        bref_states = bref_table
                    else:
                        bwd_f64_fn = _compile_torch_f64_fn(bwd_expr)
                        x_t64 = torch.tensor(x_f64_list, dtype=torch.float64)
                        with torch.no_grad():
                            rb = _cast_f64_to_spec(bwd_f64_fn(x_t64) * float(bwd_scale_fr), in_spec, contract.fp8_overflow_mode)
                        rb_list = rb.to(torch.float64).tolist()
                        bref_states = [_tensor_elem_to_state(rf) for rf in rb_list]
                        bref_f64_fast = [rf if math.isfinite(rf) else None for rf in rb_list]

                    if save_bits_path is not None:
                        recorded_bwd_slices.append({
                            "b_val": b_val,
                            "grad_out": g_val,
                            "bwd_expr_str": str(bwd_expr),
                            "scale_str": str(bwd_scale_fr),
                            "raw_in": raw_in_cpu,
                            "raw_out": gx_raw_cpu,
                            "arb_refs": [
                                [k, (v.numerator if v is not None else None), (v.denominator if v is not None else None)]
                                for k, v in bref_states
                            ] if oracle == "arb" else None,
                        })

                    for idx, (xf, gxf, br_state, br_fast) in enumerate(zip(x_f64_list, gx_f64_list, bref_states, bref_f64_fast)):
                        if br_fast is not None and gxf == br_fast:
                            continue
                        rk, rv = br_state
                        if rk == "UNRESOLVED":
                            unresolved_points.append({"stage": "backward", "b_val": b_val, "grad_out": g_val, "x_hex": hex(raw_in_list[idx])})
                            continue
                        bug_cls, aerr = _check_single_point(
                            xf, _tensor_elem_to_state(gxf), (rk, rv), in_spec,
                            b_rtol, eff_b_atol, contract.allow_ftz, contract.b3_max_abs_x,
                            is_backward=True, _atol_fr=eff_b_atol_fr, _rtol_fr=b_rtol_fr, _emin_fr=in_emin_fr,
                        )
                        if bug_cls is not None and len(failures) < 25:
                            failures.append({
                                "stage": "backward",
                                "b_val": b_val,
                                "grad_out": g_val,
                                "bug_class": "B4",
                                "x_hex": hex(raw_in_list[idx]),
                                "x_f64": xf,
                                "out_hex": hex(gx_raw_list[idx]),
                                "out_f64": gxf,
                                "ref_kind": rk,
                                "ref_f64": float(rv) if rv is not None else None,
                                "abs_err": aerr,
                            })
            except Exception as exc:
                return {
                    "verdict": "CRASH",
                    "oracle": oracle,
                    "contract": contract.name,
                    "input_dtype": contract.input_dtype,
                    "output_dtype": out_spec.name,
                    "error": f"Backward B4 crash: {type(exc).__name__}: {exc}",
                    "wall_s": round(time.perf_counter() - t0, 3),
                }

        # ---------------- B5: Layout / Odd-Tail / Cross-Backend Parity (D6: B5_UNSUPPORTED!) ----------------
        if contract.check_b5_layouts and len(x_dev) >= 16:
            try:
                for n_tail in ODD_TAIL_SIZES:
                    sub = x_dev[: min(n_tail, len(x_dev))].contiguous()
                    with torch.no_grad():
                        y_sub = _call_fwd(kernel_fn, sub, b_val).detach().to("cpu")
                    y_ref_sub = y_cpu[: len(sub)]
                    if not torch.equal(y_sub.view(out_spec.raw_uint_dtype), y_ref_sub.view(out_spec.raw_uint_dtype)):
                        if not torch.allclose(y_sub.to(torch.float64), y_ref_sub.to(torch.float64), rtol=contract.rtol, atol=contract.atol, equal_nan=True):
                            if len(failures) < 25:
                                failures.append({"stage": f"b5_odd_tail_{n_tail}", "b_val": b_val, "bug_class": "B5", "detail": f"Odd-tail N={n_tail} disagreed"})
                for label, sl in (("misaligned_1", slice(1, None)), ("strided_2", slice(None, None, 2))):
                    x_sl = x_dev[sl]
                    try:
                        with torch.no_grad():
                            y_sl = _call_fwd(kernel_fn, x_sl, b_val).detach().to("cpu")
                    except Exception as sl_exc:
                        if _is_clean_strided_rejection(sl_exc):
                            b5_notes.append(f"B5_UNSUPPORTED:{label}")
                            continue
                        raise
                    y_ref_sl = y_cpu[sl]
                    if not torch.allclose(y_sl.to(torch.float64), y_ref_sl.to(torch.float64), rtol=contract.rtol, atol=contract.atol, equal_nan=True):
                        if len(failures) < 25:
                            failures.append({"stage": f"b5_{label}", "b_val": b_val, "bug_class": "B5", "detail": f"Layout {label} disagreed"})
                if reference_backend_fn is not None:
                    with torch.no_grad():
                        y_other = _call_fwd(reference_backend_fn, x_dev, b_val).detach().to("cpu")
                    if not torch.allclose(y_cpu.to(torch.float64), y_other.to(torch.float64), rtol=contract.rtol, atol=contract.atol, equal_nan=True):
                        if len(failures) < 25:
                            failures.append({"stage": "b5_cross_backend", "b_val": b_val, "bug_class": "B5", "detail": "Cross-backend disagreed"})
            except Exception as exc:
                return {
                    "verdict": "CRASH",
                    "oracle": oracle,
                    "contract": contract.name,
                    "input_dtype": contract.input_dtype,
                    "output_dtype": out_spec.name,
                    "error": f"Layout B5 crash: {type(exc).__name__}: {exc}",
                    "wall_s": round(time.perf_counter() - t0, 3),
                }

    if save_bits_path is not None:
        save_bits_path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "input_dtype": contract.input_dtype,
                "output_dtype": out_spec.name,
                "fp8_overflow_mode": contract.fp8_overflow_mode,
                "expr_str": contract.expr_str,
                "forward_slices": recorded_slices,
                "backward_slices": recorded_bwd_slices,
            },
            save_bits_path,
        )

    if failures:
        verdict = "FAIL"
    elif unresolved_points:
        verdict = "UNRESOLVED"
    else:
        verdict = "PASS"

    return {
        "verdict": verdict,
        "oracle": oracle,
        "contract": contract.name,
        "input_dtype": contract.input_dtype,
        "output_dtype": out_spec.name,
        "fp8_overflow_mode": contract.fp8_overflow_mode,
        "is_two_input": contract.is_two_input,
        "n_inputs_per_slice": len(x_f64_list),
        "n_slices": len(slices),
        "b4_backward_checked": contract.check_backward,
        "b5_layouts_checked": contract.check_b5_layouts,
        "b5_notes": sorted(set(b5_notes)),
        "max_arb_prec_bits": max_prec_used if oracle == "arb" else None,
        "max_abs_err": max_abs_err,
        "n_failures_recorded": len(failures),
        "bug_classes_found": sorted({f["bug_class"] for f in failures}),
        "n_unresolved": len(unresolved_points),
        "failures_sample": failures[:5],
        "unresolved_sample": unresolved_points[:5],
        "wall_s": round(time.perf_counter() - t0, 3),
    }
