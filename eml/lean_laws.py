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
* the proof has no ``sorry`` / ``admit``;
* every guarded variable occurs in one of the two trees, and each
  variable's guards (and each joint group) are satisfiable: a guard the
  rewrite can never check against a substitution, or a contradictory guard
  set (which proves anything), binds nothing.

**Lean is the source of truth** (``laws/lean_manifest.json``).
``lean/scripts/ListLaws.lean`` (run by ``write_manifest``, ``lake env lean``)
prints every compiled law theorem as Lean elaborated it: module, kind, both
trees, the ``hl``/``hr`` check, every guard as a canonical s-expression,
and its transitive axioms (``Lean.collectAxioms``).  The index holds a
parsed theorem only if its manifest entry agrees on all of these and its
axioms are within ``propext, Classical.choice, Quot.sound`` (no
``sorryAx``, even through a helper).  Normal runs read the committed
manifest and need no Lean; ``cross_check`` (a Lean-gated test) regenerates
it and fails on any difference.  After adding law files, rebuild them and
run ``python -m eml.lean_laws --manifest``.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType
from typing import Mapping

from eml.canonical import serialize
from eml.tree import EML, Leaf, Node, one

ROOT = Path(__file__).resolve().parent.parent / "lean" / "EML"
LEAN_PROJECT = ROOT.parent
MANIFEST = ROOT.parent.parent / "laws" / "lean_manifest.json"
MODULES = ("Laws", "LawsI", "Laws7")
ALLOWED_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})

# Each guard shape as the canonical s-expression ListLaws prints for it.
_CANON = {
    "real": "(eq (im v{n}) 0)", "rhalf": "(lt 0 (re v{n}))", "lhalf": "(lt (re v{n}) 0)",
    "im>-pi": "(lt (neg pi) (im v{n}))", "im<pi": "(lt (im v{n}) pi)",
    "offpos": "(or (lt (re v{n}) 0) (ne (im v{n}) 0))",
    "offneg": "(or (lt 0 (re v{n})) (ne (im v{n}) 0))",
    "reNZ": "(ne (re v{n}) 0)", "imNZ": "(ne (im v{n}) 0)", "re0": "(eq (re v{n}) 0)",
}
_HOLDS = {      # the guard predicates, for the satisfiability check
    "real": lambda z: z.imag == 0, "rhalf": lambda z: z.real > 0,
    "lhalf": lambda z: z.real < 0, "strip": lambda z: -math.pi < z.imag < math.pi,
    "offpos": lambda z: z.real < 0 or z.imag != 0, "offneg": lambda z: z.real > 0 or z.imag != 0,
    "reNZ": lambda z: z.real != 0, "imNZ": lambda z: z.imag != 0, "re0": lambda z: z.real == 0,
}
# Guards distinguish real signs and zero vs nonzero imaginary parts.
# Both imaginary representatives also satisfy any required strip guard.
_WITNESSES = tuple(complex(a, b) for a in (1, -1, 0) for b in (0, 1))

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
    guards: tuple = ()            # each hypothesis as ListLaws' canonical s-expression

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


def _and(parts: list) -> str:
    return parts[0] if len(parts) == 1 else f"(and {parts[0]} {_and(parts[1:])})"


