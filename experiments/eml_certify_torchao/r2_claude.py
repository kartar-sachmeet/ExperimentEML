"""Round 2 (Claude) adversarial re-measurement of the Round 1 torchao findings.

Every number quoted in AUDIT_R2_TORCHAO_CLAUDE.md that is not already in Round 1 is computed here,
against literal upstream code. `CLASSIFICATION` is the Round 2 verdict per finding.
"""

from __future__ import annotations

from typing import Any

import torch

from torchao.prototype.mx_formats.config import ScaleCalculationMode
from torchao.prototype.mx_formats.mx_tensor import to_dtype, to_mx
from torchao.prototype.mx_formats.nvfp4_tensor import NVFP4Tensor, per_tensor_amax_to_scale
from torchao.quantization import (
    Int8DynamicActivationIntxWeightConfig,
    IntxWeightOnlyConfig,
    quantize_,
    to_nf4,
)
from torchao.quantization.granularity import PerAxis, PerGroup, PerRow, PerTensor
from torchao.quantization.observer import AffineQuantizedMinMaxObserver, AffineQuantizedMSEObserver
from torchao.quantization.qat import IntxFakeQuantizeConfig
from torchao.quantization.qat.fake_quantizer import FakeQuantizerBase
from torchao.quantization.quant_primitives import (
    MappingType,
    _choose_qparams_affine_dont_preserve_zero,
    _choose_qparams_and_quantize_scale_only_sinq,
    _choose_scale_float8,
    _dequantize_affine_float8,
    _fake_quantize_affine,
    _quantize_affine_float8,
    choose_qparams_affine,
    dequantize_affine,
    quantize_affine,
)

PR_WORTHY = "CONFIRMED_PR_WORTHY_UNREPORTED"
TRACKED = "CONFIRMED_ALREADY_TRACKED"
LOW = "CONFIRMED_REAL_LOW_SEVERITY"
DOWNGRADED = "DOWNGRADED_NOT_A_BUG"

CLASSIFICATION: dict[str, str] = {
    "F1": TRACKED,
    "F2": TRACKED,
    "F3": TRACKED,
    "F4": TRACKED,
    "F5": LOW,
    "F6": LOW,
    "F7": PR_WORTHY,
    "F8": LOW,
    "F9": LOW,
    "F10": LOW,
    "F11": PR_WORTHY,
}

# Findings where Round 1 actually evaluated a float64 / Arb reference. The other eight are caught by
# plain finiteness or error assertions; their Round 1 "catches" flags were hard-coded.
ORACLE_EVALUATED = ("F3", "F6", "F7")


def _randn(seed: int, *shape: int, dtype: torch.dtype = torch.float32) -> torch.Tensor:
    return torch.randn(shape, generator=torch.Generator().manual_seed(seed), dtype=dtype)


def f1_fix_coverage() -> dict[str, Any]:
    """Open PR #5234 (upcast before divide) vs #4714 (clamp in the input dtype) on all fp16 maxima."""
    v = torch.arange(1, 0x7C00, dtype=torch.int16).view(torch.float16)
    x = torch.stack([v, torch.zeros_like(v)], dim=1)
    out: dict[str, Any] = {}
    for name, dt in (("e4m3fn", torch.float8_e4m3fn), ("e5m2", torch.float8_e5m2)):
        fmax = torch.finfo(dt).max
        amax = x.abs().amax(1, keepdim=True)
        scales = {
            "current": _choose_scale_float8(x, [1, 2], dt),
            "pr_5234": (amax.float() / fmax).clamp(min=torch.finfo(torch.float32).smallest_normal),
            "pr_4714": (amax.clamp(min=1e-12) / fmax).float(),
        }
        out[name] = {}
        for label, s in scales.items():
            dq = _dequantize_affine_float8(_quantize_affine_float8(x, s, dt), s, torch.float32)
            rel = ((dq[:, 0] - v.float()) / v.float()).abs()
            out[name][label] = {
                "nan_rows": int(dq.isnan().any(1).sum()),
                "rows_nan_or_rel_err_over_5pct": int(((rel > 0.05) | rel.isnan()).sum()),
            }
    return out


def f3_public_reach() -> dict[str, Any]:
    x = _randn(0, 4, 32)

    def err(dtype: torch.dtype, gran: Any, mapping: MappingType) -> float:
        fq = FakeQuantizerBase.from_config(IntxFakeQuantizeConfig(dtype, gran, mapping_type=mapping))
        return float((fq(x) - x).abs().max())

    noclip, sym = MappingType.SYMMETRIC_NO_CLIPPING_ERR, MappingType.SYMMETRIC
    return {
        "qat_uint8_PerTensor_no_clipping_max_err": err(torch.uint8, PerTensor(), noclip),
        "qat_int8_PerTensor_no_clipping_max_err": err(torch.int8, PerTensor(), noclip),
        # Separate lead, not F3: plain SYMMETRIC also fails, because zero_point is 0 on [0, 255]
        "lead_qat_uint8_PerGroup_symmetric_max_err": err(torch.uint8, PerGroup(8), sym),
        "lead_qat_uint8_PerTensor_symmetric_max_err": err(torch.uint8, PerTensor(), sym),
    }


