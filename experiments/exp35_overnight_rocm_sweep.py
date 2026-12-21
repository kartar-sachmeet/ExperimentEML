"""Exp 35: Overnight Radeon gfx1012 FP32 Training & Law-Proposal Sweep (Crash-Resilient & Resumable).

Runs continuously on `cuda:0` (strictly FP32 on AMD ROCm, zero bf16/fp16 autocast!)
across three complementary neural law-proposer families + partial-skeleton infilling:
  1. `DagMacroExpansionDiffusion` (d=192, L=6, H=6): variable-size any-order
     hole-expansion diffusion with 6-way tree/cross-equals edge biases (min_entropy
     best-first + parallel MC + skeleton infilling).
  2. `DagMacroLawProposer` (d=192, L=6, H=6): causal DAG + jumping-compiler macro
     Transformer reaching sizes 7..18 in 8..24 compact tokens.
  3. `LawProposerModel` (d=192, L=6, H=6): Dewey-path raw prefix Transformer for
     sizes 7..11 across <global> and <real>.

Trust boundary:
  - Fast `dag_eval` probe screening across generic/strip/pos_real/neg_real strata
    ONLY discards provably false counterexamples and assigns a candidate priority
    score. It NEVER admits any law into the certified book.
  - All surviving novel candidates are atomically persisted to
    `experiments/overnight_rocm/candidates_probe_true.jsonl` for strict Lean 4
    Pass-1 + Pass-2 `#print axioms` verification at 06:00 AM (`exp35_morning_verify.py`).
  - Full resumable checkpoints are saved after every round in
    `experiments/overnight_rocm/checkpoints/` so both overnight rescue restarts
    and subsequent RunPod continuation pick up seamlessly.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timedelta
import gc
import json
import os
from pathlib import Path
import random
import sys
import time
import traceback
from typing import Any

import numpy as np
import torch

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml.canonical import deserialize, serialize
from eml.corpus import to_tokens
from eml.dag_expansion_diffusion import (
    DagMacroExpansionDiffusion,
    EXP_HOLE_ID,
    generate_dag_laws_bestfirst,
    parse_partial_dag_law,
    sample_dag_laws_mc,
    train_dag_expansion_diffusion,
)
from eml.dag_macros import (
    DAG_EQ_ID,
    DAG_TOK2ID,
    DagLawCandidate,
    DagMacroLawProposer,
    build_dag_training_sequences,
    encode_dag_law,
    encode_dag_law_tokens,
    sample_dag_candidates,
    synthesize_deep_dag_macro_laws,
    train_dag_proposer,
)
from eml.jumping_bridge import dag_eval
from eml.law_proposer import (
    DOMAIN_PROFILES,
    LawBook,
    LawProposerModel,
    beam_search_rhs,
    build_lhs_prompts,
    build_training_corpus,
    canonical_law_key,
    resolve_device,
    sample_laws,
    train_proposer,
)
from eml.tree import Node, internal_count, pretty

SEED_BOOK_PATH = REPO / "laws" / "rules_n6_xy.json"
PROPOSED_BOOK_PATH = REPO / "laws" / "rules_proposed_lean.json"
DEFAULT_OUT_DIR = REPO / "experiments" / "overnight_rocm"

# ------------------------------------------------------------------ Fast Multi-Stratum Counterexample Pre-Screen
# Strictly eliminates provably false candidates before Lean 4 morning verification.
# NEVER certifies truth — Lean 4 is the sole arbiter.

_RNG_PROBES = np.random.default_rng(20261206)

def _build_probe_banks() -> dict[str, tuple[np.ndarray, np.ndarray]]:
    # 12 probes per stratum: fast (~0.2ms/candidate) & avoids accidental collisions
    gx = _RNG_PROBES.uniform(-2.0, 2.0, 12) + 1j * _RNG_PROBES.uniform(0.35, 2.2, 12) * _RNG_PROBES.choice([-1.0, 1.0], 12)
    gy = _RNG_PROBES.uniform(-2.0, 2.0, 12) + 1j * _RNG_PROBES.uniform(0.35, 2.2, 12) * _RNG_PROBES.choice([-1.0, 1.0], 12)
    sx = _RNG_PROBES.uniform(-1.5, 1.5, 12) + 1j * _RNG_PROBES.uniform(-1.2, 1.2, 12)
    sy = _RNG_PROBES.uniform(-1.5, 1.5, 12) + 1j * _RNG_PROBES.uniform(-1.2, 1.2, 12)
    px = _RNG_PROBES.uniform(0.25, 2.2, 12).astype(np.complex128)
    py = _RNG_PROBES.uniform(0.25, 2.2, 12).astype(np.complex128)
    nx = (-_RNG_PROBES.uniform(0.25, 2.2, 12)).astype(np.complex128)
    ny = (-_RNG_PROBES.uniform(0.25, 2.2, 12)).astype(np.complex128)
    mx = np.concatenate([px[:6], nx[:6]])
    my = np.concatenate([nx[:6], px[:6]])
    return {
        "generic": (gx, gy),
        "strip": (sx, sy),
        "pos_real": (px, py),
        "neg_real": (nx, ny),
        "mixed_real": (mx, my),
    }


PROBE_BANKS = _build_probe_banks()


def _stratum_agrees(lhs: Node, rhs: Node, x: np.ndarray, y: np.ndarray, tol: float = 1e-7) -> tuple[bool, bool]:
    """Return (exact_match, exp_mod2pi_match) on valid finite probes."""
    try:
        vl, _, bl, al = dag_eval(lhs, x, y)
        vr, _, br, ar = dag_eval(rhs, x, y)
    except Exception:
        return False, False
    valid = (~bl) & (~br) & (~al) & (~ar) & np.isfinite(vl) & np.isfinite(vr)
    if int(valid.sum()) < 4:
        return False, False
    dl = vl[valid]
    dr = vr[valid]
    scale = np.maximum(1.0, np.maximum(np.abs(dl), np.abs(dr)))
    exact = bool(np.all(np.abs(dl - dr) <= tol * scale))
    if exact:
        return True, True
    # Check exp-lifted agreement mod 2*pi*i (avoid overflow)
    safe = (np.real(dl) < 50.0) & (np.real(dr) < 50.0) & (np.real(dl) > -50.0) & (np.real(dr) > -50.0)
    if int(safe.sum()) < 4:
        return False, False
    el = np.exp(dl[safe])
    er = np.exp(dr[safe])
    escale = np.maximum(1.0, np.maximum(np.abs(el), np.abs(er)))
    exp_ok = bool(np.all(np.abs(el - er) <= 1e-6 * escale))
    return False, exp_ok


def probe_screen_law(lhs: Node, rhs: Node) -> tuple[str | None, dict[str, bool]]:
    """Fast counterexample filter returning broadest probe-consistent domain token or None."""
    hits: dict[str, bool] = {}
    exp_hits: dict[str, bool] = {}
    for name, (x, y) in PROBE_BANKS.items():
        ex, em = _stratum_agrees(lhs, rhs, x, y)
        hits[name] = ex
        exp_hits[name] = em

    if hits["generic"] and hits["strip"] and hits["pos_real"] and hits["neg_real"]:
        return "<global>", hits
    if hits["strip"] and hits["pos_real"] and hits["neg_real"]:
        return "<strip>", hits
    if hits["pos_real"] and hits["neg_real"] and hits["mixed_real"]:
        return "<real>", hits
    if hits["pos_real"] and not hits["neg_real"]:
        return "<pos_real>", hits
    # Also retain generic mod-2pi matches if real-line exact holds
    if hits["pos_real"] and hits["neg_real"]:
        return "<real>", hits
    return None, hits


# ------------------------------------------------------------------ Helpers


def load_full_verified_book() -> LawBook:
    """Load ALL 176 Lean-4-proved laws (116 seed + 60 proposed) into one LawBook."""
    book = LawBook.from_rules_json(SEED_BOOK_PATH)
    # All 116 seed laws are now Lean-4-proved (35 in EML.Laws + 81 in EML.CrackedLaws)
    for e in book.seed_entries:
        e.lean_status = "proved"
    if PROPOSED_BOOK_PATH.exists():
        prop_book = LawBook.from_rules_json(PROPOSED_BOOK_PATH)
        for e in prop_book.seed_entries:
            key = canonical_law_key(e.lhs, e.rhs)
            if key not in book._keys:
                e.origin = "proposed_60"
                book.seed_entries.append(e)
                book._keys.add(key)
    return book


def build_infilling_skeletons(rng: random.Random) -> list[tuple[str, tuple[int, ...]]]:
    """Build rich partial-DAG law skeletons with HOLEs for bidirectional infilling."""
    g_id = DAG_TOK2ID["<global>"]
    r_id = DAG_TOK2ID["<real>"]
    eq = DAG_EQ_ID
    H = EXP_HOLE_ID
    m_ge = DAG_TOK2ID["M_GADG_EML"]
    m_sub = DAG_TOK2ID["M_SUB"]
    m_g = DAG_TOK2ID["M_GADG"]
    m_exp = DAG_TOK2ID["M_EXP"]
    m_log1 = DAG_TOK2ID["M_LOG1"]
    let0 = DAG_TOK2ID["LET0"]
    ref0 = DAG_TOK2ID["REF0"]
    e_id = DAG_TOK2ID["E"]

    skels = [
        # Symmetric conjugate-gadget skeletons (global & real)
        # M_GADG_EML has arity 3; M_GADG, M_SUB, E, LET0 have arity 2; M_EXP, M_LOG1 have arity 1
        ("<global>", (g_id, eq, m_ge, H, H, H, m_ge, H, H, H)),
        ("<global>", (g_id, let0, H, eq, m_ge, ref0, H, H, m_ge, H, H, H)),
        ("<global>", (g_id, let0, H, eq, m_ge, H, e_id, ref0, H, H, m_ge, H, e_id, ref0, H, H)),
        ("<global>", (g_id, eq, m_ge, H, m_ge, H, H, H, H, m_ge, H, m_ge, H, H, H, H)),
        ("<global>", (g_id, eq, m_sub, e_id, H, H, H, m_sub, e_id, H, H, H)),
        ("<global>", (g_id, eq, m_ge, H, m_g, H, H, H, m_ge, H, m_g, H, H, H)),
        # Real-line zero-winding nested skeletons
        ("<real>", (r_id, eq, e_id, H, m_exp, e_id, H, m_exp, H, e_id, H, m_exp, e_id, H, m_exp, H)),
        ("<real>", (r_id, let0, H, eq, e_id, H, m_exp, e_id, ref0, H, e_id, H, m_exp, e_id, ref0, H)),
        ("<real>", (r_id, eq, m_g, H, H, m_g, H, H)),
        ("<real>", (r_id, eq, e_id, H, m_log1, H, e_id, H, m_log1, H)),
    ]
    # Assert every skeleton is 100% syntactically valid before returning
    valid_skels = []
    for dom, sk in skels:
        parse_partial_dag_law(sk)
        valid_skels.append((dom, sk))
    rng.shuffle(valid_skels)
    return valid_skels


def write_heartbeat(out_dir: Path, payload: dict[str, Any]) -> None:
    payload = dict(payload)
    payload["timestamp_iso"] = datetime.now().isoformat(timespec="seconds")
    payload["epoch"] = time.time()
    tmp = out_dir / "heartbeat.json.tmp"
    tmp.write_text(json.dumps(payload, indent=2) + "\n")
    tmp.replace(out_dir / "heartbeat.json")


def parse_stop_epoch(stop_at: str) -> float:
    """Parse HH:MM (24h local time) into next upcoming Unix timestamp."""
    hh, mm = map(int, stop_at.split(":"))
    now = datetime.now()
    tgt = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if tgt <= now + timedelta(minutes=2):
        tgt += timedelta(days=1)
    return tgt.timestamp()


# ------------------------------------------------------------------ Main Overnight Sweep


def main() -> None:
    ap = argparse.ArgumentParser(description="Overnight Radeon gfx1012 FP32 training & law proposal sweep")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--stop-at", type=str, default="05:55", help="Local 24h HH:MM cutoff (default 05:55)")
    ap.add_argument("--max-rounds", type=int, default=999, help="Safety cap on rounds")
    ap.add_argument("--d-model", type=int, default=192)
    ap.add_argument("--n-heads", type=int, default=6)
    ap.add_argument("--n-layers", type=int, default=6)
    ap.add_argument("--device", type=str, default="auto")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    out_dir: Path = args.out_dir
    ckpt_dir = out_dir / "checkpoints"
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    cand_file = out_dir / "candidates_probe_true.jsonl"
    state_file = out_dir / "state.json"

    dev = resolve_device(args.device)
    if dev.type == "cuda":
        torch.set_float32_matmul_precision("high")
        dev_name = torch.cuda.get_device_name(0)
        vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    else:
        dev_name = "cpu"
        vram_gb = 0.0

    stop_epoch = parse_stop_epoch(args.stop_at)
    print(
        f"[Exp 35] Starting overnight ROCm FP32 sweep on {dev} ({dev_name}, {vram_gb:.2f} GB VRAM) | "
        f"stop_at={args.stop_at} ({datetime.fromtimestamp(stop_epoch).strftime('%Y-%m-%d %H:%M:%S')})",
        flush=True,
    )

    book = load_full_verified_book()
    print(f"[Exp 35] Loaded verified seed+proposed book: {len(book.all_entries)} Lean-proved laws.", flush=True)

    # Restore prior overnight state & deduplication keys if resuming
    seen_keys: set[tuple[bytes, bytes]] = set(book._keys)
    replay_pairs: list[tuple[str, Node, Node]] = []
    state: dict[str, Any] = {
        "round_idx": 0,
        "total_raw_candidates": 0,
        "total_probe_true": 0,
        "by_family": {},
        "by_domain": {},
        "by_size": {},
        "round_history": [],
        "device": str(dev),
        "device_name": dev_name,
        "dtype": "fp32",
        "d_model": args.d_model,
        "n_heads": args.n_heads,
        "n_layers": args.n_layers,
    }
    if state_file.exists():
        try:
            saved = json.loads(state_file.read_text())
            state.update(saved)
            print(
                f"[Exp 35] Resuming from round {state['round_idx']} "
                f"(already have {state['total_probe_true']} probe-true novel candidates).",
                flush=True,
            )
        except Exception as exc:
            print(f"[Exp 35] Warning: could not parse state.json ({exc}), starting fresh state.", flush=True)

    if cand_file.exists():
        for line in cand_file.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                lhs = deserialize(bytes.fromhex(rec["lhs_hex"]))
                rhs = deserialize(bytes.fromhex(rec["rhs_hex"]))
                seen_keys.add(canonical_law_key(lhs, rhs))
                replay_pairs.append((rec["dom_tok"], lhs, rhs))
            except Exception:
                continue
        print(f"[Exp 35] Loaded {len(replay_pairs)} prior probe-true candidates for dedup + replay.", flush=True)

    # Initialize the 3 neural law proposers (strictly kept on CPU when idle to keep VRAM < 600MB)
    diff_model = DagMacroExpansionDiffusion(
        d_model=args.d_model, n_heads=args.n_heads, n_layers=args.n_layers, dropout=0.08
    )
    dag_ar_model = DagMacroLawProposer(
        d_model=args.d_model, n_heads=args.n_heads, n_layers=args.n_layers, max_len=48, dropout=0.08
    )
    raw_ar_model = LawProposerModel(
        d=args.d_model, layers=args.n_layers, heads=args.n_heads, max_len=64, dropout=0.08
    )

    diff_ckpt = ckpt_dir / "dag_diffusion_latest.pt"
    dag_ar_ckpt = ckpt_dir / "dag_ar_latest.pt"
    raw_ar_ckpt = ckpt_dir / "raw_ar_latest.pt"

    for m, p, label in (
        (diff_model, diff_ckpt, "DagMacroExpansionDiffusion"),
        (dag_ar_model, dag_ar_ckpt, "DagMacroLawProposer"),
        (raw_ar_model, raw_ar_ckpt, "LawProposerModel"),
    ):
        if p.exists():
            try:
                sd = torch.load(p, map_location="cpu", weights_only=True)
                m.load_state_dict(sd["model_state_dict"])
                print(f"[Exp 35] Restored checkpoint: {label} ({p.name})", flush=True)
            except Exception as exc:
                print(f"[Exp 35] Could not restore {label} checkpoint ({exc}), using fresh init.", flush=True)

    start_round = int(state["round_idx"])
    for r_idx in range(start_round, start_round + args.max_rounds):
        if time.time() >= stop_epoch:
            print(f"[Exp 35] Reached stop_at cutoff ({args.stop_at}). Exiting cleanly.", flush=True)
            break

        r_t0 = time.perf_counter()
        rng = random.Random(args.seed + r_idx * 997)
        print(f"\n==================== ROUND {r_idx} ({datetime.now().strftime('%H:%M:%S')}) ====================", flush=True)
        write_heartbeat(out_dir, {"stage": "round_start", "round": r_idx, "total_probe_true": state["total_probe_true"]})

        # Build training corpora: 3x weight on the 176 Lean-verified laws + 1x sample of unverified probe-true replay
        dag_seqs_verified = build_dag_training_sequences(book, include_xy_swap=True, include_macro_augment=True, seed=args.seed + r_idx)
        dag_seqs = list(dag_seqs_verified) * 2
        if replay_pairs:
            sample_replay = rng.sample(replay_pairs, min(len(replay_pairs), 400))
            for d_tok, l_n, r_n in sample_replay:
                try:
                    dag_seqs.append(encode_dag_law(l_n, r_n, d_tok, use_let=True))
                    dag_seqs.append(encode_dag_law(r_n, l_n, d_tok, use_let=True))
                except Exception:
                    pass

        round_candidates: list[tuple[str, str, Node, Node, float, str]] = []
        # (family, dom_tok, lhs, rhs, log_prob, source)

        # ---- Track 1: DagMacroExpansionDiffusion (Any-Order Hole-Expansion on gfx1012 FP32)
        try:
            write_heartbeat(out_dir, {"stage": "train_dag_diffusion", "round": r_idx, "total_probe_true": state["total_probe_true"]})
            ep_diff = 14 if r_idx == 0 else 10
            t1 = time.perf_counter()
            st_diff = train_dag_expansion_diffusion(
                diff_model,
                dag_seqs,
                epochs=ep_diff,
                batch_size=64,
                samples_per_seq=1,
                lr=1.5e-3 if r_idx == 0 else 8e-4,
                device=dev,
                seed=args.seed + r_idx,
            )
            dt_diff = time.perf_counter() - t1
            print(f"  [Track 1: DagDiffusion] trained {ep_diff} ep in {dt_diff:.1f}s | loss {st_diff['first_loss']:.4f} -> {st_diff['final_loss']:.4f}", flush=True)

            # Save checkpoint immediately
            torch.save({"model_state_dict": diff_model.state_dict(), "round": r_idx, "config": {"d_model": args.d_model, "n_heads": args.n_heads, "n_layers": args.n_layers}, "stats": st_diff}, diff_ckpt)

            write_heartbeat(out_dir, {"stage": "propose_dag_diffusion", "round": r_idx, "total_probe_true": state["total_probe_true"]})
            for dom in ("<global>", "<real>"):
                bf_cands = generate_dag_laws_bestfirst(
                    diff_model, book, dom_tok=dom, k=90, min_size=7, max_size=18,
                    max_dag_tokens=26, hole_policy="min_entropy", length_norm=1.0,
                    top_m_per_hole=4, max_expansions=600, device=dev,
                )
                for c in bf_cands:
                    round_candidates.append(("dag_diff_bf", c.dom_tok, c.lhs, c.rhs, c.log_prob, c.source))

                for temp in (0.85, 1.05):
                    mc_cands = sample_dag_laws_mc(
                        diff_model, book, dom_tok=dom, n_samples=160, min_size=7, max_size=18,
                        max_dag_tokens=26, temperature=temp, parallel_unmask_frac=0.5,
                        device=dev, seed=args.seed + r_idx * 31 + int(temp * 100),
                    )
                    for c in mc_cands:
                        round_candidates.append(("dag_diff_mc", c.dom_tok, c.lhs, c.rhs, c.log_prob, c.source))

            # Partial-skeleton infilling (bidirectional superpower!)
            for s_idx, (s_dom, skel) in enumerate(build_infilling_skeletons(rng)[:6]):
                inf_cands = sample_dag_laws_mc(
                    diff_model, book, dom_tok=s_dom, n_samples=96, min_size=7, max_size=18,
                    max_dag_tokens=28, temperature=0.95, parallel_unmask_frac=0.5,
                    initial_partial=skel, device=dev, seed=args.seed + r_idx * 71 + s_idx,
                )
                for c in inf_cands:
                    round_candidates.append(("dag_diff_infill", c.dom_tok, c.lhs, c.rhs, c.log_prob, f"infill_{s_idx}:{c.source}"))

            diff_model.to("cpu")
            if dev.type == "cuda":
                torch.cuda.empty_cache()
        except Exception:
            print(f"  [Track 1: DagDiffusion] ERROR:\n{traceback.format_exc()}", flush=True)
            diff_model.to("cpu")
            if dev.type == "cuda":
                torch.cuda.empty_cache()

        # ---- Track 2: DagMacroLawProposer (Causal DAG+Macro AR on gfx1012 FP32)
        if time.time() < stop_epoch:
            try:
                write_heartbeat(out_dir, {"stage": "train_dag_ar", "round": r_idx, "total_probe_true": state["total_probe_true"]})
                ep_ar = 22 if r_idx == 0 else 14
                t2 = time.perf_counter()
                st_ar = train_dag_proposer(
                    dag_ar_model, dag_seqs, epochs=ep_ar, batch_size=64,
                    lr=1.5e-3 if r_idx == 0 else 8e-4, device=dev, seed=args.seed + r_idx,
                )
                dt_ar = time.perf_counter() - t2
                print(f"  [Track 2: DagAR] trained {ep_ar} ep in {dt_ar:.1f}s | loss {st_ar['first_loss']:.4f} -> {st_ar['final_loss']:.4f}", flush=True)
                torch.save({"model_state_dict": dag_ar_model.state_dict(), "round": r_idx, "config": {"d_model": args.d_model, "n_heads": args.n_heads, "n_layers": args.n_layers}, "stats": st_ar}, dag_ar_ckpt)

                write_heartbeat(out_dir, {"stage": "propose_dag_ar", "round": r_idx, "total_probe_true": state["total_probe_true"]})
                for temp in (0.8, 1.0, 1.15):
                    ar_cands = sample_dag_candidates(
                        dag_ar_model, book, n_samples=180, min_size=7, max_size=18,
                        max_dag_tokens=28, temperature=temp, allowed_doms=("<global>", "<real>"),
                        device=dev, seed=args.seed + r_idx * 53 + int(temp * 100),
                    )
                    for c in ar_cands:
                        round_candidates.append(("dag_ar", c.dom_tok, c.lhs, c.rhs, c.log_prob, c.source))

                dag_ar_model.to("cpu")
                if dev.type == "cuda":
                    torch.cuda.empty_cache()
            except Exception:
                print(f"  [Track 2: DagAR] ERROR:\n{traceback.format_exc()}", flush=True)
                dag_ar_model.to("cpu")
                if dev.type == "cuda":
                    torch.cuda.empty_cache()

        # ---- Track 3: LawProposerModel (Dewey-path Raw Prefix AR on gfx1012 FP32)
        if time.time() < stop_epoch:
            try:
                write_heartbeat(out_dir, {"stage": "train_raw_ar", "round": r_idx, "total_probe_true": state["total_probe_true"]})
                raw_seqs, _ = build_training_corpus(
                    book, max_tree_size=11, max_subst_per_rule=16, max_comp_pairs=500, seed=args.seed + r_idx
                )
                raw_ar_model.to(dev)
                t3 = time.perf_counter()
                steps_raw = 360 if r_idx == 0 else 200
                hist_raw = train_proposer(
                    raw_ar_model, raw_seqs, steps=steps_raw, batch_size=64,
                    lr=1.5e-3 if r_idx == 0 else 8e-4, seed=args.seed + r_idx,
                    log=lambda _msg: None, log_every=100,
                )
                dt_raw = time.perf_counter() - t3
                loss_str = f"{hist_raw[0][1]:.4f} -> {hist_raw[-1][1]:.4f}" if hist_raw else "n/a"
                print(f"  [Track 3: RawDeweyAR] trained {steps_raw} steps in {dt_raw:.1f}s | loss {loss_str}", flush=True)
                torch.save({"model_state_dict": raw_ar_model.state_dict(), "round": r_idx, "config": {"d_model": args.d_model, "n_heads": args.n_heads, "n_layers": args.n_layers}}, raw_ar_ckpt)

                write_heartbeat(out_dir, {"stage": "propose_raw_ar", "round": r_idx, "total_probe_true": state["total_probe_true"]})
                prompts = build_lhs_prompts(book, min_size=7, max_size=11, n_prompts=64, seed=args.seed + r_idx * 97)
                for dom in ("<global>", "<real>"):
                    full_s = sample_laws(
                        raw_ar_model, n_samples=180, min_lhs=7, max_lhs=11, min_rhs=1, max_rhs=11,
                        dom_tok=dom, temp=0.95, temp_rhs=0.8, batch_size=64,
                        seed=args.seed + r_idx * 101 + (0 if dom == "<global>" else 1),
                    )
                    for d_t, lhs, rhs, lp in full_s:
                        round_candidates.append(("raw_dewey_ar_sample", d_t, lhs, rhs, lp, f"raw_sample({dom})"))

                    beam_s = beam_search_rhs(
                        raw_ar_model, prompts[:40], beam_width=4, max_rhs=11, dom_tok=dom,
                    )
                    for d_t, lhs, rhs, lp in beam_s:
                        round_candidates.append(("raw_dewey_ar_beam", d_t, lhs, rhs, lp, f"raw_beam({dom})"))

                raw_ar_model.to("cpu")
                if dev.type == "cuda":
                    torch.cuda.empty_cache()
            except Exception:
                print(f"  [Track 3: RawDeweyAR] ERROR:\n{traceback.format_exc()}", flush=True)
                raw_ar_model.to("cpu")
                if dev.type == "cuda":
                    torch.cuda.empty_cache()

        # ---- Track 4: Deep DAG Macro Structural Templates (Sizes 11-18 diversity booster)
        try:
            deep_cands = synthesize_deep_dag_macro_laws(
                book, target_min_size=11, target_max_size=18, limit=40, seed=args.seed + r_idx * 131
            )
            for c in deep_cands:
                round_candidates.append(("dag_macro_deep", c.dom_tok, c.lhs, c.rhs, c.log_prob, c.source))
        except Exception:
            pass

        # ---- Probe-Screen & Atomic Persistence
        write_heartbeat(out_dir, {"stage": "probe_screen", "round": r_idx, "raw_count": len(round_candidates), "total_probe_true": state["total_probe_true"]})
        new_records: list[dict[str, Any]] = []
        round_fam = Counter()
        round_sz = Counter()

        for fam, proposed_dom, lhs, rhs, lp, src in round_candidates:
            if lhs == rhs:
                continue
            key = canonical_law_key(lhs, rhs)
            if key in seen_keys:
                continue
            if book.novelty_rejection_reason(lhs, rhs) is not None:
                continue
            probe_dom, hits = probe_screen_law(lhs, rhs)
            if probe_dom is None:
                continue

            seen_keys.add(key)
            sz_l, sz_r = internal_count(lhs), internal_count(rhs)
            max_sz = max(sz_l, sz_r)
            dag_toks = encode_dag_law_tokens(lhs, rhs, probe_dom, use_let=True)
            idx_num = state["total_probe_true"] + len(new_records)
            rec = {
                "name": f"overnight_law_{idx_num}",
                "lhs": pretty(lhs),
                "rhs": pretty(rhs),
                "lhs_hex": serialize(lhs).hex(),
                "rhs_hex": serialize(rhs).hex(),
                "dom_tok": probe_dom,
                "proposed_dom": proposed_dom,
                "holds": list(DOMAIN_PROFILES[probe_dom]),
                "size": sz_l,
                "rhs_size": sz_r,
                "max_size": max_sz,
                "raw_tokens": len(to_tokens(lhs)) + len(to_tokens(rhs)) + 2,
                "dag_tokens": len(dag_toks),
                "log_prob": round(float(lp), 4),
                "family": fam,
                "source": src,
                "round": r_idx,
                "probe_hits": hits,
                "lean_status": "pending_lean_verification",
            }
            new_records.append(rec)
            replay_pairs.append((probe_dom, lhs, rhs))
            round_fam[fam] += 1
            round_sz[str(max_sz)] += 1

        if new_records:
            with cand_file.open("a", encoding="utf-8") as fh:
                for rec in new_records:
                    fh.write(json.dumps(rec) + "\n")
                fh.flush()
                os.fsync(fh.fileno())

        # Update cumulative state atomically
        state["round_idx"] = r_idx + 1
        state["total_raw_candidates"] += len(round_candidates)
        state["total_probe_true"] += len(new_records)
        for k, v in round_fam.items():
            state["by_family"][k] = state["by_family"].get(k, 0) + v
        for rec in new_records:
            d = rec["dom_tok"]
            state["by_domain"][d] = state["by_domain"].get(d, 0) + 1
        for k, v in round_sz.items():
            state["by_size"][k] = state["by_size"].get(k, 0) + v
        r_elapsed = round(time.perf_counter() - r_t0, 1)
        state["round_history"].append({
            "round": r_idx,
            "elapsed_s": r_elapsed,
            "raw_proposed": len(round_candidates),
            "new_probe_true": len(new_records),
            "by_family": dict(round_fam),
            "by_size": dict(round_sz),
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        })
        tmp_state = out_dir / "state.json.tmp"
        tmp_state.write_text(json.dumps(state, indent=2) + "\n")
        tmp_state.replace(state_file)
        write_heartbeat(out_dir, {"stage": "round_done", "round": r_idx, "new_probe_true": len(new_records), "total_probe_true": state["total_probe_true"]})

        print(
            f"[Exp 35] Round {r_idx} DONE in {r_elapsed}s | raw={len(round_candidates)} | "
            f"new_probe_true={len(new_records)} | CUMULATIVE={state['total_probe_true']} | "
            f"fam={dict(round_fam)} | sz={dict(round_sz)}",
            flush=True,
        )
        gc.collect()

    write_heartbeat(out_dir, {"stage": "completed_cleanly", "round": state["round_idx"], "total_probe_true": state["total_probe_true"]})
    print(f"[Exp 35] Overnight sweep finished cleanly! Total probe-true candidates queued for 06:00 AM Lean 4: {state['total_probe_true']}", flush=True)


if __name__ == "__main__":
    main()
