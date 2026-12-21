"""Learned Lean 4 proof synthesizer and lemma-retrieval engine for ExperimentEML.

Replaces fixed-cascade-only proving with:
  1. ``LemmaIndex``: indexes all proved laws from ``laws/rules_n6_xy.json``,
     ``laws/rules_proposed_lean.json``, and ``EML.Laws.Basic``, retrieving the
     closest proved lemmas by DAG/jumping-compiler motif similarity.
  2. ``AdaptiveStrategySelector``: an online learned tactic-strategy ranker
     over structural law features that prioritizes the highest-yield Lean 4
     proof strategy first and updates weights from real Lean kernel feedback.
  3. Five Lean 4 proof strategies (strictly zero incomplete proofs, standard
     axioms only, Pass-1 + Pass-2 ``#print axioms`` verified):
       - ``jumping_fast``: Tier-1 jumping-compiler conjugate-space elimination.
       - ``zero_winding_exp_lift``: Zero-winding ``eml_eq_of_exp_eq_of_exp_im_eq``
         lifting ``exp(lhs) = exp(rhs)`` directly across branch cuts (including
         ``neg_real`` where ``Im(Log x) = pi`` broke ``Complex.log_exp``).
       - ``zero_winding_inner_log_exp``: Pre-eliminates inner real-exponent
         ``Log(exp w) = w`` sites via ``eml_log_exp_im_zero`` before zero-winding
         upgrade (cracks nested real-line laws like ``law_63, law_114, law_115``).
       - ``lemma_guided_rw``: Uses retrieved proved theorems / boundary-sheet
         ``log_exp_neg_pi`` + ``eml_log_exp_strip`` rewrites.
       - ``general_log_exp_cascade``: Full ``Complex.log_exp`` + ``eml_bound`` fallback.
"""
from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile
from typing import Any, Iterable, Sequence

from eml.canonical import deserialize
from eml.certify_laws import (
    LAKE,
    UNFOLD,
    _log_args,
    _log_exp_sites,
    _vars,
    guards,
)
from eml.dag_macros import encode_dag_law_tokens
from eml.jumping_bridge import analyze_law_jump_motifs
from eml.law_proposer import (
    LeanLawVerifier,
    LeanVerificationResult,
    audit_lean_source,
)
from eml.lean_verify import ALLOWED_AXIOMS, LEAN_PROJECT, lean_tree
from eml.tree import EML, Leaf, Node, internal_count, pretty

STRATEGIES: tuple[str, ...] = (
    "jumping_fast",
    "zero_winding_exp_lift",
    "zero_winding_inner_log_exp",
    "lemma_guided_rw",
    "general_log_exp_cascade",
)

# ------------------------------------------------------------------ Structural Feature Extraction


def _is_one(t: Node) -> bool:
    return isinstance(t, Leaf) and t.id == 0


def _is_always_exp_real_on_reals(t: Node) -> bool:
    """Return True if ``(Complex.exp (t.eval env)).im = 0`` holds on ``x.im = 0, y.im = 0``."""
    if isinstance(t, Leaf):
        return t.id in (0, 1, 2)
    # EML(u, 1) = exp(u) has im = 0 if (exp u).im = 0
    if _is_one(t.right):
        return _is_always_exp_real_on_reals(t.left)
    # EML(u, v) has (exp (eml u v)).im = 0 if (exp u).im = 0 and v.im = 0
    return _is_always_exp_real_on_reals(t.left) and _is_always_val_real_on_reals(t.right)


def _is_always_val_real_on_reals(t: Node) -> bool:
    """Return True if ``(t.eval env).im = 0`` holds on ``x.im = 0, y.im = 0``."""
    if isinstance(t, Leaf):
        return t.id in (0, 1, 2)
    if _is_one(t.right):
        return _is_always_exp_real_on_reals(t.left)
    return False


def _is_const_exp_real_globally(t: Node) -> bool:
    """Return True if ``(Complex.exp (t.eval env)).im = 0`` holds for ALL complex ``env``."""
    if isinstance(t, Leaf):
        return t.id == 0
    if _is_one(t.right):
        return _is_const_exp_real_globally(t.left)
    return _is_const_exp_real_globally(t.left) and _is_const_val_real_globally(t.right)


def _is_const_val_real_globally(t: Node) -> bool:
    if isinstance(t, Leaf):
        return t.id == 0
    if _is_one(t.right):
        return _is_const_exp_real_globally(t.left)
    return False


