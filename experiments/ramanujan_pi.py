"""Ramanujan's 1914 series for 1/pi as a family of finite EML trees.

    1/pi = (2*sqrt 2 / 9801) * sum_{k>=0} (4k)! (1103 + 26390 k) / ((k!)^4 396^(4k))

The infinite sum is a limit, so it has no finite EML tree (``dictionary.limit_needed``
flags it).  Every partial sum is a finite tree, and

    pi_K = 9801 / (2 sqrt 2 * S_K),   S_K = sum_{k<K} term_k,

approaches pi by about eight digits per term.  Two independent translations:

* **structural**: Ramanujan's own shape, with ``(4k)!`` as a product chain (``k!``
  is a prefix of the same chain, so a circuit wires it once), ``396^(4k)`` as
  powers of ``396^4``, and the term built as written.  Every node built here
  carries a semantic label so the tree can be explored at the level of the formula.
* **compiler**: the same formula as a Fungrim-style expression, compiled by
  ``eml.dictionary.Compiler`` (which folds constant factorials into integer circuits).

Both are imported into an ``eml.circuit.Circuit`` and evaluated with Arb ball
arithmetic (python-flint), so every value is a rigorous enclosure.  A ``Log`` whose
argument's ball meets the negative real axis (the Gate 0 hazard) is a cut site; each
must sit inside ``exp(L z)``, where the branch cannot matter.  Grades: the ball
encloses the exact rational partial sum (rigorous, given the structural cut check);
the partial sums converge to pi by Ramanujan's theorem (proved by J. M. and
P. B. Borwein, 1987), which is not formalised here.

Run: ``.venv/bin/python experiments/ramanujan_pi.py [--kmax 6] [--export tree.json]``.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from fractions import Fraction
from math import factorial
from pathlib import Path

import mpmath as mp

from eml import compact as C, dictionary as D, ladder as LD
from eml.circuit import Circuit
from eml.tree import EML, Leaf, Node

HERE = Path(__file__).resolve().parent


# ------------------------------------------------------------------ labelled builder

class Builder:
    """Gadget calls that remember which formula-level object each node is."""

    def __init__(self):
        self.labels: dict[int, tuple[str, str]] = {}   # id(node) -> (label, kind)
        self._keep: list[Node] = []                    # keep ids alive
        self._int: dict[int, Node] = {}
        self._fact: dict[int, Node] = {1: Leaf(0)}
        self._qpow: dict[int, Node] = {}

    def tag(self, t: Node, label: str, kind: str) -> Node:
        if kind in ("term", "Σ", "root") or id(t) not in self.labels:
            self.labels[id(t)] = (label, kind)
        self._keep.append(t)
        return t

    def int(self, k: int) -> Node:
        if k not in self._int:
            t = Leaf(0) if k == 1 else D._int(k)
            self._int[k] = self.tag(t, str(k), "integer")
        return self._int[k]

    def mul(self, a, b, label):
        return self.tag(C.mul_tree(a, b), label, "×")

    def div(self, a, b, label):
        return self.tag(C.div_tree(a, b), label, "÷")

    def add(self, a, b, label):
        return self.tag(C.add_real_tree(a, b), label, "+")

    def fact(self, n: int) -> Node:
        """``n!`` as the chain ``(n-1)! * n``; shared across all terms."""
        if n not in self._fact:
            self._fact[n] = self.mul(self.fact(n - 1), self.int(n), f"{n}!")
        return self._fact[n]

    def q(self) -> Node:
        """``396^4`` as ``(396^2)^2``."""
        if 1 not in self._qpow:
            s = self.mul(self.int(396), self.int(396), "396²")
            self._qpow[1] = self.mul(s, s, "396⁴")
        return self._qpow[1]

    def qpow(self, k: int) -> Node:
        """``396^(4k) = (396^4)^k``."""
        if k == 1:
            return self.q()
        if k not in self._qpow:
            self._qpow[k] = self.mul(self.qpow(k - 1), self.q(), f"396^{4 * k}")
        return self._qpow[k]

    def term(self, k: int) -> Node:
        if k == 0:
            return self.tag(self.int(1103), "term 0 = 1103", "term")
        f4 = self.fact(4 * k)
        lin = self.add(self.int(1103), self.mul(self.int(26390), self.int(k), f"26390·{k}"),
                       f"1103 + 26390·{k}")
        num = self.mul(f4, lin, f"{4 * k}!·(1103+26390·{k})")
        fk = self.fact(k)
        sq = fk if k == 1 else self.mul(fk, fk, f"({k}!)²")
        f4k = fk if k == 1 else self.mul(sq, sq, f"({k}!)⁴")
        den = self.qpow(k) if k == 1 else self.mul(f4k, self.qpow(k), f"({k}!)⁴·396^{4 * k}")
        return self.tag(self.div(num, den, f"term {k}"), f"term {k}", "term")

    def pi(self, K: int) -> Node:
        s = self.term(0)
        for k in range(1, K):
            s = self.add(s, self.term(k), f"S_{k + 1} = Σ_(k<{k + 1})")
        self.tag(s, f"S_{K} = Σ_(k<{K})" if K > 1 else "S_1 = 1103", "Σ")
        two = self.tag(C.two_nine_tree(), "2", "integer")
        r2 = self.tag(LD.sqrt_pos(two), "√2", "√")
        c = self.mul(two, r2, "2√2")
        den = self.mul(c, s, f"2√2·S_{K}")
        return self.tag(self.div(self.int(9801), den, f"π_{K} = 9801 / (2√2·S_{K})"),
                        f"π_{K} = 9801 / (2√2·S_{K})", "root")


# ------------------------------------------------------------------ the formula as math

def fungrim_partial(K: int):
    """Ramanujan's partial sum, written the way the dictionary reads formulas."""
    k = ("sym", "k")
    term = ("Div", ("Mul", ("Factorial", ("Mul", ("num", 4), k)),
                    ("Add", ("num", 1103), ("Mul", ("num", 26390), k))),
            ("Mul", ("Pow", ("Factorial", k), ("num", 4)), ("Pow", ("num", 396), ("Mul", ("num", 4), k))))
    s = ("Sum", term, ("For", k, ("num", 0), ("num", K - 1)))
    return ("Div", ("num", 9801), ("Mul", ("Mul", ("num", 2), ("Sqrt", ("num", 2))), s))


