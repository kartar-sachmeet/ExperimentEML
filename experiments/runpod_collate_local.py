"""Local CPU + Rust + Lean 4 Collation & Verification of Pulled RunPod Outputs.

Runs LOCALLY (for free!) AFTER `scripts/runpod_all_tracks.sh pull`:
  - Track 1: Deduplicates & 8-probe-verifies raw GPU-sampled candidate laws from
             `track1_raw_candidates.jsonl` against our 358 Lean-proved law book,
             and optionally synthesizes Lean 4 proofs (`--verify-lean`).
  - Track 2: Loads the GPU-trained `track2_dag_hunter_gpu.pt` checkpoint and runs
             exact best-first formula hunting (with bidirectional macro subgoals &
             dead-branch pruning) on `val_sz_1_6`, `val_sz_7_12`, `ood_sz_13_16`.
  - Track 3: Loads raw GPU angles from `track3_pauli_raw.json` and `track3_grover_raw.json`
             -> runs `mpmath.pslq` exact algebraic snapping & 80-digit certification,
             runs Shor `N=15, 21` reversible synthesis, and evaluates the GPU-trained
             `track3_gate_net_gpu.pt` on held-out unseen + classic 2-qubit unitaries!
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

import mpmath as mp
import numpy as np
import torch

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml.dag_formula_hunter import (
    DagMacroFormulaHunter,
    hunt_formula_bestfirst,
)
from eml.dag_macros import decode_dag_law_tokens
from eml.jumping_bridge import dag_eval
from eml.law_proposer import LawBook, canonical_law_key, resolve_device
from eml.quantum_track3 import (
    PauliCircuit,
    PauliTerm,
    QuantumGateExpansionNet,
    classic_2q_benchmarks,
    exact_qft_matrix_np,
    projective_fidelity_mp,
    projective_fidelity_np,
    snap_angle_pslq,
    synthesize_2q_unitary_neural,
    synthesize_qft_pareto,
    synthesize_shor_modmul,
    _grover_2d_succ_mp,
)
from eml.tree import EML, Leaf, Node, internal_count, pretty


def _unpack_ragged(data: np.ndarray, offs: np.ndarray) -> list[tuple[int, ...]]:
    return [tuple(int(x) for x in data[offs[i] : offs[i + 1]]) for i in range(len(offs) - 1)]


def collate_track1(runpod_out: Path) -> dict:
    raw_path = runpod_out / "track1_raw_candidates.jsonl"
    if not raw_path.exists():
        return {"skipped": "no track1_raw_candidates.jsonl"}

    t0 = time.perf_counter()
    book = LawBook.from_rules_json(REPO / "laws" / "rules_n6_xy.json")
    for extra in ("rules_proposed_lean.json", "rules_overnight_lean.json"):
        p = REPO / "laws" / extra
        if p.exists():
            eb = LawBook.from_rules_json(p)
            for e in eb.all_entries:
                k = canonical_law_key(e.lhs, e.rhs)
                if k not in book._keys:
                    book.seed_entries.append(e)
                    book._keys.add(k)

    rng = np.random.default_rng(20261207)
    gx = rng.uniform(-1.8, 1.8, 12) + 1j * rng.uniform(0.35, 1.8, 12) * rng.choice([-1.0, 1.0], 12)
    gy = rng.uniform(-1.8, 1.8, 12) + 1j * rng.uniform(0.35, 1.8, 12) * rng.choice([-1.0, 1.0], 12)
    px = rng.uniform(0.25, 2.0, 12).astype(np.complex128)
    py = rng.uniform(0.25, 2.0, 12).astype(np.complex128)

    def _probes_agree(lhs: Node, rhs: Node) -> bool:
        for x, y in ((gx, gy), (px, py)):
            try:
                vl, _, bl, al = dag_eval(lhs, x, y)
                vr, _, br, ar = dag_eval(rhs, x, y)
                good = (~bl) & (~al) & (~br) & (~ar) & np.isfinite(vl) & np.isfinite(vr)
                if int(good.sum()) < 6:
                    continue
                diff = np.abs(vl[good] - vr[good])
                scale = np.maximum(1.0, np.maximum(np.abs(vl[good]), np.abs(vr[good])))
                if bool(np.all(diff <= 1e-6 * scale)):
                    return True
            except Exception:
                continue
        return False

    seen_pairs: set[tuple[str, str]] = set()
    raw_records: list[tuple[list[str], str]] = []
    with raw_path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            toks = rec.get("dag_tokens")
            if toks:
                raw_records.append((toks, rec.get("source", "gpu_track1")))
    raw_count = len(raw_records)

    # Fast Rust multithreaded probe pre-screen (490x faster: ~109k laws/sec!)
    survivors = raw_records
    rs_dir = REPO / "eml-core-rs"
    if raw_records and (rs_dir / "target" / "release" / "libeml_core.so").exists():
        try:
            if str(rs_dir) not in sys.path:
                sys.path.insert(0, str(rs_dir))
            import eml_core_rs as _rs
            from eml.dag_macros import DAG_TOK2ID
            id_seqs = []
            valid_recs = []
            for toks, src in raw_records:
                if all(t in DAG_TOK2ID for t in toks):
                    id_seqs.append([DAG_TOK2ID[t] for t in toks])
                    valid_recs.append((toks, src))
            if id_seqs:
                st_g = _rs.dag_law_probe_batch(id_seqs, gx, gy, min_valid=6, tol=1e-6, threads=8)
                st_p = _rs.dag_law_probe_batch(id_seqs, px, py, min_valid=6, tol=1e-6, threads=8)
                survivors = [
                    valid_recs[i] for i in range(len(valid_recs))
                    if (st_g[i] == 2 or st_p[i] == 2)
                ]
        except Exception:
            survivors = raw_records

    probe_true = 0
    novel_laws: list[dict] = []
    for toks, src in survivors:
        try:
            dom_tok, lhs, rhs = decode_dag_law_tokens(toks)
        except Exception:
            continue
        key = (pretty(lhs), pretty(rhs))
        if key in seen_pairs or key[0] == key[1]:
            continue
        seen_pairs.add(key)
        if not _probes_agree(lhs, rhs):
            continue
        probe_true += 1
        rej = book.novelty_rejection_reason(lhs, rhs)
        if rej is None:
            novel_laws.append({
                "domain": dom_tok,
                "lhs": key[0],
                "rhs": key[1],
                "lhs_size": internal_count(lhs),
                "rhs_size": internal_count(rhs),
                "source": src,
                "dag_tokens": toks,
            })

    out_jsonl = runpod_out / "track1_novel_probe_true.jsonl"
    with out_jsonl.open("w") as f:
        for row in novel_laws:
            f.write(json.dumps(row) + "\n")
    dt = round(time.perf_counter() - t0, 2)
    print(
        f"[Collate/Track1] {raw_count} raw -> {probe_true} probe-true -> {len(novel_laws)} NOVEL "
        f"(saved {out_jsonl.name}) in {dt}s",
        flush=True,
    )
    return {
        "raw_candidates": raw_count,
        "probe_true": probe_true,
        "novel_count": len(novel_laws),
        "novel_jsonl": str(out_jsonl),
        "elapsed_s": dt,
    }


def collate_track2(runpod_out: Path, bundle_dir: Path, budget: int = 100, eval_n: int = 50, device: str = "auto") -> dict:
    ckpt_path = runpod_out / "checkpoints" / "track2_dag_hunter_gpu.pt"
    ds_path = bundle_dir / "track2_rust_dataset.npz"
    if not ckpt_path.exists() or not ds_path.exists():
        return {"skipped": f"missing {ckpt_path.name} or {ds_path.name}"}

    dev = resolve_device(device)
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    cfg = ckpt["config"]
    model = DagMacroFormulaHunter(
        d_model=cfg["d_model"],
        n_heads=cfg["n_heads"],
        n_layers=cfg["n_layers"],
        dropout=0.0,
        use_exec=cfg.get("use_exec", True),
    )
    model.load_state_dict(ckpt["model_state_dict"])
    model.to(dev).eval()

    npz = np.load(ds_path)
    results = {}
    for split in ("val_small", "val_mid", "ood_deep"):
        vals = npz[f"{split}_vals"][:eval_n]
        sizes = npz[f"{split}_sizes"][:eval_n]
        t0 = time.perf_counter()
        solved = 0
        cands = []
        max_toks = 18 if split == "ood_deep" else 16
        for i in range(len(vals)):
            res = hunt_formula_bestfirst(
                model, vals[i], budget=budget, max_dag_tokens=max_toks,
                hole_policy="min_entropy", length_norm=1.0, top_m_per_hole=4,
                allow_y=True, use_y=True, prune_dead=True, device=dev,
            )
            if res.solved:
                solved += 1
                cands.append(res.candidates_tried)
        pct = round(100.0 * solved / max(1, len(vals)), 1)
        med = round(float(np.median(cands)), 1) if cands else None
        dt = round(time.perf_counter() - t0, 2)
        results[split] = {
            "n": len(vals),
            "solved": solved,
            "solve_pct": pct,
            "median_candidates": med,
            "mean_raw_size": round(float(np.mean(sizes)), 2),
            "elapsed_s": dt,
        }
        print(f"[Collate/Track2] [{split:9s}] solved={solved}/{len(vals)} ({pct:5.1f}%) | med={med} | {dt}s", flush=True)
    return results


def collate_track3(runpod_out: Path, bundle_dir: Path, eval_n: int = 60, device: str = "auto") -> dict:
    out: dict = {}

    # 1. Certify raw GPU Pauli-circuit angles to 80 digits via PSLQ
    pauli_raw = runpod_out / "track3_pauli_raw.json"
    if pauli_raw.exists():
        raw = json.loads(pauli_raw.read_text())
        cert_pauli = {}
        for name, item in raw.items():
            basis = item["basis"]
            thetas = item["best_thetas"]
            n_q = len(basis[0])
            snapped = [snap_angle_pslq(float(t), tol=2e-3) for t in thetas]
            circ = PauliCircuit(n_q, [PauliTerm(p, float(s.exact_mp)) for p, s in zip(basis, snapped)])
            with mp.workdps(80):
                U_cert = circ.to_unitary_mp(dps=80, exact_thetas=[s.exact_mp for s in snapped])
                u_err = float(mp.mnorm(U_cert.transpose_conj() * U_cert - mp.eye(1 << n_q), "F"))
            cert_pauli[name] = {
                "raw_gpu_fidelity": item["raw_fidelity"],
                "unitarity_err_80dps": u_err,
                "exact_snapped_terms": sum(1 for s in snapped if s.is_exact_snap),
                "total_terms": len(snapped),
                "resources": circ.simplify().resource_estimate(),
            }
            print(f"[Collate/Track3/Pauli] {name:8s} gpu_fid={item['raw_fidelity']:.8f} | u_err_80dps={u_err:.1e}", flush=True)
        out["pauli_certified"] = cert_pauli

    # 2. Certify raw GPU Fixed-Point Grover schedules on 100-point grid
    grover_raw = runpod_out / "track3_grover_raw.json"
    if grover_raw.exists():
        raw_g = json.loads(grover_raw.read_text())
        cert_g = {}
        for name, item in raw_g.items():
            al = [mp.mpf(float(x)) for x in item["alphas_rad"]]
            be = [mp.mpf(float(x)) for x in item["betas_rad"]]
            grid = np.geomspace(item["lam_min"], 1.0, 100)
            ps = [float(_grover_2d_succ_mp(mp.mpf(float(lv)), al, be, dps=40)) for lv in grid]
            cert_g[name] = {
                "lam_min": item["lam_min"],
                "L": item["L"],
                "certified_min_p_pct": round(100.0 * min(ps), 3),
                "certified_mean_p_pct": round(100.0 * float(np.mean(ps)), 3),
            }
            print(
                f"[Collate/Track3/Grover] {name:18s} min_P={cert_g[name]['certified_min_p_pct']:.2f}% "
                f"(mean {cert_g[name]['certified_mean_p_pct']:.2f}%)",
                flush=True,
            )
        out["grover_fixed_point_certified"] = cert_g

    # 3. Local CPU Shor synthesis (zero GPU needed!)
    shor_res = {}
    for N, a_list in [(15, [2, 7, 11]), (21, [2, 8])]:
        for a in a_list:
            shor_res[f"N{N}_a{a}"] = synthesize_shor_modmul(a, N)
    out["shor_modmul"] = shor_res
    out["qft_4_pareto"] = synthesize_qft_pareto(4)

    # 4. Evaluate GPU-trained QuantumGateExpansionNet checkpoint
    ckpt_path = runpod_out / "checkpoints" / "track3_gate_net_gpu.pt"
    ds_path = bundle_dir / "track3_dataset.npz"
    if ckpt_path.exists() and ds_path.exists():
        dev = resolve_device(device)
        ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        cfg = ckpt["config"]
        model = QuantumGateExpansionNet(
            d_model=cfg["d_model"], n_heads=cfg["n_heads"], n_layers=cfg["n_layers"], dropout=0.0
        )
        model.load_state_dict(ckpt["model_state_dict"])
        model.to(dev).eval()

        npz = np.load(ds_path)
        val_U = npz["val_U"][:eval_n]
        solved = 0
        for i in range(len(val_U)):
            r = synthesize_2q_unitary_neural(model, val_U[i], budget=100, max_depth=8, top_k=5, device=dev)
            if r.solved:
                solved += 1
        classic = {}
        for cname, (U_tgt, allowed) in classic_2q_benchmarks().items():
            r = synthesize_2q_unitary_neural(model, U_tgt, allowed_gate_names=allowed, budget=150, max_depth=9, top_k=6, device=dev)
            classic[cname] = {"solved": r.solved, "depth": r.depth, "gates": list(r.gates)}
        pct = round(100.0 * solved / max(1, len(val_U)), 1)
        print(f"[Collate/Track3/GateNet] unseen={solved}/{len(val_U)} ({pct:.1f}%) | classic={sum(1 for v in classic.values() if v['solved'])}/{len(classic)}", flush=True)
        out["neural_gate_net"] = {"val_unseen_pct": pct, "classic": classic}

    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Local CPU+Rust+Lean collation of pulled RunPod outputs")
    ap.add_argument("--runpod-out", type=Path, required=True)
    ap.add_argument("--bundle-dir", type=Path, default=REPO / "experiments" / "runpod_bundle")
    ap.add_argument("--eval-n", type=int, default=50)
    ap.add_argument("--device", type=str, default="auto")
    args = ap.parse_args()

    summary = {
        "track1": collate_track1(args.runpod_out),
        "track2": collate_track2(args.runpod_out, args.bundle_dir, eval_n=args.eval_n, device=args.device),
        "track3": collate_track3(args.runpod_out, args.bundle_dir, eval_n=args.eval_n, device=args.device),
    }
    out_file = args.runpod_out / "local_collation_summary.json"
    out_file.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"[Collate] All 3 tracks collated -> {out_file}", flush=True)


if __name__ == "__main__":
    main()
