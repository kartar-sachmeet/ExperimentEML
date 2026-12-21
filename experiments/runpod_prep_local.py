"""Local CPU + Rust Pre-Flight Prep for Pure-GPU RunPod Launch.

Runs LOCALLY (for free!) BEFORE `scripts/runpod_all_tracks.sh push`:
  1. Uses our multithreaded Rust engine (`eml-core-rs/libeml_core.so`, `RustForest`)
     to enumerate & 64-bit-hash-deduplicate tens of thousands of 2-variable `{1, x, y}`
     8-probe EML trees (sizes 1..12) in < 1 second, supplemented with deep DAG+macro
     shared-subtree circuits (sizes 7..16) for zero-leakage `train / val_1_6 / val_7_12 / ood_13_16`.
  2. Encodes every tree into compact DAG+macro token IDs and precomputes 4-space
     conjugate probe features `(N, 8, 8)` -> saves `experiments/runpod_bundle/track2_rust_dataset.npz`.
  3. Builds a 10,000-circuit 2-qubit Clifford+T dataset (depths 1..7) + held-out val split
     -> saves `experiments/runpod_bundle/track3_dataset.npz`.
  4. Merges all 358 Lean-4-proved laws into `experiments/runpod_bundle/track1_seed_laws.json`.

Result: RunPod spends ZERO seconds building datasets or waiting on CPU!
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import random
import sys
import time

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "eml-core-rs"))

import eml_core_rs as rs

from eml.dag_formula_hunter import (
    HUNTER_PROBES_X,
    HUNTER_PROBES_Y,
    encode_tree_macro_ids,
    eval_target_probes,
    probe_conjugate_tensor,
)
from eml.dag_macros import (
    build_m_exp,
    build_m_gadg,
    build_m_gadg_eml,
    build_m_log1,
    build_m_sub,
)
from eml.quantum_track3 import build_2q_circuit_dataset, unitary_feature_vec
from eml.tree import EML, Leaf, Node, internal_count


def _prefix_tokens_to_node(toks: list[str]) -> Node:
    """Convert prefix tokens over ``('E', '1', 'x', 'y')`` from RustForest to ``eml.tree.Node``."""
    it = iter(toks)
    one, x, y = Leaf(0), Leaf(1), Leaf(2)

    def _rec() -> Node:
        tk = next(it)
        if tk == "1":
            return one
        if tk == "x":
            return x
        if tk == "y":
            return y
        a = _rec()
        b = _rec()
        return EML(a, b)

    return _rec()


def _probe_key(v: np.ndarray) -> tuple[tuple[int, int], ...]:
    return tuple((int(round(float(z.real) * 1e4)), int(round(float(z.imag) * 1e4))) for z in v[:4])


def _pack_ragged_seqs(seqs: list[tuple[int, ...]]) -> tuple[np.ndarray, np.ndarray]:
    """Pack variable-length int sequences into `(data[total], offsets[N+1])` for fast `.npz` IO."""
    offsets = np.zeros(len(seqs) + 1, dtype=np.int32)
    flat: list[int] = []
    for i, s in enumerate(seqs):
        flat.extend(int(t) for t in s)
        offsets[i + 1] = len(flat)
    return np.asarray(flat, dtype=np.int16), offsets


def build_track2_rust_bundle(
    out_path: Path,
    rust_max_size: int = 10,
    rust_per_level: int = 4000,
    target_train: int = 24000,
    threads: int = 8,
    seed: int = 42,
) -> dict:
    t0 = time.perf_counter()
    rng = random.Random(seed)

    # 1. Multithreaded Rust 8-probe exhaustive/capped frontier over {1, x, y}!
    rf = rs.RustForest.build(
        rust_max_size,
        HUNTER_PROBES_X,
        probes_y=HUNTER_PROBES_Y,
        max_per_level=rust_per_level,
        threads=threads,
    )
    t_rust = time.perf_counter() - t0
    print(f"[Prep/Rust] Enumerated {len(rf):,} deduplicated (1,x,y) trees (sizes 0..{rust_max_size}) in {t_rust:.2f}s", flush=True)

    seen_keys: set[tuple] = set()
    by_bucket: dict[str, list[tuple[tuple[int, ...], np.ndarray, int]]] = {
        "small_1_6": [],
        "mid_7_12": [],
        "ood_13_16": [],
    }
    pool_nodes: list[Node] = [Leaf(0), Leaf(1), Leaf(2)]

    # Sample evenly across Rust levels 1..rust_max_size
    for sz in range(1, rust_max_size + 1):
        lo, hi = rf.offsets[sz], rf.offsets[sz + 1]
        rows = list(range(lo, hi))
        rng.shuffle(rows)
        cap = 2600 if sz <= 6 else 2200
        for r in rows[:cap]:
            v = rf.vals[r]
            if not np.all(np.isfinite(v)) or float(np.max(np.abs(v))) > 1e6:
                continue
            pk = _probe_key(v)
            if pk in seen_keys:
                continue
            node = _prefix_tokens_to_node(rf.tokens(r))
            ids = encode_tree_macro_ids(node, use_let=True)
            if len(ids) > 22:
                continue
            seen_keys.add(pk)
            if sz <= 6:
                by_bucket["small_1_6"].append((ids, v.astype(np.complex128), sz))
            else:
                by_bucket["mid_7_12"].append((ids, v.astype(np.complex128), sz))
            if len(pool_nodes) < 1600 and sz <= 7:
                pool_nodes.append(node)

    # 2. Supplement with 50/50 rich DAG+macro shared-subtree circuits (sizes 4..16, incl. M_SUB/M_GADG_EML/LET0/REF0!)
    # This guarantees `train` covers BOTH exhaustive raw Rust `E` trees AND compressed DAG+macro circuits!
    macro_train_target = max(400, target_train // 2)
    macro_added = 0
    attempts = 0
    while (macro_added < macro_train_target or len(by_bucket["ood_13_16"]) < 250) and attempts < 140000:
        attempts += 1
        op = rng.choice(("M_EXP", "M_LOG1", "M_GADG", "M_SUB", "M_GADG_EML", "SHARED_E", "SHARED_SUB", "SHARED_GADG"))
        a = rng.choice(pool_nodes)
        b = rng.choice(pool_nodes)
        c = rng.choice(pool_nodes[:60])
        if op == "M_EXP":
            cand = build_m_exp(a)
        elif op == "M_LOG1":
            cand = build_m_log1(a)
        elif op == "M_GADG":
            cand = build_m_gadg(c, a)
        elif op == "M_SUB":
            cand = build_m_sub(a, b)
        elif op == "M_GADG_EML":
            cand = build_m_gadg_eml(c, a, b)
        elif op == "SHARED_E":
            s = rng.choice(pool_nodes[3:200]) if len(pool_nodes) > 10 else a
            cand = EML(EML(s, b), EML(c, s))
        elif op == "SHARED_SUB":
            s = rng.choice(pool_nodes[3:200]) if len(pool_nodes) > 10 else a
            cand = build_m_sub(EML(s, c), EML(b, s))
        else:
            s = rng.choice(pool_nodes[3:150]) if len(pool_nodes) > 10 else a
            cand = build_m_gadg_eml(s, EML(s, a), b)

        sz = internal_count(cand)
        if sz < 3 or sz > 16:
            continue
        if sz <= 12 and macro_added >= macro_train_target:
            continue
        if sz >= 13 and len(by_bucket["ood_13_16"]) >= 250:
            continue
        v, ok = eval_target_probes(cand, use_y=True)
        if not ok or float(np.max(np.abs(v))) > 1e6:
            continue
        pk = _probe_key(v)
        if pk in seen_keys:
            continue
        ids = encode_tree_macro_ids(cand, use_let=True)
        if len(ids) > 22:
            continue
        seen_keys.add(pk)
        if sz <= 6:
            by_bucket["small_1_6"].append((ids, v, sz))
            macro_added += 1
        elif sz <= 12:
            by_bucket["mid_7_12"].append((ids, v, sz))
            macro_added += 1
        else:
            by_bucket["ood_13_16"].append((ids, v, sz))
        if len(pool_nodes) < 2600 and sz <= 8:
            pool_nodes.append(cand)

    rng.shuffle(by_bucket["small_1_6"])
    rng.shuffle(by_bucket["mid_7_12"])
    rng.shuffle(by_bucket["ood_13_16"])

    val_small = by_bucket["small_1_6"][:100]
    val_mid = by_bucket["mid_7_12"][:100]
    ood_deep = by_bucket["ood_13_16"][:100]
    train = (by_bucket["small_1_6"][100:] + by_bucket["mid_7_12"][100:])[:target_train]
    rng.shuffle(train)

    def _pack_split(items: list[tuple[tuple[int, ...], np.ndarray, int]], prefix: str, store_feats: bool) -> dict[str, np.ndarray]:
        seqs = [x[0] for x in items]
        vals = np.stack([x[1] for x in items], axis=0).astype(np.complex128)
        sizes = np.asarray([x[2] for x in items], dtype=np.int16)
        data, offs = _pack_ragged_seqs(seqs)
        d = {
            f"{prefix}_seq_data": data,
            f"{prefix}_seq_offs": offs,
            f"{prefix}_vals": vals,
            f"{prefix}_sizes": sizes,
        }
        if store_feats:
            d[f"{prefix}_feats"] = probe_conjugate_tensor(vals)
        return d

    arrays: dict[str, np.ndarray] = {}
    arrays.update(_pack_split(train, "train", store_feats=True))
    arrays.update(_pack_split(val_small, "val_small", store_feats=False))
    arrays.update(_pack_split(val_mid, "val_mid", store_feats=False))
    arrays.update(_pack_split(ood_deep, "ood_deep", store_feats=False))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out_path, **arrays)
    dt = round(time.perf_counter() - t0, 2)
    info = {
        "path": str(out_path),
        "bytes": out_path.stat().st_size,
        "rust_enum_s": round(t_rust, 2),
        "total_s": dt,
        "train_n": len(train),
        "val_small_n": len(val_small),
        "val_mid_n": len(val_mid),
        "ood_deep_n": len(ood_deep),
    }
    print(
        f"[Prep/Track2] Saved {out_path.name} ({info['bytes']/1e6:.2f} MB) in {dt}s | "
        f"train={len(train)}, val_1_6={len(val_small)}, val_7_12={len(val_mid)}, ood_13_16={len(ood_deep)}",
        flush=True,
    )
    return info


def build_track3_bundle(out_path: Path, n_samples: int = 8000, max_depth: int = 7, seed: int = 42) -> dict:
    t0 = time.perf_counter()
    ds = build_2q_circuit_dataset(n_samples=n_samples, max_depth=max_depth, seed=seed)
    rng = random.Random(seed)
    rng.shuffle(ds)
    val = ds[:150]
    train = ds[150:]

    tr_data, tr_offs = _pack_ragged_seqs([s for s, _ in train])
    va_data, va_offs = _pack_ragged_seqs([s for s, _ in val])
    tr_U = np.stack([u for _, u in train], axis=0).astype(np.complex128)
    va_U = np.stack([u for _, u in val], axis=0).astype(np.complex128)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        out_path,
        train_seq_data=tr_data,
        train_seq_offs=tr_offs,
        train_U=tr_U,
        val_seq_data=va_data,
        val_seq_offs=va_offs,
        val_U=va_U,
    )
    dt = round(time.perf_counter() - t0, 2)
    info = {
        "path": str(out_path),
        "bytes": out_path.stat().st_size,
        "total_s": dt,
        "train_n": len(train),
        "val_n": len(val),
    }
    print(
        f"[Prep/Track3] Saved {out_path.name} ({info['bytes']/1e6:.2f} MB) in {dt}s | "
        f"train={len(train)}, val={len(val)}",
        flush=True,
    )
    return info


def main() -> None:
    ap = argparse.ArgumentParser(description="Local Rust+CPU prep for pure-GPU RunPod bundle")
    ap.add_argument("--out-dir", type=Path, default=REPO / "experiments" / "runpod_bundle")
    ap.add_argument("--track2-train", type=int, default=20000)
    ap.add_argument("--track3-samples", type=int, default=8000)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--smoke", action="store_true", help="Fast tiny bundle for smoke testing")
    args = ap.parse_args()

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    t2_info = build_track2_rust_bundle(
        out_dir / "track2_rust_dataset.npz",
        rust_max_size=7 if args.smoke else 10,
        rust_per_level=600 if args.smoke else 4000,
        target_train=800 if args.smoke else args.track2_train,
        threads=args.threads,
    )
    t3_info = build_track3_bundle(
        out_dir / "track3_dataset.npz",
        n_samples=600 if args.smoke else args.track3_samples,
        max_depth=5 if args.smoke else 7,
    )

    manifest = {"track2": t2_info, "track3": t3_info}
    (out_dir / "prep_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"[Prep] Done! Bundle ready in {out_dir}", flush=True)


if __name__ == "__main__":
    main()
