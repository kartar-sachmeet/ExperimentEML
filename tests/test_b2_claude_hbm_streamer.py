"""Track B2 (Claude): HBM2 ping-pong streamer artifacts and invariants.

Reproduce the artifacts with hardware/eml_training/b2_claude_hbm_streamer/run_b2.sh all.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "hardware/eml_training/b2_claude_hbm_streamer"
THESIS = ROOT / "hardware/eml_training/debate/r1_b2_claude_thesis.json"
sys.path.insert(0, str(D))
import b2_model as M  # noqa: E402


def load(p):
    return json.loads(Path(p).read_text())


def test_rtl_has_no_star_operator():
    for f in ("eml_hbm2_pingpong_streamer.v", "eml_b2_channel.v"):
        for n, line in enumerate((D / f).read_text().splitlines(), 1):
            code = re.sub(r"\(\*.*?\*\)", "", line.split("//")[0]).replace("@*", "")
            assert "*" not in code, f"{f}:{n}: {line}"


@pytest.mark.parametrize("max_len_m1", [7, 15, 127])
def test_bursts_never_cross_4k_and_cover_the_tile(max_len_m1):
    for page in (0, 0x1000, 0x3FFFF000):
        for beat in range(128):
            addr = page + 32 * beat
            for beats in (1, 2, 15, 16, 17, 127, 128, 129, 777, 2047, 2048):
                bs = M.bursts(addr, beats, max_len_m1)
                assert sum(n for _, n in bs) == beats
                a = addr
                for start, n in bs:
                    assert start == a and 1 <= n <= max_len_m1 + 1
                    assert (start & 4095) + 32 * n <= 4096
                    a += 32 * n


def test_standin_arithmetic_hand_vectors():
    assert M.f_spill([0])[0] == 0x9E3779B9
    assert M.f_spill([8])[0] == ((8 ^ 1) + 0x9E3779B9) & M.M32
    # w = 0x1000, m = 8, v = 16, g = -16: m' = 8 + (-24 >>> 3) = 5, v' = 16, w' = 0x1000 - 0 - 1
    assert M.f_step([0x1000, 8, 16, (-16) & M.M32]) == [0xFFF, 5, 16, 0]
    # g = INT_MIN: |g| wraps to INT_MIN, as in the RTL
    out = M.f_step([0, 0, 0, 0x80000000])
    assert out[1] == 0xF0000000 and out[3] == 0


def test_cxxrtl_bench_report():
    r = load(D / "cxxrtl_b2_report.json")
    assert r["all_pass"]
    train = [x for x in r["runs"] if x["program"].startswith("train_step")]
    assert len(train) >= 15
    for x in train:
        for k in ("viol_4k", "viol_protocol", "viol_raw_hazard", "viol_wlast", "viol_id_reuse",
                  "obs_mismatch", "mem_mismatch_words", "err_flags"):
            assert x[k] == 0, (x["cfg"], k)
        assert x["obs_beats"] == x["obs_expected"] > 30000
        assert x["max_outstanding_reads"] >= 4
    assert sum(x["out_of_order_bursts"] for x in train) > 0
    assert sum(x["interleaved_beats"] for x in train) > 0
    assert sum(x["w_before_aw"] for x in train) > 0          # W data ahead of its AW was exercised


def test_overlap_efficiency():
    over = [x for x in load(D / "cxxrtl_b2_report.json")["runs"] if x["program"].startswith("overlap")]
    assert len(over) == 24
    for x in over:
        shared = x["cfg"].startswith("shared")
        if x["cpb"] >= (4 if shared else 2):
            assert x["compute_eff"] >= 0.98, x
        if x["cpb"] == 1 and x["program"].endswith("read_weights"):
            assert abs(x["compute_eff"] - 0.70) < 0.02, x  # bounded by the slave's 0.7 beat/cycle supply


def test_mutants_are_caught():
    for m, field in (("no4k", "viol_4k"), ("rid_ignored", "obs_mismatch"), ("no_fence", "obs_mismatch")):
        runs = load(D / "mutants" / f"report_{m}.json")["runs"]
        assert runs and all(not x["pass"] for x in runs), m
        assert sum(x[field] for x in runs) > 0, m


def cells(p):
    return load(D / p)["design"]["num_cells_by_type"]


def test_synthesis_zero_dsp_and_uram_buffers():
    s, a1, a4 = cells("synth_xcup_streamer.json"), cells("synth_xcup_array_n1.json"), cells("synth_xcup_array_n4.json")
    for c in (s, a1, a4):
        assert c.get("DSP48E2", 0) == 0
        assert c.get("RAMB18E2", 0) == 0 and c.get("RAMB36E2", 0) == 0
    assert s["URAM288"] == 8 and a1["URAM288"] == 8 and a4["URAM288"] == 32


def test_thesis_json():
    t = load(THESIS)
    raw = THESIS.read_text()
    assert all(ord(ch) < 128 for ch in raw)
    assert t["design"]["star_operators_in_rtl"] == 0
    assert t["verification"]["all_pass"] is True
    assert t["roofline"]["bound_set"] == ["compute"]
    assert t["roofline"]["min_AI_over_balance"] > 10
    assert 40 < t["measured_gate_costs"]["projection_gates_per_weight_term"] < 50
    cap = t["roofline"]["models"]["1B"]["capacity"]["B_384"]
    assert not cap["fits_1_fpga"] and cap["fits_8_fpga_zero1_shard"]
    assert t["roofline"]["models"]["100M"]["capacity"]["B_384"]["fits_1_fpga"]


@pytest.mark.skipif(not (D / "bench_hbm2").exists(), reason="bench binary not built (run_b2.sh sim)")
def test_bench_binary_smoke(tmp_path):
    env = dict(os.environ, B2ONLY="ideal_lat80_len16", B2SKIPSWEEP="1")
    p = subprocess.run([str(D / "bench_hbm2"), str(tmp_path / "r.json")], env=env, capture_output=True, text=True, timeout=600)
    assert p.returncode == 0, p.stderr[-2000:]
    r = load(tmp_path / "r.json")
    assert r["all_pass"] and len(r["runs"]) == 3
