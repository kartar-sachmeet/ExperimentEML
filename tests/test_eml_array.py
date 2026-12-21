"""Legacy Q8.24 array. Saved counter checks need no HDL toolchain."""

import json
import math
import shutil

import numpy as np
import pytest

from hardware.eml_array import array_sim as sim

WIDTHS = (1, 4, 16, 32, 64, 128)
LINKS = (4, 8, 16, 32, 64, 128, 256, 512, 1024, None)
RESULTS = sim.HERE / "results"


@pytest.fixture(scope="module")
def measured():
    data = json.loads((RESULTS / "array_results.json").read_text())
    assert tuple(data["lane_counts"]) == sim.LANE_COUNTS == WIDTHS
    assert data["word_bits"] == sim.WORD_BITS == 34
    assert data["all_correctness_pass"] and data["all_sweep_bit_exact"]
    assert data["all_fifo_bit_exact"] and data["all_qwen_bit_exact"]
    return data["measured"]


def test_correctness_records(measured):
    rows = measured["correctness"]
    jobs = ("edge", "stress", "short1", "short2", "short3", "k_proj")
    assert sorted((r["job"], r["n_lanes"]) for r in rows) == sorted(
        (job, n) for job in jobs for n in WIDTHS
    )
    for r in rows:
        assert r["pass"] and r["output_backpressure_match"] and not r["tag_mismatch"]
        assert r["bit_exact_vs_single_lane"] and r["all_links_match"]
        assert set(r["cycles_by_link_bits"]) == {"0", "37", str(17 * r["n_lanes"])}
        assert r["rows_received"] == r["out_rows"]
        assert r["zero_terms_minus_padding"] == r["golden_zero_terms"]
        if r["job"] == "stress":
            assert (r["rail_terms"], r["flush_terms"]) == (18, 47)
            assert not r["float"]["float_ok"]
        else:
            assert r["float"]["float_ok"] and r["float"]["max_err_over_budget"] <= 1
        if r["job"] == "short1":
            assert r["backpressure_out_stall_cycles"] > 0


def check_long_rows(r, terms):
    # Full tiles, no result stalls. The first finite-link credit arrives after start.
    n, link = r["n_lanes"], r["link_bytes_per_cycle"]
    beats = terms // n
    supply = beats if link is None else 1 + max(beats, math.ceil(terms * 34 / (8 * link)))
    cycles = supply + 8 + n
    assert r["bit_exact"] and r["useful_terms"] == terms
    assert r["cycles"] == cycles and r["out_stall_cycles"] == 0
    assert r["drain_cycles"] == n + 7
    assert r["starve_cycles"] == supply + 1 - beats
    assert r["demand_bytes_per_cycle_at_cpi1"] == 4.25 * n
    assert r["useful_terms_per_cycle"] == pytest.approx(terms / cycles)
    assert r["lane_utilization"] == pytest.approx(beats / cycles)
    assert r["delivered_bytes_per_cycle"] == pytest.approx(4.25 * terms / cycles)


def test_bandwidth_sweep(measured):
    rows = measured["bandwidth_sweep_k_proj"]
    assert len(rows) == len(WIDTHS) * len(LINKS)
    assert {(r["n_lanes"], r["link_bytes_per_cycle"]) for r in rows} == {
        (n, b) for n in WIDTHS for b in LINKS
    }
    for r in rows:
        check_long_rows(r, 128 * 896)


def test_fifo_depth(measured):
    rows = measured["fifo_depth_sensitivity"]
    assert len(rows) == 18
    for n in (16, 128):
        for depth in (2, 8, 32):
            group = [r for r in rows if (r["n_lanes"], r["fifo_depth"]) == (n, depth)]
            assert {r["link_bytes_per_cycle"] for r in group} == {
                None, 34 * n / 8, int(34 * n * 0.9) / 8
            }
            for r in group:
                check_long_rows(r, 128 * 896)
                assert r["fifo_max_occupancy"] == 1


