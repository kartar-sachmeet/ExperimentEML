"""Phase 2 lane-array experiment: correctness, bandwidth sweep, Qwen shapes.

    .venv/bin/python hardware/eml_array/run_array.py [--quick]

Writes hardware/eml_array/results/array_results.json. Simulation binaries and
job files live under /tmp/eml_array_build (EML_ARRAY_BUILD overrides).
Measured results include RTL counters, rates derived from them, and numerical
comparisons against standalone lane and float64 references.
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_sim as A  # noqa: E402

RESULTS = A.HERE / "results"
SWEEP_BYTES = (4, 8, 16, 32, 64, 128, 256, 512, 1024, None)   # None = unlimited


def correctness(lanes, golden_cache) -> list[dict]:
    jobs = [A.edge_job(), A.stress_job(), A.short_row_job(1), A.short_row_job(2), A.short_row_job(3),
            A.qwen_job("k_proj")]
    out = []
    for job in jobs:
        gold, gst = golden_cache(job)
        fl = A.float_check(job, gold, gst)
        for n in lanes:
            demand = n * A.WORD_BITS
            links = [0, max(1, demand // 2), 37]
            sums, runs = A.run_array(job, n, links)
            bp_sums, bp = A.run_array(job, n, [0], ready_period=3)
            pad = (-job.out_rows) % n * job.in_dim
            rec = {
                "job": job.name, "n_lanes": n, "in_dim": job.in_dim, "out_rows": job.out_rows,
                "bit_exact_vs_single_lane": bool(np.array_equal(sums, gold)),
                "all_links_match": all(map(valid_run, runs)),
                "output_backpressure_match": bool(np.array_equal(bp_sums, gold)) and valid_run(bp[0]),
                "tag_mismatch": any(r["err__tag__mismatch"] for r in runs + bp),
                "rows_received": runs[0]["rows_received"],
                "rail_terms": runs[0]["cnt__rail__terms"], "golden_rail_terms": gst["rail_terms"],
                "flush_terms": runs[0]["cnt__flush__terms"], "golden_flush_terms": gst["flush_terms"],
                "zero_terms_minus_padding": runs[0]["cnt__zero__terms"] - pad,
                "golden_zero_terms": gst["zero_terms"],
                "cycles_by_link_bits": {str(r["link_bits"]): r["cnt__cycles"] for r in runs},
                "backpressure_out_stall_cycles": bp[0]["cnt__out__stall"],
                "float": fl,
            }
            rec["pass"] = (rec["bit_exact_vs_single_lane"] and rec["all_links_match"]
                           and rec["output_backpressure_match"] and not rec["tag_mismatch"]
                           and rec["rows_received"] == job.out_rows
                           and rec["rail_terms"] == gst["rail_terms"]
                           and rec["flush_terms"] == gst["flush_terms"]
                           and rec["zero_terms_minus_padding"] == gst["zero_terms"]
                           and (gst["rail_terms"] > 0 if job.name == "stress" else fl["float_ok"]))
            out.append(rec)
            print(f"correct {job.name:8s} N={n:3d} pass={rec['pass']}", flush=True)
    return out


def valid_run(r):
    return (r["rc"] == 0 and r["match_first"] and not r["err__tag__mismatch"]
            and r["cnt__results"] == r["out_rows"] == r["rows_received"]
            and r["cnt__useful__terms"] == r["in_dim"] * r["out_rows"]
            and r["cnt__issued"] == r["cnt__beats__in"] == r["tiles"] * r["in_dim"])


def bandwidth_sweep(lanes, golden_cache, sweep_bytes=SWEEP_BYTES) -> list[dict]:
    job = A.qwen_job("k_proj")
    gold, _ = golden_cache(job)
    links = [0 if b is None else b * 8 for b in sweep_bytes]
    rows = []

    def one(n):
        sums, runs = A.run_array(job, n, links)
        return n, bool(np.array_equal(sums, gold)) and all(map(valid_run, runs)), runs

    with ThreadPoolExecutor(max_workers=6) as ex:
        for n, ok, runs in ex.map(one, lanes):
            for r in runs:
                s = A.summarize_run(r, n)
                s["bit_exact"] = ok
                rows.append(s)
            print(f"sweep N={n:3d} done exact={ok}", flush=True)
    return rows


def fifo_sensitivity(golden_cache) -> list[dict]:
    """FIFO depth under a link that exactly matches demand and one 10% short."""
    job = A.qwen_job("k_proj")
    gold, _ = golden_cache(job)
    rows = []
    for n in (16, 128):
        demand = n * A.WORD_BITS
        for depth in (2, 8, 32):
            sums, runs = A.run_array(job, n, [0, demand, int(demand * 0.9)], fifo_depth=depth)
            for r in runs:
                s = A.summarize_run(r, n)
                s["fifo_depth"] = depth
                s["bit_exact"] = bool(np.array_equal(sums, gold)) and valid_run(r)
                rows.append(s)
            print(f"fifo N={n} depth={depth} done", flush=True)
    return rows


def qwen_shapes(lanes, golden_cache, link_bytes=(None, 64)) -> list[dict]:
    names = list(A.QWEN_MATS) + ["down_proj_s5"]
    rows = []
    jobs = {nm: (A.qwen_job("down_proj", shift=5) if nm == "down_proj_s5" else A.qwen_job(nm)) for nm in names}
    golds = {nm: golden_cache(j) for nm, j in jobs.items()}

    checks = {nm: A.float_check(j, *golds[nm]) for nm, j in jobs.items()}

    def one(args):
        nm, n = args
        job = jobs[nm]
        # Link-limited replays are run on the smaller matrices only (simulation time).
        links = [0] + ([b * 8 for b in link_bytes if b] if job.w.size <= 896 * 896 else [])
        sums, runs = A.run_array(job, n, links)
        return nm, n, sums, runs

    tasks = [(nm, n) for nm in names for n in lanes]
    with ThreadPoolExecutor(max_workers=8) as ex:
        for nm, n, sums, runs in ex.map(one, tasks):
            gold, gst = golds[nm]
            fl = checks[nm]
            for r in runs:
                s = A.summarize_run(r, n)
                s.update({
                    "matrix": nm, "out_rows": jobs[nm].out_rows, "in_dim": jobs[nm].in_dim,
                    "shift_bits": 5 if nm.endswith("_s5") else 0,
                    "bit_exact": bool(np.array_equal(sums, gold)) and valid_run(r),
                    "rail_terms": r["cnt__rail__terms"], "flush_terms": r["cnt__flush__terms"],
                    "golden_rail_terms": gst["rail_terms"], "golden_flush_terms": gst["flush_terms"],
                    "rel_l2_err_vs_dense_real": fl.get("rel_l2_err_vs_dense_real"),
                    "rel_l2_err_vs_float64_same_operands": fl["rel_l2_err_vs_float64"],
                    "max_abs_err_vs_float64": fl["max_abs_err_vs_float64"],
                })
                rows.append(s)
            print(f"qwen {nm:12s} N={n:3d} exact={rows[-1]['bit_exact']} cyc={runs[0]['cnt__cycles']}", flush=True)
    return rows


def term_accuracy() -> dict:
    """Per-term error of the lane itself (in_dim = 1): bounds the float check."""
    rng = np.random.default_rng(11)
    rows = 20000
    lg = rng.uniform(np.log(2.0 ** -20), np.log(127.0), rows)
    x = np.array([1.0])
    w = (np.exp(lg) * rng.choice([-1, 1], rows))[:, None]
    job = A._job_from_real("acc1", x, w)
    gold, _ = A.run_lane_ref(job)
    terms, mag = A.decode_terms(job.act, job.w, 0)
    hw = gold / A.Q24
    err = np.abs(hw - terms[:, 0])
    m = mag[:, 0]
    big = m >= 2.0 ** -6
    return {
        "terms": rows,
        "max_rel_err_terms_ge_2^-6": float((err[big] / m[big]).max()),
        "max_abs_err_lsb_terms_lt_2^-6": float((err[~big] * A.Q24).max()),
        "max_abs_err_lsb_all": float((err * A.Q24).max()),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="N in {1,4,16}, no Qwen full matrices")
    args = ap.parse_args()
    lanes = (1, 4, 16) if args.quick else A.LANE_COUNTS
    t0 = time.time()
    cache: dict = {}

    def golden(job):
        if job.name not in cache:
            cache[job.name] = A.run_lane_ref(job)
        return cache[job.name]

    for n in lanes:
        t = time.time()
        A.build_array(n)
        print(f"built N={n} in {time.time() - t:.1f}s", flush=True)
    res = {
        "lane_rtl": "hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v (unmodified, mode 2)",
        "array_rtl": "hardware/eml_array/eml_lane_array.v",
        "simulator": "Yosys 0.71 (YoWASP) write_cxxrtl -noflatten, g++ -O2",
        "word_bits": A.WORD_BITS,
        "lane_counts": list(lanes),
        "measured": {},
    }
    m = res["measured"]
    m["term_accuracy_single_lane"] = term_accuracy()
    m["correctness"] = correctness(lanes, golden)
    m["bandwidth_sweep_k_proj"] = bandwidth_sweep(lanes, golden)
    if not args.quick:
        for n in (16, 128):
            for d in (2, 32):
                A.build_array(n, d)
        m["fifo_depth_sensitivity"] = fifo_sensitivity(golden)
        m["qwen_shapes"] = qwen_shapes(lanes, golden)
    res["all_correctness_pass"] = all(r["pass"] for r in m["correctness"])
    res["all_sweep_bit_exact"] = all(r["bit_exact"] for r in m["bandwidth_sweep_k_proj"])
    if "qwen_shapes" in m:
        res["all_fifo_bit_exact"] = all(r["bit_exact"] for r in m["fifo_depth_sensitivity"])
        res["all_qwen_bit_exact"] = all(r["bit_exact"] for r in m["qwen_shapes"])
    res["wall_seconds"] = round(time.time() - t0, 1)
    res["peak_rss_mb_driver"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    RESULTS.mkdir(exist_ok=True)
    name = "array_results_quick.json" if args.quick else "array_results.json"
    (RESULTS / name).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "measured"}, indent=1))
    if not all(v for k, v in res.items() if k.startswith("all_")):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
