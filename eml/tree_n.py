"""Finite-arity EML trees. Variables use zero-based indices in the shared wire format."""
from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from operator import index
from pathlib import Path
import sys

from eml import compact as C
from eml.tree import EML, Leaf


@dataclass(frozen=True, slots=True)
class OneN:
    pass


@dataclass(frozen=True, slots=True)
class MacroIN:
    pass


@dataclass(frozen=True, slots=True)
class VarN:
    index: int

    def __post_init__(self):
        i = index(self.index)
        if not 0 <= i <= 0xffffffff:
            raise ValueError("variable index must fit u32")
        object.__setattr__(self, "index", i)


@dataclass(frozen=True, slots=True)
class EmlN:
    left: TreeN
    right: TreeN


TreeN = OneN | MacroIN | VarN | EmlN
ONE_N = OneN()
I_N = MacroIN()


def serialize_tree_n(tree: TreeN) -> bytes:
    out = bytearray()
    stack = [tree]
    while stack:
        node = stack.pop()
        if isinstance(node, EmlN):
            out.append(255)
            stack.extend((node.right, node.left))
        elif isinstance(node, VarN):
            i = node.index
            if i < 3:
                out.append(i+1)
                continue
            out.append(254)
            while i >= 128:
                out.append(128 | (i & 127))
                i >>= 7
            out.append(i)
        elif isinstance(node, OneN):
            out.append(0)
        elif isinstance(node, MacroIN):
            out.append(8)
        else:
            raise TypeError("expected a TreeN node")
    return bytes(out)


def deserialize_tree_n(data: bytes) -> TreeN:
    tokens = iter(data)
    frames = []
    for tag in tokens:
        if tag == 255:
            frames.append(None)
            continue
        if tag == 254:
            v = 0
            for shift in range(0, 64, 7):
                b = next(tokens, None)
                if b is None:
                    raise ValueError("truncated variable index")
                v |= (b & 127) << shift
                if b < 128:
                    break
            else:
                raise ValueError("variable index overflow")
            node = VarN(v)
        elif tag in (1, 2, 3):
            node = VarN(tag-1)
        elif tag == 0:
            node = ONE_N
        elif tag == 8:
            node = I_N
        else:
            raise ValueError("invalid prefix token")
        while frames and frames[-1] is not None:
            node = EmlN(frames.pop(), node)
        if not frames:
            if next(tokens, None) is not None:
                raise ValueError("trailing tree bytes")
            return node
        frames[-1] = node
    raise ValueError("incomplete prefix tree")


def _map(tree, branch, build, leaf):
    memo = {}
    stack = [(tree, False)]
    while stack:
        t, ready = stack.pop()
        if id(t) in memo:
            continue
        if not isinstance(t, branch):
            memo[id(t)] = leaf(t)
        elif ready:
            memo[id(t)] = build(memo[id(t.left)], memo[id(t.right)])
        else:
            stack.extend(((t, True), (t.right, False), (t.left, False)))
    return memo[id(tree)]


def _legacy_leaf(t):
    if t.id == 0:
        return ONE_N
    if t.id == 8:
        return I_N
    if 1 <= t.id <= 3:
        return VarN(t.id-1)
    raise ValueError("structural marker in EML expression")


def from_tree3(t):
    return _map(t, EML, EmlN, _legacy_leaf)


def to_tree3(t):
    def leaf(v):
        if isinstance(v, VarN):
            if v.index > 2:
                raise ValueError("variable outside legacy arity")
            return Leaf(v.index+1)
        if isinstance(v, (OneN, MacroIN)):
            return Leaf(0 if isinstance(v, OneN) else 8)
        raise TypeError("expected TreeN")
    return _map(t, EmlN, EML, leaf)


@cache
def _template(builder, arity):
    return builder(*(Leaf(i+1) for i in range(arity)))


def compact_n(builder, *args):
    """Instantiate a legacy compact gadget template with arbitrary TreeN arguments."""
    return _map(_template(builder, len(args)), EML, EmlN,
                lambda t: args[t.id-1] if t.id in (1, 2, 3) else _legacy_leaf(t))


def add_n(a, b):
    return compact_n(C.add_tree, a, b)


def sub_n(a, b):
    return compact_n(C.subtract_tree, a, b)


def mul_n(a, b):
    return compact_n(C.mul_tree, a, b)


def div_n(a, b):
    return compact_n(C.div_tree, a, b)


def neg_n(a):
    return compact_n(C.neg_global_tree, a)


def inv_n(a):
    return compact_n(C.reciprocal_tree, a)


def exp_n(a):
    return EmlN(a,  ONE_N)


def log_n(a):
    return compact_n(C.ln_tree, a)


def sqr_n(a):
    return mul_n(a, a)


def sqrt_n(a):
    return compact_n(C.sqrt_tree, a)




@cache
def _native():
    path = str(Path(__file__).resolve().parents[1] / "eml-core-rs")
    if path not in sys.path:
        sys.path.insert(0, path)
    import eml_core_rs
    return eml_core_rs


def _forest(trees):
    if isinstance(trees, (OneN, MacroIN, VarN, EmlN, bytes)):
        trees = (trees,)
    return [t if isinstance(t,bytes) else serialize_tree_n(t) for t in trees]


def eval_dagn_batch(trees, values, *, backend="auto"):
    return _native().eval_dagn_batch(_forest(trees), values, backend=backend)


def rollout_dagn(trees, initial_states, params=None, *, n_steps, record_stride=1, backend="auto"):
    return _native().rollout_dagn(_forest(trees), initial_states, params, n_steps=n_steps,
                                  record_stride=record_stride, backend=backend)


def dagn_godel_encode(trees, num_vars=None):
    return _native().dagn_godel_encode(_forest(trees), num_vars)


def dagn_godel_decode(code):
    """Rebuild the ordered roots with shared Python node objects."""
    arity, gates, outputs = _native().dagn_registers(code)
    regs = {0: ONE_N}
    def read(r):
        if r not in regs:
            regs[r] = VarN(r-1)
        return regs[r]
    for i,(l,r) in enumerate(gates, arity+1):
        regs[i] = EmlN(read(l), read(r))
    return [read(r) for r in outputs]


def analyze_commonalities_n(models, *, top_k=25):
    return _native().analyze_commonalities_n((_forest(model) for model in models), top_k=top_k)
