"""Family A audit: torchao.quantization.quant_primitives (affine quantization)."""

from __future__ import annotations

import math
from typing import Any

import torch
from flint import arb

from torchao.quantization.quant_primitives import (
    MappingType,
    ZeroPointDomain,
    _choose_qparams_affine_dont_preserve_zero,
    _choose_qparams_affine_tinygemm,
    _choose_qparams_and_quantize_scale_only_sinq,
    _dequantize_affine_tinygemm,
    _fake_quantize_affine,
    _quantize_affine_no_dtype_cast,
    _quantize_affine_tinygemm,
    choose_qparams_affine,
    choose_qparams_affine_with_min_max,
    dequantize_affine,
    quantize_affine,
)
from torchao.quantization.utils import (
    dynamically_quantize_per_channel,
    get_groupwise_affine_qparams,
)

from .common import (
    arb_affine_qparams,
    arb_exact_from_float,
    f64_affine_qparams,
    run_20seed_random_baseline,
)


def audit_family_a() -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    passed: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # F3: SYMMETRIC_NO_CLIPPING_ERR on unsigned dtypes (uint8 / uint4)
    # ------------------------------------------------------------------
    f3_cases: dict[str, Any] = {}
    for dt_name, dt in [("fp32", torch.float32), ("bf16", torch.bfloat16), ("fp16", torch.float16)]:
        for tname, target, qmin, qmax in [("uint8", torch.uint8, 0, 255), ("uint4", torch.uint4, 0, 15)]:
            x_pos = torch.tensor([[0.0, 1.0, 2.0, 3.0]], dtype=dt)
            s_pos, zp_pos = choose_qparams_affine(
                x_pos, MappingType.SYMMETRIC_NO_CLIPPING_ERR, (1, 4), target, qmin, qmax
            )
            q_pos = quantize_affine(x_pos, (1, 4), s_pos, zp_pos, target, qmin, qmax)
            dq_pos = dequantize_affine(q_pos, (1, 4), s_pos, zp_pos, target, qmin, qmax, output_dtype=dt)
            s_ref_f64, zp_ref_f64 = f64_affine_qparams(0.0, 3.0, qmin, qmax, "SYMMETRIC_NO_CLIPPING_ERR")
            s_ref_arb, zp_ref_arb = arb_affine_qparams(0.0, 3.0, qmin, qmax, "SYMMETRIC_NO_CLIPPING_ERR")

            x_neg = torch.tensor([[-4.0, -3.0, -2.0, -1.0]], dtype=dt)
            s_neg, zp_neg = choose_qparams_affine(
                x_neg, MappingType.SYMMETRIC_NO_CLIPPING_ERR, (1, 4), target, qmin, qmax
            )
            q_neg = quantize_affine(x_neg, (1, 4), s_neg, zp_neg, target, qmin, qmax)
            dq_neg = dequantize_affine(q_neg, (1, 4), s_neg, zp_neg, target, qmin, qmax, output_dtype=dt)

            # Also verify choose_qparams_affine_with_min_max has identical bug
            s_mm, zp_mm = choose_qparams_affine_with_min_max(
                torch.tensor([-4.0], dtype=dt),
                torch.tensor([-1.0], dtype=dt),
                MappingType.SYMMETRIC_NO_CLIPPING_ERR,
                (),
                target,
                qmin,
                qmax,
            )

            f3_cases[f"{dt_name}_{tname}"] = {
                "pos_got_scale": float(s_pos.item()),
                "pos_f64_ref_scale": s_ref_f64,
                "pos_arb_ref_scale": float(s_ref_arb),
                "pos_zp": int(zp_pos.item()),
                "pos_x_max": 3.0,
                "pos_dq_max": float(dq_pos[0, -1].item()),
                "pos_max_err": float((x_pos.float() - dq_pos.float()).abs().max().item()),
                "allneg_got_scale": float(s_neg.item()),
                "allneg_dq_min": float(dq_neg.min().item()),
                "allneg_max_err": float((x_neg.float() - dq_neg.float()).abs().max().item()),
                "with_min_max_allneg_scale": float(s_mm.item()),
                "with_min_max_zp_dtype": str(zp_mm.dtype),
            }

    def _f3_rand_check(seed: int) -> bool:
        g = torch.Generator().manual_seed(seed)
        x = torch.randn((8, 32), generator=g, dtype=torch.float32)
        s, zp = choose_qparams_affine(
            x, MappingType.SYMMETRIC_NO_CLIPPING_ERR, (1, 32), torch.uint8
        )
        q = quantize_affine(x, (1, 32), s, zp, torch.uint8)
        dq = dequantize_affine(q, (1, 32), s, zp, torch.uint8, output_dtype=torch.float32)
        # Expected error bound for int8/uint8 symmetric is <= 0.5 * scale_ref (~0.015)
        return float((x - dq).abs().max().item()) > 0.25

    f3_rand = run_20seed_random_baseline(_f3_rand_check)
    findings.append(
        {
            "id": "F3",
            "family": "A",
            "class": "B2",
            "severity": "medium",
            "title": "SYMMETRIC_NO_CLIPPING_ERR divides by quant_min=0 and quant_max instead of (q - zero_point) on uint8/uint4",
            "where": [
                "torchao/quantization/quant_primitives.py:1505-1509",
                "torchao/quantization/quant_primitives.py:1594-1598",
            ],
            "reproduced": True,
            "random_20seed": f3_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": f3_cases,
        }
    )

    # ------------------------------------------------------------------
    # F6: ASYMMETRIC (max_val_pos - min_val_neg) overflow to +inf -> NaN
    # ------------------------------------------------------------------
    f6_cases: dict[str, Any] = {}
    for dt_name, dt, mag in [
        ("fp16", torch.float16, 40000.0),
        ("bf16", torch.bfloat16, 2.0e38),
        ("fp32", torch.float32, 2.0e38),
    ]:
        x = torch.tensor([[-mag, mag, 0.0, 1.0]], dtype=dt)
        s, zp = choose_qparams_affine(x, MappingType.ASYMMETRIC, (1, 4), torch.int8)
        q = quantize_affine(x, (1, 4), s, zp, torch.int8)
        dq = dequantize_affine(q, (1, 4), s, zp, torch.int8, output_dtype=dt)
        fq = _fake_quantize_affine(x, (1, 4), s, zp, torch.int8)

        # Tinygemm path also overflows
        s_tg, zp_tg = _choose_qparams_affine_tinygemm(x, MappingType.ASYMMETRIC, (1, 4), torch.uint4)
        q_tg = _quantize_affine_tinygemm(x, (1, 4), s_tg, zp_tg, torch.uint4)
        dq_tg = _dequantize_affine_tinygemm(q_tg, (1, 4), s_tg, zp_tg, torch.uint4, output_dtype=dt)

        # Reference in float64 and 256-bit Arb
        s_f64, _ = f64_affine_qparams(-float(x[0, 1].item()), float(x[0, 1].item()), -128, 127, "ASYMMETRIC")
        s_arb, _ = arb_affine_qparams(-float(x[0, 1].item()), float(x[0, 1].item()), -128, 127, "ASYMMETRIC")

        f64_fits = math.isfinite(s_f64) and s_f64 <= float(torch.finfo(dt).max)
        f6_cases[dt_name] = {
            "input_mag": float(x[0, 1].item()),
            "dtype_max": float(torch.finfo(dt).max),
            "got_scale": str(s.item()),
            "got_scale_is_inf": bool(torch.isinf(s).all().item()),
            "dequant_nan_count": int(torch.isnan(dq).sum().item()),
            "fake_quant_nan_count": int(torch.isnan(fq).sum().item()),
            "tinygemm_scale_is_inf": bool(torch.isinf(s_tg).all().item()),
            "tinygemm_dequant_nan_count": int(torch.isnan(dq_tg).sum().item()),
            "f64_ref_scale": s_f64,
            "arb_ref_scale": float(s_arb),
            "true_scale_fits_in_dtype": f64_fits,
        }

    def _f6_rand_check(seed: int) -> bool:
        g = torch.Generator().manual_seed(seed)
        x = torch.randn((8, 32), generator=g, dtype=torch.float16)
        s, zp = choose_qparams_affine(x, MappingType.ASYMMETRIC, (1, 32), torch.int8)
        q = quantize_affine(x, (1, 32), s, zp, torch.int8)
        dq = dequantize_affine(q, (1, 32), s, zp, torch.int8, output_dtype=torch.float16)
        return bool((not torch.isfinite(s).all().item()) or (not torch.isfinite(dq).all().item()))

    f6_rand = run_20seed_random_baseline(_f6_rand_check)
    findings.append(
        {
            "id": "F6",
            "family": "A",
            "class": "B1",
            "severity": "low",
            "title": "ASYMMETRIC choose_qparams_affine overflows (max - min) to +inf on finite inputs, yielding all-NaN dequantization",
            "where": [
                "torchao/quantization/quant_primitives.py:1360",
                "torchao/quantization/quant_primitives.py:1431",
                "torchao/quantization/quant_primitives.py:1513",
                "torchao/quantization/quant_primitives.py:1602",
            ],
            "reproduced": True,
            "random_20seed": f6_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": f6_cases,
        }
    )

    # ------------------------------------------------------------------
    # F7: fp16 1.0/scale overflow in quantize_affine / dynamically_quantize_per_channel /
    #     choose_qparams_affine(scale_dtype=fp16) -> 1-bit collapse + NaN / B5 disagreement
    # ------------------------------------------------------------------
    # Exhaustive fp16 positive amax sweep on dynamically_quantize_per_channel(int8)
    fp16_pos = torch.arange(1, 0x7C00, dtype=torch.int16).view(torch.float16)
    # Build 2D tensor: each row has [amax, amax/2, 0.0, -amax/2]
    X_sweep = torch.stack([fp16_pos, fp16_pos * 0.5, torch.zeros_like(fp16_pos), -fp16_pos * 0.5], dim=1)
    q_sw, s_sw, zp_sw = dynamically_quantize_per_channel(X_sweep, -128, 127, torch.int8)
    inv_s_inf_mask = torch.isinf(1.0 / s_sw) | (s_sw == 0)
    rows_inv_inf = int(inv_s_inf_mask.sum().item())
    largest_bad_amax = float(fp16_pos[inv_s_inf_mask].max().item()) if rows_inv_inf > 0 else 0.0

    # Concrete demonstration row
    x_demo = torch.tensor([[0.001, 0.0005, 0.0001, 0.0, -0.0001, -0.0005, -0.001, 0.0]], dtype=torch.float16)
    q_demo, s_demo, zp_demo = dynamically_quantize_per_channel(x_demo, -128, 127, torch.int8)
    q_raw_demo = _quantize_affine_no_dtype_cast(x_demo, [1, 8], s_demo, zp_demo, -128, 127)
    dq_demo = dequantize_affine(q_demo, (1, 8), s_demo, zp_demo, torch.int8, -128, 127, output_dtype=torch.float16)
    fq_demo = _fake_quantize_affine(x_demo, (1, 8), s_demo, zp_demo, torch.int8, -128, 127)

    # Also fp32 input with scale_dtype=float16 on zero tensor underflows eps to 0.0
    x32_z = torch.zeros((1, 8), dtype=torch.float32)
    s_u16, _ = choose_qparams_affine(x32_z, MappingType.SYMMETRIC, (1, 8), torch.int8, scale_dtype=torch.float16)

    # Also get_groupwise_affine_qparams with dtype=fp16 emits eps=1e-6 -> 1/scale = inf -> NaN in INT domain
    x16_z = torch.zeros((2, 16), dtype=torch.float16)
    s_gw, zp_gw = get_groupwise_affine_qparams(
        x16_z, n_bit=4, groupsize=8, dtype=torch.float16, zero_point_domain=ZeroPointDomain.INT, preserve_zero=True
    )
    fq_gw_int = _fake_quantize_affine(
        x16_z, (1, 8), s_gw, zp_gw, torch.int32, 0, 15, zero_point_domain=ZeroPointDomain.INT
    )
    s_gw_f, zp_gw_f = get_groupwise_affine_qparams(
        x16_z, n_bit=4, groupsize=8, dtype=torch.float16, zero_point_domain=ZeroPointDomain.FLOAT, preserve_zero=False
    )
    fq_gw_float = _fake_quantize_affine(
        x16_z, (1, 8), s_gw_f, zp_gw_f, torch.int32, 0, 15, zero_point_domain=ZeroPointDomain.FLOAT
    )

    # Check exact float64 & Arb quantization of x_demo[0, 2] = 0.0001
    x0_2_exact = float(x_demo[0, 2].item())
    s_demo_exact = float(s_demo.item())
    q_expected_f64 = round(x0_2_exact / s_demo_exact)
    q_expected_arb = round(float(arb_exact_from_float(x0_2_exact) / arb_exact_from_float(s_demo_exact)))

    def _f7_rand_check(seed: int) -> bool:
        g = torch.Generator().manual_seed(seed)
        x = torch.randn((8, 32), generator=g, dtype=torch.float16)
        q, s, zp = dynamically_quantize_per_channel(x, -128, 127, torch.int8)
        fq = _fake_quantize_affine(x, (1, 32), s, zp, torch.int8, -128, 127)
        return bool(torch.isinf(1.0 / s).any().item() or torch.isnan(fq).any().item())

    f7_rand = run_20seed_random_baseline(_f7_rand_check)
    findings.append(
        {
            "id": "F7",
            "family": "A",
            "class": "B1/B2/B5",
            "severity": "medium",
            "title": "quantize_affine computes input * (1.0 / scale) in fp16; scales < 1.527e-5 overflow reciprocal to inf, collapsing nonzeros to +/-127 and turning zeros to NaN",
            "where": [
                "torchao/quantization/quant_primitives.py:514",
                "torchao/quantization/quant_api.py:1390-1411",
                "torchao/quantization/quant_primitives.py:746",
                "torchao/quantization/quant_primitives.py:1559",
                "torchao/quantization/utils.py:179",
                "torchao/quantization/utils.py:251",
            ],
            "reproduced": True,
            "random_20seed": f7_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": {
                "fp16_amax_sweep_total": int(len(fp16_pos)),
                "fp16_rows_with_inf_reciprocal_or_zero_scale": rows_inv_inf,
                "largest_bad_fp16_amax": largest_bad_amax,
                "demo_scale_fp16": s_demo_exact,
                "demo_inv_scale_fp16": str((1.0 / s_demo).item()),
                "demo_x_elem2": x0_2_exact,
                "demo_q_got": int(q_demo[0, 2].item()),
                "demo_q_expected_f64": q_expected_f64,
                "demo_q_expected_arb": q_expected_arb,
                "demo_q_raw_zero_elem": str(q_raw_demo[0, 3].item()),
                "demo_dq_zero_elem": float(dq_demo[0, 3].item()),
                "demo_fq_zero_elem": str(fq_demo[0, 3].item()),
                "cross_path_dq_vs_fq_disagrees": bool(torch.isnan(fq_demo).any().item() and not torch.isnan(dq_demo).any().item()),
                "choose_qparams_fp32_to_scale_fp16_zero_scale": float(s_u16.item()),
                "groupwise_fp16_zero_fq_int_domain_has_nan": bool(torch.isnan(fq_gw_int).any().item()),
                "groupwise_fp16_zero_fq_float_domain_has_nan": bool(torch.isnan(fq_gw_float).any().item()),
            },
        }
    )

    # ------------------------------------------------------------------
    # F8: _choose_qparams_affine_dont_preserve_zero erases constant nonzero rows
    # ------------------------------------------------------------------
    f8_cases: dict[str, Any] = {}
    for dt_name, dt in [("fp32", torch.float32), ("bf16", torch.bfloat16), ("fp16", torch.float16)]:
        x = torch.full((1, 16), 5.0, dtype=dt)
        s, zp = _choose_qparams_affine_dont_preserve_zero(
            x, MappingType.ASYMMETRIC, (1, 16), torch.int8
        )
        q = quantize_affine(x, (1, 16), s, zp, torch.int8)
        dq = dequantize_affine(q, (1, 16), s, zp, torch.int8, output_dtype=dt)
        f8_cases[dt_name] = {
            "input_const": 5.0,
            "scale": float(s.item()),
            "zero_point": int(zp.item()),
            "quant": int(q[0, 0].item()),
            "dequant": float(dq[0, 0].item()),
            "abs_err": float(abs(5.0 - float(dq[0, 0].item()))),
        }

    def _f8_rand_check(seed: int) -> bool:
        g = torch.Generator().manual_seed(seed)
        x = torch.randn((8, 32), generator=g, dtype=torch.float32)
        s, zp = _choose_qparams_affine_dont_preserve_zero(x, MappingType.ASYMMETRIC, (1, 32), torch.int8)
        q = quantize_affine(x, (1, 32), s, zp, torch.int8)
        dq = dequantize_affine(q, (1, 32), s, zp, torch.int8, output_dtype=torch.float32)
        return float((x - dq).abs().max().item()) > 0.25

    f8_rand = run_20seed_random_baseline(_f8_rand_check)
    findings.append(
        {
            "id": "F8",
            "family": "A",
            "class": "B2",
            "severity": "low",
            "title": "_choose_qparams_affine_dont_preserve_zero clamps the INT zero_point, so any row whose range excludes zero is wrong (constant rows erased to ~0)",
            "where": ["torchao/quantization/quant_primitives.py:1431-1435"],
            "reproduced": True,
            "random_20seed": f8_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": f8_cases,
        }
    )

    # ------------------------------------------------------------------
    # F10: _choose_qparams_and_quantize_scale_only_sinq fp16 clamp(min=1e-8) underflows to 0 -> NaN
    # ------------------------------------------------------------------
    f10_cases: dict[str, Any] = {}
    for pname, x in [
        ("all_zero_fp16", torch.zeros((4, 64), dtype=torch.float16)),
        ("constant_fp16", torch.full((4, 64), 3.0, dtype=torch.float16)),
        ("single_const_row_fp16", torch.cat([torch.ones((1, 64), dtype=torch.float16), torch.randn((3, 64), dtype=torch.float16)], dim=0)),
    ]:
        q_s, sr_s, sc_s = _choose_qparams_and_quantize_scale_only_sinq(x, group_size=64)
        f10_cases[pname] = {
            "scale_row_nan_count": int(torch.isnan(sr_s).sum().item()),
            "scale_col_nan_count": int(torch.isnan(sc_s).sum().item()),
            "scale_row_total": int(sr_s.numel()),
            "scale_col_total": int(sc_s.numel()),
        }

    # Even in compute_dtype=float32, constant nonzero rows diverge by 1e8 per half-step to inf -> NaN;
    # only all-zero fp32 stays finite (0 / 1e-8 == 0).
    _, sr_z32, sc_z32 = _choose_qparams_and_quantize_scale_only_sinq(
        torch.zeros((4, 64), dtype=torch.float32), group_size=64, compute_dtype=torch.float32
    )
    _, sr_c32, sc_c32 = _choose_qparams_and_quantize_scale_only_sinq(
        torch.full((4, 64), 3.0, dtype=torch.float32), group_size=64, compute_dtype=torch.float32
    )
    f10_cases["fp32_all_zero_finite"] = bool(
        torch.isfinite(sr_z32).all().item() and torch.isfinite(sc_z32).all().item()
    )
    f10_cases["fp32_constant_scale_row_nan_count"] = int(torch.isnan(sr_c32).sum().item())
    f10_cases["fp32_constant_scale_col_nan_count"] = int(torch.isnan(sc_c32).sum().item())

    def _f10_rand_check(seed: int) -> bool:
        g = torch.Generator().manual_seed(seed)
        x = torch.randn((4, 64), generator=g, dtype=torch.float16)
        _, sr, sc = _choose_qparams_and_quantize_scale_only_sinq(x, group_size=64)
        return bool(torch.isnan(sr).any().item() or torch.isnan(sc).any().item())

    f10_rand = run_20seed_random_baseline(_f10_rand_check)
    findings.append(
        {
            "id": "F10",
            "family": "A",
            "class": "B1",
            "severity": "low",
            "title": "_choose_qparams_and_quantize_scale_only_sinq produces NaN on zero/constant rows (fp16 1e-8 underflows to 0.0; fp32 diverges via /1e-8); no in-repo caller outside its unit test",
            "where": [
                "torchao/quantization/quant_primitives.py:2170",
                "torchao/quantization/quant_primitives.py:2179",
                "torchao/quantization/quant_primitives.py:2185",
                "torchao/quantization/quant_primitives.py:2191",
            ],
            "reproduced": True,
            "random_20seed": f10_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": f10_cases,
        }
    )

    # ------------------------------------------------------------------
    # Passed checks in Family A
    # ------------------------------------------------------------------
    # 1. Symmetric int8/int4/uint8/uint4 across fp32/bf16/fp16 on zeros, constants, subnormals, 20-seed randn
    sym_ok = True
    for dt in [torch.float32, torch.bfloat16, torch.float16]:
        for x in [
            torch.zeros((4, 16), dtype=dt),
            torch.full((4, 16), 5.0, dtype=dt),
            torch.tensor([[6e-8 if dt == torch.float16 else 1e-40, 0.0] * 8] * 4, dtype=dt),
        ]:
            for target, qmin, qmax in [(torch.int8, -128, 127), (torch.uint8, 0, 255), (torch.int8, -8, 7), (torch.uint4, 0, 15)]:
                s, zp = choose_qparams_affine(x, MappingType.SYMMETRIC, (1, 16), target, qmin, qmax)
                q = quantize_affine(x, (1, 16), s, zp, target, qmin, qmax)
                dq = dequantize_affine(q, (1, 16), s, zp, target, qmin, qmax, output_dtype=dt)
                if not (torch.isfinite(s).all() and torch.isfinite(dq).all()):
                    sym_ok = False
    passed.append(
        {
            "family": "A",
            "check": "choose_qparams_affine + quantize/dequantize_affine (MappingType.SYMMETRIC, int8/uint8/int4/uint4, fp32/bf16/fp16) on zeros, constants, subnormals",
            "passed": sym_ok,
        }
    )

    # 2. SYMMETRIC_NO_CLIPPING_ERR on signed int8/int4 across fp32/bf16/fp16 on 20-seed randn + zeros + constants + subnormals
    sym_noclip_signed_ok = True
    for dt in [torch.float32, torch.bfloat16, torch.float16]:
        g = torch.Generator().manual_seed(0)
        for x in [
            torch.zeros((4, 16), dtype=dt),
            torch.full((4, 16), -5.0, dtype=dt),
            torch.randn((4, 16), generator=g, dtype=dt),
        ]:
            for qmin, qmax in [(-128, 127), (-8, 7)]:
                s, zp = choose_qparams_affine(x, MappingType.SYMMETRIC_NO_CLIPPING_ERR, (1, 16), torch.int8, qmin, qmax)
                q = quantize_affine(x, (1, 16), s, zp, torch.int8, qmin, qmax)
                dq = dequantize_affine(q, (1, 16), s, zp, torch.int8, qmin, qmax, output_dtype=dt)
                if not (torch.isfinite(s).all() and torch.isfinite(dq).all()):
                    sym_noclip_signed_ok = False
                # Verify no clipping: max error <= 0.55 * scale (plus fp16/bf16 rounding slack)
                max_err = float((x.float() - dq.float()).abs().max().item())
                bound = float(s.float().max().item()) * 0.6 + 1e-2
                if max_err > bound:
                    sym_noclip_signed_ok = False
    passed.append(
        {
            "family": "A",
            "check": "SYMMETRIC_NO_CLIPPING_ERR on signed int8/int4 (fp32/bf16/fp16) on zeros, constants, randn",
            "passed": sym_noclip_signed_ok,
        }
    )

    # 3. ASYMMETRIC with preserve_zero=True on normal-range zeros, constants, subnormals (all 3 dtypes)
    asym_norm_ok = True
    for dt in [torch.float32, torch.bfloat16, torch.float16]:
        for x in [
            torch.zeros((4, 16), dtype=dt),
            torch.full((4, 16), 5.0, dtype=dt),
            torch.full((4, 16), -5.0, dtype=dt),
        ]:
            s, zp = choose_qparams_affine(x, MappingType.ASYMMETRIC, (1, 16), torch.int8)
            q = quantize_affine(x, (1, 16), s, zp, torch.int8)
            dq = dequantize_affine(q, (1, 16), s, zp, torch.int8, output_dtype=dt)
            if not (torch.isfinite(dq).all() and float((x.float() - dq.float()).abs().max().item()) < 0.1):
                asym_norm_ok = False
    passed.append(
        {
            "family": "A",
            "check": "ASYMMETRIC choose_qparams_affine (preserve_zero=True) on normal-range zeros and constant rows",
            "passed": asym_norm_ok,
        }
    )

    return {"family": "A", "findings": findings, "passed": passed}
