"""Exp 9 identity & rewrite proposer over ``{E, 1, x, y, =}``.

Trains a KV-cached ``TDecoder`` on ``{1, x, y}`` identities (both the
``rules_n6_xy.json`` basis and mined equivalence pairs from ``LawLibrary(5)``),
then proposes unseen candidate identities ``lhs = rhs`` at sizes 6--8, filters
out training pairs, judges candidates with ``eml.laws.judge`` (all 6 filters),
checks derivability from the ``n <= 6`` basis (``eml.ruler.derivable``), and
extracts analytic sectors where applicable.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import decoder as D, laws, rankers as R, ruler  # noqa: E402
from eml.canonical import deserialize, serialize          # noqa: E402
from eml.corpus import to_tokens                          # noqa: E402
from eml.lawlib import STRATA, LawLibrary, vec_eval       # noqa: E402
from eml.novelty import classify_relationship             # noqa: E402
from eml.sectors import extract_rule_domain               # noqa: E402
from eml.tree import internal_count, pretty               # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ID_TOKS = ("E", "1", "x", "y", "=")
BOS_ID = len(ID_TOKS)


def _lhs_features(lhs_list, pts):
    cols = pts.cols(["generic"])[:6]
    # Pad/repeat the 6 generic probes + 2 strip probes to match FEAT=32 (8 probes).
    scols = np.concatenate([cols, pts.cols(["strip"])[:2]])
    rows = []
    for t in lhs_list:
        v, _, bad, amb = vec_eval(t, pts.x[scols], pts.y[scols])
        v = np.where(bad | amb | ~np.isfinite(v), 0.0 + 0j, v)
        rows.append(v)
    return R.target_features(np.stack(rows))


def basis_pairs(path=ROOT / "laws" / "rules_n6_xy.json") -> list:
    """Live basis rules only (``eml.rulebook.live``): refuted, stale and
    probes-only records are not training positives.

    Known gap (separate task): the pairs built from these records drop the
    grade, so ``probes-full`` and ``probes-sampled`` train alike."""
    from eml import rulebook
    return rulebook.live(path)


def _load_training_pairs(pts):
    pairs = []
    seen = set()
    rules = basis_pairs()
    for r in rules:
        lhs = deserialize(bytes.fromhex(r["lhs_hex"]))
        rhs = deserialize(bytes.fromhex(r["rhs_hex"]))
        key = (serialize(lhs), serialize(rhs))
        if key not in seen:
            seen.add(key)
            pairs.append((lhs, rhs))
    lib = LawLibrary.build(5, ("1", "x", "y"), points=pts)
    mined = laws.mine(lib, random_search=False)
    for idn in mined.identities:
        if idn.alive:
            key = (serialize(idn.lhs), serialize(idn.rhs))
            if key not in seen:
                seen.add(key)
                pairs.append((idn.lhs, idn.rhs))
    return pairs, seen, rules


def _parse_id_seq(seq):
    from eml.corpus import from_tokens
    eq = ID_TOKS.index("=")
    pos = seq.index(eq)
    lhs = from_tokens([ID_TOKS[i] for i in seq[:pos]])
    rhs = from_tokens([ID_TOKS[i] for i in seq[pos + 1:]])
    return lhs, rhs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--d", type=int, default=128)
    ap.add_argument("--layers", type=int, default=3)
    ap.add_argument("--heads", type=int, default=4)
    ap.add_argument("--steps", type=int, default=600)
    ap.add_argument("--batch", type=int, default=128)
    ap.add_argument("--samples", type=int, default=1200)
    ap.add_argument("--max-size", type=int, default=7)
    ap.add_argument("--min-lhs", type=int, default=4)
    ap.add_argument("--temp", type=float, default=1.15)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", default=str(HERE / "exp9_identities_summary.json"))
    args = ap.parse_args()

    torch.set_num_threads(args.threads)
    t0 = time.time()
    lib = LawLibrary.build(4, ("1", "x", "y"))
    pts = lib.points
    pairs, seen_pairs, rules_json = _load_training_pairs(pts)
    print(f"loaded {len(pairs)} training identity pairs over {{1,x,y}}", flush=True)

    seqs = [D.encode(to_tokens(l) + ["="] + to_tokens(r), ID_TOKS) for l, r in pairs]
    feats = _lhs_features([l for l, _ in pairs], pts)
    inp, tgt = D.pack(seqs, bos_id=BOS_ID)
    model = D.make_model("transformer", args.d, args.layers, heads=args.heads,
                         max_len=max(64, inp.shape[1] + 20),
                         out_vocab=len(ID_TOKS), in_vocab=len(ID_TOKS) + 1)
    D.train(model, (torch.as_tensor(feats), inp, tgt), None, args.steps, batch=args.batch,
            lr=1e-3, log_every=max(150, args.steps // 4))
    model.eval()

    # Load n<=6 rules for derivability check
    basis_rules = [
        ruler.rule_from_record(r)
        for r in rules_json
    ]

    # Condition on a diverse set of LHS prompts (from size-5/6 expressions + zero prompt)
    rng = np.random.default_rng(17)
    prompt_idx = rng.choice(len(feats), size=min(12, len(feats)), replace=False)
    prompt_feats = np.vstack([np.zeros((1, R.FEAT), dtype=np.float32), feats[prompt_idx]])
    per_prompt = max(64, args.samples // len(prompt_feats))
    gen = D.sample_identities(model, prompt_feats, ID_TOKS, args.max_size, per_prompt,
                              temp=args.temp, min_lhs=args.min_lhs, eq_mode=True, seed=17)

    proposed = []
    seen_cand = set(seen_pairs)
    for _, tok_seqs in gen:
        for seq in tok_seqs:
            lhs, rhs = _parse_id_seq(seq)
            if lhs == rhs:
                continue
            k = (serialize(lhs), serialize(rhs))
            k_rev = (k[1], k[0])
            if k in seen_cand or k_rev in seen_cand:
                continue
            seen_cand.add(k)
            proposed.append((lhs, rhs))

    alive_hits = []
    non_derivable = []
    budget = ruler.Budget()
    for lhs, rhs in proposed:
        idn = laws.judge(lhs, rhs, points=pts, random_search=True)
        if not idn.alive:
            continue
        ok, _ = ruler.derivable(lhs, rhs, idn.holds, basis_rules, budget, pts)
        dom = extract_rule_domain(lhs, rhs)
        nov = classify_relationship(lhs, rhs, "all_complex")
        rec = {
            "lhs": pretty(lhs),
            "rhs": pretty(rhs),
            "lhs_size": internal_count(lhs),
            "rhs_size": internal_count(rhs),
            "label": idn.label,
            "holds": list(idn.holds),
            "mod2pi": idn.mod2pi,
            "derivable_from_n6": bool(ok),
            "sector_kind": dom.kind if dom else None,
            "novelty": nov["novelty"],
        }
        alive_hits.append(rec)
        if not ok:
            non_derivable.append(rec)

    summary = {
        "train_pairs": len(pairs),
        "unique_novel_proposals": len(proposed),
        "judge_alive": len(alive_hits),
        "non_derivable_from_n6": len(non_derivable),
        "seconds": round(time.time() - t0, 1),
        "non_derivable_examples": non_derivable[:25],
        "alive_examples": alive_hits[:25],
    }
    Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")
    print(f"proposed {len(proposed)} unique unseen pairs -> {len(alive_hits)} alive -> "
          f"{len(non_derivable)} non-derivable from n<=6 ({summary['seconds']}s)")
    for rec in non_derivable[:10]:
        print(f"  NEW [{rec['label']}] ({rec['lhs_size']},{rec['rhs_size']}): {rec['lhs']} = {rec['rhs']}")


if __name__ == "__main__":
    main()
