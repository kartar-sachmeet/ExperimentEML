"""Repro F4: Two-level NVFP4 returns all-NaN on zero tensors and corrupts zeros on amax < 7.9e-36."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.prototype.mx_formats.nvfp4_tensor import NVFP4Tensor, per_tensor_amax_to_scale


def main() -> None:
    # 1. All-zero tensor -> per_tensor_scale=0 -> NaN scales and all-NaN dequantization
    x0 = torch.zeros((2, 32), dtype=torch.bfloat16)
    pts0 = per_tensor_amax_to_scale(torch.max(torch.abs(x0)))
    nv0 = NVFP4Tensor.to_nvfp4(x0, block_size=16, per_tensor_scale=pts0)
    dq0 = nv0.dequantize()
    assert torch.isnan(nv0.scale.float()).all().item()
    assert torch.isnan(dq0).all().item()

    # 2. Normal bf16/fp32 tensor with amax = 1e-36 (< 7.899e-36):
    #    1.0 / per_tensor_scale overflows to inf -> 0.0 * inf = -NaN -> f4(-NaN) = -1.5!
    x_small = torch.tensor([[1e-36, 0.0] * 16, [1e-36, -1e-36] * 16], dtype=torch.float32)
    pts_s = per_tensor_amax_to_scale(torch.max(torch.abs(x_small)))
    nv_s = NVFP4Tensor.to_nvfp4(x_small, block_size=16, per_tensor_scale=pts_s)
    dq_s = nv_s.dequantize()
    assert torch.isinf(1.0 / pts_s).item()
    assert dq_s[0, 1].item() < -2e-37, f"Expected corrupted nonzero at zero slot, got {dq_s[0, 1].item()}"

    print("REPRODUCED")


if __name__ == "__main__":
    main()
