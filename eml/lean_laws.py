"""Which identities are Lean-proved, and on which region.

A law is **Lean-proved** here only if a theorem in the law modules
``lean/EML/{Laws,LawsI,Laws7}/Part*.lean`` (built by ``lake build``,
kernel-checked, no ``sorry``) states exactly its two trees.  The binding is
by the statement's trees, never by theorem name: the ``{1,x,y}`` rulebooks
reuse names (``law_k``) across runs, and only one ``EML.Laws`` module is in
the tree.

Each theorem reads ``∀ env, g₀ → … → lhs.Defined env → rhs.Defined env →
lhs.eval env = rhs.eval env``: the sides agree wherever both are defined and
the guards ``gₖ`` hold.  The guards are per variable (``env 0`` = x,
``env 1`` = y, ``env 2`` = z), so the proved region is a product of
per-variable regions.  ``regions`` maps a variable index to its conditions:

* ``real``    -- ``(env N).im = 0``
* ``rhalf``   -- ``0 < (env N).re``
* ``lhalf``   -- ``(env N).re < 0``
* ``strip``   -- ``-π < (env N).im`` and ``(env N).im < π`` (both present)
* ``offpos``  -- ``(env N).re < 0 ∨ (env N).im ≠ 0`` (off the positive axis, 0 excluded)
* ``offneg``  -- ``0 < (env N).re ∨ (env N).im ≠ 0``
* ``reNZ``    -- ``(env N).re ≠ 0``;  ``imNZ`` -- ``(env N).im ≠ 0``;  ``re0`` -- ``(env N).re = 0``

plus one joint condition, the certifier's multi-variable real-line guard
``((0 < (env 0).re ∧ 0 < (env 1).re) ∨ ((env 0).re < 0 ∧ (env 1).re < 0))``
(all of the listed variables of one sign): ``joint`` holds those groups.

Exp-lifted theorems (``exp (lhs.eval env) = exp (rhs.eval env)``, no
guards) say nothing about ``lhs = rhs``: they are indexed separately
(``kind == "exp"``, ``lifted_index``) and never used as rewrite rules.

The parser is strict and only ever declines (binds nothing):

* line and (nested) block comments are removed first, so a commented-out
  declaration is not read;
* the binders must be exactly ``(env : Env)``, guards ``(gₖ : …)`` each of
  a shape listed above (any other guard, e.g. ``False``, binds nothing), then
  ``(hl : L.Defined env)`` and ``(hr : R.Defined env)`` where ``L`` / ``R``
  are, as text, the two sides of the conclusion;
* each side must be a whole term of the Tree grammar (``Tree.one``,
  ``Tree.var n``, ``Tree.eml a b``, ``EML.Compact.iCompactTree``,
  parentheses): any other identifier (``erase …``) or leftover text binds
  nothing;
* the proof has no ``sorry`` / ``admit``.

That the parsed declarations are the compiled ones is checked against Lean
itself: ``cross_check`` runs ``lean/scripts/ListLaws.lean`` (``lake env
lean``), which prints every ``EML.Laws`` theorem's statement as Lean
elaborated it, and compares names, trees and guard counts with this index.
"""
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType
from typing import Mapping

from eml.canonical import serialize
from eml.tree import EML, Leaf, Node, one

ROOT = Path(__file__).resolve().parent.parent / "lean" / "EML"
LEAN_PROJECT = ROOT.parent
MODULES = ("Laws", "LawsI", "Laws7")

