"""Repro F10: _choose_qparams_and_quantize_scale_only_sinq produces NaN on zero/constant rows (fp16 & fp32)."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.quantization.quant_primitives import _choose_qparams_and_quantize_scale_only_sinq


def main() -> None:
    # 1. Default compute_dtype=float16: clamp(min=1e-8) rounds to 0.0 -> 0/0 = NaN on all-zero & constant
    x_zero = torch.zeros((4, 64), dtype=torch.float16)
    _, sr_z16, sc_z16 = _choose_qparams_and_quantize_scale_only_sinq(x_zero, group_size=64)
    assert torch.isnan(sr_z16).all().item() and torch.isnan(sc_z16).all().item()

    # 2. Constant nonzero tensor diverges to inf -> NaN even in compute_dtype=float32 (W_hat / 1e-8 per iter)
    x_const = torch.full((4, 64), 3.0, dtype=torch.float32)
    _, sr_c32, sc_c32 = _choose_qparams_and_quantize_scale_only_sinq(
        x_const, group_size=64, compute_dtype=torch.float32
    )
    assert torch.isnan(sr_c32).all().item() and torch.isnan(sc_c32).all().item()

    # 3. Control: all-zero in float32 stays finite (0 / 1e-8 == 0)
    _, sr_z32, sc_z32 = _choose_qparams_and_quantize_scale_only_sinq(
        torch.zeros((4, 64), dtype=torch.float32), group_size=64, compute_dtype=torch.float32
    )
    assert torch.isfinite(sr_z32).all().item() and torch.isfinite(sc_z32).all().item()

    print("REPRODUCED")


if __name__ == "__main__":
    main()
