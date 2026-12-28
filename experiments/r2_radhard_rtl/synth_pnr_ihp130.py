#!/usr/bin/env python3
"""Yosys 0.69 + OpenSTA + OpenROAD IHP SG13G2 130 nm synthesis, timing, area & power runner.

Synthesizes all 4 comparable 16-lane MAC tiles + un-ECC'd negative control + standalone
Hamming(22,16) SEC-DED ECC block under identical IHP SG13G2 130 nm constraints:
  - Liberty: /tmp/ihp-sg13g2-pdk/.../sg13g2_stdcell_typ_1p20V_25C.lib
  - LEF:     sg13g2_tech.lef + sg13g2_stdcell.lef
  - Clock:   50 MHz (20.0 ns), 2.0 ns input/output delay, sg13g2_buf_4 driver, 0.05 pF load
  - P&R:     CoreSite, 50% util, AR 1.0, 10 um margin, CTS, repair_design, global_route, RC STA
"""
from __future__ import annotations

import glob
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build" / "pnr"

LIB_IHP = Path(
    "/tmp/ihp-sg13g2-pdk/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib"
)
TECH_LEF = Path(
    "/tmp/ihp-sg13g2-pdk/ihp-sg13g2/libs.ref/sg13g2_stdcell/lef/sg13g2_tech.lef"
)
STD_LEF = Path(
    "/tmp/ihp-sg13g2-pdk/ihp-sg13g2/libs.ref/sg13g2_stdcell/lef/sg13g2_stdcell.lef"
)

CLOCK_PERIOD_NS = 20.0  # 50 MHz sign-off target (matches Tiny Tapeout IHP 27a)

TARGETS = [
    ("tile_r2_log8_z127", True),
    ("tile_r2_log4_z7", True),
    ("tile_int8_sm_ecc", False),
    ("tile_fp8_sat_ecc", False),
    ("tile_r2_log8_z127_noecc", True),
    ("hamming22_16_unit", True),
]


def _find_tool(env_var: str, patterns: list[str]) -> str:
    env = os.environ.get(env_var)
    if env:
        return env
    for pat in patterns:
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[0]
    raise FileNotFoundError(f"Tool {env_var} not found in patterns {patterns}")


def find_tools() -> tuple[str, str, str]:
    yosys = _find_tool("YOSYS", ["/nix/store/*-yosys-with-plugins-0.69/bin/yosys"])
    sta = _find_tool("OPENSTA", ["/nix/store/*-opensta/bin/sta"])
    openroad = _find_tool("OPENROAD", ["/nix/store/*-openroad-*/bin/openroad", "/nix/store/*-openroad/bin/openroad"])
    return yosys, sta, openroad


def parse_yosys_stat(stat_text: str) -> dict[str, Any]:
    cells = 0
    m_cells = re.findall(r"^\s*(\d+)\s+(?:[0-9.eE+\-]+\s+)?cells\s*$", stat_text, flags=re.M)
    if m_cells:
        cells = int(m_cells[-1])
    else:
        m_old = re.findall(r"Number of cells:\s+(\d+)", stat_text)
        if m_old:
            cells = int(m_old[-1])
    m_area = re.findall(r"Chip area for (?:top )?module '[^']+':\s+([0-9.]+)", stat_text)
    area = round(float(m_area[-1]), 2) if m_area else 0.0
    m_seq = re.findall(r"of which used for sequential elements:\s+([0-9.]+)", stat_text)
    seq_area = round(float(m_seq[-1]), 2) if m_seq else 0.0
    # Count flip-flops (sg13g2_df*)
    ff_count = sum(int(x) for x in re.findall(r"^\s*(\d+)\s+[0-9.eE+\-]+\s+sg13g2_df\S+", stat_text, flags=re.M))
    if ff_count == 0:
        ff_count = sum(int(x) for x in re.findall(r"sg13g2_df\S+\s+(\d+)", stat_text))
    return {
        "yosys_cells": cells,
        "yosys_ff_cells": ff_count,
        "yosys_area_um2": area,
        "yosys_seq_area_um2": seq_area,
        "yosys_comb_area_um2": round(area - seq_area, 2),
    }


