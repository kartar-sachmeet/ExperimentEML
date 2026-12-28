"""Repro F7: quantize_affine fp16 (1.0/scale) overflow collapses nonzeros to +/-127 and turns zeros to NaN."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.quantization import IntxWeightOnlyConfig, quantize_
from torchao.quantization.granularity import PerAxis
from torchao.quantization.quant_primitives import (
    _fake_quantize_affine,
    _quantize_affine_no_dtype_cast,
    dequantize_affine,
)
from torchao.quantization.utils import dynamically_quantize_per_channel


def main() -> None:
    x = torch.tensor(
        [[0.001, 0.0005, 0.0001, 0.0, -0.0001, -0.0005, -0.001, 0.0]],
        dtype=torch.float16,
    )
    q, s, zp = dynamically_quantize_per_channel(x, -128, 127, torch.int8)
    q_raw = _quantize_affine_no_dtype_cast(x, [1, 8], s, zp, -128, 127)
    dq = dequantize_affine(q, (1, 8), s, zp, torch.int8, -128, 127, output_dtype=torch.float16)
    fq = _fake_quantize_affine(x, (1, 8), s, zp, torch.int8, -128, 127)

    # 1.0 / scale overflows fp16 to +inf
    assert torch.isinf(1.0 / s).all().item()
    # Nonzero 0.0001 should quantize to ~13, instead saturates to 127 (1-bit sign collapse)
    assert q[0, 2].item() == 127
    # Zero element becomes NaN in raw/fake-quant, disagreeing with int8-cast dequant (0.0)
    assert torch.isnan(q_raw[0, 3]).item()
    assert torch.isnan(fq[0, 3]).item()
    assert dq[0, 3].item() == 0.0

    # Public config, not covered by open PR #5241: fp32 weights with fp16 scales. A small row keeps
    # only its signs (codes -128/127), while the default fp32 scale is accurate.
    torch.manual_seed(0)
    w = torch.randn(8, 64) * 0.02
    w[4] *= 0.01
    rel_err = {}
    for scale_dtype in (None, torch.float16):
        m = torch.nn.Sequential(torch.nn.Linear(64, 8, bias=False))
        m[0].weight.data = w.clone()
        quantize_(m, IntxWeightOnlyConfig(weight_dtype=torch.int8, granularity=PerAxis(0), scale_dtype=scale_dtype))
        rel_err[scale_dtype] = ((m[0].weight.dequantize() - w)[4].norm() / w[4].norm()).item()
    assert m[0].weight.qdata[4].unique().tolist() == [-128, 127]
    assert rel_err[None] < 0.02 and rel_err[torch.float16] > 1.0, rel_err

    print("REPRODUCED")


if __name__ == "__main__":
    main()
