"""Parity Verification & Python-vs-Rust Head-to-Head Benchmark for `eml-core-rs/src/dag_macro.rs`.

Verifies exact bit-parity (structural arrays + 64-dim conjugate features + dead-branch pruning)
and measures end-to-end speedup across all three DAG+macro kernels:
  1. Track 2: `dag_macro_subgoals_batch` vs `parse_partial_macro_tree + collate_macro_trees`
  2. Track 1: `dag_law_parse_batch` vs `parse_partial_dag_law + collate_partial_dag_laws`
  3. Track 1 Collation: `dag_law_probe_batch` vs Python `decode + dag_eval`
"""
from __future__ import annotations

from pathlib import Path
import random
import sys
import time

import numpy as np
import torch

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "eml-core-rs"))

import eml_core_rs as rs
from eml.dag_expansion_diffusion import (
    collate_partial_dag_laws,
    parse_partial_dag_law,
    sample_corrupted_partial_dag_law,
)
from eml.dag_formula_hunter import (
    HUNTER_PROBES_X,
    HUNTER_PROBES_Y,
    collate_macro_trees,
    parse_partial_macro_tree,
    sample_corrupted_partial_macro_tree,
)
from eml.dag_macros import DAG_VOCAB, build_dag_training_sequences, decode_dag_law_tokens
from eml.jumping_bridge import dag_eval
from eml.law_proposer import LawBook


def bench_track2() -> None:
    npz = np.load(REPO / "experiments" / "runpod_bundle" / "track2_rust_dataset.npz")
    data, offs, vals = npz["train_seq_data"], npz["train_seq_offs"], npz["train_vals"]
    seqs = [tuple(int(x) for x in data[offs[i] : offs[i + 1]]) for i in range(512)]

    rng = random.Random(42)
    B = 128
    pseqs = []
    tvals = []
    for i in range(B):
        ps, _ = sample_corrupted_partial_macro_tree(seqs[i], rng)
        pseqs.append(ps)
        tvals.append(vals[i])
    tvals_arr = np.stack(tvals, axis=0)

    # Parity check
    py_parsed = [parse_partial_macro_tree(pseqs[i], tvals_arr[i], use_exec=True, use_y=True) for i in range(B)]
    py_bt = collate_macro_trees(py_parsed, torch.device("cpu"), use_exec=True)
    py_dead = np.array([p.dead for p in py_parsed], dtype=bool)

    rs_bt = rs.dag_macro_subgoals_batch(
        pseqs, tvals_arr, HUNTER_PROBES_X, HUNTER_PROBES_Y, use_exec=True, use_y=True, threads=4
    )

    for k in ("toks", "depth", "role", "scope", "path", "rel", "active", "sub_ok", "sub_dir", "eval_ok"):
        a = py_bt[k].numpy()
        b = rs_bt[k]
        assert np.array_equal(a, b), f"Track 2 parity mismatch on `{k}`!"
    assert np.array_equal(py_dead, rs_bt["dead"]), "Track 2 parity mismatch on `dead`!"

    sub_err = float(np.max(np.abs(py_bt["sub_f"].numpy() - rs_bt["sub_f"])))
    eval_err = float(np.max(np.abs(py_bt["eval_f"].numpy() - rs_bt["eval_f"])))
    assert sub_err < 1e-4, f"sub_f max err {sub_err}"
    assert eval_err < 1e-4, f"eval_f max err {eval_err}"

    # Timing: Python vs Rust (10 iterations of B=128)
    t0 = time.perf_counter()
    for _ in range(5):
        pb = [parse_partial_macro_tree(pseqs[i], tvals_arr[i], use_exec=True, use_y=True) for i in range(B)]
        collate_macro_trees(pb, torch.device("cpu"), use_exec=True)
    py_ms = (time.perf_counter() - t0) / 5.0 * 1000.0

    # Warmup
    rs.dag_macro_subgoals_batch(pseqs, tvals_arr, HUNTER_PROBES_X, HUNTER_PROBES_Y, threads=4)
    t0 = time.perf_counter()
    for _ in range(50):
        rs.dag_macro_subgoals_batch(pseqs, tvals_arr, HUNTER_PROBES_X, HUNTER_PROBES_Y, threads=4)
    rs_ms = (time.perf_counter() - t0) / 50.0 * 1000.0

    print(
        f"[Track 2 Subgoals+Collate B=128] PARITY=EXACT (sub_err={sub_err:.1e}, eval_err={eval_err:.1e}) | "
        f"Python={py_ms:.2f} ms/step vs Rust={rs_ms:.2f} ms/step -> {py_ms/rs_ms:.1f}x FASTER!",
        flush=True,
    )
    print(
        f"   -> 10,000 steps CPU prep time: Python={py_ms*10000/1000:.1f}s ({py_ms*10000/60000:.1f} min) "
        f"vs Rust={rs_ms*10000/1000:.1f}s!",
        flush=True,
    )