def _regions(hyps, tree_vars) -> tuple | None:
    """``(regions, joint, canonical guards)`` from the guard hypotheses, or
    None if any guard has a shape this module does not read, names a
    variable outside ``tree_vars`` (the variables of the two trees), or the
    guards of a variable (or a joint group) cannot all hold."""
    out: dict = {}
    joint, canon = [], []
    for h in hyps:
        m = _JOINT.fullmatch(h)
        if m:
            pos = [int(v) for v in re.findall(r"env (\d)", m.group(1))]
            neg = [int(v) for v in re.findall(r"env (\d)", m.group(2))]
            if pos != neg or len(set(pos)) != len(pos):
                return None
            joint.append(tuple(pos))
            canon.append(f"(or {_and([f'(lt 0 (re v{v}))' for v in pos])} "
                         f"{_and([f'(lt (re v{v}) 0)' for v in pos])})")
            continue
        for pat, cond in _HYPS.items():
            m = re.fullmatch(pat, h)
            if m:
                out.setdefault(int(m.group(1)), set()).add(cond)
                canon.append(_CANON[cond].format(n=m.group(1)))
                break
        else:
            return None
    # Any two groups of at least two of x, y, z overlap, so all their
    # variables must share a single sign, even across separate hypotheses.
    grouped = {v for g in joint for v in g}
    if (set(out) | grouped) - tree_vars:
        return None                     # a guard no substitution can be checked against
    res = {}
    for v, cs in out.items():
        if v > 2 or ("im>-pi" in cs) != ("im<pi" in cs):
            return None
        if "im>-pi" in cs:
            cs = (cs - {"im>-pi", "im<pi"}) | {"strip"}
        res[v] = frozenset(cs)
    if any("real" not in res.get(v, ()) for v in grouped):
        return None
    for v, cs in res.items():         # each variable's guards can hold together
        if not any(all(_HOLDS[c](z) for c in cs) for z in _WITNESSES):
            return None
    if grouped and not any(all(_HOLDS[c](complex(sign)) for v in grouped for c in res[v])
                           for sign in (1, -1)):
        return None
    groups = (tuple(sorted(grouped)),) if grouped else ()
    return MappingProxyType(res), groups, tuple(canon)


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
        tree_vars = {leaf.id - 1 for t in (lhs, rhs) for leaf in _leaves(t)
                     if 1 <= leaf.id <= 3}
        reg = _regions(hyps, tree_vars)
        if reg is None:
            continue                    # an unread, unused or unsatisfiable guard: decline
        out.append(LeanLaw(ns + name, rel, reg[0], hyps, lhs, rhs, kind, reg[1], reg[2]))
    return out


def _leaves(t):
    if isinstance(t, Leaf):
        yield t
    else:
        yield from _leaves(t.left)
        yield from _leaves(t.right)


def _files():
    for mod in MODULES:
        for f in sorted((ROOT / mod).glob("Part*.lean")):
            yield f, f"lean/EML/{mod}/{f.name}"


@lru_cache(maxsize=1)
def _all() -> tuple:
    """Every theorem the parser reads from the law files (not yet checked
    against Lean)."""
    return tuple(law for f, rel in _files() for law in parse_source(f.read_text(), rel))


@lru_cache(maxsize=1)
def manifest() -> Mapping:
    """``theorem -> entry`` from ``laws/lean_manifest.json`` (read-only);
    empty if the file is missing (then nothing binds)."""
    if not MANIFEST.exists():
        return MappingProxyType({})
    return MappingProxyType({e["theorem"]: MappingProxyType(dict(e, guards=tuple(e["guards"]),
                                                                axioms=tuple(e["axioms"])))
                             for e in json.loads(MANIFEST.read_text())})


def disagreement(law: LeanLaw, entry) -> str | None:
    """Why the parsed ``law`` and Lean's entry for it differ (None: they agree
    and the axioms are allowed)."""
    if entry is None:
        return "not in the compiled environment"
    for k, mine in (("file", law.file), ("kind", law.kind),
                    ("lhs_hex", serialize(law.lhs).hex()), ("rhs_hex", serialize(law.rhs).hex()),
                    ("guards", law.guards)):
        if entry.get(k) != mine:
            return f"{k}: parsed {mine!r}, Lean {entry.get(k)!r}"
    if entry.get("defined") is not True:
        return "hl / hr are not the sides' Defined"
    if "axioms" not in entry:
        return "missing axioms"
    if not set(entry["axioms"]) <= ALLOWED_AXIOMS:
        return f"axioms {sorted(set(entry['axioms']) - ALLOWED_AXIOMS)}"
    return None


@lru_cache(maxsize=1)
def _bound() -> tuple:
    """The parsed theorems Lean's manifest confirms (see ``disagreement``)."""
    m = manifest()
    return tuple(law for law in _all() if disagreement(law, m.get(law.theorem)) is None)


def _build(kind: str) -> Mapping:
    out: dict = {}
    for law in _bound():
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


