"""Repro F8: _choose_qparams_affine_dont_preserve_zero is wrong whenever the row range excludes zero."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.quantization.quant_primitives import (
    MappingType,
    _choose_qparams_affine_dont_preserve_zero,
    dequantize_affine,
    quantize_affine,
)


def main() -> None:
    x = torch.full((1, 16), 5.0, dtype=torch.float32)
    s, zp = _choose_qparams_affine_dont_preserve_zero(
        x, MappingType.ASYMMETRIC, (1, 16), torch.int8
    )
    q = quantize_affine(x, (1, 16), s, zp, torch.int8)
    dq = dequantize_affine(q, (1, 16), s, zp, torch.int8, output_dtype=torch.float32)

    assert dq.abs().max().item() < 1e-30, f"Expected erasure to ~0, got {dq[0, 0].item()}"

    # Not only constants: [5, 6] also fails, because zero_point is clamped to [quant_min, quant_max]
    y = torch.linspace(5.0, 6.0, 16).reshape(1, 16)
    s, zp = _choose_qparams_affine_dont_preserve_zero(y, MappingType.ASYMMETRIC, (1, 16), torch.int8)
    dq = dequantize_affine(quantize_affine(y, (1, 16), s, zp, torch.int8), (1, 16), s, zp, torch.int8)
    assert (dq - y).abs().max().item() > 4.9
    print("REPRODUCED")


if __name__ == "__main__":
    main()
