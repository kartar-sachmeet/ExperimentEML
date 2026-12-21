"""Pure-GPU RunPod Worker — Track 2 (2-Hour Maximum-Output Scaled DagMacroFormulaHunter).

ZERO dataset generation and ZERO CPU best-first search on RunPod!
Uses our 130x Rust `dag_macro_subgoals_batch` kernel + TF32 on RTX 4090 to train:
  - Stage 2A: `DagMacroFormulaHunter+BidirectionalMacroSubgoals` (`d=384, L=6, H=8`, ~13M params)
    for 25,000 steps (`batch=128`) with checkpoints every 5,000 steps.
  - Stage 2B (if budget remains within `--max-minutes`): XL `DagMacroFormulaHunter` (`d=512, L=8, H=8`,
    ~28M params) trained in 5,000-step waves until the time budget completes!

All best-first exact formula recovery runs locally for free via `runpod_collate_local.py`.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml.dag_formula_hunter import DagMacroFormulaHunter, train_dag_formula_hunter
from eml.law_proposer import resolve_device


def _unpack_ragged(data: np.ndarray, offs: np.ndarray) -> list[tuple[int, ...]]:
    return [tuple(int(x) for x in data[offs[i] : offs[i + 1]]) for i in range(len(offs) - 1)]


def _train_staged_model(
    tag: str,
    d_model: int,
    n_heads: int,
    n_layers: int,
    total_steps: int,
    chunk_steps: int,
    batch_size: int,
    base_lr: float,
    train_seqs: list[tuple[int, ...]],
    train_feats: np.ndarray,
    train_vals: np.ndarray,
    ckpt_path: Path,
    dev: torch.device,
    deadline: float,
    seed: int,
) -> dict:
    model = DagMacroFormulaHunter(
        d_model=d_model, n_heads=n_heads, n_layers=n_layers,
        dropout=0.05, use_exec=True,
    )
    n_params = sum(p.numel() for p in model.parameters())
    done_steps = 0
    if ckpt_path.exists():
        try:
            ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
            if ck.get("config", {}).get("d_model") == d_model and ck.get("config", {}).get("n_layers") == n_layers:
                model.load_state_dict(ck["model_state_dict"])
                done_steps = int(ck.get("done_steps", 0))
                print(f"[GPU/Track2/{tag}] Resumed from step {done_steps}!", flush=True)
        except Exception:
            pass

    t0 = time.perf_counter()
    last_stats: dict = {}
    wave = 0
    while done_steps < total_steps and time.perf_counter() < deadline:
        wave += 1
        step_now = min(chunk_steps, total_steps - done_steps)
        # Smooth cosine decay across waves
        frac = done_steps / max(1, total_steps)
        lr_now = base_lr * (0.1 + 0.9 * 0.5 * (1.0 + np.cos(np.pi * frac)))
        t_w = time.perf_counter()
        last_stats = train_dag_formula_hunter(
            model, train_seqs, train_feats, probe_vals=train_vals,
            steps=step_now, batch_size=batch_size, lr=float(lr_now),
            allow_y=True, use_y=True, device=dev, seed=seed + wave * 31,
        )
        done_steps += step_now
        torch.save({
            "model_state_dict": model.state_dict(),
            "config": {"d_model": d_model, "n_heads": n_heads, "n_layers": n_layers, "use_exec": True},
            "done_steps": done_steps,
            "train_stats": last_stats,
        }, ckpt_path)
        print(
            f"[GPU/Track2/{tag}] {done_steps}/{total_steps} steps ({n_params/1e6:.2f}M params) | "
            f"wave={time.perf_counter()-t_w:.1f}s | lr={lr_now:.2e} | "
            f"loss {last_stats['first_loss']:.4f} -> {last_stats['final_loss']:.4f} | saved {ckpt_path.name}",
            flush=True,
        )

    model.to("cpu")
    if dev.type == "cuda":
        torch.cuda.empty_cache()

    return {
        "tag": tag,
        "params": n_params,
        "done_steps": done_steps,
        "elapsed_s": round(time.perf_counter() - t0, 1),
        "last_stats": last_stats,
        "checkpoint": str(ckpt_path),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Pure-GPU RunPod Track 2 (2-Hour Push)")
    ap.add_argument("--bundle-dir", type=Path, default=REPO / "experiments" / "runpod_bundle")
    ap.add_argument("--out-dir", type=Path, default=REPO / "runpod_out")
    ap.add_argument("--steps-384", type=int, default=25000)
    ap.add_argument("--steps-512", type=int, default=25000)
    ap.add_argument("--chunk-steps", type=int, default=5000)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--max-minutes", type=float, default=105.0)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--device", type=str, default="auto")
    args = ap.parse_args()

    dev = resolve_device(args.device)
    if dev.type == "cuda":
        torch.set_float32_matmul_precision("high")
        if getattr(torch.version, "hip", None) is None:
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.backends.cudnn.allow_tf32 = True

    t0 = time.perf_counter()
    deadline = t0 + (0.5 if args.smoke else args.max_minutes) * 60.0
    ds_path = args.bundle_dir / "track2_rust_dataset.npz"
    if not ds_path.exists():
        raise FileNotFoundError(f"Missing prebuilt Rust dataset {ds_path}")

    npz = np.load(ds_path)
    train_seqs = _unpack_ragged(npz["train_seq_data"], npz["train_seq_offs"])
    train_feats = npz["train_feats"]
    train_vals = npz["train_vals"]
    print(f"[GPU/Track2] Loaded Rust dataset ({len(train_seqs):,} train circuits) in {time.perf_counter()-t0:.2f}s | dev={dev}", flush=True)

    ckpt_dir = args.out_dir / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    stages = []
    if args.smoke:
        stages.append(_train_staged_model(
            "smoke", 64, 4, 2, 40, 40, 16, 1.5e-3,
            train_seqs, train_feats, train_vals,
            ckpt_dir / "track2_dag_hunter_gpu.pt", dev, deadline, seed=42,
        ))
    else:
        # Stage 2A: Strong 13M-param d=384, L=6 hunter (25k steps)
        stages.append(_train_staged_model(
            "d384x6", 384, 8, 6, args.steps_384, args.chunk_steps, args.batch_size, 1.0e-3,
            train_seqs, train_feats, train_vals,
            ckpt_dir / "track2_dag_hunter_gpu.pt", dev, deadline, seed=42,
        ))
        # Stage 2B: XL 28M-param d=512, L=8 hunter if budget remains!
        if time.perf_counter() < deadline - 120.0:
            stages.append(_train_staged_model(
                "d512x8_XL", 512, 8, 8, args.steps_512, args.chunk_steps, args.batch_size, 7.0e-4,
                train_seqs, train_feats, train_vals,
                ckpt_dir / "track2_dag_hunter_xl_gpu.pt", dev, deadline, seed=1042,
            ))

    summary = {
        "device": str(dev),
        "train_n": len(train_seqs),
        "total_elapsed_s": round(time.perf_counter() - t0, 1),
        "stages": stages,
    }
    (args.out_dir / "track2_gpu_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"[GPU/Track2] Complete in {(time.perf_counter()-t0)/60:.1f}m!", flush=True)


if __name__ == "__main__":
    main()