_HYPS = {
    r"\(env (\d)\)\.im = 0": "real",
    r"0 < \(env (\d)\)\.re": "rhalf",
    r"\(env (\d)\)\.re < 0": "lhalf",
    r"-Real\.pi < \(env (\d)\)\.im": "im>-pi",
    r"\(env (\d)\)\.im < Real\.pi": "im<pi",
    r"\(\(env (\d)\)\.re < 0 ∨ \(env \1\)\.im ≠ 0\)": "offpos",
    r"\(0 < \(env (\d)\)\.re ∨ \(env \1\)\.im ≠ 0\)": "offneg",
    r"\(env (\d)\)\.re ≠ 0": "reNZ",
    r"\(env (\d)\)\.im ≠ 0": "imNZ",
    r"\(env (\d)\)\.re = 0": "re0",
}
_JOINT = re.compile(r"\(\((0 < \(env \d\)\.re(?: ∧ 0 < \(env \d\)\.re)+)\) ∨ "
                    r"\((\(env \d\)\.re < 0(?: ∧ \(env \d\)\.re < 0)+)\)\)")


@dataclass(frozen=True, eq=False)
class LeanLaw:
    """One kernel-checked theorem, as parsed (read-only).  ``lhs`` / ``rhs``
    are the parsed trees; ``kind`` is ``"eq"`` (``lhs = rhs`` under the
    guards) or ``"exp"`` (``exp lhs = exp rhs``, no guards)."""
    theorem: str
    file: str
    regions: Mapping              # var index -> frozenset of conditions (read-only)
    hyps: tuple                   # the guard hypotheses, verbatim
    lhs: Node
    rhs: Node
    kind: str = "eq"
    joint: tuple = ()             # variable groups that must share one real sign

    def states(self, lhs: Node, rhs: Node) -> bool:
        """Does this theorem state exactly ``lhs = rhs`` (either orientation),
        compared on the parsed trees?"""
        a, b = serialize(lhs), serialize(rhs)
        mine = serialize(self.lhs), serialize(self.rhs)
        return (a, b) in (mine, mine[::-1])


# ---------------------------------------------------------------- lexing

def strip_comments(src: str) -> str:
    """``src`` without ``--`` line comments and (nested) ``/- … -/`` block
    comments (doc comments included); string literals are kept as they are."""
    out, i, n, depth = [], 0, len(src), 0
    while i < n:
        if depth:
            if src.startswith("/-", i):
                depth, i = depth + 1, i + 2
            elif src.startswith("-/", i):
                depth, i = depth - 1, i + 2
            else:
                if src[i] == "\n":
                    out.append("\n")          # keep line structure
                i += 1
            continue
        if src.startswith("/-", i):
            depth, i = 1, i + 2
        elif src.startswith("--", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
        elif src[i] == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1])
            i = j + 1
        else:
            out.append(src[i])
            i += 1
    if depth:
        raise ValueError("unterminated block comment")
    return "".join(out)


_TOKEN = re.compile(r"\s*(\(|\)|[^\s()]+)")


def _tokens(s: str) -> list:
    """Every token of ``s`` (parentheses and maximal non-space words); the
    whole string is consumed, so nothing can be skipped silently."""
    out, k = [], 0
    s = s.rstrip()
    while k < len(s):
        m = _TOKEN.match(s, k)
        if m is None:
            raise ValueError(s[k:])
        out.append(m.group(1))
        k = m.end()
    return out


def _parse(tok: list, k: int):
    t = tok[k]
    if t == "(":
        node, k = _parse(tok, k + 1)
        if tok[k] != ")":
            raise ValueError(tok[k])
        return node, k + 1
    if t == "Tree.eml":
        a, k = _parse(tok, k + 1)
        b, k = _parse(tok, k)
        return EML(a, b), k
    if t == "Tree.one":
        return one(), k + 1
    if t == "Tree.var":
        n = tok[k + 1]
        if n not in ("0", "1", "2"):
            raise ValueError(n)
        return Leaf(int(n) + 1), k + 2
    if t == "EML.Compact.iCompactTree":
        return Leaf(8), k + 1
    raise ValueError(t)               # any other identifier: not a Tree term


def _tree(s: str) -> Node:
    """The Tree term ``s`` exactly: every token consumed by the grammar."""
    tok = _tokens(s)
    node, k = _parse(tok, 0)
    if k != len(tok):
        raise ValueError(f"leftover {tok[k:]}")
    return node


