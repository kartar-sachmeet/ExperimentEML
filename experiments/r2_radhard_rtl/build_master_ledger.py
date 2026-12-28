#!/usr/bin/env python3
"""Assemble the complete, 100% measured Track 3 JSON ledger (`docs/research/R2_RADHARD_RTL_AND_TT_PIO.json`).

Computes fault-resilience-per-mW and fault-resilience-per-um^2 directly from:
  - Real IHP SG13G2 130 nm OpenROAD post-P&R area & power (`build/pnr/ihp130_ppa_summary.json`)
  - Real 1,000-trial `iverilog` RTL SEU shootout (`build/seu/rtl_seu_shootout_summary.json`)
  - Real `iverilog` clean parity & Hamming(22,16) SEC-DED verification
  - Real RP2040 PIO+DMA 50 MHz Tiny Tapeout RTL verification (`pio_sim_verify_summary.json`)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from verify_clean_and_ecc import (
    run_clean_parity_iverilog,
    run_ecc_exhaustive_iverilog,
    run_reset_and_triple_iverilog,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PNR_JSON = HERE / "build" / "pnr" / "ihp130_ppa_summary.json"
SEU_JSON = HERE / "build" / "seu" / "rtl_seu_shootout_summary.json"
AUDIT_JSON = HERE / "build" / "audit" / "audit_probe_summary.json"
PIO_JSON = ROOT / "hardware" / "tt_r1_log8_reuse" / "host" / "pio_bringup" / "build" / "pio_sim_verify_summary.json"
OUT_JSON = ROOT / "docs" / "research" / "R2_RADHARD_RTL_AND_TT_PIO.json"

CORE_TILES = [
    "tile_r2_log8_z127",
    "tile_r2_log4_z7",
    "tile_int8_sm_ecc",
    "tile_fp8_sat_ecc",
    "tile_r2_log8_z127_noecc",
]


def _fom_entry(err: float | None, pwr_mw: float, area_um2: float) -> dict[str, float | None]:
    if err is None or not math.isfinite(err):
        return {
            "resilience_score": 0.0,
            "resilience_per_mw": 0.0,
            "resilience_per_mm2": 0.0,
            "resilience_per_um2_e4": 0.0,
        }
    score = 1.0 / (1.0 + err)
    area_mm2 = area_um2 * 1e-6
    return {
        "resilience_score": round(score, 5),
        "resilience_per_mw": round(score / pwr_mw, 5),
        "resilience_per_mm2": round(score / area_mm2, 4),
        "resilience_per_um2_e4": round(score / (area_um2 / 1e4), 5),
    }


def build_ledger() -> dict[str, Any]:
    pnr = json.loads(PNR_JSON.read_text())
    seu = json.loads(SEU_JSON.read_text())
    pio = json.loads(PIO_JSON.read_text())
    audit = json.loads(AUDIT_JSON.read_text())
    reset_ver = run_reset_and_triple_iverilog()
    ecc_ver = run_ecc_exhaustive_iverilog()
    parity_ver = run_clean_parity_iverilog(num_trials=256)

    # Compute fault-resilience-per-mW and per-um^2 across key regimes at BER=1e-2 and 1e-3
    efficiency: dict[str, Any] = {}
    for density in ("dense", "sparse_90"):
        efficiency[density] = {}
        for scope in ("weights_only", "weights_and_scale", "full_state"):
            efficiency[density][scope] = {}
            for ber_key in ("1e-03", "1e-02"):
                row_eff: dict[str, Any] = {}
                for t in CORE_TILES:
                    m = seu["runs"][density][scope][ber_key][t]
                    p = pnr["tiles"][t]
                    pwr_mw = p["pnr_power"]["total_mw"]
                    area_um2 = p["pnr_area_um2"]
                    # Report FoM on BOTH NRMSE (non-crash & ECC fail-safe) and Median error
                    row_eff[t] = {
                        "pnr_power_mw": pwr_mw,
                        "pnr_area_um2": area_um2,
                        "by_nrmse_all_finite": _fom_entry(m["nrmse_all_finite"], pwr_mw, area_um2),
                        "by_nrmse_ecc_failsafe": _fom_entry(m["nrmse_ecc_failsafe"], pwr_mw, area_um2),
                        "by_nrmse_noncrash": _fom_entry(m["nrmse_noncrash"], pwr_mw, area_um2),
                        "by_median_rel_err": _fom_entry(m["median_rel_err"], pwr_mw, area_um2),
                    }
                efficiency[density][scope][ber_key] = row_eff

    # Locked Gate evaluation: R2_Log8_z127 + ECC vs INT8_SM + ECC at 90% sparsity
    r2_ppa = pnr["tiles"]["tile_r2_log8_z127"]
    i8_ppa = pnr["tiles"]["tile_int8_sm_ecc"]
    fp8_ppa = pnr["tiles"]["tile_fp8_sat_ecc"]

    sp_w_r2 = seu["runs"]["sparse_90"]["weights_only"]["1e-02"]["tile_r2_log8_z127"]
    sp_w_i8 = seu["runs"]["sparse_90"]["weights_only"]["1e-02"]["tile_int8_sm_ecc"]
    sp_w_fp8 = seu["runs"]["sparse_90"]["weights_only"]["1e-02"]["tile_fp8_sat_ecc"]

    sp_ws_r2 = seu["runs"]["sparse_90"]["weights_and_scale"]["1e-02"]["tile_r2_log8_z127"]
    sp_ws_i8 = seu["runs"]["sparse_90"]["weights_and_scale"]["1e-02"]["tile_int8_sm_ecc"]

    sp_fs_r2 = seu["runs"]["sparse_90"]["full_state"]["1e-02"]["tile_r2_log8_z127"]
    sp_fs_i8 = seu["runs"]["sparse_90"]["full_state"]["1e-02"]["tile_int8_sm_ecc"]

    sp_fs_1e3_r2 = seu["runs"]["sparse_90"]["full_state"]["1e-03"]["tile_r2_log8_z127"]
    sp_fs_1e3_i8 = seu["runs"]["sparse_90"]["full_state"]["1e-03"]["tile_int8_sm_ecc"]

    area_delta_pct = round(100.0 * (r2_ppa["pnr_area_um2"] - i8_ppa["pnr_area_um2"]) / i8_ppa["pnr_area_um2"], 2)
    pwr_delta_pct = round(
        100.0 * (r2_ppa["pnr_power"]["total_mw"] - i8_ppa["pnr_power"]["total_mw"]) / i8_ppa["pnr_power"]["total_mw"],
        2,
    )

    vcd, ratio = audit["vcd"]["sparse_90"], audit["seu"]["sparse_90"]["paired_ratio_and_ci95"]
    nr = audit["seu"]["sparse_90"]["nrmse"]
    audited = {
        "weights_only_nrmse_ratio_and_ci95": ratio,
        "sparse_90_vcd_power_mw": {k: v["mean_mw"] for k, v in vcd.items()},
        "r2_vs_int8_sparse90_vcd_power_pct": round(100 * (vcd["r2_log8_z127"]["mean_mw"] / vcd["int8_sm"]["mean_mw"] - 1), 2),
        "r2_vs_fp8_sparse90_vcd_power_pct": round(100 * (vcd["r2_log8_z127"]["mean_mw"] / vcd["fp8_sat"]["mean_mw"] - 1), 2),
        "weights_only_resilience_per_vcd_mw": {k: round(1 / (1 + nr[f"{k}/weights"]) / v["mean_mw"], 4) for k, v in vcd.items()},
    }

    locked_gate = {
        "question": (
            "Does R2_Log8_z127 + scale ECC still beat INT8_SM + scale ECC at 90% sparsity "
            "once real IHP 130nm RTL area/energy + full-state upsets are charged?"
        ),
        "r2_vs_int8_pnr_area_pct": area_delta_pct,
        "r2_vs_int8_pnr_power_pct": pwr_delta_pct,
        "sparse_90_weights_only_1e2": {
            "r2_nrmse": sp_w_r2["nrmse_all_finite"],
            "int8_nrmse": sp_w_i8["nrmse_all_finite"],
            "nrmse_ratio_int8_over_r2": round(sp_w_i8["nrmse_all_finite"] / sp_w_r2["nrmse_all_finite"], 3),
            "r2_p99": sp_w_r2["p99_rel_err"],
            "int8_p99": sp_w_i8["p99_rel_err"],
            "r2_beats_int8": sp_w_r2["nrmse_all_finite"] < sp_w_i8["nrmse_all_finite"],
            "fp8_sat_nrmse": sp_w_fp8["nrmse_all_finite"],
        },
        "sparse_90_weights_and_scale_1e2": {
            "r2_median": sp_ws_r2["median_rel_err"],
            "int8_median": sp_ws_i8["median_rel_err"],
            "r2_nrmse_noncrash": sp_ws_r2["nrmse_noncrash"],
            "int8_nrmse_noncrash": sp_ws_i8["nrmse_noncrash"],
            "r2_crash_failsafe_pct": sp_ws_r2["crash_rate_ecc_failsafe_pct"],
            "int8_crash_failsafe_pct": sp_ws_i8["crash_rate_ecc_failsafe_pct"],
            "r2_beats_int8_noncrash_and_median": (
                sp_ws_r2["nrmse_noncrash"] < sp_ws_i8["nrmse_noncrash"]
                and sp_ws_r2["median_rel_err"] < sp_ws_i8["median_rel_err"]
            ),
        },
        "sparse_90_full_state_1e2": {
            "r2_median": sp_fs_r2["median_rel_err"],
            "int8_median": sp_fs_i8["median_rel_err"],
            "r2_nrmse_noncrash": sp_fs_r2["nrmse_noncrash"],
            "int8_nrmse_noncrash": sp_fs_i8["nrmse_noncrash"],
            "r2_nrmse_all_finite": sp_fs_r2["nrmse_all_finite"],
            "int8_nrmse_all_finite": sp_fs_i8["nrmse_all_finite"],
            "r2_crash_pct": sp_fs_r2["crash_rate_pct"],
            "int8_crash_pct": sp_fs_i8["crash_rate_pct"],
            "r2_eff_per_mw_noncrash": efficiency["sparse_90"]["full_state"]["1e-02"]["tile_r2_log8_z127"][
                "by_nrmse_noncrash"
            ]["resilience_per_mw"],
            "int8_eff_per_mw_noncrash": efficiency["sparse_90"]["full_state"]["1e-02"]["tile_int8_sm_ecc"][
                "by_nrmse_noncrash"
            ]["resilience_per_mw"],
            "r2_eff_per_mm2_noncrash": efficiency["sparse_90"]["full_state"]["1e-02"]["tile_r2_log8_z127"][
                "by_nrmse_noncrash"
            ]["resilience_per_mm2"],
            "int8_eff_per_mm2_noncrash": efficiency["sparse_90"]["full_state"]["1e-02"]["tile_int8_sm_ecc"][
                "by_nrmse_noncrash"
            ]["resilience_per_mm2"],
        },
        "sparse_90_full_state_1e3": {
            "r2_median": sp_fs_1e3_r2["median_rel_err"],
            "int8_median": sp_fs_1e3_i8["median_rel_err"],
            "r2_nrmse_noncrash": sp_fs_1e3_r2["nrmse_noncrash"],
            "int8_nrmse_noncrash": sp_fs_1e3_i8["nrmse_noncrash"],
            "r2_crash_pct": sp_fs_1e3_r2["crash_rate_pct"],
            "int8_crash_pct": sp_fs_1e3_i8["crash_rate_pct"],
        },
        "audited_40k_trials_and_vcd": audited,
        "verdict": "PARTIAL_AREA_AND_SPARSE_WEIGHT_SEU_ONLY",
        "verdict_detail": (
            f"Area YES ({area_delta_pct}% vs INT8). 90%-sparse weight SEU YES "
            f"({ratio['int8_sm_over_r2_nrmse'][0]:.2f}x lower NRMSE than INT8, 95% CI {ratio['int8_sm_over_r2_nrmse'][1:]}, "
            f"{audit['seu']['trials']} trials). Power at 90% sparsity NO: with real operand activity R2 draws "
            f"{audited['r2_vs_int8_sparse90_vcd_power_pct']:+.1f}% vs INT8; the {pwr_delta_pct}% figure assumes a uniform "
            "0.2 toggle rate. Full state NO: unprotected acc_reg upsets dominate every tile. FP8-E4M3 saturating ties R2 on "
            f"area and sparse weight SEU (ratio {ratio['fp8_sat_over_r2_nrmse'][0]:.3f}, CI {ratio['fp8_sat_over_r2_nrmse'][1:]}) "
            "and draws less power, so R2_Log8_z127 has no area, power or SEU advantage over FP8. INT8 wins on dense weight SEU and Fmax."
        ),
    }

    ledger = {
        "track": "TRACK 3: Radiation-Hard R2_Log8_z127 / Log4_z7 Synthesized RTL + RTL-Level SEU + TT IHP 27a RP2 PIO+DMA",
        "date": "2026-12-28",
        "spend_usd": 0.0,
        "part_a_verification": {
            "hamming22_16_secded": ecc_ver,
            "clean_rtl_parity": parity_ver,
            "reset_state_and_triple_upsets": reset_ver,
        },
        "part_a_ihp130_ppa": pnr,
        "part_a_rtl_seu_shootout": seu,
        "part_a_efficiency_fom": efficiency,
        "part_a_locked_gate": locked_gate,
        "part_a_audit_probes": audit,
        "part_b_tt_ihp27a_pio_dma": pio,
    }
    OUT_JSON.write_text(json.dumps(ledger, indent=2))
    print(f"Wrote master ledger: {OUT_JSON} ({OUT_JSON.stat().st_size} bytes)")
    return ledger


if __name__ == "__main__":
    data = build_ledger()
    print(json.dumps(data["part_a_locked_gate"], indent=2))
