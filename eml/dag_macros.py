"""DAG + Jumping-Compiler Macro Representation and Grammar-Constrained Law Proposer.

Addresses the representation bottleneck of raw prefix trees (where shared subtrees
and jumping-compiler conjugate gadgets duplicate exponentially) by encoding EML
trees and laws into a compact, 100% lossless DAG + macro token language:

Macros (exact lossless expansions to pure ``eml.tree.Node``):
  * ``M_EXP(a)``          := ``eml(a, 1)``
  * ``M_LOG1(u)``         := ``eml(1, eml(eml(1, u), 1))``
  * ``M_GADG(c, u)``      := ``eml(c, eml(eml(c, u), 1))``
  * ``M_SUB(u, v)``       := ``eml(eml(1, eml(eml(1, u), 1)), v)``
  * ``M_GADG_EML(c, u, v)`` := ``eml(eml(c, eml(eml(c, u), 1)), v)``

DAG let-bindings (acyclic structural sharing inside a tree OR across ``lhs = rhs``):
  * ``LET0(e0, body)``    := binds ``REF0 := e0`` in ``body``
  * ``LET1(e1, body)``    := binds ``REF1 := e1`` in ``body`` (``e1`` may use ``REF0``)

A 12–20 gate EML tree or law typically collapses into 5–10 DAG/macro tokens,
multiplying effective tree depth without growing sequence length, while expanding
losslessly back to pure ``eml.tree.Node`` for Lean 4 kernel verification.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
import random
from typing import Any, Iterable, Sequence

import torch
from torch import nn

from eml.corpus import to_tokens
from eml.law_proposer import (
    DOMAIN_PROFILES,
    DOM_TOKENS,
    LawBook,
    LawEntry,
    resolve_device,
    swap_xy,
)
from eml.tree import EML, Leaf, Node, internal_count, pretty


@dataclass(frozen=True)
class DagLawCandidate:
    lhs: Node
    rhs: Node
    dom_tok: str
    log_prob: float
    source: str

_ONE = Leaf(0)
_X = Leaf(1)
_Y = Leaf(2)

# ------------------------------------------------------------------ Vocabulary

MACRO_TOKENS: tuple[str, ...] = (
    "E",
    "M_EXP",
    "M_LOG1",
    "M_GADG",
    "M_SUB",
    "M_GADG_EML",
    "LET0",
    "LET1",
)
LEAF_TOKENS: tuple[str, ...] = ("1", "x", "y", "REF0", "REF1")
EQ_TOK = "="
BOS_TOK = "<bos>"
PAD_TOK = "<pad>"

DAG_VOCAB: tuple[str, ...] = (
    DOM_TOKENS
    + (EQ_TOK,)
    + MACRO_TOKENS
    + LEAF_TOKENS
    + (BOS_TOK, PAD_TOK)
)
DAG_TOK2ID: dict[str, int] = {t: i for i, t in enumerate(DAG_VOCAB)}
DAG_OUT_VOCAB: int = len(DAG_VOCAB) - 2  # everything except <bos>, <pad>
DAG_BOS_ID: int = DAG_TOK2ID[BOS_TOK]
DAG_PAD_ID: int = DAG_TOK2ID[PAD_TOK]
DAG_EQ_ID: int = DAG_TOK2ID[EQ_TOK]
DAG_DOM_IDS: tuple[int, ...] = tuple(DAG_TOK2ID[t] for t in DOM_TOKENS)

TOKEN_ARITY: dict[str, int] = {
    "=": 2,
    "E": 2,
    "M_EXP": 1,
    "M_LOG1": 1,
    "M_GADG": 2,
    "M_SUB": 2,
    "M_GADG_EML": 3,
    "LET0": 2,
    "LET1": 2,
    "1": 0,
    "x": 0,
    "y": 0,
    "REF0": 0,
    "REF1": 0,
}

# ------------------------------------------------------------------ Exact Macro Builders & Matchers


def _is_one(t: Node) -> bool:
    return isinstance(t, Leaf) and t.id == 0


def build_m_exp(a: Node) -> Node:
    return EML(a, _ONE)


def build_m_log1(u: Node) -> Node:
    return EML(_ONE, EML(EML(_ONE, u), _ONE))


def build_m_gadg(c: Node, u: Node) -> Node:
    return EML(c, EML(EML(c, u), _ONE))


def build_m_sub(u: Node, v: Node) -> Node:
    return EML(build_m_log1(u), v)


def build_m_gadg_eml(c: Node, u: Node, v: Node) -> Node:
    return EML(build_m_gadg(c, u), v)


def _match_gadg(t: Node) -> tuple[Node, Node] | None:
    if not isinstance(t, EML):
        return None
    c = t.left
    r = t.right
    if isinstance(r, EML) and _is_one(r.right) and isinstance(r.left, EML):
        if r.left.left == c:
            return c, r.left.right
    return None


def _encode_macros_only(node: Node, bindings: dict[Node, str]) -> list[str]:
    """Encode a pure EML tree into macro tokens given active ``node -> REFk`` bindings."""
    ref = bindings.get(node)
    if ref is not None:
        return [ref]
    if isinstance(node, Leaf):
        if node.id == 0:
            return ["1"]
        if node.id == 1:
            return ["x"]
        if node.id == 2:
            return ["y"]
        raise ValueError(f"Unsupported leaf id {node.id} in DAG macro codec")

    # 1. M_SUB(u, v) = eml(eml(1, eml(eml(1, u), 1)), v)
    #    M_GADG_EML(c, u, v) = eml(eml(c, eml(eml(c, u), 1)), v)
    if node.left not in bindings:
        g_left = _match_gadg(node.left)
        if g_left is not None:
            c, u = g_left
            if _is_one(c):
                return ["M_SUB"] + _encode_macros_only(u, bindings) + _encode_macros_only(node.right, bindings)
            return (
                ["M_GADG_EML"]
                + _encode_macros_only(c, bindings)
                + _encode_macros_only(u, bindings)
                + _encode_macros_only(node.right, bindings)
            )

    # 2. M_LOG1(u) / M_GADG(c, u)
    g = _match_gadg(node)
    if g is not None:
        c, u = g
        if _is_one(c):
            return ["M_LOG1"] + _encode_macros_only(u, bindings)
        return ["M_GADG"] + _encode_macros_only(c, bindings) + _encode_macros_only(u, bindings)

    # 3. M_EXP(a) = eml(a, 1)
    if _is_one(node.right):
        return ["M_EXP"] + _encode_macros_only(node.left, bindings)

    # 4. Raw EML(a, b)
    return ["E"] + _encode_macros_only(node.left, bindings) + _encode_macros_only(node.right, bindings)


def _subtree_counts(nodes: Sequence[Node]) -> Counter[Node]:
    """Count all non-leaf subtrees across one or more roots."""
    counts: Counter[Node] = Counter()

    def walk(u: Node) -> None:
        if isinstance(u, EML):
            counts[u] += 1
            walk(u.left)
            walk(u.right)

    for root in nodes:
        walk(root)
    return counts


def _contains_node(root: Node, target: Node) -> bool:
    if root == target:
        return True
    if isinstance(root, EML):
        return _contains_node(root.left, target) or _contains_node(root.right, target)
    return False


def _candidate_let_subtrees(roots: Sequence[Node], max_candidates: int = 8) -> list[Node]:
    """Select high-value repeated subtrees as candidates for LET0 / LET1 hoisting."""
    counts = _subtree_counts(roots)
    scored: list[tuple[int, int, Node]] = []
    for sub, cnt in counts.items():
        if cnt < 2:
            continue
        sz = internal_count(sub)
        if sz < 1:
            continue
        # Heuristic savings: (cnt - 1) * (2*sz) - 1
        gain = (cnt - 1) * (2 * sz) - 1
        scored.append((gain, sz, sub))
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [sub for _, _, sub in scored[:max_candidates]]


def tree_to_dag_macro_tokens(node: Node, use_let: bool = True) -> list[str]:
    """Losslessly encode an EML tree into the shortest DAG + jumping-compiler macro token list."""
    best = _encode_macros_only(node, {})
    if not use_let:
        return best

    cands = _candidate_let_subtrees([node], max_candidates=6)
    if not cands:
        return best

    # Try 1-binding (LET0)
    best_one: tuple[list[str], Node] | None = None
    for s0 in cands:
        if s0 == node:
            continue
        toks = ["LET0"] + _encode_macros_only(s0, {}) + _encode_macros_only(node, {s0: "REF0"})
        if len(toks) < len(best):
            best = toks
            best_one = (toks, s0)

    # Try 2-binding (LET0 + LET1) starting from top candidates
    for s0 in cands[:4]:
        if s0 == node:
            continue
        e0 = _encode_macros_only(s0, {})
        for s1 in cands[:6]:
            if s1 == s0 or s1 == node or _contains_node(s0, s1):
                continue
            e1 = _encode_macros_only(s1, {s0: "REF0"})
            body = _encode_macros_only(node, {s0: "REF0", s1: "REF1"})
            toks = ["LET0"] + e0 + ["LET1"] + e1 + body
            if len(toks) < len(best):
                best = toks

    return best


def dag_macro_tokens_to_tree(tokens: Sequence[str]) -> Node:
    """Losslessly expand a DAG + macro token sequence back to a pure ``eml.tree.Node``."""
    toks = list(tokens)
    if not toks:
        raise ValueError("Empty DAG macro token sequence")

    def parse(idx: int, env: dict[str, Node]) -> tuple[Node, int]:
        if idx >= len(toks):
            raise ValueError("Unexpected end of DAG macro sequence")
        tok = toks[idx]
        idx += 1
        if tok == "1":
            return _ONE, idx
        if tok == "x":
            return _X, idx
        if tok == "y":
            return _Y, idx
        if tok in ("REF0", "REF1"):
            if tok not in env:
                raise ValueError(f"Unbound reference {tok} in DAG macro sequence")
            return env[tok], idx
        if tok == "E":
            a, idx = parse(idx, env)
            b, idx = parse(idx, env)
            return EML(a, b), idx
        if tok == "M_EXP":
            a, idx = parse(idx, env)
            return build_m_exp(a), idx
        if tok == "M_LOG1":
            u, idx = parse(idx, env)
            return build_m_log1(u), idx
        if tok == "M_GADG":
            c, idx = parse(idx, env)
            u, idx = parse(idx, env)
            return build_m_gadg(c, u), idx
        if tok == "M_SUB":
            u, idx = parse(idx, env)
            v, idx = parse(idx, env)
            return build_m_sub(u, v), idx
        if tok == "M_GADG_EML":
            c, idx = parse(idx, env)
            u, idx = parse(idx, env)
            v, idx = parse(idx, env)
            return build_m_gadg_eml(c, u, v), idx
        if tok == "LET0":
            if "REF0" in env:
                raise ValueError("Nested LET0 shadowing REF0 is disallowed")
            val, idx = parse(idx, env)
            env2 = dict(env)
            env2["REF0"] = val
            return parse(idx, env2)
        if tok == "LET1":
            if "REF0" not in env or "REF1" in env:
                raise ValueError("LET1 requires REF0 in scope and no prior REF1")
            val, idx = parse(idx, env)
            env2 = dict(env)
            env2["REF1"] = val
            return parse(idx, env2)
        raise ValueError(f"Unexpected token {tok!r} in DAG macro tree")

    node, end = parse(0, {})
    if end != len(toks):
        raise ValueError(f"Trailing tokens in DAG macro tree: consumed {end} of {len(toks)}")
    return node


def encode_dag_law_tokens(lhs: Node, rhs: Node, dom_tok: str = "<global>", use_let: bool = True) -> list[str]:
    """Encode ``(dom_tok, lhs, rhs)`` as a unified DAG+macro prefix law sequence.

    Uses prefix ``=`` so ``LET0`` / ``LET1`` placed before ``=`` share subtrees
    across BOTH ``lhs`` and ``rhs``, while ``LET0`` / ``LET1`` inside ``lhs`` or
    ``rhs`` handle single-side sharing.
    """
    if dom_tok not in DOMAIN_PROFILES:
        raise ValueError(f"Unknown domain token: {dom_tok!r}")

    # Option A: independent per-side DAG encoding
    best = ["="] + tree_to_dag_macro_tokens(lhs, use_let=use_let) + tree_to_dag_macro_tokens(rhs, use_let=use_let)
    if not use_let:
        return [dom_tok] + best

    # Option B: shared law-level LET0 / LET1 across both sides
    cands = _candidate_let_subtrees([lhs, rhs], max_candidates=6)
    for s0 in cands:
        if s0 == lhs and s0 == rhs:
            continue
        e0 = _encode_macros_only(s0, {})
        b_lhs = _encode_macros_only(lhs, {s0: "REF0"})
        b_rhs = _encode_macros_only(rhs, {s0: "REF0"})
        toks = ["LET0"] + e0 + ["="] + b_lhs + b_rhs
        if len(toks) < len(best):
            best = toks

    for s0 in cands[:4]:
        e0 = _encode_macros_only(s0, {})
        for s1 in cands[:6]:
            if s1 == s0 or _contains_node(s0, s1):
                continue
            e1 = _encode_macros_only(s1, {s0: "REF0"})
            b_lhs = _encode_macros_only(lhs, {s0: "REF0", s1: "REF1"})
            b_rhs = _encode_macros_only(rhs, {s0: "REF0", s1: "REF1"})
            toks = ["LET0"] + e0 + ["LET1"] + e1 + ["="] + b_lhs + b_rhs
            if len(toks) < len(best):
                best = toks

    return [dom_tok] + best


def encode_dag_law(lhs: Node, rhs: Node, dom_tok: str = "<global>", use_let: bool = True) -> list[int]:
    return [DAG_TOK2ID[t] for t in encode_dag_law_tokens(lhs, rhs, dom_tok=dom_tok, use_let=use_let)]


def decode_dag_law_tokens(tokens: Sequence[str]) -> tuple[str, Node, Node]:
    """Decode a unified DAG+macro law token sequence into ``(dom_tok, lhs, rhs)``."""
    toks = list(tokens)
    if len(toks) < 4:
        raise ValueError("DAG law sequence too short")
    dom_tok = toks[0]
    if dom_tok not in DOMAIN_PROFILES:
        raise ValueError(f"Expected domain token first, got {dom_tok!r}")

    def parse_tree(idx: int, env: dict[str, Node]) -> tuple[Node, int]:
        if idx >= len(toks):
            raise ValueError("Unexpected end of DAG law tree")
        tok = toks[idx]
        idx += 1
        if tok == "1":
            return _ONE, idx
        if tok == "x":
            return _X, idx
        if tok == "y":
            return _Y, idx
        if tok in ("REF0", "REF1"):
            if tok not in env:
                raise ValueError(f"Unbound reference {tok}")
            return env[tok], idx
        if tok == "E":
            a, idx = parse_tree(idx, env)
            b, idx = parse_tree(idx, env)
            return EML(a, b), idx
        if tok == "M_EXP":
            a, idx = parse_tree(idx, env)
            return build_m_exp(a), idx
        if tok == "M_LOG1":
            u, idx = parse_tree(idx, env)
            return build_m_log1(u), idx
        if tok == "M_GADG":
            c, idx = parse_tree(idx, env)
            u, idx = parse_tree(idx, env)
            return build_m_gadg(c, u), idx
        if tok == "M_SUB":
            u, idx = parse_tree(idx, env)
            v, idx = parse_tree(idx, env)
            return build_m_sub(u, v), idx
        if tok == "M_GADG_EML":
            c, idx = parse_tree(idx, env)
            u, idx = parse_tree(idx, env)
            v, idx = parse_tree(idx, env)
            return build_m_gadg_eml(c, u, v), idx
        if tok == "LET0":
            if "REF0" in env:
                raise ValueError("Nested LET0 disallowed")
            val, idx = parse_tree(idx, env)
            env2 = dict(env)
            env2["REF0"] = val
            return parse_tree(idx, env2)
        if tok == "LET1":
            if "REF0" not in env or "REF1" in env:
                raise ValueError("LET1 requires REF0 and no prior REF1")
            val, idx = parse_tree(idx, env)
            env2 = dict(env)
            env2["REF1"] = val
            return parse_tree(idx, env2)
        raise ValueError(f"Unexpected tree token {tok!r}")

    def parse_eq(idx: int, env: dict[str, Node]) -> tuple[Node, Node, int]:
        if idx >= len(toks):
            raise ValueError("Unexpected end before '='")
        tok = toks[idx]
        idx += 1
        if tok == "=":
            lhs, idx = parse_tree(idx, env)
            rhs, idx = parse_tree(idx, env)
            return lhs, rhs, idx
        if tok == "LET0":
            if "REF0" in env:
                raise ValueError("Nested law-level LET0 disallowed")
            val, idx = parse_tree(idx, env)
            env2 = dict(env)
            env2["REF0"] = val
            return parse_eq(idx, env2)
        if tok == "LET1":
            if "REF0" not in env or "REF1" in env:
                raise ValueError("Law-level LET1 requires REF0 and no prior REF1")
            val, idx = parse_tree(idx, env)
            env2 = dict(env)
            env2["REF1"] = val
            return parse_eq(idx, env2)
        raise ValueError(f"Expected '=', 'LET0', or 'LET1' at eq slot, got {tok!r}")

    lhs, rhs, end = parse_eq(1, {})
    if end != len(toks):
        raise ValueError(f"Trailing tokens in DAG law: consumed {end} of {len(toks)}")
    return dom_tok, lhs, rhs


def decode_dag_law(seq: Iterable[int]) -> tuple[str, Node, Node]:
    return decode_dag_law_tokens([DAG_VOCAB[i] for i in seq])


# ------------------------------------------------------------------ Compression Benchmark


@dataclass(frozen=True)
class CompressionReport:
    n_laws: int
    mean_raw_tokens: float
    mean_dag_tokens: float
    mean_compression_ratio: float
    max_compression_ratio: float
    mean_tree_internals: float
    max_tree_internals: int
    roundtrip_exact: bool


def benchmark_dag_compression(records: Sequence[LawEntry]) -> CompressionReport:
    """Measure lossless compression of raw prefix tokens vs DAG+macro tokens."""
    raw_lens: list[int] = []
    dag_lens: list[int] = []
    ratios: list[float] = []
    sizes: list[int] = []
    exact = True
    for r in records:
        raw_toks = [r.dom_tok] + to_tokens(r.lhs) + ["="] + to_tokens(r.rhs)
        dag_toks = encode_dag_law_tokens(r.lhs, r.rhs, r.dom_tok, use_let=True)
        dom2, lhs2, rhs2 = decode_dag_law_tokens(dag_toks)
        if dom2 != r.dom_tok or lhs2 != r.lhs or rhs2 != r.rhs:
            exact = False
        raw_lens.append(len(raw_toks))
        dag_lens.append(len(dag_toks))
        ratios.append(len(raw_toks) / max(1, len(dag_toks)))
        sizes.append(max(internal_count(r.lhs), internal_count(r.rhs)))
    n = max(1, len(records))
    return CompressionReport(
        n_laws=len(records),
        mean_raw_tokens=round(sum(raw_lens) / n, 2),
        mean_dag_tokens=round(sum(dag_lens) / n, 2),
        mean_compression_ratio=round(sum(ratios) / n, 3),
        max_compression_ratio=round(max(ratios, default=1.0), 3),
        mean_tree_internals=round(sum(sizes) / n, 2),
        max_tree_internals=max(sizes, default=0),
        roundtrip_exact=exact,
    )


# ------------------------------------------------------------------ Grammar State & Structural Coords


class DagLawGrammarState:
    """Exact stack automaton enforcing acyclic, scoped DAG+macro law syntax."""

    __slots__ = ("has_dom", "stack", "tokens_emitted", "max_tokens")

    def __init__(self, max_tokens: int = 32):
        self.has_dom: bool = False
        # Each entry: (is_eq_slot, scope_mask, depth, path_code)
        self.stack: list[tuple[bool, int, int, int]] = [(True, 0, 0, 1)]
        self.tokens_emitted: int = 0
        self.max_tokens: int = max_tokens

    def clone(self) -> "DagLawGrammarState":
        s = DagLawGrammarState(self.max_tokens)
        s.has_dom = self.has_dom
        s.stack = list(self.stack)
        s.tokens_emitted = self.tokens_emitted
        return s

    def is_done(self) -> bool:
        return self.has_dom and not self.stack

    def current_features(self) -> tuple[int, int, int, int]:
        """Return (depth, open_slots, scope_mask, path_bucket) for structural embeddings."""
        if not self.has_dom:
            return (0, 0, 0, 0)
        if not self.stack:
            return (0, 0, 0, 0)
        _, scope, depth, path = self.stack[-1]
        return (min(depth, 31), min(len(self.stack), 31), scope & 3, path & 127)

    def allowed_token_ids(self, allowed_doms: tuple[int, ...] = DAG_DOM_IDS) -> list[int]:
        if not self.has_dom:
            return list(allowed_doms)
        if not self.stack:
            return []
        is_eq, scope, depth, _ = self.stack[-1]
        remaining = self.max_tokens - self.tokens_emitted
        # After emitting 1 token of arity k, stack has (len(stack) - 1 + k) slots,
        # which need at least that many remaining tokens; also an eq slot needs >= 3 tokens (=, leaf, leaf).
        min_other = sum(3 if slot[0] else 1 for slot in self.stack[:-1])

        allowed: list[int] = []
        if is_eq:
            # '=' consumes eq slot and opens 2 tree slots (needs 1 + 2 = 3 tokens)
            if 1 + 2 + min_other <= remaining:
                allowed.append(DAG_EQ_ID)
            # LET0 / LET1 at eq level opens 1 tree binding + 1 eq body (needs 1 + 1 + 3 = 5 tokens)
            if (scope & 1) == 0 and depth < 4 and (1 + 1 + 3 + min_other) <= remaining:
                allowed.append(DAG_TOK2ID["LET0"])
            if (scope & 1) != 0 and (scope & 2) == 0 and depth < 4 and (1 + 1 + 3 + min_other) <= remaining:
                allowed.append(DAG_TOK2ID["LET1"])
            return allowed

        # Tree slot: leaves always allowed if enough room for other slots
        for leaf in ("1", "x", "y"):
            allowed.append(DAG_TOK2ID[leaf])
        if (scope & 1) != 0:
            allowed.append(DAG_TOK2ID["REF0"])
        if (scope & 2) != 0:
            allowed.append(DAG_TOK2ID["REF1"])

        # Operators allowed only when token budget can still close all open slots
        for op in ("M_EXP", "M_LOG1", "E", "M_GADG", "M_SUB", "M_GADG_EML"):
            k = TOKEN_ARITY[op]
            if (1 + k + min_other) <= remaining and depth < 14:
                allowed.append(DAG_TOK2ID[op])
        if (scope & 1) == 0 and depth < 6 and (1 + 2 + min_other) <= remaining:
            allowed.append(DAG_TOK2ID["LET0"])
        if (scope & 1) != 0 and (scope & 2) == 0 and depth < 6 and (1 + 2 + min_other) <= remaining:
            allowed.append(DAG_TOK2ID["LET1"])
        return allowed

    def step(self, tok_id: int) -> None:
        tok = DAG_VOCAB[tok_id]
        self.tokens_emitted += 1
        if not self.has_dom:
            if tok not in DOMAIN_PROFILES:
                raise ValueError(f"Expected domain token, got {tok!r}")
            self.has_dom = True
            return
        if not self.stack:
            raise ValueError("Grammar already complete")
        is_eq, scope, depth, path = self.stack.pop()
        if is_eq:
            if tok == "=":
                # Push RHS then LHS
                self.stack.append((False, scope, 0, 3))
                self.stack.append((False, scope, 0, 2))
                return
            if tok == "LET0":
                self.stack.append((True, scope | 1, depth + 1, ((path << 1) | 1) & 127))
                self.stack.append((False, scope, depth + 1, (path << 1) & 127))
                return
            if tok == "LET1":
                self.stack.append((True, scope | 2, depth + 1, ((path << 1) | 1) & 127))
                self.stack.append((False, scope, depth + 1, (path << 1) & 127))
                return
            raise ValueError(f"Invalid eq-slot token {tok!r}")

        if tok in ("1", "x", "y", "REF0", "REF1"):
            return
        if tok in ("M_EXP", "M_LOG1"):
            self.stack.append((False, scope, depth + 1, (path << 1) & 127))
            return
        if tok in ("E", "M_GADG", "M_SUB"):
            self.stack.append((False, scope, depth + 1, ((path << 1) | 1) & 127))
            self.stack.append((False, scope, depth + 1, (path << 1) & 127))
            return
        if tok == "M_GADG_EML":
            self.stack.append((False, scope, depth + 1, ((path << 1) | 1) & 127))
            self.stack.append((False, scope, depth + 1, ((path << 1) | 1) & 127))
            self.stack.append((False, scope, depth + 1, (path << 1) & 127))
            return
        if tok == "LET0":
            self.stack.append((False, scope | 1, depth + 1, ((path << 1) | 1) & 127))
            self.stack.append((False, scope, depth + 1, (path << 1) & 127))
            return
        if tok == "LET1":
            self.stack.append((False, scope | 2, depth + 1, ((path << 1) | 1) & 127))
            self.stack.append((False, scope, depth + 1, (path << 1) & 127))
            return
        raise ValueError(f"Unexpected tree token {tok!r}")


def _dag_structural_coords(inp_ids: Sequence[int]) -> tuple[list[int], list[int], list[int], list[int]]:
    """Compute per-position (depth, open_slots, scope_mask, path_bucket) for causal input ``[<bos>, t0, ...]``."""
    st = DagLawGrammarState(max_tokens=max(64, len(inp_ids) + 4))
    depths: list[int] = []
    opens: list[int] = []
    scopes: list[int] = []
    paths: list[int] = []
    for tok_id in inp_ids:
        if tok_id == DAG_BOS_ID:
            d, o, sc, p = st.current_features()
            depths.append(d)
            opens.append(o)
            scopes.append(sc)
            paths.append(p)
            continue
        if tok_id == DAG_PAD_ID or st.is_done():
            depths.append(0)
            opens.append(0)
            scopes.append(0)
            paths.append(0)
            continue
        st.step(tok_id)
        d, o, sc, p = st.current_features()
        depths.append(d)
        opens.append(o)
        scopes.append(sc)
        paths.append(p)
    return depths, opens, scopes, paths


# ------------------------------------------------------------------ Neural DAG+Macro Law Proposer


class DagMacroLawProposer(nn.Module):
    """Grammar-aware causal Transformer generating laws directly in DAG + jumping-compiler macro space."""

    def __init__(
        self,
        d_model: int = 128,
        n_heads: int = 4,
        n_layers: int = 4,
        max_len: int = 48,
        dropout: float = 0.1,
    ):
        super().__init__()
        self.d_model = d_model
        self.max_len = max_len
        self.tok_emb = nn.Embedding(len(DAG_VOCAB), d_model, padding_idx=DAG_PAD_ID)
        self.pos_emb = nn.Embedding(max_len, d_model)
        self.depth_emb = nn.Embedding(32, d_model)
        self.open_emb = nn.Embedding(32, d_model)
        self.scope_emb = nn.Embedding(4, d_model)
        self.path_emb = nn.Embedding(128, d_model)
        layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=n_heads,
            dim_feedforward=d_model * 4,
            dropout=dropout,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.blocks = nn.TransformerEncoder(layer, num_layers=n_layers, enable_nested_tensor=False)
        self.ln = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, DAG_OUT_VOCAB)

    def forward(
        self,
        inp: torch.Tensor,
        depths: torch.Tensor | None = None,
        opens: torch.Tensor | None = None,
        scopes: torch.Tensor | None = None,
        paths: torch.Tensor | None = None,
    ) -> torch.Tensor:
        B, T = inp.shape
        pos = torch.arange(T, device=inp.device).unsqueeze(0).expand(B, T)
        h = self.tok_emb(inp) + self.pos_emb(pos)
        if depths is not None:
            h = h + self.depth_emb(depths) + self.open_emb(opens) + self.scope_emb(scopes) + self.path_emb(paths)
        causal = torch.triu(torch.full((T, T), float("-inf"), device=inp.device), diagonal=1)
        h = self.blocks(h, mask=causal)
        return self.head(self.ln(h))


def build_dag_training_sequences(
    book: LawBook,
    include_xy_swap: bool = True,
    include_macro_augment: bool = True,
    seed: int = 0,
) -> list[list[int]]:
    """Build DAG+macro training sequences from a LawBook (with xy-swap & compositional macro augmentations)."""
    seqs: list[list[int]] = []
    seen: set[tuple[int, ...]] = set()

    def add(lhs: Node, rhs: Node, dom: str) -> None:
        ids = encode_dag_law(lhs, rhs, dom, use_let=True)
        t = tuple(ids)
        if t not in seen:
            seen.add(t)
            seqs.append(ids)

    for r in book.all_entries:
        add(r.lhs, r.rhs, r.dom_tok)
        add(r.rhs, r.lhs, r.dom_tok)
        if include_xy_swap:
            sl, sr = swap_xy(r.lhs), swap_xy(r.rhs)
            add(sl, sr, r.dom_tok)
            add(sr, sl, r.dom_tok)

    if include_macro_augment:
        rng = random.Random(seed)
        # Synthesize deep compositional macro training examples via valid substitution
        # of small macro expressions (M_EXP, M_LOG1, M_GADG) into global book laws.
        global_recs = [r for r in book.all_entries if r.dom_tok == "<global>"][:40]
        sub_terms: list[Node] = [
            build_m_exp(_X),
            build_m_exp(_Y),
            build_m_log1(_X),
            build_m_log1(_Y),
            build_m_gadg(_Y, _X),
            build_m_gadg(_X, _Y),
            build_m_sub(_X, _Y),
            EML(_X, _Y),
        ]
        for r in global_recs:
            for _ in range(2):
                sx = rng.choice(sub_terms)
                sy = rng.choice(sub_terms)
                def _sub(u: Node) -> Node:
                    if isinstance(u, Leaf):
                        if u.id == 1:
                            return sx
                        if u.id == 2:
                            return sy
                        return u
                    return EML(_sub(u.left), _sub(u.right))
                nl, nr = _sub(r.lhs), _sub(r.rhs)
                if max(internal_count(nl), internal_count(nr)) <= 22:
                    add(nl, nr, "<global>")

    return seqs


def train_dag_proposer(
    model: DagMacroLawProposer,
    seqs: Sequence[Sequence[int]],
    epochs: int = 120,
    batch_size: int = 32,
    lr: float = 2e-3,
    device: str | torch.device = "auto",
    seed: int = 42,
) -> dict[str, float]:
    """Train ``DagMacroLawProposer`` with exact DAG+macro teacher forcing."""
    dev = resolve_device(device)
    model.to(dev)
    model.train()
    rng = random.Random(seed)
    torch.manual_seed(seed)

    max_len = model.max_len
    valid_seqs = [list(s) for s in seqs if 4 <= len(s) <= max_len]
    if not valid_seqs:
        raise ValueError("No valid DAG sequences to train on")

    # Precompute padded tensors
    precomputed: list[tuple[list[int], list[int], list[int], list[int], list[int], list[int]]] = []
    for s in valid_seqs:
        inp = [DAG_BOS_ID] + s[:-1]
        tgt = list(s)
        d, o, sc, p = _dag_structural_coords(inp)
        precomputed.append((inp, tgt, d, o, sc, p))

    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max(1, epochs))
    loss_fn = nn.CrossEntropyLoss(ignore_index=DAG_PAD_ID)

    first_loss = 0.0
    last_loss = 0.0
    for ep in range(epochs):
        rng.shuffle(precomputed)
        ep_loss = 0.0
        n_batches = 0
        for i in range(0, len(precomputed), batch_size):
            batch = precomputed[i : i + batch_size]
            T = max(len(x[0]) for x in batch)
            B = len(batch)
            inp_t = torch.full((B, T), DAG_PAD_ID, dtype=torch.long)
            tgt_t = torch.full((B, T), DAG_PAD_ID, dtype=torch.long)
            d_t = torch.zeros((B, T), dtype=torch.long)
            o_t = torch.zeros((B, T), dtype=torch.long)
            sc_t = torch.zeros((B, T), dtype=torch.long)
            p_t = torch.zeros((B, T), dtype=torch.long)
            for bi, (inp, tgt, d, o, sc, p) in enumerate(batch):
                L = len(inp)
                inp_t[bi, :L] = torch.tensor(inp, dtype=torch.long)
                tgt_t[bi, :L] = torch.tensor(tgt, dtype=torch.long)
                d_t[bi, :L] = torch.tensor(d, dtype=torch.long)
                o_t[bi, :L] = torch.tensor(o, dtype=torch.long)
                sc_t[bi, :L] = torch.tensor(sc, dtype=torch.long)
                p_t[bi, :L] = torch.tensor(p, dtype=torch.long)

            logits = model(
                inp_t.to(dev, non_blocking=True),
                d_t.to(dev, non_blocking=True),
                o_t.to(dev, non_blocking=True),
                sc_t.to(dev, non_blocking=True),
                p_t.to(dev, non_blocking=True),
            )
            loss = loss_fn(logits.reshape(-1, DAG_OUT_VOCAB), tgt_t.to(dev, non_blocking=True).reshape(-1))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            ep_loss += float(loss.item())
            n_batches += 1
        sched.step()
        avg = ep_loss / max(1, n_batches)
        if ep == 0:
            first_loss = avg
        last_loss = avg
    model.eval()
    return {"first_loss": round(first_loss, 4), "final_loss": round(last_loss, 4), "n_seqs": len(valid_seqs)}


@torch.no_grad()
def sample_dag_candidates(
    model: DagMacroLawProposer,
    book: LawBook,
    n_samples: int = 128,
    min_size: int = 8,
    max_size: int = 18,
    max_dag_tokens: int = 24,
    temperature: float = 0.9,
    allowed_doms: tuple[str, ...] = ("<global>",),
    device: str | torch.device = "auto",
    seed: int = 0,
) -> list[DagLawCandidate]:
    """Sample grammar-valid DAG+macro laws, expand losslessly to EML trees, and filter novelty."""
    dev = resolve_device(device)
    model.to(dev)
    model.eval()
    rng = random.Random(seed)
    torch.manual_seed(seed)

    dom_ids = tuple(DAG_TOK2ID[d] for d in allowed_doms)
    max_toks = min(max_dag_tokens, model.max_len - 1)
    out: list[DagLawCandidate] = []
    seen_pairs: set[tuple[str, Node, Node]] = set()

    for _ in range(n_samples):
        st = DagLawGrammarState(max_tokens=max_toks)
        inp: list[int] = [DAG_BOS_ID]
        seq: list[int] = []
        d_list, o_list, sc_list, p_list = [0], [0], [0], [0]
        total_lp = 0.0

        while not st.is_done() and len(seq) < max_toks:
            allowed = st.allowed_token_ids(allowed_doms=dom_ids)
            if not allowed:
                break
            inp_t = torch.tensor([inp], dtype=torch.long, device=dev)
            d_t = torch.tensor([d_list], dtype=torch.long, device=dev)
            o_t = torch.tensor([o_list], dtype=torch.long, device=dev)
            sc_t = torch.tensor([sc_list], dtype=torch.long, device=dev)
            p_t = torch.tensor([p_list], dtype=torch.long, device=dev)
            logits = model(inp_t, d_t, o_t, sc_t, p_t)[0, -1]

            mask = torch.full((DAG_OUT_VOCAB,), float("-inf"), device=dev)
            for aid in allowed:
                mask[aid] = 0.0
            masked = (logits + mask) / max(1e-3, temperature)
            probs = torch.softmax(masked, dim=-1)
            tok_id = int(torch.multinomial(probs, 1).item())
            lp = float(torch.log_softmax(logits + mask, dim=-1)[tok_id].item())
            total_lp += lp

            st.step(tok_id)
            seq.append(tok_id)
            inp.append(tok_id)
            d, o, sc, p = st.current_features()
            d_list.append(d)
            o_list.append(o)
            sc_list.append(sc)
            p_list.append(p)

        if not st.is_done():
            continue
        try:
            dom_tok, lhs, rhs = decode_dag_law(seq)
        except Exception:
            continue
        sz = max(internal_count(lhs), internal_count(rhs))
        if sz < min_size or sz > max_size:
            continue
        if (dom_tok, lhs, rhs) in seen_pairs or (dom_tok, rhs, lhs) in seen_pairs:
            continue
        if book.novelty_rejection_reason(lhs, rhs) is not None:
            continue
        seen_pairs.add((dom_tok, lhs, rhs))
        out.append(
            DagLawCandidate(
                lhs=lhs,
                rhs=rhs,
                dom_tok=dom_tok,
                log_prob=total_lp / max(1, len(seq)),
                source=f"dag_macro(toks={len(seq)},sz={sz})",
            )
        )

    out.sort(key=lambda c: c.log_prob, reverse=True)
    return out


# ------------------------------------------------------------------ Deep Macro Structural Generator (Guaranteed High-Depth Proposals)


def synthesize_deep_dag_macro_laws(
    book: LawBook,
    target_min_size: int = 11,
    target_max_size: int = 16,
    limit: int = 24,
    seed: int = 0,
) -> list[DagLawCandidate]:
    """Generate deep (size 11–16) jumping-compiler macro law candidates via DAG macro templates.

    Each candidate is encoded compactly in DAG+macro space (typically 6–10 tokens),
    expanded losslessly to pure ``eml.tree.Node`` (11–16 gates), filtered for strict
    novelty against ``book``, and MUST still be verified by Lean 4 before acceptance.
    """
    rng = random.Random(seed)
    cands: list[DagLawCandidate] = []
    seen: set[tuple[Node, Node]] = set()

    # Macro building blocks of various sizes (1–5 gates each)
    atoms: list[Node] = [
        _ONE,
        _X,
        _Y,
        build_m_exp(_X),
        build_m_exp(_Y),
        EML(_X, _Y),
        EML(_Y, _X),
        build_m_log1(_X),
        build_m_log1(_Y),
        build_m_gadg(_X, _Y),
        build_m_gadg(_Y, _X),
        build_m_sub(_X, _Y),
        build_m_sub(_Y, _X),
    ]

    def _emit(lhs: Node, rhs: Node, tag: str) -> None:
        if lhs == rhs:
            return
        sz = max(internal_count(lhs), internal_count(rhs))
        if sz < target_min_size or sz > target_max_size:
            return
        key = (lhs, rhs) if pretty(lhs) <= pretty(rhs) else (rhs, lhs)
        if key in seen:
            return
        if book.novelty_rejection_reason(lhs, rhs) is not None:
            return
        seen.add(key)
        dag_toks = encode_dag_law_tokens(lhs, rhs, "<global>", use_let=True)
        # Verify exact round-trip before emitting
        d2, l2, r2 = decode_dag_law_tokens(dag_toks)
        assert d2 == "<global>" and l2 == lhs and r2 == rhs
        cands.append(
            DagLawCandidate(
                lhs=lhs,
                rhs=rhs,
                dom_tok="<global>",
                log_prob=-float(len(dag_toks)),
                source=f"dag_macro_{tag}(dag_toks={len(dag_toks)},raw_sz={sz})",
            )
        )

    # Family 1: Deep conjugate base-swap chains
    # M_GADG_EML(c1, u, v) = M_GADG_EML(c2, u, v) for rich c1 != c2, u, v
    bases = [
        build_m_exp(_X),
        build_m_exp(_Y),
        EML(_X, _Y),
        EML(_Y, _X),
        build_m_log1(_X),
        build_m_log1(_Y),
        build_m_gadg(_X, _Y),
        build_m_sub(_X, _Y),
    ]
    for _ in range(limit * 4):
        c1, c2 = rng.sample(bases, 2)
        u = rng.choice(atoms[3:])
        v = rng.choice(atoms[1:])
        _emit(build_m_gadg_eml(c1, u, v), build_m_gadg_eml(c2, u, v), "base_swap")
        if len(cands) >= limit // 2:
            break

    # Family 2: Deep nested double-gadget collapse / right-commutativity
    # M_GADG_EML(c1, M_GADG_EML(c2, EML(a, u), v), w) = M_GADG_EML(c3, EML(a, v), ...) etc.
    for _ in range(limit * 6):
        c1 = rng.choice(bases[:5])
        c2 = rng.choice(bases[:5])
        a = rng.choice(atoms[1:7])
        u = rng.choice(atoms[1:6])
        v = rng.choice(atoms[1:6])
        if u == v:
            continue
        # Right-commutativity under distinct complex bases c1, c2
        lhs = build_m_gadg_eml(c1, EML(a, u), v)
        rhs = build_m_gadg_eml(c2, EML(a, v), u)
        _emit(lhs, rhs, "right_comm")

        # Double-nested gadget collapse: M_GADG_EML(c1, M_GADG(c2, u), v) = M_GADG_EML(c2, M_GADG(c1, u), v)
        lhs2 = build_m_gadg_eml(c1, build_m_gadg(c2, u), v)
        rhs2 = build_m_gadg_eml(c2, build_m_gadg(c1, u), v)
        _emit(lhs2, rhs2, "nested_swap")

        # 3-way right-rotation: M_GADG_EML(c1, M_GADG_EML(c2, EML(a, u), v), w)
        w = rng.choice(atoms[1:5])
        if w != u and w != v:
            lhs3 = build_m_gadg_eml(c1, build_m_gadg_eml(c2, EML(a, u), v), w)
            rhs3 = build_m_gadg_eml(c1, build_m_gadg_eml(c2, EML(a, w), u), v)
            _emit(lhs3, rhs3, "triple_rot")

        if len(cands) >= limit:
            break

    return cands[:limit]
