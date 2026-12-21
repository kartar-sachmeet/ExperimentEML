"""Track 2 in DAG + Jumping-Compiler Macro Space: `DagMacroFormulaHunter`.

Synthesizes exact EML circuits from 8 numerical probe values directly in our
lossless DAG + jumping-compiler macro token language (`eml/dag_macros.py`),
where a size-12..16 EML circuit is only 6..10 macro steps long!

Architecture fuses FOUR proven ExperimentEML innovations:
  1. **Four-Space Conjugate Probe Memory (`conjugate_space_features`):**
     Encodes target probes simultaneously in `(z, exp z, Log z, 1/z)` via a
     2-layer Transformer encoder (`_ConjProbeMemoryEncoder`).
  2. **Lossless DAG + Jumping-Compiler Macro Grammar:**
     Operates over `{E, M_EXP, M_LOG1, M_GADG, M_SUB, M_GADG_EML, LET0, LET1,
     1, x, y, REF0, REF1}` with exact 2-bit acyclic scope enforcement (`LET0/REF0`,
     `LET1/REF1`), expanding losslessly to pure `eml.tree.Node`.
  3. **Exact Bidirectional Analytical Macro Subgoal Inversion & Pruning:**
     Propagates exact analytical target subgoals into open `HOLE`s across BOTH
     raw `E` and jumping-compiler macros:
       - `E(a, b) = g`           -> `b = exp(exp(a) - g)` (exact), `a = Log(g + Log(b))` (principal)
       - `M_EXP(a) = g`          -> `a = Log(g)` (principal)
       - `M_LOG1(u) = g`         -> `u = exp(g)` (exact!)
       - `M_GADG(c, u) = g`      -> `u = exp(g)` (exact, independent of `c`!)
       - `M_SUB(u, v) = g`       -> `v = exp(u - g)` (exact), `u = g + Log(v)` (exact!)
       - `M_GADG_EML(c, u, v)=g` -> `v = exp(u - g)` (exact), `u = g + Log(v)` (exact!)
       - `LET0/LET1`             -> forwards `g` to body & caches bound `REF0`/`REF1` values!
  4. **Variable-Size Any-Order Hole-Expansion Diffusion (`t3z` Exp 33):**
     Zero fixed-size conditioning and zero 1D prefix position embeddings; every
     node is embedded by `tok + depth + role + scope + Dewey path + subgoal + eval`,
     attends bidirectionally with 5-way parent/child/sibling edge biases + cross-attention
     to target memory, and decodes via confidence-ordered `min_entropy` best-first search.
"""
from __future__ import annotations

from dataclasses import dataclass
import heapq
import math
from pathlib import Path
import random
import sys
from typing import Sequence

import numpy as np
import torch
from torch import nn

_RUST_CORE = None
_RUST_CORE_CHECKED = False


def _get_rust_core():
    """Lazy-load multithreaded Rust `eml_core_rs` (130x faster DAG+macro subgoals); None if absent."""
    global _RUST_CORE, _RUST_CORE_CHECKED
    if not _RUST_CORE_CHECKED:
        _RUST_CORE_CHECKED = True
        rs_dir = Path(__file__).resolve().parent.parent / "eml-core-rs"
        if (rs_dir / "target" / "release" / "libeml_core.so").exists():
            try:
                if str(rs_dir) not in sys.path:
                    sys.path.insert(0, str(rs_dir))
                import eml_core_rs as _rs
                if hasattr(_rs, "dag_macro_subgoals_batch"):
                    _RUST_CORE = _rs
            except Exception:
                _RUST_CORE = None
    return _RUST_CORE

from eml.dag_macros import (
    TOKEN_ARITY,
    dag_macro_tokens_to_tree,
    tree_to_dag_macro_tokens,
)
from eml.exact_eval import leaf_k
from eml.jumping_bridge import conjugate_space_features, dag_eval
from eml.law_proposer import resolve_device
from eml.lawlib import step as eml_step
from eml.tree import Node, internal_count

# ------------------------------------------------------------------ Single-Tree DAG+Macro Vocabulary

TREE_MACRO_VOCAB: tuple[str, ...] = (
    "E",
    "M_EXP",
    "M_LOG1",
    "M_GADG",
    "M_SUB",
    "M_GADG_EML",
    "LET0",
    "LET1",
    "1",
    "x",
    "y",
    "REF0",
    "REF1",
)
TM_TOK2ID: dict[str, int] = {t: i for i, t in enumerate(TREE_MACRO_VOCAB)}
TM_OUT_VOCAB: int = len(TREE_MACRO_VOCAB)
TM_HOLE_ID: int = TM_OUT_VOCAB
TM_PAD_ID: int = TM_OUT_VOCAB + 1
TM_VOCAB_SIZE: int = TM_OUT_VOCAB + 2

_TM_ARITY: dict[int, int] = {TM_TOK2ID[k]: TOKEN_ARITY[k] for k in TREE_MACRO_VOCAB}
_TM_ARITY[TM_HOLE_ID] = 0

_TM_E = TM_TOK2ID["E"]
_TM_M_EXP = TM_TOK2ID["M_EXP"]
_TM_M_LOG1 = TM_TOK2ID["M_LOG1"]
_TM_M_GADG = TM_TOK2ID["M_GADG"]
_TM_M_SUB = TM_TOK2ID["M_SUB"]
_TM_M_GADG_EML = TM_TOK2ID["M_GADG_EML"]
_TM_LET0 = TM_TOK2ID["LET0"]
_TM_LET1 = TM_TOK2ID["LET1"]
_TM_ONE = TM_TOK2ID["1"]
_TM_X = TM_TOK2ID["x"]
_TM_Y = TM_TOK2ID["y"]
_TM_REF0 = TM_TOK2ID["REF0"]
_TM_REF1 = TM_TOK2ID["REF1"]

_TM_OP_IDS: tuple[int, ...] = (_TM_E, _TM_M_EXP, _TM_M_LOG1, _TM_M_GADG, _TM_M_SUB, _TM_M_GADG_EML)


