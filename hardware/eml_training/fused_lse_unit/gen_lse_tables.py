"""Generate ROM tables (.hex) and PyTorch float64 autograd golden fixture for
`eml_fused_signed4_lane.v` (Q10.22 fixed-point, 0 hardware multipliers).

Outputs in hardware/eml_training/fused_lse_unit/:
  - loge0.hex .. loge3.hex : 256 x 32-bit byte-slice tables for z * log2(e)
  - exp2.hex               : 1024 x 38-bit {base[23:0], slope[13:0]} for 2^f, f in [0,1)
  - ln_tab.hex             : 1024 x 36-bit {base[22:0], slope[12:0]} for ln(1+f), f in [0,1)
  - signed4_fixture.txt    : (B=16, D_in=32, D_out=32) inputs, weights, upstream g,
                             and exact PyTorch float64 autograd (y, dx, dA, dB, dC, dD, dbias).
"""

from __future__ import annotations

import math
from pathlib import Path
import torch

D = Path(__file__).resolve().parent
FRAC_BITS = 22
SCALE = 1 << FRAC_BITS
LOG2E = math.log2(math.e)
LN2 = math.log(2.0)


def f_to_q10_22(v: float) -> int:
    q = int(round(v * SCALE))
    if q >= (1 << 31):
        q = (1 << 31) - 1
    if q < -(1 << 31):
        q = -(1 << 31)
    return q & 0xFFFFFFFF


def gen_tables() -> None:
    # 1. Byte-slice tables for signed 32-bit Q10.22 z -> Q10.22 z * log2(e)
    for b in range(4):
        lines = []
        for idx in range(256):
            val = idx - 256 if (b == 3 and idx >= 128) else idx
            term = val * (1 << (8 * b))
            prod = int(round(term * LOG2E))
            lines.append(f"{prod & 0xFFFFFFFF:08x}")
        (D / f"loge{b}.hex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 2. exp2.hex: 1024 entries for 2^(f), f in [0, 1), Q1.23 base (24b) + 14b slope
    #    Uses Chebyshev midpoint offset (-sag/2) to eliminate systematic positive bias.
    exp_lines = []
    for i in range(1024):
        y0 = 2.0 ** (i / 1024.0)
        ym = 2.0 ** ((i + 0.5) / 1024.0)
        y1 = 2.0 ** ((i + 1) / 1024.0)
        sag = 0.5 * (y0 + y1) - ym
        base = int(round((y0 - 0.5 * sag) * (1 << 23)))
        slope = int(round((y1 - y0) * (1 << 23)))
        assert 0 <= base < (1 << 24)
        assert 0 <= slope < (1 << 14)
        word = (base << 14) | slope
        exp_lines.append(f"{word:010x}")
    (D / "exp2.hex").write_text("\n".join(exp_lines) + "\n", encoding="utf-8")

    # 3. ln_tab.hex: 1024 entries for ln(1 + f), f in [0, 1), Q0.22 base (23b) + 13b slope
    ln_lines = []
    for i in range(1024):
        y0 = math.log(1.0 + i / 1024.0)
        ym = math.log(1.0 + (i + 0.5) / 1024.0)
        y1 = math.log(1.0 + (i + 1) / 1024.0)
        sag = 0.5 * (y0 + y1) - ym
        base = int(round((y0 - 0.5 * sag) * (1 << 22)))
        slope = int(round((y1 - y0) * (1 << 22)))
        assert 0 <= base < (1 << 23)
        assert 0 <= slope < (1 << 13)
        word = (base << 13) | slope
        ln_lines.append(f"{word:09x}")
    (D / "ln_tab.hex").write_text("\n".join(ln_lines) + "\n", encoding="utf-8")


def gen_pytorch_fixture() -> None:
    torch.manual_seed(42)
    B, D_in, D_out = 16, 32, 32

    # Quantize inputs & weights to exact Q10.22 so PyTorch float64 and RTL evaluate identical inputs
    def q_tensor(t: torch.Tensor) -> torch.Tensor:
        return torch.round(t * SCALE) / SCALE

    x = q_tensor(torch.randn(B, D_in, dtype=torch.float64) * 0.7).detach().requires_grad_(True)
    A = q_tensor(torch.randn(D_out, D_in, dtype=torch.float64) * 0.6).detach().requires_grad_(True)
    Bm = q_tensor(torch.randn(D_out, D_in, dtype=torch.float64) * 0.6).detach().requires_grad_(True)
    C = q_tensor(torch.randn(D_out, D_in, dtype=torch.float64) * 0.6).detach().requires_grad_(True)
    Dm = q_tensor(torch.randn(D_out, D_in, dtype=torch.float64) * 0.6).detach().requires_grad_(True)
    bias = q_tensor(torch.randn(D_out, dtype=torch.float64) * 0.25).detach().requires_grad_(True)
    g_out = q_tensor(torch.randn(B, D_out, dtype=torch.float64) * 0.5)

    # Exact Signed4 Tropical-LSE layer:
    #   L+ = logaddexp(LSE_i(x + A), LSE_i(-x + B))
    #   L- = logaddexp(LSE_i(x + C), LSE_i(-x + D))
    #   y  = L+ - L- + bias
    lp_a = torch.logsumexp(x.unsqueeze(1) + A.unsqueeze(0), dim=-1)    # (B, D_out)
    lp_b = torch.logsumexp(-x.unsqueeze(1) + Bm.unsqueeze(0), dim=-1)  # (B, D_out)
    L_pos = torch.logaddexp(lp_a, lp_b)

    lm_c = torch.logsumexp(x.unsqueeze(1) + C.unsqueeze(0), dim=-1)    # (B, D_out)
    lm_d = torch.logsumexp(-x.unsqueeze(1) + Dm.unsqueeze(0), dim=-1)  # (B, D_out)
    L_neg = torch.logaddexp(lm_c, lm_d)

    y = L_pos - L_neg + bias.unsqueeze(0)
    loss = (y * g_out).sum()
    loss.backward()

    # Write flat fixture text file for C++ CXXRTL testbench
    lines = [f"{B} {D_in} {D_out}"]

    def dump_tensor(t: torch.Tensor) -> None:
        flat = t.detach().reshape(-1).tolist()
        lines.append(" ".join(f"{v:.15e}" for v in flat))

    for t in (x, A, Bm, C, Dm, bias, g_out, y, L_pos, L_neg, x.grad, A.grad, Bm.grad, C.grad, Dm.grad, bias.grad):
        dump_tensor(t)

    (D / "signed4_fixture.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated ROM tables and PyTorch float64 Signed4 fixture ({B}x{D_in}->{D_out}) in {D}")


if __name__ == "__main__":
    gen_tables()
    gen_pytorch_fixture()
