"""Parse Nangate45 Yosys/ABC/OpenSTA results for R3 Pillar 1 (16x16 Systolic MXU)
and compare apples-to-apples (256 PEs) against R2's 64x4 broadcast tile + compute
system-level SRAM weight-reread savings across B = 1, 4, 16, 32, 64!
"""
import argparse
import json
import re
from pathlib import Path


def parse_yosys_stat(log_path: Path):
    txt = log_path.read_text()
    idx = txt.rfind("=== design hierarchy ===")
    sub = txt[idx:] if idx != -1 else txt
    m_cells = re.findall(r"(\d+)\s+cells", sub)
    m_area = re.search(r"Chip area for top module '[^']+':\s+([0-9.]+)", sub)
    m_seq = re.findall(r"of which used for sequential elements:\s+([0-9.]+)\s+\(([0-9.]+)%\)", sub)
    m_wires = re.findall(r"(\d+)\s+wire bits", sub)
    area_um2 = float(m_area.group(1)) if m_area else None
    return {
        "cells": int(m_cells[-1]) if m_cells else None,
        "pe_area_um2": round(area_um2 / 256.0, 3) if area_um2 is not None else None,
        "area_um2": round(area_um2, 3) if area_um2 is not None else None,
        "area_mm2": round(area_um2 / 1e6, 6) if area_um2 is not None else None,
        "seq_area_um2": float(m_seq[-1][0]) if m_seq else None,
        "seq_pct": float(m_seq[-1][1]) if m_seq else None,
        "wire_bits": int(m_wires[-1]) if m_wires else None,
    }


def parse_sta(sta_path: Path):
    txt = sta_path.read_text()
    m_arr = re.search(r"([0-9.]+)\s+data arrival time", txt)
    m_slack = re.search(r"([\-0-9.]+)\s+slack \((MET|VIOLATED)\)", txt)
    m_pwr = re.search(r"Total\s+([0-9.eE+\-]+)\s+([0-9.eE+\-]+)\s+([0-9.eE+\-]+)\s+([0-9.eE+\-]+)", txt)
    arr = float(m_arr.group(1)) if m_arr else None
    slack = float(m_slack.group(1)) if m_slack else None
    # Note: OpenSTA default Nangate45 power is in Watts; convert to mW
    total_mw = float(m_pwr.group(4)) * 1e3 if m_pwr else None
    leak_mw = float(m_pwr.group(3)) * 1e3 if m_pwr else None
    fmax_mhz = round(1000.0 / arr, 2) if arr and arr > 0 else None
    return {
        "arrival_ns": arr,
        "slack_10ns_ns": slack,
        "fmax_mhz": fmax_mhz,
        "sta_vectorless_total_mw": round(total_mw, 4) if total_mw is not None else None,
        "sta_leakage_mw": round(leak_mw, 4) if leak_mw is not None else None,
    }