def _module_file(mod: str) -> str:
    """``EML.LawsI.Part03`` -> ``lean/EML/LawsI/Part03.lean``."""
    return "lean/" + mod.replace(".", "/") + ".lean"


def compiled_manifest(timeout: int = 7200) -> list:
    """Lean's own listing of every compiled law theorem (``ListLaws.lean``),
    as manifest entries sorted by name.  A side Lean cannot read as a Tree
    term has hex ``None``."""
    res = subprocess.run(["lake", "env", "lean", "--run", str(SCRIPT.relative_to(LEAN_PROJECT))],
                         cwd=LEAN_PROJECT, capture_output=True, text=True, timeout=timeout)
    if res.returncode != 0:
        raise RuntimeError(res.stdout[-2000:] + res.stderr[-2000:])
    out = []
    for line in res.stdout.splitlines():
        if not line.startswith("LAW\t"):
            continue
        _, name, mod, kind, lhs, rhs, ok, guards, axioms = line.split("\t")
        lt, rt = _from_sexp(lhs), _from_sexp(rhs)
        out.append({"theorem": name, "file": _module_file(mod), "kind": kind,
                    "lhs_hex": None if lt is None else serialize(lt).hex(),
                    "rhs_hex": None if rt is None else serialize(rt).hex(),
                    "defined": ok == "ok",
                    "guards": [g for g in guards.split(";") if g],
                    "axioms": sorted(a for a in axioms.split(",") if a)})
    if not out or len({e["theorem"] for e in out}) != len(out):
        raise RuntimeError("Lean returned an empty or duplicate law listing")
    return sorted(out, key=lambda e: e["theorem"])


def write_manifest(path: Path = MANIFEST) -> dict:
    entries = compiled_manifest()
    Path(path).write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n")
    if Path(path).resolve() == MANIFEST.resolve():
        for cached in (manifest, _all, _bound, index, lifted_index):
            cached.cache_clear()
    return summary(entries)


def summary(entries: list) -> dict:
    from collections import Counter
    return {"theorems": len(entries), "kinds": dict(Counter(e["kind"] for e in entries)),
            "axioms": dict(Counter(",".join(e["axioms"]) or "(none)" for e in entries)),
            "not_allowed": sorted(e["theorem"] for e in entries
                                  if not set(e["axioms"]) <= ALLOWED_AXIOMS)}


def _from_sexp(s: str):
    tok = s.replace("(", " ( ").replace(")", " ) ").split()

    def go(k):
        t = tok[k]
        if t == "(":
            if tok[k + 1] != "E":
                raise ValueError(tok[k + 1])
            a, k = go(k + 2)
            b, k = go(k)
            if tok[k] != ")":
                raise ValueError(tok[k])
            return EML(a, b), k + 1
        if t == "1":
            return one(), k + 1
        if t == "I":
            return Leaf(8), k + 1
        if re.fullmatch(r"v[012]", t):
            return Leaf(int(t[1:]) + 1), k + 1
        raise ValueError(t)
    try:
        node, k = go(0)
        return node if k == len(tok) else None
    except (ValueError, IndexError):
        return None


def cross_check(timeout: int = 7200) -> dict:
    """Regenerate Lean's listing and compare: every parsed theorem against
    its fresh entry (``disagreement``), and the fresh listing against the
    committed manifest (a stale manifest is a failure)."""
    fresh = compiled_manifest(timeout)
    by_name = {e["theorem"]: dict(e, guards=tuple(e["guards"])) for e in fresh}
    parsed = {law.theorem: law for law in _all()}
    bad = sorted((n, why) for n, law in parsed.items()
                 if (why := disagreement(law, by_name.get(n))) is not None)
    committed = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else None
    return {"checked": len(parsed), "compiled": len(fresh),
            "lifted": sum(law.kind == "exp" for law in parsed.values()),
            "unparsed": sorted(set(by_name) - set(parsed)),
            "mismatched": bad, "manifest_current": committed == fresh,
            "summary": summary(fresh)}


if __name__ == "__main__":
    if sys.argv[1:] == ["--manifest"]:
        print(json.dumps(write_manifest(), indent=1))
    else:
        print("usage: python -m eml.lean_laws --manifest", file=sys.stderr)
        sys.exit(2)