def test_synthetic_shapes(measured):
    shapes = dict(sim.QWEN_MATS, down_proj_s5=(896, 4864))
    rows = measured["qwen_shapes"]
    expected = [(name, n, b) for name, (o, i) in shapes.items() for n in WIDTHS
                for b in ([None, 64] if o * i <= 896**2 else [None])]
    assert len(rows) == len(expected)
    assert {(r["matrix"], r["n_lanes"], r["link_bytes_per_cycle"]) for r in rows} == set(expected)
    for r in rows:
        assert (r["out_rows"], r["in_dim"]) == shapes[r["matrix"]]
        check_long_rows(r, r["out_rows"] * r["in_dim"])
        assert r["rail_terms"] == r["golden_rail_terms"]
        assert r["flush_terms"] == r["golden_flush_terms"]
        assert (r["rail_terms"] > 0) == (r["matrix"] == "down_proj")
        if r["matrix"] == "down_proj":
            assert r["rel_l2_err_vs_dense_real"] > 0.6
        else:
            assert r["rel_l2_err_vs_dense_real"] < 1e-6


requires_rtl = pytest.mark.skipif(
    not sim.YOSYS.exists() or not shutil.which("g++"), reason="requires YoWASP and g++"
)


@requires_rtl
def test_wide_accumulation():
    # Exact log(1) inputs. The first two sums exceed even unsigned 32-bit magnitude.
    x = np.ones(257)
    job = sim.Job("test_wide", sim.encode(x), sim.encode(np.stack([x, -x, 0 * x])))
    sums, runs = sim.run_array(job, 4, [0, 37])
    np.testing.assert_array_equal(sums, np.array([257, -257, 0]) * sim.Q24)
    for r in runs:
        assert r["rc"] == 0 and r["match_first"]
        assert r["cnt__zero__terms"] == 514  # one real row plus one padding row
        assert r["cnt__useful__terms"] == 771


@requires_rtl
@pytest.mark.parametrize("n", WIDTHS)
def test_live_array(n):
    for job in (sim.edge_job(), sim.stress_job(), *(sim.short_row_job(i) for i in (1, 2, 3)),
                sim.qwen_job("k_proj")):
        short = job.name == "short1"
        job.name = f"test_{n}_{job.name}"
        gold, stats = sim.run_lane_ref(job)
        # Test a stalled sink against the independent sums, even on the first replay.
        links = [0, 37] if short else [0]
        sums, runs = sim.run_array(job, n, links, ready_period=3)
        np.testing.assert_array_equal(sums, gold)
        if short:
            assert runs[0]["cnt__out__stall"] > 0
        for r in runs:
            assert r["rc"] == 0 and r["match_first"] and not r["err__tag__mismatch"]
            assert r["cnt__results"] == r["rows_received"] == job.out_rows
            assert r["cnt__useful__terms"] == job.w.size
            assert r["cnt__issued"] == r["cnt__beats__in"] == r["tiles"] * job.in_dim
            assert r["cnt__zero__terms"] == stats["zero_terms"] + (-job.out_rows % n) * job.in_dim
            assert r["cnt__rail__terms"] == stats["rail_terms"]
            assert r["cnt__flush__terms"] == stats["flush_terms"]


@requires_rtl
@pytest.mark.parametrize("n", WIDTHS)
def test_live_throughput(n, measured):
    job = sim.qwen_job("k_proj")
    job.name = f"test_rate_{n}"
    gold, _ = sim.run_lane_ref(job)
    sums, runs = sim.run_array(job, n, [0, 512])
    np.testing.assert_array_equal(sums, gold)
    saved = {r["link_bytes_per_cycle"]: r for r in measured["bandwidth_sweep_k_proj"]
             if r["n_lanes"] == n}
    for r in runs:
        assert r["rc"] == 0 and r["match_first"] and not r["err__tag__mismatch"]
        metrics = sim.summarize_run(r, n)
        record = saved[metrics["link_bytes_per_cycle"]]
        assert metrics == {k: record[k] for k in metrics}


def test_saved_synthesis_counts():
    runs = json.loads((RESULTS / "array_synth.json").read_text())["runs"]
    assert {1, 4, 16} <= {r["n_lanes"] for r in runs}
    for r in runs:
        cells = r["cells"]
        assert r["mul_cells_after_elaboration"] == r["dsp"] == 0
        assert not any("DSP" in name and count for name, count in cells.items())
        assert r["lut"] == sum(cells.get(f"LUT{i}", 0) for i in range(1, 7))
        assert r["ff"] == sum(v for k, v in cells.items() if k.startswith("FD"))
        assert r["bram18_equiv"] == cells.get("RAMB18E2", 0) + 2 * cells.get("RAMB36E2", 0)