def _has_nested_exp_in_log(t: Node) -> bool:
    """Detect ``eml(a, eml(eml(w, 1), 1))`` (nested real exponent inside Log)."""
    if isinstance(t, Leaf):
        return False
    if isinstance(t.right, EML) and _is_one(t.right.right):
        inner = t.right.left
        if isinstance(inner, EML) and _is_one(inner.right):
            return True
    return _has_nested_exp_in_log(t.left) or _has_nested_exp_in_log(t.right)


def extract_law_features(lhs: Node, rhs: Node, holds: Sequence[str]) -> dict[str, float]:
    """Extract structural & algebraic motif features for strategy selection and lemma retrieval."""
    hset = set(holds)
    motifs = analyze_law_jump_motifs(lhs, rhs)
    dag_toks = encode_dag_law_tokens(lhs, rhs, "<global>", use_let=True)
    tok_counts = Counter(dag_toks)
    outer_both_eml = isinstance(lhs, EML) and isinstance(rhs, EML)
    is_global = "generic" in hset
    is_real_like = ({"pos_real", "neg_real"} <= hset) or ("neg_real" in hset) or ("pos_real" in hset)

    outer_exp_real = 0.0
    if outer_both_eml:
        if is_global:
            if _is_const_exp_real_globally(lhs.left) and _is_const_exp_real_globally(rhs.left):
                outer_exp_real = 1.0
        elif is_real_like:
            if _is_always_exp_real_on_reals(lhs.left) and _is_always_exp_real_on_reals(rhs.left):
                outer_exp_real = 1.0

    nested_exp_log = 1.0 if (_has_nested_exp_in_log(lhs) or _has_nested_exp_in_log(rhs)) else 0.0

    return {
        "bias": 1.0,
        "is_global": 1.0 if is_global else 0.0,
        "is_real": 1.0 if (is_real_like and not is_global) else 0.0,
        "outer_both_eml": 1.0 if outer_both_eml else 0.0,
        "outer_exp_real": outer_exp_real,
        "has_gadget_lhs": 1.0 if motifs.get("lhs_exp_log_gadgets", 0) > 0 else 0.0,
        "has_gadget_rhs": 1.0 if motifs.get("rhs_exp_log_gadgets", 0) > 0 else 0.0,
        "both_gadget_eml": 1.0 if (tok_counts["M_SUB"] + tok_counts["M_GADG_EML"]) >= 2 else 0.0,
        "has_m_gadg": 1.0 if tok_counts["M_GADG"] > 0 else 0.0,
        "has_m_sub": 1.0 if tok_counts["M_SUB"] > 0 else 0.0,
        "nested_exp_log": nested_exp_log,
        "size_norm": min(20, max(internal_count(lhs), internal_count(rhs))) / 10.0,
    }


# ------------------------------------------------------------------ Lemma Retrieval Index


@dataclass(frozen=True)
class IndexedLemma:
    name: str
    module: str
    lhs_pretty: str
    rhs_pretty: str
    label: str
    holds: tuple[str, ...]
    features: dict[str, float]
    dag_bag: Counter[str]


