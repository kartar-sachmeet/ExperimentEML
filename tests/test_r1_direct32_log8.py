"""Log8 HBM image, live PE/AXI and replay evidence regressions."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import pytest

from hardware.r1_cloud import direct32_signoff
from hardware.r1_f2 import overlay
from hardware.r1_f2.log8 import pack32_log8, verify

ROOT = Path(__file__).resolve().parents[1]
LOG8 = ROOT / "hardware/r1_f2/log8"
EVIDENCE = ROOT / "docs/research/R1_DIRECT32_LOG8.json"


@pytest.mark.parametrize("depth", [1536, 8960])
def test_port_bytes(depth):
    codes = np.random.default_rng(depth).integers(256, size=(32, depth), dtype=np.uint8)
    peaks = np.arange(-16, 16, dtype=np.int32) * 262144
    a, b = pack32_log8.group(codes, peaks)
    assert len(a) == len(b) == 64 + depth*16
    assert a[:32]+b[:32]+a[32:64]+b[32:64] == peaks.astype("<i4").tobytes()
    assert a[64:] == codes[:, ::2].T.tobytes()
    assert b[64:] == codes[:, 1::2].T.tobytes()
    with pytest.raises(ValueError):
        pack32_log8.group(codes[:, :-1], peaks)


def test_variant(tmp_path):
    for guarded, wide in ((True, False), (False, True)):
        with pytest.raises(ValueError, match="guarded"):
            overlay.prepare(tmp_path, native=True, direct=True, guarded=guarded, wide=wide, log8=True)
    env = dict(os.environ, R1_SHARED="1", R1_BANKS="16", R1_PAGED="1",
               R1_BUFFERED="0", R1_SHORT="1", R1_VECTOR="1")
    for active in ("0", "1"):
        flags = subprocess.check_output(["hardware/r1_system/build.sh", tmp_path, "f2-list"],
                                        env=dict(env, R1_LOG8=active), text=True).splitlines()
        assert "-DR1_DIRECT32" in flags
        for flag in ("-DR1_LOG8", "hardware/r1_local/pe.sv", "hardware/r1_f2/log8/core.sv"):
            assert (flag in flags) == (active == "1")
    assert direct32_signoff.audit(tmp_path, "direct32_log8")["verdict"] == "FAIL"


@pytest.mark.skipif(not shutil.which("iverilog") or not shutil.which("vvp"), reason="needs Icarus")
def test_byte_pairs(tmp_path):
    subprocess.run(["iverilog", "-g2012", "-s", "test_log8", "-o", tmp_path/"test",
                    "hardware/qwen_fixed/qf_pe.v", "hardware/r1_local/pe.sv",
                    LOG8/"core.sv", LOG8/"test_core.sv"], check=True)
    (tmp_path / "hardware").symlink_to(ROOT / "hardware")
    output = subprocess.check_output(["vvp", "test"], cwd=tmp_path, text=True)
    assert "PASS Log8 pairs" in output
    operands = np.arange(256, dtype=np.uint8)
    expected = np.empty((256, 256), dtype=np.int32)
    verify.kernel()(operands.ctypes.data, operands.ctypes.data, expected.ctypes.data, 256, 256, 1, 1)
    np.testing.assert_array_equal(np.fromfile(tmp_path/"pairs.bin", "<i4"), expected.ravel())


@pytest.mark.skipif(not shutil.which("verilator"), reason="needs Verilator")
@pytest.mark.parametrize("v2", ["0", "1"])
def test_full_projections(tmp_path, v2):
    # Unity combined scale leaves the exact dot shifted by 18 bits at the sink.
    ports = tmp_path/"ports"
    ports.mkdir()
    paths = [ports/f"port{i:02}.bin" for i in range(32)]
    rng = np.random.default_rng(42)
    for base, rows, depth in verify.SHAPES:
        for r in range(0, rows, 32):
            codes = rng.integers(256, size=(32, depth), dtype=np.uint8)
            codes[:4] = np.array([0, 128, 1, 129], np.uint8)[:, None]
            data = pack32_log8.group(codes, np.full(32, -20000))
            for i, chunk in enumerate(data):
                path = paths[r//32 % 16 * 2 + i]
                with path.open("r+b" if path.exists() else "wb") as f:
                    f.seek(base//8 + r//512 * 2*(64+28*depth))
                    f.write(chunk)
    subprocess.run(["bash", LOG8/"projections.sh", tmp_path, ports], check=True,
                   env=dict(os.environ, R1_LOG8_V2=v2))
    verify.verify(ports, tmp_path/"log8.bin")


@pytest.mark.skipif(not os.environ.get("R1_TEST_HDK"), reason="requires pinned HDK")
@pytest.mark.parametrize("variant", ["direct32_log8", "direct32_log8_v2"])
def test_overlay(tmp_path, monkeypatch, variant):
    v2 = variant.endswith("_v2")
    monkeypatch.setenv("R1_LOG8_V2", "1")
    source = Path(os.environ["R1_TEST_HDK"]).resolve()
    hdk = tmp_path/"hdk"
    examples = hdk/"cl/examples"
    examples.mkdir(parents=True)
    (hdk/"common").symlink_to(source/"common")
    (examples/"cl_dram_hbm_dma").symlink_to(source/"cl/examples/cl_dram_hbm_dma")
    shutil.copytree(source/"cl/examples/cl_mem_perf", examples/"cl_mem_perf", symlinks=True)
    subprocess.run([sys.executable, "-m", "hardware.r1_cloud.prepare", hdk, variant], check=True)
    build = hdk/"cl/r1stage/cl_mem_perf"
    synth = (build/"build/scripts/synth_cl_mem_perf.tcl").read_text()
    for flag in ("R1_BANKS=16", "R1_VECTOR", "R1_LOG8", "R1_DIRECT32", "R1_GUARDED", "R1_HBM32"):
        assert flag in synth
    rtl = build/"design/r1"
    assert "r1_scratch_candidate #(.LATENCY(SCRATCH_LATENCY)) scratch" in (rtl/"r1_r1_exec_r1_exec.sv").read_text()
    assert "4c384431" in (rtl/"r1_r1_f2_crossing.sv").read_text()
    crossing = (rtl/"r1_r1_f2_crossing.sv").read_text()
    top = (build/"design/cl_mem_perf.sv").read_text()
    hbm = (build/"design/cl_mem_hbm_axi4.sv").read_text()
    guard = (rtl/"r1_reset_candidate_guard.sv").read_text()
    assert ".hbm_ready(r1_ready_ref)" in top and ".slow(gen_clk_hbm_ref)" in top
    assert "supervisor(clk_hbm_ref,clk,o_hbm_ready,cold,r1_ready_ref)" in hbm
    assert "hbm_cross" not in crossing and "sync_reset" not in crossing
    assert ".aresetn(!stop_ref)" in crossing and "assign hbm_sync = hbm_ready;" in crossing
    assert guard.count(".src_in(ready)") == 1 and ".src_arst(request)" not in guard
    for root in ("core_reset", "!rst_n", "!hbm_axi_rst_n"):
        for clock in ("clk", "clk_hbm_ref", "clk_hbm_axi"):
            assert hbm.count(f".src_arst({root}),.dest_clk({clock})") == 1
    assert (rtl/"r1_log8_core.sv").is_file()
    for flag in ("R1_LOG8_V2", "R1_LOG8_K2", "R1_WIDE_SCRATCH", "R1_SCRATCH_L2"):
        assert (flag in synth) == v2
    assert (rtl/"r1_log8_vector.sv").is_file() == v2
    if shutil.which("verilator"):
        for name, expected in (("overlay", "R1 CONTROL PASS"), ("native", "PASS mux quarantine")):
            output = subprocess.check_output(["bash", f"hardware/r1_f2/check_{name}.sh",
                                              hdk, tmp_path/name], text=True)
            assert expected in output


def test_evidence():
    report = json.loads(EVIDENCE.read_text())
    assert report["image"]["signature"] == "4c384431"
    assert report["image"]["checkpoint"] == pack32_log8.CHECKPOINT
    assert len(report["image"]["ports"]) == 32
    assert report["pairs"]["count"] == 256**2
    assert report["projection_comparisons"] == 2*sum(r for _, r, _ in verify.SHAPES)
    # Q/K/V/O, gate/up/down, then the vocabulary head.
    shapes = [(1536, 1536), (256, 1536), (256, 1536), (1536, 1536),
              (8960, 1536), (8960, 1536), (1536, 8960)]*28 + [(151936, 1536)]
    assert len(shapes) == report["matrices"]
    assert sum(r*d for r, d in shapes) == report["weights"]
    assert sum(r for r, _ in shapes) == report["rows"]
    for variant, bits in (("direct32", 14), ("direct32_log8", 8)):
        data = report[variant]
        payload = report["weights"]*bits//8 + report["rows"]*4
        assert data["payload_bytes"] == payload
        assert data["weight_beats"] == 2*payload//32
        assert len(data["projections"]) == 6
        for i, job in enumerate(data["projections"]):
            _, rows, depth = verify.SHAPES[i//2]
            assert (job["rows"], job["depth"], job["stalls"]) == (rows, depth, i%2)
            assert job["beats"] == rows*(4+depth*bits//8)//32
            assert job["clocks"] > 0 and 0 < job["peak"] <= 32
        area = data["bank"]
        for prefix in ("LUT", "FD", "DSP"):
            assert area[prefix] == sum(n for k, n in area["primitives"].items() if k.startswith(prefix))
        assert area["DSP"] == 0
    data = report["direct32_log8"]
    expected = [0]*32
    for rows, depth in shapes:
        for r in range(0, rows, 32):
            for p in (0, 1):
                expected[(r//32%16)*2+p] += 2*(2+depth//2)
    for mode in ("system", "atg"):
        assert data[mode]["port_beats"] == expected
        assert data[mode]["weight_beats"] == sum(expected) == data["weight_beats"]
    steps = data["system"]["steps"]
    assert [step["token"] for step in steps] == data["atg"]["tokens"] == [692, 151649]
    assert all(len(step["layers"]) == 28 and len(step["logits"]) == 64 for step in steps)
