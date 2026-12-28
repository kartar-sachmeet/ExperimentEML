"""Synthetic Vivado 2025.2 reports with the complete Direct32 endpoint population."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from hardware.r1_cloud import direct32_signoff as gate
from hardware.r1_f2 import direct_signoff as stage


def write_clocks(path, no_clock=0, exclusions=0):
    rows = (f"1. checking no_clock ({no_clock})\n2. checking constant_clock (0)\n"
            f"4. checking unconstrained_internal_endpoints ({exclusions})\n")
    path.write_text(rows + rows.replace("2. checking", "<hidden>/C\n" * no_clock + "2. checking")
                    + f" There are {exclusions} pins that are not constrained "
                    "for maximum delay due to constant clock.\n" + "<hidden>/D\n" * exclusions)


@pytest.fixture
def reports(tmp_path):
    coverage, cdc, paths = [], ["CDC-15  Warning  10785  Clock enable"], []
    for pos, (scope, (width, budget)) in enumerate(gate.CHANNELS.items(), 1245):
        coverage.append(f"{pos}  Max Delay Datapath Only  max_dpo={budget}  -  "
                        f"100 pins  200 pins  {width}  89.02  50.00")
        for i in range(width):
            a = f"{scope}{gate.MEM}mem_reg_{i}/RAMA/CLK"
            b = f"{scope}{gate.MEM}pipe.doutb_reg_reg[{i}]/D"
            paths.append(f"{a}\t{b}\t1.2\t{budget}\t0.001")
            cdc.append(f"  1  CDC-15  Warning  Clock enable   0  Max Delay Datapath Only  {a}  {b}")
    for name, lines in (("cdc.rpt", cdc), ("payload.tsv", paths), ("exceptions.rpt", coverage)):
        (tmp_path / name).write_text("\n".join(lines) + "\n")
    write_clocks(tmp_path / "check.rpt")
    (tmp_path / "ignored.rpt").write_text("Exceptions Report\nPosition  Status\n1316  overridden by DPO 1317\n")
    (tmp_path / "ram.tsv").write_text("narrow\t0\twide\t618\n")
    (tmp_path / "drc.rpt").write_text("Design State : Fully Routed\nReport DRC\n")
    (tmp_path / "reqp.txt").write_text("0\n")
    (tmp_path / "route.rpt").write_text("# of routable nets... : 10 :\n# of fully routed nets... : 10 :\n"
                                        "# of nets with routing errors... : 0 :\n")
    (tmp_path / "timing.rpt").write_text("  WNS(ns)   WPWS(ns)\n  ---   ---\n" + " 0.01 0 0 10" * 3)
    (tmp_path / "bus_skew.rpt").write_text("  Slow  2.222  0.222  2.000\n" * 175)
    (tmp_path / "complete").write_text("direct32\n")
    return tmp_path


def test_clean_and_historical_failures(reports):
    result = gate.audit(reports)
    assert result["verdict"] == "PASS", result
    assert result["checks"]["payload"]["endpoints"] == 10785
    with (reports / "ignored.rpt").open("a") as f:
        for pos in range(1245, 1316):
            f.write(f"{pos}  Totally overridden path by FP 283\n")
    with (reports / "cdc.rpt").open("a") as f:
        f.write("CDC-1  Critical  26  unknown\n" + "  1  CDC-1  Critical  unknown  <hidden>/C  <hidden>/D\n" * 26)
    write_clocks(reports / "check.rpt", 35, 883)
    (reports / "reqp.txt").write_text("130")
    with (reports / "drc.rpt").open("a") as f:
        f.write("| REQP-1773 | Warning | RAMB36E2 | 130 |\n")
        for i in range(130):
            f.write(f"REQP-1773#{i+1} Warning\n")
    result = gate.audit(reports)
    assert result["verdict"] == "FAIL"
    assert set(result["errors"]) == {"critical_cdc", "overridden_dpo", "clock", "REQP-1773"}
    checks = result["checks"]
    assert (checks["overridden_dpo"], checks["critical_cdc"], checks["REQP-1773"]) == (71, 26, 130)
    assert checks["clock"]["constant_exclusions"] == 883
    assert result["r1_scope"]["critical_cdc"] == 0
    assert result["aws_shell_scope"]["critical_cdc"] == 26
    assert result["aws_shell_scope"]["clock"]["unconstrained_internal_endpoints"] == 883


@pytest.mark.parametrize("name,old,new", [
    ("payload.tsv", "\t0.001", "\t-0.001"),
    ("payload.tsv", "\t0.001", "\tinf"),
    ("payload.tsv", "\t0.001", "\tNaN"),
    ("payload.tsv", "\t4\t", "\t2.222\t"),
    ("payload.tsv", "reg[0]/D", "reg[1]/D"),
    ("exceptions.rpt", "max_dpo=4", "max_dpo=10"),
    ("ignored.rpt", "1316 ", "1245 "),
    ("cdc.rpt", "Max Delay Datapath Only", "False Path"),
    ("ram.tsv", "618", "617"),
    ("check.rpt", "are 0 pins", "are 883 pins"),
    ("bus_skew.rpt", "2.000", "-0.001"),
])
def test_reject_corrupt_evidence(reports, name, old, new):
    path = reports / name
    path.write_text(path.read_text().replace(old, new, 1))
    assert gate.audit(reports)["verdict"] == "FAIL"


def test_missing_checkpoint_json(tmp_path):
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, gate.__file__, tmp_path / "missing.dcp", out])
    assert run.returncode == 1
    assert json.loads((out / "verdict.json").read_text())["verdict"] == "FAIL"


def test_init_fallback_and_truth_table():
    tcl = pytest.importorskip("tkinter").Tcl()
    tcl.call("source", str(Path(gate.__file__).with_name("ram_probe.tcl")))
    for invalid in ("", "{}", "32'h0000000x", "32'h1234"):
        with pytest.raises(Exception, match="invalid LUT5"):
            tcl.call("lut5_mask", invalid)
    tcl.setvar("netlist", "LUT5 #(\n .INIT(32'hff001234)) ram_i_1 (.I0(foo));")
    assert tcl.eval("dict get [lut5_netlist $netlist] ram_i_1") == "FF001234"
    assert tcl.call("lut5_mask", "32'b" + "1"*32) == "FFFFFFFF"
    rows = ["narrow\t640\twide\t0"]
    rows.extend(f"lut\tc{i}\t00000001\ta\tb\tc\td\te" for i in range(270))
    rows.extend(f"wea\tram{i}\tc0\tc0\tc1\tc1" for i in range(640))
    rows.append("complete\t270")
    text = "\n".join(rows)
    assert gate.ram(text)["split"] == 640
    for bad in ("{}", "00000003", "80000001"):
        with pytest.raises(ValueError):
            gate.ram(text.replace("00000001", bad, 1))


def test_constraints(tmp_path, monkeypatch):
    xdc = tmp_path / "cl_timing_user.xdc"
    xdc.write_text("set_false_path -from [get_cells -filter {NAME=~ *gnuram_async_fifo.xpm_fifo_base_inst*}]")
    with pytest.raises(ValueError):
        stage.constraints(tmp_path)
    monkeypatch.setattr(stage, "TIMING_SHA", stage.hashlib.sha256(xdc.read_bytes()).hexdigest())
    stage.constraints(tmp_path)
    assert xdc.read_text().count("NAME !~") == 3
    assert "reset_path" not in xdc.read_text()
    plan = tmp_path / "floorplan.xdc"
    stage.floorplan(plan)
    for p in range(28, 32):
        assert rf"native_r1\[{p}\]\.r_fifo" in plan.read_text()


def test_tcl_exception_gate(reports):
    tkinter = pytest.importorskip("tkinter")
    tcl = tkinter.Tcl()
    source = Path(gate.__file__).with_name("signoff.tcl").read_text()
    tcl.eval(source.split("set here ", 1)[0])
    tcl.call("verify_payload_dpo", str(reports))
    with (reports / "ignored.rpt").open("a") as f:
        f.write("1245  Totally overridden path by FP 999\n")
    with pytest.raises(tkinter.TclError, match="overridden DPOs=1"):
        tcl.call("verify_payload_dpo", str(reports))


@pytest.mark.parametrize("variant", ["direct32_log8", "direct32_log8_v2"])
def test_log8_requires_own_audit_and_all_original_checks(reports, variant):
    if variant.endswith("_v2"):
        (reports/"core.txt").write_text("R1_DSPs 0\n")
        (reports/"log8_v2.tsv").write_text("pairs\t16\tvectors\t1\n")
    assert gate.audit(reports, variant)["verdict"] == "FAIL"
    (reports/"complete").write_text(variant+"\n")
    assert gate.audit(reports, variant)["verdict"] == "PASS"
    assert gate.audit(reports)["verdict"] == "FAIL"
    for name in ("cdc.rpt", "ignored.rpt", "payload.tsv", "ram.tsv", "check.rpt",
                 "reqp.txt", "bus_skew.rpt", "timing.rpt"):
        path = reports/name
        previous = path.read_bytes()
        path.unlink()
        assert gate.audit(reports, variant)["verdict"] == "FAIL"
        path.write_bytes(previous)

    if variant.endswith("_v2"):
        for name, bad in (("core.txt", "R1_DSPs 1"), ("ram.tsv", "narrow\t0\twide\t617"),
                          ("log8_v2.tsv", "pairs\t15\tvectors\t1"),
                          ("log8_v2.tsv", "pairs\t16\tvectors\t0")):
            path = reports/name
            previous = path.read_bytes()
            path.write_text(bad)
            assert gate.audit(reports, variant)["verdict"] == "FAIL"
            path.write_bytes(previous)


@pytest.mark.parametrize("pairs,vectors", [(16, 1), (15, 1), (16, 0), (16, 2)])
def test_tcl_v2_inventory(tmp_path, pairs, vectors):
    tkinter = pytest.importorskip("tkinter")
    tcl = tkinter.Tcl()
    source = Path(gate.__file__).with_name("signoff.tcl").read_text()
    tcl.eval(source.split("set here ", 1)[0])
    tcl.setvar("pairs", pairs)
    tcl.setvar("vectors", vectors)
    tcl.eval("""
        proc get_cells {quiet hierarchical option filter} {
            if {[string first "CL_DRAM_HBM_DMA_AXI_MSTR/" $filter] < 0} {error "wrong scope"}
            if {[string first "r1_log8_pair*" $filter] >= 0} {return [lrepeat $::pairs pair]}
            if {[string first "r1_log8_vector*" $filter] >= 0} {return [lrepeat $::vectors vector]}
            error "unexpected reference"
        }
    """)
    if (pairs, vectors) == (16, 1):
        tcl.call("log8_v2_inventory", str(tmp_path))
    else:
        with pytest.raises(tkinter.TclError, match="expected 16 K2"):
            tcl.call("log8_v2_inventory", str(tmp_path))
    assert (tmp_path / "log8_v2.tsv").read_text() == f"pairs\t{pairs}\tvectors\t{vectors}\n"


def test_scoped_vivado_details(reports):
    # Sanitized 2025.2 rows, with mixed ownership and a nonzero constant_clock.
    with (reports / "cdc.rpt").open("a") as f:
        f.write("""CDC-11  Critical  3  Fan-out from launch flop to destination clock
  1  CDC-11  Critical  Fan-out  4  False Path  WRAPPER/CL/CDC_ASYNC_RST_N_HBM/arststages_ff_reg[3]/C  WRAPPER/CL/CL_HBM/HBM_PRESENT_EQ_1.sync_hbm_peer/arststages_ff_reg[0]/PRE
  2  CDC-11  Critical  Fan-out  4  False Path  WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR/source/C  <hidden>/D
  3  CDC-11  Critical  Fan-out  4  False Path  WRAPPER/CL/SH_DDR/calDone_gated_reg/C  WRAPPER/CL/SH_DDR/DDR_READY_SYNC/syncstages_ff_reg[0]/D