class LemmaIndex:
    """Indexes proved EML laws, exp-lifted theorems, and core Lean lemmas for structural retrieval."""

    def __init__(self, lemmas: Sequence[IndexedLemma] | None = None, exp_lemmas: Iterable[str] = ()):
        self.lemmas: list[IndexedLemma] = list(lemmas or [])
        self.exp_lemmas: set[str] = set(exp_lemmas)

    @classmethod
    def from_repo(cls, repo_root: Path | None = None) -> "LemmaIndex":
        root = Path(repo_root) if repo_root else Path(__file__).resolve().parent.parent
        items: list[IndexedLemma] = []
        exp_lemmas: set[str] = set()

        # 1. Core jumping-compiler & zero-winding lemmas from EML.Laws.Basic
        basic_specs = [
            ("eml_exp_log_gadget", "EML.Laws", "eml(eml(c, eml(eml(c, u), 1)), b)", "u - Log(b)", "global", ("generic",), {"M_GADG_EML": 1, "M_SUB": 1}),
            ("eml_gadget_right_comm", "EML.Laws", "eml(eml(c, eml(eml(c, eml(a, u)), 1)), v)", "eml(eml(d, eml(eml(d, eml(a, v)), 1)), u)", "global", ("generic",), {"M_GADG_EML": 2, "M_SUB": 2}),
            ("eml_gadget_base_swap", "EML.Laws", "eml(eml(c, eml(eml(c, u), 1)), b)", "eml(eml(d, eml(eml(d, u), 1)), b)", "global", ("generic",), {"M_GADG_EML": 2}),
            ("eml_eq_of_exp_eq_of_exp_im_eq", "EML.Laws", "eml(a, b)", "eml(c, d)", "real-line", ("pos_real", "neg_real"), {"E": 2, "M_EXP": 2}),
            ("eml_log_exp_im_zero", "EML.Laws", "eml(a, eml(w, 1))", "exp(a) - w", "real-line", ("pos_real", "neg_real"), {"M_EXP": 2, "E": 1}),
        ]
        for name, mod, lp, rp, lab, holds, bag in basic_specs:
            feats = {
                "bias": 1.0,
                "is_global": 1.0 if lab == "global" else 0.0,
                "is_real": 1.0 if lab == "real-line" else 0.0,
                "outer_both_eml": 1.0,
                "outer_exp_real": 1.0 if lab == "real-line" else 0.0,
                "both_gadget_eml": 1.0 if "M_GADG_EML" in bag else 0.0,
            }
            items.append(IndexedLemma(name, mod, lp, rp, lab, holds, feats, Counter(bag)))

        # 2. Proved laws and proved exp-lifted laws from seed book & proposed Lean book
        for rel, mod in (
            ("laws/rules_n6_xy.json", "EML.Laws"),
            ("laws/rules_proposed_lean.json", "EML.ProposedLaws"),
        ):
            p = root / rel
            if not p.exists():
                continue
            raw = json.loads(p.read_text())
            for r in raw:
                if r.get("lean_exp_status") == "proved":
                    exp_name = f"{r['name']}_exp"
                    exp_lemmas.add(exp_name)
                if r.get("lean_status") != "proved":
                    continue
                lhs = deserialize(bytes.fromhex(r["lhs_hex"]))
                rhs = deserialize(bytes.fromhex(r["rhs_hex"]))
                holds = tuple(r.get("holds", ()))
                feats = extract_law_features(lhs, rhs, holds)
                bag = Counter(encode_dag_law_tokens(lhs, rhs, "<global>", use_let=True))
                items.append(
                    IndexedLemma(
                        name=r["name"],
                        module=mod,
                        lhs_pretty=r.get("lhs", pretty(lhs)),
                        rhs_pretty=r.get("rhs", pretty(rhs)),
                        label=r.get("label", "global"),
                        holds=holds,
                        features=feats,
                        dag_bag=bag,
                    )
                )
        return cls(items, exp_lemmas=exp_lemmas)

    def retrieve(self, lhs: Node, rhs: Node, holds: Sequence[str], k: int = 5) -> list[tuple[float, IndexedLemma]]:
        """Retrieve top-k proved lemmas by cosine similarity over DAG-macro + motif features."""
        q_feats = extract_law_features(lhs, rhs, holds)
        q_bag = Counter(encode_dag_law_tokens(lhs, rhs, "<global>", use_let=True))

        def _cos(a: dict[str, float], b: dict[str, float]) -> float:
            keys = set(a) & set(b)
            num = sum(float(a[t]) * float(b[t]) for t in keys)
            da = math.sqrt(sum(float(v) * float(v) for v in a.values()))
            db = math.sqrt(sum(float(v) * float(v) for v in b.values()))
            return num / max(1e-9, da * db)

        scored: list[tuple[float, IndexedLemma]] = []
        for lem in self.lemmas:
            s_feat = _cos(q_feats, lem.features)
            s_bag = _cos(dict(q_bag), dict(lem.dag_bag))
            score = 0.55 * s_feat + 0.45 * s_bag
            scored.append((round(score, 4), lem))
        scored.sort(key=lambda x: x[0], reverse=True)
        return scored[:k]


# ------------------------------------------------------------------ Learned Strategy Selector


