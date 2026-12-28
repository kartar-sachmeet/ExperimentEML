"""KT-2 physical flow. `gr`: OpenSTA, then KT-1's OpenROAD script verbatim (the pre-registered comparison).
`dr`: the same script on LEF-aligned tracks, then detailed routing, RC extraction and timing."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.verified_math_hw import aig_cert as ac  # noqa: E402
from experiments.verified_math_hw import sta_pnr as sp  # noqa: E402

BUILD = HERE / "build"
ARTIFACTS = HERE / "artifacts"
# IHP rules from OpenROAD-flow-scripts, flow/platforms/ihp-sg13g2/IHP_rcx_patterns.rules
RCX = ARTIFACTS / "IHP_rcx_patterns.rules"
ARMS = {
    ("exp16", "flat_proved"): (ARTIFACTS / "mapped/exp16_flat_proved.mapped.v", "exp16_r3_pruned_flat"),
    ("exp16", "unpruned_flat"): (ARTIFACTS / "mapped/exp16_unpruned_flat.mapped.v", "exp16_rangered_conv"),
    ("rsqrt16", "flat_proved"): (ARTIFACTS / "mapped/rsqrt16_flat_proved.mapped.v", "rsqrt16_pruned_flat"),
    ("rsqrt16", "unpruned_flat"): (ARTIFACTS / "mapped/rsqrt16_unpruned_flat.mapped.v", "rsqrt16_unpruned_flat"),
    ("exp24", "flat_proved"): (ARTIFACTS / "mapped/exp24_flat_proved.mapped.v", "exp24_csa_flat"),
    ("exp24", "unpruned_flat"): (ARTIFACTS / "mapped/exp24_unpruned_flat.mapped.v", "exp24_flat"),
}


def report(text: str) -> dict:
    r = sp.parse_openroad_report(text)
    return {"area_um2": r["pnr_area_um2"], "util_pct": r["pnr_util_pct"], "delay_ns": r["pnr_delay_ns"],
            "vectorless_power_mw": r["pnr_power_mw"]}


def kt1_script(bench: str, arm: str) -> tuple[str, Path, str]:
    """KT-1's own OpenROAD script for this arm (self-contained, no /dev/shm), without the final `exit`."""
    mapped, top = ARMS[bench, arm]
    base = f"""
read_lef {sp.DEFAULT_TECH_LEF}
read_lef {sp.DEFAULT_STD_LEF}
read_liberty {sp.DEFAULT_LIB_IHP}
read_verilog {mapped}
link_design {top}

set_input_delay 0.0 [all_inputs]
set_output_delay 0.0 [all_outputs]
set_driving_cell -lib_cell sg13g2_buf_4 [all_inputs]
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
estimate_parasitics -placement
repair_design
detailed_placement

set_routing_layers -signal Metal2-Metal5
global_route -congestion_iterations 40
estimate_parasitics -global_routing
report_design_area
report_checks -path_delay max -unconstrained -digits 4
report_power -digits 4
"""
    return base, mapped, top


def openroad(tag: str, tcl: str, threads: int) -> str:
    d = BUILD / "pnr"
    (d / f"{tag}.tcl").write_text(tcl)
    log = d / f"{tag}.log"
    with open(log, "w") as fh:  # streamed, so a slow router is visible
        rc = subprocess.run([sp.find_openroad(), "-no_init", "-threads", str(threads), "-exit", str(d / f"{tag}.tcl")],
                            stdout=fh, stderr=subprocess.STDOUT).returncode
    text = log.read_text()
    if rc:
        raise RuntimeError(f"{tag}: rc={rc}\n{text[-2500:]}")
    return text


