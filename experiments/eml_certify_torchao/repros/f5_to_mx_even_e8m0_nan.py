"""Repro F5: to_mx(ScaleCalculationMode.EVEN) overflows int32 bit-addition to E8M0 255 (NaN)."""

import sys
from pathlib import Path

if str(Path("/tmp/torchao_audit")) not in sys.path:
    sys.path.insert(0, "/tmp/torchao_audit")

import torch
from torchao.prototype.mx_formats.config import ScaleCalculationMode
from torchao.prototype.mx_formats.mx_tensor import to_dtype, to_mx


def main() -> None:
    x = torch.zeros((1, 32), dtype=torch.bfloat16)
    x[0, 0] = 3.38e38  # strictly finite bf16 (max = 3.3895e38)

    s_even, q_even = to_mx(x, torch.float8_e4m3fn, 32, scaling_mode=ScaleCalculationMode.EVEN)
    dq_even = to_dtype(q_even, s_even, torch.float8_e4m3fn, 32, torch.bfloat16)
    assert s_even.view(torch.uint8).item() == 255
    assert torch.isnan(dq_even).all().item()

    # Control: FLOOR succeeds on the identical finite input
    s_floor, q_floor = to_mx(x, torch.float8_e4m3fn, 32, scaling_mode=ScaleCalculationMode.FLOOR)
    dq_floor = to_dtype(q_floor, s_floor, torch.float8_e4m3fn, 32, torch.bfloat16)
    assert s_floor.view(torch.uint8).item() == 246
    assert torch.isfinite(dq_floor).all().item()

    print("REPRODUCED")


if __name__ == "__main__":
    main()