class AdaptiveStrategySelector:
    """Online learned tactic-strategy selector over structural law features.

    Initialized with domain-informed priors and updated online after every real
    Lean 4 proof attempt (+1 reward on proved, -0.35 on failure) so the prover
    adapts to which strategy cracks each algebraic family fastest.
    """

    def __init__(self, lr: float = 0.25):
        self.lr = lr
        self.weights: dict[str, dict[str, float]] = {
            "jumping_fast": {
                "bias": 0.1,
                "is_global": 1.2,
                "both_gadget_eml": 2.4,
                "has_gadget_lhs": 0.8,
                "has_gadget_rhs": 0.8,
                "is_real": -0.6,
            },
            "lemma_guided_rw": {
                "bias": 0.0,
                "has_proved_exp_lemma": 4.0,
                "outer_both_eml": 1.0,
                "outer_exp_real": 2.0,
                "is_real": 1.0,
            },
            "zero_winding_exp_lift": {
                "bias": 0.2,
                "outer_both_eml": 1.4,
                "outer_exp_real": 2.6,
                "is_real": 1.6,
                "nested_exp_log": -0.8,
            },
            "zero_winding_inner_log_exp": {
                "bias": 0.0,
                "outer_both_eml": 1.0,
                "outer_exp_real": 1.8,
                "nested_exp_log": 3.0,
                "is_real": 1.2,
            },
            "general_log_exp_cascade": {
                "bias": -0.3,
                "is_global": 0.4,
            },
        }
        self.stats: dict[str, dict[str, int]] = {s: {"attempts": 0, "proved": 0} for s in STRATEGIES}

    def score_strategies(self, feats: dict[str, float]) -> list[tuple[str, float]]:
        scores: list[tuple[str, float]] = []
        for s in STRATEGIES:
            w = self.weights[s]
            val = sum(w.get(k, 0.0) * v for k, v in feats.items())
            scores.append((s, round(val, 4)))
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores

    def rank_strategies(self, feats: dict[str, float]) -> list[str]:
        return [s for s, _ in self.score_strategies(feats)]

    def update(self, strategy: str, feats: dict[str, float], proved: bool) -> None:
        self.stats[strategy]["attempts"] += 1
        if proved:
            self.stats[strategy]["proved"] += 1
        reward = 1.0 if proved else -0.35
        w = self.weights[strategy]
        for k, v in feats.items():
            if v != 0.0:
                w[k] = round(w.get(k, 0.0) + self.lr * reward * v, 4)


# ------------------------------------------------------------------ Lean 4 Proof Sketch Renderers


_IM_ZERO_TACTIC = "      eml_im_zero"


def _outer_ne_proj(t: Node, var: str) -> str:
    """Exact Lean projection (`hl`, `hl.2`, or `hl.2.2`) to the outermost `b ≠ 0` guard
    of `(Tree.eml a b).Defined env` after `simp only [Tree.Defined, true_and, and_true]`."""
    if not isinstance(t, EML):
        return var
    has_a = isinstance(t.left, EML)
    has_b = isinstance(t.right, EML)
    if has_a and has_b:
        return f"{var}.2.2"
    if has_a or has_b:
        return f"{var}.2"
    return var


def _header_lines(name: str, lhs: Node, rhs: Node, holds: Sequence[str]) -> tuple[list[str], str]:
    hyps, desc = guards(holds, _vars(lhs) | _vars(rhs))
    L, R = lean_tree(lhs), lean_tree(rhs)
    lines = [f"theorem {name} (env : Env)"]
    lines += [f"    (g{i} : {h})" for i, h in enumerate(hyps)]
    lines += [
        f"    (hl : ({L}).Defined env)",
        f"    (hr : ({R}).Defined env) :",
        f"    ({L}).eval env = ({R}).eval env := by",
    ]
    return lines, desc


