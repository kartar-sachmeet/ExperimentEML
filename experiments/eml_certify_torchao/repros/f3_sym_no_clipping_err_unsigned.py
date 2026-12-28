"""Repro F3: SYMMETRIC_NO_CLIPPING_ERR divides by quant_min=0 and quant_max on uint8/uint4."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.quantization.quant_primitives import (
    MappingType,
    choose_qparams_affine,
    dequantize_affine,
    quantize_affine,
)


def main() -> None:
    # 1. Positive tensor clipped by ~50% (x=3.0 -> dq=1.494)
    x_pos = torch.tensor([[0.0, 1.0, 2.0, 3.0]], dtype=torch.float32)
    s_pos, zp_pos = choose_qparams_affine(
        x_pos, MappingType.SYMMETRIC_NO_CLIPPING_ERR, (1, 4), torch.uint8
    )
    q_pos = quantize_affine(x_pos, (1, 4), s_pos, zp_pos, torch.uint8)
    dq_pos = dequantize_affine(q_pos, (1, 4), s_pos, zp_pos, torch.uint8, output_dtype=torch.float32)
    assert (x_pos - dq_pos).abs().max().item() > 1.5

    # 2. All-negative tensor silently erased to ~0 (scale = eps = 1.175e-38)
    x_neg = torch.tensor([[-4.0, -3.0, -2.0, -1.0]], dtype=torch.float32)
    s_neg, zp_neg = choose_qparams_affine(
        x_neg, MappingType.SYMMETRIC_NO_CLIPPING_ERR, (1, 4), torch.uint8
    )
    q_neg = quantize_affine(x_neg, (1, 4), s_neg, zp_neg, torch.uint8)
    dq_neg = dequantize_affine(q_neg, (1, 4), s_neg, zp_neg, torch.uint8, output_dtype=torch.float32)
    assert dq_neg.abs().max().item() < 1e-30

    print("REPRODUCED")


if __name__ == "__main__":
    main()
