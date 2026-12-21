"""Step 5: MAP-Elites + Island-Model Genetic Algorithm loop with Lean 4 as sole arbiter.

Usage:
    /home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/.venv/bin/python \
        /home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/map_elites_laws/evolve.py \
        --generations 3 --out-dir map_elites_laws/output

Trust boundary:
  * Neural proposer + evolutionary crossover/mutation generate candidate laws.
  * Purely syntactic ``LawBook.novelty_rejection_reason`` filters reflexivity,
    duplicates, congruence wrappers, and 1-step substitution instances.
  * ``LeanLawVerifier`` (Lean 4 + ``#print axioms`` audit, zero sorry) is the
    SOLE arbiter of truth and archive admission.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import random
import sys
import time
from typing import Any, Callable

import torch

_THIS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _THIS_DIR.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
if str(_THIS_DIR.parent) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR.parent))

from eml.law_proposer import (  # noqa: E402
    DOMAIN_PROFILES,
    LawBook,
    LawEntry,
    LawProposerModel,
    LeanLawVerifier,
    build_training_corpus,
    canonical_law_key,
    encode_law,
    enumerate_small_trees,
    substitute,
    swap_xy,
    train_proposer,
    _vars,
)
from eml.tree import Node, internal_count, pretty  # noqa: E402

from map_elites_laws.archive import (  # noqa: E402
    MapElitesArchive,
    NicheKey,
    classify_law,
)
from map_elites_laws.operators import (  # noqa: E402
    CandidateProposal,
    NeuralEvolutionaryProposer,
)


@dataclass
class EvolutionConfig:
    generations: int = 4
    n_islands: int = 6
    migration_interval: int = 1
    migrants_per_island: int = 2
    migration_topology: str = "ring_and_random"

    # Model & training
    d_model: int = 128
    layers: int = 3
    heads: int = 4
    max_len: int = 128
    init_train_steps: int = 350
    finetune_steps: int = 160
    batch_size: int = 64
    lr: float = 2e-3
    finetune_lr: float = 1e-3
    replay_buffer_size: int = 240

    # Offspring & size targets (n = 7, 8, 9, 10, 11, 12+)
    min_size: int = 7
    max_size: int = 12
    n_crossover_pairs: int = 18
    n_mutation_parents: int = 18
    n_uncond_samples: int = 60
    beam_width: int = 3
    samples_per_prompt: int = 2
    max_lean_per_gen: int = 96
    temp: float = 1.0
    temp_rhs: float = 0.7
    top_p: float = 0.95

    # Lean 4 verifier
    lean_workers: int = 8
    lean_shard: int = 20
    lean_timeout: int = 120
    seed: int = 42


def build_niche_balanced_training_seqs(
    book: LawBook,
    archive: MapElitesArchive,
    max_tree_size: int,
    max_seq_len: int,
    replay_size: int,
    generation: int,
    rng: random.Random,
) -> tuple[list[list[int]], dict[str, int]]:
    """Build training/fine-tuning sequences from a niche-balanced archive replay buffer
    plus grammar-derived instantiations and compositions."""
    counts: Counter = Counter()
    seqs: list[list[int]] = []

    def _add(lhs: Node, rhs: Node, dom_tok: str, tag: str, weight: int = 1) -> None:
        if lhs == rhs or dom_tok not in DOMAIN_PROFILES:
            return
        if internal_count(lhs) > max_tree_size or internal_count(rhs) > max_tree_size:
            return
        enc = encode_law(lhs, rhs, dom_tok)
        if len(enc) > max_seq_len:
            return
        for _ in range(weight):
            seqs.append(enc)
        counts[tag] += 1

    # On generation 0, include full base grammar corpus from the 116-rule seed book
    if generation == 0:
        base_seqs, base_counts = build_training_corpus(
            book,
            max_tree_size=max_tree_size,
            max_subst_per_rule=12,
            max_comp_pairs=400,
            seed=rng.randrange(1_000_000),
        )
        for s in base_seqs:
            if len(s) <= max_seq_len:
                seqs.append(s)
        for k, v in base_counts.items():
            counts[f"base_{k}"] += v

    # Niche-balanced replay buffer drawn evenly across occupied MAP-Elites niches
    replay_entries = archive.sample_niche_balanced_replay(
        max_entries=replay_size,
        rng=rng,
        prefer_proved=True,
    )
    small_trees = [t for t in enumerate_small_trees(max_size=2, leaves=(0, 1, 2)) if internal_count(t) >= 1]

    for entry in replay_entries:
        is_new = entry.origin != "seed_116"
        weight = 6 if is_new else (3 if entry.lean_status == "proved" else 1)
        tag = "replay_evolved" if is_new else "replay_seed"
        for a, b in ((entry.lhs, entry.rhs), (entry.rhs, entry.lhs)):
            _add(a, b, entry.dom_tok, tag, weight=weight)
            sa, sb = swap_xy(a), swap_xy(b)
            if (sa, sb) != (a, b):
                _add(sa, sb, entry.dom_tok, f"{tag}_sym", weight=max(1, weight // 2))

        # Grammar-instantiated size-scaling examples from niche elites (pushes deeper trees)
        vset = sorted(_vars(entry.lhs) | _vars(entry.rhs))
        if vset and small_trees:
            for _ in range(3 if is_new else 1):
                env = {rng.choice(vset) + 1: rng.choice(small_trees)}
                nl = substitute(entry.lhs, env)
                nr = substitute(entry.rhs, env)
                _add(nl, nr, entry.dom_tok, "replay_subst", weight=1)

    return seqs, dict(counts)


def select_diverse_verification_batch(
    proposals: list[CandidateProposal],
    book: LawBook,
    archive: MapElitesArchive,
    min_size: int,
    max_lean: int,
    generation: int,
) -> tuple[list[tuple[str, Node, Node, str]], dict[str, CandidateProposal], dict[str, int]]:
    """Filter candidates via ``LawBook.novelty_rejection_reason`` and prioritize
    candidates targeting empty or under-represented MAP-Elites niches."""
    rej_counts: Counter = Counter()
    batch_seen: set[tuple[bytes, bytes]] = set()
    novel_pool: list[tuple[tuple[int, int, float], CandidateProposal]] = []

    for cand in proposals:
        lhs, rhs = cand.lhs, cand.rhs
        if internal_count(rhs) > internal_count(lhs):
            lhs, rhs = rhs, lhs
        mx = max(internal_count(lhs), internal_count(rhs))
        if mx < min_size:
            rej_counts["below_min_size"] += 1
            continue
        key = canonical_law_key(lhs, rhs)
        if key in batch_seen:
            rej_counts["batch_duplicate"] += 1
            continue
        reason = book.novelty_rejection_reason(lhs, rhs)
        if reason is not None:
            rej_counts[reason] += 1
            continue
        batch_seen.add(key)

        oriented = CandidateProposal(
            lhs=lhs,
            rhs=rhs,
            dom_tok=cand.dom_tok,
            operator=cand.operator,
            target_island=cand.target_island,
            source_niches=cand.source_niches,
            score=cand.score,
        )
        pred_desc = classify_law(lhs, rhs, cand.dom_tok)
        niche_occ = len(archive.niche_entries.get(pred_desc.niche, ()))
        # Lower niche_occ first (empty niches = 0), then larger size, then neural score
        priority = (niche_occ, -pred_desc.max_size, -cand.score)
        novel_pool.append((priority, oriented))

    # Sort with round-robin across predicted niches so no single niche hogs the Lean budget
    novel_pool.sort(key=lambda item: item[0])
    by_niche: dict[NicheKey, list[CandidateProposal]] = {}
    for _, cand in novel_pool:
        niche = classify_law(cand.lhs, cand.rhs, cand.dom_tok).niche
        by_niche.setdefault(niche, []).append(cand)

    # Order niches from least occupied to most occupied
    niche_order = sorted(
        by_niche.keys(),
        key=lambda n: (len(archive.niche_entries.get(n, ())), n),
    )

    selected: list[CandidateProposal] = []
    idx_in_niche: dict[NicheKey, int] = {n: 0 for n in niche_order}
    while len(selected) < max_lean:
        progressed = False
        for n in niche_order:
            k = idx_in_niche[n]
            bucket = by_niche[n]
            if k < len(bucket):
                selected.append(bucket[k])
                idx_in_niche[n] = k + 1
                progressed = True
                if len(selected) >= max_lean:
                    break
        if not progressed:
            break

    to_verify: list[tuple[str, Node, Node, str]] = []
    meta: dict[str, CandidateProposal] = {}
    for i, cand in enumerate(selected):
        cname = f"me_g{generation}_{i}"
        to_verify.append((cname, cand.lhs, cand.rhs, cand.dom_tok))
        meta[cname] = cand

    return to_verify, meta, dict(rej_counts)


class MapElitesIslandEvolver:
    """Orchestrates the MAP-Elites + Island-Model GA with Lean 4 as sole arbiter."""

    def __init__(
        self,
        book: LawBook,
        verifier: LeanLawVerifier,
        config: EvolutionConfig,
        archive: MapElitesArchive | None = None,
        model: LawProposerModel | None = None,
        log: Callable[[str], None] = print,
    ):
        self.book = book
        self.verifier = verifier
        self.config = config
        self.archive = archive or MapElitesArchive.from_law_book(book, n_islands=config.n_islands)
        self.log = log
        self.rng = random.Random(config.seed)

        torch.manual_seed(config.seed)
        self.model = model or LawProposerModel(
            d=config.d_model,
            layers=config.layers,
            heads=config.heads,
            max_len=config.max_len,
        )
        self.proposer = NeuralEvolutionaryProposer(self.model, self.archive)

    def run(self) -> dict[str, Any]:
        """Run ``config.generations`` of MAP-Elites + Island-Model evolution."""
        t0 = time.time()
        param_count = sum(p.numel() for p in self.model.parameters())
        init_stats = self.archive.stats()
        self.log(
            f"MapElitesIslandEvolver started: model={param_count:,} params, "
            f"islands={len(self.archive.islands)}, seed_laws={init_stats['seed_laws']}, "
            f"initial_niches={init_stats['occupied_niches']}/{init_stats['reachable_niches']} "
            f"(coverage={init_stats['coverage']:.3f})"
        )

        gen_reports: list[dict[str, Any]] = []

        for gen in range(self.config.generations):
            tg0 = time.time()

            # Progressive size target expands smoothly across generations up to config.max_size (12+)
            gen_max_size = min(self.config.max_size, self.config.min_size + 2 + gen)

            # 1. Train / fine-tune neural proposer on niche-balanced replay buffer
            seqs, corpus_counts = build_niche_balanced_training_seqs(
                self.book,
                self.archive,
                max_tree_size=gen_max_size,
                max_seq_len=self.model.max_len,
                replay_size=self.config.replay_buffer_size,
                generation=gen,
                rng=self.rng,
            )
            steps = self.config.init_train_steps if gen == 0 else self.config.finetune_steps
            lr = self.config.lr if gen == 0 else self.config.finetune_lr
            loss_hist: list[tuple[int, float]] = []
            if seqs and steps > 0:
                self.log(
                    f"\n=== Gen {gen}: training proposer on {len(seqs):,} niche-balanced seqs "
                    f"(max_size={gen_max_size}, steps={steps}) ==="
                )
                loss_hist = train_proposer(
                    self.model,
                    seqs,
                    steps=steps,
                    batch_size=self.config.batch_size,
                    lr=lr,
                    seed=self.config.seed + gen * 17,
                    log=self.log,
                    log_every=max(40, steps // 3),
                )

            # 2. Generate offspring via cross-niche crossover, structural mutation, & neural completion
            raw_proposals = self.proposer.generate_offspring(
                generation=gen,
                rng=self.rng,
                n_crossover_pairs=self.config.n_crossover_pairs,
                n_mutation_parents=self.config.n_mutation_parents,
                n_uncond_samples=self.config.n_uncond_samples,
                beam_width=self.config.beam_width,
                samples_per_prompt=self.config.samples_per_prompt,
                min_size=self.config.min_size,
                max_size=gen_max_size,
                temp=self.config.temp,
                temp_rhs=self.config.temp_rhs,
                top_p=self.config.top_p,
            )

            # 3. Syntactic novelty filter (LawBook.novelty_rejection_reason) + diversity selection
            to_verify, cand_meta, rej_counts = select_diverse_verification_batch(
                raw_proposals,
                self.book,
                self.archive,
                min_size=self.config.min_size,
                max_lean=self.config.max_lean_per_gen,
                generation=gen,
            )

            self.log(
                f"  Gen {gen} offspring: {len(raw_proposals)} raw -> {len(to_verify)} novel "
                f"(filtered: {rej_counts}) -> verifying strictly in Lean 4..."
            )

            # 4. SOLE ARBITER: Lean 4 verification
            t_lean = time.time()
            verdicts = self.verifier.verify_batch(to_verify, try_global_first=True)
            lean_secs = time.time() - t_lean

            verdict_counts: Counter = Counter()
            admitted_entries: list[tuple[LawEntry, str, str]] = []
            new_niches_found = 0
            elites_replaced = 0

            for cname, lhs, rhs, _ in to_verify:
                vres = verdicts[cname]
                verdict_counts[vres.status] += 1
                if not vres.accepted:
                    continue
                meta = cand_meta[cname]
                entry = LawEntry(
                    name=cname,
                    lhs=lhs,
                    rhs=rhs,
                    holds=vres.holds,
                    dom_tok=vres.dom_tok,
                    origin=f"map_elites_{meta.operator}",
                    round_found=gen,
                )
                # Strict Lean-only admission into BOTH LawBook and MapElitesArchive
                added_book = self.book.add_verified_law(entry, vres)
                if not added_book:
                    continue
                adm = self.archive.admit(
                    entry,
                    vres,
                    island_id=meta.target_island,
                    generation=gen,
                    operator=meta.operator,
                )
                if adm.admitted:
                    if adm.is_new_niche:
                        new_niches_found += 1
                    if adm.replaced_elite:
                        elites_replaced += 1
                    admitted_entries.append((entry, meta.operator, f"{adm.niche[0]}|{adm.niche[1]}|{adm.niche[2]}"))

            # 5. Periodic elite migration across islands
            migrations = []
            if self.config.migration_interval > 0 and (gen + 1) % self.config.migration_interval == 0:
                migrations = self.archive.migrate(
                    generation=gen,
                    migrants_per_island=self.config.migrants_per_island,
                    topology=self.config.migration_topology,
                    rng=self.rng,
                )

            st = self.archive.stats()
            op_counts = Counter(op for _, op, _ in admitted_entries)
            self.log(
                f"  Gen {gen} Lean 4 ({lean_secs:.1f}s): {dict(verdict_counts)} | "
                f"ADMITTED {len(admitted_entries)} (new_niches={new_niches_found}, "
                f"replaced={elites_replaced}, migrations={len(migrations)}) | "
                f"coverage={st['occupied_niches']}/{st['reachable_niches']} ({st['coverage']:.3f}), "
                f"qd_score={st['qd_score']:.2f}"
            )
            for entry, op, niche_id in admitted_entries[:5]:
                self.log(
                    f"    + {entry.name} [{niche_id}] ({entry.size},{entry.rhs_size}) via {op}: "
                    f"{pretty(entry.lhs)} = {pretty(entry.rhs)}"
                )

            gen_reports.append({
                "generation": gen,
                "target_max_size": gen_max_size,
                "train_sequences": len(seqs),
                "corpus_breakdown": corpus_counts,
                "final_loss": round(loss_hist[-1][1], 4) if loss_hist else None,
                "raw_proposals": len(raw_proposals),
                "novelty_rejections": rej_counts,
                "lean_checked": len(to_verify),
                "lean_verdicts": dict(verdict_counts),
                "lean_accepted": len(admitted_entries),
                "accepted_by_operator": dict(op_counts),
                "new_niches_discovered": new_niches_found,
                "elites_replaced": elites_replaced,
                "migrations": len(migrations),
                "occupied_niches": st["occupied_niches"],
                "coverage": st["coverage"],
                "qd_score": st["qd_score"],
                "max_size_per_family": st["max_size_per_family"],
                "lean_seconds": round(lean_secs, 2),
                "generation_seconds": round(time.time() - tg0, 2),
            })

        final_stats = self.archive.stats()
        evolved_cells = [c for c in self.archive.all_cells if c.entry.origin != "seed_116"]
        summary = {
            "config": asdict(self.config),
            "model_params": param_count,
            "initial_stats": init_stats,
            "final_stats": final_stats,
            "total_new_lean_accepted_laws": len(evolved_cells),
            "generations": gen_reports,
            "sample_evolved_laws": [c.to_dict() for c in evolved_cells[:25]],
            "wall_seconds": round(time.time() - t0, 2),
        }
        return summary


def run_evolution(
    seed_book_path: Path,
    out_dir: Path,
    config: EvolutionConfig,
    verifier: LeanLawVerifier | None = None,
    log: Callable[[str], None] = print,
) -> tuple[MapElitesArchive, dict[str, Any]]:
    """Run full MAP-Elites + Island evolution and persist ``archive.json`` and
    ``evolution_summary.json`` into ``out_dir``."""
    book = LawBook.from_rules_json(seed_book_path)
    verifier = verifier or LeanLawVerifier(
        timeout=config.lean_timeout,
        workers=config.lean_workers,
        shard_size=config.lean_shard,
    )
    evolver = MapElitesIslandEvolver(book=book, verifier=verifier, config=config, log=log)
    summary = evolver.run()

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    archive_path = evolver.archive.save_json(out_dir / "archive.json")
    summary["archive_json"] = str(archive_path)
    summary_path = out_dir / "evolution_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    log(f"\nSaved archive -> {archive_path}\nSaved summary -> {summary_path}")
    return evolver.archive, summary


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="Step 5: MAP-Elites + Island-Model GA for ExperimentEML laws (Lean 4 sole arbiter)."
    )
    ap.add_argument("--seed-book", type=Path, default=_REPO_ROOT / "laws" / "rules_n6_xy.json")
    ap.add_argument("--out-dir", type=Path, default=_THIS_DIR / "output")
    ap.add_argument("--generations", type=int, default=4)
    ap.add_argument("--n-islands", type=int, default=6)
    ap.add_argument("--migration-interval", type=int, default=1)
    ap.add_argument("--migrants-per-island", type=int, default=2)
    ap.add_argument("--migration-topology", choices=("ring", "random", "ring_and_random"), default="ring_and_random")
    ap.add_argument("--d-model", type=int, default=128)
    ap.add_argument("--layers", type=int, default=3)
    ap.add_argument("--heads", type=int, default=4)
    ap.add_argument("--max-len", type=int, default=128)
    ap.add_argument("--init-train-steps", type=int, default=350)
    ap.add_argument("--finetune-steps", type=int, default=160)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--finetune-lr", type=float, default=1e-3)
    ap.add_argument("--replay-buffer-size", type=int, default=240)
    ap.add_argument("--min-size", type=int, default=7)
    ap.add_argument("--max-size", type=int, default=12)
    ap.add_argument("--n-crossover-pairs", type=int, default=18)
    ap.add_argument("--n-mutation-parents", type=int, default=18)
    ap.add_argument("--n-uncond-samples", type=int, default=60)
    ap.add_argument("--beam-width", type=int, default=3)
    ap.add_argument("--samples-per-prompt", type=int, default=2)
    ap.add_argument("--max-lean-per-gen", type=int, default=96)
    ap.add_argument("--temp", type=float, default=1.0)
    ap.add_argument("--temp-rhs", type=float, default=0.7)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--lean-workers", type=int, default=8)
    ap.add_argument("--lean-shard", type=int, default=20)
    ap.add_argument("--lean-timeout", type=int, default=120)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--seed", type=int, default=42)
    return ap


def main(argv: list[str] | None = None) -> None:
    args = build_arg_parser().parse_args(argv)
    torch.set_num_threads(args.threads)
    cfg = EvolutionConfig(
        generations=args.generations,
        n_islands=args.n_islands,
        migration_interval=args.migration_interval,
        migrants_per_island=args.migrants_per_island,
        migration_topology=args.migration_topology,
        d_model=args.d_model,
        layers=args.layers,
        heads=args.heads,
        max_len=args.max_len,
        init_train_steps=args.init_train_steps,
        finetune_steps=args.finetune_steps,
        batch_size=args.batch_size,
        lr=args.lr,
        finetune_lr=args.finetune_lr,
        replay_buffer_size=args.replay_buffer_size,
        min_size=args.min_size,
        max_size=args.max_size,
        n_crossover_pairs=args.n_crossover_pairs,
        n_mutation_parents=args.n_mutation_parents,
        n_uncond_samples=args.n_uncond_samples,
        beam_width=args.beam_width,
        samples_per_prompt=args.samples_per_prompt,
        max_lean_per_gen=args.max_lean_per_gen,
        temp=args.temp,
        temp_rhs=args.temp_rhs,
        top_p=args.top_p,
        lean_workers=args.lean_workers,
        lean_shard=args.lean_shard,
        lean_timeout=args.lean_timeout,
        seed=args.seed,
    )
    run_evolution(
        seed_book_path=args.seed_book,
        out_dir=args.out_dir,
        config=cfg,
        log=lambda m: print(m, flush=True),
    )


if __name__ == "__main__":
    main()