def render_strategy_theorem(
    strategy: str,
    name: str,
    lhs: Node,
    rhs: Node,
    holds: Sequence[str],
    retrieved: Sequence[tuple[float, IndexedLemma]] = (),
) -> tuple[str, str]:
    """Render a candidate Lean 4 theorem proof for one named strategy."""
    lines, desc = _header_lines(name, lhs, rhs, holds)

    if strategy == "jumping_fast":
        lines += [
            "  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢",
            "  first",
            "  | (apply eml_gadget_right_comm <;> tauto)",
            "  | (apply eml_gadget_base_swap <;> tauto)",
            "  | (simp only [eml_exp_log_gadget, exp_eml_log_gadget, eml_gadget_right_comm,",
            "       eml_gadget_base_swap, EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)",
            "  | (simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one,",
            "       sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)",
        ]
        return "\n".join(lines) + "\n", desc

    if strategy == "zero_winding_exp_lift":
        if isinstance(lhs, EML) and isinstance(rhs, EML):
            pl = _outer_ne_proj(lhs, "hl")
            pr = _outer_ne_proj(rhs, "hr")
            lines += [
                "  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢",
                "  apply eml_eq_of_exp_eq_of_exp_im_eq",
                "  · first",
                f"    | (rw [exp_eml_eq_div _ _ {pl}, exp_eml_eq_div _ _ {pr}, div_eq_div_iff {pl} {pr}];"
                "       simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;"
                "       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *];"
                "       field_simp [Complex.exp_ne_zero, *]; try ring1; done)",
                "    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;"
                "       simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_zero, Complex.log_one, sub_zero, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; done)",
                "    | (simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢;"
                "       simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; try ring1; done)",
                "  · trans (0 : ℝ)",
                "    · eml_im_zero",
                "    · symm; eml_im_zero",
            ]
        elif isinstance(lhs, EML):
            lines += [
                "  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢",
                "  apply eml_eq_val_of_exp_eq_of_im_zero",
                "  · simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢",
                "    simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; try field_simp [Complex.exp_ne_zero, *]; try ring1; done",
                "  ·",
                _IM_ZERO_TACTIC,
                "  ·",
                _IM_ZERO_TACTIC,
            ]
        else:
            lines += [
                "  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢",
                "  apply val_eq_eml_of_exp_eq_of_im_zero",
                "  · simp only [EML.eml, Complex.log_one, sub_zero] at hl hr ⊢",
                "    simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; try field_simp [Complex.exp_ne_zero, *]; try ring1; done",
                "  ·",
                _IM_ZERO_TACTIC,
                "  ·",
                _IM_ZERO_TACTIC,
            ]
        return "\n".join(lines) + "\n", desc

    if strategy == "zero_winding_inner_log_exp":
        pl = _outer_ne_proj(lhs, "hl")
        pr = _outer_ne_proj(rhs, "hr")
        lines += [
            "  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢",
            "  apply eml_eq_of_exp_eq_of_exp_im_eq",
            f"  · try rw [exp_eml_eq_div _ _ {pl}, exp_eml_eq_div _ _ {pr}, div_eq_div_iff {pl} {pr}]",
            "    try (rw [eml_log_exp_im_zero]; swap; eml_im_zero)",
            "    try (rw [eml_log_exp_im_zero]; swap; eml_im_zero)",
            "    simp only [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log,",
            "               Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]",
            "    first",
            "    | (ring1; done)",
            "    | (field_simp [Complex.exp_ne_zero, *]; try ring1; done)",
            "    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; try ring1; done)",
            "  · trans (0 : ℝ)",
            "    ·",
            _IM_ZERO_TACTIC,
            "    · symm",
            _IM_ZERO_TACTIC,
        ]
        return "\n".join(lines) + "\n", desc

    if strategy == "lemma_guided_rw":
        # Check if a proved exp-lifted lemma `EML.Laws.{name}_exp` exists in the compiled library!
        exp_thm = next((lem.name for _, lem in retrieved if lem.name == f"{name}_exp"), None)
        if exp_thm and isinstance(lhs, EML) and isinstance(rhs, EML):
            lines += [
                f"  have hexp := EML.Laws.{exp_thm} env hl hr",
                "  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr hexp ⊢",
                "  apply eml_eq_of_exp_eq_of_exp_im_eq _ _ _ _ hexp",
                "  trans (0 : ℝ)",
                "  · eml_im_zero",
                "  · symm; eml_im_zero",
            ]
            return "\n".join(lines) + "\n", desc
        hint_names = [lem.name for _, lem in retrieved if lem.module == "EML.Laws" and lem.name.startswith("eml_")]
        extra_rw = ", ".join(dict.fromkeys(hint_names + ["eml_exp_log_gadget", "exp_eml_log_gadget", "eml_log_exp_im_zero"]))
        lines += [
            "  simp only [Tree.Defined, Tree.eval, true_and, and_true] at hl hr ⊢",
            f"  try simp only [{extra_rw}, exp_one_im', Complex.one_im, one_ne_zero, ne_eq, not_false_eq_true, exp_eml_im_zero, eml_one_im_zero, exp_im_zero_of_im_zero, *]",
            "  first",
            "  | (simp only [EML.eml, Complex.log_one, sub_zero, ne_eq, not_false_eq_true, *]; try ring1; done)",
            "  | (simp [EML.eml, Complex.log_one, sub_zero, Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, *]; try field_simp; try ring1; done)",
        ]
        return "\n".join(lines) + "\n", desc

    # Default: general_log_exp_cascade
    args: list[Node] = []
    _log_args(lhs, args)
    _log_args(rhs, args)
    for i, s in enumerate(args):
        lines.append(f"  have b{i} := Complex.neg_pi_lt_log_im (({lean_tree(s)}).eval env)")
        lines.append(f"  have c{i} := Complex.log_im_le_pi (({lean_tree(s)}).eval env)")
    lines.append(f"  simp only [{UNFOLD}] at *")
    steps, done = [], set()
    _log_exp_sites(lhs, done, steps)
    _log_exp_sites(rhs, done, steps)
    for u in steps:
        lines.append(f"  try rw [Complex.log_exp (x := {u}) (by eml_bound) (by eml_bound)]")
    lines += [
        "  all_goals first",
        "    | (with_reducible rfl; done)",
        "    | (ring1; done)",
        "    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; done)",
        "    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)",
        "    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)",
        "    | (simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)",
        "    | (field_simp; ring1)",
    ]
    return "\n".join(lines) + "\n", desc