def _parse_check_block(block: str) -> dict[str, float | None]:
    m_arr = re.search(r"^\s*([0-9]+(?:\.[0-9]+)?)\s+data arrival time", block, flags=re.M)
    m_req = re.search(r"^\s*([0-9]+(?:\.[0-9]+)?)\s+data required time", block, flags=re.M)
    m_slk = re.search(r"^\s*(-?[0-9]+(?:\.[0-9]+)?)\s+slack", block, flags=re.M)
    # Extract launch clock network delay (first clock line before startpoint)
    m_clk_launch = re.search(r"^\s*([0-9]+(?:\.[0-9]+)?)\s+clock network delay", block, flags=re.M)
    arr = round(float(m_arr.group(1)), 4) if m_arr else None
    req = round(float(m_req.group(1)), 4) if m_req else None
    slk = round(float(m_slk.group(1)), 4) if m_slk else None
    # Effective critical period = CLOCK_PERIOD_NS - slack
    eff_period = round(CLOCK_PERIOD_NS - slk, 4) if slk is not None else arr
    fmax = round(1000.0 / eff_period, 2) if (eff_period and eff_period > 0) else None
    return {
        "arrival_ns": arr,
        "required_ns": req,
        "slack_ns": slk,
        "crit_period_ns": eff_period,
        "fmax_mhz": fmax,
    }


def _parse_power(text: str) -> dict[str, float]:
    m = re.search(
        r"^Total\s+([0-9.eE+\-]+)\s+([0-9.eE+\-]+)\s+([0-9.eE+\-]+)\s+([0-9.eE+\-]+)",
        text,
        flags=re.M,
    )
    if not m:
        raise ValueError(f"Could not parse Total power from report:\n{text[-1200:]}")
    return {
        "internal_mw": round(float(m.group(1)) * 1e3, 5),
        "switching_mw": round(float(m.group(2)) * 1e3, 5),
        "leakage_uw": round(float(m.group(3)) * 1e6, 5),
        "total_mw": round(float(m.group(4)) * 1e3, 5),
    }


def synthesize_target(yosys: str, top: str, assert_zero_mul: bool) -> dict[str, Any]:
    BUILD.mkdir(parents=True, exist_ok=True)
    mapped_v = BUILD / f"{top}.mapped.v"
    stat_path = BUILD / f"{top}.stat"
    log_path = BUILD / f"{top}.synth.log"

    zero_mul_cmd = "select -assert-none t:$mul t:$macc; " if assert_zero_mul else ""
    script = (
        f"read_verilog {HERE / 'hamming22_16_secded.v'} {HERE / 'radhard_tiles.v'}; "
        f"hierarchy -check -top {top}; "
        f"proc; opt; "
        f"{zero_mul_cmd}"
        f"synth -flatten -top {top}; "
        f"dfflibmap -liberty {LIB_IHP}; "
        f"abc -D 15000 -liberty {LIB_IHP}; "
        f"opt_clean -purge; "
        f"tee -q -o {stat_path} stat -liberty {LIB_IHP}; "
        f"write_verilog -noattr {mapped_v}"
    )
    p = subprocess.run([yosys, "-p", script], capture_output=True, text=True, check=False)
    log_path.write_text(p.stdout + "\n" + p.stderr)
    if p.returncode != 0:
        raise RuntimeError(f"Yosys failed for {top}:\n{p.stdout[-1500:]}\n{p.stderr[-1500:]}")

    stat_text = stat_path.read_text()
    # Sanity check: ensure zero unmapped $mul/$macc/generic cells
    if "$mul" in stat_text or "$macc" in stat_text:
        raise RuntimeError(f"Unmapped multiplier left in {top}")
    info = parse_yosys_stat(stat_text)
    info["mapped_v"] = str(mapped_v)
    info["zero_multipliers_asserted"] = assert_zero_mul
    return info


