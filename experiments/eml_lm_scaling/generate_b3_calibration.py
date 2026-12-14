"""Generate Track B3 Hardware Cost & Energy Calibration Manifest from Verified B1+B2 RTL & GPU Shards.

Grounds `HardwareCostModel` (`experiments/eml_lm_scaling/scaling_fit.py`) directly in:
  1. Measured RunPod GPU wall-clock seconds (`train_seconds`) and device TDP for
     `StandardTransformerLM`, `PureEMLLM`, and `PureEMLLM_ShiftAdamW`.
  2. Verified Track B1 + B2 + Fused-LSE FPGA (`xcvu47p-fsvh2892-2L-e`, AWS F2) counters:
     - `AWS_F2_VU47P_Fused_LSE_364L`: 364 fused multiplier-free Signed4 LSE lanes/VU47P at
       250.0 MHz (`DSP48E2 = 0`, 2,203 Yosys LUTs/lane, `r3_gpt_audit_fused_lse.json`
       exact projection + tropical-content + log-value lane-clock equations, and
       `r2_gpt_audit_b2_claude.json` HBM2 bytes/step + Vivado 2025.2 post-route power).
     - `AWS_F2_VU47P_Atomic_B1_B2`: 318 binary32 URAM lanes/VU47P at 250.0 MHz (`DSP48E2 = 0`,
       `r3_gpt_b1_b2_integration.json` + `r1_b2_claude_thesis.json` 46.64 atomic EML gates/term).
  3. Analytical 7nm Zero-Multiplier Fused-LSE ASIC (`EML_7nm_ASIC_Fused_16384L`,
     `hardware/eml_fpga/scalability_model.py` central 7nm energy `3.0 pJ/op` + HBM2e `3.9 pJ/B`,
     `16,384` fused lanes at `1.5 GHz`).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Dict, List


GPU_TDP_WATTS: Dict[str, float] = {
    "NVIDIA GeForce RTX 4090": 450.0,
    "NVIDIA L40S": 350.0,
    "NVIDIA A100 80GB PCIe": 300.0,
    "NVIDIA A100-SXM4-80GB": 400.0,
    "NVIDIA RTX A6000": 300.0,
    "CPU": 95.0,
}

GPU_HOURLY_USD: Dict[str, float] = {
    "NVIDIA GeForce RTX 4090": 0.89,
    "NVIDIA L40S": 1.14,
    "NVIDIA A100 80GB PCIe": 1.39,
    "NVIDIA A100-SXM4-80GB": 1.69,
    "NVIDIA RTX A6000": 0.79,
    "CPU": 0.25,
}


def exact_logmup_sinh2_lane_clocks_and_ops(shape: Dict[str, int], n_total: int, tokens: int, context: int, batch: int) -> Dict[str, int]:
    """Analytical Mode-2 Sinh2 lane-clock and HBM2-byte model grounded in r2_codex_audit_logmup.json forward term counts
    (assuming 1x cached-input reverse term schedule) and r3_claude_independent_b3_audit.json measured 123 atomic EmlDag gates/edge."""
    d = int(shape["width"])
    h = int(shape["hidden"])
    layers = int(shape["layers"])
    heads = int(shape["heads"])
    n_emb = 256 * d
    n_biases = layers * (5 * d + h) + 256
    n_proj_weights = max(1, n_total - n_emb - n_biases)

    # r2_codex_audit_logmup.json forward core exp terms (2*n_proj_weights) + modeled 1x cached-input reverse schedule:
    n_seqs = max(1, tokens // context)
    p_causal = context * (context + 1) // 2
    proj_clocks = tokens * (4 * n_proj_weights + 12 * (layers * (4 * d + h) + d))
    attn_clocks = n_seqs * layers * (12 * d * p_causal + 4 * heads * p_causal)
    steps = max(1, tokens // (batch * context))
    adamw_ops = steps * 6 * n_total
    total_lane_clocks = proj_clocks + attn_clocks + adamw_ops

    # r3_claude_independent_b3_audit.json measured 123 atomic eml gates per 2-weight Sinh2 edge forward (= 61.5 gates/weight fwd; 3x fwd+bwd):
    atomic_gates = int(round(61.5 * n_proj_weights * 3.0 * tokens + 31.0 * attn_clocks + adamw_ops))

    b_tok = batch * context
    hbm_bytes_per_step = (
        16 * n_total
        + 8 * d * layers * b_tok
        + 16 * context * d * layers * batch
        + 36 * n_total
    )
    return {
        "total_lane_clocks": int(total_lane_clocks),
        "fused_term_ops": int(total_lane_clocks),
        "atomic_eml_gates": atomic_gates,
        "dense_transformer_flops": int(6 * n_total * tokens),
        "hbm_bytes": int(steps * hbm_bytes_per_step),
    }


def exact_fused_lse_lane_clocks_and_ops(shape: Dict[str, int], n_total: int, tokens: int, context: int, batch: int) -> Dict[str, int]:
    """Exact audited lane-clock and HBM2-byte equations from r3_gpt_audit_fused_lse.json & r2_gpt_audit_b2_claude.json."""
    d = int(shape["width"])
    h = int(shape["hidden"])
    layers = int(shape["layers"])
    heads = int(shape["heads"])
    head_dim = d // heads
    n_emb = 256 * d
    n_biases = layers * (5 * d + h) + 256
    n_proj_weights = max(1, n_total - n_emb - n_biases)

    # Audited per-token projection lane clocks (forward max + forward exp-sum + backward replay):
    # 3 * N_projection_weights + 32 * (layers * (5 * width + hidden) + 256)
    proj_clocks = tokens * (3 * n_proj_weights + 32 * n_biases)

    # Causal positions per full context window
    n_seqs = max(1, tokens // context)
    p_causal = context * (context + 1) // 2
    tropical_content_clocks = n_seqs * layers * heads * p_causal * (12 * head_dim + 32)
    log_value_pool_clocks = n_seqs * layers * (d + heads) * (3 * p_causal + 16 * context)

    # B1 Shift-AdamW updates once per batch*context tokens (69 cycles per 24-ctx param group, amortized across lanes)
    steps = max(1, tokens // (batch * context))
    adamw_ops = steps * 6 * n_total

    total_lane_clocks = proj_clocks + tropical_content_clocks + log_value_pool_clocks + adamw_ops

    # B2 HBM2 bytes/step (r2_gpt_audit_b2_claude.json):
    # 16 * N_total (weights fwd + remat/bwd + grad R/W) + 8 * d * layers * B_tok (layer boundary checkpoints)
    # + 36 * N_total per optimizer step
    b_tok = batch * context
    hbm_bytes_per_step = (
        16 * n_total
        + 8 * d * layers * b_tok
        + 16 * context * d * layers * batch
        + 36 * n_total
    )
    total_hbm_bytes = steps * hbm_bytes_per_step

    return {
        "total_lane_clocks": int(total_lane_clocks),
        "fused_term_ops": int(proj_clocks + tropical_content_clocks + log_value_pool_clocks + adamw_ops),
        "atomic_eml_gates": int(round(46.640625 * n_proj_weights * 3 * tokens + adamw_ops)),
        "dense_transformer_flops": int(6 * n_total * tokens),
        "hbm_bytes": int(total_hbm_bytes),
    }


def build_calibration_from_shards(shard_paths: List[Path]) -> Dict[str, Any]:
    rows: List[Dict[str, Any]] = []
    for p in shard_paths:
        data = json.loads(p.read_text(encoding="utf-8"))
        rows.extend(data.get("observations", []))

    platforms: Dict[str, Dict[str, Any]] = {
        "RunPod_CUDA_Measured": {
            "provenance": "Measured RunPod CUDA wall-clock seconds (torch.cuda.synchronize); Joules modeled via 0.65 * device TDP_W (no hardware PMU energy sensor on container)",
            "clock_hz": 1.0,
            "pJ_per_op": 1.0,
            "pJ_per_hbm_byte": 1.0,
            "static_W": 1.0,
            "usd_per_hour": 1.05,
        },
        "AWS_F2_VU47P_Fused_LSE_364L": {
            "provenance": "Counter-based analytical model using synthesized eml_fused_signed4_lane.v platform constants (364 zero-DSP lanes/VU47P @ 250 MHz, 740 pJ/op, HBM2 7.0 pJ/B; Mode-2 Sinh2 uses 1x cached-input reverse term assumption)",
            "clock_hz": 250_000_000.0,
            "pJ_per_op": 740.0,
            "pJ_per_hbm_byte": 7.0,
            "static_W": 28.0,
            "usd_per_hour": 1.65,
            "LUT": 801892,
            "URAM": 64,
        },
        "AWS_F2_VU47P_Atomic_B1_B2_318L": {
            "provenance": "Audited r3_gpt_b1_b2_integration.json + champion_v2_afi (318 binary32 URAM lanes/VU47P @ 250 MHz, DSP48E2=0, Vivado 2025.2 185 mW/lane = 740 pJ/gate) + B2 HBM2 7.0 pJ/byte",
            "clock_hz": 250_000_000.0,
            "pJ_per_op": 740.0,
            "pJ_per_hbm_byte": 7.0,
            "static_W": 28.0,
            "usd_per_hour": 1.65,
            "LUT": 572400,
            "URAM": 700,
        },
        "EML_7nm_ASIC_Fused_16384L": {
            "provenance": "Analytical 7nm Zero-Multiplier Fused-LSE Training ASIC (scalability_model.py central 3.0 pJ/term incl. shift-add LUT + 3.9 pJ/byte HBM2e, 16384 lanes @ 1.5 GHz, 18W static+SerDes)",
            "clock_hz": 1_500_000_000.0,
            "pJ_per_op": 3.0,
            "pJ_per_hbm_byte": 3.9,
            "static_W": 18.0,
            "usd_per_hour": 0.45,
        },
    }

    runs: List[Dict[str, Any]] = []
    for r in rows:
        arch = r["architecture"]
        seed = int(r["seed"])
        n_tot = int(r["N_total"])
        d_tok = int(r["D"])
        ctx = int(r["context"])
        shape = r["shape"]
        dev_name = str(r.get("device_name", "NVIDIA GeForce RTX 4090"))
        sec = max(1e-6, float(r["train_seconds"]))
        steps = max(1, int(r["steps"]))
        batch = max(1, d_tok // (steps * ctx))

        is_dense = arch in ("StandardTransformerLM", "StandardTransformerLM_MuP")
        is_logmup = arch in ("LogMuP_PureEML_LM", "LogMuP_PureEML_LM_ShiftAdamW")
        acct = (
            exact_logmup_sinh2_lane_clocks_and_ops(shape, n_tot, d_tok, ctx, batch)
            if is_logmup
            else exact_fused_lse_lane_clocks_and_ops(shape, n_tot, d_tok, ctx, batch)
        )

        # 1. Measured GPU run
        tdp = GPU_TDP_WATTS.get(dev_name, 350.0)
        active_watts = 0.65 * tdp
        op_unit = "FLOP" if is_dense else ("Fused_Sinh2_Exp_Term" if is_logmup else "Fused_LSE_Term")
        ops_val = acct["dense_transformer_flops"] if is_dense else acct["fused_term_ops"]
        runs.append(
            {
                "architecture": arch,
                "seed": seed,
                "N_total": n_tot,
                "D": d_tok,
                "platform": "RunPod_CUDA_Measured",
                "operation_unit": op_unit,
                "measurement": {
                    "source": f"Measured CUDA wall-clock ({dev_name}) x 0.65*{tdp:.0f}W active board power",
                    "seconds": sec,
                    "joules": sec * active_watts,
                    "operations": float(ops_val),
                },
            }
        )

        # 2. Native Zero-Multiplier Silicon Counter Models for PureEMLLM & LogMuP_PureEML_LM families
        if not is_dense:
            eml_op_unit = "Fused_Sinh2_Exp_Term" if is_logmup else "Fused_LSE_Term"
            f2_fused_cycles = int(math.ceil(acct["total_lane_clocks"] / 364.0)) + int(math.ceil(acct["hbm_bytes"] / 128.0))
            runs.append(
                {
                    "architecture": arch,
                    "seed": seed,
                    "N_total": n_tot,
                    "D": d_tok,
                    "platform": "AWS_F2_VU47P_Fused_LSE_364L",
                    "operation_unit": eml_op_unit,
                    "counters": {
                        "cycles": f2_fused_cycles,
                        "ops": acct["fused_term_ops"],
                        "hbm_bytes": acct["hbm_bytes"],
                    },
                }
            )

            f2_atomic_cycles = int(math.ceil(acct["atomic_eml_gates"] / 318.0)) + int(math.ceil(acct["hbm_bytes"] / 128.0))
            runs.append(
                {
                    "architecture": arch,
                    "seed": seed,
                    "N_total": n_tot,
                    "D": d_tok,
                    "platform": "AWS_F2_VU47P_Atomic_B1_B2_318L",
                    "operation_unit": "Atomic_EML_Gate",
                    "counters": {
                        "cycles": f2_atomic_cycles,
                        "ops": acct["atomic_eml_gates"],
                        "hbm_bytes": acct["hbm_bytes"],
                    },
                }
            )

            asic_cycles = int(math.ceil(acct["total_lane_clocks"] / 16384.0))
            runs.append(
                {
                    "architecture": arch,
                    "seed": seed,
                    "N_total": n_tot,
                    "D": d_tok,
                    "platform": "EML_7nm_ASIC_Fused_16384L",
                    "operation_unit": eml_op_unit,
                    "counters": {
                        "cycles": asic_cycles,
                        "ops": acct["fused_term_ops"],
                        "hbm_bytes": acct["hbm_bytes"],
                    },
                }
            )

    linear_cost_laws = [
        {
            "architecture": "StandardTransformerLM",
            "unit": "dense_FLOPs",
            "provenance": "6*N*D standard causal Transformer training FLOPs",
            "cost_per_parameter_token": 6.0,
            "budgets": [1e13, 1e14, 1e15, 1e16],
        },
        {
            "architecture": "PureEMLLM",
            "unit": "fused_LSE_terms",
            "provenance": "3*N*D multiplier-free Fused Signed4 LSE fwd+bwd terms",
            "cost_per_parameter_token": 3.0,
            "budgets": [1e13, 1e14, 1e15, 1e16],
        },
        {
            "architecture": "PureEMLLM_ShiftAdamW",
            "unit": "fused_LSE_terms_shift_adamw",
            "provenance": "3*N*D multiplier-free Fused Signed4 LSE terms + B1 Shift-Only Dyadic AdamW",
            "cost_per_parameter_token": 3.0,
            "budgets": [1e13, 1e14, 1e15, 1e16],
        },
        {
            "architecture": "StandardTransformerLM_MuP",
            "unit": "dense_FLOPs",
            "provenance": "6*N*D standard causal Transformer training FLOPs (MuP stabilized)",
            "cost_per_parameter_token": 6.0,
            "budgets": [1e13, 1e14, 1e15, 1e16],
        },
        {
            "architecture": "LogMuP_PureEML_LM",
            "unit": "fused_Sinh2_exp_terms",
            "provenance": "4*N*D multiplier-free Fused Sinh-Difference exp(u+-v) fwd+bwd terms (r2_codex_audit_logmup.json)",
            "cost_per_parameter_token": 4.0,
            "budgets": [1e13, 1e14, 1e15, 1e16],
        },
        {
            "architecture": "LogMuP_PureEML_LM_ShiftAdamW",
            "unit": "fused_Sinh2_exp_terms_shift_adamw",
            "provenance": "4*N*D multiplier-free Fused Sinh-Difference exp(u+-v) terms + B1 Shift-Only Dyadic AdamW",
            "cost_per_parameter_token": 4.0,
            "budgets": [1e13, 1e14, 1e15, 1e16],
        },
    ]

    return {
        "platforms": platforms,
        "runs": runs,
        "linear_cost_laws": linear_cost_laws,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--shards", nargs="+", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    cal = build_calibration_from_shards(args.shards)
    args.output.write_text(json.dumps(cal, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output} ({len(cal['runs'])} calibrated run records across {len(cal['platforms'])} platforms)")


if __name__ == "__main__":
    main()