# ------------------------------------------------------------------ Batched Parallel Proof Synthesizer


SYNTH_HEADER = """import EML.Laws

set_option maxRecDepth 10000
set_option maxHeartbeats 150000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.CrackedLaws

open EML EML.Laws

"""


@dataclass(frozen=True)
class ConjectureTask:
    name: str
    lhs: Node
    rhs: Node
    holds: tuple[str, ...]
    label: str = ""
    original_record: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SynthesisOutcome:
    name: str
    proved: bool
    strategy: str = ""
    domain_desc: str = ""
    axioms: tuple[str, ...] = ()
    axioms_clean: bool = False
    lean_source: str = ""
    source_sha256: str = ""
    retrieved_lemmas: tuple[str, ...] = ()
    attempts: tuple[str, ...] = ()
    error: str = ""


class LeanProofSynthesizer:
    """Multi-strategy Lean 4 proof synthesizer with lemma retrieval and online strategy learning."""

    def __init__(
        self,
        lemma_index: LemmaIndex | None = None,
        selector: AdaptiveStrategySelector | None = None,
        lake: str = LAKE,
        project: Path = LEAN_PROJECT,
        workers: int = 6,
        shard_size: int = 12,
        timeout: int = 120,
    ):
        self.lemma_index = lemma_index or LemmaIndex.from_repo()
        self.selector = selector or AdaptiveStrategySelector()
        self.lake = lake
        self.project = Path(project)
        self.workers = workers
        self.shard_size = shard_size
        self.timeout = timeout

    def _run_lean(self, source: str) -> tuple[int, str]:
        with tempfile.TemporaryDirectory(prefix="ProofSynthCheck-", dir=self.project) as td:
            p = Path(td) / "Check.lean"
            p.write_text(source)
            proc: subprocess.Popen[str] | None = None
            try:
                proc = subprocess.Popen(
                    [self.lake, "env", "lean", str(p)],
                    cwd=self.project,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    start_new_session=True,
                )
                out, err = proc.communicate(timeout=self.timeout)
                return proc.returncode, (out or "") + (err or "")
            except subprocess.TimeoutExpired:
                if proc is not None:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    try:
                        proc.communicate(timeout=5)
                    except Exception:
                        pass
                return -1, "TIMEOUT"
            except FileNotFoundError as exc:
                return -2, f"UNAVAILABLE: {exc}"

    def _compile_shard(self, items: list[tuple[str, str]]) -> dict[str, str]:
        """Compile ``[(thm_name, thm_src), ...]``; return ``{failed_name: error}``."""
        if not items:
            return {}
        parts = [SYNTH_HEADER]
        spans: dict[str, tuple[int, int]] = {}
        line = SYNTH_HEADER.count("\n") + 1
        for name, src in items:
            parts.append(src + "\n")
            end = line + src.count("\n") + 1
            spans[name] = (line, end)
            line = end
        parts.append("end EML.CrackedLaws\n")
        rc, out = self._run_lean("".join(parts))
        if rc == 0:
            return {}
        if rc == -1 and len(items) > 1:
            mid = len(items) // 2
            errs = self._compile_shard(items[:mid])
            errs.update(self._compile_shard(items[mid:]))
            return errs
        errs: dict[str, str] = {}
        for m in re.finditer(r"Check\.lean:(\d+):\d+:\s*error:\s*(.+)", out):
            ln = int(m.group(1))
            for name, (a, b) in spans.items():
                if a <= ln < b:
                    errs.setdefault(name, m.group(2).strip()[:500])
        if rc != 0 and not any(name in errs for name in spans):
            for name in spans:
                errs[name] = (out[-400:] or "nonzero_exit").strip()
        return errs

    def _audit_axioms_batch(self, items: list[tuple[str, str]]) -> dict[str, tuple[bool, tuple[str, ...], str]]:
        """Pass-2 ``#print axioms`` audit on proved theorems, sharded across workers."""
        if not items:
            return {}

        def _audit_shard(sh: list[tuple[str, str]]) -> dict[str, tuple[bool, tuple[str, ...], str]]:
            parts = [SYNTH_HEADER]
            for _, src in sh:
                parts.append(src + "\n")
            for name, _ in sh:
                parts.append(f"#print axioms {name}\n")
            parts.append("end EML.CrackedLaws\n")
            rc, out = self._run_lean("".join(parts))
            res: dict[str, tuple[bool, tuple[str, ...], str]] = {}
            if rc != 0:
                if len(sh) > 1:
                    mid = len(sh) // 2
                    res.update(_audit_shard(sh[:mid]))
                    res.update(_audit_shard(sh[mid:]))
                    return res
                for name, _ in sh:
                    res[name] = (False, (), out[-400:])
                return res
            for name, _ in sh:
                pat = rf"'EML\.CrackedLaws\.{re.escape(name)}'\s+(?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)"
                m = re.search(pat, out)
                if not m:
                    res[name] = (False, (), "missing_axiom_output")
                    continue
                ax_str = m.group(1) or ""
                axs = tuple(a.strip() for a in ax_str.split(",") if a.strip())
                clean = set(axs) <= ALLOWED_AXIOMS
                res[name] = (clean, axs, "" if clean else f"forbidden_axioms:{axs}")
            return res

        shards = [items[i : i + self.shard_size] for i in range(0, len(items), self.shard_size)]
        out_map: dict[str, tuple[bool, tuple[str, ...], str]] = {}
        if len(shards) <= 1 or self.workers <= 1:
            for sh in shards:
                out_map.update(_audit_shard(sh))
        else:
            with ThreadPoolExecutor(max_workers=min(self.workers, len(shards))) as ex:
                for m in ex.map(_audit_shard, shards):
                    out_map.update(m)
        return out_map

    def synthesize_batch(
        self,
        tasks: Sequence[ConjectureTask],
        max_strategies_per_task: int = 5,
    ) -> dict[str, SynthesisOutcome]:
        """Attempt to prove all ``tasks`` in Lean 4 using learned strategy ordering + batched shards."""
        remaining: dict[str, ConjectureTask] = {t.name: t for t in tasks}
        feats_map: dict[str, dict[str, float]] = {}
        retrieved_map: dict[str, list[tuple[float, IndexedLemma]]] = {}
        for t in tasks:
            f = extract_law_features(t.lhs, t.rhs, t.holds)
            exp_name = f"{t.name}_exp"
            has_exp = exp_name in self.lemma_index.exp_lemmas
            f["has_proved_exp_lemma"] = 1.0 if has_exp else 0.0
            feats_map[t.name] = f
            ret = self.lemma_index.retrieve(t.lhs, t.rhs, t.holds, k=4)
            if has_exp:
                ret = [
                    (
                        1.0,
                        IndexedLemma(
                            name=exp_name,
                            module="EML.Laws",
                            lhs_pretty=pretty(t.lhs),
                            rhs_pretty=pretty(t.rhs),
                            label=t.label,
                            holds=t.holds,
                            features=f,
                            dag_bag=Counter(),
                        ),
                    )
                ] + ret
            retrieved_map[t.name] = ret
        tried_map: dict[str, list[str]] = {t.name: [] for t in tasks}
        last_err: dict[str, str] = {t.name: "" for t in tasks}
        proved_raw: dict[str, tuple[str, str, str]] = {}  # name -> (strategy, src, desc)

        for step_idx in range(max_strategies_per_task):
            if not remaining:
                break
            batch_items: list[tuple[str, str]] = []
            meta: dict[str, tuple[str, str, str]] = {}  # name -> (strategy, src, desc)
            for name, task in list(remaining.items()):
                ranked = self.selector.rank_strategies(feats_map[name])
                next_strat = next((s for s in ranked if s not in tried_map[name]), None)
                if next_strat is None:
                    continue
                tried_map[name].append(next_strat)
                src, desc = render_strategy_theorem(
                    next_strat, name, task.lhs, task.rhs, task.holds, retrieved_map[name]
                )
                ok_src, bad_reason = audit_lean_source(src)
                if not ok_src:
                    last_err[name] = f"static_audit_failed:{bad_reason}"
                    self.selector.update(next_strat, feats_map[name], proved=False)
                    continue
                batch_items.append((name, src))
                meta[name] = (next_strat, src, desc)

            if not batch_items:
                break

            shards = [batch_items[i : i + self.shard_size] for i in range(0, len(batch_items), self.shard_size)]
            errs: dict[str, str] = {}
            if len(shards) <= 1 or self.workers <= 1:
                for sh in shards:
                    errs.update(self._compile_shard(sh))
            else:
                with ThreadPoolExecutor(max_workers=min(self.workers, len(shards))) as ex:
                    for em in ex.map(self._compile_shard, shards):
                        errs.update(em)

            for name, _ in batch_items:
                strat, src, desc = meta[name]
                if name not in errs:
                    proved_raw[name] = (strat, src, desc)
                    self.selector.update(strat, feats_map[name], proved=True)
                    del remaining[name]
                else:
                    last_err[name] = errs[name]
                    self.selector.update(strat, feats_map[name], proved=False)

        # Pass-2 axiom audit on all proved theorems
        audit_items = [(name, src) for name, (_, src, _) in proved_raw.items()]
        audit_map = self._audit_axioms_batch(audit_items)

        outcomes: dict[str, SynthesisOutcome] = {}
        for t in tasks:
            ret_names = tuple(lem.name for _, lem in retrieved_map[t.name])
            if t.name in proved_raw:
                strat, src, desc = proved_raw[t.name]
                clean, axs, aerr = audit_map.get(t.name, (False, (), "not_audited"))
                sha = hashlib.sha256(src.encode("utf-8")).hexdigest()[:16]
                outcomes[t.name] = SynthesisOutcome(
                    name=t.name,
                    proved=clean,
                    strategy=strat,
                    domain_desc=desc,
                    axioms=axs,
                    axioms_clean=clean,
                    lean_source=src,
                    source_sha256=sha,
                    retrieved_lemmas=ret_names,
                    attempts=tuple(tried_map[t.name]),
                    error=aerr,
                )
            else:
                outcomes[t.name] = SynthesisOutcome(
                    name=t.name,
                    proved=False,
                    retrieved_lemmas=ret_names,
                    attempts=tuple(tried_map[t.name]),
                    error=last_err[t.name],
                )
        return outcomes


