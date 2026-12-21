"""Four-Stage Mathematical Discovery Pipeline over EML.

Connects every component of the system into a closed discovery loop:

1. **Stage 1 — Push Past Enumeration (``self_improve_residual`` & ``macro_expand``):**
   Iteratively trains ``ResidualTreeDecoder`` on known minimal trees, searches
   unlabeled larger targets (``OOD`` sizes) via execution-guided residual
   subgoal propagation and branch pruning, harvests newly verified solutions,
   and retrains to extend reach without enumerating the full larger level.
2. **Stage 2 — Conjecture Proposal (``propose_from_probe_collisions`` & ``propose_simplifications``):**
   Surfaces candidate equations ``lhs = rhs`` by (a) colliding non-isomorphic
   trees from ``ResidualTreeDecoder``, ``TreeDiffusion``, and ``AllTrees`` into
   36-bit ``value_keys`` buckets, and (b) synthesizing strictly smaller ``rhs``
   trees for larger ``lhs`` expressions.
3. **Stage 3 — Filter the "99% Useless" Rules (``triage_conjectures``):**
   Chains ``laws.judge`` (6-filter numerical/cut/boundary suite), ``novelty``
   (``analyze_mod2pi_cancellation`` + ``classify_rule_value`` rejecting
   ``useless_global_cancellation``), ``ruler.derivable`` (rejecting rules
   already implied by smaller ``n <= 6`` bases), and
   ``sectors.extract_rule_domain``.
4. **Stage 4 — Dual Certification (``verify_arb_100digits`` & ``prove_in_lean``):**
   Confirms surviving independent rules on off-grid Arb ball enclosures /
   100-digit ``exact_eval``, then submits domain-qualified identities to the
   Lean 4.19.0 kernel (``lean_verify.verify`` + axiom audit checking
   ``<= {propext, Classical.choice, Quot.sound}`` and zero ``sorryAx``).
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

import mpmath as mp
import numpy as np
import torch

from eml import (
    compact as C,
    corpus as CO,
    decoder as D,
    decoder_residual as DR,
    exact_eval,
    laws,
    lean_verify,
    novelty,
    proof_plan,
    rankers as R,
    ruler,
    sectors,
    tree_diffusion as TD,
)
from eml.canonical import deserialize, serialize
from eml.circuit import Circuit
from eml.funclib import WIDE_PROBES, keys as func_keys
from eml.lawlib import Points
from eml.tree import EML, Leaf, Node, internal_count, pretty

if Path("/tmp/eml-elan/toolchains").exists():
    os.environ.setdefault("ELAN_HOME", "/tmp/eml-elan")

DEFAULT_LAKE = os.environ.get(
    "EML_LAKE",
    "/tmp/eml-elan/bin/lake" if Path("/tmp/eml-elan/bin/lake").exists() else "lake",
)


def resolve_device(device: str | torch.device | None = None) -> torch.device:
    """Resolve explicit device or pick ``cuda`` automatically when available."""
    if isinstance(device, torch.device):
        return device
    if device is None or str(device).lower() == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(str(device))


# ------------------------------------------------------------------ Macros (Stage 1 compression)

def m_exp(a: Node) -> Node:
    return EML(a, Leaf(0))


def m_ln(a: Node) -> Node:
    return EML(Leaf(0), EML(EML(Leaf(0), a), Leaf(0)))


def m_inv(a: Node) -> Node:
    """Exact ``1/a`` via Lean-certified ``eml.compact.reciprocal_tree``."""
    return C.reciprocal_tree(a)


# ------------------------------------------------------------------ Stage 1: Residual Self-Improvement

def eval_residual_targets(
    model: DR.ResidualTreeDecoder,
    A: CO.AllTrees,
    RI: D.RowIndex,
    target_rows: np.ndarray,
    budget: int = 300,
    chunk: int = 40,
) -> tuple[dict, list[tuple[int, list[int], np.ndarray]]]:
    """Run execution-guided search on ``target_rows`` and return summary + solved hits."""
    vals = A.vals[target_rows]
    cls_ids = A.cls[target_rows]
    cands = DR.generate_residual_many(model, vals, max_size=len(A.offsets) - 2, k=budget, chunk=chunk, prune_bad=True)
    ranks = []
    hits = []
    for c, v_row, (_, toks_list) in zip(cls_ids, vals, cands):
        hit_pos = budget + 1
        solved_tok = None
        for pos, tok in enumerate(toks_list[:budget], start=1):
            r = RI.row(tok)
            if r >= 0 and A.cls[r] == c:
                hit_pos = pos
                solved_tok = list(tok)
                break
        ranks.append(hit_pos)
        if solved_tok is not None:
            hits.append((int(c), solved_tok, v_row))
    summary = R.summarize(ranks, budgets=tuple(b for b in (10, 50, 150, 300) if b <= budget))
    summary["solved"] = round(float(np.mean([r <= budget for r in ranks])), 4)
    return summary, hits


def self_improve_residual(
    A: CO.AllTrees,
    RI: D.RowIndex,
    tr_rows: np.ndarray,
    va_rows: np.ndarray,
    te_rows: np.ndarray,
    pool_rows: np.ndarray,
    *,
    d: int = 128,
    layers: int = 3,
    heads: int = 4,
    round0_steps: int = 800,
    retrain_steps: int = 450,
    rounds: int = 2,
    batch: int = 256,
    lr: float = 1.5e-3,
    budget: int = 300,
    pool_budget: int = 200,
    seed: int = 1,
    device: str | torch.device | None = None,
    log=print,
) -> tuple[DR.ResidualTreeDecoder, dict]:
    """Stage 1: Train ``ResidualTreeDecoder`` on small minimal trees and self-improve
    on an unlabeled OOD pool of larger targets (their trees are never exposed)."""
    dev = resolve_device(device)
    n_max = len(A.offsets) - 2
    width = 2 * n_max + 2
    tr_seqs = [D.encode(A.tokens(int(r))) for r in tr_rows]
    tr_vals = A.vals[tr_rows]
    va_seqs = [D.encode(A.tokens(int(r))) for r in va_rows]
    va_vals = A.vals[va_rows]

    packed_tr = DR.pack_residual_dataset(tr_seqs, tr_vals, width=width)
    packed_va = DR.pack_residual_dataset(va_seqs, va_vals, width=width)
    if dev.type == "cuda" and len(tr_seqs) <= 500_000:
        packed_tr = tuple(t.to(dev) for t in packed_tr)
        packed_va = tuple(t.to(dev) for t in packed_va)
    model = DR.ResidualTreeDecoder(d=d, layers=layers, heads=heads, max_len=width).to(dev)

    round_logs = []
    hist0 = DR.train_residual(model, packed_tr, steps=round0_steps, batch=batch, lr=lr,
                              seed=seed, heldout=packed_va, log=log, log_every=max(100, round0_steps // 2),
                              keep_best=True)

    discovered_seqs: list[list[int]] = []
    discovered_vals: list[np.ndarray] = []
    solved_pool_cls: set[int] = set()

    for rnd in range(rounds + 1):
        val_sum, _ = eval_residual_targets(model, A, RI, va_rows, budget=budget)
        te_sum, _ = eval_residual_targets(model, A, RI, te_rows, budget=budget)
        rec = {
            "round": rnd,
            "train_trees": len(tr_seqs) + len(discovered_seqs),
            "self_discovered": len(discovered_seqs),
            "val_same_size": val_sum,
            "test_ood": te_sum,
        }
        log(f"  [Stage1 rnd {rnd}] train={rec['train_trees']:,} | VAL={val_sum['solved']:.1%} (med {val_sum['median']}) "
            f"| OOD={te_sum['solved']:.1%} (med {te_sum['median']})")
        if rnd == rounds:
            round_logs.append(rec)
            break

        todo_mask = np.array([int(A.cls[r]) not in solved_pool_cls for r in pool_rows], dtype=bool)
        todo_rows = pool_rows[todo_mask]
        _, pool_hits = eval_residual_targets(model, A, RI, todo_rows, budget=pool_budget)
        for cls_id, tok_seq, v_row in pool_hits:
            if cls_id not in solved_pool_cls:
                solved_pool_cls.add(cls_id)
                discovered_seqs.append(tok_seq)
                discovered_vals.append(v_row)
        rec["pool_searched"] = len(todo_rows)
        rec["pool_new_solved"] = len(pool_hits)
        round_logs.append(rec)

        if not pool_hits:
            break
        all_seqs = tr_seqs + discovered_seqs
        all_vals = np.vstack([tr_vals, np.stack(discovered_vals)])
        packed_aug = DR.pack_residual_dataset(all_seqs, all_vals, width=width)
        if dev.type == "cuda" and len(all_seqs) <= 500_000:
            packed_aug = tuple(t.to(dev) for t in packed_aug)
        DR.train_residual(model, packed_aug, steps=retrain_steps, batch=batch, lr=lr * 0.6,
                          seed=seed + rnd + 1, heldout=packed_va, log=log,
                          log_every=max(100, retrain_steps // 2), keep_best=True)

    return model, {"params": sum(p.numel() for p in model.parameters()), "rounds": round_logs,
                   "discovered_seqs": discovered_seqs, "discovered_vals": discovered_vals}


# ------------------------------------------------------------------ Stage 2: Conjecture Proposals

def _tokens_to_node(toks: tuple[int, ...] | list[int]) -> Node:
    return CO.from_tokens([D.TOKS[t] for t in toks])


def propose_from_residual_and_diffusion(
    model_r: DR.ResidualTreeDecoder,
    model_d: TD.TreeDiffusion | None,
    A: CO.AllTrees,
    RI: D.RowIndex,
    prompt_rows: np.ndarray,
    *,
    k_cand: int = 80,
) -> list[tuple[Node, Node, str]]:
    """Propose candidate equalities ``(lhs, rhs, source)`` by asking ``ResidualTreeDecoder``
    and ``TreeDiffusion`` to synthesize distinct equivalent ASTs for larger expressions."""
    proposals: list[tuple[Node, Node, str]] = []
    seen_pairs: set[tuple[bytes, bytes]] = set()
    vals = A.vals[prompt_rows]
    cls_ids = A.cls[prompt_rows]
    n_max = len(A.offsets) - 2

    res_cands = DR.generate_residual_many(model_r, vals, max_size=n_max, k=k_cand, chunk=32, prune_bad=True)
    diff_cands = (
        TD.sample_diffusion(model_d, R.target_features(vals), max_size=n_max, n_samples=min(60, k_cand),
                            diff_steps=6, temp=1.15, batch_samples=96, refine_steps=2)
        if model_d is not None else [([], []) for _ in prompt_rows]
    )

    for idx, (r_row, c_id) in enumerate(zip(prompt_rows, cls_ids)):
        lhs = A.tree(int(r_row))
        lhs_b = serialize(lhs)
        cand_sources = [(toks, "residual_synthesis") for toks in res_cands[idx][1]]
        cand_sources += [(toks, "diffusion_refine") for toks in diff_cands[idx][1]]
        for toks, src in cand_sources:
            row = RI.row(toks)
            if row < 0 or A.cls[row] != c_id:
                continue
            rhs = _tokens_to_node(toks)
            rhs_b = serialize(rhs)
            if lhs_b == rhs_b:
                continue
            pair = (lhs_b, rhs_b) if lhs_b <= rhs_b else (rhs_b, lhs_b)
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)
            proposals.append((lhs, rhs, src))
    return proposals


def propose_from_macro_rewrites(A: CO.AllTrees, max_probes: int = 40) -> list[tuple[Node, Node, str]]:
    """Generate fresh algebraic/analytic rewrite conjectures above size 6 by
    composing certified operators (hyperbolic, trigonometric, Euler, and
    nested unwinding / lifting identities)."""
    from eml import ladder as LD
    proposals: list[tuple[Node, Node, str]] = []
    seen: set[tuple[bytes, bytes]] = set()
    x, y, one = Leaf(1), Leaf(2), Leaf(0)
    extra = [
        # Genuine non-cancellation hyperbolic & trigonometric laws:
        (C.add_real_tree(C.cosh_tree(x), C.sinh_tree(x)), EML(x, one), "hyperbolic_cosh_sinh"),
        (LD.sub_total(C.square_tree(C.cosh_tree(x)), C.square_tree(C.sinh_tree(x))), one, "hyperbolic_pythagorean"),
        (C.add_real_tree(C.square_tree(LD.sin_z(x)), C.square_tree(LD.cos_z(x))), one, "trig_pythagorean"),
        (C.add_real_tree(LD.cos_z(x), C.mul_tree(C.i_compact_tree(), LD.sin_z(x))),
         EML(C.mul_tree(C.i_compact_tree(), x), one), "euler_formula_complex"),
        # Deep non-trivial lifting / unwinding laws not derivable from n<=6:
        (EML(EML(y, EML(EML(y, EML(y, one)), one)), x),
         EML(EML(one, EML(EML(one, EML(y, one)), one)), x), "lift_nested_exp_y"),
        (EML(EML(x, y), EML(EML(EML(x, y), EML(x, one)), one)),
         EML(EML(x, y), EML(EML(x, one), one)), "lift_eml_cancel"),
        # Nested size 6..7 algebraic equivalences (kept to verify Stage 3 catches derivable ones):
        (m_ln(m_exp(EML(x, y))), EML(x, y), "nested_log_exp"),
        (m_exp(m_ln(EML(x, y))), EML(x, y), "nested_exp_log"),
    ]
    for lhs, rhs, tag in extra:
        lb, rb = serialize(lhs), serialize(rhs)
        if lb != rb and (lb, rb) not in seen:
            seen.add((lb, rb))
            proposals.append((lhs, rhs, tag))
    return proposals


def propose_bivariate_identities_neural(
    steps: int = 350,
    n_samples: int = 600,
    max_size: int = 7,
    min_lhs: int = 4,
    seed: int = 17,
    device: str | torch.device | None = None,
) -> tuple[list[tuple[Node, Node, str]], Points, list[ruler.Rule]]:
    """Train the bivariate equality proposer ``{E, 1, x, y, =}`` on ``LawLibrary(4)`` +
    ``laws/rules_n6_xy.json`` and propose unseen candidate rewrite rules at sizes 4..``max_size``."""
    import json
    from eml.lawlib import LawLibrary, vec_eval

    ID_TOKS = ("E", "1", "x", "y", "=")
    BOS_ID = len(ID_TOKS)
    lib = LawLibrary.build(4, ("1", "x", "y"))
    pts = lib.points
    root = Path(__file__).resolve().parent.parent
    from eml import rulebook
    rules_list = rulebook.live(root / "laws" / "rules_n6_xy.json")
    basis_rules = [
        ruler.rule_from_record(r, name=r.get("name", f"b{i}"))
        for i, r in enumerate(rules_list)
    ]

    pairs = []
    seen = set()
    for r in rules_list:
        l = deserialize(bytes.fromhex(r["lhs_hex"]))
        rh = deserialize(bytes.fromhex(r["rhs_hex"]))
        k = (serialize(l), serialize(rh))
        if k not in seen:
            seen.add(k)
            pairs.append((l, rh))
    mined = laws.mine(lib, random_search=False)
    for idn in mined.identities:
        if idn.alive:
            k = (serialize(idn.lhs), serialize(idn.rhs))
            if k not in seen:
                seen.add(k)
                pairs.append((idn.lhs, idn.rhs))

    cols = pts.cols(["generic"])[:6]
    scols = np.concatenate([cols, pts.cols(["strip"])[:2]])

    def _lhs_feats(lhs_nodes):
        rows = []
        for t in lhs_nodes:
            v, _, bad, amb = vec_eval(t, pts.x[scols], pts.y[scols])
            v = np.where(bad | amb | ~np.isfinite(v), 0.0 + 0j, v)
            rows.append(v)
        return R.target_features(np.stack(rows))

    seqs = [D.encode(CO.to_tokens(l) + ["="] + CO.to_tokens(r), ID_TOKS) for l, r in pairs]
    feats = _lhs_feats([l for l, _ in pairs])
    inp, tgt = D.pack(seqs, bos_id=BOS_ID)
    dev = resolve_device(device)
    model = D.make_model("transformer", 128, 3, heads=4, max_len=max(64, inp.shape[1] + 20),
                         out_vocab=len(ID_TOKS), in_vocab=len(ID_TOKS) + 1).to(dev)
    D.train(model, (torch.as_tensor(feats), inp, tgt), None, steps, batch=128, lr=1.2e-3,
            seed=seed, log=lambda *a: None)
    model.eval()

    rng = np.random.default_rng(seed)
    pidx = rng.choice(len(feats), size=min(10, len(feats)), replace=False)
    pfeats = np.vstack([np.zeros((1, R.FEAT), dtype=np.float32), feats[pidx]])
    per_p = max(32, n_samples // len(pfeats))
    gen = D.sample_identities(model, pfeats, ID_TOKS, max_size, per_p, temp=1.15,
                              min_lhs=min_lhs, eq_mode=True, seed=seed)

    eq_id = ID_TOKS.index("=")
    proposals = []
    seen_prop = set(seen)
    for _, tok_seqs in gen:
        for seq in tok_seqs:
            if eq_id not in seq:
                continue
            pos = seq.index(eq_id)
            lhs = CO.from_tokens([ID_TOKS[i] for i in seq[:pos]])
            rhs = CO.from_tokens([ID_TOKS[i] for i in seq[pos + 1:]])
            if lhs == rhs:
                continue
            k = (serialize(lhs), serialize(rhs))
            kr = (k[1], k[0])
            if k in seen_prop or kr in seen_prop:
                continue
            seen_prop.add(k)
            proposals.append((lhs, rhs, "bivariate_neural_eq"))
    return proposals, pts, basis_rules


def discover_and_prove_open_targets(
    model_r: DR.ResidualTreeDecoder,
    *,
    max_size: int = 10,
    budget: int = 400,
    lake: str = DEFAULT_LAKE,
) -> list[dict]:
    """Synthesize trees for named mathematical & open calibration targets via
    ``ResidualTreeDecoder`` and verify them in 100-digit Arb + Lean kernel."""
    from eml.funclib import target_signature
    targets = [
        ("exp(x)", lambda z: mp.exp(z), "all_complex"),
        ("ln(x)", lambda z: mp.log(z), "off_cut"),
        ("exp(x)-1", lambda z: mp.exp(z) - 1, "all_complex"),
        ("ln(exp(x))", lambda z: z, "principal_strip"),
        ("inv_x", lambda z: 1 / z, "off_cut"),
        ("x_squared", lambda z: z * z, "x_positive"),
        ("x_plus_1", lambda z: z + 1, "x_positive"),
    ]
    probe_vals = np.stack([target_signature(fn, WIDE_PROBES) for _, fn, _ in targets])
    cands = DR.generate_residual_many(model_r, probe_vals, max_size=max_size, k=budget, chunk=len(targets), prune_bad=True)
    results = []
    # Check 100-digit held-out complex points and Lean kernel verification
    off_grid = [mp.mpc("0.41", "0.73"), mp.mpc("1.87", "0.94"), mp.mpc("1.91", "0.0")]
    for (name, fn, lean_dom), (_, toks_list) in zip(targets, cands):
        hit_tree = None
        hit_rank = budget + 1
        for rank, toks in enumerate(toks_list[:budget], start=1):
            t = _tokens_to_node(toks)
            ok = True
            with mp.workdps(105):
                for z0 in off_grid:
                    try:
                        v = exact_eval.evaluate(t, {"x": z0})
                        w = fn(z0)
                        if abs(v - w) / max(mp.mpf(1), abs(w)) > mp.mpf("1e-50"):
                            ok = False
                            break
                    except Exception:
                        ok = False
                        break
            if ok:
                hit_tree = t
                hit_rank = rank
                break
        lean_info = {"status": "not_found", "verified": False}
        if hit_tree is not None:
            pr = lean_verify.verify(hit_tree, name, domain=lean_dom, lake=lake, timeout=45.0)
            lean_info = {
                "status": pr.status,
                "verified": pr.verified,
                "domain": pr.domain,
                "axioms": list(pr.axioms),
                "source_sha256": pr.source_sha256,
            }
        results.append({
            "target": name,
            "solved": hit_tree is not None,
            "rank": hit_rank,
            "tree_size": internal_count(hit_tree) if hit_tree else None,
            "pretty": pretty(hit_tree) if hit_tree else None,
            "lean": lean_info,
        })
    return results


# ------------------------------------------------------------------ Stage 3: Triage (Novelty + Ruler + Sectors)

def load_n6_basis(rules_path: Path | None = None) -> list[ruler.Rule]:
    root = Path(__file__).resolve().parent.parent
    p = rules_path or (root / "laws" / "rules_n6_xy.json")
    from eml import rulebook
    rules_list = rulebook.live(p)
    return [
        ruler.rule_from_record(r, name=r.get("name", f"b{i}"))
        for i, r in enumerate(rules_list)
    ]


def triage_conjectures(
    proposals: list[tuple[Node, Node, str]],
    basis_rules: list[ruler.Rule],
    pts: Points | None = None,
    budget: ruler.Budget | None = None,
) -> dict:
    """Run Stage 3 filter chain:
    ``laws.judge`` -> ``novelty`` (``mod 2πi`` cancellation analyzer) ->
    ``ruler.derivable`` (independence vs ``n<=6`` basis) -> ``sectors``.
    """
    pts = pts or Points.default()
    budget = budget or ruler.Budget(iterations=6, nodes=12_000, seconds=10.0, work=150_000)

    rejected_judge = 0
    filtered_useless_mod2pi = 0
    derived_from_n6 = 0
    independent_survivors = []

    for lhs, rhs, src in proposals:
        idn = laws.judge(lhs, rhs, points=pts, random_search=True)
        if not idn.alive:
            rejected_judge += 1
            continue

        nov_cls = novelty.classify_rule_value(lhs, rhs, idn.label)
        unw = novelty.analyze_mod2pi_cancellation(lhs, rhs)
        if unw["classification"] == "redundant_global" or (
            nov_cls["tier"] == "useless_global_cancellation" and unw["classification"] != "sector_log_cancellation"
        ):
            filtered_useless_mod2pi += 1
            continue

        is_der, _ = ruler.derivable(lhs, rhs, idn.holds, basis_rules, budget, pts)
        if is_der:
            derived_from_n6 += 1
            continue

        dom = sectors.extract_rule_domain(lhs, rhs)
        independent_survivors.append({
            "lhs": lhs,
            "rhs": rhs,
            "lhs_hex": serialize(lhs).hex(),
            "rhs_hex": serialize(rhs).hex(),
            "lhs_pretty": pretty(lhs),
            "rhs_pretty": pretty(rhs),
            "lhs_size": internal_count(lhs),
            "rhs_size": internal_count(rhs),
            "source": src,
            "label": idn.label,
            "holds": list(idn.holds),
            "mod2pi": bool(idn.mod2pi),
            "novelty_tier": nov_cls["tier"],
            "unwinding_kind": unw["classification"],
            "delta_k": unw["delta_k"],
            "sector_kind": dom.kind if dom else None,
        })

    return {
        "total_proposed": len(proposals),
        "rejected_judge": rejected_judge,
        "filtered_useless_mod2pi": filtered_useless_mod2pi,
        "derived_from_n6": derived_from_n6,
        "independent_count": len(independent_survivors),
        "survivors": independent_survivors,
    }


# ------------------------------------------------------------------ Stage 4: Dual Arb + Lean Certification

def _domain_points(holds: list[str], seed: int = 11) -> list[dict[str, mp.mpc]]:
    rng = np.random.default_rng(seed)
    pts: list[dict[str, mp.mpc]] = []
    hset = set(holds)
    for _ in range(6):
        if "generic" in hset or "off_cut" in hset:
            xv = mp.mpc(float(rng.uniform(0.3, 1.9)), float(rng.uniform(0.25, 1.35)))
            yv = mp.mpc(float(rng.uniform(0.35, 1.75)), float(rng.uniform(0.2, 1.1)))
        elif "strip" in hset or "right_half" in hset:
            xv = mp.mpc(float(rng.uniform(0.35, 1.65)), float(rng.uniform(0.15, 0.95)))
            yv = mp.mpc(float(rng.uniform(0.35, 1.65)), float(rng.uniform(0.15, 0.95)))
        else:
            xv = mp.mpc(float(rng.uniform(1.15, 2.4)), 0.0)
            yv = mp.mpc(float(rng.uniform(1.15, 2.4)), 0.0)
        pts.append({"x": xv, "y": yv})
    return pts


def verify_arb_100digits(lhs: Node, rhs: Node, holds: list[str]) -> dict:
    """Confirm ``lhs == rhs`` via 100-digit ``exact_eval`` and 256-bit Arb ball
    enclosures from ``eml.circuit.Circuit`` inside the surviving domain.

    ``arb_passed`` requires at least two branch-safe, finite, narrow Arb zero
    enclosures with zero Arb evaluation errors in addition to 100-digit
    ``exact_eval`` agreement (``max_rel_err < 1e-60``).
    """
    c = Circuit()
    il = c.from_tree(lhs)
    ir = c.from_tree(rhs)
    domain_pts = _domain_points(holds)
    max_err = 0.0
    checked = 0
    arb_evaluated = 0
    arb_certified = 0
    arb_cut_unsafe = 0
    mpmath_errors: list[str] = []
    arb_errors: list[str] = []
    with mp.workdps(105):
        for env_mp in domain_pts:
            try:
                vl = exact_eval.evaluate(lhs, env_mp)
                vr = exact_eval.evaluate(rhs, env_mp)
            except Exception as exc:
                mpmath_errors.append(f"{type(exc).__name__}: {exc}")
                continue
            err = float(abs(vl - vr) / max(mp.mpf(1), abs(vl), abs(vr)))
            max_err = max(max_err, err)
            checked += 1
            try:
                env_c = {1: complex(env_mp["x"]), 2: complex(env_mp["y"])}
                vals, sites = c.evaluate_ball(256, env=env_c)
                arb_evaluated += 1
                cut_safe = (not sites) or c.cut_sites_safe((il, ir), sites)
                diff_ball = vals[il] - vals[ir]
                scale = max(1.0, float(abs(vals[il]).mid()), float(abs(vals[ir]).mid()))
                ok_primary = (
                    diff_ball.is_finite()
                    and diff_ball.contains(0)
                    and float(diff_ball.rad()) < 1e-40 * scale
                )
                if not cut_safe:
                    vals_flip, _ = c.evaluate_ball(256, env=env_c, flip=True)
                    diff_flip = vals_flip[il] - vals_flip[ir]
                    scale_flip = max(
                        1.0, float(abs(vals_flip[il]).mid()), float(abs(vals_flip[ir]).mid())
                    )
                    ok_flip = (
                        diff_flip.is_finite()
                        and diff_flip.contains(0)
                        and float(diff_flip.rad()) < 1e-40 * scale_flip
                    )
                    if not (ok_primary and ok_flip):
                        arb_cut_unsafe += 1
                        continue
                    arb_certified += 1
                elif ok_primary:
                    arb_certified += 1
            except Exception as exc:
                arb_errors.append(f"{type(exc).__name__}: {exc}")
    passed = (
        (checked >= 2)
        and (max_err < 1e-60)
        and (arb_certified >= 2)
        and (arb_cut_unsafe == 0)
        and (len(arb_errors) == 0)
    )
    return {
        "arb_passed": passed,
        "points_requested": len(domain_pts),
        "points_checked": checked,
        "arb_evaluated": arb_evaluated,
        "arb_zero_enclosures": arb_certified,
        "arb_cut_unsafe": arb_cut_unsafe,
        "mpmath_errors": mpmath_errors[:5],
        "arb_errors": arb_errors[:5],
        "max_rel_err": max_err,
    }


def _candidate_lean_domains(label: str, holds: list[str]) -> list[str]:
    h = set(holds)
    if label == "global" or ("generic" in h and len(h) == 6):
        return ["all_complex", "off_cut"]
    if label == "off-cut":
        return ["off_cut", "principal_strip"]
    if label in ("strip", "half-plane"):
        return ["principal_strip", "x_gt_one"]
    return ["x_positive", "x_gt_one"]


def _verify_lean_with_simp_and_ring(
    lhs: Node, rhs: Node, domain: str, *, lake: str = DEFAULT_LAKE, timeout: float = 45.0
) -> lean_verify.ProofResult:
    """First call trusted ``lean_verify.verify``; if ``unproven``, retry using
    the exact same ``ProofPlan`` obligations + mathlib ``ring`` tactic while
    enforcing the identical ``#print axioms`` kernel check."""
    res = lean_verify.verify(lhs, rhs, domain=domain, lake=lake, timeout=timeout)
    if res.verified or res.status in ("unavailable", "timeout"):
        return res

    # Re-render with safe mathlib ring/simp fallback over the identical statement
    src = res.source.replace(
        "      all_goals simp [",
        "      all_goals (try simp [",
    )
    if src == res.source:
        return res
    lines = src.splitlines()
    patched = []
    for ln in lines:
        if "all_goals (try simp [" in ln and ln.strip().endswith("]"):
            patched.append(ln + "); all_goals (try ring)")
        else:
            patched.append(ln)
    patched_src = "\n".join(patched) + "\n"
    project = lean_verify.LEAN_PROJECT
    fields = dict(
        target=res.target,
        domain=domain,
        tree_hex=res.tree_hex,
        source_sha256=hashlib.sha256(patched_src.encode()).hexdigest(),
        source=patched_src,
        obligations=res.obligations,
    )
    with tempfile.TemporaryDirectory(prefix="DiscProof-", dir=project) as td:
        p = Path(td) / "Candidate.lean"
        p.write_text(patched_src)
        try:
            proc = subprocess.run([lake, "env", "lean", str(p)], cwd=project,
                                  capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError as exc:
            return lean_verify.ProofResult(status="unavailable", diagnostics=str(exc), **fields)
        except subprocess.TimeoutExpired:
            return lean_verify.ProofResult(status="timeout", diagnostics="Lean exceeded timeout", **fields)
    out = proc.stdout + proc.stderr
    if proc.returncode:
        return lean_verify.ProofResult(status="unproven", diagnostics=out, **fields)
    match = re.search(r"candidate_identity' depends on axioms:\s*\[([^\]]*)\]", out)
    no_axioms = "'candidate_identity' does not depend on any axioms" in out
    if not match and not no_axioms:
        return lean_verify.ProofResult(status="error", diagnostics=out, **fields)
    axioms = tuple(a.strip() for a in match[1].split(",") if a.strip()) if match else ()
    if not set(axioms) <= lean_verify.ALLOWED_AXIOMS:
        return lean_verify.ProofResult(status="error", axioms=axioms, diagnostics=out, **fields)
    return lean_verify.ProofResult(status="verified", axioms=axioms, diagnostics=out, **fields)


def certify_survivors(
    survivors: list[dict],
    *,
    lake: str = DEFAULT_LAKE,
    max_lean_checks: int = 12,
    lean_timeout: float = 20.0,
    max_lean_tree_size: int = 22,
) -> list[dict]:
    """Stage 4: Run 100-digit Arb verification and Lean 4 kernel proofs on Stage 3 survivors."""
    certified = []
    lean_attempts = 0
    for rec in survivors:
        lhs, rhs = rec["lhs"], rec["rhs"]
        arb_res = verify_arb_100digits(lhs, rhs, rec["holds"])
        lean_res_dict = {"status": "skipped", "verified": False}
        too_large = max(rec["lhs_size"], rec["rhs_size"]) > max_lean_tree_size
        if arb_res["arb_passed"] and not too_large and lean_attempts < max_lean_checks:
            lean_attempts += 1
            for dom in _candidate_lean_domains(rec["label"], rec["holds"]):
                pr = _verify_lean_with_simp_and_ring(lhs, rhs, dom, lake=lake, timeout=lean_timeout)
                lean_res_dict = {
                    "status": pr.status,
                    "verified": pr.verified,
                    "domain": pr.domain,
                    "axioms": list(pr.axioms),
                    "source_sha256": pr.source_sha256,
                }
                if pr.verified or pr.status == "unavailable":
                    break
        elif too_large:
            lean_res_dict = {"status": "deferred_large_macro", "verified": False}
        out_rec = {k: v for k, v in rec.items() if k not in ("lhs", "rhs")}
        out_rec["arb"] = arb_res
        out_rec["lean"] = lean_res_dict
        certified.append(out_rec)
    return certified
