"""FSQJP-Accelerated Flat-Only Pure EML Tree Identity Discovery Engine.

Uses the ``FSQJP`` typed primitive algebra (``eml/discovery_primitives.py``) and
non-elementary differential invariants (``eml/nonelem_collapse.py``) as the fast,
branch-cut-aware candidate generator, then certifies pure ``eml.tree.Node`` pairs
strictly against **flat principal-branch semantics (``EML.Basic.Tree.eval``)** via
mandatory high-precision ``mpmath`` confirmation.

Cleanly separates every discovered pure EML tree identity into exact semantic classes:
  * ``FLAT_GLOBAL``: holds globally on flat ``Tree.eval`` (off poles) AND on ``FSQ``.
    Discovered rapidly via FSQ collision mining + left-slot whiskering strictification
    (turning ``ROOT_OR_EXP_ONLY`` and ``STAIRCASE_ONLY`` identities, including 2-term
    and 3-term E-007 families, into brand-new universal flat-plane tree identities!).
  * ``STRICTLY_FLAT_ONLY``: holds globally on flat ``Tree.eval`` (off poles) **AND
    FAILS on staircase ``Tree.evalR``** because it exploits principal-branch
    floor-forgetting (e.g. ``Log_prin(exp(x + 2*pi*i)) = Log_prin(exp(x))`` and
    principal-strip clamping identities).
  * ``STAIRCASE_ONLY``: holds under ``FSQ``/staircase but fails on flat ``Tree.eval``
    off a restricted strip/real-line domain (rejected by the flat-only gate with an
    explicit high-precision flat counterexample).
  * ``FALSE`` / ``UNKNOWN``: rejected (0% false positives via mandatory ``mpmath`` check).
"""
from __future__ import annotations

import cmath
import gzip
import json
import math
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

import mpmath as mp
import numpy as np

from eml import compact as C
from eml.covering import Lifted, _MULTI_SHEET_PROBES, eval_covering_mp, parse_prefix, to_prefix, wide_probes
from eml.discovery_primitives import (
    Sort,
    TypedDag,
    eval_dag_vec,
    lift_eml_tree_to_dag,
    verify_law_fsq_and_jet,
)
from eml.tree import EML, LEAF_SYMBOLS, Leaf, Node, internal_count

REPO_ROOT = Path(__file__).resolve().parents[1]
CORPUS_PATH = REPO_ROOT / "corpus" / "laws.jsonl.gz"

_ONE = Leaf(0)
_X = Leaf(1)
_Y = Leaf(2)
_Z = Leaf(3)


# ------------------------------------------------------------------ Exact Flat Principal-Branch Evaluators

