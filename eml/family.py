"""Families: EML trees generated from an index, n -> T_n.

A single EML tree is a finite composition, so it computes an elementary
function; a finite sum is just a bigger tree.  What a tree cannot do is
range over *all* n.  A **family** is a program that, given n, outputs a
tree; statements "for every n, T_n = 0" are then Pi_1 statements about
EML trees (the arithmetization of Gödel), and some famous conjectures can
be written this way (``eml.rh``).

Division of labour (so that the trees, not the generator, do the analysis):

* the generator only does **index arithmetic**: loops over ranges and
  integers built from the indices (``2*j*n``);
* everything real or complex -- sums of terms, exp, Log, roots of unity,
  pi -- is inside the tree, built from certified gadgets (``eml.compact``,
  Lean specs in ``Compact.lean``).

Expressions are tuples evaluated two ways: ``value`` (mpmath semantics,
principal branches) and ``tree`` (the EML tree, with shared subtrees for
the integers).  ``eml_value`` evaluates a tree directly (DAG-memoised) so
the two can be compared: the tree must compute what the expression says.

Expression heads: index variables ("n",), ("k",), ("j",), ("d",); ("x",);
("c", int); ("ix", f) an integer computed from the indices by ``f(env)``
(generator-level arithmetic); ("add", a, b), ("sub", a, b), ("mul", a, b),
("div", a, b), ("exp", a), ("log", a), ("sqrt", a), ("plus1", a);
("expi", q) = exp(-2 pi i q); ("sum", var, lo, hi, body) and
("prod", var, lo, hi, body) (``lo``/``hi`` are index expressions).
"""
from __future__ import annotations

from functools import lru_cache

import mpmath as mp

from eml import compact
from eml.tree import EML, Leaf, Node

ONE = Leaf(0)


# ------------------------------------------------------------------ integers

@lru_cache(maxsize=None)
def e_minus(k: int) -> Node:
    """``e - k`` as a chain sharing every shorter chain (Lean ``eMinusTree``)."""
    if k == 0:
        return compact.e_tree()
    if k == 1:
        return EML(ONE, compact.e_tree())
    return compact.dec_tree(e_minus(k - 1))


@lru_cache(maxsize=None)
def nat(k: int) -> Node:
    """The integer ``k >= 1`` (Lean ``natTree``); 0 is ``e - Log(exp e)``."""
    if k == 0:
        return EML(ONE, EML(compact.e_tree(), ONE))
    if k < 0:
        return compact.neg_nat_tree(-k)
    return EML(ONE, EML(e_minus(k), ONE))


@lru_cache(maxsize=None)
def neg_pi_i() -> Node:
    return compact.neg_pi_i_tree()


# ------------------------------------------------------------------ expressions

def _index(e, env) -> int:
    v = value(e, env)
    if mp.im(v) != 0 or mp.re(v) != int(mp.re(v)):
        raise ValueError(f"index expression is not an integer: {e}")
    return int(mp.re(v))


def value(e, env):
    """mpmath value of an expression (principal branches)."""
    h = e[0]
    if h in ("n", "k", "j", "d", "x"):
        return env[h]
    if h == "c":
        return mp.mpf(e[1])
    if h == "ix":
        return mp.mpf(e[1]({k: int(v) for k, v in env.items() if k != "x"}))
    if h in ("sum", "prod"):
        var, lo, hi, body = e[1:]
        acc = mp.mpf(0) if h == "sum" else mp.mpf(1)
        for t in range(_index(lo, env), _index(hi, env) + 1):
            v = value(body, {**env, var: mp.mpf(t)})
            acc = acc + v if h == "sum" else acc * v
        return acc
    a = [value(x, env) for x in e[1:]]
    return {"add": lambda: a[0] + a[1], "sub": lambda: a[0] - a[1], "mul": lambda: a[0] * a[1],
            "div": lambda: a[0] / a[1], "pow": lambda: a[0] ** a[1],
            "exp": lambda: mp.exp(a[0]), "plus1": lambda: a[0] + 1,
            "log": lambda: mp.log(a[0]), "sqrt": lambda: mp.sqrt(a[0]),
            "expi": lambda: mp.exp(mp.mpc(0, -2) * mp.pi * a[0])}[h]()


def tree(e, env) -> Node:
    """EML tree of an expression at the given index values (``x`` stays a
    variable leaf).  Built from certified gadgets; sums and products fold
    left with the global addition / multiplication gadgets."""
    h = e[0]
    if h in ("n", "k", "j", "d"):
        return nat(int(env[h]))
    if h == "x":
        return Leaf(1)
    if h == "c":
        return nat(int(e[1]))
    if h == "ix":
        return nat(int(e[1]({k: int(v) for k, v in env.items() if k != "x"})))
    if h in ("sum", "prod"):
        var, lo, hi, body = e[1:]
        terms = [tree(body, {**env, var: t}) for t in range(_index(lo, env), _index(hi, env) + 1)]
        if not terms:
            return nat(0) if h == "sum" else ONE
        out = terms[0]
        for t in terms[1:]:
            out = compact.add_global_tree(out, t) if h == "sum" else compact.mul_tree(out, t)
        return out
    a = [tree(x, env) for x in e[1:]]
    if h == "add":
        return compact.add_global_tree(a[0], a[1])
    if h == "sub":
        return compact.subtract_tree(a[0], a[1])           # a - b, a != 0, b real
    if h == "mul":
        return compact.mul_tree(a[0], a[1])
    if h == "div":
        return compact.div_tree(a[0], a[1])
    if h == "pow":
        return EML(compact.mul_tree(a[1], compact.ln_tree(a[0])), ONE)
    if h == "exp":
        return EML(a[0], ONE)
    if h == "log":
        return compact.ln_tree(a[0])
    if h == "sqrt":
        return compact.sqrt_tree(a[0])
    if h == "plus1":
        return compact.plus_one_tree(a[0])
    if h == "expi":
        # exp(-2 pi i q) = exp((-pi i) * (2 q)); Lean: .eml (mulTree negPiITree
        # (mulTree (natTree 2) q)) .one
        return EML(compact.mul_tree(neg_pi_i(), compact.mul_tree(nat(2), a[0])), ONE)
    raise KeyError(h)


# ------------------------------------------------------------------ evaluation

def eml_value(t: Node, x=None, dps: int = 40):
    """Value of a (DAG-shared) EML tree at 1e-``dps`` working precision.

    Principal ``Log``.  The one subtree whose value sits exactly on a cut
    -- the certified ``-pi*i = L(-1)`` -- is seeded with its proved value
    (``negPiITree_eval``), as Gate 0 requires.
    """
    with mp.workdps(dps):
        memo = {id(neg_pi_i()): -mp.pi * 1j}
        stack = [(t, False)]
        while stack:
            u, ready = stack.pop()
            if id(u) in memo:
                continue
            if isinstance(u, Leaf):
                memo[id(u)] = mp.mpf(1) if u.id == 0 else (mp.mpc(0, 1) if u.id == 8 else mp.mpc(x))
            elif ready:
                a, b = memo[id(u.left)], memo[id(u.right)]
                if b == 0:
                    raise ZeroDivisionError("Log 0")
                memo[id(u)] = mp.exp(a) - mp.log(b)
            else:
                stack += [(u, True), (u.right, False), (u.left, False)]
        return memo[id(t)]


def sizes(t: Node) -> dict:
    """Formula size (internal nodes) and DAG size, linear in the DAG."""
    from eml import vocab
    term = vocab.from_tree(t)
    return {"internals": vocab.size(term), "dag": vocab.dag_size(term)}
