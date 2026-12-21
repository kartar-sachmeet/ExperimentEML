"""Exp 35 Morning Pickup: Lean 4 Kernel Verification & RunPod Handoff for Overnight ROCm Proposals.

Picks up all novel candidates generated overnight by `exp35_overnight_rocm_sweep.py`
(`experiments/overnight_rocm/candidates_probe_true.jsonl`), verifies them strictly
through our multi-strategy `LeanProofSynthesizer` (Pass-1 compilation + Pass-2
`#print axioms` audit, zero incomplete proofs, standard axioms only), emits all
newly proved theorems to `lean/EML/OvernightLaws.lean` (+ `Part*.lean`) and
`laws/rules_overnight_lean.json`, builds `EML.OvernightLaws` with `lake build`,
and writes a RunPod continuation manifest (`experiments/overnight_rocm/runpod_handoff.json`).
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import Any

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eml.canonical import deserialize, serialize
from eml.certify_laws import LAKE
from eml.decompiler import decompile_law
from eml.godel import godel_encode
from eml.law_proposer import DOM_TO_LABEL, LawBook, canonical_law_key
from eml.lean_verify import LEAN_PROJECT
from eml.macros import has_macro
from eml.proof_synthesizer import ConjectureTask, LeanProofSynthesizer, LemmaIndex, SynthesisOutcome
from eml.tree import internal_count, pretty

DEFAULT_IN = REPO / "experiments" / "overnight_rocm" / "candidates_probe_true.jsonl"
DEFAULT_OUT_JSON = REPO / "laws" / "rules_overnight_lean.json"
DEFAULT_OUT_LEAN = REPO / "lean" / "EML" / "OvernightLaws.lean"
DEFAULT_SUMMARY = REPO / "experiments" / "overnight_rocm" / "morning_verify_summary.json"
DEFAULT_HANDOFF = REPO / "experiments" / "overnight_rocm" / "runpod_handoff.json"


def write_overnight_lean_module(
    outcomes: dict[str, SynthesisOutcome],
    out_path: Path,
    part_size: int = 30,
) -> dict[str, Any]:
    """Write all Lean-verified overnight laws to `lean/EML/OvernightLaws.lean` (+ Parts)."""
    proved = [o for o in outcomes.values() if o.proved and o.axioms_clean]
    proved.sort(key=lambda o: (int(re.search(r"(\d+)$", o.name).group(1)) if re.search(r"(\d+)$", o.name) else 0, o.name))

    out_path = Path(out_path)
    parts_dir = out_path.with_suffix("")
    parts_dir.mkdir(parents=True, exist_ok=True)
    for old in parts_dir.glob("Part*.lean"):
        old.unlink()

    chunks = [proved[i : i + part_size] for i in range(0, len(proved), part_size)] or [[]]
    imports: list[str] = []
    for idx, chunk in enumerate(chunks):
        part_name = f"Part{idx:02d}"
        imports.append(f"import EML.OvernightLaws.{part_name}")
        body = [
            "import EML.Laws",
            "",
            f"/-! Exp 35: Machine-verified laws discovered during the overnight Radeon gfx1012 sweep ({part_name}).",
            "Every theorem passed Pass-1 Lean compilation and Pass-2 standard-axiom audit with zero gaps. -/",
            "",
            "set_option maxRecDepth 10000",
            "set_option maxHeartbeats 150000",
            "set_option linter.unusedVariables false",
            "set_option linter.unusedTactic false",
            "set_option linter.unreachableTactic false",
            "",
            "namespace EML.OvernightLaws",
            "",
            "open EML EML.Laws",
            "",
        ]
        for o in chunk:
            body.append(f"/-- Strategy: `{o.strategy}` · domain: {o.domain_desc} · sha256: `{o.source_sha256}` -/")
            body.append(o.lean_source.rstrip())
            body.append("")
        body.append("end EML.OvernightLaws\n")
        (parts_dir / f"{part_name}.lean").write_text("\n".join(body))

    index_lines = imports + [
        "",
        "/-! Exp 35: Index of Lean-4-verified laws proposed overnight on Radeon gfx1012 FP32.",
        f"Contains {len(proved)} kernel-verified theorems across DAG-diffusion, DAG-AR, and Dewey-AR proposers. -/",
        "",
    ]
    out_path.write_text("\n".join(index_lines))
    return {
        "n_proved": len(proved),
        "n_parts": len(chunks),
        "module_path": str(out_path),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify overnight ROCm law candidates strictly in Lean 4")
    ap.add_argument("--candidates", type=Path, default=DEFAULT_IN)
    ap.add_argument("--out-json", type=Path, default=DEFAULT_OUT_JSON)
    ap.add_argument("--out-lean", type=Path, default=DEFAULT_OUT_LEAN)
    ap.add_argument("--out-summary", type=Path, default=DEFAULT_SUMMARY)
    ap.add_argument("--max-verify", type=int, default=400, help="Max prioritized candidates to verify in Lean 4")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--shard-size", type=int, default=12)
    ap.add_argument("--timeout", type=int, default=60)
    args = ap.parse_args()

    if not args.candidates.exists():
        print(f"[Morning Verify] No candidate file found at {args.candidates}", flush=True)
        return

    # Load existing 176-law book for final novelty verification
    book = LawBook.from_rules_json(REPO / "laws" / "rules_n6_xy.json")
    prop_path = REPO / "laws" / "rules_proposed_lean.json"
    if prop_path.exists():
        pb = LawBook.from_rules_json(prop_path)
        for e in pb.seed_entries:
            k = canonical_law_key(e.lhs, e.rhs)
            if k not in book._keys:
                book.seed_entries.append(e)
                book._keys.add(k)

    raw_recs: list[dict[str, Any]] = []
    seen_keys: set[tuple[bytes, bytes]] = set(book._keys)
    for line in args.candidates.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
            lhs = deserialize(bytes.fromhex(r["lhs_hex"]))
            rhs = deserialize(bytes.fromhex(r["rhs_hex"]))
            k = canonical_law_key(lhs, rhs)
            if k in seen_keys or book.novelty_rejection_reason(lhs, rhs) is not None:
                continue
            seen_keys.add(k)
            r["_lhs_node"] = lhs
            r["_rhs_node"] = rhs
            raw_recs.append(r)
        except Exception:
            continue

    # Stratified selection across domains (<global>, <real>, <strip>), model families, and sizes 7..18
    # so morning Lean 4 proofs cover every family, domain, and depth band cleanly.
    raw_recs.sort(key=lambda r: -float(r.get("log_prob", -99.0)))
    selected: list[dict[str, Any]] = []
    chosen_ids: set[int] = set()

    def _take(pred, quota: int) -> None:
        # Round-robin across sizes and families within the predicate
        buckets: dict[tuple[str, int], list[tuple[int, dict[str, Any]]]] = {}
        for idx, r in enumerate(raw_recs):
            if idx in chosen_ids or not pred(r):
                continue
            bkey = (str(r.get("family", "")), int(r.get("max_size", 7)))
            buckets.setdefault(bkey, []).append((idx, r))
        keys = sorted(buckets.keys(), key=lambda x: (x[1], x[0]))
        taken = 0
        pos = 0
        while taken < quota and keys:
            next_keys = []
            for bk in keys:
                if taken >= quota:
                    break
                lst = buckets[bk]
                if pos < len(lst):
                    idx, r = lst[pos]
                    chosen_ids.add(idx)
                    selected.append(r)
                    taken += 1
                    if pos + 1 < len(lst):
                        next_keys.append(bk)
            keys = next_keys
            pos += 1

    q_global = int(args.max_verify * 0.68)
    q_real = int(args.max_verify * 0.28)
    q_other = max(0, args.max_verify - q_global - q_real)
    _take(lambda r: r["dom_tok"] == "<global>", q_global)
    _take(lambda r: r["dom_tok"] in ("<real>", "<pos_real>"), q_real)
    _take(lambda r: r["dom_tok"] == "<strip>", q_other)
    if len(selected) < args.max_verify:
        _take(lambda _r: True, args.max_verify - len(selected))
    print(
        f"[Morning Verify] Loaded {len(raw_recs)} unique novel probe-true candidates; "
        f"verifying top {len(selected)} in Lean 4 ({args.workers} workers)...",
        flush=True,
    )

    tasks = [
        ConjectureTask(
            name=f"overnight_law_{i}",
            lhs=r["_lhs_node"],
            rhs=r["_rhs_node"],
            holds=tuple(r["holds"]),
            label=DOM_TO_LABEL.get(r["dom_tok"], "real-line"),
            original_record=r,
        )
        for i, r in enumerate(selected)
    ]

    t0 = time.perf_counter()
    synth = LeanProofSynthesizer(
        lemma_index=LemmaIndex.from_repo(REPO),
        workers=args.workers,
        shard_size=args.shard_size,
        timeout=args.timeout,
    )
    outcomes = synth.synthesize_batch(tasks, max_strategies_per_task=4)
    elapsed = round(time.perf_counter() - t0, 2)

    proved_records: list[dict[str, Any]] = []
    by_family = Counter()
    by_domain = Counter()
    by_size = Counter()
    by_strategy = Counter()

    for task in tasks:
        o = outcomes[task.name]
        if not (o.proved and o.axioms_clean):
            continue
        r = task.original_record
        lhs, rhs = task.lhs, task.rhs
        dom_tok = r["dom_tok"]
        try:
            dec = decompile_law(lhs, rhs, dom_tok)
            human_math = dec.common_human_math
            human_latex = dec.common_latex
            human_mechanism = dec.mechanism
            human_english = dec.plain_english
            rec_fn = dec.recognized_function
        except Exception:
            human_math = ""
            human_latex = ""
            human_mechanism = ""
            human_english = ""
            rec_fn = None
        rec = {
            "name": task.name,
            "lhs": pretty(lhs),
            "rhs": pretty(rhs),
            "lhs_hex": serialize(lhs).hex(),
            "rhs_hex": serialize(rhs).hex(),
            "lhs_token": None if has_macro(lhs) else str(godel_encode(lhs)),
            "rhs_token": None if has_macro(rhs) else str(godel_encode(rhs)),
            "size": internal_count(lhs),
            "rhs_size": internal_count(rhs),
            "max_size": max(internal_count(lhs), internal_count(rhs)),
            "label": DOM_TO_LABEL.get(dom_tok, "real-line"),
            "holds": list(task.holds),
            "dom_tok": dom_tok,
            "lean_theorem": f"EML.OvernightLaws.{task.name}",
            "lean_status": "proved",
            "lean_domain": o.domain_desc,
            "lean_axioms": list(o.axioms),
            "proof_strategy": o.strategy,
            "source_sha256": o.source_sha256,
            "family": r.get("family", "unknown"),
            "source": r.get("source", ""),
            "round_found": r.get("round", 0),
            "dag_tokens": r.get("dag_tokens", 0),
            "raw_tokens": r.get("raw_tokens", 0),
            "human_math": human_math,
            "human_latex": human_latex,
            "human_mechanism": human_mechanism,
            "human_english": human_english,
            "recognized_function": rec_fn,
            "origin": "overnight_rocm_gfx1012",
        }
        proved_records.append(rec)
        by_family[rec["family"]] += 1
        by_domain[dom_tok] += 1
        by_size[str(rec["max_size"])] += 1
        by_strategy[o.strategy] += 1

    args.out_json.write_text(json.dumps(proved_records, indent=2) + "\n")
    mod_info = write_overnight_lean_module(outcomes, args.out_lean, part_size=30)

    # Compile EML.OvernightLaws with lake build to guarantee 100% project-level Lean verification
    lake_ok = False
    lake_out = ""
    if proved_records:
        proc = subprocess.run(
            [LAKE, "build", "EML.OvernightLaws"],
            cwd=LEAN_PROJECT,
            capture_output=True,
            text=True,
            timeout=300,
        )
        lake_ok = proc.returncode == 0
        lake_out = (proc.stdout + proc.stderr)[-800:]

    # Build RunPod handoff manifest
    ckpt_dir = args.candidates.parent / "checkpoints"
    ckpts = {p.name: {"path": str(p), "bytes": p.stat().st_size} for p in sorted(ckpt_dir.glob("*.pt"))} if ckpt_dir.exists() else {}
    state_path = args.candidates.parent / "state.json"
    overnight_state = json.loads(state_path.read_text()) if state_path.exists() else {}

    summary = {
        "candidates_total_unique": len(raw_recs),
        "candidates_attempted_lean": len(tasks),
        "lean_proved_count": len(proved_records),
        "lean_acceptance_rate": round(len(proved_records) / max(1, len(tasks)), 4),
        "elapsed_lean_s": elapsed,
        "lake_build_ok": lake_ok,
        "by_family": dict(by_family),
        "by_domain": dict(by_domain),
        "by_size": dict(sorted(by_size.items(), key=lambda x: int(x[0]))),
        "by_strategy": dict(by_strategy),
        "module_info": mod_info,
        "out_json": str(args.out_json),
        "overnight_rounds_completed": overnight_state.get("round_idx", 0),
        "overnight_raw_proposed": overnight_state.get("total_raw_candidates", 0),
        "lake_tail": lake_out,
    }
    args.out_summary.write_text(json.dumps(summary, indent=2) + "\n")

    handoff = {
        "created_from": "Radeon gfx1012 FP32 overnight sweep (Exp 35)",
        "total_lean_proved_book_now": 116 + 60 + len(proved_records),
        "seed_116_proved": 116,
        "proposed_60_proved": 60,
        "overnight_proved": len(proved_records),
        "checkpoints": ckpts,
        "verified_books": [
            str(REPO / "laws" / "rules_n6_xy.json"),
            str(REPO / "laws" / "rules_proposed_lean.json"),
            str(args.out_json),
        ],
        "runpod_tracks": [
            {
                "track": "1_deep_law_proposers",
                "description": "Continue DagMacroExpansionDiffusion & DagMacroLawProposer (d=384, L=8-12, BF16) + MAP-Elites QD from tonight's checkpoints and expanded Lean-proved book (targeting sizes 12-20+).",
                "inputs": ["experiments/overnight_rocm/checkpoints/*.pt", "laws/rules_overnight_lean.json"],
            },
            {
                "track": "2_formula_hunter_ood",
                "description": "Scale ResidualTreeDecoder + TreeExpansionDiffusion (80%+ OOD ensemble) on the 115k+ Rust 8-probe frontier (sizes <= 8-11).",
                "entrypoint": "experiments/exp9_scale.py + eml/size_diffusion.py",
            },
            {
                "track": "3_noncommuting_quantum_lie_identities",
                "description": "Run non-commuting matrix/operator quantum, Lie/BCH, and Trotter-Suzuki identity & algorithm discovery ([A, B] != 0) alongside RunPod.",
                "modules": [
                    "eml/lie_trotter_discovery.py",
                    "eml/quantum_algo.py",
                    "eml/unnamed_quantum_discovery.py",
                    "eml/quantum_attention.py",
                ],
            },
        ],
        "recommended_runpod_continuation": (
            "Copy experiments/overnight_rocm/checkpoints/*.pt and laws/rules_*.json to RunPod, "
            "then launch Track 1 (deep DAG diffusion/AR law proposers), Track 2 (exp9_scale + TreeExpansionDiffusion), "
            "and Track 3 (non-commuting quantum/Lie/Trotter identity & algorithm discovery) on NVIDIA CUDA BF16."
        ),
    }
    DEFAULT_HANDOFF.write_text(json.dumps(handoff, indent=2) + "\n")

    print(
        f"[Morning Verify] DONE in {elapsed}s | PROVED {len(proved_records)}/{len(tasks)} "
        f"({summary['lean_acceptance_rate']*100:.1f}%) | lake_build_ok={lake_ok} | "
        f"by_size={summary['by_size']} | by_family={summary['by_family']} | by_domain={summary['by_domain']}",
        flush=True,
    )


if __name__ == "__main__":
    main()