def _regions(hyps) -> tuple | None:
    """``(regions, joint)`` from the guard hypotheses, or None if any guard
    has a shape this module does not read."""
    out: dict = {}
    joint = []
    for h in hyps:
        m = _JOINT.fullmatch(h)
        if m:
            pos = [int(v) for v in re.findall(r"env (\d)", m.group(1))]
            neg = [int(v) for v in re.findall(r"env (\d)", m.group(2))]
            if pos != neg or len(set(pos)) != len(pos):
                return None
            joint.append(tuple(pos))
            continue
        for pat, cond in _HYPS.items():
            m = re.fullmatch(pat, h)
            if m:
                out.setdefault(int(m.group(1)), set()).add(cond)
                break
        else:
            return None
    res = {}
    for v, cs in out.items():
        if v > 2 or ("im>-pi" in cs) != ("im<pi" in cs):
            return None
        if "im>-pi" in cs:
            cs = (cs - {"im>-pi", "im<pi"}) | {"strip"}
        res[v] = frozenset(cs)
    for g in joint:                   # the joint guard is stated on real variables
        if any("real" not in res.get(v, ()) for v in g):
            return None
    return MappingProxyType(res), tuple(joint)


_HEAD = re.compile(r"^(\S+) \(env : Env\)\n((?:    \(g\d+ : .*\)\n)*)"
                   r"    \(hl : (.*)\)\n    \(hr : (.*)\) :\n    (.*) := by\n")


def _sides(st: str) -> tuple | None:
    """``("eq", L, R)`` for ``L.eval env = R.eval env``, ``("exp", L, R)``
    for ``Complex.exp (L.eval env) = Complex.exp (R.eval env)``, else None."""
    m = re.fullmatch(r"Complex\.exp \((.*)\.eval env\) = Complex\.exp \((.*)\.eval env\)", st)
    if m:
        return "exp", m.group(1), m.group(2)
    if st.count(".eval env = ") != 1 or not st.endswith(".eval env") or not st.startswith("("):
        return None
    a, b = st.split(".eval env = ")
    return "eq", a, b[: -len(".eval env")]


def parse_source(src: str, rel: str, ns: str = "EML.Laws.") -> list:
    """Every theorem of one Lean source this module can bind (strictly)."""
    out = []
    try:
        src = strip_comments(src)
    except ValueError:
        return out
    for chunk in src.split("\ntheorem ")[1:]:
        m = _HEAD.match(chunk)
        if m is None:
            continue                    # another binder shape: decline
        name, hyp_block, hl, hr, statement = m.groups()
        body = chunk[m.end():]
        if re.search(r"\bsorry\b|\badmit\b", body):
            continue
        sides = _sides(statement)
        if sides is None:
            continue                    # unknown conclusion: decline
        kind, a_txt, b_txt = sides
        if hl != f"{a_txt}.Defined env" or hr != f"{b_txt}.Defined env":
            continue                    # hl / hr are not the sides' Defined: decline
        try:
            lhs, rhs = _tree(a_txt), _tree(b_txt)
        except (ValueError, IndexError):
            continue                    # not exactly a Tree term: decline
        hyps = tuple(re.findall(r"^    \(g\d+ : (.*)\)$", hyp_block, re.M))
        if kind == "exp" and hyps:
            continue
        reg = _regions(hyps)
        if reg is None:
            continue                    # a guard this module does not read: decline
        out.append(LeanLaw(ns + name, rel, reg[0], hyps, lhs, rhs, kind, reg[1]))
    return out


def _files():
    for mod in MODULES:
        for f in sorted((ROOT / mod).glob("Part*.lean")):
            yield f, f"lean/EML/{mod}/{f.name}"


@lru_cache(maxsize=1)
def _all() -> tuple:
    return tuple(law for f, rel in _files() for law in parse_source(f.read_text(), rel))


