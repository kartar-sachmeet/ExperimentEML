"""Repro F6: ASYMMETRIC choose_qparams_affine overflows (max - min) to +inf -> all-NaN dequantization."""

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
    for dt, mag in [(torch.float16, 40000.0), (torch.bfloat16, 2.0e38), (torch.float32, 2.0e38)]:
        x = torch.tensor([[-mag, mag, 0.0, 1.0]], dtype=dt)
        s, zp = choose_qparams_affine(x, MappingType.ASYMMETRIC, (1, 4), torch.int8)
        q = quantize_affine(x, (1, 4), s, zp, torch.int8)
        dq = dequantize_affine(q, (1, 4), s, zp, torch.int8, output_dtype=dt)
        assert torch.isinf(s).all().item(), f"Expected scale=+inf for {dt}, got {s}"
        assert torch.isnan(dq).all().item(), f"Expected all-NaN dequant for {dt}, got {dq}"

    print("REPRODUCED")


if __name__ == "__main__":
    main()