""")
    path = reports / "check.rpt"
    headings = ["1. checking no_clock (1)", "2. checking constant_clock (1)",
                "4. checking unconstrained_internal_endpoints (3)"]
    path.write_text("\n".join(headings + [headings[0], """
 There is 1 register/latch pin with no clock driven by root clock pin: WRAPPER/RL/HOST_PCIE4C/inst/bufg_gt_sysclk/O (HIGH)
<hidden>/<hidden>
""", headings[1], "WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR/reg/C", headings[2], """
 There are 3 pins that are not constrained for maximum delay due to constant clock. (MEDIUM)
WRAPPER/CL/CL_VIO/CL_VIO_ILA/inst/ADDRARDADDR[0]
WRAPPER/CL/CL_HBM/HBM_PRESENT_EQ_1.HBM_WRAPPER_I/reg/D
WRAPPER/CL/CL_HBM/HBM_PRESENT_EQ_1.native_r1[3].ar_fifo/reg/D
"""]))
    result = gate.audit(reports)
    assert result["verdict"] == "FAIL"
    assert result["errors"] == ["critical_cdc", "clock"]
    assert result["checks"]["critical_cdc"] == 3
    assert result["r1_scope"] == {"critical_cdc": 2, "clock": {
        "no_clock": 0, "constant_clock": 1, "unconstrained_internal_endpoints": 1}}
    assert result["aws_shell_scope"] == {"critical_cdc": 1, "clock": {
        "no_clock": 1, "constant_clock": 0, "unconstrained_internal_endpoints": 2}}
    assert result["fully_hidden_in_shell"]["clock"]["no_clock"] == 1
    path.write_text(path.read_text().replace("<hidden>/<hidden>", ""))
    result = gate.audit(reports)
    assert "r1_scope" not in result and result["checks"]["clock"]["no_clock"] == 1
    assert "scope: incomplete no_clock pin details" in result["errors"]


def test_negative_setup_coverage():
    tcl = pytest.importorskip("tkinter").Tcl()
    source = Path(gate.__file__).with_name("audit.tcl").read_text()
    start = source.index("foreach {domain clock}")
    end = source.index("if {[lindex $argv 3]", start)
    tcl.eval("""
        set coreclock core
        set main main
        set hbm hbm
        set out reports
        array set failures {core 4001 main 5 hbm 0}
        proc get_timing_paths {args} {
            array set opt $args
            return [lrepeat [expr {min($opt(-max_paths), $::failures($opt(-to)))}] path]
        }
        proc report_timing {args} {
            array set opt $args
            if {$opt(-nworst) != 1 || $opt(-delay_type) ne "max"} {error "wrong report"}
            if {[info exists opt(-slack_lesser_than)]} {
                if {$opt(-slack_lesser_than) != 0} {error "wrong threshold"}
            } elseif {$opt(-from) ne $opt(-to)} {error "wrong clock"}
            set ::limits($opt(-file)) $opt(-max_paths)
        }
    """)
    tcl.eval(source[start:end])
    for clock, limit in (("core", 8000), ("main", 2000), ("hbm", 2000)):
        assert int(tcl.getvar(f"limits(reports/{clock}_setup.rpt)")) == 128
        assert int(tcl.getvar(f"limits(reports/{clock}_neg_setup.rpt)")) == limit