def _build(kind: str) -> Mapping:
    out: dict = {}
    for law in _all():
        if law.kind == kind:
            a, b = serialize(law.lhs).hex(), serialize(law.rhs).hex()
            out.setdefault((a, b), law)
            out.setdefault((b, a), law)
    return MappingProxyType(out)


@lru_cache(maxsize=1)
def index() -> Mapping:
    """``(lhs_hex, rhs_hex)`` (both orientations) -> ``LeanLaw`` stating
    ``lhs = rhs`` (read-only)."""
    return _build("eq")


@lru_cache(maxsize=1)
def lifted_index() -> Mapping:
    """The same for the exp-lifted statements ``exp lhs = exp rhs``."""
    return _build("exp")


def lookup(lhs: Node, rhs: Node) -> LeanLaw | None:
    """The Lean theorem stating exactly ``lhs = rhs`` (either orientation)."""
    return index().get((serialize(lhs).hex(), serialize(rhs).hex()))


def lookup_hex(lhs_hex: str, rhs_hex: str) -> LeanLaw | None:
    return index().get((lhs_hex, rhs_hex))


def lookup_lifted_hex(lhs_hex: str, rhs_hex: str) -> LeanLaw | None:
    return lifted_index().get((lhs_hex, rhs_hex))


# ---------------------------------------------------------------- Lean cross-check

SCRIPT = LEAN_PROJECT / "scripts" / "ListLaws.lean"


def compiled_statements(timeout: int = 3600) -> dict:
    """``theorem -> (kind, lhs, rhs, n_guards)`` for every theorem of the
    compiled ``EML.Laws`` / ``EML.LawsI`` / ``EML.Laws7`` modules, read from
    Lean's elaborated statements (``lean/scripts/ListLaws.lean``).  A side
    Lean cannot read as a Tree term comes back as ``None``."""
    res = subprocess.run(["lake", "env", "lean", str(SCRIPT.relative_to(LEAN_PROJECT))],
                         cwd=LEAN_PROJECT, capture_output=True, text=True, timeout=timeout)
    if res.returncode != 0:
        raise RuntimeError(res.stdout[-2000:] + res.stderr[-2000:])
    out = {}
    for line in res.stdout.splitlines():
        if not line.startswith("LAW\t"):
            continue
        _, name, kind, lhs, rhs, ng, defs = line.split("\t")
        out[name] = (kind, _from_sexp(lhs), _from_sexp(rhs), int(ng), defs == "ok")
    return out


def _from_sexp(s: str):
    tok = s.replace("(", " ( ").replace(")", " ) ").split()

    def go(k):
        t = tok[k]
        if t == "(":
            assert tok[k + 1] == "E"
            a, k = go(k + 2)
            b, k = go(k)
            assert tok[k] == ")"
            return EML(a, b), k + 1
        if t == "1":
            return one(), k + 1
        if t == "I":
            return Leaf(8), k + 1
        if t.startswith("v"):
            return Leaf(int(t[1:]) + 1), k + 1
        raise ValueError(t)
    try:
        node, k = go(0)
        return node if k == len(tok) else None
    except (ValueError, AssertionError, IndexError):
        return None


def cross_check(timeout: int = 3600) -> dict:
    """Every parsed theorem (both kinds) against Lean's own statement: the
    name must exist, and kind, both trees, the guard count and the
    ``hl``/``hr`` binders (the sides' ``Defined``) must agree."""
    lean = compiled_statements(timeout)
    laws = {law.theorem: law for law in _all()}
    missing = sorted(n for n in laws if n not in lean)
    bad = []
    for n, law in laws.items():
        if n not in lean:
            continue
        kind, lhs, rhs, ng, defs = lean[n]
        if (kind, lhs, rhs, ng, defs) != (law.kind, law.lhs, law.rhs, len(law.hyps), True):
            bad.append(n)
    return {"checked": len(laws), "lifted": sum(law.kind == "exp" for law in laws.values()),
            "missing": missing, "mismatched": sorted(bad), "compiled": len(lean)}
