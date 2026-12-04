"""Vocabulary for EML trees: shared subtrees (DAG size) and learned macros.

Two compressions of a tree:

* **DAG size**: identical subtrees stored once, i.e. the size of the smallest
  straight-line program read off this tree (an upper bound on the minimal
  circuit size of its function; formula size is the internal-node count).
* **Macros**: tree fragments with holes, learned from a corpus by greedy
  compression (a small version of library learning, e.g. Stitch/DreamCoder).
  A fragment with ``h`` holes and ``s`` internal nodes, used ``u`` times,
  saves ``u * (s - 1) - s`` internal nodes (each use becomes one node; the
  definition is paid once).  Fragments are re-learned on the rewritten
  corpus, so later macros can be built from earlier ones -- a ladder.

Terms are hash-consed ids (``mk``) of keys ``("e", a, b)`` (eml node),
``("l", sym)`` (leaf), ``("m", k, *args)`` (macro ``k`` applied) and
``("h", j)`` (hole ``j``).
Each macro is a pure-EML fragment once expanded (``expand_macro``), so it
can be named by evaluating it (``name``) and certified like any tree.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

import numpy as np

from eml.lawlib import VAR_SYMS
from eml.tree import EML, Leaf, Node, VAR_IDS

MAX_DEPTH = 3


# ------------------------------------------------------------------ terms
# Hash-consed: every term is an int id into _NODES; children are ids.

_IDS: dict = {}
_NODES: list = []


def mk(*key) -> int:
    i = _IDS.get(key)
    if i is None:
        i = len(_NODES)
        _IDS[key] = i
        _NODES.append(key)
    return i


def node(i: int) -> tuple:
    return _NODES[i]


def from_tree(t: Node) -> int:
    """Term id of a tree; iterative and linear in its DAG (memoised on object
    identity, since gadget-built trees share argument objects)."""
    memo: dict = {}
    stack = [(t, False)]
    while stack:
        u, ready = stack.pop()
        if id(u) in memo:
            continue
        if isinstance(u, Leaf):
            memo[id(u)] = mk("l", VAR_SYMS[u.id])
        elif ready:
            memo[id(u)] = mk("e", memo[id(u.left)], memo[id(u.right)])
        else:
            stack += [(u, True), (u.right, False), (u.left, False)]
    return memo[id(t)]


def _postorder(i: int, done) -> list:
    """Internal-or-leaf term ids below ``i`` (children first), skipping ``done``."""
    out, stack = [], [(i, False)]
    seen = set()
    while stack:
        u, ready = stack.pop()
        if u in done or (u in seen and not ready):
            continue
        if ready:
            out.append(u)
            continue
        seen.add(u)
        stack.append((u, True))
        stack += [(c, False) for c in kids(u)]
    return out


def kids(i: int) -> tuple:
    k = _NODES[i]
    return k[1:] if k[0] == "e" else k[2:] if k[0] == "m" else ()


def _with_kids(i: int, ks) -> int:
    k = _NODES[i]
    return mk("e", *ks) if k[0] == "e" else mk("m", k[1], *ks)


def internal(i: int) -> bool:
    return _NODES[i][0] in ("e", "m")


_SIZE: dict = {}
_TOK: dict = {}


def tokens(i: int) -> int:
    """Prefix-token length: one token per eml node, leaf and macro
    application; holes are free (their arguments are counted where used)."""
    r = _TOK.get(i)
    if r is None:
        k = _NODES[i][0]
        r = (0 if k == "h" else 1) + sum(tokens(c) for c in kids(i))
        _TOK[i] = r
    return r


def size(i: int) -> int:
    """Internal nodes, counting an applied macro as one."""
    r = _SIZE.get(i)
    if r is None:
        for u in _postorder(i, _SIZE):
            _SIZE[u] = (1 if internal(u) else 0) + sum(_SIZE[c] for c in kids(u))
        r = _SIZE[i]
    return r


def occurrences(roots) -> Counter:
    """Multiset of all subterm occurrences (tree semantics) in the roots."""
    cnt: Counter = Counter()
    mult: Counter = Counter(roots)
    # process parents before children: order by size descending
    seen = set()
    order = []

    def collect(i):
        if i in seen:
            return
        seen.add(i)
        for c in kids(i):
            collect(c)
        order.append(i)
    for r in mult:
        collect(r)
    for i in reversed(order):            # parents first
        n = mult[i]
        cnt[i] += n
        for c in kids(i):
            mult[c] += n
    return cnt


def dag_size(i: int) -> int:
    """Distinct internal subterms (eml nodes and macro applications)."""
    return sum(1 for u in _postorder(i, set()) if internal(u))


# ------------------------------------------------------------------ fragments

HOLE = ("h",)
_FRAG: dict = {}


def fragments(i: int, depth: int = MAX_DEPTH) -> frozenset:
    """Every fragment rooted at internal term ``i``, expanded at most
    ``depth`` levels; cut children become holes (numbered left to right)."""
    key = (i, depth)
    if key in _FRAG:
        return _FRAG[key]
    options = []
    for c in kids(i):
        if internal(c):
            opts = {mk(*HOLE)}
            if depth > 1:
                opts |= _raw_fragments(c, depth - 1)
        else:
            opts = {c, mk(*HOLE)}
        options.append(opts)
    out = [[]]
    for opts in options:
        out = [o + [x] for o in out for x in opts]
    res = frozenset(_number(_with_kids(i, ks)) for ks in out)
    _FRAG[key] = res
    return res


def _raw_fragments(i, depth):
    options = []
    for c in kids(i):
        if internal(c):
            opts = {mk(*HOLE)}
            if depth > 1:
                opts |= _raw_fragments(c, depth - 1)
        else:
            opts = {c, mk(*HOLE)}
        options.append(opts)
    out = [[]]
    for opts in options:
        out = [o + [x] for o in out for x in opts]
    return {_with_kids(i, ks) for ks in out}


def _number(p: int) -> int:
    k = [0]

    def walk(u):
        n = _NODES[u]
        if n == HOLE or n[0] == "h":
            k[0] += 1
            return mk("h", k[0] - 1)
        if internal(u):
            return _with_kids(u, [walk(c) for c in kids(u)])
        return u
    return walk(p)


def holes(p: int) -> int:
    n = _NODES[p]
    return (1 if n[0] == "h" else 0) + sum(holes(c) for c in kids(p))


def match(p: int, t: int, b: dict) -> bool:
    n = _NODES[p]
    if n[0] == "h":
        b[n[1]] = t
        return True
    m = _NODES[t]
    if n[0] != m[0]:
        return False
    if n[0] == "l":
        return p == t
    if n[0] == "m" and n[1] != m[1]:
        return False
    pc, tc = kids(p), kids(t)
    return len(pc) == len(tc) and all(match(a, c, b) for a, c in zip(pc, tc))


def uses_table(p: int, terms) -> dict:
    """Non-overlapping, outermost-first matches of ``p`` within each term."""
    memo: dict = {}

    def u(t):
        r = memo.get(t)
        if r is not None:
            return r
        b: dict = {}
        if match(p, t, b):
            r = 1 + sum(u(b[j]) for j in range(len(b)))
        else:
            r = sum(u(c) for c in kids(t))
        memo[t] = r
        return r
    for t in terms:
        u(t)
    return memo


def rewrite(t: int, p: int, k: int, memo: dict) -> int:
    """Replace every match of ``p`` (outermost first) by macro ``k``."""
    r = memo.get(t)
    if r is not None:
        return r
    b: dict = {}
    if match(p, t, b):
        r = mk("m", k, *[rewrite(b[j], p, k, memo) for j in range(len(b))])
    elif internal(t):
        r = _with_kids(t, [rewrite(c, p, k, memo) for c in kids(t)])
    else:
        r = t
    memo[t] = r
    return r


@dataclass
class Macro:
    k: int
    body: int            # fragment id over earlier macros
    arity: int
    uses: int
    saving: int
    pure: int | None = None      # body with every macro expanded (term id)
    name: str = ""


def learn(corpus: list, steps: int = 16, depth: int = MAX_DEPTH, min_uses: int = 2,
          max_holes: int = 3, cost: str = "tokens"):
    """Greedy macro learning over corpus term ids.  Returns ``(macros,
    rewritten corpus, history)``; ``history`` is the corpus cost (macro
    definitions included) after each step.

    ``cost="tokens"``: prefix-token length (every node and leaf one token);
    a use of a fragment of cost ``s`` becomes one token plus its arguments,
    saving ``s - 1``.  ``cost="nodes"``: internal nodes only (then
    single-node fragments such as ``exp a = eml(a, 1)`` can never pay).
    """
    size = tokens if cost == "tokens" else globals()["size"]
    corpus = list(corpus)
    macros: list[Macro] = []
    defs = 0
    history = [sum(size(t) for t in corpus)]
    for k in range(steps):
        occ = occurrences(corpus)
        cand: Counter = Counter()
        for t, n in occ.items():
            if internal(t):
                for f in fragments(t, depth):
                    if size(f) >= 2 and holes(f) <= max_holes:
                        cand[f] += n
        best, best_gain, best_uses = None, 0, 0
        for f in sorted(cand, key=lambda f: (-(cand[f] * (size(f) - 1) - size(f)), f)):
            s = size(f)
            if cand[f] * (s - 1) - s <= best_gain:
                break                          # sorted by this upper bound
            tab = uses_table(f, occ)
            u = _corpus_uses(tab, corpus)
            gain = u * (s - 1) - s
            if u >= min_uses and gain > best_gain:
                best, best_gain, best_uses = f, gain, u
        if best is None:
            break
        memo: dict = {}
        corpus = [rewrite(t, best, k, memo) for t in corpus]
        defs += size(best)
        macros.append(Macro(k, best, holes(best), best_uses, best_gain))
        history.append(sum(size(t) for t in corpus) + defs)
    for m in macros:
        m.pure = expand_term(m.body, macros)
    return macros, corpus, history


def _corpus_uses(tab: dict, corpus) -> int:
    return sum(tab[t] for t in corpus)


def expand_term(p: int, macros) -> int:
    """The fragment with every macro application expanded (holes kept)."""
    n = _NODES[p]
    if n[0] == "m":
        args = [expand_term(a, macros) for a in n[2:]]
        return _fill(expand_term(macros[n[1]].body, macros), args)
    if n[0] == "e":
        return mk("e", expand_term(n[1], macros), expand_term(n[2], macros))
    return p


def _fill(p: int, args) -> int:
    n = _NODES[p]
    if n[0] == "h":
        return args[n[1]]
    if n[0] == "e":
        return mk("e", _fill(n[1], args), _fill(n[2], args))
    return p


def expand_macro(p: int, macros) -> Node:
    """Pure-EML tree of a fragment; hole ``j`` becomes leaf x, y, z (j = 0, 1, 2)."""
    n = _NODES[p]
    if n[0] == "h":
        return Leaf(1 + n[1])
    if n[0] == "l":
        return Leaf({v: k for k, v in VAR_SYMS.items()}[n[1]])
    if n[0] == "e":
        return EML(expand_macro(n[1], macros), expand_macro(n[2], macros))
    args = [expand_macro(a, macros) for a in n[2:]]
    return _subst(expand_macro(macros[n[1]].body, macros), args)


def _subst(t: Node, args) -> Node:
    if isinstance(t, Leaf):
        return args[t.id - 1] if t.id in VAR_IDS and t.id - 1 < len(args) else t
    return EML(_subst(t.left, args), _subst(t.right, args))


def show(p: int, macros=None) -> str:
    """Readable fragment: ``M3(a, ...)`` for macros, ``_0`` for holes."""
    n = _NODES[p]
    if n[0] == "h":
        return f"_{n[1]}"
    if n[0] == "l":
        return n[1]
    if n[0] == "e":
        return f"eml({show(n[1], macros)}, {show(n[2], macros)})"
    nm = macros[n[1]].name if macros and macros[n[1]].name else f"M{n[1]}"
    return f"[{nm}]({', '.join(show(a, macros) for a in n[2:])})"


# ------------------------------------------------------------------ naming

_rng = np.random.default_rng(11)
_A = 0.3 + 0.9 * _rng.random(8) + 1j * (0.2 + 0.8 * _rng.random(8))
_B = 0.4 + 0.9 * _rng.random(8) + 1j * (0.1 + 0.7 * _rng.random(8))
_C = 0.5 + 0.8 * _rng.random(8) + 1j * (0.1 + 0.6 * _rng.random(8))

NAMED = {
    "exp a": lambda a, b, c: np.exp(a), "Log a": lambda a, b, c: np.log(a),
    "a - b": lambda a, b, c: a - b, "a + b": lambda a, b, c: a + b,
    "a * b": lambda a, b, c: a * b, "a / b": lambda a, b, c: a / b,
    "-a": lambda a, b, c: -a, "1/a": lambda a, b, c: 1 / a, "a - 1": lambda a, b, c: a - 1,
    "a + 1": lambda a, b, c: a + 1, "e - a": lambda a, b, c: np.e - a,
    "e - Log a": lambda a, b, c: np.e - np.log(a), "exp(e - a)": lambda a, b, c: np.exp(np.e - a),
    "-Log a": lambda a, b, c: -np.log(a), "exp(-a)": lambda a, b, c: np.exp(-a),
    "a^2": lambda a, b, c: a * a, "a^b": lambda a, b, c: a ** b, "2a": lambda a, b, c: 2 * a,
    "a/2": lambda a, b, c: a / 2, "sqrt a": lambda a, b, c: np.sqrt(a),
    "exp(a) - b": lambda a, b, c: np.exp(a) - b, "a - Log b": lambda a, b, c: a - np.log(b),
    "exp(a) / b": lambda a, b, c: np.exp(a) / b, "Log a - b": lambda a, b, c: np.log(a) - b,
    "e": lambda a, b, c: np.e + 0 * a, "0": lambda a, b, c: 0 * a, "1": lambda a, b, c: 1 + 0 * a,
    "2": lambda a, b, c: 2 + 0 * a, "-1": lambda a, b, c: -1 + 0 * a, "1/e": lambda a, b, c: 1 / np.e + 0 * a,
    "-i pi": lambda a, b, c: -1j * np.pi + 0 * a, "i pi": lambda a, b, c: 1j * np.pi + 0 * a,
    "i": lambda a, b, c: 1j + 0 * a, "-i": lambda a, b, c: -1j + 0 * a, "pi": lambda a, b, c: np.pi + 0 * a,
    "e^e": lambda a, b, c: np.exp(np.e) + 0 * a, "ln 2": lambda a, b, c: np.log(2) + 0 * a,
    "1/2": lambda a, b, c: 0.5 + 0 * a, "-2": lambda a, b, c: -2 + 0 * a,
    "a * b + c?": lambda a, b, c: a * b + c,
}


def name(t: Node) -> str:
    """The named function a pure tree computes near the probes (``a, b, c``
    are its holes x, y, z on a patch of the upper-right quadrant), or ''."""
    from eml.lawlib import vec_eval
    v, _, bad, amb = vec_eval(t, _A, _B, z=_C)
    ok = ~(bad | amb)
    if ok.sum() < 4:
        return ""
    for nm, f in NAMED.items():
        with np.errstate(all="ignore"):
            w = f(_A, _B, _C)
        if np.all(np.abs(v[ok] - w[ok]) <= 1e-9 * (1 + np.abs(w[ok]))):
            return nm
    return ""


# ------------------------------------------------------------------ formulas
# A tiny exp/Log normaliser for naming macros: an expression is a sum
# ``((atom, coefficient), ...)``; atoms are ("one",), ("var", n), ("I",),
# ("exp", sum), ("log", sum).  exp(Log u) = u is exact; Log(exp u) = u only
# modulo 2*pi*i (exactly on the strip), and is flagged.

def _add(*parts):
    out: dict = {}
    for sign, s in parts:
        for a, c in s:
            out[a] = out.get(a, 0) + sign * c
    return tuple(sorted((a, c) for a, c in out.items() if c))


def _atom(a):
    return ((a, 1),)


def formula(t: Node):
    """``(expression, mod2pi)`` for a pure tree (variables x, y, z) or a
    macro-free vocab term (holes print as a, b, c)."""
    flag = [False]

    def exp_(s):
        if len(s) == 1 and s[0][1] == 1 and s[0][0][0] == "log":
            return s[0][0][1]                         # exp(Log u) = u
        return _atom(("exp", s))

    def log_(s):
        if s == _atom(("one",)):
            return ()
        if len(s) == 1 and s[0][1] == 1 and s[0][0][0] == "exp":
            flag[0] = True                            # Log(exp u) = u mod 2 pi i
            return s[0][0][1]
        return _atom(("log", s))

    def go(u):
        if isinstance(u, int):                          # vocab term id
            n = _NODES[u]
            if n[0] == "h":
                return _atom(("var", "abc"[n[1]]))
            if n[0] == "l":
                return _atom({"1": ("one",), "i": ("I",)}.get(n[1], ("var", n[1])))
            if n[0] == "e":
                return _add((1, exp_(go(n[1]))), (-1, log_(go(n[2]))))
            raise ValueError("expand macros first (expand_term)")
        if isinstance(u, Leaf):
            if u.id == 0:
                return _atom(("one",))
            if u.id == 8:
                return _atom(("I",))
            return _atom(("var", "xyz"[u.id - 1]))
        return _add((1, exp_(go(u.left))), (-1, log_(go(u.right))))
    return go(t), flag[0]


def render(s) -> str:
    if not s:
        return "0"
    parts = []
    for a, c in s:
        body = "1" if a == ("one",) else _render_atom(a)
        parts.append((c, body if abs(c) == 1 or a == ("one",) else f"{abs(c)}*{body}",
                      a == ("one",)))
    parts = [(c, str(abs(c)) if one else b) for c, b, one in parts]
    parts.sort(key=lambda p: p[0] < 0)
    out = ""
    for k, (c, body) in enumerate(parts):
        out += (("-" if c < 0 else "") if k == 0 else (" - " if c < 0 else " + ")) + body
    return out


def _wrap(s: str) -> str:
    return f"({s})" if " " in s else s


def _render_atom(a) -> str:
    if a[0] == "I":
        return "i"
    if a[0] == "var":
        return a[1]
    if a[0] == "log":
        return f"Log({render(a[1])})"
    s = a[1]                                          # exp of a sum
    logs = [(x[1], c) for x, c in s if x[0] == "log"]
    rest = tuple((x, c) for x, c in s if x[0] != "log")
    num = [_wrap(render(arg)) for arg, c in logs for _ in range(max(c, 0))]
    den = [_wrap(render(arg)) for arg, c in logs for _ in range(max(-c, 0))]
    head = "e" if rest == ((("one",), 1),) else (f"exp({render(rest)})" if rest else "")
    num_s = "*".join(([head] if head else []) + num) or "1"
    return num_s + "".join(f"/{d}" for d in den)


def formula_name(t: Node) -> str:
    e, m = formula(t)
    return render(e) + ("   [mod 2πi]" if m else "")
