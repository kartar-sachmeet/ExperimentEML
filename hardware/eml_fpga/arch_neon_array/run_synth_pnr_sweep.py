"""Empirical Synthesis & Place-and-Route Scalability Sweep for ARCH_NEON_SIMD_CLUSTER.

Runs:
  1. Lattice ECP5-85F (`synth_ecp5` + `nextpnr-ecp5 --85k`) across N_LANES in {1, 2, 4, 8},
     verifying MULT18X18D == 0 and measuring real routed Fmax (MHz) + LUT4 + DP16KD EBR.
  2. Packs flash-ready bitstream `eml_neon_ecp5.bit` via `yowasp-ecppack` for optimal N_LANES.
  3. Xilinx UltraScale+ VU47P (`synth_xilinx -family xcup`) across N_LANES in {1, 4, 16},
     verifying DSP48E2 == 0 and measuring exact LUT/CARRY8/RAMB18E2/RAMB36E2 scaling.

Always invokes YoWASP tools with RELATIVE paths from repository root!
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

BASE_REL = "hardware/eml_fpga/arch_neon_array"
RTL_REL = f"{BASE_REL}/eml_neon_simd_cluster.v"
YOSYS = ".venv/bin/yowasp-yosys"
NEXTPNR = ".venv/bin/yowasp-nextpnr-ecp5"
ECPPACK = ".venv/bin/yowasp-ecppack"


def _read_stat_json(stat_path: str) -> dict[str, int]:
    """Read exact cell counts emitted by `tee -o <stat_path> stat -json`."""
    data = json.loads(Path(stat_path).read_text(encoding="utf-8"))
    return data["design"]["num_cells_by_type"]


def run_ecp5_sweep() -> list[dict[str, Any]]:
    rows = []
    best_cfg = None
    best_throughput = -1.0

    for n_lanes in (1, 2, 4, 8):
        json_rel = f"{BASE_REL}/ecp5_n{n_lanes}.json"
        stat_rel = f"{BASE_REL}/ecp5_stat_n{n_lanes}.json"
        cfg_rel = f"{BASE_REL}/ecp5_n{n_lanes}.config"
        rep_rel = f"{BASE_REL}/ecp5_pnr_n{n_lanes}.json"

        cmd_y = [
            YOSYS,
            "-p",
            f"read_verilog {RTL_REL}; chparam -set N_LANES {n_lanes} eml_neon_ecp5_top; "
            f"synth_ecp5 -top eml_neon_ecp5_top -json {json_rel}; tee -o {stat_rel} stat -json",
        ]
        subprocess.run(cmd_y, capture_output=True, text=True, check=True)
        cells = _read_stat_json(stat_rel)
        mults = cells.get("MULT18X18D", 0)
        assert mults == 0, f"HARD INVARIANT VIOLATED: MULT18X18D={mults} for N_LANES={n_lanes}"

        cmd_p = [
            NEXTPNR,
            "--85k",
            "--package", "CABGA381",
            "--freq", "100",
            "--seed", "42",
            "--json", json_rel,
            "--textcfg", cfg_rel,
            "--report", rep_rel,
        ]
        res_p = subprocess.run(cmd_p, capture_output=True, text=True, check=False)
        pnr = json.loads(Path(rep_rel).read_text(encoding="utf-8"))
        fmax_dict = pnr.get("fmax", {})
        fmax_mhz = 0.0
        for clk_info in fmax_dict.values():
            fmax_mhz = max(fmax_mhz, float(clk_info.get("achieved", 0.0)))

        util = pnr.get("utilization", {})
        lut4_used = util.get("TRELLIS_COMB", {}).get("used", cells.get("LUT4", 0))
        ff_used = util.get("TRELLIS_FF", {}).get("used", 0)
        ebr_used = util.get("DP16KD", {}).get("used", cells.get("DP16KD", 0))
        eff_gops = (n_lanes * fmax_mhz) / 1000.0  # peak G-EML/s at II=1

        row = {
            "n_lanes": n_lanes,
            "MULT18X18D": mults,
            "lut4_synth": cells.get("LUT4", 0),
            "trellis_comb_used": lut4_used,
            "trellis_comb_avail": util.get("TRELLIS_COMB", {}).get("available", 83640),
            "trellis_ff_used": ff_used,
            "dp16kd_ebr_used": ebr_used,
            "dp16kd_ebr_avail": util.get("DP16KD", {}).get("available", 208),
            "routed_fmax_mhz": round(fmax_mhz, 2),
            "peak_g_eml_per_s": round(eff_gops, 4),
            "pnr_returncode": res_p.returncode,
        }
        rows.append(row)
        print(
            f"[ECP5-85F N={n_lanes}] MULT18X18D={mults} | COMB={lut4_used}/83640 | "
            f"EBR={ebr_used}/208 | Routed Fmax={fmax_mhz:.2f} MHz | Peak={eff_gops:.3f} G-EML/s",
            flush=True,
        )
        if eff_gops > best_throughput:
            best_throughput = eff_gops
            best_cfg = (n_lanes, cfg_rel)

    # Pack flashable .bit bitstream for best ECP5-85F configuration
    assert best_cfg is not None
    best_n, best_cfg_rel = best_cfg
    bit_rel = f"{BASE_REL}/eml_neon_ecp5.bit"
    subprocess.run([ECPPACK, best_cfg_rel, bit_rel], check=True)
    bit_bytes = Path(bit_rel).stat().st_size
    print(f"[ECPPACK] Packed {bit_rel} ({bit_bytes:,} bytes) for optimal N_LANES={best_n}", flush=True)
    return rows, {"optimal_n_lanes": best_n, "bitstream_path": bit_rel, "bitstream_bytes": bit_bytes}


def run_xilinx_xcup_sweep() -> list[dict[str, Any]]:
    rows = []
    for n_lanes in (1, 4, 16):
        stat_rel = f"{BASE_REL}/xcup_stat_n{n_lanes}.json"
        cmd = [
            YOSYS,
            "-p",
            f"read_verilog {RTL_REL}; chparam -set N_LANES {n_lanes} eml_neon_simd_cluster; "
            f"synth_xilinx -family xcup -top eml_neon_simd_cluster; tee -o {stat_rel} stat -json",
        ]
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        cells = _read_stat_json(stat_rel)
        dsps = cells.get("DSP48E2", 0)
        assert dsps == 0, f"HARD INVARIANT VIOLATED: DSP48E2={dsps} for N_LANES={n_lanes}"

        total_luts = sum(cells.get(f"LUT{k}", 0) for k in range(1, 7))
        carry8 = cells.get("CARRY8", 0)
        ffs = sum(cells.get(k, 0) for k in ("FDRE", "FDSE", "FDCE", "FDPE"))
        ramb18 = cells.get("RAMB18E2", 0)
        ramb36 = cells.get("RAMB36E2", 0)

        row = {
            "n_lanes": n_lanes,
            "DSP48E2": dsps,
            "total_lut_cells": total_luts,
            "lut6_only": cells.get("LUT6", 0),
            "CARRY8": carry8,
            "flip_flops": ffs,
            "RAMB18E2": ramb18,
            "RAMB36E2": ramb36,
            "equiv_ramb18": ramb18 + 2 * ramb36,
            "luts_per_lane": round(total_luts / n_lanes, 1),
            "equiv_ramb18_per_lane": round((ramb18 + 2 * ramb36) / n_lanes, 2),
        }
        rows.append(row)
        print(
            f"[VU47P xcup N={n_lanes}] DSP48E2={dsps} | LUTs={total_luts} ({row['luts_per_lane']}/lane) | "
            f"CARRY8={carry8} | RAMB18={ramb18} RAMB36={ramb36} (eq18={row['equiv_ramb18']})",
            flush=True,
        )
    return rows


def main() -> None:
    ecp5_rows, bit_info = run_ecp5_sweep()
    xcup_rows = run_xilinx_xcup_sweep()
    report = {
        "architecture": "ARCH_NEON_SIMD_CLUSTER",
        "ecp5_85f_pnr_sweep": ecp5_rows,
        "ecp5_bitstream": bit_info,
        "xilinx_vu47p_xcup_sweep": xcup_rows,
    }
    out = Path(f"{BASE_REL}/synth_pnr_sweep_report.json")
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
