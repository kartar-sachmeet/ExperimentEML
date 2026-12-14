"""Generate 1024-entry multiplier-free CSD shift-add BRAM LUTs for `eml_neon_simd_cluster.v`.

Each 36-bit LUT word encodes:
  [35:13] y0   (23-bit unsigned fractional value in Q0.23)
  [12]    s0   (0 -> shift 0, 1 -> shift 1)
  [11:10] sg1  (00 -> 0, 01 -> +1, 10 -> -1)
  [9:7]   s1   (shift amount 1..7)
  [6:5]   sg2  (00 -> 0, 01 -> +1, 10 -> -1)
  [4:1]   s2   (shift amount 3..12)
  [0]     pad  (0)

Zero hardware multipliers (`*`) are ever needed for linear interpolation!
"""
from __future__ import annotations

import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def best_csd3(val: float) -> tuple[int, int, int, int, int]:
    best = None
    for s0 in (0, 1):
        v0 = 2.0 ** (-s0)
        for s1 in range(1, 8):
            for sg1 in (-1, 0, 1):
                v1 = v0 + sg1 * (2.0 ** (-s1))
                for s2 in range(3, 13):
                    for sg2 in (-1, 0, 1):
                        v2 = v1 + sg2 * (2.0 ** (-s2))
                        err = abs(v2 - val)
                        if best is None or err < best[0]:
                            best = (err, s0, sg1, s1, sg2, s2)
    assert best is not None
    _, s0, sg1, s1, sg2, s2 = best
    return s0, sg1, s1, sg2, s2


def enc_sign(sg: int) -> int:
    if sg == 1:
        return 1
    if sg == -1:
        return 2
    return 0


def pack_entry(y0: int, s0: int, sg1: int, s1: int, sg2: int, s2: int) -> int:
    return (
        ((y0 & 0x7FFFFF) << 13)
        | ((s0 & 1) << 12)
        | ((enc_sign(sg1) & 3) << 10)
        | ((s1 & 7) << 7)
        | ((enc_sign(sg2) & 3) << 5)
        | ((s2 & 15) << 1)
    )


def main() -> None:
    log2_lines = []
    exp2_lines = []
    for i in range(1024):
        x0, x1 = 1.0 + i / 1024.0, 1.0 + (i + 1) / 1024.0
        y0 = math.log2(x0)
        s0, sg1, s1, sg2, s2 = best_csd3((math.log2(x1) - y0) * 1024.0)
        log2_lines.append(f"{pack_entry(int(round(y0 * (1 << 23))), s0, sg1, s1, sg2, s2):09x}")

        ex0, ex1 = i / 1024.0, (i + 1) / 1024.0
        ey0 = (2.0 ** ex0) - 1.0
        s0, sg1, s1, sg2, s2 = best_csd3(((2.0 ** ex1) - (2.0 ** ex0)) * 1024.0)
        exp2_lines.append(f"{pack_entry(int(round(ey0 * (1 << 23))), s0, sg1, s1, sg2, s2):09x}")

    (HERE / "log2_lut.hex").write_text("\n".join(log2_lines) + "\n", encoding="utf-8")
    (HERE / "exp2_lut.hex").write_text("\n".join(exp2_lines) + "\n", encoding="utf-8")
    print(f"Wrote {HERE / 'log2_lut.hex'} and {HERE / 'exp2_lut.hex'} (1024 x 36b each)")


if __name__ == "__main__":
    main()
