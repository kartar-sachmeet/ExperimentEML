"""Repro F9: to_nf4 zero-block -1.0 bias corruption and 2*scaler_absmax overflow to NaN."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.quantization import to_nf4


def main() -> None:
    # 1. All-zero block in a tensor with an outlier block dequantizes to nonzero constant (+0.248)
    x_zb = torch.full((16, 64), 0.1, dtype=torch.float32)
    x_zb[0] = 0.0
    x_zb[15] = 100.0
    nf_zb = to_nf4(x_zb, block_size=64, scaler_block_size=16)
    dq_zb = nf_zb.get_original_weight()
    assert nf_zb.quantized_data[0].item() == 0  # both nibbles idx 0 -> nf4[0] = -1.0
    assert abs(dq_zb[0, 0].item()) > 0.2, f"Expected nonzero bias on zero block, got {dq_zb[0, 0].item()}"

    # 2. fp16 scaler_absmax > 32768 overflows 2*scaler_absmax -> quantization_factor=0 -> NaN
    x_fp16 = torch.ones((64, 64), dtype=torch.float16)
    x_fp16[0] = 65000.0
    nf_16 = to_nf4(x_fp16, block_size=64, scaler_block_size=16)
    dq_16 = nf_16.get_original_weight()
    assert nf_16.quantization_factor[0].item() == 0.0
    assert torch.isnan(dq_16[:16]).all().item()

    print("REPRODUCED")


if __name__ == "__main__":
    main()
