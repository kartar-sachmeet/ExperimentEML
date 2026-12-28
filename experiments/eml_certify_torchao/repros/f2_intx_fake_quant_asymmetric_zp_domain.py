"""Repro F2: IntxFakeQuantizer asymmetric PerGroup/PerAxis truncates tinygemm FLOAT zero_point to int32."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.quantization.granularity import PerGroup, PerTensor
from torchao.quantization.qat.fake_quantize_config import IntxFakeQuantizeConfig
from torchao.quantization.qat.fake_quantizer import FakeQuantizerBase


def main() -> None:
    torch.manual_seed(42)
    x = torch.randn((4, 32), dtype=torch.float32) + 3.0

    fq_tensor = FakeQuantizerBase.from_config(
        IntxFakeQuantizeConfig(torch.int8, PerTensor(), is_symmetric=False)
    )
    fq_group = FakeQuantizerBase.from_config(
        IntxFakeQuantizeConfig(torch.int8, PerGroup(8), is_symmetric=False)
    )

    err_tensor = (x - fq_tensor(x)).abs().max().item()
    err_group = (x - fq_group(x)).abs().max().item()
    assert err_tensor < 0.02, f"Expected accurate PerTensor int8, got {err_tensor}"
    assert err_group > 3.0, f"Expected catastrophic PerGroup error, got {err_group}"

    # Constant nonzero row erased to ~0
    x_const = torch.full((4, 16), 5.0, dtype=torch.float32)
    out_const = fq_group(x_const)
    assert (x_const - out_const).abs().max().item() > 4.9

    print("REPRODUCED")


if __name__ == "__main__":
    main()
