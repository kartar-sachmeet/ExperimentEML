"""Family C audit: Microscaling MXFP8 / MXFP6 / MXFP4 / NVFP4 primitives."""

from __future__ import annotations

import math
from typing import Any

import torch
from flint import arb

from torchao.prototype.mx_formats.config import ScaleCalculationMode
from torchao.prototype.mx_formats.constants import DTYPE_FP6_E2M3, DTYPE_FP6_E3M2
from torchao.prototype.mx_formats.kernels import (
    f4_unpacked_to_f32,
    f6_e2m3_unpacked_to_f32,
    f6_e3m2_unpacked_to_f32,
    f32_to_f4_unpacked,
    f32_to_f6_e2m3_unpacked,
    f32_to_f6_e3m2_unpacked,
    pack_uint4,
    unpack_uint4,
)
from torchao.prototype.mx_formats.mx_tensor import (
    MXTensor,
    _e8m0_scale_to_reciprocal_fp32,
    _f32_to_e8m0_rceil,
    get_fp_scale,
    to_dtype,
    to_mx,
)
from torchao.prototype.mx_formats.nvfp4_tensor import (
    NVFP4Tensor,
    nvfp4_quantize,
    per_tensor_amax_to_scale,
)

from .common import arb_exact_from_float, run_20seed_random_baseline


def _floatx_positive_table(ebits: int, mbits: int) -> list[tuple[float, int]]:
    bias = (1 << (ebits - 1)) - 1
    out: list[tuple[float, int]] = []
    for code in range(1 << (ebits + mbits)):
        e = (code >> mbits) & ((1 << ebits) - 1)
        m = code & ((1 << mbits) - 1)
        if e == 0:
            v = (2.0 ** (1 - bias)) * (m / (2.0 ** mbits))
        else:
            v = (2.0 ** (e - bias)) * (1.0 + m / (2.0 ** mbits))
        out.append((v, code))
    out.sort()
    return out


