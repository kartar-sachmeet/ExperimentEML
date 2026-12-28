"""OpenSTA (pre-P&R) and OpenROAD (post-P&R) timing, area, and power runner for IHP SG13G2 130 nm.

Runs 100% locally ($0) using the installed OpenSTA and OpenROAD binaries on real foundry
IHP SG13G2 130 nm Liberty (`sg13g2_stdcell_typ_1p20V_25C.lib`) and LEF (`sg13g2_tech.lef`,
`sg13g2_stdcell.lef`).

Every arm (`unpruned_flat`, `pruned_struct`, `pruned_flat`) is evaluated under identical
constraints:
  - Input driving cell: `sg13g2_buf_4`
  - Output capacitive load: `0.05` pF
  - OpenROAD floorplan: `CoreSite`, 50% utilization, aspect ratio 1.0, 10 um core margin
  - Routing layers: Metal2-Metal5 with official IHP SG13G2 track pitches
  - Global placement -> detailed placement -> repair_design -> global route ->
    `estimate_parasitics -global_routing` -> `report_design_area` / `report_checks` / `report_power`
"""
from __future__ import annotations

import glob
import os
import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


DEFAULT_LIB_IHP = Path(
    "/tmp/ihp-sg13g2-pdk/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib"
)
DEFAULT_TECH_LEF = Path(
    "/tmp/ihp-sg13g2-pdk/ihp-sg13g2/libs.ref/sg13g2_stdcell/lef/sg13g2_tech.lef"
)
DEFAULT_STD_LEF = Path(
    "/tmp/ihp-sg13g2-pdk/ihp-sg13g2/libs.ref/sg13g2_stdcell/lef/sg13g2_stdcell.lef"
)


def find_opensta() -> str:
    env = os.environ.get("OPENSTA")
    if env:
        return env
    hits = sorted(glob.glob("/nix/store/*-opensta/bin/sta"))
    if not hits:
        hits = sorted(glob.glob("/nix/store/*-devshell-dir/bin/sta"))
    if not hits:
        raise FileNotFoundError("OpenSTA binary `sta` not found in /nix/store or $OPENSTA")
    return hits[0]


def find_openroad() -> str:
    env = os.environ.get("OPENROAD")
    if env:
        return env
    hits = sorted(glob.glob("/nix/store/*-openroad-*/bin/openroad"))
    if not hits:
        hits = sorted(glob.glob("/nix/store/*-openroad/bin/openroad"))
    if not hits:
        raise FileNotFoundError("OpenROAD binary `openroad` not found in /nix/store or $OPENROAD")
    return hits[0]


@dataclass
class StaPnrMetrics:
    name: str
    top: str
    # Pre-P&R OpenSTA (zero wire RC, sg13g2_buf_4 driver, 0.05 pF load)
    pre_delay_ns: float
    pre_power_mw: float
    # Post-OpenROAD P&R (global_placement + detailed_placement + repair_design + global_route + RC)
    pnr_area_um2: float
    pnr_util_pct: float
    pnr_delay_ns: float
    pnr_power_mw: float
    pnr_added_buffers: int
    pnr_wirelength_um: float | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def parse_sta_report(text: str) -> tuple[float, float]:
    """Extract (max data arrival time in ns, total power in mW) from OpenSTA output."""
    m_arr = re.search(r"([0-9]+(?:\.[0-9]+)?)\s+data arrival time", text)
    if not m_arr:
        raise ValueError(f"Could not parse data arrival time from OpenSTA output:\n{text[-1200:]}")
    delay_ns = round(float(m_arr.group(1)), 4)

    m_pwr = re.search(r"^Total\s+\S+\s+\S+\s+\S+\s+([0-9.eE+\-]+)", text, flags=re.M)
    power_mw = round(float(m_pwr.group(1)) * 1e3, 4) if m_pwr else 0.0
    return delay_ns, power_mw


def parse_openroad_report(text: str) -> dict[str, Any]:
    """Extract post-P&R area, utilization, delay, power, added buffers, and wirelength."""
    delay_ns, power_mw = parse_sta_report(text)

    m_area = re.search(
        r"Design area\s+([0-9]+(?:\.[0-9]+)?)\s+um?\^2\s+([0-9]+(?:\.[0-9]+)?)%\s+utilization",
        text,
    )
    if not m_area:
        raise ValueError(f"Could not parse Design area from OpenROAD log:\n{text[-1500:]}")
    area_um2 = round(float(m_area.group(1)), 2)
    util_pct = round(float(m_area.group(2)), 2)

    buf_adds = re.findall(r"Inserted\s+(\d+)\s+buffers", text)
    added_buffers = sum(int(x) for x in buf_adds)

    m_wl = re.findall(r"Total wirelength:\s+([0-9]+(?:\.[0-9]+)?)\s+um", text)
    wl_um = round(float(m_wl[-1]), 1) if m_wl else None

    return {
        "pnr_area_um2": area_um2,
        "pnr_util_pct": util_pct,
        "pnr_delay_ns": delay_ns,
        "pnr_power_mw": power_mw,
        "pnr_added_buffers": added_buffers,
        "pnr_wirelength_um": wl_um,
    }


