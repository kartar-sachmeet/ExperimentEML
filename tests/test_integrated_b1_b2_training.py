"""Exercise the wired trainer and compare its durable HBM image at every step."""
import json
import os
from pathlib import Path
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]
HW = ROOT / "hardware/eml_training/integrated_b1_b2"


@pytest.fixture(scope="module")
def training():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([ROOT / ".venv/bin/python", HW / "verify.py"], cwd=ROOT, env=env, check=True)
    for stage in ("sim", "bench"):
        subprocess.run(["bash", HW / "build.sh", stage], cwd=ROOT, check=True)
    subprocess.run([HW / "bench"], cwd=HW, check=True)
    return (json.loads((HW / "cycles.json").read_text()),
            json.loads((HW / "reference.json").read_text()))


def test_checkpoint_adjoint_and_optimizer_hbm_words(training):
    cycles, reference = training
    assert (reference["contexts"], reference["gates_per_tile"], len(cycles)) == (24, 32, 16)
    for step, row in enumerate(cycles, start=1):
        assert row["step"] == step
        assert row["word_mismatches"] == 0
        assert (row["read_beats"], row["write_beats"]) == (134, 76)


def test_axi_reordering_backpressure_and_cycle_accounting(training):
    for row in training[0]:
        assert row["protocol_violations"] == row["boundary_crossings"] == 0
        assert min(row[k] for k in ("w_before_aw", "out_of_order_completions", "interleaved_beats")) > 0
        parts = [row[k] for k in ("compute_cycles", "adamw_cycles", "hbm_stall_cycles")]
        assert min(parts) > 0 and sum(parts) == row["cycles"]


def test_float64_training(training):
    ref = training[1]
    assert ref["max_forward_relative_error"] < 5e-5
    assert ref["max_gradient_relative_error"] < 5e-5
    loss = [step["loss"] for step in training[0]]
    assert loss == pytest.approx(ref["loss"], rel=1e-14)
    assert all(b < a for a, b in zip(loss, loss[1:]))
    assert abs(loss[-1] / ref["torch_loss"][-1] - 1) < 0.02
    assert ref["loss_drop"] > 5
    assert ref["final_loss_relative_difference"] < 0.02


def test_xcup_mapping():
    stats = json.loads((HW / "xcup.json").read_text())["design"]["num_cells_by_type"]
    assert stats.get("DSP48E2", 0) == stats.get("$mul", 0) == 0
    assert stats["URAM288"] >= 9
    assert stats["RAMB18E2"] > 0
    assert sum(stats.get(f"LUT{i}", 0) for i in range(1, 7)) > 0


# ---------------------------------------------------------------------------------------------
# Claude (t4k) integration: integrated_b1_b2/claude/. The audited B2 streamer and GPT's B1 leaf
# modules are read unmodified from their own directories; the adder is the two-stage CA-4 fix.
CL = HW / "claude"
CL_RTL = ["b1i_arith.v", "b1i_engine.v", "eml_hbm2_b1_b2_trainer_top.v"]
B2_STREAMER = ROOT / "hardware/eml_training/b2_claude_hbm_streamer/eml_hbm2_pingpong_streamer.v"


@pytest.fixture(scope="module")
def claude_run():
    subprocess.run([ROOT / ".venv/bin/python", CL / "ref_c.py"], cwd=ROOT, check=True, capture_output=True)
    srcs = [CL / f for f in CL_RTL + ["bench.cc"]] + [B2_STREAMER]
    exe = CL / "bench"
    if not exe.exists() or exe.stat().st_mtime < max(p.stat().st_mtime for p in srcs):
        for stage in ("sim", "bench"):
            subprocess.run(["bash", CL / "run.sh", stage], cwd=ROOT, check=True)
    subprocess.run([exe], cwd=CL, check=True, capture_output=True)
    return (json.loads((CL / "cxxrtl_report.json").read_text()),
            json.loads((CL / "reference.json").read_text()))


def _strip_comments(text):
    import re
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.S)


def test_claude_rtl_has_no_multiplier_and_reuses_b2_unmodified():
    for name in CL_RTL:
        import re
        # a multiplication is a '*' that is not part of '@*', '(*' or '*)'
        assert not re.search(r"(?<![@(])\*(?!\))", _strip_comments((CL / name).read_text())), name
    subprocess.run(["bash", CL / "run.sh", "lint"], cwd=ROOT, check=True, capture_output=True)   # asserts no $mul/$div/$mod/$pow
    run = (CL / "run.sh").read_text()
    assert "b2_claude_hbm_streamer/eml_hbm2_pingpong_streamer.v" in run
    assert "b1_gpt_barrel_backward/champion_bwd_cell.v" in run
    assert not (CL / "eml_hbm2_pingpong_streamer.v").exists()


def test_claude_ca4_adder_sat_equivalent_and_mutant_caught():
    out = subprocess.run(["bash", CL / "run.sh", "equiv"], cwd=ROOT, check=True, capture_output=True, text=True)
    assert "equiv PROVED" in out.stdout
    assert "SAT proof finished - no model found: SUCCESS!" in (CL / "equiv.log").read_text()
    assert "SAT proof finished - model found: FAIL!" in (CL / "mutants/equiv_nosticky.log").read_text()


def test_claude_reference_trainer():
    ref = json.loads((CL / "reference.json").read_text())
    assert (ref["tiles"], ref["K"], ref["contexts"], ref["steps"]) == (2, 32, 24, 16)
    assert ref["monotone_oracle"] and ref["loss_drop_oracle"] > 5
    assert ref["max_rel_oracle_vs_exact"] < 1e-4


def test_claude_hbm_training_bit_exact_and_protocol_clean(claude_run):
    report, ref = claude_run
    assert report["all_pass"] and len(report["runs"]) == 2
    assert any(r["snap_ar"] for r in report["runs"]) and {r["lat_min"] for r in report["runs"]} == {80}
    for run in report["runs"]:
        steps = run["steps"]
        assert len(steps) == 16
        for s in steps:
            for k in ("viol_4k", "viol_protocol", "viol_raw", "viol_wlast", "viol_id", "schedule_errors",
                      "word_mismatches", "err", "fault"):
                assert s[k] == 0, (run["cfg"], s["step"], k)
            assert s["words_compared"] == (4 << 20) // 4 and not s["timeout"]
            assert (s["read_beats"], s["write_beats"]) == (178, 76)
        loss = [s["loss_from_hbm"] for s in steps]
        assert loss == pytest.approx(ref["loss_oracle_bits"], rel=1e-12)
        assert all(b < a for a, b in zip(loss, loss[1:])) and loss[0] / loss[-1] > 5
        assert max(abs(a - b) / b for a, b in zip(loss, ref["loss_exact_float64"])) < 1e-4
        assert sum(s["out_of_order"] for s in steps) > 0 and sum(s["interleaved"] for s in steps) > 0


def test_claude_no_fence_mutant_corrupts_hbm():
    report = json.loads((CL / "mutants/nofence_report.json").read_text())
    snap = [r for r in report["runs"] if r["snap_ar"]][0]
    assert not report["all_pass"]
    assert sum(s["word_mismatches"] > 0 for s in snap["steps"]) == 16


def test_claude_xcup_mapping():
    stats = json.loads((CL / "synth_xcup.json").read_text())["design"]["num_cells_by_type"]
    assert stats.get("DSP48E2", 0) == stats.get("$mul", 0) == 0
    assert stats["URAM288"] > 0
    assert sum(stats.get(f"LUT{i}", 0) for i in range(1, 7)) > 0