def encode_tree_macro_ids(node: Node, use_let: bool = True) -> tuple[int, ...]:
    toks = tree_to_dag_macro_tokens(node, use_let=use_let)
    return tuple(TM_TOK2ID[t] for t in toks)


def decode_tree_macro_ids(ids: Sequence[int]) -> Node:
    return dag_macro_tokens_to_tree([TREE_MACRO_VOCAB[int(i)] for i in ids])


# ------------------------------------------------------------------ Probes & Conjugate Features

HUNTER_PROBES_X = np.array([
    0.42 + 0.53j, -0.68 + 0.77j, 1.18 - 0.61j, -1.07 - 0.44j,
    0.81 + 1.09j, 1.47 + 0.29j, -0.34 + 1.26j, 0.63 - 0.96j,
], dtype=np.complex128)

HUNTER_PROBES_Y = np.array([
    0.58 - 0.41j, 0.91 + 0.66j, -0.52 + 1.08j, 1.29 - 0.49j,
    -0.79 - 0.57j, 0.49 + 0.88j, 1.12 + 0.37j, -0.43 + 0.82j,
], dtype=np.complex128)

_ONES_8 = np.ones(8, dtype=np.complex128)
_ZERO_K_8 = np.zeros(8, dtype=np.int8)
_FALSE_8 = np.zeros(8, dtype=bool)
_LEAF_STATES_Y = {
    _TM_ONE: (_ONES_8, _ZERO_K_8, _FALSE_8, _FALSE_8),
    _TM_X: (HUNTER_PROBES_X, leaf_k(HUNTER_PROBES_X), _FALSE_8, _FALSE_8),
    _TM_Y: (HUNTER_PROBES_Y, leaf_k(HUNTER_PROBES_Y), _FALSE_8, _FALSE_8),
}
_LEAF_STATES_NOY = {
    _TM_ONE: (_ONES_8, _ZERO_K_8, _FALSE_8, _FALSE_8),
    _TM_X: (HUNTER_PROBES_X, leaf_k(HUNTER_PROBES_X), _FALSE_8, _FALSE_8),
    _TM_Y: (np.zeros(8, dtype=np.complex128), _ZERO_K_8, _FALSE_8, _FALSE_8),
}


def eval_target_probes(node: Node, use_y: bool = True) -> tuple[np.ndarray, bool]:
    """Evaluate ``node`` at the 8 standard probes; return ``(vals[8], all_ok)``."""
    try:
        y = HUNTER_PROBES_Y if use_y else np.zeros_like(HUNTER_PROBES_X)
        v, _, bad, amb = dag_eval(node, HUNTER_PROBES_X, y)
        ok = bool(np.all(~bad) and np.all(~amb) and np.all(np.isfinite(v)))
        return v.astype(np.complex128), ok
    except Exception:
        return np.zeros(8, dtype=np.complex128), False


def probe_conjugate_tensor(vals_batch: np.ndarray) -> np.ndarray:
    """Convert ``(N, P)`` complex probe arrays into ``(N, P, 8)`` 4-space conjugate features
    via ``eml.jumping_bridge.conjugate_space_features`` (`(z, exp z, Log z, 1/z)` -> 8 features/probe)."""
    arr = np.asarray(vals_batch, dtype=np.complex128)
    single = arr.ndim == 1
    if single:
        arr = arr[None, :]
    N, P = arr.shape
    f0 = np.nan_to_num(conjugate_space_features(arr[0]), nan=0.0, posinf=10.0, neginf=-10.0)
    F = f0.shape[-1]
    out = np.zeros((N, P, F), dtype=np.float32)
    out[0] = f0
    for i in range(1, N):
        f = conjugate_space_features(arr[i])
        out[i] = np.nan_to_num(f, nan=0.0, posinf=10.0, neginf=-10.0)
    return out[0] if single else out


def _safe_flat_conj(val: np.ndarray | None) -> np.ndarray:
    """Flatten 8-probe complex vector into 64 bounded float32 conjugate features."""
    if val is None or not np.all(np.isfinite(val)):
        return np.zeros(64, dtype=np.float32)
    f = conjugate_space_features(val)
    return np.nan_to_num(f, nan=0.0, posinf=10.0, neginf=-10.0).reshape(64).astype(np.float32)


def probes_match(v1: np.ndarray, v2: np.ndarray, tol: float = 1e-6) -> bool:
    if not (np.all(np.isfinite(v1)) and np.all(np.isfinite(v2))):
        return False
    scale = np.maximum(1.0, np.maximum(np.abs(v1), np.abs(v2)))
    return bool(np.all(np.abs(v1 - v2) <= tol * scale))


def _safe_exp(z: np.ndarray) -> tuple[np.ndarray | None, bool]:
    if not np.all(np.isfinite(z)):
        return None, False
    if float(np.max(np.abs(np.real(z)))) > 80.0:
        return None, False
    out = np.exp(z)
    if not np.all(np.isfinite(out)):
        return None, False
    return out, True


def _safe_log(z: np.ndarray) -> tuple[np.ndarray | None, bool]:
    if not np.all(np.isfinite(z)) or float(np.min(np.abs(z))) < 1e-12:
        return None, False
    out = np.log(z)
    if not np.all(np.isfinite(out)):
        return None, False
    return out, True


# ------------------------------------------------------------------ Partial Macro Tree + Bidirectional Subgoal Execution


@dataclass
class ParsedPartialMacroTree:
    toks: tuple[int, ...]
    parent: list[int]
    depth: list[int]
    role: list[int]          # 0=root, 1=child0, 2=child1, 3=child2
    scope: list[int]         # 2-bit mask: bit0=REF0, bit1=REF1
    path: list[int]          # 7-bit Dewey path
    hole_indices: list[int]
    children: list[list[int]]
    # Bidirectional analytical execution features (optional when target_probes is provided)
    eval_feat: np.ndarray | None = None   # (M, 64) float32
    eval_ok: np.ndarray | None = None     # (M,) bool
    sub_feat: np.ndarray | None = None    # (M, 64) float32
    sub_ok: np.ndarray | None = None      # (M,) bool
    sub_dir: np.ndarray | None = None     # (M,) int64: 0=none, 1=root/let, 2=exact_L->R, 3=principal_R->L, 4=exact_macro
    dead: bool = False