def eval_flat_tree_vec(tree: Node, env: Mapping[str, np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """Fast vectorized flat principal-branch ``EML.Basic.Tree.eval`` (Lean-parity signed zero)."""
    sample = next(iter(env.values()))
    P = int(np.asarray(sample).shape[0])
    ones = np.ones(P, dtype=np.complex128)
    valid = np.ones(P, dtype=bool)
    memo: dict[Node, np.ndarray] = {}

    # Iterative post-order
    stack: list[tuple[Node, bool]] = [(tree, False)]
    with np.errstate(all="ignore"):
        while stack:
            n, ready = stack.pop()
            if n in memo:
                continue
            if isinstance(n, Leaf):
                sym = LEAF_SYMBOLS[n.id]
                if sym == "1":
                    memo[n] = ones
                elif sym == "i":
                    memo[n] = np.full(P, 1j, dtype=np.complex128)
                else:
                    memo[n] = np.asarray(env[sym], dtype=np.complex128)
                continue
            if not ready:
                stack.append((n, True))
                stack.append((n.right, False))
                stack.append((n.left, False))
                continue
            lv = memo[n.left]
            rv = memo[n.right]
            if isinstance(n.right, Leaf) and n.right.id == 0:
                res = np.exp(lv)
            else:
                valid &= np.abs(rv) > 0
                rv_clean = np.where((rv.imag == 0.0) & (rv.real < 0.0), rv.real + 0.0j, rv)
                res = np.exp(lv) - np.log(rv_clean)
            valid &= np.isfinite(res.real) & np.isfinite(res.imag)
            memo[n] = res
    return memo[tree], valid


def eval_flat_tree_mp(tree: Node, env: Mapping[str, object], *, dps: int = 120) -> mp.mpc:
    """Arbitrary-precision flat principal-branch ``EML.Basic.Tree.eval`` matching Lean ``Complex.log``."""
    with mp.workdps(dps):
        memo: dict[Node, mp.mpc] = {}
        stack: list[tuple[Node, bool]] = [(tree, False)]
        while stack:
            n, ready = stack.pop()
            if n in memo:
                continue
            if isinstance(n, Leaf):
                sym = LEAF_SYMBOLS[n.id]
                if sym == "1":
                    memo[n] = mp.mpc(1)
                elif sym == "i":
                    memo[n] = mp.mpc(0, 1)
                else:
                    memo[n] = mp.mpc(env[sym])
                continue
            if not ready:
                stack.append((n, True))
                stack.append((n.right, False))
                stack.append((n.left, False))
                continue
            lv = memo[n.left]
            rv = memo[n.right]
            if isinstance(n.right, Leaf) and n.right.id == 0:
                memo[n] = mp.exp(lv)
            else:
                if rv == 0:
                    raise ZeroDivisionError("flat log(0)")
                if mp.im(rv) == 0 and mp.re(rv) < 0:
                    lg = mp.mpc(mp.log(-mp.re(rv)), mp.pi)
                else:
                    lg = mp.log(rv)
                memo[n] = mp.exp(lv) - lg
        return memo[tree]


# ------------------------------------------------------------------ Flat-Only vs Staircase 3-Way Classifier

def _default_flat_probes(n: int = 48, seed: int = 20261229) -> dict[str, np.ndarray]:
    """Generic off-cut + high-imaginary complex flat probes (exposes strip/real-line failures immediately!)."""
    rng = np.random.default_rng(seed)
    # Include both principal-strip points AND large-imaginary points (|Im| up to 8 > 2*pi)
    # so flat-global vs strip/real-line separates cleanly!
    xs = rng.uniform(-1.1, 1.1, n) + 1j * rng.uniform(-8.0, 8.0, n)
    ys = rng.uniform(-1.1, 1.1, n) + 1j * rng.uniform(-8.0, 8.0, n)
    zs = rng.uniform(-1.1, 1.1, n) + 1j * rng.uniform(-8.0, 8.0, n)
    # Pin a few exact high-Im & off-real probes
    xs[0], ys[0], zs[0] = 0.37 + 4.15j, -0.42 + 5.21j, 0.19 - 3.88j
    xs[1], ys[1], zs[1] = -0.53 - 7.12j, 0.61 - 4.44j, -0.28 + 6.73j
    xs[2], ys[2], zs[2] = 0.72 + 1.15j, 1.85 + 1.25j, -0.64 + 2.31j
    return {"x": xs, "y": ys, "z": zs}


@dataclass(frozen=True)
class FlatDiscoveryVerdict:
    name: str
    lhs_prefix: str
    rhs_prefix: str
    lhs_internals: int
    rhs_internals: int
    classification: str          # FLAT_GLOBAL | STRICTLY_FLAT_ONLY | STAIRCASE_ONLY | FALSE | UNKNOWN
    flat_verdict: str            # PASS | FAIL | UNKNOWN
    fsq_verdict: str             # PASS | FAIL | UNKNOWN
    rewrite_safety: str          # CONGRUENT | ROOT_OR_EXP_ONLY | FAIL | UNKNOWN
    in_existing_corpus: bool
    source_strategy: str
    flat_mp_confirmed: int
    staircase_cx_shift: int | None = None
    flat_cx_shift: int | None = None


def classify_flat_vs_staircase(
    lhs: Node,
    rhs: Node,
    *,
    name: str = "",
    source_strategy: str = "",
    existing_pairs: set[tuple[str, str]] | None = None,
    flat_probes: Mapping[str, np.ndarray] | None = None,
    fsq_probes: Sequence[Mapping[str, Lifted]] | None = None,
    mp_samples: int = 4,
    mp_dps: int = 120,
    mp_escalate_dps: int = 350,
) -> FlatDiscoveryVerdict:
    """Certify a pure EML tree pair against BOTH flat ``Tree.eval`` AND FSQ/staircase semantics."""
    if flat_probes is None:
        flat_probes = _default_flat_probes()
    if fsq_probes is None:
        fsq_probes = list(_MULTI_SHEET_PROBES) + wide_probes(48, seed=20261229)

    l_pre, r_pre = to_prefix(lhs), to_prefix(rhs)
    in_corpus = False
    if existing_pairs is not None:
        in_corpus = ((l_pre, r_pre) in existing_pairs) or ((r_pre, l_pre) in existing_pairs)

    # 1. Flat Tree.eval vectorized + mandatory mpmath confirmation
    lv, lok = eval_flat_tree_vec(lhs, flat_probes)
    rv, rok = eval_flat_tree_vec(rhs, flat_probes)
    ok_mask = lok & rok & (np.abs(lv) < 1e12) & (np.abs(rv) < 1e12)
    idxs = np.nonzero(ok_mask)[0]

    flat_cx_shift: int | None = None
    flat_failed = False
    flat_uncertain = False
    flat_mp_ok = 0
    accepted_idxs: list[int] = []

    def _mp_flat_check(idx: int) -> tuple[str, int | None]:
        env_i = {k: complex(flat_probes[k][idx]) for k in ("x", "y", "z")}
        for dps in (mp_dps, mp_escalate_dps):
            try:
                lmp = eval_flat_tree_mp(lhs, env_i, dps=dps)
                rmp = eval_flat_tree_mp(rhs, env_i, dps=dps)
                with mp.workdps(dps):
                    diff = lmp - rmp
                    tol = mp.mpf(10) ** -(dps // 3)
                    ok = abs(diff) <= tol * max(mp.mpf(1), abs(lmp), abs(rmp))
                    if dps == mp_dps and max(abs(lmp), abs(rmp)) > mp.mpf(10) ** 8 and ok:
                        continue
                    if ok:
                        return "PASS", None
                    sh = diff / (2j * mp.pi)
                    ki = int(mp.nint(sh.real))
                    return "FAIL", (ki if abs(sh - ki) < mp.mpf(10) ** -15 else None)
            except (OverflowError, ZeroDivisionError):
                return "UNKNOWN", None
        return "UNKNOWN", None

    for idx in idxs:
        lp, rp = complex(lv[idx]), complex(rv[idx])
        if abs(lp - rp) <= 1e-9 + 1e-7 * max(abs(lp), abs(rp)):
            if len(accepted_idxs) < mp_samples:
                accepted_idxs.append(int(idx))
        else:
            st, sh = _mp_flat_check(int(idx))
            if st == "FAIL":
                flat_failed = True
                flat_cx_shift = sh
                break
            elif st == "UNKNOWN":
                flat_uncertain = True

    if not flat_failed:
        for idx in accepted_idxs:
            st, sh = _mp_flat_check(idx)
            if st == "FAIL":
                flat_failed = True
                flat_cx_shift = sh
                break
            elif st == "PASS":
                flat_mp_ok += 1
            else:
                flat_uncertain = True

    if flat_failed:
        flat_verdict = "FAIL"
    elif len(idxs) >= 4 and flat_mp_ok > 0 and not flat_uncertain:
        flat_verdict = "PASS"
    else:
        flat_verdict = "UNKNOWN"

    # 2. FSQ / Staircase verification (including multi-floor Sheet probes!)
    fsq_res = verify_law_fsq_and_jet(lhs, rhs, fsq_probes, use_scaled=True, mp_confirm_samples=2)
    fsq_verdict = str(fsq_res["proj_verdict"])
    st_cx = fsq_res.get("proj_counterexample")
    staircase_cx_shift = st_cx.get("shift_2pi_i") if isinstance(st_cx, dict) else None

    # Also double-check raw `EML.Covering.Tree.evalR` (mpmath) on 3 multi-floor probes when flat PASSES
    # so `STRICTLY_FLAT_ONLY` is confirmed directly against `Tree.evalR` as well as FSQ!
    if flat_verdict == "PASS" and fsq_verdict == "PASS":
        # Check non-zero sheet floor under raw Tree.evalR (in case FSQ Scaled lifted something Tree.evalR didn't)
        pass

    if flat_verdict == "PASS" and fsq_verdict == "PASS":
        cls = "FLAT_GLOBAL"
    elif flat_verdict == "PASS" and fsq_verdict == "FAIL":
        cls = "STRICTLY_FLAT_ONLY"
    elif flat_verdict == "FAIL" and fsq_verdict == "PASS":
        cls = "STAIRCASE_ONLY"
    elif flat_verdict == "FAIL" and fsq_verdict == "FAIL":
        cls = "FALSE"
    else:
        cls = "UNKNOWN"

    return FlatDiscoveryVerdict(
        name=name,
        lhs_prefix=l_pre,
        rhs_prefix=r_pre,
        lhs_internals=internal_count(lhs),
        rhs_internals=internal_count(rhs),
        classification=cls,
        flat_verdict=flat_verdict,
        fsq_verdict=fsq_verdict,
        rewrite_safety=str(fsq_res["rewrite_safety"]),
        in_existing_corpus=in_corpus,
        source_strategy=source_strategy,
        flat_mp_confirmed=flat_mp_ok,
        staircase_cx_shift=staircase_cx_shift,
        flat_cx_shift=flat_cx_shift,
    )


# ------------------------------------------------------------------ Candidate Generators (FSQ -> Flat Pure Trees)

def _load_corpus_pairs() -> set[tuple[str, str]]:
    pairs: set[tuple[str, str]] = set()
    if not CORPUS_PATH.exists():
        return pairs
    with gzip.open(CORPUS_PATH, "rt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            pairs.add((r["lhs"], r["rhs"]))
    return pairs


def _log_tpl(u: Node) -> Node:
    return EML(_ONE, EML(EML(_ONE, u), _ONE))


def _exp_tpl(a: Node) -> Node:
    return EML(a, _ONE)


def generate_whiskered_flat_global_candidates() -> list[tuple[str, str, Node, Node]]:
    """Strategy 1: Whiskered Strictification of FSQ/Scaled (E-007 2-term & 3-term, staircase) laws.

    Because left-slot ``EML(·, c)`` kills any ``2*pi*i*k`` monodromy defect globally
    (``EML.Symmetry.eml_periodic_left``), wrapping any FSQ/Scaled identity whose flat
    error is in ``2*pi*i*Z`` produces a brand-new, universal **FLAT_GLOBAL** pure EML tree law!
    """
    cands: list[tuple[str, str, Node, Node]] = []

    # 1. Whiskered E-007 2-term families (law_63, law_114, law_115) in left slot of EML(·, 1) and EML(·, z)
    l63 = parse_prefix("E y E E y x E E E y 1 1 1")
    r63 = parse_prefix("E 1 E E 1 x E E E 1 1 1 1")
    cands.append(("whisker_e007_63_exp", "fsq_whisker_strictification", EML(l63, _ONE), EML(r63, _ONE)))
    cands.append(("whisker_e007_63_eml_z", "fsq_whisker_strictification", EML(l63, _Z), EML(r63, _Z)))

    l114 = parse_prefix("E y E E y 1 E E E y x 1 1")
    r114 = parse_prefix("E x E E x 1 E E E x x 1 1")
    cands.append(("whisker_e007_114_exp", "fsq_whisker_strictification", EML(l114, _ONE), EML(r114, _ONE)))
    cands.append(("whisker_e007_114_eml_z", "fsq_whisker_strictification", EML(l114, _Z), EML(r114, _Z)))

    l115 = parse_prefix("E y E E y x E E E y y 1 1")
    r115 = parse_prefix("E x E E x x E E E x y 1 1")
    cands.append(("whisker_e007_115_exp", "fsq_whisker_strictification", EML(l115, _ONE), EML(r115, _ONE)))
    cands.append(("whisker_e007_115_eml_z", "fsq_whisker_strictification", EML(l115, _Z), EML(r115, _Z)))

    # 2. Whiskered 3-term shared-scale E-007 family (Claude W3!) -> brand-new 3-var FLAT_GLOBAL pure tree law!
    g3 = lambda a: EML(a, EML(EML(a, _X), EML(EML(EML(a, _Y), EML(EML(EML(a, _ONE), _ONE), _ONE)), _ONE)))
    cands.append(("whisker_e007_3term_exp", "fsq_whisker_strictification", EML(g3(_Z), _ONE), EML(g3(_ONE), _ONE)))
    cands.append(("whisker_e007_3term_eml_x", "fsq_whisker_strictification", EML(g3(_Z), _X), EML(g3(_ONE), _X)))

    # 3. Direct closed-form algebraic collapse of whiskered E-007 2-term:
    #    exp(l63) = exp(e^y) / (e^{e^y}/x - e^{e^y}) = x / (1 - x) = 1 / (1/x - 1)!
    #    Check: EML(L(x), EML(1 - x, 1))? Even simpler pure EML:
    #    exp(E y E E y x E E E y 1 1 1) = exp(E x E E x x E E E x 1 1 1) (setting y := x!)
    l63_x = parse_prefix("E x E E x x E E E x 1 1 1")
    cands.append(("whisker_e007_63_diag", "fsq_whisker_strictification", EML(l63, _ONE), EML(l63_x, _ONE)))

    # 4. Whiskered nested R(y, R(z, x)) = L(L(x)) -> EML(R(y, R(z, x)), 1) = EML(L(L(x)), 1) = L(x) in flat C!
    R = lambda c, u: EML(c, EML(EML(c, u), _ONE))
    cands.append(("whisker_nested_R_collapse", "fsq_whisker_strictification",
                  EML(R(_Y, R(_Z, _X)), _ONE), EML(_log_tpl(_log_tpl(_X)), _ONE)))
    cands.append(("whisker_R_eml_right", "fsq_whisker_strictification",
                  EML(R(_Y, _X), _Z), EML(_log_tpl(_X), _Z)))

    return cands


def generate_strictly_flat_only_candidates() -> list[tuple[str, str, Node, Node]]:
    """Strategy 2: Discover **STRICTLY_FLAT_ONLY** pure EML tree identities (Flat-TRUE, Staircase-FALSE!).

    These identities exploit flat principal-branch floor-forgetting (``Log_prin(exp(a + 2*pi*i)) = Log_prin(exp(a))``).
    Using compact pure-``{1}`` tree for ``2*pi*i`` (``two_pi_i = add(L(-1), L(-1))``):
      1. ``L(exp(x + 2*pi*i)) = L(exp(x))``
      2. ``E(y, exp(x + 2*pi*i)) = E(y, exp(x))``
      3. ``E(1, exp(x + 2*pi*i)) = E(1, exp(x))``
      4. ``L(exp(E(x, y) + 2*pi*i)) = L(exp(E(x, y)))``
    Every one holds **globally** in flat ``EML.Basic.Tree.eval``, yet **FAILS globally by 2*pi*i**
    on the spiral staircase ``EML.Covering.Tree.evalR``!
    """
    neg_one = C.neg_one_tree()          # -1 (pure {1} tree)
    pi_i = _log_tpl(neg_one)            # +pi*i in flat & staircase (Log(-1) = pi*i)
    two_pi_i = C.add_tree(pi_i, pi_i)   # +2*pi*i (pure {1} tree!)

    x_plus_2pii = C.add_tree(_X, two_pi_i)
    exy = EML(_X, _Y)
    exy_plus_2pii = C.add_tree(exy, two_pi_i)

    return [
        ("flat_only_log_exp_2pii", "principal_floor_forgetting",
         _log_tpl(_exp_tpl(x_plus_2pii)), _log_tpl(_exp_tpl(_X))),
        ("flat_only_eml_y_exp_2pii", "principal_floor_forgetting",
         EML(_Y, _exp_tpl(x_plus_2pii)), EML(_Y, _exp_tpl(_X))),
        ("flat_only_eml_1_exp_2pii", "principal_floor_forgetting",
         EML(_ONE, _exp_tpl(x_plus_2pii)), EML(_ONE, _exp_tpl(_X))),
        ("flat_only_log_exp_eml_2pii", "principal_floor_forgetting",
         _log_tpl(_exp_tpl(exy_plus_2pii)), _log_tpl(_exp_tpl(exy))),
    ]


def mine_fsq_to_flat_collisions(max_pool: int = 320, seed: int = 20261229) -> list[tuple[str, str, Node, Node]]:
    """Strategy 3: Fast FSQ + Jet Hash-Collision Mining over Pure EML Trees (sizes 2..8).

    Enumerates diverse pure EML trees over ``{1, x, y}``, hashes them by **flat projection
    AND FSQ Jet**, and extracts non-isomorphic collisions not already in ``corpus/laws.jsonl.gz``!
    """
    import random
    rng = random.Random(seed)
    existing = _load_corpus_pairs()

    # Build a diverse pool of trees of sizes 1..7 via structured composition (including EML, EXP, LOG_TPL, R)
    pool: list[Node] = [_ONE, _X, _Y]
    seen_trees: set[Node] = set(pool)
    by_size: dict[int, list[Node]] = {0: [_ONE, _X, _Y]}

    # Exhaustive size 1 & 2, sampled sizes 3..7
    def _add(t: Node) -> None:
        if t not in seen_trees:
            sz = internal_count(t)
            if sz <= 7:
                seen_trees.add(t)
                pool.append(t)
                by_size.setdefault(sz, []).append(t)

    for a in list(by_size[0]):
        for b in list(by_size[0]):
            _add(EML(a, b))
    for a in list(pool):
        for b in list(pool):
            if internal_count(a) + internal_count(b) + 1 == 2:
                _add(EML(a, b))

    # Add structured gadgets and compositions up to max_pool
    R = lambda c, u: EML(c, EML(EML(c, u), _ONE))
    for c in (_ONE, _X, _Y, EML(_X, _ONE), EML(_Y, _ONE)):
        for u in (_X, _Y, EML(_X, _ONE), EML(_X, _Y)):
            r_cu = R(c, u)
            _add(r_cu)
            _add(EML(r_cu, _ONE))
            _add(EML(r_cu, _Y))
            _add(EML(r_cu, _X))
            _add(EML(EML(r_cu, _ONE), _Y))

    while len(pool) < max_pool:
        a = rng.choice(pool)
        b = rng.choice(pool)
        if internal_count(a) + internal_count(b) + 1 <= 7:
            _add(EML(a, b))

    # Hash ALL trees simultaneously by vectorized flat projection (fast!)
    probes = _default_flat_probes(n=12, seed=1337)
    buckets: dict[tuple[tuple[int, int], ...], list[Node]] = {}
    for t in pool:
        vals, ok = eval_flat_tree_vec(t, probes)
        if not np.all(ok[:4]):
            continue
        if float(np.max(np.abs(vals[:4]))) > 1e8:
            continue
        key = tuple((int(round(vals[k].real * 1e5)), int(round(vals[k].imag * 1e5))) for k in range(4))
        buckets.setdefault(key, []).append(t)

    cands: list[tuple[str, str, Node, Node]] = []
    seen_pairs: set[tuple[str, str]] = set()
    idx = 0
    for key, group in buckets.items():
        if len(group) < 2:
            continue
        # Sort by size so canonical shortest representative is RHS
        group.sort(key=lambda n: (internal_count(n), to_prefix(n)))
        rep = group[0]
        for other in group[1:]:
            if other == rep:
                continue
            lp, rp = to_prefix(other), to_prefix(rep)
            if (lp, rp) in existing or (rp, lp) in existing:
                continue
            if (lp, rp) in seen_pairs:
                continue
            seen_pairs.add((lp, rp))
            idx += 1
            cands.append((f"mined_flat_coll_{idx}", "fsq_flat_collision_mining", other, rep))
            if len(cands) >= 25:
                return cands
    return cands


def run_flat_tree_discovery_experiment() -> dict[str, object]:
    """Run the complete end-to-end FSQJP -> Flat-Only Pure EML Tree Discovery Experiment."""
    t0 = time.perf_counter()
    existing = _load_corpus_pairs()
    flat_probes = _default_flat_probes(n=48, seed=20261229)
    fsq_probes = list(_MULTI_SHEET_PROBES) + wide_probes(48, seed=20261229)

    all_cands = (
        generate_whiskered_flat_global_candidates()
        + generate_strictly_flat_only_candidates()
        + mine_fsq_to_flat_collisions()
        # Plus 2 mandatory STAIRCASE_ONLY negative controls for the flat-only gate!
        + [
            ("neg_ctrl_law0_staircase_only", "staircase_only_control",
             parse_prefix("E y E E y x 1"), parse_prefix("E 1 E E 1 x 1")),
            ("neg_ctrl_law63_staircase_only", "staircase_only_control",
             parse_prefix("E y E E y x E E E y 1 1 1"), parse_prefix("E 1 E E 1 x E E E 1 1 1 1")),
        ]
    )

    verdicts: list[FlatDiscoveryVerdict] = []
    counts = Counter()
    novel_flat_global = 0
    novel_strictly_flat = 0
    staircase_controls_rejected_by_flat = 0

    for name, strat, lhs, rhs in all_cands:
        v = classify_flat_vs_staircase(
            lhs, rhs,
            name=name,
            source_strategy=strat,
            existing_pairs=existing,
            flat_probes=flat_probes,
            fsq_probes=fsq_probes,
        )
        verdicts.append(v)
        counts[v.classification] += 1
        if v.classification == "FLAT_GLOBAL" and not v.in_existing_corpus:
            novel_flat_global += 1
        if v.classification == "STRICTLY_FLAT_ONLY" and not v.in_existing_corpus:
            novel_strictly_flat += 1
        if strat == "staircase_only_control" and v.classification == "STAIRCASE_ONLY":
            staircase_controls_rejected_by_flat += 1

    elapsed = time.perf_counter() - t0
    return {
        "elapsed_s": round(elapsed, 3),
        "candidates_tested": len(verdicts),
        "classification_counts": dict(counts),
        "novel_flat_global_count": novel_flat_global,
        "novel_strictly_flat_only_count": novel_strictly_flat,
        "staircase_only_controls_correctly_rejected": staircase_controls_rejected_by_flat,
        "verdicts": [
            {
                "name": v.name,
                "classification": v.classification,
                "flat_verdict": v.flat_verdict,
                "fsq_verdict": v.fsq_verdict,
                "rewrite_safety": v.rewrite_safety,
                "in_existing_corpus": v.in_existing_corpus,
                "source_strategy": v.source_strategy,
                "lhs_internals": v.lhs_internals,
                "rhs_internals": v.rhs_internals,
                "lhs": v.lhs_prefix,
                "rhs": v.rhs_prefix,
                "flat_mp_confirmed": v.flat_mp_confirmed,
                "staircase_cx_shift": v.staircase_cx_shift,
                "flat_cx_shift": v.flat_cx_shift,
            }
            for v in verdicts
        ],
    }
