"""Pure-GPU RunPod Worker — Track 1 (2-Hour Maximum-Output Deep DAG+Macro Law Proposers).

ZERO CPU probing, ZERO novelty loops, ZERO Lean proofs on RunPod!
Continuously trains scaled `DagMacroExpansionDiffusion` & `DagMacroLawProposer` (`d=384, L=8`,
TF32-accelerated on RTX 4090 + 52x Rust `dag_law_parse_batch`) seeded from our 358 Lean-4-proved
laws across multi-round waves until `--max-minutes` expires, checkpointing every round and
streaming tens of thousands of raw deep DAG+macro candidate laws to `runpod_out/track1_raw_candidates.jsonl`.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import random
import sys
import time

import torch

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml.dag_expansion_diffusion import (
    DagMacroExpansionDiffusion,
    EXP_HOLE_ID,
    allowed_tokens_for_hole,
    collate_partial_dag_laws,
    expand_multiple_dag_holes,
    parse_partial_dag_law,
    train_dag_expansion_diffusion,
)
from eml.dag_macros import (
    DAG_TOK2ID,
    DAG_VOCAB,
    DagMacroLawProposer,
    build_dag_training_sequences,
    encode_dag_law,
    sample_dag_candidates,
    synthesize_deep_dag_macro_laws,
    train_dag_proposer,
)
from eml.law_proposer import LawBook, canonical_law_key, resolve_device


@torch.no_grad()
def _gpu_batch_sample_diffusion_raw(
    model: DagMacroExpansionDiffusion,
    dom_tok: str,
    n_samples: int,
    max_dag_tokens: int,
    temperature: float,
    device: torch.device,
    seed: int,
) -> list[list[str]]:
    """Pure GPU parallel MC unmasking returning raw DAG token lists (NO CPU decode/probe!)."""
    model.eval()
    torch.manual_seed(seed)
    dom_id = DAG_TOK2ID[dom_tok]
    states: list[tuple[int, ...]] = [(dom_id, EXP_HOLE_ID) for _ in range(n_samples)]
    completed: list[list[str]] = []

    for _step in range(max_dag_tokens):
        active_idx = [i for i, s in enumerate(states) if EXP_HOLE_ID in s]
        if not active_idx:
            break
        parsed_b = [parse_partial_dag_law(states[i]) for i in active_idx]
        bt = collate_partial_dag_laws(parsed_b, device)
        logits = model(
            bt["toks"], bt["depth"], bt["role"], bt["side"],
            bt["scope"], bt["path"], bt["rel"], bt["active"],
        )
        for bi, s_idx in enumerate(active_idx):
            parsed = parsed_b[bi]
            seq = states[s_idx]
            scored = []
            for h_idx in parsed.hole_indices:
                allowed = allowed_tokens_for_hole(parsed, h_idx, max_tokens=max_dag_tokens)
                row = logits[bi, h_idx] / max(temperature, 1e-3)
                vals = torch.tensor([float(row[aid].item()) for aid in allowed], dtype=torch.float32)
                probs = torch.softmax(vals, dim=-1)
                ent = float(-(probs * torch.log(probs.clamp_min(1e-9))).sum().item())
                scored.append((ent, h_idx, allowed, probs))
            scored.sort(key=lambda x: x[0])
            k_unmask = max(1, (len(scored) + 1) // 2)
            repl = {}
            for _, h_idx, allowed, probs in scored[:k_unmask]:
                pick = int(torch.multinomial(probs, 1).item())
                repl[h_idx] = allowed[pick]
            nxt = expand_multiple_dag_holes(seq, repl)
            states[s_idx] = nxt
            if EXP_HOLE_ID not in nxt:
                completed.append([DAG_VOCAB[t] for t in nxt])
    return completed


def _load_merged_book() -> LawBook:
    book = LawBook.from_rules_json(REPO / "laws" / "rules_n6_xy.json")
    for name in ("rules_proposed_lean.json", "rules_overnight_lean.json"):
        p = REPO / "laws" / name
        if p.exists():
            eb = LawBook.from_rules_json(p)
            for e in eb.all_entries:
                k = canonical_law_key(e.lhs, e.rhs)
                if k not in book._keys:
                    book.seed_entries.append(e)
                    book._keys.add(k)
    return book


def main() -> None:
    ap = argparse.ArgumentParser(description="Pure-GPU RunPod Track 1 (2-Hour Push)")
    ap.add_argument("--out-dir", type=Path, default=REPO / "runpod_out")
    ap.add_argument("--d-model", type=int, default=384)
    ap.add_argument("--n-layers", type=int, default=8)
    ap.add_argument("--n-heads", type=int, default=8)
    ap.add_argument("--diff-epochs", type=int, default=35)
    ap.add_argument("--ar-epochs", type=int, default=35)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--samples-per-round", type=int, default=2048)
    ap.add_argument("--max-minutes", type=float, default=105.0)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--device", type=str, default="auto")
    args = ap.parse_args()

    if args.smoke:
        args.d_model, args.n_layers, args.n_heads = 64, 2, 4
        args.diff_epochs, args.ar_epochs, args.batch_size, args.samples_per_round = 2, 2, 32, 32
        args.max_minutes = 0.5

    dev = resolve_device(args.device)
    if dev.type == "cuda":
        torch.set_float32_matmul_precision("high")
        if getattr(torch.version, "hip", None) is None:
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.backends.cudnn.allow_tf32 = True

    t0 = time.perf_counter()
    deadline = t0 + args.max_minutes * 60.0
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir = args.out_dir / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    book = _load_merged_book()
    syn = synthesize_deep_dag_macro_laws(book, target_min_size=10, target_max_size=20, limit=60 if args.smoke else 1200, seed=42)
    seqs = build_dag_training_sequences(book, include_xy_swap=True, include_macro_augment=True, seed=42)
    seen_t = {tuple(s) for s in seqs}
    for cand in syn:
        ids = encode_dag_law(cand.lhs, cand.rhs, cand.dom_tok, use_let=True)
        t = tuple(ids)
        if t not in seen_t:
            seen_t.add(t)
            seqs.append(ids)
    print(f"[GPU/Track1] Device={dev} | seed_book={len(book.all_entries)} + syn={len(syn)} -> {len(seqs)} DAG seqs | budget={args.max_minutes:.0f}m", flush=True)

    diff_ckpt = ckpt_dir / "track1_dag_diffusion_gpu.pt"
    ar_ckpt = ckpt_dir / "track1_dag_ar_gpu.pt"
    diff_model = DagMacroExpansionDiffusion(
        d_model=args.d_model, n_heads=args.n_heads, n_layers=args.n_layers, dropout=0.05
    )
    ar_model = DagMacroLawProposer(
        d_model=args.d_model, n_heads=args.n_heads, n_layers=args.n_layers, dropout=0.05
    )
    if diff_ckpt.exists():
        try:
            diff_model.load_state_dict(torch.load(diff_ckpt, map_location="cpu", weights_only=False)["model_state_dict"])
            print("[GPU/Track1] Resumed DagMacroExpansionDiffusion from checkpoint!", flush=True)
        except Exception:
            pass
    if ar_ckpt.exists():
        try:
            ar_model.load_state_dict(torch.load(ar_ckpt, map_location="cpu", weights_only=False)["model_state_dict"])
            print("[GPU/Track1] Resumed DagMacroLawProposer from checkpoint!", flush=True)
        except Exception:
            pass

    raw_out = args.out_dir / "track1_raw_candidates.jsonl"
    total_written = 0
    round_idx = 0
    last_d_stats: dict = {}
    last_a_stats: dict = {}

    while True:
        round_idx += 1
        t_r = time.perf_counter()
        lr_round = max(2e-4, 1.0e-3 * (0.85 ** (round_idx - 1)))

        # 1. Train & sample Diffusion model
        last_d_stats = train_dag_expansion_diffusion(
            diff_model, seqs, epochs=args.diff_epochs, batch_size=args.batch_size,
            lr=lr_round, device=dev, seed=42 + round_idx * 17,
        )
        torch.save({
            "model_state_dict": diff_model.state_dict(),
            "config": {"d_model": args.d_model, "n_heads": args.n_heads, "n_layers": args.n_layers},
            "round": round_idx,
            "stats": last_d_stats,
        }, diff_ckpt)

        chunk = max(16, args.samples_per_round // 6)
        round_written = 0
        with raw_out.open("a") as f:
            for idx, (dom, temp) in enumerate([
                ("<global>", 0.80), ("<global>", 0.95), ("<global>", 1.15),
                ("<real>", 0.80), ("<real>", 1.00), ("<pos_real>", 0.95),
            ]):
                tok_lists = _gpu_batch_sample_diffusion_raw(
                    diff_model, dom, n_samples=chunk, max_dag_tokens=28, temperature=temp,
                    device=dev, seed=1000 * round_idx + idx,
                )
                for tl in tok_lists:
                    f.write(json.dumps({"source": f"r{round_idx}_diff_{dom}_{temp}", "dag_tokens": tl}) + "\n")
                    round_written += 1
            f.flush()

        # Move diff_model to CPU to free VRAM for AR model
        diff_model.to("cpu")
        if dev.type == "cuda":
            torch.cuda.empty_cache()

        # 2. Train & save AR DAG+macro proposer
        last_a_stats = train_dag_proposer(
            ar_model, seqs, epochs=args.ar_epochs, batch_size=args.batch_size,
            lr=lr_round, device=dev, seed=77 + round_idx * 19,
        )
        torch.save({
            "model_state_dict": ar_model.state_dict(),
            "config": {"d_model": args.d_model, "n_heads": args.n_heads, "n_layers": args.n_layers},
            "round": round_idx,
            "stats": last_a_stats,
        }, ar_ckpt)
        ar_model.to("cpu")
        if dev.type == "cuda":
            torch.cuda.empty_cache()

        total_written += round_written
        elapsed_m = (time.perf_counter() - t0) / 60.0
        print(
            f"[GPU/Track1] Round {round_idx} done in {time.perf_counter()-t_r:.1f}s (total {elapsed_m:.1f}m) | "
            f"diff_loss={last_d_stats['final_loss']:.4f}, ar_loss={last_a_stats['final_loss']:.4f} | "
            f"+{round_written} raw (cum={total_written:,})",
            flush=True,
        )
        (args.out_dir / "track1_gpu_summary.json").write_text(json.dumps({
            "device": str(dev),
            "rounds_completed": round_idx,
            "elapsed_s": round(time.perf_counter() - t0, 1),
            "diffusion_stats": last_d_stats,
            "ar_stats": last_a_stats,
            "raw_candidates_dumped": total_written,
        }, indent=2) + "\n")

        if args.smoke or time.perf_counter() >= deadline:
            break

    print(f"[GPU/Track1] Finished {round_idx} rounds ({total_written:,} raw candidates) in {(time.perf_counter()-t0)/60:.1f}m!", flush=True)


if __name__ == "__main__":
    main()