def fungrim_series():
    k = ("sym", "k")
    term = ("Div", ("Mul", ("Factorial", ("Mul", ("num", 4), k)),
                    ("Add", ("num", 1103), ("Mul", ("num", 26390), k))),
            ("Mul", ("Pow", ("Factorial", k), ("num", 4)), ("Pow", ("num", 396), ("Mul", ("num", 4), k))))
    s = ("Sum", term, ("For", k, ("num", 0), ("sym", "Infinity")))
    return ("Equal", ("Div", ("num", 1), ("sym", "Pi")),
            ("Mul", ("Div", ("Mul", ("num", 2), ("Sqrt", ("num", 2))), ("num", 9801)), s))


COMPILER_POLICY = {"add": "real", "sub": "strip", "neg": "global", "log": "template",
                   "sqrt": "half", "trig": "ladder", "atan": "ladder", "pow": "mul"}


def compile_partial(K: int) -> Node:
    # Constant factorials fold into integers far above the dictionary's 10^6 cap.
    # ``_int`` also builds the unary ``5k - 1`` circuit to compare, which is
    # infeasible at 10^10, so large literals use the binary circuit alone.
    # ``_const_int`` folds at the ambient mpmath precision: at the default 15 digits,
    # 396^12 ~ 1.5e31 folds to a wrong integer (seen as a 2e-32 error from K = 3),
    # so fold with enough digits for every literal.
    old = D.MAX_INT, D._int, D.MAX_TERMS
    D.MAX_INT, D.MAX_TERMS = 10 ** 4000, max(K, D.MAX_TERMS)
    D._int = lambda k: old[1](k) if abs(k) < 10 ** 4 else D._binary(k)   # k > 0 here
    digits = 100 + int(4 * K * (math.log10(4 * K) + 3))    # > log10 of every folded literal
    try:
        with mp.workdps(digits):
            return D.Compiler({}, COMPILER_POLICY)(fungrim_partial(K))
    finally:
        D.MAX_INT, D._int, D.MAX_TERMS = old