def run_opensta(sta_bin: str, mapped_v: Path, top: str) -> dict[str, Any]:
    tcl_path = BUILD / f"{top}.opensta.tcl"
    log_path = BUILD / f"{top}.opensta.log"
    tcl = f"""
read_liberty {LIB_IHP}
read_verilog {mapped_v}
link_design {top}

create_clock -name clk -period {CLOCK_PERIOD_NS} [get_ports clk]
set non_clk_in [lsearch -inline -all -not [all_inputs] [get_ports clk]]
set_input_delay 2.0 -clock clk $non_clk_in
set_output_delay 2.0 -clock clk [all_outputs]
set_driving_cell -lib_cell sg13g2_buf_4 $non_clk_in
set_load 0.05 [all_outputs]

puts "MARKER_OVERALL_SETUP"
report_checks -path_delay max -digits 4
puts "MARKER_REG2REG_SETUP"
report_checks -from [all_registers] -to [all_registers] -path_delay max -digits 4
puts "MARKER_POWER"
set_power_activity -global -activity 0.2 -duty 0.5
report_power -digits 6
exit
"""
    tcl_path.write_text(tcl)
    p = subprocess.run([sta_bin, "-no_init", "-exit", str(tcl_path)], text=True, capture_output=True, check=False)
    combined = p.stdout + "\n" + p.stderr
    log_path.write_text(combined)
    if p.returncode != 0:
        raise RuntimeError(f"OpenSTA failed for {top}:\n{combined[-1500:]}")

    ov_blk = combined.split("MARKER_OVERALL_SETUP")[-1].split("MARKER_REG2REG_SETUP")[0]
    r2r_blk = combined.split("MARKER_REG2REG_SETUP")[-1].split("MARKER_POWER")[0]
    pwr_blk = combined.split("MARKER_POWER")[-1]
    return {
        "pre_overall": _parse_check_block(ov_blk),
        "pre_reg2reg": _parse_check_block(r2r_blk),
        "pre_power": _parse_power(pwr_blk),
    }


