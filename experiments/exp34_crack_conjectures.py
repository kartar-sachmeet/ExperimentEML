"""Exp 34: Crack the 81 unproved conjectures in `laws/rules_n6_xy.json` with LeanProofSynthesizer.

Runs our multi-strategy, lemma-retrieval + online-adaptive Lean 4 proof synthesizer
across every remaining conjecture in the original 116-rule EML law book, writes
all newly proved, axiom-audited theorems to `lean/EML/CrackedLaws.lean`, and saves
a structured breakdown to `experiments/exp34_cracked_conjectures_summary.json`.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import time

from eml.canonical import deserialize
from eml.proof_synthesizer import (
    ConjectureTask,
    LeanProofSynthesizer,
    LemmaIndex,
    write_cracked_laws_module,
)

REPO = Path(__file__).resolve().parent.parent
SEED_RULES = REPO / "laws" / "rules_n6_xy.json"
OUT_LEAN = REPO / "lean" / "EML" / "CrackedLaws.lean"
OUT_SUMMARY = REPO / "experiments" / "exp34_cracked_conjectures_summary.json"


def main() -> None:
    ap = argparse.ArgumentParser(description="Crack unproved EML conjectures in Lean 4")
    ap.add_argument("--rules", type=Path, default=SEED_RULES)
    ap.add_argument("--out-lean", type=Path, default=OUT_LEAN)
    ap.add_argument("--out-summary", type=Path, default=OUT_SUMMARY)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--shard-size", type=int, default=12)
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--limit", type=int, default=0, help="0 = all unproved conjectures")
    args = ap.parse_args()

    rules = json.loads(args.rules.read_text())
    unproved = [r for r in rules if r.get("lean_status") != "proved"]
    if args.limit > 0:
        unproved = unproved[: args.limit]

    tasks = [
        ConjectureTask(
            name=r["name"],
            lhs=deserialize(bytes.fromhex(r["lhs_hex"])),
            rhs=deserialize(bytes.fromhex(r["rhs_hex"])),
            holds=tuple(r["holds"]),
            label=r.get("label", ""),
            original_record=r,
        )
        for r in unproved
    ]

    t0 = time.perf_counter()
    index = LemmaIndex.from_repo(REPO)
    synth = LeanProofSynthesizer(
        lemma_index=index,
        workers=args.workers,
        shard_size=args.shard_size,
        timeout=args.timeout,
    )
    outcomes = synth.synthesize_batch(tasks)
    elapsed = round(time.perf_counter() - t0, 2)

    proved = [o for o in outcomes.values() if o.proved and o.axioms_clean]
    failed = [o for o in outcomes.values() if not (o.proved and o.axioms_clean)]
    by_strategy = Counter(o.strategy for o in proved)
    by_label = Counter(
        next(t.label for t in tasks if t.name == o.name)
        for o in proved
    )

    mod_info = write_cracked_laws_module(outcomes, args.out_lean, part_size=25)

    summary = {
        "total_book_rules": len(rules),
        "previously_proved": len(rules) - len(unproved),
        "conjectures_attempted": len(tasks),
        "conjectures_cracked": len(proved),
        "conjectures_remaining": len(failed),
        "new_book_proved_total": (len(rules) - len(unproved)) + len(proved),
        "elapsed_s": elapsed,
        "by_strategy": dict(by_strategy),
        "by_label": dict(by_label),
        "selector_stats": synth.selector.stats,
        "module_info": mod_info,
        "cracked_names": sorted(o.name for o in proved),
        "remaining": [
            {
                "name": o.name,
                "label": next(t.label for t in tasks if t.name == o.name),
                "holds": list(next(t.holds for t in tasks if t.name == o.name)),
                "attempts": list(o.attempts),
                "error": o.error[:300],
            }
            for o in failed
        ],
    }
    args.out_summary.write_text(json.dumps(summary, indent=2) + "\n")

    print(
        f"[Exp 34] Attempted {len(tasks)} conjectures in {elapsed}s: "
        f"CRACKED {len(proved)}/{len(tasks)}! "
        f"Book proved: {summary['previously_proved']}/{len(rules)} -> "
        f"{summary['new_book_proved_total']}/{len(rules)}"
    )
    print(f"  By strategy: {dict(by_strategy)}")
    print(f"  By label:    {dict(by_label)}")
    if failed:
        print(f"  Remaining ({len(failed)}):")
        for f in summary["remaining"][:10]:
            print(f"    - {f['name']} ({f['label']}, {f['holds']}): {f['error'][:140]}")


if __name__ == "__main__":
    main()
