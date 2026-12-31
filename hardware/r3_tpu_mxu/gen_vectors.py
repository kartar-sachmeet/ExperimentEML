"""Generate bit-exact golden vectors for R3 Pillar 1 (16x16 TPU-style Systolic MXU).

Tests back-to-back ZERO-BUBBLE execution of TWO 16x16 weight tiles (W0, W1) on
two batches of 16 tokens each (A0, A1) -> 32x16 = 512 exact 32-bit outputs per format
(Log8, INT8, BF16), proving double-buffered shadow-weight swap works with zero bubbles!
"""
import argparse
from pathlib import Path
import numpy as np


LOG8_COEFF = [16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933]


def prod_log8(a: int, w: int) -> int:
    ax = a & 0x7F
    wx = w & 0x7F
    if ax == 0 or wx == 0:
        return 0
    k = (ax + wx - 2) & 0xFF
    mag = LOG8_COEFF[k & 7] >> (k >> 3)
    return -mag if ((a >> 7) ^ (w >> 7)) else mag


def prod_int8(a: int, w: int) -> int:
    sa = a - 256 if a >= 128 else a
    sw = w - 256 if w >= 128 else w
    return sa * sw


def prod_bf16(a: int, w: int) -> int:
    ea = (a >> 7) & 0xFF
    ew = (w >> 7) & 0xFF
    if ea == 0 or ew == 0:
        return 0
    p = (0x80 | (a & 0x7F)) * (0x80 | (w & 0x7F))
    k = (254 - ea - ew) & 0xFF
    mag = p >> k if k < 32 else 0
    return -mag if ((a >> 15) ^ (w >> 15)) else mag


def prod_fp8_e4m3(a: int, w: int) -> int:
    """Exact OCP FP8 E4M3 (normal + subnormal) product in signed Q14 fixed-point."""
    ea = (a >> 3) & 0xF
    ew = (w >> 3) & 0xF
    ma = (a & 0x7) if ea == 0 else (0x8 | (a & 0x7))
    mw = (w & 0x7) if ew == 0 else (0x8 | (w & 0x7))
    p = ma * mw
    ea_eff = 1 if ea == 0 else ea
    ew_eff = 1 if ew == 0 else ew
    esum = ea_eff + ew_eff
    if esum < 6:
        mag = p >> (6 - esum)
    else:
        mag = (p << (esum - 6)) & 0xFFFFFFFF
    return -mag if ((a >> 7) ^ (w >> 7)) else mag


def matmul_exact(A: np.ndarray, W: np.ndarray, prod_fn) -> np.ndarray:
    B, R = A.shape
    R2, C = W.shape
    assert R == R2
    Y = np.zeros((B, C), dtype=np.int64)
    for b in range(B):
        for c in range(C):
            s = 0
            for r in range(R):
                s += prod_fn(int(A[b, r]), int(W[r, c]))
            Y[b, c] = s
    return Y


def write_hex(path: Path, arr: np.ndarray, hex_digits: int):
    mask = (1 << (hex_digits * 4)) - 1
    with path.open("w") as f:
        for v in arr.ravel():
            f.write(f"{int(v) & mask:0{hex_digits}x}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261231)
    N = 16
    B = 16  # Back-to-back B=16 for Tile 0 and B=16 for Tile 1 (exact zero-bubble threshold!)

    # Format 0: Log8 (include zero codes 0 and 128 + normal codes 1..40)
    def rand_log8(shape):
        mags = rng.integers(0, 32, size=shape, dtype=np.uint16)
        signs = rng.integers(0, 2, size=shape, dtype=np.uint16) << 7
        return signs | mags

    # Format 1: INT8
    def rand_int8(shape):
        return rng.integers(0, 256, size=shape, dtype=np.uint16)

    # Format 2: BF16 with exponents in [118, 127] (bounded <= 1.0 like hardware/r1_local/pe.sv)
    def rand_bf16(shape):
        signs = rng.integers(0, 2, size=shape, dtype=np.uint16) << 15
        exps = rng.integers(118, 128, size=shape, dtype=np.uint16) << 7
        mants = rng.integers(0, 128, size=shape, dtype=np.uint16)
        zero_mask = rng.random(size=shape) < 0.1
        out = signs | exps | mants
        out[zero_mask] = 0
        return out

    # Format 3: Real OCP FP8 E4M3 (normals + subnormals + zeros; exponents 0..9 so products fit Q14 cleanly!)
    def rand_fp8(shape):
        signs = rng.integers(0, 2, size=shape, dtype=np.uint16) << 7
        exps = rng.integers(0, 10, size=shape, dtype=np.uint16) << 3
        mants = rng.integers(0, 8, size=shape, dtype=np.uint16)
        return signs | exps | mants

    specs = [
        ("log8", 2, rand_log8, prod_log8),
        ("int8", 2, rand_int8, prod_int8),
        ("bf16", 4, rand_bf16, prod_bf16),
        ("fp8",  2, rand_fp8,  prod_fp8_e4m3),
    ]
    for name, digits, gen_fn, prod_fn in specs:
        W0 = gen_fn((N, N))
        W1 = gen_fn((N, N))
        A0 = gen_fn((B, N))
        A1 = gen_fn((B, N))
        Y0 = matmul_exact(A0, W0, prod_fn)
        Y1 = matmul_exact(A1, W1, prod_fn)
        write_hex(args.out_dir / f"{name}_w0.hex", W0, digits)
        write_hex(args.out_dir / f"{name}_w1.hex", W1, digits)
        write_hex(args.out_dir / f"{name}_a0.hex", A0, digits)
        write_hex(args.out_dir / f"{name}_a1.hex", A1, digits)
        write_hex(args.out_dir / f"{name}_y0.hex", Y0, 8)
        write_hex(args.out_dir / f"{name}_y1.hex", Y1, 8)
    print(f"Generated zero-bubble 16x16 MXU golden vectors in {args.out_dir}")


if __name__ == "__main__":
    main()
