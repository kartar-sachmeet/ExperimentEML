"""Full Free Local Rust + Radeon FP32 Collation of the 2-Hour RTX 4090 Harvest."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import time

import mpmath as mp
import numpy as np
import torch

REPO = Path(__file__).resolve().parent.parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml.dag_formula_hunter import DagMacroFormulaHunter, hunt_formula_bestfirst
from eml.law_proposer import resolve_device
from eml.quantum_track3 import (
    QuantumGateExpansionNet,
    _grover_2d_succ_mp,
    classic_2q_benchmarks,
    synthesize_2q_unitary_neural,
)
from experiments.runpod_collate_local import collate_track1, collate_track2


def eval_hunter_ckpt(ckpt_path: Path, ds_path: Path, dev: torch.device, tag: str, eval_n: int = 50) -> dict:
    npz = np.load(ds_path)
    ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    cfg = ck["config"]
    model = DagMacroFormulaHunter(
        d_model=cfg["d_model"], n_heads=cfg["n_heads"], n_layers=cfg["n_layers"],
        dropout=0.0, use_exec=True,
    )
    model.load_state_dict(ck["model_state_dict"])
    model.to(dev).eval()
    res_map = {}
    for sp in ("val_small", "val_mid", "ood_deep"):
        vals = npz[f"{sp}_vals"][:eval_n]
        sizes = npz[f"{sp}_sizes"][:eval_n]
        t0 = time.perf_counter()
        solved, cands = 0, []
        mx = 18 if sp == "ood_deep" else 16
        for i in range(len(vals)):
            r = hunt_formula_bestfirst(
                model, vals[i], budget=100, max_dag_tokens=mx,
                hole_policy="min_entropy", length_norm=1.0, top_m_per_hole=4,
                allow_y=True, use_y=True, prune_dead=True, device=dev,
            )
            if r.solved:
                solved += 1
                cands.append(r.candidates_tried)
        pct = round(100.0 * solved / len(vals), 1)
        med = round(float(np.median(cands)), 1) if cands else None
        dt = round(time.perf_counter() - t0, 2)
        res_map[sp] = {
            "n": len(vals), "solved": solved, "solve_pct": pct,
            "median_candidates": med, "mean_raw_size": round(float(np.mean(sizes)), 2), "elapsed_s": dt,
        }
        print(f"[Collate/{tag}] [{sp:9s}] solved={solved}/{len(vals)} ({pct:5.1f}%) | med={med} | {dt}s", flush=True)
    model.to("cpu")
    if dev.type == "cuda":
        torch.cuda.empty_cache()
    return res_map


def main() -> None:
    base = REPO / "experiments" / "runpod_2h_final"
    dev = resolve_device("auto")
    print(f"[Final Local Collation] Device={dev}", flush=True)

    # 1. Track 1: Screen ALL 100,254 raw candidates via 490x Rust!
    t1 = collate_track1(base / "runpod_out")

    # 2. Track 2 Hour-2 Balanced d=384x6 & XL d=512x8 on runpod_bundle_v2
    ds_v2 = REPO / "experiments" / "runpod_bundle_v2" / "track2_rust_dataset.npz"
    print("\n--- Track 2 Hour-2 Balanced d=384x6 (18.3M) ---", flush=True)
    t2_bal_384 = eval_hunter_ckpt(base / "runpod_out_h2/checkpoints/track2_dag_hunter_gpu.pt", ds_v2, dev, "Track2-Bal-384", 50)

    print("\n--- Track 2 Hour-2 Balanced XL d=512x8 (40.9M) ---", flush=True)
    t2_bal_xl = eval_hunter_ckpt(base / "runpod_out_h2/checkpoints/track2_dag_hunter_xl_gpu.pt", ds_v2, dev, "Track2-Bal-XL", 50)

    # 3. Track 3 Hour-2 Ultra-Deep Grover (L=100, 220) + XL d=512x8 GateNet
    print("\n--- Track 3 Hour-2 Ultra-Deep Grover + XL GateNet ---", flush=True)
    g_h2_raw = json.loads((base / "runpod_out_h2/track3_h2_grover_raw.json").read_text())
    g_h2_cert = {}
    for name, item in g_h2_raw.items():
        al = [mp.mpf(float(x)) for x in item["alphas_rad"]]
        be = [mp.mpf(float(x)) for x in item["betas_rad"]]
        grid = np.geomspace(item["lam_min"], 1.0, 100)
        ps = [float(_grover_2d_succ_mp(mp.mpf(float(lv)), al, be, dps=40)) for lv in grid]
        mn = round(100.0 * min(ps), 3)
        av = round(100.0 * float(np.mean(ps)), 3)
        g_h2_cert[name] = {"lam_min": item["lam_min"], "L": item["L"], "certified_min_p_pct": mn, "certified_mean_p_pct": av}
        print(f"[Collate/Track3-H2/Grover] {name:16s} min_P={mn:.2f}% (mean {av:.2f}%)", flush=True)

    ck3 = torch.load(base / "runpod_out_h2/checkpoints/track3_gate_net_xl_gpu.pt", map_location="cpu", weights_only=False)
    cfg3 = ck3["config"]
    m3 = QuantumGateExpansionNet(d_model=cfg3["d_model"], n_heads=cfg3["n_heads"], n_layers=cfg3["n_layers"], dropout=0.0)
    m3.load_state_dict(ck3["model_state_dict"])
    m3.to(dev).eval()
    npz3 = np.load(REPO / "experiments" / "runpod_bundle_v2" / "track3_dataset.npz")
    val_U = npz3["val_U"][:80]
    solved3 = sum(1 for i in range(len(val_U)) if synthesize_2q_unitary_neural(m3, val_U[i], budget=100, max_depth=8, top_k=5, device=dev).solved)
    classic3 = {}
    for cname, (U_tgt, allowed) in classic_2q_benchmarks().items():
        r = synthesize_2q_unitary_neural(m3, U_tgt, allowed_gate_names=allowed, budget=150, max_depth=9, top_k=6, device=dev)
        classic3[cname] = {"solved": r.solved, "depth": r.depth, "gates": list(r.gates)}
    pct3 = round(100.0 * solved3 / len(val_U), 1)
    c_ok = sum(1 for v in classic3.values() if v["solved"])
    print(f"[Collate/Track3-XL/GateNet] unseen={solved3}/{len(val_U)} ({pct3:.1f}%) | classic={c_ok}/{len(classic3)}", flush=True)

    summary = {
        "pod_id": "f3vfep79ilxllt",
        "uptime_s": 6967,
        "approx_cost_usd": round(6967 / 3600.0 * 0.89, 2),
        "track1_100k_rust_screen": t1,
        "track2_h2_balanced_d384": t2_bal_384,
        "track2_h2_balanced_xl_d512": t2_bal_xl,
        "track3_h2_grover_cert": g_h2_cert,
        "track3_h2_gatenet_xl": {"val_unseen_n": len(val_U), "val_unseen_solved": solved3, "val_unseen_pct": pct3, "classic": classic3},
    }
    out_p = base / "final_2h_collation_summary.json"
    out_p.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"\n[DONE] Saved full 2-hour collation report -> {out_p}", flush=True)


if __name__ == "__main__":
    main()