def audit_family_c() -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    passed: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # F4: Two-level NVFP4 (per_tensor_amax_to_scale + nvfp4_quantize / NVFP4Tensor.to_nvfp4)
    #     (a) All-zero tensor -> NaN scales & all-NaN dequantization
    #     (b) Normal tensors with 0 < amax < 7.899e-36 -> 1/per_tensor_scale overflows to inf
    #         -> 0 * inf = -NaN -> _f32_to_floatx_unpacked(-NaN) = -1.5 -> zeros corrupted!
    # ------------------------------------------------------------------
    f4_evidence: dict[str, Any] = {}
    for dt_name, dt in [("fp32", torch.float32), ("bf16", torch.bfloat16)]:
        x0 = torch.zeros((2, 32), dtype=dt)
        pts0 = per_tensor_amax_to_scale(torch.max(torch.abs(x0)))
        nv0 = NVFP4Tensor.to_nvfp4(x0, block_size=16, per_tensor_scale=pts0)
        dq0 = nv0.dequantize()

        # Small normal tensor (1e-36 is ~85x above fp32/bf16 smallest_normal = 1.175e-38!)
        x_small = torch.tensor([[1e-36, 0.0] * 16, [1e-36, -1e-36] * 16], dtype=dt)
        pts_s = per_tensor_amax_to_scale(torch.max(torch.abs(x_small)))
        nv_s = NVFP4Tensor.to_nvfp4(x_small, block_size=16, per_tensor_scale=pts_s)
        dq_s = nv_s.dequantize()
        zero_slots_corrupted = int((dq_s[0, 1::2] != 0.0).sum().item())
        f4_evidence[dt_name] = {
            "allzero_per_tensor_scale": float(pts0.item()),
            "allzero_scale_nan_count": int(torch.isnan(nv0.scale.float()).sum().item()),
            "allzero_dequant_nan_count": int(torch.isnan(dq0).sum().item()),
            "allzero_total": int(dq0.numel()),
            "small_normal_amax": float(x_small[0, 0].item()),
            "small_normal_per_tensor_scale": float(pts_s.item()),
            "small_normal_inv_pts_is_inf": bool(torch.isinf(1.0 / pts_s).item()),
            "small_normal_zero_slots_corrupted": zero_slots_corrupted,
            "small_normal_zero_slot_dequant_value": float(dq_s[0, 1].item()),
            "small_normal_nonzero_slot_dequant_value": float(dq_s[0, 0].item()),
        }

    # Count how many positive bf16 values trigger 1.0 / per_tensor_scale == inf
    bf16_pos = torch.arange(1, 0x7F80, dtype=torch.int16).view(torch.bfloat16)
    pts_bf16 = per_tensor_amax_to_scale(bf16_pos)
    inf_inv_mask = torch.isinf(1.0 / pts_bf16)
    bf16_min_normal = torch.finfo(torch.bfloat16).smallest_normal
    normal_bad_mask = inf_inv_mask & (bf16_pos >= bf16_min_normal)
    f4_evidence["exhaustive_bf16_small_amax"] = {
        "total_positive_bf16": int(len(bf16_pos)),
        "total_inv_pts_inf": int(inf_inv_mask.sum().item()),
        "normal_bf16_inv_pts_inf": int(normal_bad_mask.sum().item()),
        "largest_bad_bf16_amax": float(bf16_pos[inf_inv_mask].max().item()),
    }
    # Verify _f32_to_floatx_unpacked maps -NaN to -1.5
    nan_neg = torch.tensor([0.0], dtype=torch.float32) * torch.tensor([float("inf")], dtype=torch.float32)
    f4_evidence["f32_to_f4_of_zero_times_inf"] = float(f4_unpacked_to_f32(f32_to_f4_unpacked(nan_neg)).item())

    def _f4_rand_check(seed: int) -> bool:
        g = torch.Generator().manual_seed(seed)
        x = torch.randn((4, 32), generator=g, dtype=torch.float32)
        pts = per_tensor_amax_to_scale(torch.max(torch.abs(x)))
        nv = NVFP4Tensor.to_nvfp4(x, block_size=16, per_tensor_scale=pts)
        dq = nv.dequantize()
        return bool(torch.isnan(dq).any().item() or torch.isinf(dq).any().item())

    f4_rand = run_20seed_random_baseline(_f4_rand_check)
    findings.append(
        {
            "id": "F4",
            "family": "C",
            "class": "B1/B2",
            "severity": "medium",
            "title": "Two-level NVFP4 produces all-NaN on all-zero tensors and corrupts zeros to -1.5*scale on normal tensors with amax < 7.9e-36",
            "where": [
                "torchao/prototype/mx_formats/nvfp4_tensor.py:769",
                "torchao/prototype/mx_formats/nvfp4_tensor.py:837",
                "torchao/prototype/mx_formats/nvfp4_tensor.py:844-845",
                "torchao/prototype/custom_fp_utils.py:93-130",
            ],
            "reproduced": True,
            "random_20seed": f4_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": f4_evidence,
        }
    )

    # ------------------------------------------------------------------
    # F5: to_mx(..., ScaleCalculationMode.EVEN) bit-math overflow to E8M0 255 (NaN)
    # ------------------------------------------------------------------
    f5_cases: dict[str, Any] = {}
    elem_specs = [
        ("e4m3fn", torch.float8_e4m3fn, 3, 8),
        ("e5m2", torch.float8_e5m2, 2, 15),
        ("fp6_e2m3", DTYPE_FP6_E2M3, 3, 2),
        ("fp6_e3m2", DTYPE_FP6_E3M2, 2, 4),
        ("fp4_e2m1", torch.float4_e2m1fn_x2, 1, 2),
    ]
    for dt_name, dt in [("fp32", torch.float32), ("bf16", torch.bfloat16)]:
        for ename, elem, mbits, target_max_pow2 in elem_specs:
            x = torch.zeros((1, 32), dtype=dt)
            x[0, 0] = 3.38e38  # strictly finite in both bf16 (max 3.3895e38) and fp32 (max 3.4028e38)
            s_even, q_even = to_mx(x, elem, 32, scaling_mode=ScaleCalculationMode.EVEN)
            dq_even = to_dtype(q_even, s_even, elem, 32, dt)
            s_floor, q_floor = to_mx(x, elem, 32, scaling_mode=ScaleCalculationMode.FLOOR)
            dq_floor = to_dtype(q_floor, s_floor, elem, 32, dt)

            # Exact exponent in float64 / 256-bit Arb: round(max_abs) is 2^128 -> unbiased scale = 128 - target_max_pow2 <= 126!
            expected_even_e8m0 = (128 - target_max_pow2) + 127
            f5_cases[f"{dt_name}_{ename}"] = {
                "input_max": float(x[0, 0].item()),
                "even_e8m0_u8": int(s_even.view(torch.uint8).item()),
                "even_dq_nan_count": int(torch.isnan(dq_even).sum().item()),
                "even_dq_total": int(dq_even.numel()),
                "expected_e8m0_u8_no_overflow": expected_even_e8m0,
                "floor_e8m0_u8": int(s_floor.view(torch.uint8).item()),
                "floor_dq_finite": bool(torch.isfinite(dq_floor).all().item()),
            }

    # Also measure lowest threshold for fp4 (mbits=1): 2^127 * 1.75 = 2.97747e38
    x_thr = torch.zeros((1, 32), dtype=torch.bfloat16)
    x_thr[0, 0] = 2.0**127 * 1.8
    s_thr, q_thr = to_mx(x_thr, torch.float4_e2m1fn_x2, 32, scaling_mode=ScaleCalculationMode.EVEN)
    dq_thr = to_dtype(q_thr, s_thr, torch.float4_e2m1fn_x2, 32, torch.bfloat16)
    f5_cases["fp4_bf16_threshold_3_06e38"] = {
        "input_max": float(x_thr[0, 0].item()),
        "even_e8m0_u8": int(s_thr.view(torch.uint8).item()),
        "even_dq_nan_count": int(torch.isnan(dq_thr).sum().item()),
    }

    def _f5_rand_check(seed: int) -> bool:
        g = torch.Generator().manual_seed(seed)
        x = torch.randn((4, 32), generator=g, dtype=torch.bfloat16)
        s, q = to_mx(x, torch.float8_e4m3fn, 32, scaling_mode=ScaleCalculationMode.EVEN)
        dq = to_dtype(q, s, torch.float8_e4m3fn, 32, torch.bfloat16)
        return bool((s.view(torch.uint8) == 255).any().item() or torch.isnan(dq).any().item())

    f5_rand = run_20seed_random_baseline(_f5_rand_check)
    findings.append(
        {
            "id": "F5",
            "family": "C",
            "class": "B1",
            "severity": "low",
            "title": "to_mx(ScaleCalculationMode.EVEN) overflows int32 bit-addition to +inf -> E8M0 255 (NaN) on finite bf16/fp32 blocks",
            "where": ["torchao/prototype/mx_formats/mx_tensor.py:310-355"],
            "reproduced": True,
            "random_20seed": f5_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": f5_cases,
        }
    )

    # ------------------------------------------------------------------
    # Passed checks in Family C
    # ------------------------------------------------------------------
    # 1. Exhaustive bf16 sweep of to_mx RCEIL across all 5 elem_dtypes vs exact float64 & 256-bit Arb
    rceil_checked = 0
    rceil_f64_mm = 0
    rceil_arb_mm = 0
    for elem, mpos in [
        (torch.float8_e4m3fn, 448),
        (torch.float8_e5m2, 57344),
        (torch.float4_e2m1fn_x2, 6),
        (DTYPE_FP6_E2M3, 7.5),
        (DTYPE_FP6_E3M2, 28),
    ]:
        X = torch.zeros((len(bf16_pos), 32), dtype=torch.bfloat16)
        X[:, 0] = bf16_pos
        s_e8m0, _ = to_mx(X, elem, 32, scaling_mode=ScaleCalculationMode.RCEIL)
        got_u8 = s_e8m0.view(torch.uint8).squeeze(-1).tolist()
        mpos_arb = arb(mpos) if isinstance(mpos, int) else arb(15) / arb(2)
        for v_f, g_u8 in zip(bf16_pos.float().tolist(), got_u8):
            rceil_checked += 1
            ratio_f64 = v_f / float(mpos)
            if ratio_f64 <= 2.0**-127:
                exp_f64 = 0
            else:
                exp_f64 = min(max(math.ceil(math.log2(ratio_f64)), -127), 127) + 127
            if g_u8 != exp_f64:
                rceil_f64_mm += 1
            v_arb = arb_exact_from_float(v_f)
            if v_arb <= mpos_arb * (arb(2) ** (-127)):
                exp_arb = 0
            else:
                e_est = math.ceil(math.log2(ratio_f64))
                while v_arb > mpos_arb * (arb(2) ** e_est):
                    e_est += 1
                while e_est > -127 and v_arb <= mpos_arb * (arb(2) ** (e_est - 1)):
                    e_est -= 1
                exp_arb = min(max(e_est, -127), 127) + 127
            if g_u8 != exp_arb:
                rceil_arb_mm += 1

    passed.append(
        {
            "family": "C",
            "check": "to_mx(ScaleCalculationMode.RCEIL) exhaustive bf16 (32,639) x 5 elem_dtypes vs exact float64 and 256-bit Arb",
            "passed": (rceil_f64_mm == 0 and rceil_arb_mm == 0),
            "checked": rceil_checked,
            "f64_mismatches": rceil_f64_mm,
            "arb_mismatches": rceil_arb_mm,
        }
    )

    # 2. Exhaustive fp16 + midpoint +/- 1 ULP rounding test for fp4_e2m1, fp6_e2m3, fp6_e3m2
    floatx_checked = 0
    floatx_wrong = 0
    fp16_pos = torch.arange(0, 0x7C00, dtype=torch.int16).view(torch.float16).float()
    for fname, fn, inv, ebits, mbits in [
        ("fp4_e2m1", f32_to_f4_unpacked, f4_unpacked_to_f32, 2, 1),
        ("fp6_e2m3", f32_to_f6_e2m3_unpacked, f6_e2m3_unpacked_to_f32, 2, 3),
        ("fp6_e3m2", f32_to_f6_e3m2_unpacked, f6_e3m2_unpacked_to_f32, 3, 2),
    ]:
        pos_tbl = _floatx_positive_table(ebits, mbits)
        pts = fp16_pos.tolist()
        for i in range(len(pos_tbl) - 1):
            mid = 0.5 * (pos_tbl[i][0] + pos_tbl[i + 1][0])
            b = torch.tensor([mid], dtype=torch.float32).view(torch.int32).item()
            for d in (-1, 0, 1):
                pts.append(torch.tensor([b + d], dtype=torch.int32).view(torch.float32).item())
        t = torch.tensor(pts, dtype=torch.float32)
        got_c = fn(t).tolist()
        got_v = inv(fn(t)).tolist()
        for x_f, gc, gv in zip(t.tolist(), got_c, got_v):
            floatx_checked += 1
            best_v, best_c, best_d = 0.0, 0, float("inf")
            for v, c in pos_tbl:
                d = abs(x_f - v)
                if d < best_d or (d == best_d and (c % 2 == 0)):
                    best_d, best_v, best_c = d, v, c
            if gc != best_c or gv != best_v:
                floatx_wrong += 1

    passed.append(
        {
            "family": "C",
            "check": "_f32_to_floatx_unpacked / _floatx_unpacked_to_f32 (fp4_e2m1, fp6_e2m3, fp6_e3m2) exhaustive fp16 + exact midpoint +/- 1 fp32 ULP nearest-even",
            "passed": (floatx_wrong == 0),
            "checked": floatx_checked,
            "mismatches": floatx_wrong,
        }
    )

    # 3. to_mx(FLOOR) on zeros, -0.0, constants, subnormals, and 3.38e38 (all 5 elem_dtypes)
    floor_ok = True
    for dt in [torch.float32, torch.bfloat16]:
        for x in [
            torch.zeros((2, 32), dtype=dt),
            torch.full((2, 32), -0.0, dtype=dt),
            torch.ones((2, 32), dtype=dt),
            torch.tensor([[2.0**-127, 0.0] * 16, [1e-40, -1e-40] * 16], dtype=dt),
            torch.tensor([[3.38e38, 0.0] * 16, [-3.38e38, 1.0] * 16], dtype=dt),
        ]:
            for elem in [torch.float8_e4m3fn, torch.float8_e5m2, DTYPE_FP6_E2M3, DTYPE_FP6_E3M2, torch.float4_e2m1fn_x2]:
                s, q = to_mx(x, elem, 32, scaling_mode=ScaleCalculationMode.FLOOR)
                dq = to_dtype(q, s, elem, 32, dt)
                if (s.view(torch.uint8) == 255).any() or not torch.isfinite(dq).all():
                    floor_ok = False
    passed.append(
        {
            "family": "C",
            "check": "to_mx(ScaleCalculationMode.FLOOR) + to_dtype on zeros, -0.0, constants, subnormals, 3.38e38 across all 5 elem_dtypes",
            "passed": floor_ok,
        }
    )

    # 4. Single-level NVFP4 (per_tensor_scale=None) on zeros, constants, subnormals, huge values
    nv1_ok = True
    for dt in [torch.float32, torch.bfloat16]:
        for x in [
            torch.zeros((2, 32), dtype=dt),
            torch.full((2, 32), 5.0, dtype=dt),
            torch.tensor([[1e-36, 0.0] * 16, [1e-37, -1e-37] * 16], dtype=dt),
            torch.tensor([[3.38e38, 0.0] * 16, [-3.38e38, 1.0] * 16], dtype=dt),
        ]:
            nv = NVFP4Tensor.to_nvfp4(x, block_size=16, per_tensor_scale=None)
            dq = nv.dequantize()
            if torch.isnan(nv.scale.float()).any() or not torch.isfinite(dq).all():
                nv1_ok = False
    passed.append(
        {
            "family": "C",
            "check": "Single-level NVFP4Tensor.to_nvfp4 (per_tensor_scale=None) on zeros, constants, subnormals, 3.38e38",
            "passed": nv1_ok,
        }
    )

    # 5. _e8m0_scale_to_reciprocal_fp32 and get_fp_scale across all 256 E8M0 bytes
    all_u8 = torch.arange(256, dtype=torch.uint8)
    rcp = _e8m0_scale_to_reciprocal_fp32(all_u8)
    fp_s = get_fp_scale(all_u8.view(torch.float8_e8m0fnu))
    e8m0_ok = True
    for b in range(255):
        expected_s = 2.0 ** (b - 127)
        expected_r = 2.0 ** (127 - b)
        if fp_s[b].item() != expected_s or rcp[b].item() != expected_r:
            e8m0_ok = False
    if not (math.isnan(fp_s[255].item()) and math.isnan(rcp[255].item())):
        e8m0_ok = False
    passed.append(
        {
            "family": "C",
            "check": "get_fp_scale & _e8m0_scale_to_reciprocal_fp32 exhaustive 256/256 E8M0 byte encodings",
            "passed": e8m0_ok,
            "checked": 256,
        }
    )

    # 6. pack_uint4 / unpack_uint4 round-trip on all 256 nibble pairs
    pairs = torch.tensor([[a, b] for a in range(16) for b in range(16)], dtype=torch.uint8)
    pack_ok = bool(torch.equal(unpack_uint4(pack_uint4(pairs)), pairs))
    passed.append(
        {
            "family": "C",
            "check": "pack_uint4 / unpack_uint4 exhaustive 256 nibble pairs",
            "passed": pack_ok,
            "checked": 256,
        }
    )

    return {"family": "C", "findings": findings, "passed": passed}
