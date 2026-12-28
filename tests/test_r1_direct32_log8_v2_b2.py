"""B=2 weight sharing: bank, KV write mux, registration, host and local evidence."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from hardware.r1_cloud import direct32_signoff as gate
from tests.test_r1_direct32_signoff import reports  # noqa: F401 (pytest fixture)
from tests.test_r1_stripe import compile_host, log8_files  # noqa: F401 (pytest fixture)

ROOT = Path(__file__).resolve().parents[1]
RTL = ROOT / "hardware/r1_f2/log8"
REPORT = ROOT / "docs/research/R1_DIRECT32_LOG8_V2_B2.json"
COUNTS = [3107636] * 16 + [2935156] * 8 + [2933616] * 8


@pytest.mark.skipif(not shutil.which("verilator"), reason="needs Verilator")
def test_batch_shares_weight_traffic(tmp_path):
    subprocess.run(["bash", RTL / "batch.sh", tmp_path], check=True, env=dict(os.environ, R1_BATCHES="1 2"))
    one = (tmp_path / "b1.txt").read_text().splitlines()
    two = (tmp_path / "b2.txt").read_text().splitlines()
    # Same clocks, beats and issues; twice the dot products.
    assert len(two) == 4 and two == [r.replace("batch 1", "batch 2").replace("dots 32", "dots 64") for r in one]
    assert (tmp_path / "b2.reject.txt").read_text() == "batch 2 context 1 short preload rejected\n"


@pytest.mark.skipif(not shutil.which("iverilog") or not shutil.which("vvp"), reason="needs Icarus")
def test_write_mux(tmp_path):
    subprocess.run(["iverilog", "-g2012", "-DR1_BATCH2", "-s", "test_write_mux", "-o", tmp_path / "mux",
                    ROOT / "hardware/r1_f2/smoke.sv", RTL / "test_write_mux.sv"], check=True)
    assert "PASS write mux pages 12" in subprocess.check_output(["vvp", "-n", tmp_path / "mux"], text=True)


def test_build_selection(tmp_path):
    env = dict(os.environ, R1_BANKS="16", R1_PAGED="1", R1_SHARED="1", R1_SHORT="1",
               R1_VECTOR="1", R1_BUFFERED="0", R1_LOG8="1")
    env.pop("R1_BATCH", None)

    def files(**extra):
        result = subprocess.run(["hardware/r1_system/build.sh", tmp_path, "f2-list"],
                                env=dict(env, **extra), capture_output=True, text=True)
        return result

    b1 = files(R1_LOG8_V2="1")
    assert files(R1_LOG8_V2="1", R1_BATCH="1").stdout == b1.stdout
    b2 = files(R1_LOG8_V2="1", R1_BATCH="2")
    b2.check_returncode()
    extra = ["-DR1_BATCH2", "-DR1_LOG8_BATCH", "hardware/r1_system/dual.sv"]
    assert [f for f in b2.stdout.splitlines() if f not in b1.stdout.splitlines()] == extra
    assert not set(extra) & set(b1.stdout.splitlines())
    bad = files(R1_LOG8_V2="0", R1_BATCH="2")
    assert bad.returncode == 2 and "requires Log8 v2" in bad.stderr
    assert files(R1_LOG8_V2="1", R1_BATCH="4").returncode == 2


def test_variant_registration():
    from hardware.r1_f2 import overlay

    for bad in ({"batch": 4, "log8": True, "log8_v2": True}, {"batch": 2, "log8": True}):
        with pytest.raises(ValueError):
            overlay.prepare(Path("/nonexistent"), **bad)
    help_text = subprocess.run([sys.executable, "-m", "hardware.r1_cloud.prepare", "-h"],
                               capture_output=True, text=True, cwd=ROOT).stdout
    assert "direct32_log8_v2_b2" in help_text and "direct32_log8_v2," in help_text
    for path, text in (("hardware/r1_f2/atg.sv", "32'h4c384433"),
                       ("hardware/r1_f2/reset_candidate/control.svh", "32'h4c384433"),
                       ("hardware/r1_f2/test_r1_control.sv", "32'h4c384433"),
                       ("hardware/r1_f2/host.c", "0x4c384433")):
        source = (ROOT / path).read_text()
        assert source.count(text) == 1
        # B=1 Log8 v2 keeps its own signature.
        assert "4c384432" in source


def test_signoff_variant(tmp_path):
    assert gate.ram("contexts\t2\tnarrow\t0\twide\t618\t618\n") == {"wide": [618, 618]}
    assert gate.ram("contexts\t2\tnarrow\t0\tultra\t78\t78\n") == {"ultra": [78, 78]}
    assert gate.ram("narrow\t0\twide\t618\n") == {"wide": 618}
    for bad in ("contexts\t2\tnarrow\t0\twide\t618\t617", "contexts\t2\tnarrow\t1\twide\t618\t618",
                "contexts\t2\tnarrow\t0\tultra\t78\t77"):
        with pytest.raises(ValueError, match="scratch mapping"):
            gate.ram(bad)


@pytest.mark.parametrize("pairs,vectors,ok", [(32, 2, True), (16, 1, False), (32, 1, False)])
def test_tcl_b2_inventory(tmp_path, pairs, vectors, ok):
    tkinter = pytest.importorskip("tkinter")
    tcl = tkinter.Tcl()
    source = Path(gate.__file__).with_name("signoff.tcl").read_text()
    tcl.eval(source.split("set here ", 1)[0])
    tcl.setvar("pairs", pairs)
    tcl.setvar("vectors", vectors)
    tcl.eval("""
        proc get_cells {quiet hierarchical option filter} {
            if {[string first "r1_log8_pair*" $filter] >= 0} {return [lrepeat $::pairs pair]}
            if {[string first "r1_log8_vector*" $filter] >= 0} {return [lrepeat $::vectors vector]}
            error "unexpected reference"
        }
    """)
    if ok:
        tcl.call("log8_v2_inventory", str(tmp_path), 32, 2)
    else:
        with pytest.raises(tkinter.TclError, match="expected 32 K2"):
            tcl.call("log8_v2_inventory", str(tmp_path), 32, 2)


def test_signoff_audit_b2(reports):  # noqa: F811
    variant = "direct32_log8_v2_b2"
    (reports / "core.txt").write_text("R1_DSPs 0\n")
    (reports / "log8_v2.tsv").write_text("pairs\t32\tvectors\t2\n")
    (reports / "ram.tsv").write_text("contexts\t2\tnarrow\t0\twide\t618\t618\n")
    (reports / "complete").write_text(variant + "\n")
    assert gate.audit(reports, variant)["verdict"] == "PASS"
    # The B=1 v2 gate rejects B=2 evidence, and the reverse.
    (reports / "complete").write_text("direct32_log8_v2\n")
    assert gate.audit(reports, "direct32_log8_v2")["verdict"] == "FAIL"
    (reports / "complete").write_text(variant + "\n")
    for name, bad in (("log8_v2.tsv", "pairs\t16\tvectors\t1"), ("log8_v2.tsv", "pairs\t32\tvectors\t1"),
                      ("ram.tsv", "narrow\t0\twide\t618"), ("core.txt", "R1_DSPs 2")):
        path = reports / name
        previous = path.read_bytes()
        path.write_text(bad + "\n")
        assert gate.audit(reports, variant)["verdict"] == "FAIL"
        path.write_bytes(previous)


@pytest.fixture(scope="module")
def b2_host(tmp_path_factory):
    flags = ["-DR1_HBM32", "-DR1_DIRECT32", "-DR1_LOG8", "-DR1_LOG8_V2", "-DR1_BATCH2"]
    return {image: compile_host(tmp_path_factory, [*flags, f"-DIMAGE={image}"])
            for image in ("0x4c384433", "0x4c384432")}


def test_host(b2_host, log8_files, tmp_path):  # noqa: F811
    files, spans = log8_files
    output = subprocess.check_output([b2_host["0x4c384433"], "", *files], cwd=tmp_path, text=True)
    actual = [tuple(map(int, line.split()[1:])) for line in output.splitlines() if line.startswith("span ")]
    assert sorted(actual) == spans
    assert "R1 status 0x2f tokens 692 151649 weight_beats 96672352 cycles 123" in output
    assert "R1 context 1 tokens 92 609" in output and "R1 PASS" in output


@pytest.mark.parametrize("image,fault,message", [
    ("0x4c384432", "", "wrong Log8 v2 B=2 image"),
    ("0x4c384433", "changed", "signature changed"),
    ("0x4c384433", "peer", "context 1 self-test"),
    ("0x4c384433", "beats", "weight traffic"),
    ("0x4c384433", "token", "self-test"),
])
def test_host_guards(b2_host, log8_files, tmp_path, image, fault, message):  # noqa: F811
    files, _ = log8_files
    result = subprocess.run([b2_host[image], fault, *files], cwd=tmp_path, text=True, capture_output=True)
    assert result.returncode == 1 and message in result.stderr
    assert "R1 PASS" not in result.stdout


@pytest.mark.skipif(not os.environ.get("R1_TEST_HDK"), reason="requires pinned HDK")
def test_overlay(tmp_path, monkeypatch):
    monkeypatch.setenv("R1_LOG8_V2", "1")
    source = Path(os.environ["R1_TEST_HDK"]).resolve()
    hdk = tmp_path / "hdk"
    examples = hdk / "cl/examples"
    examples.mkdir(parents=True)
    (hdk / "common").symlink_to(source / "common")
    (examples / "cl_dram_hbm_dma").symlink_to(source / "cl/examples/cl_dram_hbm_dma")
    shutil.copytree(source / "cl/examples/cl_mem_perf", examples / "cl_mem_perf", symlinks=True)
    subprocess.run([sys.executable, "-m", "hardware.r1_cloud.prepare", hdk, "direct32_log8_v2_b2"], check=True)
    build = hdk / "cl/r1stage/cl_mem_perf"
    synth = (build / "build/scripts/synth_cl_mem_perf.tcl").read_text()
    for flag in ("R1_LOG8_V2", "R1_LOG8_K2", "R1_SCRATCH_L2", "R1_BATCH2", "R1_LOG8_BATCH"):
        assert flag in synth
    rtl = build / "design/r1"
    assert (rtl / "r1_r1_system_dual.sv").is_file()
    assert "4c384433" in (rtl / "r1_r1_f2_crossing.sv").read_text()
    if shutil.which("verilator"):
        output = subprocess.check_output(["bash", "hardware/r1_f2/check_overlay.sh", hdk, tmp_path / "overlay"],
                                         text=True)
        assert "R1 CONTROL PASS" in output


def test_evidence():
    report = json.loads(REPORT.read_text())
    assert report["variant"] == "direct32_log8_v2_b2" and report["signature"] == "4c384433"
    assert "No routed Vivado" in report["scope"]
    reg = report["b1_regression"]
    assert reg["matches_combo1"] and reg["system_cycles"] == 13465465 and reg["atg_cycles"] == 15322210
    refs = report["references"]
    for name, decisions in (("dual2", 2), ("dual8", 8)):
        run = report[name]
        # One weight stream drives both contexts.
        assert run["weight_beats"] == decisions // 2 * sum(COUNTS) and run["weight_reuse"] == 2.0
        assert sum(run["port_beats"]) == run["weight_beats"]
        assert sum(run["concurrency"].values()) == run["cycles"]
        tokens = [c["tokens"] for c in run["contexts"]]
        assert tokens == [r["tokens"][:decisions] for r in refs]
        assert tokens[0][:2] == [692, 151649] and tokens[1][:2] == [92, 609]
        for ctx in run["contexts"]:
            assert ctx["differing_bits"] == 0 and len(ctx["steps"]) == decisions
            assert ctx["start_bank"] == run["bank_starts"] + ctx["bank_wait"]
        assert run["contexts"][0]["trace_sha256"] != run["contexts"][1]["trace_sha256"]
    d8 = report["dual8"]
    assert d8["weight_beats"] == refs[0]["weight_beats"] == refs[1]["weight_beats"]
    assert all(s > 1 for s in d8["speedup_per_decision"])
    atg = report["atg"]
    assert atg["tokens"] == [[692, 151649], [92, 609]] and atg["weight_beats"] == sum(COUNTS)
    assert atg["kv_stores"] == 2 * 3584
    b2 = report["mappings"]["b2"]
    assert b2["DSP"] == 0 and report["mappings"]["k2"]["DSP"] == 0
    assert 16 * b2["LUT"] < 1303680
    rows = [r for r in report["batches"] if r["batch"] == 2]
    assert len(rows) == 4 and all(r["dots"] == 64 for r in rows)