def compute_sram_reread_model():
    """Exact analytic comparison of SRAM weight reads per decoded token:
    R2 64x4 broadcast tile (rereads weights ceil(B/4) times per batch of B tokens)
    vs R3 16x16 / 128x128 weight-stationary systolic MXU (1 weight read per tile,
    amortized over B tokens; zero bubbles when B >= N!).
    Uses R2's exact DeepSeek-1.5B projection weight count (1,543,569,408 elements)
    and R2's exact 45nm SRAM read energy (5/32 pJ/bit = 1.25 pJ/byte).
    """
    n_weights = 1_543_569_408
    sram_pj_per_byte = 8.0 * (5.0 / 32.0)  # 1.25 pJ/byte (same as R2 system_energy.py)
    hbm_pj_per_byte = 8.0 * 3.97           # 31.76 pJ/byte
    rows = []
    for B in [1, 4, 8, 16, 32, 64]:
        # R2 broadcast (4 contexts): reads weights ceil(B/4) times per batch -> ceil(B/4)/B per token
        r2_sram_reads_per_tok = ((B + 3) // 4) / B
        # R3 systolic MXU (weight-stationary): reads each weight ONCE per batch -> 1/B per token!
        r3_sram_reads_per_tok = 1.0 / B
        r2_sram_mj = n_weights * r2_sram_reads_per_tok * sram_pj_per_byte / 1e9
        r3_sram_mj = n_weights * r3_sram_reads_per_tok * sram_pj_per_byte / 1e9
        hbm_mj = n_weights * (1.0 / B) * hbm_pj_per_byte / 1e9
        rows.append({
            "B": B,
            "r2_sram_weight_reads_per_token": round(r2_sram_reads_per_tok, 5),
            "r3_mxu_sram_weight_reads_per_token": round(r3_sram_reads_per_tok, 5),
            "sram_weight_read_reduction_x": round(r2_sram_reads_per_tok / r3_sram_reads_per_tok, 2),
            "r2_sram_weight_mj_per_tok": round(r2_sram_mj, 4),
            "r3_mxu_sram_weight_mj_per_tok": round(r3_sram_mj, 4),
            "hbm_weight_1byte_mj_per_tok": round(hbm_mj, 4),
        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work-dir", type=Path, required=True)
    args = ap.parse_args()
    work = args.work_dir

    # R2 matched 256-PE broadcast tile baselines from docs/research/R2_SILICON_ARCHITECTURE.md
    r2_baseline = {
        "log8": {"area_mm2": 0.245921, "pe_count": 256, "max_slack_10ns_ns": 5.5178, "broadcast_fanout": 64},
        "fp8_e4m3": {"area_mm2": None, "pe_count": 256, "max_slack_10ns_ns": None, "broadcast_fanout": None},
        "int8": {"area_mm2": 0.299921, "pe_count": 256, "max_slack_10ns_ns": 5.0317, "broadcast_fanout": 64},
        "bf16": {"area_mm2": 0.348541, "pe_count": 256, "max_slack_10ns_ns": 5.4526, "broadcast_fanout": 64},
    }

    formats = [(0, "log8"), (3, "fp8_e4m3"), (1, "int8"), (2, "bf16")]
    report = {
        "pillar": "R3_Pillar1_Systolic_MXU_16x16",
        "primary_baseline": "fp8_e4m3",
        "pe_count": 256,
        "formats": {},
    }

    for fmt_id, name in formats:
        sim_log = (work / f"sim_f{fmt_id}.log").read_text().strip()
        yos = parse_yosys_stat(work / f"syn_f{fmt_id}" / "map.log")
        sta = parse_sta(work / f"syn_f{fmt_id}" / "sta.log")
        r2_area = r2_baseline[name]["area_mm2"]
        entry = {
            "sim_result": sim_log,
            "zero_mul_asserted": (fmt_id == 0),
            "yosys_nangate45": yos,
            "opensta_10ns": sta,
            "r2_256pe_broadcast_baseline": r2_baseline[name],
            "area_ratio_vs_r2_tile": round(yos["area_mm2"] / r2_area, 4) if (yos["area_mm2"] and r2_area) else None,
            "systolic_data_wire_fanout": 1,
        }
        report["formats"][name] = entry

    log8 = report["formats"]["log8"]
    fp8 = report["formats"]["fp8_e4m3"]
    int8 = report["formats"]["int8"]
    bf16 = report["formats"]["bf16"]
    log8_area = log8["yosys_nangate45"]["area_mm2"]
    fp8_area = fp8["yosys_nangate45"]["area_mm2"]
    int8_area = int8["yosys_nangate45"]["area_mm2"]
    bf16_area = bf16["yosys_nangate45"]["area_mm2"]
    log8_pwr = log8["opensta_10ns"]["sta_vectorless_total_mw"]
    fp8_pwr = fp8["opensta_10ns"]["sta_vectorless_total_mw"]
    log8_leak = log8["opensta_10ns"]["sta_leakage_mw"]
    fp8_leak = fp8["opensta_10ns"]["sta_leakage_mw"]
    report["mxu_format_comparison"] = {
        "primary_baseline": "fp8_e4m3",
        "log8_vs_fp8_area_saving_pct": round(100.0 * (1.0 - log8_area / fp8_area), 2),
        "log8_vs_fp8_power_saving_pct": round(100.0 * (1.0 - log8_pwr / fp8_pwr), 2),
        "log8_vs_fp8_leakage_saving_pct": round(100.0 * (1.0 - log8_leak / fp8_leak), 2),
        "log8_vs_int8_area_saving_pct": round(100.0 * (1.0 - log8_area / int8_area), 2),
        "log8_vs_bf16_area_saving_pct": round(100.0 * (1.0 - log8_area / bf16_area), 2),
        "log8_fmax_mhz": log8["opensta_10ns"]["fmax_mhz"],
        "fp8_fmax_mhz": fp8["opensta_10ns"]["fmax_mhz"],
        "int8_fmax_mhz": int8["opensta_10ns"]["fmax_mhz"],
        "bf16_fmax_mhz": bf16["opensta_10ns"]["fmax_mhz"],
    }
    report["sram_reread_model_1_5b"] = compute_sram_reread_model()

    out_path = Path("docs/research/R3_PILLAR1_SYSTOLIC_MXU.json")
    out_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