def run_openroad(or_bin: str, mapped_v: Path, top: str, threads: int = 8) -> dict[str, Any]:
    tcl_path = BUILD / f"{top}.openroad.tcl"
    log_path = BUILD / f"{top}.openroad.log"

    tcl = f"""
read_lef {TECH_LEF}
read_lef {STD_LEF}
read_liberty {LIB_IHP}
read_verilog {mapped_v}
link_design {top}

create_clock -name clk -period {CLOCK_PERIOD_NS} [get_ports clk]
set non_clk_in [lsearch -inline -all -not [all_inputs] [get_ports clk]]
set_input_delay 2.0 -clock clk $non_clk_in
set_output_delay 2.0 -clock clk [all_outputs]
set_driving_cell -lib_cell sg13g2_buf_4 $non_clk_in
set_load 0.05 [all_outputs]

initialize_floorplan -site CoreSite -utilization 50 -aspect_ratio 1.0 -core_space 10
make_tracks Metal1 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42
make_tracks Metal2 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42
make_tracks Metal3 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42
make_tracks Metal4 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42
make_tracks Metal5 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42

place_pins -hor_layers Metal3 -ver_layers Metal2
global_placement -density 0.60 -pad_left 1 -pad_right 1
detailed_placement
check_placement -verbose

set_wire_rc -signal -layer Metal3
set_wire_rc -clock  -layer Metal4
clock_tree_synthesis -root_buf sg13g2_buf_8 -buf_list {{sg13g2_buf_2 sg13g2_buf_4 sg13g2_buf_8}}
detailed_placement
estimate_parasitics -placement
repair_design
detailed_placement

set_routing_layers -signal Metal2-Metal5 -clock Metal2-Metal5
global_route -congestion_iterations 40
estimate_parasitics -global_routing

puts "MARKER_AREA"
report_design_area
puts "MARKER_OVERALL_SETUP"
report_checks -path_delay max -digits 4
puts "MARKER_REG2REG_SETUP"
report_checks -from [all_registers] -to [all_registers] -path_delay max -digits 4
puts "MARKER_POWER"
set_power_activity -global -activity 0.2 -duty 0.5
report_power -digits 6
exit
"""
    tcl_path.write_text(tcl)
    p = subprocess.run(
        [or_bin, "-no_init", "-threads", str(threads), "-exit", str(tcl_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    combined = p.stdout + "\n" + p.stderr
    log_path.write_text(combined)
    if p.returncode != 0:
        raise RuntimeError(f"OpenROAD failed for {top}:\n{combined[-2000:]}")

    area_blk = combined.split("MARKER_AREA")[-1].split("MARKER_OVERALL_SETUP")[0]
    ov_blk = combined.split("MARKER_OVERALL_SETUP")[-1].split("MARKER_REG2REG_SETUP")[0]
    r2r_blk = combined.split("MARKER_REG2REG_SETUP")[-1].split("MARKER_POWER")[0]
    pwr_blk = combined.split("MARKER_POWER")[-1]

    m_area = re.search(
        r"Design area\s+([0-9]+(?:\.[0-9]+)?)\s+um?\^2\s+([0-9]+(?:\.[0-9]+)?)%\s+utilization",
        area_blk,
    )
    if not m_area:
        raise ValueError(f"Could not parse OpenROAD design area for {top}:\n{area_blk}")

    buf_adds = re.findall(r"Inserted\s+(\d+)\s+buffers", combined)
    wl_matches = re.findall(r"Total wirelength:\s+([0-9]+(?:\.[0-9]+)?)\s+um", combined)

    return {
        "pnr_area_um2": round(float(m_area.group(1)), 2),
        "pnr_util_pct": round(float(m_area.group(2)), 2),
        "pnr_added_buffers": sum(int(x) for x in buf_adds),
        "pnr_wirelength_um": round(float(wl_matches[-1]), 1) if wl_matches else None,
        "pnr_overall": _parse_check_block(ov_blk),
        "pnr_reg2reg": _parse_check_block(r2r_blk),
        "pnr_power": _parse_power(pwr_blk),
    }


def run_all() -> dict[str, Any]:
    yosys, sta_bin, or_bin = find_tools()

    def _run_one(item: tuple[str, bool]) -> tuple[str, dict[str, Any]]:
        top, assert_zero_mul = item
        print(f"[IHP130] Synthesizing + STA + OpenROAD P&R: {top} ...", flush=True)
        syn = synthesize_target(yosys, top, assert_zero_mul)
        sta = run_opensta(sta_bin, Path(syn["mapped_v"]), top)
        pnr = run_openroad(or_bin, Path(syn["mapped_v"]), top, threads=2)
        return top, {**syn, **sta, **pnr}

    with ThreadPoolExecutor(max_workers=6) as ex:
        pairs = list(ex.map(_run_one, TARGETS))
    results: dict[str, Any] = dict(pairs)

    # Exact Hamming(22,16) SEC-DED ECC overhead delta inside a real 16-lane tile
    with_ecc = results["tile_r2_log8_z127"]
    no_ecc = results["tile_r2_log8_z127_noecc"]
    standalone = results["hamming22_16_unit"]
    ecc_overhead = {
        "in_tile_delta_cells": with_ecc["yosys_cells"] - no_ecc["yosys_cells"],
        "in_tile_delta_ff_cells": with_ecc["yosys_ff_cells"] - no_ecc["yosys_ff_cells"],
        "in_tile_delta_pre_area_um2": round(with_ecc["yosys_area_um2"] - no_ecc["yosys_area_um2"], 2),
        "in_tile_delta_pnr_area_um2": round(with_ecc["pnr_area_um2"] - no_ecc["pnr_area_um2"], 2),
        "in_tile_delta_pnr_area_pct": round(
            100.0 * (with_ecc["pnr_area_um2"] - no_ecc["pnr_area_um2"]) / no_ecc["pnr_area_um2"], 2
        ),
        "in_tile_delta_pnr_power_mw": round(
            with_ecc["pnr_power"]["total_mw"] - no_ecc["pnr_power"]["total_mw"], 5
        ),
        "in_tile_delta_pnr_power_pct": round(
            100.0
            * (with_ecc["pnr_power"]["total_mw"] - no_ecc["pnr_power"]["total_mw"])
            / no_ecc["pnr_power"]["total_mw"],
            2,
        ),
        "standalone_hamming_cells": standalone["yosys_cells"],
        "standalone_hamming_ff_cells": standalone["yosys_ff_cells"],
        "standalone_hamming_pre_area_um2": standalone["yosys_area_um2"],
        "standalone_hamming_pnr_area_um2": standalone["pnr_area_um2"],
        "standalone_hamming_pnr_power_mw": standalone["pnr_power"]["total_mw"],
    }

    payload = {
        "pdk": "ihp-sg13g2 (sg13g2_stdcell_typ_1p20V_25C)",
        "clock_period_ns": CLOCK_PERIOD_NS,
        "tools": {"yosys": yosys, "opensta": sta_bin, "openroad": or_bin},
        "tiles": results,
        "hamming22_16_ecc_overhead": ecc_overhead,
    }
    out_path = BUILD / "ihp130_ppa_summary.json"
    out_path.write_text(json.dumps(payload, indent=2))
    return payload


if __name__ == "__main__":
    data = run_all()
    print(json.dumps(data["hamming22_16_ecc_overhead"], indent=2))
    for k, v in data["tiles"].items():
        r2r = v["pnr_reg2reg"]
        ov = v["pnr_overall"]
        print(
            f"{k:26s} cells={v['yosys_cells']:5d} pre_area={v['yosys_area_um2']:8.1f} "
            f"pnr_area={v['pnr_area_um2']:8.1f} um2 r2r={str(r2r['crit_period_ns']):>7s}ns "
            f"ov={str(ov['crit_period_ns']):>7s}ns pwr={v['pnr_power']['total_mw']:.4f} mW"
        )