def f4_fix_coverage() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for amax in (0.0, 1e-36):
        x = torch.zeros(2, 16)
        x[0, 0] = amax
        pts = per_tensor_amax_to_scale(x.abs().max())
        fixes = {
            "current": pts,
            "pr_5002_diff": torch.where(pts == 0, torch.ones_like(pts), pts),
            "pr_5002_review_clamp": per_tensor_amax_to_scale(x.abs().max().clamp(min=1e-12)),
        }
        out[f"amax_{amax:g}"] = {}
        for label, scale in fixes.items():
            dq = NVFP4Tensor.to_nvfp4(x, per_tensor_scale=scale).dequantize()
            out[f"amax_{amax:g}"][label] = {
                "nan": int(dq.isnan().sum()),
                "corrupted_zero_slots": int(((dq != 0) & (x == 0) & ~dq.isnan()).sum()),
            }
    return out


def f5_counterfactual() -> dict[str, Any]:
    """RCEIL picks the scale EVEN should have picked: the block maximum still decodes to +inf."""
    x = torch.zeros(1, 32)
    x[0, 0], x[0, 1] = 3.38e38, 1e38
    out: dict[str, Any] = {}
    for mode in (ScaleCalculationMode.EVEN, ScaleCalculationMode.RCEIL):
        s, q = to_mx(x, torch.float8_e4m3fn, 32, scaling_mode=mode)
        dq = to_dtype(q, s, torch.float8_e4m3fn, 32, torch.float32)
        out[mode.value] = {
            "e8m0_u8": int(s.view(torch.uint8)),
            "nan": int(dq.isnan().sum()),
            "inf": int(dq.isinf().sum()),
        }
    return out


def f6_public_reach() -> dict[str, Any]:
    torch.manual_seed(0)
    m = torch.nn.Sequential(torch.nn.Linear(64, 8, bias=False)).half()
    quantize_(m, Int8DynamicActivationIntxWeightConfig(weight_dtype=torch.int8, weight_granularity=PerAxis(0)))
    x = _randn(0, 2, 64, dtype=torch.float16)
    out = {"ordinary_nan": int(m(x).isnan().sum())}
    x[0, 0] = 60000.0
    out["one_sided_60000_nan"] = int(m(x).isnan().sum())
    x[0, 0], x[0, 1] = 40000.0, -40000.0
    out["spread_80000_nan"] = int(m(x).isnan().sum())
    return out


def f7_scope() -> dict[str, Any]:
    v = torch.arange(1, 0x7C00, dtype=torch.int16).view(torch.float16)
    x = torch.stack([v, v * 0.5, torch.zeros_like(v), -v * 0.5], dim=1)
    out: dict[str, Any] = {}
    # utils.py:179 passes the fp32 floor; open PR #5241 changes it to finfo(x.dtype).smallest_normal
    for label, dt in (("current", torch.float32), ("pr_5241", torch.float16)):
        s, zp = choose_qparams_affine(
            x, MappingType.SYMMETRIC, (1, 4), torch.int8, -128, 127,
            eps=torch.finfo(dt).smallest_normal, zero_point_dtype=torch.int64,
        )
        fq = _fake_quantize_affine(x, (1, 4), s, zp, torch.int8, -128, 127)
        out[f"dynamically_quantize_per_channel_nan_rows_{label}"] = int(fq.isnan().any(1).sum())

    # Public, untracked reach: fp32 model + fp16 weight scales (quant_api.py:1390-1411)
    configs = {
        "IntxWeightOnlyConfig": lambda sd: IntxWeightOnlyConfig(
            weight_dtype=torch.int8, granularity=PerAxis(0), scale_dtype=sd
        ),
        "Int8DynamicActivationIntxWeightConfig": lambda sd: Int8DynamicActivationIntxWeightConfig(
            weight_dtype=torch.int8, weight_granularity=PerAxis(0), weight_scale_dtype=sd
        ),
    }
    w = _randn(0, 8, 64) * 0.02
    w[4] *= 0.01  # one small-magnitude channel, amax ~6e-4
    out["small_row_amax"] = float(w[4].abs().max())
    for name, make in configs.items():
        for sd_name, sd in (("default_scale", None), ("fp16_scale", torch.float16)):
            m = torch.nn.Sequential(torch.nn.Linear(64, 8, bias=False))
            m[0].weight.data = w.clone()
            quantize_(m, make(sd))
            dq = m[0].weight.dequantize()
            out[f"{name}_{sd_name}"] = {
                "small_row_distinct_codes": int(m[0].weight.qdata[4].unique().numel()),
                "small_row_rel_err": float((dq - w)[4].norm() / w[4].norm()),
                "row0_rel_err": float((dq - w)[0].norm() / w[0].norm()),
            }
    return out


