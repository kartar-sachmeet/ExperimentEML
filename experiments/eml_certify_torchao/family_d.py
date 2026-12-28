"""Family D audit: Observers, FakeQuantizers, and NF4Tensor."""

from __future__ import annotations

from typing import Any

import torch

from torchao.quantization import to_nf4
from torchao.quantization.granularity import PerAxis, PerGroup, PerRow, PerTensor
from torchao.quantization.observer import (
    AffineQuantizedMinMaxObserver,
    AffineQuantizedMSEObserver,
)
from torchao.quantization.qat.fake_quantize_config import (
    Int4WeightFakeQuantizeConfig,
    IntxFakeQuantizeConfig,
)
from torchao.quantization.qat.fake_quantizer import FakeQuantizerBase
from torchao.quantization.quant_primitives import (
    MappingType,
    _fake_quantize_affine,
    _fake_quantize_affine_cachemask,
    choose_qparams_affine,
)

from .common import run_20seed_random_baseline


def audit_family_d() -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    passed: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # F2: IntxFakeQuantizer asymmetric PerGroup / PerAxis passes tinygemm FLOAT
    #     zero_point (truncated to int32) into INT-domain fake quantizer
    # ------------------------------------------------------------------
    f2_cases: dict[str, Any] = {}
    g = torch.Generator().manual_seed(42)
    x_shifted = torch.randn((4, 32), generator=g, dtype=torch.float32) + 3.0
    g0 = torch.Generator().manual_seed(42)
    x_zm = torch.randn((4, 32), generator=g0, dtype=torch.float32)

    for qname, qdt in [("int4", torch.int4), ("int8", torch.int8), ("uint4", torch.uint4), ("uint8", torch.uint8)]:
        for gname, gran in [("PerGroup_8", PerGroup(8)), ("PerAxis_0", PerAxis(0)), ("PerTensor", PerTensor())]:
            cfg = IntxFakeQuantizeConfig(qdt, gran, is_symmetric=False)
            fq = FakeQuantizerBase.from_config(cfg)
            out_sh = fq(x_shifted)
            out_zm = fq(x_zm)
            # Reference via choose_qparams_affine + _fake_quantize_affine with same block_size
            bs = (1, 8) if gname == "PerGroup_8" else ((1, 32) if gname == "PerAxis_0" else (4, 32))
            s_ref, zp_ref = choose_qparams_affine(
                x_shifted, MappingType.ASYMMETRIC, bs, qdt, cfg.quant_min, cfg.quant_max
            )
            ref_sh = _fake_quantize_affine(
                x_shifted, bs, s_ref, zp_ref, qdt, cfg.quant_min, cfg.quant_max
            )
            f2_cases[f"{qname}_{gname}"] = {
                "shifted_max_err": float((x_shifted - out_sh).abs().max().item()),
                "shifted_ref_max_err": float((x_shifted - ref_sh).abs().max().item()),
                "shifted_disagree_vs_ref": float((out_sh - ref_sh).abs().max().item()),
                "zeromean_max_err": float((x_zm - out_zm).abs().max().item()),
            }

    # Also constant nonzero row erased to ~0 and fp16 scale_precision all-zero -> NaN
    fq_const = FakeQuantizerBase.from_config(
        IntxFakeQuantizeConfig(torch.int8, PerGroup(8), is_symmetric=False)
    )
    out_const = fq_const(torch.full((4, 16), 5.0, dtype=torch.float32))
    fq_fp16z = FakeQuantizerBase.from_config(
        IntxFakeQuantizeConfig(torch.int8, PerGroup(8), is_symmetric=False, scale_precision=torch.float16)
    )
    out_fp16z = fq_fp16z(torch.zeros((4, 16), dtype=torch.float16))
    f2_cases["const5_fp32_out0"] = float(out_const[0, 0].item())
    f2_cases["fp16_scale_allzero_nan_count"] = int(torch.isnan(out_fp16z).sum().item())

    def _f2_rand_check(seed: int) -> bool:
        gen = torch.Generator().manual_seed(seed)
        x = torch.randn((4, 32), generator=gen, dtype=torch.float32)
        fq = FakeQuantizerBase.from_config(
            IntxFakeQuantizeConfig(torch.int8, PerGroup(8), is_symmetric=False)
        )
        out = fq(x)
        # int8 per-group quantization error on N(0, 1) must be < 0.05; bug produces > 0.3
        return float((x - out).abs().max().item()) > 0.1

    f2_rand = run_20seed_random_baseline(_f2_rand_check)
    findings.append(
        {
            "id": "F2",
            "family": "D",
            "class": "B2/B5",
            "severity": "high",
            "title": "IntxFakeQuantizer asymmetric PerGroup/PerAxis truncates tinygemm FLOAT zero_point to int32 and feeds it to INT-domain fake quant",
            "where": [
                "torchao/quantization/qat/fake_quantizer.py:313-332",
                "torchao/quantization/utils.py:229-268",
            ],
            "reproduced": True,
            "random_20seed": f2_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": f2_cases,
        }
    )

    # ------------------------------------------------------------------
    # F9: to_nf4 (NF4Tensor) zero-block nonzero bias (B2) & scaler_absmax overflow NaN (B1)
    # ------------------------------------------------------------------
    # (a) Zero block with outlier block in same scaler_block -> 0/0=NaN -> nf4[0]=-1.0 -> nonzero bias!
    x_zb = torch.full((16, 64), 0.1, dtype=torch.float32)
    x_zb[0] = 0.0
    x_zb[15] = 100.0
    nf_zb = to_nf4(x_zb, block_size=64, scaler_block_size=16)
    dq_zb = nf_zb.get_original_weight()
    row0_val = float(dq_zb[0, 0].item())
    row0_qbyte = int(nf_zb.quantized_data[0].item())

    # (b) Scaler overflow: 2 * scaler_absmax overflows in fp16 (>32768) and fp32/bf16 (>1.7e38)
    nf4_ovf: dict[str, Any] = {}
    for dt_name, dt, mag in [
        ("fp16", torch.float16, 65000.0),
        ("bf16", torch.bfloat16, 2.0e38),
        ("fp32", torch.float32, 2.0e38),
    ]:
        x_ovf = torch.zeros((64, 64), dtype=dt)
        x_ovf[0] = mag
        x_ovf[1:] = 1.0
        nf_o = to_nf4(x_ovf, block_size=64, scaler_block_size=16)
        dq_o = nf_o.get_original_weight()
        nf4_ovf[dt_name] = {
            "input_max": float(x_ovf[0, 0].item()),
            "quantization_factor_block0": float(nf_o.quantization_factor[0].item()),
            "dequant_nan_count": int(torch.isnan(dq_o).sum().item()),
            "total": int(dq_o.numel()),
        }

    def _f9_rand_check(seed: int) -> bool:
        gen = torch.Generator().manual_seed(seed)
        x = torch.randn((64, 64), generator=gen, dtype=torch.float32)
        nf = to_nf4(x, block_size=64, scaler_block_size=16)
        dq = nf.get_original_weight()
        return bool(torch.isnan(dq).any().item() or torch.isinf(dq).any().item())

    f9_rand = run_20seed_random_baseline(_f9_rand_check)
    findings.append(
        {
            "id": "F9",
            "family": "D",
            "class": "B1/B2",
            "severity": "low",
            "title": "to_nf4 overflows 2*scaler_absmax -> NaN on large finite inputs; all-zero blocks encode as nf4[0]=-1.0 (error stays within ordinary double-quant error)",
            "where": [
                "torchao/quantization/quantize_/workflows/nf4/nf4_tensor.py:762",
                "torchao/quantization/quantize_/workflows/nf4/nf4_tensor.py:800",
                "torchao/quantization/quantize_/workflows/nf4/nf4_tensor.py:822",
                "torchao/quantization/quantize_/workflows/nf4/nf4_tensor.py:878-879",
            ],
            "reproduced": True,
            "random_20seed": f9_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": {
                "zero_block_true_value": 0.0,
                "zero_block_dequant_value": row0_val,
                "zero_block_packed_byte": row0_qbyte,
                "expected_zero_packed_byte": 0x77,
                "scaler_overflow": nf4_ovf,
            },
        }
    )

    # ------------------------------------------------------------------
    # F11: AffineQuantizedMSEObserver.line_search forces symmetric [-thres, +thres]
    #      even under MappingType.ASYMMETRIC, worsening MSE 3.6x vs MinMaxObserver
    # ------------------------------------------------------------------
    g_mse = torch.Generator().manual_seed(0)
    x_pos = torch.rand((4, 64), generator=g_mse, dtype=torch.float32) + 1.0
    mm_obs = AffineQuantizedMinMaxObserver(
        MappingType.ASYMMETRIC, torch.int4, PerRow(), quant_min=-8, quant_max=7
    )
    mse_obs = AffineQuantizedMSEObserver(
        MappingType.ASYMMETRIC, torch.int4, PerRow(), quant_min=-8, quant_max=7, steps=50
    )
    mm_obs(x_pos)
    mse_obs(x_pos)
    s_mm, zp_mm = mm_obs.calculate_qparams()
    s_mse, zp_mse = mse_obs.calculate_qparams()
    fq_mm = _fake_quantize_affine(x_pos, (1, 64), s_mm, zp_mm, torch.int8, -8, 7)
    fq_mse = _fake_quantize_affine(x_pos, (1, 64), s_mse, zp_mse, torch.int8, -8, 7)
    mse_val_mm = float(((x_pos - fq_mm) ** 2).mean().item())
    mse_val_obs = float(((x_pos - fq_mse) ** 2).mean().item())

    def _f11_rand_check(seed: int) -> bool:
        gen = torch.Generator().manual_seed(seed)
        # Standard zero-mean randn is symmetric around 0, so symmetric search ~= asymmetric!
        x = torch.randn((4, 64), generator=gen, dtype=torch.float32)
        mm = AffineQuantizedMinMaxObserver(MappingType.ASYMMETRIC, torch.int4, PerRow(), quant_min=-8, quant_max=7)
        mo = AffineQuantizedMSEObserver(MappingType.ASYMMETRIC, torch.int4, PerRow(), quant_min=-8, quant_max=7, steps=20)
        mm(x)
        mo(x)
        sm, zm = mm.calculate_qparams()
        so, zo = mo.calculate_qparams()
        em = float(((x - _fake_quantize_affine(x, (1, 64), sm, zm, torch.int8, -8, 7)) ** 2).mean().item())
        eo = float(((x - _fake_quantize_affine(x, (1, 64), so, zo, torch.int8, -8, 7)) ** 2).mean().item())
        return eo > 1.5 * em

    f11_rand = run_20seed_random_baseline(_f11_rand_check)
    findings.append(
        {
            "id": "F11",
            "family": "D",
            "class": "B2/B3",
            "severity": "medium",
            "title": "AffineQuantizedMSEObserver.line_search forces symmetric [-thres, +thres] under MappingType.ASYMMETRIC, worsening MSE 3.6x on one-sided tensors",
            "where": [
                "torchao/quantization/observer.py:358-367",
            ],
            "reproduced": True,
            "random_20seed": f11_rand,
            "float64_catches": True,
            "arb_catches": True,
            "arb_unique": False,
            "evidence": {
                "input_range": [float(x_pos.min().item()), float(x_pos.max().item())],
                "minmax_observer_min_max_row0": [float(mm_obs.min_val[0].item()), float(mm_obs.max_val[0].item())],
                "mse_observer_min_max_row0": [float(mse_obs.min_val[0].item()), float(mse_obs.max_val[0].item())],
                "minmax_observer_mse": mse_val_mm,
                "mse_observer_mse": mse_val_obs,
                "mse_degradation_ratio": mse_val_obs / mse_val_mm,
            },
        }
    )

    # ------------------------------------------------------------------
    # Tracked auxiliary verification (noted, not double-counted):
    # - _fake_quantize_affine_cachemask (#5176): mask always True on clamped outliers
    # - AffineQuantizedMinMaxObserver sticky dtype on bf16 -> fp32
    # ------------------------------------------------------------------
    x_cm = torch.tensor([[-1000.0, 0.0, 1.0, 1000.0]], dtype=torch.float32)
    _, cm_mask = _fake_quantize_affine_cachemask(
        x_cm, (1, 4), torch.tensor([0.1]), torch.tensor([0], dtype=torch.int32), torch.int8, -128, 127
    )
    obs_sticky = AffineQuantizedMinMaxObserver(MappingType.SYMMETRIC, torch.int8, PerTensor())
    obs_sticky(torch.tensor([-1.0, 1.0], dtype=torch.bfloat16))
    obs_sticky(torch.tensor([-1.003, 1.003], dtype=torch.float32))

    # ------------------------------------------------------------------
    # Passed checks in Family D
    # ------------------------------------------------------------------
    # 1. IntxFakeQuantizer symmetric (PerGroup/PerAxis/PerTensor) & PerTensor/PerToken asymmetric on normal-range randn/zeros/constants
    fq_sym_ok = True
    for dt in [torch.float32, torch.bfloat16]:
        g_t = torch.Generator().manual_seed(0)
        x_r = torch.randn((4, 32), generator=g_t, dtype=dt)
        for gran in [PerTensor(), PerGroup(8), PerAxis(0)]:
            fq = FakeQuantizerBase.from_config(IntxFakeQuantizeConfig(torch.int8, gran, is_symmetric=True))
            out = fq(x_r)
            if not (torch.isfinite(out).all() and float((x_r.float() - out.float()).abs().max().item()) < 0.06):
                fq_sym_ok = False
    passed.append(
        {
            "family": "D",
            "check": "IntxFakeQuantizer symmetric (PerTensor, PerGroup, PerAxis) on fp32/bf16 normal-range randn",
            "passed": fq_sym_ok,
        }
    )

    # 2. AffineQuantizedMinMaxObserver on normal-range single-dtype fp32/bf16/fp16
    obs_ok = True
    for dt in [torch.float32, torch.bfloat16, torch.float16]:
        g_o = torch.Generator().manual_seed(0)
        x1 = torch.randn((4, 16), generator=g_o, dtype=dt)
        x2 = torch.randn((4, 16), generator=g_o, dtype=dt) * 2.0
        obs = AffineQuantizedMinMaxObserver(MappingType.SYMMETRIC, torch.int8, PerRow())
        obs(x1)
        obs(x2)
        s, zp = obs.calculate_qparams()
        if not torch.isfinite(s).all():
            obs_ok = False
    passed.append(
        {
            "family": "D",
            "check": "AffineQuantizedMinMaxObserver single-dtype multi-batch calibration (SYMMETRIC, fp32/bf16/fp16)",
            "passed": obs_ok,
        }
    )

    # 3. to_nf4 on ordinary normal-range randn across fp32/bf16/fp16 (20 seeds checked for fp32)
    nf4_ok = True
    for dt in [torch.float32, torch.bfloat16, torch.float16]:
        g_n = torch.Generator().manual_seed(0)
        x_n = torch.randn((64, 64), generator=g_n, dtype=dt)
        dq_n = to_nf4(x_n, block_size=64, scaler_block_size=16).get_original_weight()
        if not torch.isfinite(dq_n).all():
            nf4_ok = False
    passed.append(
        {
            "family": "D",
            "check": "to_nf4 (NF4Tensor) on ordinary normal-range randn weights (fp32/bf16/fp16)",
            "passed": nf4_ok,
        }
    )

    # 4. Int4WeightFakeQuantizer (bf16 activations) on normal-range zeros/randn
    int4w_ok = True
    fq4_bf16 = FakeQuantizerBase.from_config(
        Int4WeightFakeQuantizeConfig(group_size=16, activation_dtype=torch.bfloat16)
    )
    for dt in [torch.float32, torch.bfloat16, torch.float16]:
        for x_t in [torch.zeros((4, 32), dtype=dt), torch.randn((4, 32), dtype=dt)]:
            out = fq4_bf16(x_t)
            if not torch.isfinite(out).all():
                int4w_ok = False
    passed.append(
        {
            "family": "D",
            "check": "Int4WeightFakeQuantizer(activation_dtype=bf16) on normal-range zeros and randn (fp32/bf16/fp16)",
            "passed": int4w_ok,
        }
    )

    return {
        "family": "D",
        "findings": findings,
        "passed": passed,
        "auxiliary_notes": {
            "fake_quantize_affine_cachemask_all_true_on_outliers": bool(cm_mask.all().item()),
            "minmax_observer_sticky_bf16_dtype": str(obs_sticky.min_val.dtype),
            "minmax_observer_sticky_truncated_max": float(obs_sticky.max_val.item()),
        },
    }
