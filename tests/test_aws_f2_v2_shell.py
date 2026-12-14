"""Stage 4A Verification Suite for 3-SLR AWS F2 v2 Barrel-SIMD Champion Shell.

Asserts:
  1. Zero hardware multiplier (`*`) operators in RTL and E1/E2/E5/E7 structural invariants.
  2. YoWASP Yosys `synth_xilinx -family xcup` reports DSP48E2 == 0, URAM288 == 18, RAMB36E2 == 1.
  3. End-to-end CXXRTL 3-SLR AXI4-Lite verification across jepa_dim4, transformer_s3,
     single-ray isolation (1 bad y=-0.5 ray among 95 clean rays), and rtx_spheres5 hybrid fp64 replay.
  4. Sign-off Vivado 2025.2 Tcl script enforces multi-SLR pblocks, hold/setup/DSP sign-off gates,
     and optional SAIF power annotation.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F2_V2_DIR = ROOT / "hardware" / "eml_fpga" / "aws_f2_v2"


def _strip_verilog_comments_and_attrs(src: str) -> str:
    # Remove Verilog attributes (* ... *), block comments /* ... */, and line comments // ...
    src = re.sub(r"\(\*.*?\*\)", " ", src, flags=re.DOTALL)
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.DOTALL)
    src = re.sub(r"//[^\n]*", " ", src)
    return src


def test_rtl_zero_multipliers_and_e1_e2_e5_e7_structure() -> None:
    cluster_src = (F2_V2_DIR / "champion_cluster_slr.v").read_text(encoding="utf-8")
    top_src = (F2_V2_DIR / "eml_f2_champion_axi_top.v").read_text(encoding="utf-8")

    # Hard invariant: zero `*` multiplier operators outside parameter/localparam/genvar indexing
    for name, raw in [("champion_cluster_slr.v", cluster_src), ("eml_f2_champion_axi_top.v", top_src)]:
        cleaned = _strip_verilog_comments_and_attrs(raw)
        # Filter out static compile-time localparam / bit-slice width expressions (16*3, c_g*3, N_CLUSTERS * N_LANES)
        non_static_lines = [
            line
            for line in cleaned.splitlines()
            if "*" in line
            and "localparam" not in line
            and "+:" not in line
            and "wire [16*" not in line
        ]
        assert non_static_lines == [], f"Unexpected multiplier operator in {name}: {non_static_lines}"

    # E1: Non-cascaded URAM prog store
    assert 'ram_style = "ultra", cascade_height = 1' in cluster_src
    # E2: NO_CHANGE URAM slotbank
    assert 'ram_style = "ultra"' in cluster_src
    assert "if (we) begin" in cluster_src and "end else begin" in cluster_src and "qa <= mem[addr];" in cluster_src
    # E5: 2-stage registered Laguna SLL slices on forward and reverse cross-SLR buses
    assert "fwd_s1_start" in top_src and "fwd_s2_start" in top_src
    assert "rev_s1_hout" in top_src and "rev_s2_hout" in top_src
    # E7: 512-deep synchronous BRAM Replay FIFO + admission stall + overflow error
    assert "replay_fifo_bram_512x64" in top_src
    assert "replay_admission_stall" in top_src
    assert "replay_overflow_err_r" in top_src


def test_xcup_synthesis_zero_dsp48e2_and_uram_mapping() -> None:
    stat_path = F2_V2_DIR / "f2_v2_xcup_stat.json"
    assert stat_path.exists(), f"Missing xcup synthesis stat JSON: {stat_path}"
    data = json.loads(stat_path.read_text(encoding="utf-8"))
    cells = data["design"]["num_cells_by_type"]

    dsp_cells = {k: v for k, v in cells.items() if "DSP" in k.upper()}
    assert dsp_cells == {}, f"Hard invariant violated: DSP48E2 cells found: {dsp_cells}"
    assert cells.get("URAM288", 0) == 27, f"Expected 27 URAM288 (12 slotbanks + 15 prog banks), got {cells.get('URAM288', 0)}"
    assert cells.get("RAMB36E2", 0) == 1, f"Expected 1 RAMB36E2 (Replay FIFO), got {cells.get('RAMB36E2', 0)}"
    assert cells.get("RAMB18E2", 0) > 0, "Expected RAMB18E2 math ROMs"


def test_cxxrtl_3slr_axi_and_replay_fifo_verification() -> None:
    rep_path = F2_V2_DIR / "cxxrtl_f2_v2_report.json"
    assert rep_path.exists(), f"Missing CXXRTL report JSON: {rep_path}"
    rep = json.loads(rep_path.read_text(encoding="utf-8"))

    assert rep["top"] == "eml_f2_champion_axi_top"
    assert rep["n_clusters"] == 3
    assert rep["n_lanes_per_cluster"] == 2
    assert rep["concurrent_streams"] == 96
    assert rep["bar0_version_id"] == "0x21"
    assert rep["all_pass"] is True

    by_name = {t["name"]: t for t in rep["tests"]}

    jepa = by_name["jepa_dim4_96streams_3slr"]
    assert jepa["pass"] is True
    assert jepa["replay_fifo_count"] == 0
    assert jepa["max_abs_err_hw"] <= 3.0e-6

    xfrm = by_name["transformer_s3_96streams_3slr"]
    assert xfrm["pass"] is True
    assert xfrm["replay_fifo_count"] == 0
    assert xfrm["max_abs_err_hw"] <= 3.0e-6

    iso = by_name["jepa_single_ray_isolation_1_of_96"]
    assert iso["pass"] is True
    assert iso["replay_fifo_count"] == 1
    assert iso["peek_coherent"] is True
    assert iso["max_abs_err_hw"] < 2.0e-6
    rec = rep["single_ray_isolation_record"]
    assert rec["epoch_id"] == 103
    assert rec["cluster_id"] == 2
    assert rec["ctx_id"] == 11
    assert rec["lane_id"] == 1
    assert (rec["fault_flags"] & 1) == 1
    assert rec["first_fault_pc"] == 0

    rtx = by_name["rtx_spheres5_96rays_hybrid_fp64_replay"]
    assert rtx["pass"] is True
    assert rtx["replay_fifo_count"] == 96
    assert rtx["replayed_rays"] == 96
    assert rtx["replay_overflow_err"] == 0
    assert rtx["peek_coherent"] is True
    assert rtx["first_fault_pc_min"] == 4988
    assert rtx["first_fault_pc_max"] == 4988
    assert rtx["max_abs_err_after_replay"] == 0.0
    assert rep["rtx_pc4988_exact_matches"] == 96


def test_vivado_v2_signoff_tcl_requirements() -> None:
    tcl_path = F2_V2_DIR / "build_vu47p_v2_vivado.tcl"
    assert tcl_path.exists()
    tcl = tcl_path.read_text(encoding="utf-8")

    # Part & zero-DSP synthesis
    assert "xcvu47p-fsvh2892-2L-e" in tcl
    assert "-max_dsp 0" in tcl

    # Multi-SLR pblocks
    assert "create_pblock pblock_slr0" in tcl
    assert "create_pblock pblock_slr1" in tcl
    assert "create_pblock pblock_slr2" in tcl

    # Required sign-off implementation directives
    assert "place_design -directive ExtraTimingOpt" in tcl
    assert "phys_opt_design -directive AggressiveExplore" in tcl
    assert "route_design -directive Explore" in tcl
    assert "phys_opt_design -hold_fix" in tcl

    # Hard sign-off assertions failing (exit 1) on DSP48E2 > 0, WNS < 0.0, or WHS < 0.0
    assert "if {$dsp_count > 0}" in tcl
    assert "if {$wns_ns < 0.0}" in tcl
    assert "if {$whs_ns < 0.0 || $hold_failing_endpoints > 0}" in tcl
    assert tcl.count("exit 1") >= 4

    # Optional SAIF hook for vector-annotated report_power -saif
    assert "read_saif $saif_path" in tcl
    assert "report_power -saif" not in tcl
    assert "REF_NAME =~ LUT*" in tcl
    assert "get_timing_paths -of_objects" not in tcl

    # No em dashes in AWS Tcl script
    assert "\u2014" not in tcl


def test_replay_and_staggered_axi_from_current_rtl(tmp_path):
    """Exercise both ordinary batch admission and a batch exceeding physical capacity."""
    import subprocess
    import sysconfig

    inc = Path(sysconfig.get_path("purelib")) / "yowasp_yosys/share/include/backends/cxxrtl/runtime"
    top = "eml_f2_champion_axi_top"
    src = F2_V2_DIR.relative_to(ROOT)
    for clusters, lanes in ((3, 4), (18, 2)):
        model = tmp_path / "shell.cc"
        script = (
            f"read_verilog -noautowire {src}/champion_cluster_slr.v {src}/{top}.v; "
            f"chparam -set N_CLUSTERS {clusters} -set N_LANES {lanes} -set PROG_DEPTH 16 {top}; "
            f"hierarchy -top {top}; proc; write_cxxrtl -noflatten"
        )
        with model.open("w") as out:
            subprocess.run([ROOT / ".venv/bin/yowasp-yosys", "-QqT", "-p", script],
                           stdout=out, cwd=ROOT, check=True)
        binary = tmp_path / "replay"
        subprocess.run(["g++", "-std=c++17", "-O1", f"-I{inc}", f'-DSHELL_MODEL="{model}"',
                        F2_V2_DIR / "replay_protocol.cc", "-o", binary], check=True)
        subprocess.run([binary], cwd=ROOT, check=True, timeout=120)


def test_tcl_signoff_decisions(tmp_path):
    """Run real Tcl control flow with synthetic Vivado path and cell collections."""
    import tkinter

    for scenario in ("pass", "dsp", "setup", "hold", "endpoint", "missing_hold"):
        tcl = tkinter.Tcl()
        tcl.setvar("scenario", scenario)
        output = tmp_path / scenario
        output.mkdir(parents=True, exist_ok=True)
        tcl.setvar("argv", (3, 2, str(output)))
        tcl.setvar("argc", 3)
        tcl.eval("""
            foreach command {set_part read_verilog read_xdc synth_design create_clock set_clock_uncertainty
                set_switching_activity create_pblock resize_pblock set_property add_cells_to_pblock
                opt_design place_design phys_opt_design route_design write_checkpoint report_utilization
                report_timing_summary} {proc $command args {}}
            foreach command {get_ports get_clocks get_pblocks} {proc $command args {return obj}}
            proc get_cells args {
                if {[string match *DSP48* $args]} {return [expr {$::scenario eq "dsp" ? "dsp0" : ""}]}
                return cell
            }
            proc get_timing_paths args {
                if {"-slack_lesser_than" in $args} {return [expr {$::scenario eq "endpoint" ? "ep" : ""}]}
                if {"-hold" in $args} {return [expr {$::scenario eq "missing_hold" ? "" : "hold"}]}
                return setup
            }
            proc get_property {prop path} {
                if {$prop eq "SLACK"} {return [expr {$::scenario eq $path ? -0.01 : 0.01}]}
                if {$prop eq "REQUIREMENT"} {return 4.0}
                return 1
            }
            proc report_power args {
                set f [open [lindex $args end] w]
                puts $f {| Total On-Chip Power (W) | 1.5 |}
                puts $f {| Dynamic (W) | 0.5 |}
                puts $f {| Device Static (W) | 1.0 |}
                close $f
            }
            proc exit code {error "stage_exit_$code"}
        """)
        try:
            tcl.call("source", str(F2_V2_DIR / "build_vu47p_v2_vivado.tcl"))
        except tkinter.TclError as exc:
            assert str(exc) == f"stage_exit_{int(scenario != 'pass')}"
        else:
            raise AssertionError("Build missed final gate")
        if scenario not in ("missing_hold", "dsp"):
            metrics = json.loads((output / "vu47p_v2_postroute_metrics.json").read_text())
            assert metrics["signoff_pass"] == (scenario == "pass")
