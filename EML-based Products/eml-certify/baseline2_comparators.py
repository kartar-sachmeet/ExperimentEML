"""Baseline 2 Comparators (`baseline2_comparators.py` — Commit A2 Amended).

Commit A2 Role Split (Claude D4 + GPT Blockers #7/#8):
  1. **Baseline 2a (`equal_scope_float64` — Primary Comparator for Rules 5–6):**
     Runs the EXACT SAME `verify_compiled_kernel` adapter (same inputs, two-input slices,
     native `torch.log1p` / `torch.expm1`, B1–B5 checks), changing ONLY `oracle="torch_float64"`.
  2. **Baseline 2b (`independent_mpfr` — Oracle Cross-Check Only):**
     Independent `gmpy2` (`MPFR 4.2.2`, 256-bit precision) checker that replays BOTH forward
     AND backward recorded raw bits from `save_bits_path` and directly cross-checks Arb's
     recorded reference values against MPFR! If Arb and MPFR disagree on ANY resolved point,
     returns `oracle_disagreement_void = True` (voiding findings on that point under Rule 1!).
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import time
from typing import Any, Callable

import gmpy2
import sympy as sp
import torch

from kernel_adapter import (
    Expm1,
    KernelContract,
    LOW_PREC_SPECS,
    Log1p,
    X_SYM,
    parse_contract_expr,
    verify_compiled_kernel,
)


# ------------------------------------------------------------------ Baseline 2a: Equal-Scope Stable float64

def run_baseline2a_float64(
    kernel_fn: Callable[..., torch.Tensor],
    contract: KernelContract,
    *,
    device: str = "cpu",
    bwd_kernel_fn: Callable[..., torch.Tensor] | None = None,
    reference_backend_fn: Callable[..., torch.Tensor] | None = None,
) -> dict[str, Any]:
    """Run Baseline 2a: identical adapter to `eml-certify`, swapping ONLY Arb -> stable `torch.float64`."""
    return verify_compiled_kernel(
        kernel_fn,
        contract,
        oracle="torch_float64",
        device=device,
        bwd_kernel_fn=bwd_kernel_fn,
        reference_backend_fn=reference_backend_fn,
    )


# ------------------------------------------------------------------ Baseline 2b: Independent MPFR 4.2.2 Oracle Cross-Check

def _eval_sympy_mpfr(expr: sp.Expr, x_m: Any, x_exact: Fraction) -> Any:
    """Independent MPFR 4.2.2 evaluator (zero `flint.arb` code; exact `exp`, native `log1p`/`expm1`!)."""
    if expr is X_SYM:
        return x_m
    if expr is sp.pi:
        return gmpy2.const_pi()
    if expr is sp.E:
        return gmpy2.exp(gmpy2.mpfr(1))
    if isinstance(expr, sp.Integer):
        return gmpy2.mpfr(int(expr))
    if isinstance(expr, sp.Rational):
        return gmpy2.mpfr(int(expr.p)) / gmpy2.mpfr(int(expr.q))
    if isinstance(expr, sp.Float):
        return gmpy2.mpfr(str(expr))
    if isinstance(expr, Log1p):
        return gmpy2.log1p(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, Expm1):
        return gmpy2.expm1(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.Add):
        acc = gmpy2.mpfr(0)
        for a in expr.args:
            acc = acc + _eval_sympy_mpfr(a, x_m, x_exact)
        return acc
    if isinstance(expr, sp.Mul):
        acc = gmpy2.mpfr(1)
        for a in expr.args:
            acc = acc * _eval_sympy_mpfr(a, x_m, x_exact)
        return acc
    if isinstance(expr, sp.Pow):
        b, p = expr.args
        bv = _eval_sympy_mpfr(b, x_m, x_exact)
        if p == sp.Integer(-1):
            return gmpy2.mpfr(1) / bv
        if p == sp.Rational(1, 2):
            return gmpy2.sqrt(bv)
        if p == sp.Rational(-1, 2):
            return gmpy2.mpfr(1) / gmpy2.sqrt(bv)
        return bv ** _eval_sympy_mpfr(p, x_m, x_exact)
    if isinstance(expr, sp.Piecewise):
        xr = sp.Rational(x_exact.numerator, x_exact.denominator)
        for branch_e, cond in expr.args:
            if cond is sp.true or cond is True:
                return _eval_sympy_mpfr(branch_e, x_m, x_exact)
            c_sub = cond.subs(X_SYM, xr)
            if c_sub is sp.true or bool(c_sub) is True:
                return _eval_sympy_mpfr(branch_e, x_m, x_exact)
        return gmpy2.nan()
    if isinstance(expr, sp.exp): return gmpy2.exp(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.log): return gmpy2.log(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.tanh): return gmpy2.tanh(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.sinh): return gmpy2.sinh(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.cosh): return gmpy2.cosh(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.sin): return gmpy2.sin(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.cos): return gmpy2.cos(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.erf): return gmpy2.erf(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.erfc): return gmpy2.erfc(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    if isinstance(expr, sp.Abs): return abs(_eval_sympy_mpfr(expr.args[0], x_m, x_exact))
    raise NotImplementedError(f"Unsupported SymPy node in MPFR evaluator: {type(expr)} ({expr})")


def _mpfr_to_exact_fraction(v: Any) -> tuple[str, Fraction | None]:
    if gmpy2.is_nan(v):
        return ("NAN", None)
    if gmpy2.is_infinite(v):
        return ("INF", Fraction(1 if v > 0 else -1))
    if v == 0:
        return ("FINITE", Fraction(0))
    m, e = v.as_mantissa_exp()
    return ("FINITE", Fraction(int(m)) * (Fraction(2) ** int(e)))


def _decode_arb_ref_row(row: list[Any]) -> tuple[str, Fraction | None]:
    k, n, d = row
    return (str(k), Fraction(int(n), int(d)) if n is not None else None)


def cross_check_arb_vs_mpfr(
    saved_bits_path: Path,
    *,
    prec_bits: int = 256,
) -> dict[str, Any]:
    """D4 Oracle Cross-Check: independently recompute EVERY forward & backward recorded reference
    value using MPFR 4.2.2 and compare against Arb's recorded rounded reference.
    If Arb and MPFR disagree on ANY resolved value -> `oracle_disagreement_void = True`!
    """
    t0 = time.perf_counter()
    blob = torch.load(saved_bits_path, weights_only=False)
    in_spec = LOW_PREC_SPECS[blob["input_dtype"]]
    out_spec = LOW_PREC_SPECS[blob["output_dtype"]]
    ovf = blob["fp8_overflow_mode"]
    fwd_expr = parse_contract_expr(blob["expr_str"])

    disagreements: list[dict[str, Any]] = []
    n_checked = 0
    n_escalated_resolved = 0

    def _mpfr_eval_rounded(
        expr: sp.Expr, x_fr: Fraction, scale_fr: Fraction | None, target_spec: Any, prec: int
    ) -> tuple[str, Fraction | None]:
        with gmpy2.context(gmpy2.get_context(), precision=prec):
            x_m = gmpy2.mpfr(x_fr.numerator) / gmpy2.mpfr(x_fr.denominator)
            val_m = _eval_sympy_mpfr(expr, x_m, x_fr)
            if scale_fr is not None:
                sm = gmpy2.mpfr(scale_fr.numerator) / gmpy2.mpfr(scale_fr.denominator)
                val_m = val_m * sm
            mk, mfr = _mpfr_to_exact_fraction(val_m)
            if mk == "FINITE" and mfr is not None:
                return target_spec.round_fraction_rne(mfr, overflow_mode=ovf)
            if mk == "INF":
                return target_spec._overflow_result_fraction(int(mfr), ovf)
            return ("NAN", None)

    def _check_slice(stage: str, expr: sp.Expr, target_spec: Any, sl: dict[str, Any]) -> None:
        nonlocal n_checked, n_escalated_resolved
        arb_refs = sl.get("arb_refs")
        if arb_refs is None:
            return
        scale_str = sl.get("scale_str")
        scale_fr = Fraction(scale_str) if scale_str else None
        scale_m = gmpy2.mpfr(scale_fr.numerator) / gmpy2.mpfr(scale_fr.denominator) if scale_fr is not None else None
        x_f64 = sl["raw_in"].view(in_spec.torch_dtype).to(torch.float64).tolist()
        rin = sl["raw_in"].tolist()
        for idx, (xf, arb_row) in enumerate(zip(x_f64, arb_refs)):
            arb_state = _decode_arb_ref_row(arb_row)
            if arb_state[0] == "UNRESOLVED":
                continue
            n_checked += 1
            x_fr = Fraction.from_float(xf)
            x_m = gmpy2.mpfr(x_fr.numerator) / gmpy2.mpfr(x_fr.denominator)
            val_m = _eval_sympy_mpfr(expr, x_m, x_fr)
            if scale_m is not None:
                val_m = val_m * scale_m
            mk, mfr = _mpfr_to_exact_fraction(val_m)
            if mk == "FINITE" and mfr is not None:
                mpfr_state = target_spec.round_fraction_rne(mfr, overflow_mode=ovf)
            elif mk == "INF":
                mpfr_state = target_spec._overflow_result_fraction(int(mfr), ovf)
            else:
                mpfr_state = ("NAN", None)

            if mpfr_state != arb_state:
                # Re-evaluate at higher MPFR precision (512 -> 1024 -> 2048b) to rule out fixed-256b
                # MPFR double-rounding on deep Table-Maker's Dilemma midpoints (e.g. tanh(3*2^-133)*0.5)!
                resolved_match = False
                for hi_prec in (512, 1024, 2048):
                    if hi_prec <= prec_bits:
                        continue
                    mpfr_hi = _mpfr_eval_rounded(expr, x_fr, scale_fr, target_spec, hi_prec)
                    mpfr_state = mpfr_hi
                    if mpfr_hi == arb_state:
                        resolved_match = True
                        n_escalated_resolved += 1
                        break
                if (not resolved_match) and len(disagreements) < 20:
                    disagreements.append({
                        "stage": stage,
                        "x_hex": hex(rin[idx]),
                        "x_f64": xf,
                        "arb_state": (arb_state[0], str(arb_state[1])),
                        "mpfr_state": (mpfr_state[0], str(mpfr_state[1])),
                    })

    ctx = gmpy2.context(gmpy2.get_context(), precision=prec_bits)
    with ctx:
        for sl in blob.get("forward_slices", []):
            _check_slice("forward", fwd_expr, out_spec, sl)
        for sl in blob.get("backward_slices", []):
            bwd_expr = parse_contract_expr(sl["bwd_expr_str"])
            _check_slice("backward", bwd_expr, in_spec, sl)

    return {
        "oracle_cross_check": f"mpfr_{gmpy2.mpfr_version()}_{prec_bits}b_escalating_to_2048b",
        "n_points_cross_checked": n_checked,
        "n_mpfr_256b_double_rounding_resolved_at_higher_prec": n_escalated_resolved,
        "n_disagreements": len(disagreements),
        "oracle_disagreement_void": len(disagreements) > 0,
        "disagreements_sample": disagreements[:5],
        "wall_s": round(time.perf_counter() - t0, 3),
    }
