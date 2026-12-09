"""Commit A2 Test Suite — Strictly Disjoint Development Set ONLY!

ZERO Phase 1 kernels (`gelu`, `silu`, `mish`, `softplus`, `log_sigmoid`, `rsqrt`, `exp`,
`expm1`, `log1p`, `geglu`, `swiglu`) and ZERO mined commits are touched here.

Tests ONLY the frozen disjoint dev-set activations from `seeds.json`:
  `tanh`, `sigmoid`, `elu`, `selu`, `hardswish`, `erfc`, `logit`, `tanh_mul_b`
plus Commit A2 synthetic blocker regressions:
  - GPT Blocker #1: B2 wrong-sign (`-32` vs `+32` at `rtol=0, atol=0`) NEVER exempted for `|x| > 20`!
  - GPT Blocker #3: `log(1 + exp(x)) - x` at `x = 1024` resolves cleanly to exact `0.0` (0 `UNRESOLVED`)!
  - GPT Blocker #4: `bf16 -> fp8_e4m3fn` overflow tested under BOTH `"ieee_nan"` and `"saturate"`!
  - GPT Blocker #6 + D3: Baseline 1 `NOT_RUN` / `CRASH` / `MISSED` & `randn(sigma = 1.0)`!
  - Claude D2: Two-input `tanh(a) * b` (`b in (1.0, -1.0, 0.5)`, forward + `da` backward)!
  - Claude D4: Baseline 2b (`MPFR 4.2.2`) forward + backward oracle cross-check (`0` disagreements)!
  - Claude D5: Arb disk reference table caching (`cache_dir`) warm CI speedup!
  - Claude D6: Clean strided-input rejection records `B5_UNSUPPORTED` (never `CRASH`/`FAIL`)!
  - Full ALL-ARM (`Arb` + `B2a float64` + `B2b MPFR cross-check` + `B1`) 1+1 synthetic plumbing pilot!
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import sys
import tempfile

import pytest
import torch
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from baseline1_upstream_and_random import evaluate_pair_baseline1
from baseline2_comparators import cross_check_arb_vs_mpfr, run_baseline2a_float64
from kernel_adapter import (
    Expm1,
    KernelContract,
    LOW_PREC_SPECS,
    Log1p,
    _compile_torch_f64_fn,
    arb_eval_single_rounded,
    parse_contract_expr,
    verify_compiled_kernel,
)
from score_audit import evaluate_audit


def _fp32_acc_tanh_bwd(x: torch.Tensor, grad_out: torch.Tensor) -> torch.Tensor:
    """Clean FP32-accumulated backward reference for bf16/fp16 tanh (avoids bf16 1-y^2 cancellation)."""
    xf = x.to(torch.float32)
    gf = grad_out.to(torch.float32)
    em = torch.exp(-2.0 * torch.abs(xf))
    sech2 = (4.0 * em) / ((1.0 + em) ** 2)
    return (sech2 * gf).to(x.dtype)


def _fp32_acc_sigmoid_bwd(x: torch.Tensor, grad_out: torch.Tensor) -> torch.Tensor:
    xf = x.to(torch.float32)
    gf = grad_out.to(torch.float32)
    em = torch.exp(-torch.abs(xf))
    ds = em / ((1.0 + em) ** 2)
    return (ds * gf).to(x.dtype)


# ------------------------------------------------------------------ 1. All 7 Disjoint 1-Input Dev-Set Activations

@pytest.mark.parametrize(
    "name,expr_str,fn,bwd_fn,dtype,domain,open_lo,open_hi,rtol,atol,bwd_rtol,bwd_atol,check_bwd",
    [
        ("dev_tanh_bf16", "tanh(x)", torch.tanh, _fp32_acc_tanh_bwd, "bf16", None, False, False, 1.6e-2, 1e-5, 1.6e-2, 1e-2, True),
        ("dev_tanh_fp16", "tanh(x)", torch.tanh, _fp32_acc_tanh_bwd, "fp16", None, False, False, 1e-3, 1e-5, 1e-3, 1e-3, True),
        ("dev_sigmoid_bf16", "sigmoid(x)", torch.sigmoid, _fp32_acc_sigmoid_bwd, "bf16", None, False, False, 1.6e-2, 1e-5, 1.6e-2, 1e-2, True),
        ("dev_elu_bf16", "elu(x)", F.elu, None, "bf16", (-20.0, 20.0), False, False, 1.6e-2, 1e-5, 1.6e-2, 1e-2, True),
        ("dev_selu_bf16", "selu(x)", F.selu, None, "bf16", (-20.0, 20.0), False, False, 1.6e-2, 1e-5, None, None, False),
        ("dev_hardswish_bf16", "hardswish(x)", F.hardswish, None, "bf16", (-20.0, 20.0), False, False, 1.6e-2, 1e-5, None, None, False),
        ("dev_erfc_bf16", "erfc(x)", torch.special.erfc, None, "bf16", (-10.0, 10.0), False, False, 1.6e-2, 1e-5, None, None, False),
        ("dev_logit_bf16", "logit(x)", torch.logit, None, "bf16", (0.01, 0.99), False, False, 1.6e-2, 4e-2, None, None, False),
    ],
)
def test_devset_clean_kernels_pass_arb_and_b2a(
    name, expr_str, fn, bwd_fn, dtype, domain, open_lo, open_hi, rtol, atol, bwd_rtol, bwd_atol, check_bwd
) -> None:
    c = KernelContract(
        name=name,
        expr_str=expr_str,
        input_dtype=dtype,
        rtol=rtol,
        atol=atol,
        bwd_rtol=bwd_rtol,
        bwd_atol=bwd_atol,
        domain=domain,
        domain_open_lo=open_lo,
        domain_open_hi=open_hi,
        check_backward=check_bwd,
        bwd_atol_per_unit_grad=False,
        check_b5_layouts=True,
    )
    res_arb = verify_compiled_kernel(fn, c, oracle="arb", device="cpu", bwd_kernel_fn=bwd_fn)
    assert res_arb["verdict"] == "PASS", f"Arb failed on {name}: {res_arb}"
    assert res_arb["wall_s"] <= 60.0, f"Exceeded 60s CI budget on {name}: {res_arb['wall_s']}s"

    res_f64 = run_baseline2a_float64(fn, c, device="cpu", bwd_kernel_fn=bwd_fn)
    assert res_f64["verdict"] == "PASS", f"B2a float64 failed on {name}: {res_f64}"


# ------------------------------------------------------------------ 2. GPT Blocker #1: B2 Wrong Sign at |x| > 20!

def test_gpt_blocker1_b2_wrong_sign_never_exempted_above_20() -> None:
    """Exact GPT repro: exact `+32`, kernel outputs `-32` at `rtol=0, atol=0`, `b3_max_abs_x=20.0`.
    MUST FAIL with B2 (NEVER silently skipped because `|x| > 20`)!"""
    c = KernelContract(
        name="gpt_blocker1_wrong_sign_32",
        expr_str="x",
        input_dtype="bf16",
        rtol=0.0,
        atol=0.0,
        b3_max_abs_x=20.0,
        check_backward=False,
        check_b5_layouts=False,
    )

    def flipped_at_32(x: torch.Tensor) -> torch.Tensor:
        return torch.where(x == 32.0, -x, x)

    res_arb = verify_compiled_kernel(flipped_at_32, c, oracle="arb")
    assert res_arb["verdict"] == "FAIL", f"Expected FAIL on wrong sign at x=32: {res_arb}"
    assert "B2" in res_arb["bug_classes_found"]

    res_f64 = run_baseline2a_float64(flipped_at_32, c)
    assert res_f64["verdict"] == "FAIL"
    assert "B2" in res_f64["bug_classes_found"]


# ------------------------------------------------------------------ 3. GPT Blocker #3: Arb exp() up to 65504!

def test_gpt_blocker3_log_1_plus_exp_minus_x_at_1024_resolves_cleanly() -> None:
    """Exact GPT repro: `log(1 + exp(x)) - x` at `x = 1024` MUST resolve cleanly to `0.0` at 256 bits
    (zero `UNRESOLVED`, zero Arb-vs-MPFR disagreements)!"""
    c = KernelContract(
        name="gpt_blocker3_large_exp_cancel",
        expr_str="log(1 + exp(x)) - x",
        input_dtype="bf16",
        rtol=0.0,
        atol=0.0,
        domain=(512.0, 2048.0),
        b3_max_abs_x=None,
        check_backward=False,
        check_b5_layouts=False,
    )

    def exact_zero(x: torch.Tensor) -> torch.Tensor:
        return torch.zeros_like(x)

    with tempfile.TemporaryDirectory() as td:
        bits_p = Path(td) / "exp1024_bits.pt"
        res = verify_compiled_kernel(exact_zero, c, oracle="arb", save_bits_path=bits_p)
        assert res["verdict"] == "PASS", f"Expected clean PASS at x=1024: {res}"
        assert res["n_unresolved"] == 0
        assert res["max_arb_prec_bits"] == 256

        mpfr_chk = cross_check_arb_vs_mpfr(bits_p)
        assert mpfr_chk["n_points_cross_checked"] > 0
        assert mpfr_chk["oracle_disagreement_void"] is False, f"MPFR disagreed: {mpfr_chk}"


# ------------------------------------------------------------------ 4. GPT Blocker #4: bf16 -> fp8_e4m3fn Overflow Modes!

def test_gpt_blocker4_bf16_to_fp8_e4m3fn_both_overflow_modes() -> None:
    """Verify separate `input_dtype='bf16'`, `output_dtype='fp8_e4m3fn'` under BOTH
    `fp8_overflow_mode='ieee_nan'` and `fp8_overflow_mode='saturate'`, plus MPFR cross-check!"""
    spec_out = LOW_PREC_SPECS["fp8_e4m3fn"]

    def ieee_nan_cast(x: torch.Tensor) -> torch.Tensor:
        # PyTorch's native bf16 -> fp8_e4m3fn cast saturates on some backends; build explicit IEEE NaN (>448 -> NaN)
        xf = x.to(torch.float32)
        out = torch.where(xf.abs() > 464.0, torch.full_like(xf, float("nan")), xf)
        return out.to(spec_out.torch_dtype)

    def saturating_cast(x: torch.Tensor) -> torch.Tensor:
        return torch.clamp(x.to(torch.float32), -448.0, 448.0).to(spec_out.torch_dtype)

    c_nan = KernelContract(
        name="dev_bf16_to_fp8_e4m3fn_ieee_nan",
        expr_str="x",
        input_dtype="bf16",
        output_dtype="fp8_e4m3fn",
        fp8_overflow_mode="ieee_nan",
        rtol=0.0,
        atol=0.0,
        b3_max_abs_x=None,
        check_backward=False,
        check_b5_layouts=True,
    )
    c_sat = KernelContract(
        name="dev_bf16_to_fp8_e4m3fn_saturate",
        expr_str="x",
        input_dtype="bf16",
        output_dtype="fp8_e4m3fn",
        fp8_overflow_mode="saturate",
        rtol=0.0,
        atol=0.0,
        b3_max_abs_x=None,
        check_backward=False,
        check_b5_layouts=True,
    )

    with tempfile.TemporaryDirectory() as td:
        p_nan = Path(td) / "nan_bits.pt"
        p_sat = Path(td) / "sat_bits.pt"

        # Under ieee_nan: ieee_nan_cast PASSES, saturating_cast FAILS with B2 (finite where NaN expected)
        r_nan_ok = verify_compiled_kernel(ieee_nan_cast, c_nan, oracle="arb", save_bits_path=p_nan)
        assert r_nan_ok["verdict"] == "PASS", f"ieee_nan_cast failed: {r_nan_ok}"
        r_nan_bad = verify_compiled_kernel(saturating_cast, c_nan, oracle="arb")
        assert r_nan_bad["verdict"] == "FAIL" and "B2" in r_nan_bad["bug_classes_found"]
        assert cross_check_arb_vs_mpfr(p_nan)["oracle_disagreement_void"] is False

        # Under saturate: saturating_cast PASSES, ieee_nan_cast FAILS with B1 (spurious NaN where 448 expected)
        r_sat_ok = verify_compiled_kernel(saturating_cast, c_sat, oracle="arb", save_bits_path=p_sat)
        assert r_sat_ok["verdict"] == "PASS", f"saturating_cast failed: {r_sat_ok}"
        r_sat_bad = verify_compiled_kernel(ieee_nan_cast, c_sat, oracle="arb")
        assert r_sat_bad["verdict"] == "FAIL" and "B1" in r_sat_bad["bug_classes_found"]
        assert cross_check_arb_vs_mpfr(p_sat)["oracle_disagreement_void"] is False

        # Baseline 2a agrees on both!
        assert run_baseline2a_float64(saturating_cast, c_sat)["verdict"] == "PASS"


# ------------------------------------------------------------------ 5. Claude D2 Two-Input `tanh(a) * b` + D5 Warm Cache!

def test_claude_d2_two_input_and_d5_warm_cache_and_mpfr_bwd() -> None:
    """Verify two-input `tanh(a) * b` across `b in (1.0, -1.0, 0.5)` forward + `da` backward,
    MPFR forward+backward oracle cross-check, planted B4 backward bug detection, and D5 warm cache!"""
    c = KernelContract(
        name="dev_tanh_mul_b_bf16",
        expr_str="tanh(x)",
        input_dtype="bf16",
        rtol=1.6e-2,
        atol=1e-5,
        bwd_rtol=1.6e-2,
        bwd_atol=1e-2,
        domain=(-8.0, 8.0),
        is_two_input=True,
        check_backward=True,
        check_b5_layouts=True,
    )

    def fwd_good(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
        return (torch.tanh(a.to(torch.float32)) * b.to(torch.float32)).to(a.dtype)

    def bwd_good_da(a: torch.Tensor, b: torch.Tensor, g: torch.Tensor) -> torch.Tensor:
        af, bf, gf = a.to(torch.float32), b.to(torch.float32), g.to(torch.float32)
        em = torch.exp(-2.0 * torch.abs(af))
        sech2 = (4.0 * em) / ((1.0 + em) ** 2)
        return (sech2 * bf * gf).to(a.dtype)

    def bwd_buggy_da(a: torch.Tensor, b: torch.Tensor, g: torch.Tensor) -> torch.Tensor:
        # Bug: drops sign of `b` (`abs(b)` instead of `b`) -> fails on slice `b = -1.0`!
        return bwd_good_da(a, torch.abs(b), g)

    with tempfile.TemporaryDirectory() as td:
        cache_p = Path(td) / "arb_cache"
        bits_p = Path(td) / "two_input_bits.pt"

        res_cold = verify_compiled_kernel(
            fwd_good, c, oracle="arb", bwd_kernel_fn=bwd_good_da, save_bits_path=bits_p, cache_dir=cache_p
        )
        assert res_cold["verdict"] == "PASS", f"Two-input Arb failed: {res_cold}"
        assert res_cold["n_slices"] == 3
        assert len(list(cache_p.glob("arb_ref_*.json"))) >= 3

        # Warm cached run must be fast (< 5s, well under 60s CI budget)
        res_warm = verify_compiled_kernel(
            fwd_good, c, oracle="arb", bwd_kernel_fn=bwd_good_da, cache_dir=cache_p
        )
        assert res_warm["verdict"] == "PASS"
        assert res_warm["wall_s"] < 5.0

        # Baseline 2a float64 passes cleanly
        res_f64 = run_baseline2a_float64(fwd_good, c, bwd_kernel_fn=bwd_good_da)
        assert res_f64["verdict"] == "PASS", f"Two-input B2a failed: {res_f64}"

        # Baseline 2b MPFR cross-checks BOTH forward AND backward slices with 0 disagreements!
        mpfr_chk = cross_check_arb_vs_mpfr(bits_p)
        assert mpfr_chk["n_points_cross_checked"] > 1000
        assert mpfr_chk["oracle_disagreement_void"] is False, f"Two-input MPFR disagreed: {mpfr_chk}"

        # Planted B4 bug on b=-1.0 slice caught!
        res_bad = verify_compiled_kernel(fwd_good, c, oracle="arb", bwd_kernel_fn=bwd_buggy_da, cache_dir=cache_p)
        assert res_bad["verdict"] == "FAIL"
        assert "B4" in res_bad["bug_classes_found"]


# ------------------------------------------------------------------ 6. Claude D6: Clean Strided Rejection -> B5_UNSUPPORTED!

def test_claude_d6_strided_rejection_records_b5_unsupported_not_crash() -> None:
    """Kernels that cleanly reject non-contiguous/strided inputs must record `B5_UNSUPPORTED`
    and NOT `CRASH` or `FAIL`!"""
    c = KernelContract(
        name="dev_contiguous_only_tanh",
        expr_str="tanh(x)",
        input_dtype="bf16",
        rtol=1.6e-2,
        atol=1e-5,
        domain=(-4.0, 4.0),
        check_backward=False,
        check_b5_layouts=True,
    )

    def contiguous_only_tanh(x: torch.Tensor) -> torch.Tensor:
        if not x.is_contiguous():
            raise ValueError("Input tensor must be contiguous (strided tensors unsupported)")
        return torch.tanh(x)

    res = verify_compiled_kernel(contiguous_only_tanh, c, oracle="arb")
    assert res["verdict"] == "PASS", f"Expected PASS with B5_UNSUPPORTED, got {res}"
    assert "B5_UNSUPPORTED:strided_2" in res["b5_notes"]


# ------------------------------------------------------------------ 7. Planted Bug Suite (B1, B2, B3, B4, B5) + GPT Blocker #6 B1 Status!

def test_planted_b1_and_baseline1_upstream_status_semantics() -> None:
    """Plant subtle B1 NaN at x == -128.0 on bf16 tanh.
    Verify `upstream_test_fn=None` -> `NOT_RUN` (NEVER `MISSED`!), exception -> `CRASH`,
    and passing upstream test -> `MISSED` + `random_20seed` (randn(sigma=1)) misses 0/20!"""
    c = KernelContract(
        name="planted_b1_tanh_extreme_nan",
        expr_str="tanh(x)",
        input_dtype="bf16",
        rtol=1.6e-2,
        atol=1e-5,
        check_backward=False,
        check_b5_layouts=False,
    )

    def buggy_tanh(x: torch.Tensor) -> torch.Tensor:
        out = torch.tanh(x)
        return torch.where(x == -128.0, torch.full_like(out, float("nan")), out)

    res_bad = verify_compiled_kernel(buggy_tanh, c, oracle="arb")
    res_good = verify_compiled_kernel(torch.tanh, c, oracle="arb")
    assert res_bad["verdict"] == "FAIL" and "B1" in res_bad["bug_classes_found"]
    assert res_good["verdict"] == "PASS"

    # None -> NOT_RUN -> missed_by_baseline1 MUST be False!
    b1_none = evaluate_pair_baseline1(buggy_tanh, torch.tanh, c, upstream_test_fn=None)
    assert b1_none["b1_upstream_status"] == "NOT_RUN"
    assert b1_none["random_20seed_pair_detections"] == 0
    assert b1_none["missed_by_baseline1"] is False

    # Exception -> CRASH -> missed_by_baseline1 MUST be False!
    def crashing_upstream(_fn):
        raise RuntimeError("pytest collection error")

    b1_crash = evaluate_pair_baseline1(buggy_tanh, torch.tanh, c, upstream_test_fn=crashing_upstream)
    assert b1_crash["b1_upstream_status"] == "CRASH"
    assert b1_crash["missed_by_baseline1"] is False

    # Passing upstream test (tests only [-2, 2]) -> MISSED -> missed_by_baseline1 True!
    def passing_upstream(fn):
        x = torch.linspace(-2.0, 2.0, 16, dtype=torch.bfloat16)
        return bool(torch.isfinite(fn(x)).all().item())

    b1_missed = evaluate_pair_baseline1(buggy_tanh, torch.tanh, c, upstream_test_fn=passing_upstream)
    assert b1_missed["b1_upstream_status"] == "MISSED"
    assert b1_missed["missed_by_baseline1"] is True


def test_planted_b3_b4_b5_bugs() -> None:
    # B3 tolerance spike
    c_b3 = KernelContract(
        name="planted_b3_elu_spike",
        expr_str="elu(x)",
        input_dtype="bf16",
        rtol=1.6e-2,
        atol=1e-5,
        domain=(-10.0, 10.0),
        check_b5_layouts=False,
    )

    def buggy_elu(x: torch.Tensor) -> torch.Tensor:
        out = F.elu(x)
        return torch.where((x > 7.5) & (x < 7.7), out + 0.5, out)

    r_b3 = verify_compiled_kernel(buggy_elu, c_b3, oracle="arb")
    assert r_b3["verdict"] == "FAIL" and "B3" in r_b3["bug_classes_found"]

    # B4 backward derivative bug
    c_b4 = KernelContract(
        name="planted_b4_sigmoid_bwd",
        expr_str="sigmoid(x)",
        input_dtype="bf16",
        rtol=1.6e-2,
        atol=1e-5,
        domain=(-6.0, 6.0),
        check_backward=True,
        check_b5_layouts=False,
    )

    def buggy_bwd(x: torch.Tensor, grad_out: torch.Tensor) -> torch.Tensor:
        return torch.sigmoid(x) * grad_out  # Missing *(1 - sigmoid(x))

    r_b4 = verify_compiled_kernel(torch.sigmoid, c_b4, oracle="arb", bwd_kernel_fn=buggy_bwd)
    assert r_b4["verdict"] == "FAIL" and "B4" in r_b4["bug_classes_found"]

    # B5 odd-tail layout bug
    c_b5 = KernelContract(
        name="planted_b5_odd_tail",
        expr_str="tanh(x)",
        input_dtype="bf16",
        rtol=1.6e-2,
        atol=1e-5,
        domain=(-4.0, 4.0),
        check_backward=False,
        check_b5_layouts=True,
    )

    def odd_tail_bug(x: torch.Tensor) -> torch.Tensor:
        out = torch.tanh(x).clone()
        if x.numel() % 2 == 1:
            out[-1] = -out[-1] + 2.0
        return out

    r_b5 = verify_compiled_kernel(odd_tail_bug, c_b5, oracle="arb")
    assert r_b5["verdict"] == "FAIL" and "B5" in r_b5["bug_classes_found"]


# ------------------------------------------------------------------ 8. Arb Precision Escalation & Exact Midpoint

def test_arb_precision_escalation_and_exact_midpoint() -> None:
    spec = LOW_PREC_SPECS["bf16"]
    expr = parse_contract_expr("x + 1/256")
    kind, val, prec = arb_eval_single_rounded(expr, Fraction(1), spec)
    assert kind == "FINITE" and val == Fraction(1) and prec == 256

    expr_straddle = parse_contract_expr("tanh(0) + 1 + 1/256 + 0*x + 1e-30*tanh(x)")
    k_u, v_u, p_u = arb_eval_single_rounded(expr_straddle, Fraction(1), spec, _prec_schedule=(16, 32))
    assert k_u == "UNRESOLVED" and v_u is None and p_u == 32


def test_gpt_blocker7_native_log1p_expm1_float64_precision() -> None:
    """Verify `parse_contract_expr` keeps native `Log1p` / `Expm1` tokens so Baseline 2a
    (`torch_float64`) calls `torch.log1p`/`torch.expm1` directly without catastrophic cancellation!"""
    e_l = parse_contract_expr("log1p(x)")
    e_e = parse_contract_expr("expm1(x)")
    assert isinstance(e_l, Log1p)
    assert isinstance(e_e, Expm1)
    x_tiny = torch.tensor([1e-12, -1e-12, 1e-16], dtype=torch.float64)
    torch.testing.assert_close(_compile_torch_f64_fn(e_l)(x_tiny), torch.log1p(x_tiny), rtol=0.0, atol=0.0)
    torch.testing.assert_close(_compile_torch_f64_fn(e_e)(x_tiny), torch.expm1(x_tiny), rtol=0.0, atol=0.0)


# ------------------------------------------------------------------ 9. Full ALL-ARM 1+1 Synthetic Plumbing Pilot!

def test_all_arm_1plus1_synthetic_plumbing_pilot_end_to_end() -> None:
    """Runs 1 synthetic bug/fix pair + 1 accepted-change control pair through ALL FOUR ARMS:
      - `eml-certify` (Arb),
      - `Baseline 1` (`upstream_tests` + `random_20seed` randn(1)),
      - `Baseline 2a` (`equal_scope_float64`),
      - `Baseline 2b` (`independent_mpfr` oracle cross-check),
    and scores the payload through `score_audit.py`!"""
    c_tanh = KernelContract(
        name="pilot_tanh",
        expr_str="tanh(x)",
        input_dtype="bf16",
        rtol=1.6e-2,
        atol=1e-5,
        domain=(-8.0, 8.0),
        check_backward=False,
        check_b5_layouts=True,
    )

    def bug_tanh(x: torch.Tensor) -> torch.Tensor:
        out = torch.tanh(x)
        return torch.where(x == 7.75, torch.full_like(out, float("nan")), out)

    def alt_accepted_tanh(x: torch.Tensor) -> torch.Tensor:
        return (2.0 * torch.sigmoid(2.0 * x.to(torch.float32)) - 1.0).to(torch.bfloat16)

    with tempfile.TemporaryDirectory() as td:
        b_bad_p = Path(td) / "bad.pt"
        b_good_p = Path(td) / "good.pt"
        b_ctrl_p = Path(td) / "ctrl.pt"

        # Arm 1: eml-certify (Arb)
        r_bad = verify_compiled_kernel(bug_tanh, c_tanh, oracle="arb", save_bits_path=b_bad_p)
        r_good = verify_compiled_kernel(torch.tanh, c_tanh, oracle="arb", save_bits_path=b_good_p)
        r_ctrl_a = verify_compiled_kernel(torch.tanh, c_tanh, oracle="arb")
        r_ctrl_b = verify_compiled_kernel(alt_accepted_tanh, c_tanh, oracle="arb", save_bits_path=b_ctrl_p)
        assert r_bad["verdict"] == "FAIL" and r_good["verdict"] == "PASS"
        assert r_ctrl_a["verdict"] == "PASS" and r_ctrl_b["verdict"] == "PASS"

        # Arm 2: Baseline 2a (equal-scope float64)
        f64_bad = run_baseline2a_float64(bug_tanh, c_tanh)
        f64_good = run_baseline2a_float64(torch.tanh, c_tanh)
        f64_ctrl = run_baseline2a_float64(alt_accepted_tanh, c_tanh)
        assert f64_bad["verdict"] == "FAIL" and f64_good["verdict"] == "PASS" and f64_ctrl["verdict"] == "PASS"

        # Arm 3: Baseline 2b (MPFR 4.2.2 oracle cross-check on all recorded bits)
        mpfr_disagree = any(
            cross_check_arb_vs_mpfr(p)["oracle_disagreement_void"]
            for p in (b_bad_p, b_good_p, b_ctrl_p)
        )
        assert mpfr_disagree is False

        # Arm 4: Baseline 1 (upstream test + 20-seed randn(sigma=1))
        b1 = evaluate_pair_baseline1(
            bug_tanh, torch.tanh, c_tanh,
            upstream_test_fn=lambda fn: bool(torch.isfinite(fn(torch.linspace(-2, 2, 16, dtype=torch.bfloat16))).all()),
        )
        assert b1["b1_upstream_status"] == "MISSED"
        assert b1["random_20seed_pair_detections"] == 0

        # Wire into hardened `score_audit.py` -> Rule 2 (1+1 < 10+5) cleanly!
        pilot_payload = {
            "integrity": {
                "blinded": True,
                "curator_attestation_present": True,
                "voided": False,
                "oracle_arb_mpfr_disagreement": mpfr_disagree,
            },
            "phase0": {
                "bug_pairs": [
                    {
                        "pair_id": "pair_01",
                        "bad_verdict": r_bad["verdict"],
                        "good_verdict": r_good["verdict"],
                        "max_wall_s_per_dtype": max(r_bad["wall_s"], r_good["wall_s"], 0.001),
                    }
                ],
                "control_pairs": [
                    {
                        "pair_id": "pair_02",
                        "side_a_verdict": r_ctrl_a["verdict"],
                        "side_b_verdict": r_ctrl_b["verdict"],
                        "max_wall_s_per_dtype": max(r_ctrl_a["wall_s"], r_ctrl_b["wall_s"], 0.001),
                    }
                ],
            },
        }
        scored = evaluate_audit(pilot_payload)
        assert scored["rule_triggered"] == "Rule 2"
        assert scored["phase0"]["bug_pairs_detected"] == 1
        assert scored["phase0"]["ctrl_false_positives"] == 0