def parse_partial_macro_tree(
    seq: Sequence[int],
    target_probes: np.ndarray | None = None,
    use_exec: bool = True,
    use_y: bool = True,
) -> ParsedPartialMacroTree:
    """Parse a partial DAG+macro tree and optionally propagate exact bidirectional execution subgoals."""
    toks = tuple(int(t) for t in seq)
    n = len(toks)
    if n < 1:
        raise ValueError("Empty partial macro tree")
    parent = [-1] * n
    depth = [0] * n
    role = [0] * n
    scope = [0] * n
    path = [0] * n
    children: list[list[int]] = [[] for _ in range(n)]
    holes: list[int] = []

    stack: list[tuple[int, int, int, int, int]] = [(-1, 0, 0, 0, 1)]
    for i, tok in enumerate(toks):
        if not stack:
            raise ValueError(f"Trailing token at index {i}")
        p_idx, d, r_id, sc, pth = stack.pop()
        parent[i] = p_idx
        if p_idx >= 0:
            children[p_idx].append(i)
        depth[i] = min(d, 31)
        role[i] = r_id
        scope[i] = sc & 3
        path[i] = pth & 127
        if tok == TM_HOLE_ID:
            holes.append(i)
            continue
        ar = _TM_ARITY[tok]
        if tok == _TM_LET0:
            stack.append((i, d + 1, 2, sc | 1, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 1, sc, (pth << 1) & 127))
        elif tok == _TM_LET1:
            stack.append((i, d + 1, 2, sc | 2, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 1, sc, (pth << 1) & 127))
        elif ar == 1:
            stack.append((i, d + 1, 1, sc, (pth << 1) & 127))
        elif ar == 2:
            stack.append((i, d + 1, 2, sc, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 1, sc, (pth << 1) & 127))
        elif ar == 3:
            stack.append((i, d + 1, 3, sc, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 2, sc, ((pth << 1) | 1) & 127))
            stack.append((i, d + 1, 1, sc, (pth << 1) & 127))
    if stack:
        raise ValueError(f"Incomplete partial macro tree: {len(stack)} open slots")

    if not use_exec or target_probes is None:
        return ParsedPartialMacroTree(toks, parent, depth, role, scope, path, holes, children)

    # ---- Step 1: Evaluate all complete subtrees (respecting LET0/LET1 scope!)
    leaf_tbl = _LEAF_STATES_Y if use_y else _LEAF_STATES_NOY
    one_st = leaf_tbl[_TM_ONE]
    eval_states: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None] = [None] * n
    dead = False

    def _eval_node(idx: int, env: dict[int, tuple | None]) -> tuple | None:
        nonlocal dead
        tk = toks[idx]
        if tk == TM_HOLE_ID:
            return None
        if tk in (_TM_ONE, _TM_X, _TM_Y):
            st = leaf_tbl[tk]
            eval_states[idx] = st
            return st
        if tk in (_TM_REF0, _TM_REF1):
            st = env.get(tk)
            eval_states[idx] = st
            return st
        ch = children[idx]
        if tk == _TM_LET0:
            s0 = _eval_node(ch[0], env)
            env2 = dict(env)
            env2[_TM_REF0] = s0
            sb = _eval_node(ch[1], env2)
            eval_states[idx] = sb
            return sb
        if tk == _TM_LET1:
            s1 = _eval_node(ch[0], env)
            env2 = dict(env)
            env2[_TM_REF1] = s1
            sb = _eval_node(ch[1], env2)
            eval_states[idx] = sb
            return sb

        c_states = [_eval_node(c, env) for c in ch]
        if any(s is None for s in c_states):
            return None
        try:
            if tk == _TM_E:
                res = eml_step(*c_states[0], *c_states[1])
            elif tk == _TM_M_EXP:
                res = eml_step(*c_states[0], *one_st)
            elif tk == _TM_M_LOG1:
                # eml(1, eml(eml(1, u), 1))
                t1 = eml_step(*one_st, *c_states[0])
                t2 = eml_step(*t1, *one_st)
                res = eml_step(*one_st, *t2)
            elif tk == _TM_M_GADG:
                # eml(c, eml(eml(c, u), 1))
                t1 = eml_step(*c_states[0], *c_states[1])
                t2 = eml_step(*t1, *one_st)
                res = eml_step(*c_states[0], *t2)
            elif tk == _TM_M_SUB:
                # eml(eml(1, eml(eml(1, u), 1)), v)
                t1 = eml_step(*one_st, *c_states[0])
                t2 = eml_step(*t1, *one_st)
                t3 = eml_step(*one_st, *t2)
                res = eml_step(*t3, *c_states[1])
            elif tk == _TM_M_GADG_EML:
                # eml(eml(c, eml(eml(c, u), 1)), v)
                t1 = eml_step(*c_states[0], *c_states[1])
                t2 = eml_step(*t1, *one_st)
                t3 = eml_step(*c_states[0], *t2)
                res = eml_step(*t3, *c_states[2])
            else:
                return None
            v, k, b, a = res
            if np.any(b) or not np.all(np.isfinite(v)):
                dead = True
                return None
            eval_states[idx] = res
            return res
        except Exception:
            dead = True
            return None

    _eval_node(0, {})

    # ---- Step 2: Top-down exact bidirectional analytical subgoal propagation
    sub_vals: list[np.ndarray | None] = [None] * n
    sub_dir = np.zeros(n, dtype=np.int64)
    sub_vals[0] = np.asarray(target_probes, dtype=np.complex128)
    sub_dir[0] = 1

    def _prop(idx: int) -> None:
        nonlocal dead
        g = sub_vals[idx]
        if g is None:
            return
        # Dead-branch pruning on complete nodes whose exact target subgoal is violated
        st = eval_states[idx]
        if st is not None:
            if sub_dir[idx] in (1, 2, 4):
                if not probes_match(st[0], g, tol=1e-4):
                    dead = True
            return

        tk = toks[idx]
        ch = children[idx]
        if tk in (_TM_LET0, _TM_LET1):
            # Forward exact subgoal directly to body child
            sub_vals[ch[1]] = g
            sub_dir[ch[1]] = 1
            _prop(ch[1])
            return

        if tk == _TM_M_EXP:
            # exp(a) = g  =>  a = Log(g) (principal)
            la, ok = _safe_log(g)
            if ok:
                sub_vals[ch[0]] = la
                sub_dir[ch[0]] = 3
                _prop(ch[0])
            return

        if tk == _TM_M_LOG1:
            # Log(u) = g  =>  u = exp(g) (EXACT!)
            eu, ok = _safe_exp(g)
            if ok:
                sub_vals[ch[0]] = eu
                sub_dir[ch[0]] = 4
                _prop(ch[0])
            return

        if tk == _TM_M_GADG:
            # eml(c, eml(eml(c, u), 1)) = Log(u) mod 2pi*i => u = exp(g) (EXACT, independent of c!)
            eu, ok = _safe_exp(g)
            if ok:
                sub_vals[ch[1]] = eu
                sub_dir[ch[1]] = 4
                _prop(ch[1])
            return

        if tk == _TM_M_SUB:
            # u - Log(v) = g  =>  v = exp(u - g) (exact!) and u = g + Log(v) (exact!)
            su, sv = eval_states[ch[0]], eval_states[ch[1]]
            if su is not None and sv is None:
                vv, ok = _safe_exp(su[0] - g)
                if ok:
                    sub_vals[ch[1]] = vv
                    sub_dir[ch[1]] = 2
                    _prop(ch[1])
            elif sv is not None and su is None:
                lv, ok = _safe_log(sv[0])
                if ok:
                    sub_vals[ch[0]] = g + lv
                    sub_dir[ch[0]] = 2
                    _prop(ch[0])
            return

        if tk == _TM_M_GADG_EML:
            # eml(eml(c, eml(eml(c, u), 1)), v) = u - Log(v) = g (global, independent of c!)
            su, sv = eval_states[ch[1]], eval_states[ch[2]]
            if su is not None and sv is None:
                vv, ok = _safe_exp(su[0] - g)
                if ok:
                    sub_vals[ch[2]] = vv
                    sub_dir[ch[2]] = 2
                    _prop(ch[2])
            elif sv is not None and su is None:
                lv, ok = _safe_log(sv[0])
                if ok:
                    sub_vals[ch[1]] = g + lv
                    sub_dir[ch[1]] = 2
                    _prop(ch[1])
            return

        if tk == _TM_E:
            # exp(a) - Log(b) = g
            sa, sb = eval_states[ch[0]], eval_states[ch[1]]
            if sa is not None and sb is None:
                ea, ok1 = _safe_exp(sa[0])
                if ok1:
                    bv, ok2 = _safe_exp(ea - g)
                    if ok2:
                        sub_vals[ch[1]] = bv
                        sub_dir[ch[1]] = 2
                        _prop(ch[1])
            elif sb is not None and sa is None:
                lb, ok1 = _safe_log(sb[0])
                if ok1:
                    av, ok2 = _safe_log(g + lb)
                    if ok2:
                        sub_vals[ch[0]] = av
                        sub_dir[ch[0]] = 3
                        _prop(ch[0])

    _prop(0)

    eval_feat = np.zeros((n, 64), dtype=np.float32)
    eval_ok = np.zeros(n, dtype=bool)
    sub_feat = np.zeros((n, 64), dtype=np.float32)
    sub_ok = np.zeros(n, dtype=bool)
    for i in range(n):
        if eval_states[i] is not None:
            eval_feat[i] = _safe_flat_conj(eval_states[i][0])
            eval_ok[i] = True
        if sub_vals[i] is not None:
            sub_feat[i] = _safe_flat_conj(sub_vals[i])
            sub_ok[i] = True

    return ParsedPartialMacroTree(
        toks, parent, depth, role, scope, path, holes, children,
        eval_feat=eval_feat, eval_ok=eval_ok, sub_feat=sub_feat, sub_ok=sub_ok,
        sub_dir=sub_dir, dead=dead,
    )


