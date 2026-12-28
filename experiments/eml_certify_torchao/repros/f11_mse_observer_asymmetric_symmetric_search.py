"""Repro F11: AffineQuantizedMSEObserver forces symmetric [-thres, +thres] under ASYMMETRIC mapping."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.quantization.granularity import PerRow
from torchao.quantization.observer import (
    AffineQuantizedMinMaxObserver,
    AffineQuantizedMSEObserver,
)
from torchao.quantization.quant_primitives import MappingType, _fake_quantize_affine


def main() -> None:
    torch.manual_seed(0)
    x = torch.rand((4, 64), dtype=torch.float32) + 1.0  # strictly positive [1.0, 2.0]

    mm = AffineQuantizedMinMaxObserver(
        MappingType.ASYMMETRIC, torch.int4, PerRow(), quant_min=-8, quant_max=7
    )
    mse = AffineQuantizedMSEObserver(
        MappingType.ASYMMETRIC, torch.int4, PerRow(), quant_min=-8, quant_max=7, steps=50
    )
    mm(x)
    mse(x)
    s_mm, zp_mm = mm.calculate_qparams()
    s_mse, zp_mse = mse.calculate_qparams()

    err_mm = ((x - _fake_quantize_affine(x, (1, 64), s_mm, zp_mm, torch.int8, -8, 7)) ** 2).mean().item()
    err_mse = ((x - _fake_quantize_affine(x, (1, 64), s_mse, zp_mse, torch.int8, -8, 7)) ** 2).mean().item()
    assert mse.min_val[0].item() < 0.0, "MSEObserver wrongly set negative min_val on strictly positive input"
    assert err_mse > 3.0 * err_mm, f"Expected >3x MSE degradation, got {err_mse / err_mm:.2f}x"

    # Ordinary ReLU activations: the MSE-minimizing observer loses to plain MinMax on every seed
    for seed in range(5):
        torch.manual_seed(seed)
        a = torch.randn(8, 512).relu()
        errs = []
        for cls in (AffineQuantizedMinMaxObserver, AffineQuantizedMSEObserver):
            obs = cls(MappingType.ASYMMETRIC, torch.int8, PerRow(), quant_min=-8, quant_max=7)
            obs(a)
            s, zp = obs.calculate_qparams()
            errs.append(((a - _fake_quantize_affine(a, (1, 512), s, zp, torch.int8, -8, 7)) ** 2).mean().item())
        assert errs[1] > 1.5 * errs[0], errs

    print("REPRODUCED")


if __name__ == "__main__":
    main()
