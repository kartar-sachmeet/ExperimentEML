"""Generate bit-exact golden vectors for R3 Pillar 3:
HBM Async DMA (Tile 0 in MX-Log4 = 64-bit/beat -> 16 Log8 weights,
               Tile 1 in RAW-Log8 = 128-bit/beat -> 16 Log8 weights)
directly feeding Pillar 1's 16x16 Zero-Multiplier Log8 Systolic MXU with ZERO bubbles!
"""
import argparse
from pathlib import Path
import numpy as np
from hardware.r3_tpu_mxu.gen_vectors import prod_log8, matmul_exact, write_hex


def decode_mxlog4(nibble: int, group_bias: int, step_sel: int) -> int:
    sign = (nibble >> 3) & 1
    code3 = nibble & 7
    if code3 == 0:
        return 0
    offset = code3 - 1
    scaled_off = offset << step_sel
    sum_mag = group_bias + scaled_off
    clamped = 127 if sum_mag >= 127 else (1 if sum_mag == 0 else sum_mag)
    return (sign << 7) | clamped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(202612313)
    N, B = 16, 16

    # Tile 0: Packed MX-Log4 (each row is 16x 4-bit nibbles = 64-bit HBM beat!)
    # Per-row group_bias and step_sel (16 rows => 16 group descriptors)
    W0_nib = rng.integers(0, 16, size=(N, N), dtype=np.uint16)
    W0_bias = rng.integers(1, 20, size=(N,), dtype=np.uint16)
    W0_step = rng.integers(0, 4, size=(N,), dtype=np.uint16)
    W0_log8 = np.zeros((N, N), dtype=np.uint16)
    for r in range(N):
        for c in range(N):
            W0_log8[r, c] = decode_mxlog4(int(W0_nib[r, c]), int(W0_bias[r]), int(W0_step[r]))

    # Tile 1: Raw Log8 (128-bit HBM beat)
    def rand_log8(shape):
        mags = rng.integers(0, 32, size=shape, dtype=np.uint16)
        signs = rng.integers(0, 2, size=shape, dtype=np.uint16) << 7
        return signs | mags

    W1_log8 = rand_log8((N, N))
    A0 = rand_log8((B, N))
    A1 = rand_log8((B, N))

    Y0 = matmul_exact(A0, W0_log8, prod_log8)
    Y1 = matmul_exact(A1, W1_log8, prod_log8)

    # Pack each row of W0_nib into a 64-bit hex word (lane 0 in [3:0], ..., lane 15 in [63:60])
    with (args.out_dir / "w0_mx4_rows.hex").open("w") as f:
        for r in range(N):
            word = 0
            for c in range(N):
                word |= (int(W0_nib[r, c]) & 0xF) << (4 * c)
            f.write(f"{word:016x}\n")
    write_hex(args.out_dir / "w0_bias.hex", W0_bias, 2)
    write_hex(args.out_dir / "w0_step.hex", W0_step, 1)

    # Pack each row of W1_log8 into a 128-bit hex word (lane 0 in [7:0], ..., lane 15 in [127:120])
    with (args.out_dir / "w1_raw_rows.hex").open("w") as f:
        for r in range(N):
            word = 0
            for c in range(N):
                word |= (int(W1_log8[r, c]) & 0xFF) << (8 * c)
            f.write(f"{word:032x}\n")

    write_hex(args.out_dir / "a0.hex", A0, 2)
    write_hex(args.out_dir / "a1.hex", A1, 2)
    write_hex(args.out_dir / "y0.hex", Y0, 8)
    write_hex(args.out_dir / "y1.hex", Y1, 8)
    print(f"Generated Pillar 3 DMA->MXU golden vectors in {args.out_dir}")


if __name__ == "__main__":
    main()
