"""Generate bit-exact 8-chip sharded golden vectors for R3 Pillar 4 (Direct-Connect ICI Torus).

Tests:
  1. Exact 8-chip bit-exact Q10/Q14 AllReduce across 8 shards of a 128-depth Log8 matmul:
     Each of the 8 chips holds a 16-depth partial sum (16 lanes per chip); verifies ALL 8 chips
     converge to the exact unsharded 128-depth reference sum with ZERO differing bits!
  2. Exact 8-chip Log8 Peak-Max Reduction (ICI_PEAK_MAX) across 16 channels!
  3. Exact 7-of-8 Degraded-Ring Fault-Bypass AllReduce (Chip 3 in hardware bypass mode!).
"""
import argparse
from pathlib import Path
import numpy as np
from hardware.r3_tpu_mxu.gen_vectors import prod_log8, matmul_exact, write_hex


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(202612314)

    P = 8
    LANES = 16
    DEPTH_PER_CHIP = 16
    TOTAL_DEPTH = P * DEPTH_PER_CHIP  # 128

    def rand_log8(shape):
        mags = rng.integers(0, 32, size=shape, dtype=np.uint16)
        signs = rng.integers(0, 2, size=shape, dtype=np.uint16) << 7
        return signs | mags

    # Single token vector (1 x 128) times (128 x 16) weight matrix, sharded across 8 TP chips!
    A = rand_log8((1, TOTAL_DEPTH))
    W = rand_log8((TOTAL_DEPTH, LANES))

    # Unsharded exact TP=1 reference
    Y_ref = matmul_exact(A, W, prod_log8)[0]  # shape (16,)

    # 8 sharded local partial sums (one per chip)
    shards = np.zeros((P, LANES), dtype=np.int64)
    for p in range(P):
        lo, hi = p * DEPTH_PER_CHIP, (p + 1) * DEPTH_PER_CHIP
        shards[p] = matmul_exact(A[:, lo:hi], W[lo:hi, :], prod_log8)[0]

    # Assert exact associativity in Python
    assert np.array_equal(shards.sum(axis=0), Y_ref)

    # Degraded 7-chip reference (Chip 3 bypassed!)
    Y_bypass3 = shards.sum(axis=0) - shards[3]

    # Peak-max test vectors (8 chips x 16 signed/positive peak values)
    peaks = rng.integers(0, 1_000_000, size=(P, LANES), dtype=np.int64)
    peak_ref = peaks.max(axis=0)

    # Write 512-bit packed hex rows (one 128-hex-digit line per chip: lane 0 in LSBs)
    def write_512b(path: Path, arr2d: np.ndarray):
        with path.open("w") as f:
            for row in arr2d:
                val = 0
                for c in range(LANES):
                    val |= (int(row[c]) & 0xFFFFFFFF) << (32 * c)
                f.write(f"{val:0128x}\n")

    write_512b(args.out_dir / "shards.hex", shards)
    write_512b(args.out_dir / "y_ref.hex", Y_ref[None, :])
    write_512b(args.out_dir / "y_bypass3.hex", Y_bypass3[None, :])
    write_512b(args.out_dir / "peaks.hex", peaks)
    write_512b(args.out_dir / "peak_ref.hex", peak_ref[None, :])
    print(f"Generated Pillar 4 8-chip ICI torus golden vectors in {args.out_dir}")


if __name__ == "__main__":
    main()
