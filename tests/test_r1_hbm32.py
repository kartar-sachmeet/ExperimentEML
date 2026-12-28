"""The standalone RTL needs Verilator. Overlay integration also needs a local HDK."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from hardware.r1_f2.native import connect

ROOT = Path(__file__).resolve().parents[1]


def test_reject_unpinned_hbm_wrapper(tmp_path):
    design = tmp_path / "design"
    design.mkdir()
    path = design / "cl_mem_hbm_axi4.sv"
    path.write_text("not the HDK")
    with pytest.raises(ValueError, match="revision"):
        connect(tmp_path)
    assert path.read_text() == "not the HDK"


def command(*args):
    return subprocess.run(args, cwd=ROOT, text=True, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout


@pytest.mark.skipif(not shutil.which("verilator"), reason="Verilator required")
def test_all_ports(tmp_path):
    output = command("bash", "hardware/r1_f2/check_hbm32.sh", tmp_path)
    assert "PASS windows=8256 readers=4 peak_in_flight=32 faults=6" in output


@pytest.mark.parametrize("variant", ["hbm32", "direct32", "guarded"])
def test_native_overlay(tmp_path, variant):
    if not os.getenv("R1_TEST_HDK") or not shutil.which("verilator"):
        pytest.skip("set R1_TEST_HDK to pinned HDK and install Verilator")
    source = Path(os.environ["R1_TEST_HDK"]).resolve()
    hdk = tmp_path / "hdk"
    examples = hdk / "cl/examples"
    examples.mkdir(parents=True)
    (hdk / "common").symlink_to(source / "common", target_is_directory=True)
    (examples / "cl_dram_hbm_dma").symlink_to(
        source / "cl/examples/cl_dram_hbm_dma", target_is_directory=True)
    shutil.copytree(source / "cl/examples/cl_mem_perf", examples / "cl_mem_perf", symlinks=True)
    flags = ["direct32", "--guarded", "--wide-scratch"] if variant == "guarded" else [variant]
    out = command(sys.executable, "-m", "hardware.r1_cloud.prepare", hdk, *flags)
    assert "HBM clock recipe H0" in out
    build = hdk / "cl/r1stage/cl_mem_perf"
    synth = (build / "build/scripts/synth_cl_mem_perf.tcl").read_text()
    assert "R1_HBM32" in synth and "R1_SHORT" in synth and "R1_BUFFERED" not in synth
    direct = variant != "hbm32"
    assert ("R1_DIRECT32" in synth) == direct
    assert f"R1_BANKS={16 if direct else 2}" in synth
    assert ".slow(gen_clk_hbm_ref)" in (build / "design/cl_mem_perf.sv").read_text()
    assert ".RELATED_CLOCKS(0)" in (build / "design/r1/r1_r1_f2_crossing.sv").read_text()
    control = command("bash", "hardware/r1_f2/check_overlay.sh", hdk, tmp_path / "control")
    assert f"R1 OCL accepted writes=1 reads={4 if direct else 3}" in control and "R1 CONTROL PASS" in control
    result = command("bash", "hardware/r1_f2/check_native.sh", hdk, tmp_path / "native")
    if variant == "guarded":
        assert "PASS mux quarantine" in result
        assert "R1_GUARDED" in synth
        assert "r1_scratch_candidate #(.LATENCY(SCRATCH_LATENCY)) scratch" in (build / "design/r1/r1_r1_exec_r1_exec.sv").read_text()
    assert "PASS mux=15 ports=32 bursts=256 beats=4096" in result


def test_replay_port_accounting():
    lines = (ROOT / "docs/research/r1_hbm32/atg.txt").read_text().splitlines()
    ports = [line.split() for line in lines if line.startswith("port ")]
    assert [int(row[1]) for row in ports] == list(range(32))
    counts = [int(row[3]) for row in ports]
    first_bank = ([5288326] * 4 + [5275872] * 4) * 2
    assert counts == first_bank + first_bank[::-1]
    assert sum(counts) == 169027168
    assert lines[-2] == f"weight_peak 4 parallel_clocks 46722304 accepted {sum(counts)}"
    assert lines[-1] == ("PASS cycles 104835546 tokens 692 151649 HBM_lines 0 "
                         "constant_lines 237651 KV_stores 3584")


@pytest.mark.skipif(not shutil.which("verilator"), reason="Verilator required")
def test_direct_readers(tmp_path):
    output = command("bash", "hardware/r1_f2/check_direct32.sh", tmp_path)
    assert "32/clock" in output and "PASS faults=11" in output
    assert "PASS independent stalls" in output