# ------------------------------------------------------------------ checks

def exact_partial(K: int) -> Fraction:
    return sum(Fraction(factorial(4 * k) * (1103 + 26390 * k), factorial(k) ** 4 * 396 ** (4 * k))
               for k in range(K))


def digits(err) -> float:
    return float("inf") if err == 0 else float(-mp.log10(abs(err)))


def check(c: Circuit, root: int, K: int, prec: int) -> dict:
    """Rigorous ball evaluation (Arb) of one partial-sum circuit."""
    from flint import arb, ctx
    t0 = time.perf_counter()
    vals, sites = c.evaluate_ball(prec)
    seconds = time.perf_counter() - t0
    flipped, _ = c.evaluate_ball(prec, flip=True)
    reach = c.reachable(root)
    sites = [s for s in sites if s in reach]
    v = vals[root]
    old, ctx.prec = ctx.prec, prec
    try:
        S = exact_partial(K)
        want = arb(9801) / (2 * arb(2).sqrt() * (arb(S.numerator) / arb(S.denominator)))
        err = (v.real - arb.pi()).abs_upper()          # rigorous upper bound on |pi_K - pi|
        return {"tree_internals": c.sizes()[root], "dag_gates": c.gates(root),
                "depth": int(c.depths()[root]), "cut_sites": len(sites),
                "cut_sites_in_exp_L": c.cut_sites_safe(root, sites),
                "branch_flip_overlaps": bool(flipped[root].overlaps(v)),
                "encloses_exact_partial": bool(v.real.overlaps(want) and v.imag.contains(0)),
                "enclosure_radius": float(v.rad()),
                "value": v.real.str(8 * K + 12, radius=False),
                "digits_of_pi": round(float(-(err.log() / arb(10).log()).upper()), 2),
                "ball_eval_ms": round(seconds * 1e3, 2)}
    finally:
        ctx.prec = old


# ------------------------------------------------------------------ export for the explorer

GALLERY = {"e": C.e_tree, "−1": C.neg_one_tree, "2": C.two_nine_tree,
           "−πi": C.neg_pi_i_tree, "i": C.i_compact_tree, "π": C.pi_compact_tree}