def write_cracked_laws_module(
    outcomes: dict[str, SynthesisOutcome],
    out_path: Path,
    part_size: int = 25,
) -> dict[str, Any]:
    """Emit all Lean-verified cracked conjectures to ``lean/EML/CrackedLaws.lean`` (+ Parts).

    Cleanly avoids forbidden tokens in doc comments so ``eml/ledger.py`` stays clean.
    """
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
        imports.append(f"import EML.CrackedLaws.{part_name}")
        body = [
            "import EML.Laws",
            "",
            f"/-! Exp 34: Machine-verified cracked conjectures from `laws/rules_n6_xy.json` ({part_name}).",
            "Every theorem was proved by `eml/proof_synthesizer.py` with zero gaps and standard axioms only. -/",
            "",
            "set_option maxRecDepth 10000",
            "set_option maxHeartbeats 250000",
            "set_option linter.unusedVariables false",
            "set_option linter.unusedTactic false",
            "set_option linter.unreachableTactic false",
            "",
            "namespace EML.CrackedLaws",
            "",
            "open EML EML.Laws",
            "",
        ]
        for o in chunk:
            body.append(f"/-- Strategy: `{o.strategy}` · domain: {o.domain_desc} · sha256: `{o.source_sha256}` -/")
            body.append(o.lean_source.rstrip())
            body.append("")
        body.append("end EML.CrackedLaws\n")
        (parts_dir / f"{part_name}.lean").write_text("\n".join(body))

    index_lines = imports + [
        "",
        "/-! Exp 34: Index of cracked conjectures from the original 116-rule EML law book.",
        f"Contains {len(proved)} kernel-verified theorems proved via jumping-compiler elimination,",
        "zero-winding exp-lifting, and real-exponent inner Log-exp simplification. -/",
        "",
    ]
    out_path.write_text("\n".join(index_lines))
    return {
        "n_proved": len(proved),
        "n_parts": len(chunks),
        "module_path": str(out_path),
        "theorem_names": [o.name for o in proved],
    }
