"""Exp 9 corpus: EML trees as four-token strings, and every tree up to ``n``.

**Tokens.** A tree is written in prefix order over ``E`` (the binary ``eml``)
and its leaves (``1 x`` here; ``y`` and the macro leaf ``i`` in the law
corpus).  No brackets are needed: a string is a tree exactly when a counter
(+1 for ``E``, -1 for a leaf, starting at 1) first reaches 0 at its last
token.  ``to_tokens`` / ``from_tokens`` convert; ``from_hex`` reads the
``ff``-prefixed hex that ``laws/rules_*.json`` store.

**Every tree.** ``AllTrees.build(n)`` enumerates *every* tree over ``{1, x}``
with up to ``n`` internal nodes (not one per class, as ``eml.funclib`` does),
with branch-exact values at ``funclib.WIDE_PROBES``.  Each row is flagged

* ``bad``: an ``exp`` argument outside ``[EXP_LO, EXP_HI]``, a ``Log``
  argument below ``ZERO``, or a value non-finite or above ``MAX_ABS`` at some
  probe (the funclib conventions);
* ``amb``: it rests on a ``Log`` argument on the negative real axis whose
  branch the floats cannot settle.

Good, unambiguous rows get a **class** id: rows with equal value keys (the
relative 36-bit grid of ``funclib.keys``) at all eight probes.  A class is
probe-equality, i.e. evidence, not proof: the grade of every identity in this
corpus is stated where it is exported.  A class's ``min_size`` is exact for
this enumeration: it is the smallest tree size over the rows of the class.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from eml.exact_eval import UNK, exp_exact, leaf_k, log_exact
from eml.funclib import EXP_HI, EXP_LO, MAX_ABS, WIDE_PROBES, ZERO, keys
from eml.tree import EML, LEAF_IDS, LEAF_SYMBOLS, Leaf, Node

# model vocabulary: PAD, BOS, then the four (plus two) tree tokens
VOCAB = ("<pad>", "<bos>", "E", "1", "x", "y", "i")
TOK = {t: k for k, t in enumerate(VOCAB)}
TREE_TOKENS = ("E", "1", "x", "y", "i")


# ------------------------------------------------------------------ strings

def to_tokens(t: Node) -> list[str]:
    out, stack = [], [t]
    while stack:
        u = stack.pop()
        if isinstance(u, Leaf):
            out.append(LEAF_SYMBOLS[u.id])
        else:
            out.append("E")
            stack.append(u.right)
            stack.append(u.left)
    return out


def from_tokens(toks) -> Node:
    toks = list(toks)
    pos = 0

    def parse():
        nonlocal pos
        s = toks[pos]
        pos += 1
        if s == "E":
            a = parse()
            return EML(a, parse())
        return Leaf(LEAF_IDS[s])

    import sys
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 4 * len(toks) + 100))
    try:
        t = parse()
    finally:
        sys.setrecursionlimit(old)
    if pos != len(toks):
        raise ValueError("trailing tokens")
    return t


def valid_prefix(toks) -> int:
    """Open slots after ``toks`` (0: a complete tree; -1: invalid)."""
    need = 1
    for s in toks:
        if need <= 0:
            return -1
        need += 1 if s == "E" else -1
    return need


def from_hex(h: str) -> list[str]:
    """``laws/rules_*.json`` hex (``ff`` = E, else the leaf id) -> tokens."""
    out = []
    for k in range(0, len(h), 2):
        b = int(h[k:k + 2], 16)
        out.append("E" if b == 0xFF else LEAF_SYMBOLS[b])
    return out


# ------------------------------------------------------------------ every tree

def count_trees(n: int, leaves: int = 2) -> int:
    """Trees with exactly ``n`` internal nodes: Catalan(n) * leaves^(n+1)."""
    from math import comb
    return comb(2 * n, n) // (n + 1) * leaves ** (n + 1)


@dataclass
class AllTrees:
    vals: np.ndarray      # (N, P) complex
    size: np.ndarray      # (N,) int8 internal nodes
    left: np.ndarray      # (N,) int32 row of the left child; -1 = leaf 1, -2 = leaf x
    right: np.ndarray
    bad: np.ndarray       # (N,) bool
    amb: np.ndarray       # (N,) bool
    cls: np.ndarray       # (N,) int32 class id, -1 for bad or ambiguous rows
    class_key: np.ndarray  # (C, P) int64 value keys of each class
    class_min: np.ndarray  # (C,) int8 smallest tree size in the class
    offsets: list         # first row of each size

    def __len__(self) -> int:
        return len(self.size)

    @classmethod
    def build(cls, max_n: int, probes: np.ndarray = WIDE_PROBES, verbose: bool = False) -> "AllTrees":
        P = len(probes)
        V = [np.vstack([np.ones(P, complex), probes])]
        K = [np.vstack([np.zeros(P, np.int8), leaf_k(probes)])]
        BAD = [np.zeros(2, bool)]
        AMB = [np.zeros(2, bool)]
        L = [np.array([-1, -2], np.int32)]
        R = [np.array([-1, -2], np.int32)]
        offsets = [0, 2]
        for n in range(1, max_n + 1):
            parts = []
            for i in range(n):
                j = n - 1 - i
                A, kA, bA, aA = V[i], K[i], BAD[i], AMB[i]
                B, kB, bB, aB = V[j], K[j], BAD[j], AMB[j]
                okA = ((A.real > EXP_LO) & (A.real < EXP_HI)).all(1) & ~bA
                okB = (np.abs(B) >= ZERO).all(1) & ~bB
                with np.errstate(all="ignore"):
                    eA, realA = exp_exact(np.where(okA[:, None], A, 0), kA)
                    lB, kL, site, _ = log_exact(np.where(okB[:, None], B, 1), kB)
                    v = eA[:, None, :] - lB[None, :, :]
                kv = np.where(realA[:, None, :] & (kL[None, :, :] != UNK),
                              -kL[None, :, :].astype(np.int16), UNK).astype(np.int8)
                v = np.where(kv != UNK, v.real + 1j * np.pi * kv, v)
                bad = ~(okA[:, None] & okB[None, :])
                with np.errstate(all="ignore"):
                    bad |= ~(np.isfinite(v) & (np.abs(v) < MAX_ABS)).all(2)
                amb = aA[:, None] | aB[None, :] | site.any(1)[None, :]
                na, nb = len(A), len(B)
                parts.append((v.reshape(-1, P), kv.reshape(-1, P), bad.reshape(-1), amb.reshape(-1),
                              np.repeat(offsets[i] + np.arange(na), nb).astype(np.int32),
                              np.tile(offsets[j] + np.arange(nb), na).astype(np.int32)))
            v, kv, bad, amb, li, ri = (np.concatenate(x) for x in zip(*parts))
            v = np.where(bad[:, None], np.nan, v)
            V.append(v), K.append(kv), BAD.append(bad), AMB.append(amb), L.append(li), R.append(ri)
            offsets.append(offsets[-1] + len(v))
            if verbose:
                print(f"  {n} internals: {len(v):,} trees ({bad.sum():,} bad, {amb.sum():,} ambiguous)",
                      flush=True)
        vals = np.concatenate(V)
        size = np.concatenate([np.full(len(v), n, np.int8) for n, v in enumerate(V)])
        bad, amb = np.concatenate(BAD), np.concatenate(AMB)
        good = ~bad & ~amb
        clsid = np.full(len(vals), -1, np.int32)
        gk = keys(vals[good])
        ukeys, inv = np.unique(gk, axis=0, return_inverse=True)
        clsid[good] = inv.reshape(-1).astype(np.int32)
        cmin = np.full(len(ukeys), 127, np.int8)
        np.minimum.at(cmin, inv.reshape(-1), size[good])
        return cls(vals, size, np.concatenate(L), np.concatenate(R), bad, amb, clsid, ukeys, cmin,
                   offsets[:-1] + [offsets[-1]])

    # ---------------------------------------------------------------- rows
    def tree(self, i: int) -> Node:
        l = int(self.left[i])
        if l < 0 and i < 2:
            return Leaf(0) if l == -1 else Leaf(LEAF_IDS["x"])
        return EML(self.tree(l), self.tree(int(self.right[i])))

    def tokens(self, i: int) -> list[str]:
        out, stack = [], [int(i)]
        while stack:
            u = stack.pop()
            if u < 2:
                out.append("1" if u == 0 else "x")
            else:
                out.append("E")
                stack.append(int(self.right[u]))
                stack.append(int(self.left[u]))
        return out

    def rows_of_size(self, n: int) -> slice:
        return slice(self.offsets[n], self.offsets[n + 1])

    def n_of_size(self, n: int) -> int:
        return self.offsets[n + 1] - self.offsets[n]

    def members(self, c: int) -> np.ndarray:
        return np.nonzero(self.cls == c)[0]
