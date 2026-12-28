"""No account access. Validate the R1 build boundary and the EC2 shutdown contract."""

import tarfile

import pytest

from hardware.r1_f2.campaign import bundle
from hardware.r1_f2.overlay import TOP, prepare
from scripts.aws_fpga_f2_runner import build_deadman_userdata


def test_shutdown_script():
    raw = build_deadman_userdata(130)
    assert raw.startswith("#!/usr/bin/env bash\n")
    assert "shutdown -h +130 " in raw


def test_build_archive(tmp_path):
    with tarfile.open(bundle(tmp_path)) as tar:
        entries = set(tar.getnames())
        lines = tar.extractfile("sources.txt").read().decode().splitlines()
    assert {"-DR1_SHARED", "-DR1_PAGED", "-DR1_PARALLEL", "-DR1_BANKS=2"} <= set(lines)
    assert all(x in entries for x in lines if not x.startswith("-D"))
    assert "hardware/r1_f2/smoke.sv" in lines
    assert len([x for x in entries if x.endswith(".hex")]) == 4
    assert all(
        x.endswith((".tcl", ".sh", ".sv", ".v", ".hex", ".txt")) for x in entries
    )
    assert not any("champion" in x or "aws_f2_v2" in x for x in entries)


def test_hdk_drift(tmp_path):
    sample = tmp_path / "cl/examples/cl_mem_perf" / TOP
    sample.parent.mkdir(parents=True)
    sample.write_text("module different; endmodule")
    with pytest.raises(ValueError, match="revision"):
        prepare(tmp_path)
    assert not (tmp_path / "cl/examples/cl_r1_64").exists()
    assert sample.read_text() == "module different; endmodule"


def test_hdk_existing_work(tmp_path):
    prior = tmp_path / "cl/examples/cl_r1_64"
    prior.mkdir(parents=True)
    with pytest.raises(FileExistsError):
        prepare(tmp_path)


def test_routed_internal_timing():
    from hardware.r1_f2.evidence import report

    result = report()
    assert result["setup_ns"] == 0.582 and result["hold_ns"] == 0.019
    assert result["fully routed nets"] == 142724
    assert result["no_input_delay"] == 1847 and result["no_output_delay"] == 701
    assert result["drc"] == [("RTSTAT-10", "Warning")]


@pytest.mark.parametrize(
    "file,old,new",
    [
        ("route.rpt", "142724", "142723"),
        ("timing.rpt", "0.582", "-0.582"),
        ("drc.rpt", "Warning", "Error"),
        ("sources.txt", "R1_BANKS=2", "R1_BANKS=4"),
        ("bank.sv.snapshot", "module r1_parallel", "module invalid"),
        ("smoke.sv.snapshot", "module r1_f2_smoke", "module invalid"),
        ("r1_exec.sv.snapshot", "module r1_exec", "module invalid"),
        ("qwen_fixed_qf_pe.v.snapshot", "module qf_mshift", "module invalid"),
        ("qwen_stream_bank.sv.snapshot", "module bank", "module invalid"),
        ("qwen_hbm_hbm_bank.sv.snapshot", "module hbm_bank", "module invalid"),
    ],
)
def test_reject_damaged_evidence(tmp_path, file, old, new):
    from shutil import copytree

    from hardware.r1_f2.evidence import ARCHIVE, report

    target = copytree(ARCHIVE, tmp_path / "evidence")
    changed = target / file
    changed.write_text(changed.read_text().replace(old, new, 1))
    with pytest.raises(ValueError):
        report(target)


@pytest.mark.parametrize("simulator", ["vivado", "xsim", "vcs", "questa"])
def test_simulation_sources(simulator):
    from pathlib import Path

    from hardware.r1_f2.overlay import simulation_list

    root = "${CL_ROOT}" if simulator == "vivado" else "${CL_DIR}"
    old = root + "/../cl_dram_hbm_dma/design/cl_dram_dma_axi_mstr.sv"
    banks = [Path("hardware") / x / "bank.sv" for x in ("qwen_stream", "r1_parallel")]
    result = simulation_list(old, simulator, ["R1_BANKS=2"], banks)
    assert "R1_BANKS=2" in result and old not in result
    assert root + "/design/r1/r1_qwen_stream_bank.sv" in result
    assert root + "/design/r1/r1_r1_parallel_bank.sv" in result
    with pytest.raises(ValueError):
        simulation_list(old + old, simulator, [], banks)


def test_serialized_replay():
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "docs/research/r1_atg_replay.txt"
    lines = path.read_text().splitlines()
    assert lines[:4] == [
        "cycle 0 HBM 0 constants 0 stores 0",
        "PASS rom-error rejected at 11",
        "cycle 0 HBM 0 constants 0 stores 0",
        "PASS weight-error rejected at 142899",
    ]
    assert lines[-1] == (
        "PASS cycles 289941078 tokens 692 151649 HBM_lines 84513584 "
        "constant_lines 237651 KV_stores 3584"
    )
    previous = (0, 0, 0)
    samples = lines[4:-1]
    assert len(samples) == 29
    for i, line in enumerate(samples):
        assert line.split()[::2] == ["cycle", "HBM", "constants", "stores"]
        cycles, *traffic = map(int, line.split()[1::2])
        assert cycles == i * 10_000_000
        assert all(a <= b <= c for a, b, c in zip(
            previous, traffic, (169027168 // 2, 237651, 3584), strict=True
        ))
        previous = tuple(traffic)