def expand_macro_hole(seq: tuple[int, ...], hole_idx: int, new_tok: int) -> tuple[int, ...]:
    ar = _TM_ARITY[new_tok]
    return seq[:hole_idx] + (new_tok,) + (TM_HOLE_ID,) * ar + seq[hole_idx + 1 :]


def allowed_macro_tokens_for_hole(
    parsed: ParsedPartialMacroTree,
    hole_idx: int,
    max_tokens: int = 20,
    allow_y: bool = True,
) -> list[int]:
    budget_extra = max_tokens - len(parsed.toks)
    sc = parsed.scope[hole_idx]
    d = parsed.depth[hole_idx]
    allowed = [_TM_ONE, _TM_X]
    if allow_y:
        allowed.append(_TM_Y)
    if (sc & 1) != 0:
        allowed.append(_TM_REF0)
    if (sc & 2) != 0:
        allowed.append(_TM_REF1)
    if d < 12:
        for op in _TM_OP_IDS:
            if _TM_ARITY[op] <= budget_extra:
                allowed.append(op)
    if (sc & 1) == 0 and d < 5 and 2 <= budget_extra:
        allowed.append(_TM_LET0)
    if (sc & 1) != 0 and (sc & 2) == 0 and d < 5 and 2 <= budget_extra:
        allowed.append(_TM_LET1)
    return allowed


def _tm_subtree_end(seq: Sequence[int], start: int) -> int:
    need = 1
    i = start
    n = len(seq)
    while i < n and need > 0:
        need += _TM_ARITY[int(seq[i])] - 1
        i += 1
    return i