def f8_mechanism() -> dict[str, Any]:
    """The clamp at :1435 breaks every range that excludes zero, not only constant rows."""
    out: dict[str, Any] = {}
    g = torch.Generator().manual_seed(0)
    base = torch.rand((1, 64), generator=g)
    for lo in (1.0, 5.0):
        x = base + lo
        for label, fn in (
            ("dont_preserve_zero", _choose_qparams_affine_dont_preserve_zero),
            ("preserve_zero", choose_qparams_affine),
        ):
            s, zp = fn(x, MappingType.ASYMMETRIC, (1, 64), torch.int8)
            dq = dequantize_affine(quantize_affine(x, (1, 64), s, zp, torch.int8), (1, 64), s, zp, torch.int8)
            out[f"range_{lo:g}_{lo + 1:g}_{label}_max_err"] = float((dq - x).abs().max())
    return out


def f9_neighbour_control() -> dict[str, Any]:
    x = torch.full((16, 64), 0.1)
    x[0], x[15] = 0.0, 100.0
    err = (to_nf4(x, 64, 16).get_original_weight() - x).abs()
    w = _randn(0, 256, 256) * 0.02
    w[5] = 0.0
    werr = (to_nf4(w, 64, 256).get_original_weight() - w).abs()
    return {
        "round1_zero_block_err": float(err[0].max()),
        "round1_ordinary_neighbour_block_err": float(err[1].max()),
        "realistic_zero_row_err": float(werr[5].max()),
        "realistic_mean_abs_err": float(werr.mean()),
    }


def f10_shape_dependence() -> dict[str, Any]:
    out: dict[str, Any] = {"nan_seeds_of_20": {}}
    for shape in ((4, 64), (8, 64), (32, 64), (128, 256)):
        flagged = 0
        for seed in range(20):
            _, sr, sc = _choose_qparams_and_quantize_scale_only_sinq(_randn(seed, *shape), group_size=64)
            flagged += bool(sr.isnan().any() or sc.isnan().any())
        out["nan_seeds_of_20"]["x".join(map(str, shape))] = flagged
    x = _randn(0, 128, 256) * 0.02
    x[3] = 0.0
    _, sr, _ = _choose_qparams_and_quantize_scale_only_sinq(x, group_size=64)
    out["one_zero_row_fp16_nan_scale_rows"] = [int(sr.isnan().sum()), int(sr.numel())]
    return out


def f11_one_sided_baseline() -> dict[str, Any]:
    """MSE observer vs MinMax on ordinary one-sided activations, 20 seeds each."""
    dists = {
        "relu": lambda t: t.relu(),
        "gelu": torch.nn.functional.gelu,
        "sigmoid": torch.sigmoid,
        "randn_control": lambda t: t,
    }
    out: dict[str, Any] = {}
    for name, fn in dists.items():
        ratios = []
        for seed in range(20):
            x = fn(_randn(seed, 8, 512))
            mse = []
            for cls, kw in ((AffineQuantizedMinMaxObserver, {}), (AffineQuantizedMSEObserver, {"steps": 100})):
                obs = cls(MappingType.ASYMMETRIC, torch.int8, PerRow(), quant_min=-8, quant_max=7, **kw)
                obs(x)
                s, zp = obs.calculate_qparams()
                fq = _fake_quantize_affine(x, (1, 512), s, zp, torch.int8, -8, 7)
                mse.append(float(((x - fq) ** 2).mean()))
            ratios.append(mse[1] / mse[0])
        out[name] = {
            "seeds_worse_than_minmax_of_20": sum(r > 1.0001 for r in ratios),
            "mean_mse_ratio": sum(ratios) / len(ratios),
        }
    return out


def passed_check_accuracy() -> dict[str, float]:
    """Round 1's SYMMETRIC 'pass' only asserted finiteness; measure max |error| / scale instead."""
    out = {}
    for name, dt in (("fp32", torch.float32), ("bf16", torch.bfloat16), ("fp16", torch.float16)):
        worst = 0.0
        for seed in range(20):
            x = _randn(seed, 8, 32, dtype=dt)
            s, zp = choose_qparams_affine(x, MappingType.SYMMETRIC, (1, 32), torch.int8)
            dq = dequantize_affine(
                quantize_affine(x, (1, 32), s, zp, torch.int8), (1, 32), s, zp, torch.int8,
                output_dtype=torch.float32,
            )
            worst = max(worst, float(((dq - x.float()).abs() / s.float()[:, None]).max()))
        out[f"int8_{name}_max_err_in_steps"] = worst
    return out


def run_r2() -> dict[str, Any]:
    return {
        "F1": f1_fix_coverage(),
        "F3": f3_public_reach(),
        "F4": f4_fix_coverage(),
        "F5": f5_counterfactual(),
        "F6": f6_public_reach(),
        "F7": f7_scope(),
        "F8": f8_mechanism(),
        "F9": f9_neighbour_control(),
        "F10": f10_shape_dependence(),
        "F11": f11_one_sided_baseline(),
        "passed_check_accuracy": passed_check_accuracy(),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_r2(), indent=2))