def run_global(bench: str, arm: str, threads: int = 4) -> dict:
    """The pre-registered comparison: OpenSTA before layout, then KT-1's global-route script verbatim."""
    base, mapped, top = kt1_script(bench, arm)
    d = BUILD / "pnr"
    d.mkdir(parents=True, exist_ok=True)
    tag = f"{bench}_{arm}"
    delay, power = sp.run_opensta(mapped, top, out_log=d / f"{tag}.sta.log")
    log = openroad(f"{tag}.gr", base + f"write_verilog {d}/{tag}.gr.v\nexit\n", threads)
    res = dict(bench=bench, arm=arm, top=top, mapped=str(mapped),
               mapped_sha256=hashlib.sha256(mapped.read_bytes()).hexdigest(),
               pre_layout=dict(delay_ns=delay, vectorless_power_mw=power), global_route=report(log))
    (d / f"{tag}.gr.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res), flush=True)
    return res


def run_detailed(bench: str, arm: str, threads: int = 4) -> dict:
    """Detailed route. KT-1's track offsets (0.24/0.21) sit half a pitch away from the LEF's OFFSET 0 grid,
    on which the standard-cell pins lie; global routing ignores that but detailed routing does not converge
    in reasonable time. Both arms therefore use tracks at offset 0. Everything else is KT-1's script."""
    base, mapped, top = kt1_script(bench, arm)
    base, n = re.subn(r"-x_offset 0\.24 (.*?)-y_offset 0\.21 ", r"-x_offset 0 \1-y_offset 0 ", base)
    assert n == 5
    d = BUILD / "pnr"
    tag = f"{bench}_{arm}"
    log = openroad(f"{tag}.dr", base + f"""
foreach n {{one_ zero_}} {{
  set net [[ord::get_db_block] findNet $n]
  if {{$net != "NULL"}} {{
    set loads [expr [llength [$net getITerms]] + [llength [$net getBTerms]]]
    puts "@@TIE $n loads=$loads"
    if {{$loads == 0}} {{ odb::dbNet_destroy $net }}
  }}
}}
puts "@@DETAILED"
detailed_route -output_drc {d}/{tag}.drc.rpt -output_maze {d}/{tag}.maze.log -verbose 1
write_verilog {d}/{tag}.routed.v
write_def {d}/{tag}.routed.def
puts "@@EXTRACT"
define_process_corner -ext_model_index 0 typ
extract_parasitics -ext_model_file {RCX}
write_spef {d}/{tag}.spef
read_spef {d}/{tag}.spef
report_design_area
report_checks -path_delay max -unconstrained -digits 4
report_power -digits 4
exit
""", threads)
    g, rest = log.split("@@DETAILED")
    dr, ex = rest.split("@@EXTRACT")
    drc = d / f"{tag}.drc.rpt"
    viol = re.findall(r"Number of violations = (\d+)", dr)
    res = dict(bench=bench, arm=arm, top=top, global_route_aligned_tracks=report(g), detailed_route=report(ex),
               violations_per_iteration=[int(v) for v in viol],
               drc_report_entries=len(re.findall(r"violation type", drc.read_text())) if drc.exists() else None,
               wirelength_um=int(re.findall(r"Total wire length = (\d+) um", dr)[-1]),
               vias=int(re.findall(r"Total number of vias = (\d+)", dr)[-1]))
    (d / f"{tag}.dr.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res), flush=True)
    return res


def to_aag(verilog: Path, top: str, out: Path) -> None:
    """Re-import a placed-and-routed netlist: Liberty functions -> AIG -> one flat ASCII AIGER file."""
    script = (f"read_liberty -ignore_miss_func {sp.DEFAULT_LIB_IHP}; read_verilog -overwrite {verilog}; "
              f"hierarchy -check -top {top}; flatten; opt_clean; aigmap; opt_merge; clean; "
              f"write_aiger -ascii -symbols {out}")
    p = subprocess.run([ac.find_yosys(), "-p", script], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stdout[-1500:] + p.stderr[-1500:])


if __name__ == "__main__":  # pnr.py {gr|dr} [bench ...]; one OpenROAD process at a time
    fn = {"gr": run_global, "dr": run_detailed}[sys.argv[1]]
    for k in ARMS:
        if (len(sys.argv) < 3 or k[0] in sys.argv[2:]) and not (BUILD / "pnr" / f"{k[0]}_{k[1]}.{sys.argv[1]}.json").exists():
            fn(*k)
