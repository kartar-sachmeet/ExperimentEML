"""Generate bit-exact DeepSeek-V3 MoE (256 experts, top-8, 16-chip EP) golden vectors
for R3 Pillar 5 SparseCore verification (32 tokens with realistic Zipf-skewed routing!)."""
import argparse
from pathlib import Path
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(202612315)

    N_TOK = 32
    N_EXP = 256
    K = 8
    CAP = 20  # Tight capacity guard per EP chip to exercise BOTH normal bin-packing AND skew-drop!

    # Generate skewed router logits (signed 16-bit Q8.8): bias experts 0..31 (chips 0..1) hot!
    scores = rng.integers(-4000, 4000, size=(N_TOK, N_EXP), dtype=np.int32)
    # Add Zipf-like popularity bias so chips 0 & 1 get heavy load (testing capacity guard!)
    bias = np.array([int(3200.0 / ((e + 1) ** 0.55)) for e in range(N_EXP)], dtype=np.int32)
    scores = np.clip(scores + bias[None, :], -32767, 32767)

    # Inject an intentional score tie on token 0 to verify deterministic lowest-ID tie-breaking!
    scores[0, 5] = 20000
    scores[0, 12] = 20000

    chip_cnt = [0] * 16
    max_load = 0
    descs = []
    for tok in range(N_TOK):
        # Exact descending sort by (score DESC, expert_id ASC)
        order = sorted(range(N_EXP), key=lambda e: (-int(scores[tok, e]), e))[:K]
        for exp_id in order:
            dst_chip = exp_id >> 4
            if chip_cnt[dst_chip] >= CAP:
                dropped = 1
                slot = 0xFF
            else:
                dropped = 0
                slot = chip_cnt[dst_chip]
                chip_cnt[dst_chip] += 1
                if chip_cnt[dst_chip] > max_load:
                    max_load = chip_cnt[dst_chip]
            descs.append((tok, exp_id, dst_chip, slot, dropped))

    # Write scores.hex (N_TOK * N_EXP 16-bit hex lines)
    with (args.out_dir / "scores.hex").open("w") as f:
        for tok in range(N_TOK):
            for e in range(N_EXP):
                f.write(f"{int(scores[tok, e]) & 0xFFFF:04x}\n")

    # Pack each expected descriptor into 32-bit hex: {7'b0, dropped, tok[7:0], exp[7:0], chip[3:0], slot[7:0]} -> wait: 1+8+8+4+8 = 29 bits!
    with (args.out_dir / "descs_ref.hex").open("w") as f:
        for tok, exp_id, chip, slot, dropped in descs:
            word = (dropped << 28) | (tok << 20) | (exp_id << 12) | (chip << 8) | slot
            f.write(f"{word:08x}\n")

    with (args.out_dir / "hist_ref.hex").open("w") as f:
        for c in range(16):
            f.write(f"{chip_cnt[c]:02x}\n")
        f.write(f"{max_load:02x}\n")

    n_dropped = sum(d[4] for d in descs)
    print(f"Generated Pillar 5 SparseCore vectors: {N_TOK} tokens x top-{K} = {len(descs)} descs (dropped={n_dropped}, max_chip_load={max_load})")


if __name__ == "__main__":
    main()
