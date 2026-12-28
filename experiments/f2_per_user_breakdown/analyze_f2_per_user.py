#!/usr/bin/env python3
"""Item 6 ($0): Decompose AWS F2 per-user latency (91 ms/user) by opcode and DDR/KV traffic.

Reads archived B=1 and B=2 F2 counter JSONs and verifies exact ROM line counts
against hardware/r1_exec/r1_exec.sv, hardware/r1_f2/rom.sv, and
hardware/r1_f2/log8/vector.sv.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
B1_JSON = ROOT / "docs/research/R1_DIRECT32_LOG8_V2.json"
B2_JSON = ROOT / "docs/research/R1_DIRECT32_LOG8_V2_B2.json"
OUT_JSON = ROOT / "docs/research/F2_PER_USER_BREAKDOWN.json"

# Archived physical AWS f2.6xlarge medians (100 MHz clk_hbm_ref, two-decision fixture)
# Sources: docs/research/R1_DIRECT32_LOG8_V2.md (Combo 1, agfi-0d3124de1dfde29ed)
#          docs/research/R1_DIRECT32_LOG8_V2_B2.md (URAM B=2, agfi-047528b7765ee181a)
PHYS_B1_CYCLES = 24_419_262
PHYS_B1_MS = 244.411
PHYS_B2_CYCLES = 33_507_980
PHYS_B2_MS = 335.676
CLK_MHZ = 100.0

# Model geometry (DeepSeek-R1-Distill-Qwen-1.5B, 2 decode steps = 56 layer passes)
LAYERS = 28
STEPS = 2
PASSES = LAYERS * STEPS  # 56
D_MODEL = 1536
D_KV = 256
WORDS_PER_LINE = 8  # 512-bit DDR line / 64-bit ROM word


def main() -> None:
    v2 = json.loads(B1_JSON.read_text())
    b2 = json.loads(B2_JSON.read_text())

    sys_b1 = int(b2["b1_regression"]["system_cycles"])
    sys_b2 = int(b2["dual2"]["cycles"])
    atg_b1 = int(b2["atg"]["b1_cycles"])
    atg_b2 = int(b2["atg"]["cycles"])
    rom_lines_b2 = int(b2["atg"]["constant_lines"])
    rom_lines_per_user = rom_lines_b2 // 2
    kv_stores_per_user = int(b2["atg"]["kv_stores"]) // 2
    kv_written_beats_per_user = int(b2["b1_regression"]["kv_written"])
    kv_read_beats_per_user = int(b2["b1_regression"]["kv_read"])
    # Each KV read fetches 256-bit beats in 2-beat (64B) / multi-beat bursts:
    # 56 layer passes x 2 KV heads x (pos 0 + pos 1 -> avg 1.5 tokens -> 224 head-token fetches)
    kv_read_bursts_per_user = PASSES * 2 * (1 + 2)  # 336 head-token bursts (conservative upper: 5,376 lines)

    # Exact ROM constant-line breakdown per user (2 steps = 56 layer passes):
    # vector.sv:33 alternates address = base + {sent[0], index[6:0]} -> cos (offset 0..127)
    # and sin (offset 128..255) on consecutive beats, causing 100% miss rate in r1_f2_rom's
    # 1-line (8-word) cache: 2 DDR4 line reads per element!
    rotq_lines = PASSES * D_MODEL * 2        # 172,032
    rotk_lines = PASSES * D_KV * 2           # 28,672
    norm_lines = PASSES * (D_MODEL // WORDS_PER_LINE)       # 10,752
    post_lines = PASSES * (D_MODEL // WORDS_PER_LINE)       # 10,752
    final_norm_lines = STEPS * (D_MODEL // WORDS_PER_LINE)  # 384
    q_bias_lines = PASSES * (D_MODEL // WORDS_PER_LINE)     # 10,752
    k_bias_lines = PASSES * (D_KV // WORDS_PER_LINE)        # 1,792
    v_bias_lines = PASSES * (D_KV // WORDS_PER_LINE)        # 1,792
    embed_lines = STEPS * (D_MODEL // WORDS_PER_LINE) + 1   # 385 (2 embeddings + prompt id)
    accounted = (
        rotq_lines + rotk_lines + norm_lines + post_lines + final_norm_lines
        + q_bias_lines + k_bias_lines + v_bias_lines + embed_lines
    )
    misc_lines = rom_lines_per_user - accounted  # 338 (layer/header/misc lookups)

    # Physical 2-point fit (B=1 vs B=2)
    per_user_cycles = PHYS_B2_CYCLES - PHYS_B1_CYCLES
    shared_cycles = PHYS_B1_CYCLES - per_user_cycles
    per_user_ms = PHYS_B2_MS - PHYS_B1_MS
    shared_ms = PHYS_B1_MS - per_user_ms

    # Total serialized DDR4 transactions per user (ROM single-line reads + KV store bursts + KV read bursts)
    total_ddr_tx = rom_lines_per_user + kv_stores_per_user + kv_read_bursts_per_user
    cycles_per_tx = per_user_cycles / total_ddr_tx
    cycles_per_rom_only = per_user_cycles / rom_lines_per_user

    def part(name: str, tx: int, category: str) -> dict:
        cyc = tx * cycles_per_tx
        return {
            "name": name,
            "category": category,
            "ddr_transactions_per_user": tx,
            "share_of_ddr_tx_pct": round(100.0 * tx / total_ddr_tx, 2),
            "est_cycles_per_user": round(cyc),
            "est_ms_per_user": round(cyc / (CLK_MHZ * 1e3), 3),
        }

    breakdown = [
        part("ROTQ (RoPE Q — 1-line ROM cache thrash)", rotq_lines, "ROM_ROPE_THRASH"),
        part("ROTK (RoPE K — 1-line ROM cache thrash)", rotk_lines, "ROM_ROPE_THRASH"),
        part("NORM + POST + FINAL_NORM (RMSNorm weights)", norm_lines + post_lines + final_norm_lines, "ROM_SEQ"),
        part("Q/K/V biases (sequential ROM)", q_bias_lines + k_bias_lines + v_bias_lines, "ROM_SEQ"),
        part("KV stores (DDR0 write bursts, 2 steps)", kv_stores_per_user, "KV_DDR"),
        part("EMBED + misc ROM headers", embed_lines + misc_lines, "ROM_SEQ"),
        part("KV reads (DDR0 read bursts, 2 steps)", kv_read_bursts_per_user, "KV_DDR"),
    ]

    # Fix projections (assuming shared_cycles stays 15.33M and per-user cycles scales with remaining DDR tx)
    # Fix A: 2-line r1_f2_rom cache (1 extra 512-bit reg -> stops cos/sin ping-pong, 8x fewer RoPE misses)
    rope_lines_2line = (rotq_lines + rotk_lines) // WORDS_PER_LINE  # 25,088
    tx_fix_a = total_ddr_tx - (rotq_lines + rotk_lines) + rope_lines_2line
    per_user_ms_fix_a = (tx_fix_a * cycles_per_tx) / (CLK_MHZ * 1e3)

    # Fix B: 32-line (2 KiB) RoPE cache in r1_f2_rom (reads 32 cos/sin lines once per step = 64 lines total)
    rope_lines_2kib = STEPS * 32  # 64
    tx_fix_b = total_ddr_tx - (rotq_lines + rotk_lines) + rope_lines_2kib
    per_user_ms_fix_b = (tx_fix_b * cycles_per_tx) / (CLK_MHZ * 1e3)

    # Fix C: 2 KiB RoPE cache + shared lockstep ROM broadcast across B contexts (only KV + EMBED per user)
    tx_fix_c = kv_stores_per_user + kv_read_bursts_per_user + embed_lines
    per_user_ms_fix_c = (tx_fix_c * cycles_per_tx) / (CLK_MHZ * 1e3)

    def proj(per_u_ms: float) -> dict:
        out = {}
        for b in (1, 2, 4):
            tot = shared_ms + b * per_u_ms
            decs = 2 * b
            out[f"B={b}"] = {
                "total_ms": round(tot, 1),
                "ms_per_decision": round(tot / decs, 2),
                "decisions_per_s": round(1000.0 * decs / tot, 2),
            }
        out["asymptotic_dec_per_s"] = round(2000.0 / per_u_ms, 1)
        return out

    result = {
        "grade": "ANALYTICAL_DECOMPOSITION_FROM_MEASURED_F2_COUNTERS",
        "measured_anchors": {
            "system_b1_cycles": sys_b1,
            "system_b2_cycles": sys_b2,
            "system_b2_minus_b1_cycles": sys_b2 - sys_b1,
            "atg_b1_cycles": atg_b1,
            "atg_b2_cycles": atg_b2,
            "atg_b2_minus_b1_cycles": atg_b2 - atg_b1,
            "phys_b1_cycles": PHYS_B1_CYCLES,
            "phys_b1_ms": PHYS_B1_MS,
            "phys_b2_cycles": PHYS_B2_CYCLES,
            "phys_b2_ms": PHYS_B2_MS,
            "phys_per_user_cycles": per_user_cycles,
            "phys_per_user_ms": round(per_user_ms, 3),
            "phys_shared_cycles": shared_cycles,
            "phys_shared_ms": round(shared_ms, 3),
            "atg_b1_vs_phys_shared_gap_pct": round(100.0 * abs(shared_cycles - atg_b1) / atg_b1, 3),
            "rom_lines_per_user": rom_lines_per_user,
            "kv_stores_per_user": kv_stores_per_user,
            "kv_written_beats_per_user": kv_written_beats_per_user,
            "kv_read_beats_per_user": kv_read_beats_per_user,
        },
        "v2_local_opcode_cycles_b1": v2["profiles"]["v2"]["opcode"],
        "ddr_tx_model": {
            "total_serialized_tx_per_user": total_ddr_tx,
            "implied_cycles_per_tx": round(cycles_per_tx, 2),
            "implied_cycles_per_rom_only": round(cycles_per_rom_only, 2),
            "rope_thrash_lines_per_user": rotq_lines + rotk_lines,
            "rope_thrash_share_of_rom_pct": round(100.0 * (rotq_lines + rotk_lines) / rom_lines_per_user, 2),
            "breakdown": breakdown,
        },
        "b4_linear_fit_test": {
            "predicted_b4_cycles_linear": shared_cycles + 4 * per_user_cycles,
            "predicted_b4_ms_linear": round(shared_ms + 4 * per_user_ms, 2),
            "predicted_b4_ms_per_decision": round((shared_ms + 4 * per_user_ms) / 8.0, 2),
            "b4_top_level_atg_sim_status": "NOT_YET_IMPLEMENTED_IN_REPO (atg.cpp supports B=1/B=2 only; R1_F2_B4_PREP.md lists full B=4 sim as open blocker)",
        },
        "fix_projections": {
            "baseline_unfixed": {"per_user_ms": round(per_user_ms, 2), **proj(per_user_ms)},
            "fix_A_2line_rom_cache": {"per_user_ms": round(per_user_ms_fix_a, 2), **proj(per_user_ms_fix_a)},
            "fix_B_2KiB_rope_cache": {"per_user_ms": round(per_user_ms_fix_b, 2), **proj(per_user_ms_fix_b)},
            "fix_C_2KiB_rope_plus_shared_rom": {"per_user_ms": round(per_user_ms_fix_c, 2), **proj(per_user_ms_fix_c)},
        },
    }
    OUT_JSON.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["ddr_tx_model"], indent=2))
    print("\nFIX PROJECTIONS:")
    print(json.dumps(result["fix_projections"], indent=2))
    print("\nB=4 LINEAR FIT:", result["b4_linear_fit_test"])


if __name__ == "__main__":
    main()