def sample_corrupted_partial_macro_tree(
    full_seq: Sequence[int],
    rng: random.Random,
) -> tuple[tuple[int, ...], dict[int, int]]:
    """Sample a reachable any-order partial macro tree along a random hole-expansion trajectory."""
    nodes: list[tuple[int, int]] = [(TM_HOLE_ID, 0)]
    n_reveal = rng.randint(0, max(0, len(full_seq) - 1))
    for _ in range(n_reveal):
        hpos = [idx for idx, (tk, _) in enumerate(nodes) if tk == TM_HOLE_ID]
        if not hpos:
            break
        pick = rng.choice(hpos)
        _, orig_i = nodes[pick]
        true_tok = int(full_seq[orig_i])
        ar = _TM_ARITY[true_tok]
        if ar == 0:
            nodes[pick] = (true_tok, orig_i)
        else:
            children: list[tuple[int, int]] = []
            cur = orig_i + 1
            for _c in range(ar):
                children.append((TM_HOLE_ID, cur))
                cur = _tm_subtree_end(full_seq, cur)
            nodes[pick : pick + 1] = [(true_tok, orig_i)] + children
    partial = tuple(tk for tk, _ in nodes)
    targets = {i: int(full_seq[orig_i]) for i, (tk, orig_i) in enumerate(nodes) if tk == TM_HOLE_ID}
    return partial, targets


def _build_rel_mat(parent: list[int], T: int) -> list[list[int]]:
    M = len(parent)
    rel = [[0] * T for _ in range(T)]
    children: dict[int, list[int]] = {}
    for i in range(M):
        rel[i][i] = 1
        p = parent[i]
        if p >= 0:
            rel[p][i] = 2
            rel[i][p] = 3
            for prev in children.get(p, ()):
                rel[prev][i] = 4
                rel[i][prev] = 4
            children.setdefault(p, []).append(i)
    return rel


# ------------------------------------------------------------------ Neural Model (`DagMacroFormulaHunter`)


class _ConjProbeMemoryEncoder(nn.Module):
    """Encodes 8 complex target probes (8 conjugate-space features each) into memory tokens."""

    def __init__(self, d_model: int, n_heads: int, n_layers: int = 2, n_probes: int = 8, feat_dim: int = 8):
        super().__init__()
        self.proj = nn.Sequential(
            nn.Linear(feat_dim, d_model),
            nn.GELU(),
            nn.Linear(d_model, d_model),
        )
        self.probe_pos = nn.Embedding(n_probes, d_model)
        layer = nn.TransformerEncoderLayer(
            d_model=d_model, nhead=n_heads, dim_feedforward=d_model * 4,
            dropout=0.0, activation="gelu", batch_first=True, norm_first=True,
        )
        self.enc = nn.TransformerEncoder(layer, num_layers=n_layers, enable_nested_tensor=False)
        self.ln = nn.LayerNorm(d_model)

    def forward(self, feat: torch.Tensor) -> torch.Tensor:
        B, P, _ = feat.shape
        pos = torch.arange(P, device=feat.device).unsqueeze(0).expand(B, P)
        h = self.proj(feat) + self.probe_pos(pos)
        return self.ln(self.enc(h))


class _NodeVecEncoder(nn.Module):
    """Projects per-node 64-dim conjugate probe vectors (subgoal or evaluated value) to d_model."""

    def __init__(self, d_model: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(64, d_model),
            nn.GELU(),
            nn.Linear(d_model, d_model),
        )

    def forward(self, vec: torch.Tensor, ok: torch.Tensor) -> torch.Tensor:
        return self.net(vec) * ok.unsqueeze(-1).to(vec.dtype)


class _HunterCrossBlock(nn.Module):
    """Bidirectional DAG self-attention with 5-way edge bias + target-probe cross-attention."""

    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.05):
        super().__init__()
        self.n_heads = n_heads
        self.head_dim = d_model // n_heads
        self.norm1 = nn.LayerNorm(d_model)
        self.qkv = nn.Linear(d_model, 3 * d_model, bias=False)
        self.proj = nn.Linear(d_model, d_model, bias=False)
        self.rel_bias = nn.Embedding(5, n_heads)

        self.norm_c = nn.LayerNorm(d_model)
        self.cross_attn = nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)

        self.norm2 = nn.LayerNorm(d_model)
        self.ffn = nn.Sequential(
            nn.Linear(d_model, d_model * 4),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_model * 4, d_model),
            nn.Dropout(dropout),
        )

    def forward(
        self,
        x: torch.Tensor,
        mem: torch.Tensor,
        rel_mat: torch.Tensor,
        active_mask: torch.Tensor,
    ) -> torch.Tensor:
        B, T, D = x.shape
        q, k, v = self.qkv(self.norm1(x)).chunk(3, dim=-1)
        q = q.view(B, T, self.n_heads, self.head_dim).transpose(1, 2)
        k = k.view(B, T, self.n_heads, self.head_dim).transpose(1, 2)
        v = v.view(B, T, self.n_heads, self.head_dim).transpose(1, 2)

        if T == 1:
            sa = v.transpose(1, 2).reshape(B, T, D)
        else:
            bias = self.rel_bias(rel_mat).permute(0, 3, 1, 2).to(q.dtype)
            bias = bias.masked_fill((~active_mask)[:, None, None, :], -1e9)
            scores = torch.matmul(q, k.transpose(-2, -1)) * (self.head_dim ** -0.5) + bias
            attn = torch.softmax(scores, dim=-1)
            sa = torch.matmul(attn, v).transpose(1, 2).reshape(B, T, D)
        x = x + self.proj(sa)

        ca, _ = self.cross_attn(self.norm_c(x), mem, mem, need_weights=False)
        x = x + ca
        return x + self.ffn(self.norm2(x))


