"""Repro F1: _choose_scale_float8 / Float8Tensor.from_hp / Float8FakeQuantizer NaN on zero and small fp16 rows."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.quantization.granularity import PerRow
from torchao.quantization.qat.fake_quantize_config import (
    Float8FakeQuantizeConfig,
    Int4WeightFakeQuantizeConfig,
)
from torchao.quantization.qat.fake_quantizer import FakeQuantizerBase
from torchao.quantization.quantize_.workflows.float8.float8_tensor import Float8Tensor


def main() -> None:
    # 1. All-zero row in Float8Tensor.from_hp (fp32 e4m3fn)
    x_zero = torch.zeros((4, 16), dtype=torch.float32)
    ft_zero = Float8Tensor.from_hp(x_zero, float8_dtype=torch.float8_e4m3fn, granularity=PerRow())
    dq_zero = ft_zero.dequantize()
    assert ft_zero.scale[0].item() == 0.0
    assert torch.isnan(dq_zero).all().item()

    # 2. Small normal fp16 row (max_abs = 1e-3) with e5m2 underflows max_abs / 57344 to 0.0 in fp16
    x_fp16 = torch.tensor([[1e-3, 0.0, -1e-3, 0.0] * 4], dtype=torch.float16)
    ft_fp16 = Float8Tensor.from_hp(x_fp16, float8_dtype=torch.float8_e5m2, granularity=PerRow())
    dq_fp16 = ft_fp16.dequantize()
    assert ft_fp16.scale.item() == 0.0
    assert torch.isnan(dq_fp16).any().item()

    # 3. Int4WeightFakeQuantizer passes hp_value_lb=1e-12 which rounds to 0.0 in fp16 -> all NaN
    fq4 = FakeQuantizerBase.from_config(
        Int4WeightFakeQuantizeConfig(group_size=16, activation_dtype=torch.float8_e4m3fn)
    )
    out_fq4 = fq4(torch.zeros((4, 32), dtype=torch.float16))
    assert torch.isnan(out_fq4).all().item()

    # 4. Float8FakeQuantizer all-zero fp32 -> all NaN
    fq8 = FakeQuantizerBase.from_config(Float8FakeQuantizeConfig(torch.float8_e4m3fn, PerRow()))
    out_fq8 = fq8(x_zero)
    assert torch.isnan(out_fq8).all().item()

    print("REPRODUCED")


if __name__ == "__main__":
    main()
