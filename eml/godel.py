"""Gödel encoding of EML trees via Catalan-product Cantor pairing.

Two layers:

  1. shape_to_index: the bare tree shape (no leaf labels) maps recursively
     into the naturals via Cantor pairing on subtree shape indices.
        shape_to_index(Leaf)         = 0
        shape_to_index(EML(L, R))    = 1 + pair(s2i(L), s2i(R))

  2. leaf_assignment_int: walk the leaves left-to-right (DFS) and read the
     leaf IDs as base-8 digits, MSB first.

  godel(tree) = pair(leaf_assignment_int, shape_to_index(tree))

This is an injection from EML trees into the naturals. It is deterministic
(no FP, no Python iteration order), depends only on tree structure, and
recovers the original tree via godel_decode.

Sanity values:
  godel(Leaf(0))                       = 0
  godel(Leaf(1))                       = 1
  godel(EML(Leaf(0), Leaf(0)))         = 2
  godel(Leaf(7))                       = 28

All tree walks are iterative (no recursion limit) and memoized by object
identity, so a gadget tree that reuses one subtree object at many positions
(``eml.compact``) is encoded once per distinct object.

Dual encoding: ``dag_godel_encode`` / ``dag_godel_decode`` number the
*structural DAG* of a tree (each distinct subtree once), a bijection between
the naturals and canonical straight-line programs; see ``CanonicalDag``.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isqrt

from eml.tree import EML, Leaf, NUM_LEAVES, Node, fold

_LEAF_BITS = 3                       # NUM_LEAVES == 8 == 2**3
assert NUM_LEAVES == 1 << _LEAF_BITS


# ---- Cantor pairing --------------------------------------------------------

def pair(a: int, b: int) -> int:
    s = a + b
    return s * (s + 1) // 2 + b


def unpair(z: int) -> tuple[int, int]:
    w = (isqrt(8 * z + 1) - 1) // 2
    t = w * (w + 1) // 2
    b = z - t
    a = w - b
    return a, b


# ---- One memoized pass: (shape index, leaf integer, leaf count) ------------

def _encode_parts(tree: Node) -> tuple[int, int, int]:
    """``(shape_to_index, leaf_assignment_int, n_leaves)`` of a pure-EML tree.

    Iterative postorder, memoized by ``id`` so each distinct subtree object is
    visited once.  The leaf integer of ``EML(L, R)`` is
    ``(leaf_int_L << 3 * leaves_R) | leaf_int_R`` (base-8 digits, MSB first).
    """
    memo: dict[int, tuple[int, int, int]] = {}
    stack = [tree]
    while stack:
        n = stack[-1]
        k = id(n)
        if k in memo:
            stack.pop()
            continue
        if isinstance(n, Leaf):
            if not 0 <= n.id < NUM_LEAVES:
                raise ValueError(f"leaf id {n.id} out of range")
            memo[k] = (0, n.id, 1)
            stack.pop()
            continue
        l, r = n.left, n.right
        if id(l) not in memo:
            stack.append(l)
        elif id(r) not in memo:
            stack.append(r)
        else:
            sl, il, nl = memo[id(l)]
            sr, ir, nr = memo[id(r)]
            memo[k] = (1 + pair(sl, sr), (il << (_LEAF_BITS * nr)) | ir, nl + nr)
            stack.pop()
    return memo[id(tree)]


# ---- Shape encoding --------------------------------------------------------

def shape_to_index(node: Node) -> int:
    if isinstance(node, Leaf):
        return 0
    return fold(node, lambda _: 0, lambda a, b: 1 + pair(a, b))


def _shape_preorder(n: int) -> list[bool]:
    """Preorder of the shape with index ``n``: True = internal, False = leaf."""
    out: list[bool] = []
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 0:
            out.append(False)
        else:
            a, b = unpair(m - 1)
            out.append(True)
            stack.append(b)
            stack.append(a)
    return out


def _build_preorder(order: list[bool], leaf_ids) -> Node:
    """Tree from a preorder internal/leaf pattern and leaf ids in DFS order."""
    it = iter(leaf_ids)
    leaves: dict[int, Leaf] = {}
    pending: list[list[Node]] = []
    for internal in order:
        if internal:
            pending.append([])
            continue
        lid = next(it)
        node: Node = leaves.get(lid) or leaves.setdefault(lid, Leaf(lid))
        while pending:
            top = pending[-1]
            top.append(node)
            if len(top) < 2:
                break
            pending.pop()
            node = EML(top[0], top[1])
        else:
            return node
    raise ValueError("malformed preorder")


def _shape_from_index(n: int) -> Node:
    """Reconstruct just the shape; leaves are placeholders (Leaf(0))."""
    order = _shape_preorder(n)
    return _build_preorder(order, (0 for _ in order))


# ---- Leaf assignment -------------------------------------------------------

def _collect_leaves(node: Node) -> list[int]:
    out: list[int] = []
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, Leaf):
            out.append(n.id)
        else:
            stack.append(n.right)
            stack.append(n.left)
    return out


def _leaf_assignment_int(leaf_ids: list[int]) -> int:
    val = 0
    for lid in leaf_ids:
        if not 0 <= lid < NUM_LEAVES:
            raise ValueError(f"leaf id {lid} out of range")
        val = val * NUM_LEAVES + lid
    return val


def _count_leaves(node: Node) -> int:
    if isinstance(node, Leaf):
        return 1
    return fold(node, lambda _: 1, lambda a, b: a + b)


# ---- Public API ------------------------------------------------------------

def godel_encode(tree: Node) -> int:
    """Gödel number of the pure-EML tree (macro leaves are expanded first)."""
    from eml.macros import expand
    shape, leaf_int, _ = _encode_parts(expand(tree))
    return pair(leaf_int, shape)


def godel_decode(n: int) -> Node:
    leaf_int, shape_idx = unpair(n)
    order = _shape_preorder(shape_idx)
    L = len(order) - sum(order)
    if leaf_int >> (_LEAF_BITS * L):
        raise ValueError(
            f"leaf integer {leaf_int} too large for shape with {L} leaves"
        )
    mask = NUM_LEAVES - 1
    digits = ((leaf_int >> (_LEAF_BITS * (L - 1 - j))) & mask for j in range(L))
    return _build_preorder(order, digits)


# ---- Dual encoding: canonical structural DAG --------------------------------

def _dag_offset(d: int) -> int:
    """First code of a DAG with ``d >= 1`` internal nodes:
    ``8 + sum_{m=1..d-1} prod_{k=0..m-1} (8 + k)**2``."""
    off, block = NUM_LEAVES, 1
    for m in range(1, d):
        block *= (NUM_LEAVES + m - 1) ** 2
        off += block
    return off


@dataclass(frozen=True)
class CanonicalDag:
    """Canonical straight-line program of a pure-EML tree.

    Registers ``0..7`` are the leaves.  ``nodes[k] = (left_reg, right_reg)``
    defines register ``8 + k`` with both operands ``< 8 + k``.  Nodes are the
    distinct structural internal subtrees in left-to-right postorder, first
    visit wins; the root is the last node.  ``root`` is the root's register
    (a leaf id when the tree is a single leaf).
    """
    nodes: tuple[tuple[int, int], ...]
    root: int

    @property
    def size(self) -> int:
        return len(self.nodes)

    @staticmethod
    def from_tree(tree: Node) -> "CanonicalDag":
        from eml.macros import expand
        tree = expand(tree)
        if isinstance(tree, Leaf):
            if not 0 <= tree.id < NUM_LEAVES:
                raise ValueError(f"leaf id {tree.id} out of range")
            return CanonicalDag((), tree.id)
        reg: dict[int, int] = {}                  # id(node) -> register
        by_pair: dict[tuple[int, int], int] = {}  # (left_reg, right_reg) -> register
        nodes: list[tuple[int, int]] = []
        stack = [tree]
        while stack:
            n = stack[-1]
            k = id(n)
            if k in reg:
                stack.pop()
                continue
            if isinstance(n, Leaf):
                if not 0 <= n.id < NUM_LEAVES:
                    raise ValueError(f"leaf id {n.id} out of range")
                reg[k] = n.id
                stack.pop()
                continue
            l, r = n.left, n.right
            if id(l) not in reg:
                stack.append(l)
            elif id(r) not in reg:
                stack.append(r)
            else:
                key = (reg[id(l)], reg[id(r)])
                if key not in by_pair:
                    by_pair[key] = NUM_LEAVES + len(nodes)
                    nodes.append(key)
                reg[k] = by_pair[key]
                stack.pop()
        return CanonicalDag(tuple(nodes), reg[id(tree)])

    def to_tree(self) -> Node:
        """The tree, with each register built once (shared subtree objects)."""
        regs: list[Node] = [Leaf(i) for i in range(NUM_LEAVES)]
        for l, r in self.nodes:
            regs.append(EML(regs[l], regs[r]))
        return regs[self.root]

    def encode(self) -> int:
        d = len(self.nodes)
        if d == 0:
            return self.root
        code = 0
        for k, (l, r) in enumerate(self.nodes):
            base = NUM_LEAVES + k
            code = code * base * base + (l * base + r)
        return _dag_offset(d) + code

    @staticmethod
    def decode(n: int) -> "CanonicalDag":
        """Inverse of ``encode``; ``ValueError`` if ``n`` names no canonical DAG."""
        if n < 0:
            raise ValueError(f"DAG Gödel number must be >= 0; got {n}")
        if n < NUM_LEAVES:
            return CanonicalDag((), n)
        d, off, block = 1, NUM_LEAVES, NUM_LEAVES ** 2
        while n >= off + block:
            off += block
            block *= (NUM_LEAVES + d) ** 2
            d += 1
        code = n - off
        nodes: list[tuple[int, int]] = [(0, 0)] * d
        for k in range(d - 1, -1, -1):
            base = NUM_LEAVES + k
            code, p = divmod(code, base * base)
            nodes[k] = divmod(p, base)
        dag = CanonicalDag(tuple(nodes), NUM_LEAVES + d - 1)
        if CanonicalDag.from_tree(dag.to_tree()) != dag:
            raise ValueError(f"{n} unpacks to a non-canonical DAG")
        return dag


def dag_size_of_tree(tree: Node) -> int:
    """Number of distinct structural internal subtrees (macros expanded)."""
    return CanonicalDag.from_tree(tree).size


def dag_godel_encode(tree: Node) -> int:
    return CanonicalDag.from_tree(tree).encode()


def dag_godel_decode(n: int) -> Node:
    return CanonicalDag.decode(n).to_tree()