class DagMacroFormulaHunter(nn.Module):
    """Target-conditioned variable-size any-order hole-expansion model with bidirectional macro subgoals."""

    def __init__(
        self,
        d_model: int = 192,
        n_heads: int = 6,
        n_layers: int = 4,
        dropout: float = 0.05,
        use_exec: bool = True,
    ):
        super().__init__()
        self.d_model = d_model
        self.use_exec = use_exec
        self.probe_enc = _ConjProbeMemoryEncoder(d_model=d_model, n_heads=n_heads, n_layers=2, n_probes=8)
        self.tok_emb = nn.Embedding(TM_VOCAB_SIZE, d_model, padding_idx=TM_PAD_ID)
        self.depth_emb = nn.Embedding(32, d_model)
        self.role_emb = nn.Embedding(4, d_model)
        self.scope_emb = nn.Embedding(4, d_model)
        self.path_emb = nn.Embedding(128, d_model)
        if use_exec:
            self.sub_enc = _NodeVecEncoder(d_model)
            self.eval_enc = _NodeVecEncoder(d_model)
            self.sub_dir_emb = nn.Embedding(5, d_model)
        self.blocks = nn.ModuleList([_HunterCrossBlock(d_model, n_heads, dropout=dropout) for _ in range(n_layers)])
        self.norm = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, TM_OUT_VOCAB)

    def encode_probes(self, probe_feat: torch.Tensor) -> torch.Tensor:
        return self.probe_enc(probe_feat)

    def forward_with_mem(
        self,
        mem: torch.Tensor,
        toks: torch.Tensor,
        depth: torch.Tensor,
        role: torch.Tensor,
        scope: torch.Tensor,
        path: torch.Tensor,
        rel_mat: torch.Tensor,
        active_mask: torch.Tensor,
        sub_f: torch.Tensor | None = None,
        sub_ok: torch.Tensor | None = None,
        sub_dir: torch.Tensor | None = None,
        eval_f: torch.Tensor | None = None,
        eval_ok: torch.Tensor | None = None,
    ) -> torch.Tensor:
        h = (
            self.tok_emb(toks)
            + self.depth_emb(depth.clamp(0, 31))
            + self.role_emb(role.clamp(0, 3))
            + self.scope_emb(scope.clamp(0, 3))
            + self.path_emb(path.clamp(0, 127))
            + mem.mean(dim=1, keepdim=True)
        )
        if self.use_exec and sub_f is not None:
            h = (
                h
                + self.sub_enc(sub_f, sub_ok)
                + self.eval_enc(eval_f, eval_ok)
                + self.sub_dir_emb(sub_dir.clamp(0, 4))
            )
        for blk in self.blocks:
            h = blk(h, mem=mem, rel_mat=rel_mat, active_mask=active_mask)
        return self.head(self.norm(h))


def collate_macro_trees(
    parsed_list: Sequence[ParsedPartialMacroTree],
    device: torch.device,
    use_exec: bool = True,
) -> dict[str, torch.Tensor]:
    B = len(parsed_list)
    T = max(len(p.toks) for p in parsed_list)
    toks = torch.full((B, T), TM_PAD_ID, dtype=torch.long)
    depth = torch.zeros((B, T), dtype=torch.long)
    role = torch.zeros((B, T), dtype=torch.long)
    scope = torch.zeros((B, T), dtype=torch.long)
    path = torch.zeros((B, T), dtype=torch.long)
    rel = torch.zeros((B, T, T), dtype=torch.long)
    active = torch.zeros((B, T), dtype=torch.bool)

    if use_exec:
        sub_f = torch.zeros((B, T, 64), dtype=torch.float32)
        sub_ok = torch.zeros((B, T), dtype=torch.bool)
        sub_dir = torch.zeros((B, T), dtype=torch.long)
        eval_f = torch.zeros((B, T, 64), dtype=torch.float32)
        eval_ok = torch.zeros((B, T), dtype=torch.bool)

    for bi, p in enumerate(parsed_list):
        L = len(p.toks)
        toks[bi, :L] = torch.tensor(p.toks, dtype=torch.long)
        depth[bi, :L] = torch.tensor(p.depth, dtype=torch.long)
        role[bi, :L] = torch.tensor(p.role, dtype=torch.long)
        scope[bi, :L] = torch.tensor(p.scope, dtype=torch.long)
        path[bi, :L] = torch.tensor(p.path, dtype=torch.long)
        rel[bi] = torch.tensor(_build_rel_mat(p.parent, T), dtype=torch.long)
        active[bi, :L] = True
        if use_exec and p.sub_feat is not None:
            sub_f[bi, :L] = torch.from_numpy(p.sub_feat)
            sub_ok[bi, :L] = torch.from_numpy(p.sub_ok)
            sub_dir[bi, :L] = torch.from_numpy(p.sub_dir)
            eval_f[bi, :L] = torch.from_numpy(p.eval_feat)
            eval_ok[bi, :L] = torch.from_numpy(p.eval_ok)

    out = {
        "toks": toks.to(device, non_blocking=True),
        "depth": depth.to(device, non_blocking=True),
        "role": role.to(device, non_blocking=True),
        "scope": scope.to(device, non_blocking=True),
        "path": path.to(device, non_blocking=True),
        "rel": rel.to(device, non_blocking=True),
        "active": active.to(device, non_blocking=True),
    }
    if use_exec:
        out["sub_f"] = sub_f.to(device, non_blocking=True)
        out["sub_ok"] = sub_ok.to(device, non_blocking=True)
        out["sub_dir"] = sub_dir.to(device, non_blocking=True)
        out["eval_f"] = eval_f.to(device, non_blocking=True)
        out["eval_ok"] = eval_ok.to(device, non_blocking=True)
    return out


# ------------------------------------------------------------------ Training & Exact Best-First Hunting