def export(path: Path, kmax: int, dps: int) -> int:
    """One shared circuit holding pi_1..pi_kmax (structural) and a gallery of
    certified constants, with values, sizes and formula-level labels."""
    from eml.exact_eval import evaluate as exact
    b, c, memo = Builder(), Circuit(), {}
    for K in range(1, kmax + 1):
        c.outputs[f"π_{K}"] = c.from_tree(b.pi(K), memo)
    gallery = {}
    for name, f in GALLERY.items():
        gallery[name] = c.from_tree(f(), memo)
        c.labels.setdefault(gallery[name], (name, "constant"))
    for pid, lab in b.labels.items():
        if pid in memo:
            c.labels.setdefault(memo[pid], lab)
    # The gallery passes through exact negative reals (L(-1) = -pi i), where the
    # principal float branch is wrong: take those values from the Gate 0 evaluator.
    exact_ids = c.reachable(*gallery.values())
    with mp.workdps(dps):
        known = {i: exact(c.to_tree(i)) for i in exact_ids}
    vals, sites = c.evaluate_ball(int(dps * 3.33) + 20, known=known)
    size, depth = c.sizes(), c.depths()

    def fmt(z):
        """22 digits per part; a part below 1e-35 of |z| is noise at 40 digits and shown as 0."""
        tiny = abs(z) * 1e-35
        part = lambda x: "0" if abs(x) < tiny else x.str(22, radius=False)    # noqa: E731
        return [part(z.real), part(z.imag)]

    out = {"left": list(c.left), "right": list(c.right),
           "value": [fmt(v) for v in vals], "size": size, "depth": depth.tolist(),
           "label": {str(i): list(lab) for i, lab in c.labels.items()},
           "roots": c.outputs, "gallery": gallery, "cut": sites}
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    return len(c)


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kmax", type=int, default=6)
    ap.add_argument("--export", type=Path)
    ap.add_argument("--export-kmax", type=int, default=6)
    ap.add_argument("--out", type=Path, default=HERE / "ramanujan_pi_summary.json")
    args = ap.parse_args()
    dps = 8 * args.kmax + 60
    prec = int(dps * 3.33) + 20
    t0 = time.time()
    lm = sorted(D.limit_needed(fungrim_series()))
    print("Ramanujan 1914: 1/pi = (2 sqrt2/9801) sum (4k)!(1103+26390k)/((k!)^4 396^(4k))")
    print(f"infinite series: dictionary.limit_needed -> {lm} (no finite tree; partial sums are)\n")
    print(f"{'K':>2} {'way':>10} {'tree':>9} {'gates':>7} {'depth':>6} {'cut':>4} {'safe':>5} "
          f"{'digits of pi':>13} {'ball radius':>12} {'ball ms':>8}")
    rows, b = [], Builder()
    for K in range(1, args.kmax + 1):
        for way, tree in (("structural", b.pi(K)), ("compiler", compile_partial(K))):
            c = Circuit()
            r = {"K": K, "way": way, **check(c, c.from_tree(tree), K, prec)}
            rows.append(r)
            print(f"{K:>2} {way:>10} {r['tree_internals']:>9,} {r['dag_gates']:>7,} {r['depth']:>6} "
                  f"{r['cut_sites']:>4} {'yes' if r['cut_sites_in_exp_L'] else 'NO':>5} "
                  f"{r['digits_of_pi']:>13.2f} {r['enclosure_radius']:>12.1e} {r['ball_eval_ms']:>8.1f}")
    for r in rows:
        assert r["cut_sites_in_exp_L"] and r["branch_flip_overlaps"], r
        assert r["encloses_exact_partial"] and r["enclosure_radius"] < 1e-40, r
    summary = {
        "formula": "1/pi = (2 sqrt2 / 9801) sum_k (4k)! (1103 + 26390 k) / ((k!)^4 396^(4k))",
        "infinite_series_limit_heads": lm,
        "dps": dps,
        "prec_bits": prec,
        "grades": {
            "tree == exact partial sum": "rigorous Arb ball enclosure (python-flint) containing the "
                                         "exact rational partial sum; every Log argument whose ball "
                                         "meets the negative real axis sits inside exp(L z), so the "
                                         "branch cannot matter (structural check; the flipped-branch "
                                         "ball overlaps too)",
            "digits_of_pi": "certified lower bound from the ball: -log10 of an upper bound on |pi_K - pi|",
            "partial sums -> pi": "Ramanujan's theorem (Borwein & Borwein 1987); not formalised here",
            "Lean": "not attempted",
        },
        "compiler_note": "dictionary._const_int folds at ambient mpmath precision; with MAX_INT "
                         "raised past 2^53 it must run with more digits than the largest literal or folds wrong",
        "pi_compact_tree_internals": 48,
        "rows": rows,
        "seconds": round(time.time() - t0, 1),
    }
    args.out.write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    print(f"\nall {len(rows)} trees: every cut site inside exp(L z), flipped branch overlaps, "
          f"ball encloses the exact partial sum (radius < 1e-40)")
    print("for comparison, pi itself is a 48-internal tree (pi_compact_tree, Lean pi_forty_eight)")
    if args.export:
        n = export(args.export, args.export_kmax, 40)
        print(f"explorer export: {n:,} circuit nodes -> {args.export}")
    print(f"{time.time() - t0:.1f}s -> {args.out}")


if __name__ == "__main__":
    main()
