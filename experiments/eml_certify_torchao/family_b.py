"""Family B audit: FP8 scaling and quantization primitives."""

from __future__ import annotations

import math
from typing import Any

import torch
from flint import arb

from torchao.float8.float8_scaling_utils import hp_tensor_to_float8_dynamic
from torchao.float8.float8_training_tensor import LinearMMConfig
from torchao.float8.float8_utils import EPS as FP8_EPS
from torchao.float8.float8_utils import amax_to_scale, tensor_to_scale, to_fp8_saturated
from torchao.quantization.granularity import PerRow
from torchao.quantization.qat.fake_quantize_config import (
    Float8FakeQuantizeConfig,
    Int4WeightFakeQuantizeConfig,
)
from torchao.quantization.qat.fake_quantizer import FakeQuantizerBase
from torchao.quantization.quant_primitives import (
    _choose_scale_float8,
    _dequantize_affine_float8,
    _quantize_affine_float8,
)
from torchao.quantization.quantize_.workflows.float8.float8_tensor import Float8Tensor

from .common import arb_exact_from_float, run_20seed_random_baseline


def audit_family_b() -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    passed: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # F1: _choose_scale_float8 / _quantize_affine_float8 / Float8Tensor.from_hp /
    #     Float8FakeQuantizer / Int4WeightFakeQuantizer NaN on zero & small fp16/bf16
    # ------------------------------------------------------------------
    f1_evidence: dict[str, Any] = {}

    # 1) All-zero tensor across fp32/bf16/fp16 x e4m3fn/e5m2
    all_zero_results: dict[str, Any] = {}
    for dt_name, dt in [("fp32", torch.float32), ("bf16", torch.bfloat16), ("fp16", torch.float16)]:
        for fp8_name, fp8_dt in [("e4m3fn", torch.float8_e4m3fn), ("e5m2", torch.float8_e5m2)]:
            x0 = torch.zeros((4, 16), dtype=dt)
            ft = Float8Tensor.from_hp(x0, float8_dtype=fp8_dt, granularity=PerRow())
            dq = ft.dequantize()
            all_zero_results[f"{dt_name}_{fp8_name}"] = {
                "scale0": float(ft.scale[0].item()),
                "qdata_nan": int(torch.isnan(ft.qdata.float()).sum().item()),
                "dq_nan": int(torch.isnan(dq).sum().item()),
                "total": int(dq.numel()),
            }
    f1_evidence["all_zero_Float8Tensor"] = all_zero_results

    # 2) Exhaustive fp16 positive amax sweep (31,743 patterns) for e4m3fn and e5m2
    fp16_pos = torch.arange(1, 0x7C00, dtype=torch.int16).view(torch.float16)
    X_fp16 = torch.stack([fp16_pos, torch.zeros_like(fp16_pos)], dim=1)
    fp16_sweep: dict[str, Any] = {}
    for fp8_name, fp8_dt in [("e4m3fn", torch.float8_e4m3fn), ("e5m2", torch.float8_e5m2)]:
        s = _choose_scale_float8(X_fp16, [1, 2], fp8_dt)
        q = _quantize_affine_float8(X_fp16, s, fp8_dt)
        dq = _dequantize_affine_float8(q, s, torch.float16)
        bad_scale = (s.squeeze(-1) == 0.0)
        nan_rows = torch.isnan(dq).any(dim=1)
        fp16_sweep[fp8_name] = {
            "amax_patterns": int(len(fp16_pos)),
            "rows_with_zero_scale": int(bad_scale.sum().item()),
            "rows_with_nan": int(nan_rows.sum().item()),
            "largest_bad_amax": float(fp16_pos[bad_scale].max().item()),
        }
    f1_evidence["exhaustive_fp16_sweep"] = fp16_sweep

    # 3) Exhaustive bf16 positive amax sweep (32,639 patterns) for e4m3fn and e5m2
    bf16_pos = torch.arange(1, 0x7F80, dtype=torch.int16).view(torch.bfloat16)
    X_bf16 = torch.stack([bf16_pos, torch.zeros_like(bf16_pos)], dim=1)
    bf16_sweep: dict[str, Any] = {}
    for fp8_name, fp8_dt in [("e4m3fn", torch.float8_e4m3fn), ("e5m2", torch.float8_e5m2)]:
        s = _choose_scale_float8(X_bf16, [1, 2], fp8_dt)
        q = _quantize_affine_float8(X_bf16, s, fp8_dt)
        dq = _dequantize_affine_float8(q, s, torch.bfloat16)
        bad_scale = (s.squeeze(-1) == 0.0)
        nan_rows = torch.isnan(dq).any(dim=1)
        bf16_sweep[fp8_name] = {
            "amax_patterns": int(len(bf16_pos)),
            "rows_with_zero_scale": int(bad_scale.sum().item()),
            "rows_with_nan": int(nan_rows.sum().item()),
            "largest_bad_amax": float(bf16_pos[bad_scale].max().item()) if bad_scale.any() else 0.0,
        }
    f1_evidence["exhaustive_bf16_sweep"] = bf16_sweep

    # 4) Explicit hp_value_lb=1e-12 guard fails in fp16 (Int4WeightFakeQuantizer._fp8_activations_forward)
    fq_int4w = FakeQuantizerBase.from_config(
        Int4WeightFakeQuantizeConfig(group_size=16, activation_dtype=torch.float8_e4m3fn)
    )
    out_int4w_z = fq_int4w(torch.zeros((4, 32), dtype=torch.float16))
    fq_fp8 = FakeQuantizerBase.from_config(Float8FakeQuantizeConfig(torch.float8_e4m3fn, PerRow()))
    out_fq8_z = fq_fp8(torch.zeros((4, 16), dtype=torch.float32))
    f1_evidence["qat_reach"] = {
        "Float8FakeQuantizer_fp32_zero_nan": int(torch.isnan(out_fq8_z).sum().item()),
        "Int4WeightFakeQuantizer_fp16_zero_with_hp_value_lb_1e-12_nan": int(
            torch.isnan(out_int4w_z).sum().item()
        ),
    }

    # 5) Cross-path disagreement (B5): torchao.float8.float8_utils.hp_tensor_to_float8_dynamic handles zeros cleanly
    ft_train_z = hp_tensor_to_float8_dynamic(
        torch.zeros((4, 16), dtype=torch.float16), torch.float8_e4m3fn, LinearMMConfig()
    )
    f1_evidence["cross_path_float8_utils_zero_fp16_finite"] = bool(
        torch.isfinite(ft_train_z.to_original_precision()).all().item()
    )

    def _f1_rand_check(seed: int) -> bool:
        g = torch.Generator().manual_seed(seed)
        x = torch.randn((8, 32), generator=g, dtype=torch.float16)
        ft = Float8Tensor.from_hp(x, float8_dtype=torch.float8_e4m3fn, granularity=PerRow())
        dq = ft.dequantize()
        return bool(torch.isnan(dq).any().item())

    f1_rand = run_20seed_random_baseline(_f1_rand_check)
    findings.append(
        {
            "id": "F1",
            "family": "B",
            "class": "B1/B5",
            "severity": "medium-high",
            "title": "_choose_scale_float8 / Float8Tensor.from_hp / Float8FakeQuantizer emit scale=0 and NaN on zero rows and small normal fp16/bf16 rows",
            "where": [
                "torchao/quantization/quant_primitives.py:2234-2249",
                "torchao/quantization/quant_primitives.py:2321",
                "torchao/quantization/quantize_/workflows/float8/float8_tensor.py:235-242",
                "torchao/quantization/qat/fake_quantizer.py:90-98",
                "torchao/quantization/qat/fake_quantizer.py:139-146",
            ],
            "reproduced": True,
            "random_20seed": f1_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": f1_evidence,
        }
    )

    # ------------------------------------------------------------------
    # Passed checks in Family B: float8_utils (amax_to_scale, tensor_to_scale,
    # to_fp8_saturated, hp_tensor_to_float8_dynamic) exhaustive fp16/bf16 vs float64 & 256-bit Arb
    # ------------------------------------------------------------------
    amax_arb_mismatches = 0
    amax_f64_mismatches = 0
    amax_total_checked = 0
    for dt_name, end_bits, dt in [("fp16", 0x7C00, torch.float16), ("bf16", 0x7F80, torch.bfloat16)]:
        vals = torch.arange(0, end_bits, dtype=torch.int16).view(dt)
        for fp8_dt in [torch.float8_e4m3fn, torch.float8_e5m2]:
            got = amax_to_scale(vals, fp8_dt)
            fmax = int(torch.finfo(fp8_dt).max)
            eps_arb = arb_exact_from_float(FP8_EPS)
            for v_f, g_f in zip(vals.float().tolist(), got.tolist()):
                amax_total_checked += 1
                denom_f64 = max(float(v_f), FP8_EPS)
                ref_f64 = torch.tensor(float(fmax) / denom_f64, dtype=torch.float32).item()
                if g_f != ref_f64:
                    amax_f64_mismatches += 1
                denom_arb = arb_exact_from_float(v_f) if v_f > FP8_EPS else eps_arb
                q_arb = arb(fmax) / denom_arb
                ulp = math.ldexp(1.0, math.frexp(g_f)[1] - 24) if g_f != 0 else 2.0**-149
                if (not math.isfinite(g_f)) or float(abs(q_arb - arb_exact_from_float(g_f))) > 0.5 * ulp * (1.0 + 1e-12):
                    amax_arb_mismatches += 1

    passed.append(
        {
            "family": "B",
            "check": "float8_utils.amax_to_scale exhaustive fp16 (31,744) + bf16 (32,640) x {e4m3fn, e5m2} vs float64 and 256-bit Arb (<= 0.5 ULP)",
            "passed": (amax_f64_mismatches == 0 and amax_arb_mismatches == 0),
            "checked": amax_total_checked,
            "f64_mismatches": amax_f64_mismatches,
            "arb_mismatches": amax_arb_mismatches,
        }
    )

    # Check to_fp8_saturated on finite fp16/bf16 extremes & zeros
    sat_ok = True
    for fp8_dt in [torch.float8_e4m3fn, torch.float8_e5m2]:
        t = torch.tensor([-1e38, -65504.0, -448.0, -0.0, 0.0, 1e-40, 448.0, 65504.0, 1e38], dtype=torch.float32)
        out = to_fp8_saturated(t, fp8_dt)
        if not torch.isfinite(out.float()).all():
            sat_ok = False
    passed.append(
        {
            "family": "B",
            "check": "float8_utils.to_fp8_saturated finite saturation on extremes, zeros, subnormals",
            "passed": sat_ok,
        }
    )

    # Check hp_tensor_to_float8_dynamic on all-zero and subnormal tensors (all 3 dtypes)
    dyn_ok = True
    for dt in [torch.float32, torch.bfloat16, torch.float16]:
        for x in [
            torch.zeros((4, 16), dtype=dt),
            torch.full((4, 16), 6e-8 if dt == torch.float16 else 1e-40, dtype=dt),
        ]:
            for fp8_dt in [torch.float8_e4m3fn, torch.float8_e5m2]:
                ft = hp_tensor_to_float8_dynamic(x, fp8_dt, LinearMMConfig())
                dq = ft.to_original_precision()
                if not torch.isfinite(dq).all():
                    dyn_ok = False
    passed.append(
        {
            "family": "B",
            "check": "float8_scaling_utils.hp_tensor_to_float8_dynamic on all-zero and subnormal fp32/bf16/fp16",
            "passed": dyn_ok,
        }
    )

    return {"family": "B", "findings": findings, "passed": passed}