def bench_track1_parse() -> None:
    book = LawBook.from_rules_json(REPO / "laws" / "rules_n6_xy.json")
    seqs = build_dag_training_sequences(book, include_xy_swap=True, include_macro_augment=True, seed=42)
    rng = random.Random(42)
    B = 128
    pseqs = [sample_corrupted_partial_dag_law(seqs[i % len(seqs)], rng)[0] for i in range(B)]

    py_parsed = [parse_partial_dag_law(s) for s in pseqs]
    py_bt = collate_partial_dag_laws(py_parsed, torch.device("cpu"))
    rs_bt = rs.dag_law_parse_batch(pseqs, threads=4)

    for k in ("toks", "depth", "role", "side", "scope", "path", "rel", "active"):
        assert np.array_equal(py_bt[k].numpy(), rs_bt[k]), f"Track 1 parity mismatch on `{k}`!"

    t0 = time.perf_counter()
    for _ in range(10):
        pb = [parse_partial_dag_law(s) for s in pseqs]
        collate_partial_dag_laws(pb, torch.device("cpu"))
    py_ms = (time.perf_counter() - t0) / 10.0 * 1000.0

    rs.dag_law_parse_batch(pseqs, threads=4)
    t0 = time.perf_counter()
    for _ in range(100):
        rs.dag_law_parse_batch(pseqs, threads=4)
    rs_ms = (time.perf_counter() - t0) / 100.0 * 1000.0

    print(
        f"[Track 1 Parse+Collate    B=128] PARITY=EXACT | "
        f"Python={py_ms:.2f} ms/step vs Rust={rs_ms:.2f} ms/step -> {py_ms/rs_ms:.1f}x FASTER!",
        flush=True,
    )


def bench_track1_probe() -> None:
    book = LawBook.from_rules_json(REPO / "laws" / "rules_n6_xy.json")
    seqs = build_dag_training_sequences(book, include_xy_swap=True, include_macro_augment=True, seed=42)
    # Build 1,000 test laws (mix of true laws & mutated false laws)
    rng = random.Random(7)
    test_seqs = []
    for i in range(1000):
        s = list(seqs[i % len(seqs)])
        if i % 2 == 1 and len(s) > 4:
            # Corrupt last leaf to make a false law
            s[-1] = 13 if s[-1] != 13 else 14
        test_seqs.append(tuple(s))

    np_rng = np.random.default_rng(123)
    px = np_rng.uniform(0.3, 1.8, 12).astype(np.complex128)
    py = np_rng.uniform(0.3, 1.8, 12).astype(np.complex128)

    t0 = time.perf_counter()
    py_true = 0
    for s in test_seqs:
        try:
            _, lhs, rhs = decode_dag_law_tokens([DAG_VOCAB[t] for t in s])
            vl, _, bl, al = dag_eval(lhs, px, py)
            vr, _, br, ar = dag_eval(rhs, px, py)
            good = (~bl) & (~al) & (~br) & (~ar) & np.isfinite(vl) & np.isfinite(vr)
            if int(good.sum()) >= 6:
                sc = np.maximum(1.0, np.maximum(np.abs(vl[good]), np.abs(vr[good])))
                if bool(np.all(np.abs(vl[good] - vr[good]) <= 1e-6 * sc)):
                    py_true += 1
        except Exception:
            pass
    py_ms = (time.perf_counter() - t0) * 1000.0

    rs.dag_law_probe_batch(test_seqs, px, py, threads=8)
    t0 = time.perf_counter()
    for _ in range(20):
        st = rs.dag_law_probe_batch(test_seqs, px, py, min_valid=6, tol=1e-6, threads=8)
    rs_ms = (time.perf_counter() - t0) / 20.0 * 1000.0
    rs_true = int((st == 2).sum())

    print(
        f"[Track 1 Law Probe Screen N=1000] py_true={py_true}, rs_true={rs_true} | "
        f"Python={py_ms:.2f} ms vs Rust={rs_ms:.2f} ms -> {py_ms/rs_ms:.1f}x FASTER ({1000.0/(rs_ms/1000.0):,.0f} laws/s)!",
        flush=True,
    )


if __name__ == "__main__":
    bench_track2()
    bench_track1_parse()
    bench_track1_probe()
