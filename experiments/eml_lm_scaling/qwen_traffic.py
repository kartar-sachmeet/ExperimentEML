"""Logical memory transfers per call. Does not estimate DRAM cache misses."""

import json
from pathlib import Path


def ledger(result):
    # For the row-wise loop in qwen_signed.cc, count logical double accesses.
    # Stage 1 reads magnitudes and writes log scratch, then each term reads two
    # log magnitudes and two sign sources. One sum is written per output.
    logs = result["log_inputs"]
    terms = result["exp_terms"]
    outputs = result["operand_elements"] - logs
    return {
        "ideal_matrix_bytes_fp64": 8 * (logs + outputs),
        "log_scratch_bytes_written": 8 * logs,
        "inner_read_bytes_without_reuse": 8 * 4 * terms,
        "logical_total_no_reuse": 8 * (2 * logs + 4 * terms + outputs),
        "packed_weight_bytes_bf16": result["parameters"] * 2,
        "prelogged_weight_bytes_q10_22_with_sign_and_zero_bits": (
            result["parameters"] * 34 + 7
        )
        // 8,
        "exp_lane_issue_slots": terms,
        "four_term_issue_slots": 4 * terms,
    }


if __name__ == "__main__":
    print(
        json.dumps(
            ledger(json.loads(Path("docs/research/qwen_equivalence.json").read_text())),
            indent=2,
        )
    )
