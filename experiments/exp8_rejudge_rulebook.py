"""Re-judge an existing rulebook with the current filter chain (no re-mining).

    .venv/bin/python experiments/exp8_rejudge_rulebook.py laws/rules_n6_xi.json

Every rule's ``lhs = rhs`` goes through ``eml.laws.judge`` (default probes,
random points and boundary lines, as the pipeline uses).  The verdict fields
of the record (holds, fails, unchecked, label, counterexamples, unwinding,
mod2pi, verification, flagged_random, flagged_boundary, suspects) are replaced by the new ones, and the
record gets the current ``verifier`` stamp; the name and Lean fields are
kept, and ``rejudge`` keeps the previous label and holds.

This re-checks the rules only: it does not re-mine or re-select, so a rule
the new chain demotes may leave identities that were derived through it
underived (the basis is no longer guaranteed to generate them).  Rules
refuted on every stratum stay in the file with ``holds = []`` (label
``rejected``) so the gap is counted, not hidden; ``eml.rulebook`` grades
them ``refuted`` and exporters skip them.

Writes the rulebook in place and ``experiments/exp8_rejudge_<stem>_summary.json``.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp_
import os
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import laws, rulebook                 # noqa: E402
from eml.canonical import deserialize          # noqa: E402

HERE = Path(__file__).parent
VERDICT = ("label", "holds", "fails", "unchecked", "unwinding", "mod2pi", "counterexamples",
           "verification", "flagged_random", "flagged_boundary", "suspects", "wide", "witness",
           "evidence", "verifier", "category")


def stored_witnesses(rec: dict) -> list:
    """The record's stored counterexamples, as ``(x, y, z)`` points to replay
    (``laws.judge(witnesses=...)``) before any held stratum is kept."""
    out = []
    for pt in (rec.get("counterexamples") or {}).values():
        if not pt:
            continue
        p = [complex(c) for c in pt][:3]
        out.append(tuple(p + [0j] * (3 - len(p))))
    return out


def _judge_rec(rec: dict):
    return laws.judge(deserialize(bytes.fromhex(rec["lhs_hex"])),
                      deserialize(bytes.fromhex(rec["rhs_hex"])),
                      witnesses=stored_witnesses(rec))


def rejudge(rec: dict, idn=None, lost=()) -> dict:
    """The record re-judged: ``idn`` (default: ``laws.judge`` of its sides)
    after the pipeline's fresh-pass demotion (``lost``: strata it took)."""
    if idn is None:
        idn = _judge_rec(rec)
        lost = dict((id(i), ls) for i, ls in laws.demote_lost([idn])).get(id(idn), [])
    new = idn.record()
    assert (new["lhs_hex"], new["rhs_hex"]) == (rec["lhs_hex"], rec["rhs_hex"])
    out = dict(rec)
    out.update({k: new[k] for k in VERDICT})
    out["evidence"] = rulebook.evidence(out)       # follows the grade (none for refuted)
    # Lean status / theorem / hypotheses / region from the exact-tree binding,
    # never the stored status (a stored "proved" with no bound theorem -> "unbound")
    out.update(rulebook.lean_fields(rec))
    # display fields from the hex trees, never the stored ones
    out.update(rulebook.display_fields(rec))
    prev = rec.get("rejudge") or {}
    out["rejudge"] = {"previous_label": rec.get("label"), "previous_holds": rec.get("holds"),
                      "previous_verifier": rec.get("verifier"),
                      # the profile as the pipeline first wrote it (before any re-judge)
                      "original_label": prev.get("original_label", prev.get("previous_label",
                                                                            rec.get("label"))),
                      "original_holds": prev.get("original_holds", prev.get("previous_holds",
                                                                            rec.get("holds"))),
                      # held strata the fresh pass (new seeds, as the pipeline's
                      # soundness check) took away after judge
                      "fresh_pass_lost": list(lost)}
    return out