def _allowed_tokens_from_coords(
    seq_len: int,
    depth_val: int,
    scope_val: int,
    max_tokens: int = 28,
    allow_y: bool = True,
) -> list[int]:
    budget_extra = max_tokens - seq_len
    sc = int(scope_val)
    d = int(depth_val)
    allowed = [_TM_ONE, _TM_X]
    if allow_y:
        allowed.append(_TM_Y)
    if (sc & 1) != 0:
        allowed.append(_TM_REF0)
    if (sc & 2) != 0:
        allowed.append(_TM_REF1)
    if d < 12:
        for op in _TM_OP_IDS:
            if _TM_ARITY[op] <= budget_extra:
                allowed.append(op)
    if (sc & 1) == 0 and d < 5 and 2 <= budget_extra:
        allowed.append(_TM_LET0)
    if (sc & 1) != 0 and (sc & 2) == 0 and d < 5 and 2 <= budget_extra:
        allowed.append(_TM_LET1)
    return allowed


def train_dag_formula_hunter(
    model: DagMacroFormulaHunter,
    seqs: Sequence[tuple[int, ...]],
    probe_feats: np.ndarray,
    probe_vals: np.ndarray | None = None,
    steps: int = 800,
    batch_size: int = 64,
    lr: float = 1.5e-3,
    allow_y: bool = True,
    use_y: bool = True,
    device: str | torch.device = "auto",
    seed: int = 42,
) -> dict[str, float]:
    """Train ``DagMacroFormulaHunter`` in strictly FP32 on ROCm / CPU with bidirectional macro subgoals.

    Automatically accelerates partial-tree parsing, bidirectional subgoal propagation,
    and 64-dim conjugate feature collation via Rust `eml-core-rs` (~130x faster CPU prep!).
    """
    dev = resolve_device(device)
    model.to(dev)
    model.train()
    rng = random.Random(seed)
    torch.manual_seed(seed)

    N = len(seqs)
    use_exec = model.use_exec and (probe_vals is not None)
    rs_core = _get_rust_core()
    feats_t = torch.as_tensor(probe_feats, dtype=torch.float32)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max(1, steps))
    loss_fn = nn.CrossEntropyLoss()

    first_loss = 0.0
    last_loss = 0.0
    for st in range(steps):
        idxs = [rng.randrange(N) for _ in range(batch_size)]
        pseqs_b: list[tuple[int, ...]] = []
        tgts_b: list[dict[int, int]] = []
        keep_idxs: list[int] = []
        for idx in idxs:
            pseq, tmap = sample_corrupted_partial_macro_tree(seqs[idx], rng)
            if tmap:
                pseqs_b.append(pseq)
                tgts_b.append(tmap)
                keep_idxs.append(idx)
        if not pseqs_b:
            continue

        pf_b = feats_t[keep_idxs].to(dev, non_blocking=True)

        if rs_core is not None:
            pv_b = probe_vals[keep_idxs] if use_exec else None
            r = rs_core.dag_macro_subgoals_batch(
                pseqs_b, pv_b, HUNTER_PROBES_X, HUNTER_PROBES_Y,
                pad_id=TM_PAD_ID, use_exec=use_exec, use_y=use_y, threads=4,
            )
            depth_np, scope_np = r["depth"], r["scope"]
            bt = {
                "toks": torch.from_numpy(r["toks"]).to(dev, non_blocking=True),
                "depth": torch.from_numpy(depth_np).to(dev, non_blocking=True),
                "role": torch.from_numpy(r["role"]).to(dev, non_blocking=True),
                "scope": torch.from_numpy(scope_np).to(dev, non_blocking=True),
                "path": torch.from_numpy(r["path"]).to(dev, non_blocking=True),
                "rel": torch.from_numpy(r["rel"]).to(dev, non_blocking=True),
                "active": torch.from_numpy(r["active"]).to(dev, non_blocking=True),
            }
            if use_exec:
                bt["sub_f"] = torch.from_numpy(r["sub_f"]).to(dev, non_blocking=True)
                bt["sub_ok"] = torch.from_numpy(r["sub_ok"]).to(dev, non_blocking=True)
                bt["sub_dir"] = torch.from_numpy(r["sub_dir"]).to(dev, non_blocking=True)
                bt["eval_f"] = torch.from_numpy(r["eval_f"]).to(dev, non_blocking=True)
                bt["eval_ok"] = torch.from_numpy(r["eval_ok"]).to(dev, non_blocking=True)

            b_idx_l: list[int] = []
            t_idx_l: list[int] = []
            tgt_l: list[int] = []
            mask_rows: list[list[float]] = []
            for bi, (pseq, tmap) in enumerate(zip(pseqs_b, tgts_b)):
                slen = len(pseq)
                for h_idx, true_tok in tmap.items():
                    allowed = _allowed_tokens_from_coords(
                        slen, depth_np[bi, h_idx], scope_np[bi, h_idx], max_tokens=28, allow_y=allow_y
                    )
                    row_m = [-1e9] * TM_OUT_VOCAB
                    for aid in allowed:
                        row_m[aid] = 0.0
                    row_m[true_tok] = 0.0
                    b_idx_l.append(bi)
                    t_idx_l.append(h_idx)
                    tgt_l.append(true_tok)
                    mask_rows.append(row_m)
        else:
            parsed_b = [
                parse_partial_macro_tree(
                    pseqs_b[bi], probe_vals[keep_idxs[bi]] if use_exec else None,
                    use_exec=use_exec, use_y=use_y,
                )
                for bi in range(len(pseqs_b))
            ]
            bt = collate_macro_trees(parsed_b, dev, use_exec=use_exec)
            b_idx_l = []
            t_idx_l = []
            tgt_l = []
            mask_rows = []
            for bi, (parsed, tmap) in enumerate(zip(parsed_b, tgts_b)):
                for h_idx, true_tok in tmap.items():
                    allowed = allowed_macro_tokens_for_hole(parsed, h_idx, max_tokens=28, allow_y=allow_y)
                    row_m = [-1e9] * TM_OUT_VOCAB
                    for aid in allowed:
                        row_m[aid] = 0.0
                    row_m[true_tok] = 0.0
                    b_idx_l.append(bi)
                    t_idx_l.append(h_idx)
                    tgt_l.append(true_tok)
                    mask_rows.append(row_m)

        b_idx_t = torch.tensor(b_idx_l, dtype=torch.long, device=dev)
        t_idx_t = torch.tensor(t_idx_l, dtype=torch.long, device=dev)
        ht = torch.tensor(tgt_l, dtype=torch.long, device=dev)
        hm = torch.tensor(mask_rows, dtype=torch.float32, device=dev)

        mem = model.encode_probes(pf_b)
        logits = model.forward_with_mem(
            mem, bt["toks"], bt["depth"], bt["role"], bt["scope"], bt["path"], bt["rel"], bt["active"],
            sub_f=bt.get("sub_f"), sub_ok=bt.get("sub_ok"), sub_dir=bt.get("sub_dir"),
            eval_f=bt.get("eval_f"), eval_ok=bt.get("eval_ok"),
        )
        loss = loss_fn(logits[b_idx_t, t_idx_t] + hm, ht)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()

        lv = float(loss.item())
        if st == 0:
            first_loss = lv
        last_loss = lv

    model.eval()
    return {"first_loss": round(first_loss, 4), "final_loss": round(last_loss, 4), "steps": steps}


