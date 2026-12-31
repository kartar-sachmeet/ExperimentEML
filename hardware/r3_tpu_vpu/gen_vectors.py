"""Generate bit-exact golden vectors for R3 Pillar 2: Fused 16x16 Log8 MXU + 16-lane VPU Core.

Tests back-to-back ZERO-BUBBLE execution of:
  - Tile 0 (16x16): Log8 MXU -> Q14->Q16 Rescale + Residual Add (`op=0`) + direct Log8 encode
  - Tile 1 (16x16): Log8 MXU -> Q14->Q16 Rescale + Center8 Anchor Sub (`op=1`) + direct Log8 encode
matching every single bit of all 512 Q16 outputs AND all 512 Log8 re-encoded bytes!
"""
import argparse
from pathlib import Path
import numpy as np
from hardware.r3_tpu_mxu.gen_vectors import prod_log8, matmul_exact, write_hex


def load_exp_rom(hex_path: Path) -> list[int]:
    return [int(line.strip(), 16) for line in hex_path.read_text().splitlines() if line.strip()]


def vpu_lane_exact(dot: int, scale_q9: int, aux_q16: int, ep_op: int, exp_rom: list[int]):
    """Bit-exact Python mirror of r3_vpu_lane (zero-multiplier radix-16 scale + epilogue + Log8)."""
    neg = dot < 0
    mag = -dot if neg else dot
    coeff = exp_rom[scale_q9 & 0x1FF]
    # 4 radix-16 shift-add stages compute exact mag * coeff (48-bit)
    acc = mag * coeff
    sh = 13 - (scale_q9 >> 9)  # signed arithmetic shift right by 9
    if sh > 0:
        if sh >= 48:
            mag_sh = 0
        else:
            mag_sh = (acc + (1 << (sh - 1))) >> sh
    else:
        lsh = -sh
        mag_sh = (1 << 49) - 1 if lsh >= 32 else (acc << lsh)

    term_ovf = mag_sh > 0x7FFFFFFF
    term_mag_sat = 0x7FFFFFFF if term_ovf else mag_sh
    scaled_q16 = -term_mag_sat if neg else term_mag_sat

    if ep_op == 0:
        alu_raw = scaled_q16 + aux_q16
    elif ep_op == 1:
        alu_raw = scaled_q16 - aux_q16
    elif ep_op == 3:
        s = scaled_q16 + aux_q16
        alu_raw = 0 if s < 0 else s
    else:
        alu_raw = scaled_q16

    ovf_pos = alu_raw > 0x7FFFFFFF
    ovf_neg = alu_raw < -0x80000000
    if ovf_pos:
        ep_q16 = 0x7FFFFFFF
    elif ovf_neg:
        ep_q16 = -0x80000000
    else:
        ep_q16 = alu_raw

    # Direct Q16 -> Signed Log8 encoder
    sign = 1 if ep_q16 < 0 else 0
    abs_q16 = (-ep_q16) & 0xFFFFFFFF if sign else (ep_q16 & 0xFFFFFFFF)
    if abs_q16 == 0:
        enc_log8 = 0
    else:
        msb = 0
        for bi in range(31):
            if (abs_q16 >> bi) & 1:
                msb = bi
        norm_q16 = (abs_q16 << (30 - msb)) & 0xFFFFFFFF
        frac3 = (norm_q16 >> 27) & 0x7
        raw_code = 129 - ((msb << 3) | frac3)
        if raw_code <= 1:
            log8_mag = 1
        elif raw_code >= 127:
            log8_mag = 127
        else:
            log8_mag = raw_code
        enc_log8 = (sign << 7) | log8_mag

    ovf = int(term_ovf or ovf_pos or ovf_neg)
    return ep_q16, enc_log8, ovf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    exp_rom = load_exp_rom(Path("hardware/r2_tile/exp.hex"))

    rng = np.random.default_rng(202612312)
    N, B = 16, 16

    def rand_log8(shape):
        mags = rng.integers(0, 32, size=shape, dtype=np.uint16)
        signs = rng.integers(0, 2, size=shape, dtype=np.uint16) << 7
        return signs | mags

    W0 = rand_log8((N, N))
    W1 = rand_log8((N, N))
    A0 = rand_log8((B, N))
    A1 = rand_log8((B, N))
    Y0_raw = matmul_exact(A0, W0, prod_log8)
    Y1_raw = matmul_exact(A1, W1, prod_log8)

    # Per-column Q9 scales (around [-2, +2] octaves => [-1024, +1024]) and Q16 aux vectors
    S0 = rng.integers(-1024, 1024, size=(B, N), dtype=np.int64)
    S1 = rng.integers(-1024, 1024, size=(B, N), dtype=np.int64)
    AUX0 = rng.integers(-65536, 65536, size=(B, N), dtype=np.int64)
    AUX1 = rng.integers(-65536, 65536, size=(B, N), dtype=np.int64)

    Q0, L0, O0 = np.zeros((B, N), dtype=np.int64), np.zeros((B, N), dtype=np.int64), np.zeros((B, N), dtype=np.int64)
    Q1, L1, O1 = np.zeros((B, N), dtype=np.int64), np.zeros((B, N), dtype=np.int64), np.zeros((B, N), dtype=np.int64)
    for b in range(B):
        for c in range(N):
            Q0[b, c], L0[b, c], O0[b, c] = vpu_lane_exact(int(Y0_raw[b, c]), int(S0[b, c]), int(AUX0[b, c]), 0, exp_rom)
            Q1[b, c], L1[b, c], O1[b, c] = vpu_lane_exact(int(Y1_raw[b, c]), int(S1[b, c]), int(AUX1[b, c]), 1, exp_rom)

    write_hex(args.out_dir / "w0.hex", W0, 2)
    write_hex(args.out_dir / "w1.hex", W1, 2)
    write_hex(args.out_dir / "a0.hex", A0, 2)
    write_hex(args.out_dir / "a1.hex", A1, 2)
    write_hex(args.out_dir / "s0.hex", S0, 4)
    write_hex(args.out_dir / "s1.hex", S1, 4)
    write_hex(args.out_dir / "aux0.hex", AUX0, 8)
    write_hex(args.out_dir / "aux1.hex", AUX1, 8)
    write_hex(args.out_dir / "q0.hex", Q0, 8)
    write_hex(args.out_dir / "q1.hex", Q1, 8)
    write_hex(args.out_dir / "l0.hex", L0, 2)
    write_hex(args.out_dir / "l1.hex", L1, 2)
    print(f"Generated Pillar 2 fused MXU+VPU golden vectors in {args.out_dir}")


if __name__ == "__main__":
    main()