def _chunk(recs):
    """Judge every record, then the fresh pass + demotion (the same as the
    pipeline's soundness check), then record."""
    idns = [_judge_rec(r) for r in recs]
    lost = {id(i): ls for i, ls in laws.demote_lost(idns)}
    return [rejudge(r, i, lost.get(id(i), [])) for r, i in zip(recs, idns)]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rulebook", type=Path)
    p.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    p.add_argument("--dry-run", action="store_true", help="write the summary only")
    args = p.parse_args()
    t0 = time.time()
    old = rulebook.load(args.rulebook)
    size = max(1, -(-len(old) // (args.workers * 4)))
    chunks = [old[i:i + size] for i in range(0, len(old), size)]
    new = []
    with mp_.get_context("fork").Pool(args.workers) as pool:
        for part in pool.imap(_chunk, chunks):       # in order: output order = input order
            new += part
            print(f"  re-judged {len(new):,} / {len(old):,}", flush=True)

    changed = [(o, n) for o, n in zip(old, new)
               if (o["label"], o["holds"]) != (n["label"], n["holds"])]
    # Lean-proved rules whose numeric profile shrank: "unchecked" means the
    # numerics reached no verdict where Lean proved it (Lean stands); a
    # "fails" there would contradict a kernel-checked theorem.
    lean_lost = [{"name": n.get("name"), "lhs": n["lhs"], "rhs": n["rhs"],
                  "lean_status": n.get("lean_status"), "lean_domain": n.get("lean_domain"),
                  "previous_holds": o["holds"], "holds": n["holds"],
                  "fails": n["fails"], "unchecked": n["unchecked"],
                  "counterexamples": n["counterexamples"]}
                 for o, n in changed if n.get("lean_status") == "proved"
                 and set(o["holds"]) - set(n["holds"])]
    lean_unchecked = [r for r in lean_lost if not (set(r["previous_holds"]) & set(r["fails"]))]
    lean_conflicts = [r for r in lean_lost if set(r["previous_holds"]) & set(r["fails"])]
    summary = {
        "rulebook": str(args.rulebook), "rules": len(old), "verifier": laws.VERIFIER_VERSION,
        "mp_uneval_cap": laws.MP_UNEVAL,
        "dry_run": args.dry_run,
        "labels_before": dict(Counter(r["label"] for r in old)),
        "labels_after": dict(Counter(r["label"] for r in new)),
        "grades_after": dict(Counter(rulebook.grade(r) for r in new)),
        "verification_after": dict(Counter(r["verification"] for r in new)),
        "lean_before": dict(Counter(r.get("lean_status") for r in old)),
        "lean_of_refuted": dict(Counter(r.get("lean_status") for r in new
                                        if rulebook.grade(r) == "refuted")),
        "lean_of_unverified": dict(Counter(r.get("lean_status") for r in new
                                           if rulebook.grade(r) == "unverified")),
        "changed": len(changed),
        "wide_demoted": sum("wide" in (r.get("fails") or {}).values() for r in new),
        "witness_demoted": sum(any(v in ("witness", "witness-no-verdict") for v in list((r.get("fails") or {}).values()) + list((r.get("unchecked") or {}).values())) for r in new),
        "evidence": dict(Counter(r["evidence"].split("(")[0] for r in new)),
        "fresh_pass_demoted": sum(bool((r.get("rejudge") or {}).get("fresh_pass_lost")) for r in new),
        "previous_verifier": dict(Counter(str(r.get("verifier")) for r in old)),
        "label_changes": dict(Counter(f"{o['label']} -> {n['label']}" for o, n in changed)),
        "strata_lost": dict(Counter(f"{s}: {n['unchecked'].get(s) or 'fails ' + str(n['fails'].get(s))}"
                                    for o, n in changed for s in set(o["holds"]) - set(n["holds"]))),
        "unchecked_downgraded": sum(bool(set(o["holds"]) - set(n["holds"]))
                                    and not (set(o["holds"]) - set(n["holds"])) & set(n["fails"])
                                    for o, n in changed),
        "refuted": [{"name": n.get("name"), "lhs": n["lhs"], "rhs": n["rhs"],
                     "lhs_hex": n["lhs_hex"], "rhs_hex": n["rhs_hex"],
                     "previous_label": o["label"], "previous_holds": o["holds"],
                     "fails": n["fails"], "counterexamples": n["counterexamples"],
                     "lean_status": n.get("lean_status")}
                    for o, n in zip(old, new) if rulebook.grade(n) == "refuted"],
        "unverified": [{"name": n.get("name"), "lhs": n["lhs"], "rhs": n["rhs"],
                        "previous_holds": o["holds"], "unchecked": n["unchecked"],
                        "lean_status": n.get("lean_status")}
                       for o, n in zip(old, new) if rulebook.grade(n) == "unverified"],
        "narrowed": [{"name": n.get("name"), "lhs": n["lhs"], "rhs": n["rhs"],
                      "previous": [o["label"], o["holds"]], "now": [n["label"], n["holds"]],
                      "fails": n["fails"], "unchecked": n["unchecked"]}
                     for o, n in changed if n["holds"]],
        "lean_proved_strata_unchecked": lean_unchecked,
        "lean_conflicts": lean_conflicts,
        "seconds": round(time.time() - t0, 1),
    }
    out = HERE / f"exp8_rejudge_{args.rulebook.stem}_summary.json"
    out.write_text(json.dumps(summary, indent=1, default=str) + "\n")
    if not args.dry_run:
        args.rulebook.write_text(json.dumps(new, indent=2) + "\n")
    print(json.dumps({k: summary[k] for k in ("rules", "labels_before", "labels_after",
                                              "grades_after", "changed", "seconds")}, indent=1))
    print(f"refuted {len(summary['refuted'])}, unverified {len(summary['unverified'])}, "
          f"narrowed {len(summary['narrowed'])}, "
          f"Lean-proved rules: {len(lean_unchecked)} with strata now unchecked, "
          f"{len(lean_conflicts)} with a claimed stratum now failing; wrote {out}")


if __name__ == "__main__":
    main()
