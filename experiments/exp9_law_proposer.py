"""Exp 9 learned law proposer + tight Lean 4 verifier loop.

Usage:
    .venv/bin/python experiments/exp9_law_proposer.py [--rounds 3] [--min-lhs 7] [--max-lhs 9]

Pipeline:
  1. Loads the existing 116-rule Exp 8 law book (``laws/rules_n6_xy.json``).
  2. Trains ``LawProposerModel`` (grammar-aware causal Transformer) on the
     116-rule book + prefix tree grammar context (``E, 1, x, y, =``).
  3. Runs R rounds of the tight loop:
       model proposes candidates (sizes >= min_lhs, beyond brute-force reach)
       -> syntactic novelty gate (rejects reflexivity, duplicates, congruence
          wrappers, and substitution instances of existing rules)
       -> Lean 4 kernel verification (rejects any sorry, admit, custom axiom,
          or unprovable claim; Lean 4 is the SOLE arbiter of truth)
       -> ONLY Lean-accepted laws enter the book
       -> retrain proposer on the expanded Lean-verified law book.
  4. Writes Lean-accepted laws to ``laws/rules_proposed_lean.json`` and
     ``lean/EML/ProposedLaws.lean``, compiles + axiom-audits the emitted Lean
     module via ``lake build EML.ProposedLaws``, and saves metrics to
     ``experiments/exp9_law_proposer_summary.json``.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eml.canonical import deserialize  # noqa: E402
from eml.law_proposer import (  # noqa: E402
    DOMAIN_PROFILES,
    LawBook,
    LawEntry,
    LawProposerModel,
    LeanLawVerifier,
    LeanVerificationResult,
    ProposerLoopConfig,
    beam_search_rhs,
    build_lhs_prompts,
    build_training_corpus,
    canonical_law_key,
    dump_candidates_jsonl,
    load_candidates_jsonl,
    render_law_theorem,
    resolve_device,
    run_proposer_loop,
    sample_laws,
    train_proposer,
    write_proposed_lean_module,
)
from eml.tree import internal_count, pretty  # noqa: E402


def _audit_ruler_independence(book: LawBook, seed_rules_path: Path) -> dict[str, bool]:
    """Post-hoc informational audit (runs ONLY AFTER Lean acceptance): checks which
    Lean-accepted laws are not derivable from the n<=6 116-rule basis via e-graphs."""
    from eml import ruler
    from eml.lawlib import Points

    raw = json.loads(seed_rules_path.read_text())
    basis = [
        ruler.Rule(
            deserialize(bytes.fromhex(r["lhs_hex"])),
            deserialize(bytes.fromhex(r["rhs_hex"])),
            tuple(r["holds"]),
            name=r["name"],
            free=bool(r.get("mod2pi")),
        )
        for r in raw
    ]
    pts = Points.default()
    budget = ruler.Budget(iterations=6, nodes=10_000, seconds=10.0, slack=1, work=100_000)
    out: dict[str, bool] = {}
    for entry in book.proposed_entries:
        ok, _ = ruler.derivable(entry.lhs, entry.rhs, entry.holds, basis, budget, pts)
        out[entry.name] = bool(ok)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed-book", type=Path, default=ROOT / "laws" / "rules_n6_xy.json")
    ap.add_argument("--rules-out", type=Path, default=ROOT / "laws" / "rules_proposed_lean.json")
    ap.add_argument("--lean-out", type=Path, default=ROOT / "lean" / "EML" / "ProposedLaws.lean")
    ap.add_argument("--ckpt-out", type=Path, default=ROOT / "corpus" / "law_proposer.pt")
    ap.add_argument("--summary-out", type=Path, default=ROOT / "experiments" / "exp9_law_proposer_summary.json")
    ap.add_argument("--mode", default="full", choices=("full", "propose-only", "verify-only"),
                    help="full: tight loop; propose-only: GPU candidate generation to JSONL; verify-only: CPU Lean 4 verification from JSONL")
    ap.add_argument("--device", default="auto", help="auto|cuda|cpu (proposer only; Lean verifier is always CPU)")
    ap.add_argument("--candidates-out", type=Path, default=ROOT / "corpus" / "proposed_candidates.jsonl")
    ap.add_argument("--candidates-in", type=Path, default=None)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--init-steps", type=int, default=500)
    ap.add_argument("--retrain-steps", type=int, default=250)
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--d", type=int, default=128)
    ap.add_argument("--layers", type=int, default=3)
    ap.add_argument("--heads", type=int, default=4)
    ap.add_argument("--uncond-samples", type=int, default=160)
    ap.add_argument("--prompted-samples", type=int, default=160)
    ap.add_argument("--n-prompts", type=int, default=45)
    ap.add_argument("--beam-width", type=int, default=4)
    ap.add_argument("--max-lean-per-round", type=int, default=140)
    ap.add_argument("--min-lhs", type=int, default=7)
    ap.add_argument("--max-lhs", type=int, default=10)
    ap.add_argument("--max-rhs", type=int, default=10)
    ap.add_argument("--temp", type=float, default=1.0)
    ap.add_argument("--temp-rhs", type=float, default=0.65)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--lean-workers", type=int, default=8)
    ap.add_argument("--lean-shard", type=int, default=20)
    ap.add_argument("--lean-timeout", type=int, default=120)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--skip-ruler-audit", action="store_true")
    args = ap.parse_args()

    torch.set_num_threads(args.threads)
    t0 = time.time()

    book = LawBook.from_rules_json(args.seed_book)
    print(f"Loaded seed law book: {len(book.seed_entries)} rules from {args.seed_book}", flush=True)

    # Decoupled GPU proposer mode: trains/samples candidates to JSONL without touching Lean 4
    if args.mode == "propose-only":
        dev = resolve_device(args.device)
        seqs, counts = build_training_corpus(book, max_tree_size=max(args.max_lhs, args.max_rhs), seed=args.seed)
        model = LawProposerModel(d=args.d, layers=args.layers, heads=args.heads, max_len=96).to(dev)
        print(f"[propose-only] Training {sum(p.numel() for p in model.parameters()):,} params on {dev} ({counts})", flush=True)
        train_proposer(model, seqs, steps=args.init_steps, batch_size=args.batch, lr=2e-3, seed=args.seed,
                       log=lambda m: print(m, flush=True), log_every=max(50, args.init_steps // 4))
        raw = sample_laws(model, args.uncond_samples, min_lhs=args.min_lhs, max_lhs=args.max_lhs,
                          min_rhs=0, max_rhs=args.max_rhs, dom_tok="<global>",
                          temp=args.temp, temp_rhs=args.temp_rhs, top_p=args.top_p, seed=args.seed)
        prompts = build_lhs_prompts(book, min_size=args.min_lhs, max_size=args.max_lhs,
                                    n_prompts=args.n_prompts, seed=args.seed + 1)
        if prompts and args.beam_width > 0:
            raw.extend(beam_search_rhs(model, prompts, beam_width=args.beam_width, max_rhs=args.max_rhs))
        seen_k: set[tuple[bytes, bytes]] = set()
        cands = []
        for dom_tok, lhs, rhs, _ in raw:
            if internal_count(rhs) > internal_count(lhs):
                lhs, rhs = rhs, lhs
            if internal_count(lhs) < args.min_lhs:
                continue
            k = canonical_law_key(lhs, rhs)
            if k in seen_k or book.novelty_rejection_reason(lhs, rhs) is not None:
                continue
            seen_k.add(k)
            cands.append((f"cand_{len(cands)}", lhs, rhs, dom_tok))
            if len(cands) >= args.max_lean_per_round:
                break
        n_written = dump_candidates_jsonl(cands, args.candidates_out)
        print(f"[propose-only] Wrote {n_written} syntactically novel candidates to {args.candidates_out}", flush=True)
        return

    verifier = LeanLawVerifier(
        timeout=args.lean_timeout,
        workers=args.lean_workers,
        shard_size=args.lean_shard,
    )

    # Decoupled CPU Lean 4 verifier mode: verifies JSONL candidates without GPU/PyTorch training
    if args.mode == "verify-only":
        if args.candidates_in is None:
            raise SystemExit("--candidates-in is required for --mode verify-only")
        cands = load_candidates_jsonl(args.candidates_in)
        filtered = []
        for nm, lhs, rhs, dom in cands:
            if book.novelty_rejection_reason(lhs, rhs) is None:
                filtered.append((nm, lhs, rhs, dom))
        print(f"[verify-only] Loaded {len(cands)} candidates ({len(filtered)} novel) -> verifying in Lean 4 on CPU...", flush=True)
        verdicts = verifier.verify_batch(filtered, try_global_first=True)
        import hashlib
        for nm, lhs, rhs, _ in filtered:
            v = verdicts[nm]
            if v.accepted:
                entry = LawEntry(
                    name=f"proposed_law_{len(book.proposed_entries)}",
                    lhs=lhs, rhs=rhs, holds=v.holds, dom_tok=v.dom_tok,
                    origin="learned_proposer", round_found=0,
                )
                fsrc, _ = render_law_theorem(entry.name, lhs, rhs, v.holds)
                fv = LeanVerificationResult(
                    name=entry.name, status=v.status, accepted=True, dom_tok=v.dom_tok,
                    holds=v.holds, domain_desc=v.domain_desc, axioms=v.axioms,
                    source=fsrc, source_sha256=hashlib.sha256(fsrc.encode()).hexdigest(),
                )
                book.add_verified_law(entry, fv)
        written = write_proposed_lean_module(book.proposed_entries, args.lean_out)
        mod_ok, mod_info = verifier.verify_written_module(args.lean_out, [e.name for e in book.proposed_entries])
        if not mod_ok:
            raise RuntimeError(f"Emitted Lean module failed verification: {mod_info}")
        args.rules_out.write_text(json.dumps([e.to_record() for e in book.proposed_entries], indent=2) + "\n")
        print(f"[verify-only] ACCEPTED {len(book.proposed_entries)} Lean-proved laws -> {args.rules_out} & {args.lean_out} ({mod_info})", flush=True)
        return

    cfg = ProposerLoopConfig(
        rounds=args.rounds,
        init_steps=args.init_steps,
        retrain_steps=args.retrain_steps,
        batch_size=args.batch,
        d_model=args.d,
        layers=args.layers,
        heads=args.heads,
        uncond_samples_per_round=args.uncond_samples,
        prompted_samples_per_round=args.prompted_samples,
        n_prompts_per_round=args.n_prompts,
        beam_width=args.beam_width,
        max_lean_per_round=args.max_lean_per_round,
        min_lhs=args.min_lhs,
        max_lhs=args.max_lhs,
        max_rhs=args.max_rhs,
        temp=args.temp,
        temp_rhs=args.temp_rhs,
        top_p=args.top_p,
        lean_workers=args.lean_workers,
        lean_shard=args.lean_shard,
        lean_timeout=args.lean_timeout,
        device=args.device,
        seed=args.seed,
    )

    model, summary = run_proposer_loop(book, verifier, cfg, log=lambda m: print(m, flush=True))

    # Write emitted Lean module and verify full lake build + axiom audit
    written = write_proposed_lean_module(book.proposed_entries, args.lean_out)
    print(f"\nWrote {len(written)} Lean files under {args.lean_out}; running lake build + axiom audit...", flush=True)
    mod_ok, mod_info = verifier.verify_written_module(
        args.lean_out, [e.name for e in book.proposed_entries],
    )
    if not mod_ok:
        raise RuntimeError(f"Emitted Lean module failed verification: {mod_info}")
    print(f"Lean module verification PASSED: {mod_info}", flush=True)

    # Optional post-hoc e-graph independence audit (never gates acceptance)
    derivable_map: dict[str, bool] = {}
    if not args.skip_ruler_audit and book.proposed_entries:
        print("Running post-hoc e-graph independence audit against the 116-rule n<=6 basis...", flush=True)
        derivable_map = _audit_ruler_independence(book, args.seed_book)

    # Persist accepted laws JSON
    records = []
    for e in book.proposed_entries:
        rec = e.to_record()
        if e.name in derivable_map:
            rec["derivable_from_n6_egraph"] = derivable_map[e.name]
        records.append(rec)

    args.rules_out.parent.mkdir(parents=True, exist_ok=True)
    args.rules_out.write_text(json.dumps(records, indent=2) + "\n")

    # Save model checkpoint
    args.ckpt_out.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "state_dict": model.state_dict(),
            "config": {
                "d": args.d,
                "layers": args.layers,
                "heads": args.heads,
                "max_len": cfg.max_len,
            },
            "new_lean_accepted_laws": len(book.proposed_entries),
        },
        args.ckpt_out,
    )

    non_deriv = sum(1 for v in derivable_map.values() if not v)
    beyond_n6 = sum(1 for e in book.proposed_entries if e.size >= 7)
    beyond_n7 = sum(1 for e in book.proposed_entries if e.size >= 8)

    summary["lean_module_audit"] = mod_info
    summary["beyond_n6_count"] = beyond_n6
    summary["beyond_n7_count"] = beyond_n7
    summary["non_derivable_from_n6_egraph"] = non_deriv if derivable_map else None
    summary["rules_out"] = str(args.rules_out.relative_to(ROOT))
    summary["lean_out"] = str(args.lean_out.relative_to(ROOT))
    summary["ckpt_out"] = str(args.ckpt_out.relative_to(ROOT))
    summary["wall_seconds"] = round(time.time() - t0, 2)
    summary["sample_accepted_laws"] = records[:25]

    args.summary_out.parent.mkdir(parents=True, exist_ok=True)
    args.summary_out.write_text(json.dumps(summary, indent=2) + "\n")

    print(
        f"\nDONE in {summary['wall_seconds']}s: {len(book.proposed_entries)} new Lean-4-proved laws "
        f"(>=size 7: {beyond_n6}, >=size 8: {beyond_n7}, non-derivable from n<=6: {non_deriv}) "
        f"-> {args.rules_out} & {args.lean_out}",
        flush=True,
    )
    for rec in records[:10]:
        print(f"  [{rec['dom_tok']}] ({rec['size']},{rec['rhs_size']}): {rec['lhs']} = {rec['rhs']}", flush=True)


if __name__ == "__main__":
    main()