def run_opensta(
    mapped_v: Path,
    top: str,
    *,
    lib_path: Path = DEFAULT_LIB_IHP,
    out_log: Path | None = None,
) -> tuple[float, float]:
    """Run pre-P&R OpenSTA with realistic I/O driver (`sg13g2_buf_4`) and load (`0.05 pF`)."""
    sta_bin = find_opensta()
    tcl = (
        f"read_liberty {lib_path}\n"
        f"read_verilog {mapped_v}\n"
        f"link_design {top}\n"
        f"set_input_delay 0.0 [all_inputs]\n"
        f"set_output_delay 0.0 [all_outputs]\n"
        f"set_driving_cell -lib_cell sg13g2_buf_4 [all_inputs]\n"
        f"set_load 0.05 [all_outputs]\n"
        f"report_checks -path_delay max -unconstrained -digits 4\n"
        f"report_power -digits 4\n"
        f"exit\n"
    )
    p = subprocess.run([sta_bin, "-no_init", "-exit"], input=tcl, text=True, capture_output=True, check=False)
    combined = p.stdout + "\n" + p.stderr
    if out_log is not None:
        out_log.write_text(combined)
    if p.returncode != 0:
        raise RuntimeError(f"OpenSTA failed for {top}:\n{combined[-1500:]}")
    return parse_sta_report(combined)


def run_openroad_pnr(
    mapped_v: Path,
    top: str,
    work_dir: Path,
    *,
    name: str | None = None,
    lib_path: Path = DEFAULT_LIB_IHP,
    tech_lef: Path = DEFAULT_TECH_LEF,
    std_lef: Path = DEFAULT_STD_LEF,
    utilization: int = 50,
    threads: int = 8,
) -> dict[str, Any]:
    """Run full combinational placement, repair_design, global routing, and parasitic STA in OpenROAD."""
    work_dir.mkdir(parents=True, exist_ok=True)
    tag = name or top
    tcl_path = work_dir / f"{tag}.openroad.tcl"
    log_path = work_dir / f"{tag}.openroad.log"
    or_bin = find_openroad()

    tcl = f"""
read_lef {tech_lef}
read_lef {std_lef}
read_liberty {lib_path}
read_verilog {mapped_v}
link_design {top}

set_input_delay 0.0 [all_inputs]
set_output_delay 0.0 [all_outputs]
set_driving_cell -lib_cell sg13g2_buf_4 [all_inputs]
set_load 0.05 [all_outputs]

initialize_floorplan -site CoreSite -utilization {utilization} -aspect_ratio 1.0 -core_space 10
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
estimate_parasitics -placement
repair_design
detailed_placement

set_routing_layers -signal Metal2-Metal5
global_route -congestion_iterations 40
estimate_parasitics -global_routing
report_design_area
report_checks -path_delay max -unconstrained -digits 4
report_power -digits 4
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
        raise RuntimeError(f"OpenROAD P&R failed for {tag}:\n{combined[-2000:]}")
    return parse_openroad_report(combined)


def evaluate_netlist_ppa(
    mapped_v: Path,
    top: str,
    work_dir: Path,
    *,
    name: str | None = None,
    lib_path: Path = DEFAULT_LIB_IHP,
) -> StaPnrMetrics:
    """Run BOTH pre-P&R OpenSTA and post-OpenROAD P&R on `mapped_v` under identical IHP SG13G2 rules."""
    work_dir.mkdir(parents=True, exist_ok=True)
    tag = name or top
    pre_delay, pre_power = run_opensta(
        mapped_v, top, lib_path=lib_path, out_log=work_dir / f"{tag}.opensta.log"
    )
    pnr = run_openroad_pnr(mapped_v, top, work_dir, name=tag, lib_path=lib_path)
    return StaPnrMetrics(
        name=tag,
        top=top,
        pre_delay_ns=pre_delay,
        pre_power_mw=pre_power,
        pnr_area_um2=pnr["pnr_area_um2"],
        pnr_util_pct=pnr["pnr_util_pct"],
        pnr_delay_ns=pnr["pnr_delay_ns"],
        pnr_power_mw=pnr["pnr_power_mw"],
        pnr_added_buffers=pnr["pnr_added_buffers"],
        pnr_wirelength_um=pnr["pnr_wirelength_um"],
    )