@dataclass(frozen=True)
class HuntResult:
    solved: bool
    candidates_tried: int
    tree: Node | None
    macro_tokens: tuple[str, ...]
    raw_size: int


@torch.no_grad()
def hunt_formula_bestfirst(
    model: DagMacroFormulaHunter,
    target_probes: np.ndarray,
    budget: int = 150,
    max_dag_tokens: int = 16,
    hole_policy: str = "min_entropy",
    length_norm: float = 1.0,
    top_m_per_hole: int = 4,
    allow_y: bool = True,
    use_y: bool = True,
    prune_dead: bool = True,
    device: str | torch.device = "auto",
) -> HuntResult:
    """Confidence-ordered any-order best-first search with exact bidirectional macro subgoal pruning."""
    dev = resolve_device(device)
    model.to(dev)
    model.eval()
    use_exec = model.use_exec

    pf = torch.as_tensor(probe_conjugate_tensor(target_probes), dtype=torch.float32, device=dev).unsqueeze(0)
    mem_single = model.encode_probes(pf)

    heap: list[tuple[float, float, int, tuple[int, ...]]] = [(0.0, 0.0, 0, (TM_HOLE_ID,))]
    visited: set[tuple[int, ...]] = {(TM_HOLE_ID,)}
    tried = 0
    max_pops = budget * 20
    pops = 0

    while heap and tried < budget and pops < max_pops:
        batch_items: list[tuple[float, float, int, tuple[int, ...]]] = []
        parsed_b: list[ParsedPartialMacroTree] = []
        while heap and len(batch_items) < 16 and tried < budget and pops < max_pops:
            prio, nlp, stp, seq = heapq.heappop(heap)
            pops += 1
            if TM_HOLE_ID not in seq:
                tried += 1
                try:
                    node = decode_tree_macro_ids(seq)
                    vals, ok = eval_target_probes(node, use_y=use_y)
                    if ok and probes_match(vals, target_probes, tol=1e-6):
                        return HuntResult(
                            solved=True,
                            candidates_tried=tried,
                            tree=node,
                            macro_tokens=tuple(TREE_MACRO_VOCAB[i] for i in seq),
                            raw_size=internal_count(node),
                        )
                except Exception:
                    pass
                continue
            parsed = parse_partial_macro_tree(seq, target_probes if use_exec else None, use_exec=use_exec, use_y=use_y)
            if prune_dead and use_exec and parsed.dead:
                continue
            batch_items.append((prio, nlp, stp, seq))
            parsed_b.append(parsed)

        if not batch_items:
            break

        bt = collate_macro_trees(parsed_b, dev, use_exec=use_exec)
        mem_b = mem_single.expand(len(batch_items), -1, -1)
        logits = model.forward_with_mem(
            mem_b, bt["toks"], bt["depth"], bt["role"], bt["scope"], bt["path"], bt["rel"], bt["active"],
            sub_f=bt.get("sub_f"), sub_ok=bt.get("sub_ok"), sub_dir=bt.get("sub_dir"),
            eval_f=bt.get("eval_f"), eval_ok=bt.get("eval_ok"),
        )

        for bi, (_, nlp, stp, seq) in enumerate(batch_items):
            parsed = parsed_b[bi]
            if not parsed.hole_indices:
                continue
            hole_dists: list[tuple[float, int, list[tuple[int, float]]]] = []
            for h_idx in parsed.hole_indices:
                allowed = allowed_macro_tokens_for_hole(parsed, h_idx, max_tokens=max_dag_tokens, allow_y=allow_y)
                row = logits[bi, h_idx]
                vals_t = torch.tensor([float(row[aid].item()) for aid in allowed], dtype=torch.float32)
                logp = torch.log_softmax(vals_t, dim=-1)
                probs = torch.exp(logp)
                ent = float(-(probs * logp).sum().item())
                ranked = sorted(
                    [(allowed[j], float(logp[j].item())) for j in range(len(allowed))],
                    key=lambda x: x[1],
                    reverse=True,
                )
                hole_dists.append((ent, h_idx, ranked))

            if hole_policy == "leftmost":
                _, chosen_h, ranked = hole_dists[0]
            else:
                _, chosen_h, ranked = min(hole_dists, key=lambda x: (x[0], x[1]))

            for tok_id, lp in ranked[:top_m_per_hole]:
                nxt = expand_macro_hole(seq, chosen_h, tok_id)
                if len(nxt) > max_dag_tokens or nxt in visited:
                    continue
                visited.add(nxt)
                new_nlp = nlp - lp
                new_stp = stp + 1
                new_prio = new_nlp / (new_stp ** length_norm)
                heapq.heappush(heap, (new_prio, new_nlp, new_stp, nxt))

    return HuntResult(solved=False, candidates_tried=tried, tree=None, macro_tokens=(), raw_size=0)
