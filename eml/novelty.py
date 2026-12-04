"""Domain-aware symbolic normalization and novelty classification.

Covers:
- Domain-justified exp/log round trips and ``exp(0) = 1`` / ``log(1) = 0``;
- Distributive cancellation and common-factor pulling inside ``log(A*B - A*C)``
  (e.g., pulling out shared ``exp(a)`` factors modulo ``2*pi*i``);
- Family-law classification (``classify_family_law``): telescoping closed-form
  verification and hypergeometric/Gosper term-ratio detection.
"""
from __future__ import annotations

import mpmath as mp

from eml.macros import expand as _expand_macros
from eml.proof_plan import Expr, ProofPlan, log_argument
from eml.tree import EML, Leaf, Node


def _render(expr: Expr) -> str:
    if expr.op == "const_i":
        return "i"
    if expr.op == "one":
        return "1"
    if expr.op == "zero":
        return "0"
    if expr.op == "var":
        return ("x", "y", "z")[expr.index]
    if expr.op in {"exp", "log", "neg"}:
        return f"{expr.op}({_render(expr.args[0])})"
    if expr.op in {"add", "sub", "mul", "div"}:
        sym = {"add": "+", "sub": "-", "mul": "*", "div": "/"}[expr.op]
        return f"({_render(expr.args[0])} {sym} {_render(expr.args[1])})"
    return f"eml({_render(expr.args[0])}, {_render(expr.args[1])})"


def _semantic(expr: Expr) -> Expr:
    """Expand EML into exp(a)-log(b), while leaving primitive macros intact."""
    args = tuple(_semantic(arg) for arg in expr.args)
    current = Expr(expr.op, args, expr.index)
    if current.op == "eml":
        return Expr("sub", (Expr("exp", (current.args[0],)), Expr("log", (current.args[1],))))
    return current


def _flatten_terms(expr: Expr, sign: int = 1) -> list[tuple[int, Expr]]:
    if expr.op == "zero":
        return []
    if expr.op == "add":
        return _flatten_terms(expr.args[0], sign) + _flatten_terms(expr.args[1], sign)
    if expr.op == "sub":
        return _flatten_terms(expr.args[0], sign) + _flatten_terms(expr.args[1], -sign)
    if expr.op == "neg":
        return _flatten_terms(expr.args[0], -sign)
    return [(sign, expr)]


def _rebuild_sum(terms: list[tuple[int, Expr]]) -> Expr:
    counts: dict[Expr, int] = {}
    for s, t in terms:
        counts[t] = counts.get(t, 0) + s
    pos, neg = [], []
    for t, c in counts.items():
        if c > 0:
            pos.extend([t] * c)
        elif c < 0:
            neg.extend([t] * (-c))
    if not pos and not neg:
        return Expr("zero")
    cur = pos[0] if pos else Expr("neg", (neg[0],))
    start_neg = 0 if pos else 1
    for t in pos[1:]:
        cur = Expr("add", (cur, t))
    for t in neg[start_neg:]:
        cur = Expr("sub", (cur, t))
    return cur


def _mul_factors(expr: Expr) -> list[Expr]:
    if expr.op == "mul":
        return _mul_factors(expr.args[0]) + _mul_factors(expr.args[1])
    return [expr]


def _rebuild_mul(factors: list[Expr]) -> Expr:
    if not factors:
        return Expr("one")
    cur = factors[0]
    for f in factors[1:]:
        cur = Expr("mul", (cur, f))
    return cur


def _factor_common_exp(expr: Expr) -> tuple[Expr, Expr] | None:
    """Factor a common ``exp(a)`` out of a sum/difference ``exp(a)*B - exp(a)*C``.
    Returns ``(a, remainder)`` if every term shares ``exp(a)``, else ``None``."""
    terms = _flatten_terms(expr)
    if len(terms) < 2:
        return None
    term_exps = []
    for _, t in terms:
        exps = {f.args[0] for f in _mul_factors(t) if f.op == "exp"}
        if not exps:
            return None
        term_exps.append(exps)
    common = set.intersection(*term_exps)
    if not common:
        return None
    a = min(common, key=_render)
    target = Expr("exp", (a,))
    rem_terms = []
    for s, t in terms:
        fs = _mul_factors(t)
        idx = fs.index(target)
        rest = fs[:idx] + fs[idx + 1:]
        rem_terms.append((s, _rebuild_mul(rest)))
    return a, _rebuild_sum(rem_terms)


def normalize(tree: Node, domain: str, *, distributive: bool = True) -> tuple[Expr, str]:
    """Return a conservative exp/log normal form and readable expression."""
    plan = ProofPlan([tree], domain)

    def visit(expr: Expr) -> Expr:
        args = tuple(visit(arg) for arg in expr.args)
        current = Expr(expr.op, args, expr.index)
        if current.op == "log" and current.args[0].op == "one":
            return Expr("zero")
        if current.op == "exp" and current.args[0].op == "zero":
            return Expr("one")
        if current.op in {"add", "sub", "neg"}:
            rebuilt = _rebuild_sum(_flatten_terms(current))
            if rebuilt != current:
                return visit(rebuilt)
        if current.op == "exp" and current.args[0].op == "log":
            value = current.args[0].args[0]
            if plan.nonzero_fact(value):
                return visit(value)
        if current.op == "log" and current.args[0].op == "exp":
            value = current.args[0].args[0]
            if plan.domain_fact(value, "real") or (
                domain == "principal_strip" and value.op == "var" and value.index in range(3)
            ):
                return visit(value)
        if distributive and current.op == "log":
            factored = _factor_common_exp(current.args[0])
            if factored is not None:
                a, rem = factored
                if plan.domain_fact(a, "real") and plan.domain_fact(rem, "positive"):
                    return visit(Expr("add", (a, Expr("log", (rem,)))))
        return current

    result = visit(_semantic(plan.nodes[plan.roots[0]].expression))
    return result, _render(result)


def classify_relationship(lhs: Node, rhs: Node, domain: str) -> dict[str, str]:
    """Classify identities explained by domain-justified round-trip rewrites,
    ``exp(0) = 1``, and distributive factor pulling."""
    try:
        lhs_expr, lhs_form = normalize(lhs, domain)
        rhs_expr, rhs_form = normalize(rhs, domain)
        plan = ProofPlan([lhs, rhs], domain)
    except (ValueError, IndexError) as exc:
        return {"novelty": "unexplained", "normal_form_lhs": "", "normal_form_rhs": "",
                "reason": f"Could not normalize under {domain}: {exc}"}
    known = lhs_expr == rhs_expr
    conditional = _conditional_rewrite(_semantic(plan.nodes[plan.roots[0]].expression),
                                       _semantic(plan.nodes[plan.roots[1]].expression),
                                       lhs_expr, rhs_expr)
    known = known or conditional is not None
    if conditional and lhs_expr != rhs_expr:
        reason = f"Recognized conditional exp/log cancellation ({conditional}); the domain {domain} does not establish all required conditions."
    elif lhs_expr == rhs_expr:
        reason = f"Both sides reduce to {lhs_form} using domain-justified exp/log round trips under {domain}."
    else:
        reason = f"Normal forms differ under available facts for {domain}."
    return {"novelty": "known_rewrite" if known else "unexplained",
            "normal_form_lhs": lhs_form, "normal_form_rhs": rhs_form,
            "reason": reason}


def _conditional_rewrite(lhs: Expr, rhs: Expr, lhs_nf: Expr, rhs_nf: Expr) -> str | None:
    def direct_roundtrip(expr: Expr):
        if expr.op == "exp" and expr.args[0].op == "log":
            return "exp(log(t))", expr.args[0].args[0]
        if expr.op == "log" and expr.args[0].op == "exp":
            return "log(exp(t))", expr.args[0].args[0]
        return None, None
    lkind, larg = direct_roundtrip(lhs)
    rkind, rarg = direct_roundtrip(rhs)
    if lkind and larg == rhs:
        return lkind
    if rkind and rarg == lhs:
        return rkind

    # Distributive mod-2pi factor pulling inside Log(exp(a)*B - exp(a)*C)
    for expr, other in ((lhs_nf, rhs_nf), (rhs_nf, lhs_nf)):
        if expr.op == "log":
            factored = _factor_common_exp(expr.args[0])
            if factored is not None:
                a, rem = factored
                if Expr("add", (a, Expr("log", (rem,)))) == other or _rebuild_sum(_flatten_terms(Expr("add", (a, Expr("log", (rem,)))))) == _rebuild_sum(_flatten_terms(other)):
                    return "log(exp(a)*B - exp(a)*C) = a + log(B - C) (mod 2pi*i)"

    def cancellation(expr):
        if expr.op != "sub":
            return None, None
        left, right = expr.args
        if left.op == "exp" and left.args[0].op == "log" and right.op == "log" and right.args[0].op == "exp":
            t1, t2 = left.args[0].args[0], right.args[0].args[0]
            return "exp(log(t))-log(exp(t))", t1 if t1 == t2 else None
        return None, None
    for expr, other in ((lhs, rhs_nf), (rhs, lhs_nf)):
        kind, base = cancellation(expr)
        if kind and base is not None and other.op == "zero":
            return kind
    return None


def _eval_family_expr(e, env):
    h = e[0]
    if h in ("n", "k", "x"):
        return env[h]
    if h == "c":
        return mp.mpf(e[1])
    a = [_eval_family_expr(x, env) for x in e[1:]]
    return {"exp": lambda: mp.exp(a[0]), "log": lambda: mp.log(a[0]),
            "add": lambda: a[0] + a[1], "sub": lambda: a[0] - a[1],
            "mul": lambda: a[0] * a[1], "div": lambda: a[0] / a[1],
            "pow": lambda: a[0] ** a[1]}[h]()


def _is_rational_sequence(vals: list, max_deg: int = 3) -> bool:
    """Test via linear system at 50 digits whether ``vals[k] = P(k) / Q(k)``
    for small-degree rational polynomials ``P, Q`` (Gosper hypergeometric check)."""
    m = len(vals)
    with mp.workdps(50):
        for dq in range(max_deg + 1):
            for dp in range(max_deg + 1):
                ncols = (dp + 1) + dq
                if ncols >= m - 1:
                    continue
                rows = []
                for idx, r in enumerate(vals):
                    k = mp.mpf(idx + 1)
                    row = [k ** j for j in range(dp + 1)] + [-r * (k ** j) for j in range(1, dq + 1)] + [r]
                    rows.append(row)
                # Solve A * coeffs = rhs using first ncols rows, check residuals on remaining rows.
                A = mp.matrix([row[:-1] for row in rows[:ncols]])
                b = mp.matrix([[row[-1]] for row in rows[:ncols]])
                try:
                    sol = mp.lu_solve(A, b)
                except (ZeroDivisionError, ValueError, TypeError):
                    continue
                ok = True
                for row in rows[ncols:]:
                    pred = sum(sol[j, 0] * row[j] for j in range(ncols))
                    if abs(pred - row[-1]) > mp.mpf("1e-28") * (1 + abs(row[-1])):
                        ok = False
                        break
                if ok:
                    return True
    return False


def classify_family_law(law, x_val: float = 1.37) -> dict[str, object]:
    """Classify a ``family_laws.Law`` by telescoping and Gosper hypergeometric criteria."""
    with mp.workdps(50):
        telescoping = True
        for n in range(2, 10):
            try:
                fn = _eval_family_expr(law.closed, {"n": mp.mpf(n), "x": mp.mpf(x_val)})
                fn1 = _eval_family_expr(law.closed, {"n": mp.mpf(n - 1), "x": mp.mpf(x_val)})
                bn = _eval_family_expr(law.body, {"k": mp.mpf(n), "x": mp.mpf(x_val)})
            except (ZeroDivisionError, ValueError):
                telescoping = False
                break
            diff = (fn - fn1) if law.kind == "sum" else (fn / fn1 if fn1 != 0 else mp.nan)
            if mp.isnan(diff) or abs(diff - bn) > mp.mpf("1e-30") * (1 + abs(bn)):
                telescoping = False
                break

        ratios = []
        hyper_ok = True
        for k in range(1, 12):
            try:
                fk = _eval_family_expr(law.body, {"k": mp.mpf(k), "x": mp.mpf(x_val)})
                fk1 = _eval_family_expr(law.body, {"k": mp.mpf(k + 1), "x": mp.mpf(x_val)})
            except (ZeroDivisionError, ValueError):
                hyper_ok = False
                break
            if fk == 0:
                hyper_ok = False
                break
            ratios.append(fk1 / fk)
        hypergeometric = hyper_ok and _is_rational_sequence(ratios)
        if telescoping and hypergeometric:
            tag = "telescoping_hypergeometric"
        elif telescoping:
            tag = "telescoping"
        elif hypergeometric:
            tag = "hypergeometric"
        else:
            tag = "non_hypergeometric"
        return {"telescoping": telescoping, "hypergeometric": hypergeometric, "classification": tag}


# ------------------------------------------------------------------ mod-2pi structural canonicalizer (99% cancellation filter)

def _mod2pi_from_tree(tree: Node) -> Expr:
    """Convert an EML tree (expanding macro leaves like ``i`` only if non-symbolic)
    into an ``Expr`` tree, keeping ``Leaf(8)`` as atomic ``i``."""
    memo: dict[int, Expr] = {}
    stack: list[tuple[Node, bool]] = [(tree, False)]
    while stack:
        u, ready = stack.pop()
        if id(u) in memo:
            continue
        arg = log_argument(u)
        if isinstance(u, Leaf):
            if u.id == 0:
                memo[id(u)] = Expr("one")
            elif u.id in (1, 2, 3):
                memo[id(u)] = Expr("var", index=u.id - 1)
            elif u.id == 8:
                memo[id(u)] = Expr("const_i")
            else:
                memo[id(u)] = _mod2pi_from_tree(_expand_macros(u))
        elif arg is not None:
            if id(arg) in memo:
                memo[id(u)] = Expr("log", (memo[id(arg)],))
            else:
                stack.extend([(u, True), (arg, False)])
        elif isinstance(u, EML) and isinstance(u.right, Leaf) and u.right.id == 0:
            if id(u.left) in memo:
                memo[id(u)] = Expr("exp", (memo[id(u.left)],))
            else:
                stack.extend([(u, True), (u.left, False)])
        elif ready:
            assert isinstance(u, EML)
            memo[id(u)] = Expr("sub", (Expr("exp", (memo[id(u.left)],)), Expr("log", (memo[id(u.right)],))))
        else:
            assert isinstance(u, EML)
            stack.extend([(u, True), (u.right, False), (u.left, False)])
    return memo[id(tree)]


def _render_ext(expr: Expr) -> str:
    if expr.op == "const_i":
        return "i"
    if expr.op in {"K_exp", "K_prod", "K_pull"}:
        return f"{expr.op}({', '.join(_render_ext(a) for a in expr.args)})"
    if expr.op in ("one", "zero", "var", "exp", "log", "neg", "add", "sub", "mul", "div"):
        if expr.op == "one":
            return "1"
        if expr.op == "zero":
            return "0"
        if expr.op == "var":
            return ("x", "y", "z")[expr.index]
        if expr.op in {"exp", "log", "neg"}:
            return f"{expr.op}({_render_ext(expr.args[0])})"
        sym = {"add": "+", "sub": "-", "mul": "*", "div": "/"}[expr.op]
        return f"({_render_ext(expr.args[0])} {sym} {_render_ext(expr.args[1])})"
    return f"eml({_render_ext(expr.args[0])}, {_render_ext(expr.args[1])})"


def _split_exp_sum(expr: Expr) -> Expr:
    """Rewrite ``exp(a + b) -> exp(a) * exp(b)``, ``exp(a - b) -> exp(a) * exp(-b)``,
    ``exp(-a) -> 1/exp(a)`` so common ``exp`` factors surface for ``Log`` pulling."""
    terms = _flatten_terms(expr)
    if len(terms) <= 1 and (not terms or terms[0][0] > 0):
        return Expr("exp", (expr,))
    factors: list[Expr] = []
    for sgn, t in terms:
        if t.op == "log":
            f = t.args[0]
            factors.append(f if sgn > 0 else Expr("div", (Expr("one"), f)))
        else:
            arg = t if sgn > 0 else Expr("neg", (t,))
            factors.append(Expr("exp", (arg,)))
    factors.sort(key=_render_ext)
    return _rebuild_mul(factors)


def _flatten_mul_powers(expr: Expr) -> dict[Expr, int]:
    """Flatten ``mul`` and ``div`` into ``{base: exponent}``."""
    powers: dict[Expr, int] = {}

    def add_pow(e: Expr, sgn: int) -> None:
        if e.op == "one":
            return
        if e.op == "mul":
            add_pow(e.args[0], sgn)
            add_pow(e.args[1], sgn)
        elif e.op == "div":
            add_pow(e.args[0], sgn)
            add_pow(e.args[1], -sgn)
        else:
            powers[e] = powers.get(e, 0) + sgn

    add_pow(expr, 1)
    return {k: v for k, v in powers.items() if v != 0}


def _rebuild_mul_powers(powers: dict[Expr, int]) -> Expr:
    if not powers:
        return Expr("one")
    num, den = [], []
    for k, exp in sorted(powers.items(), key=lambda kv: _render_ext(kv[0])):
        if exp > 0:
            num.extend([k] * exp)
        else:
            den.extend([k] * (-exp))
    n_expr = _rebuild_mul(num)
    if not den:
        return n_expr
    return Expr("div", (n_expr, _rebuild_mul(den)))


def _rebuild_sum_sorted(terms: list[tuple[int, Expr]]) -> Expr:
    counts: dict[Expr, int] = {}
    for s, t in terms:
        counts[t] = counts.get(t, 0) + s
    pos, neg = [], []
    for t, c in sorted(counts.items(), key=lambda kv: _render_ext(kv[0])):
        if c > 0:
            pos.extend([t] * c)
        elif c < 0:
            neg.extend([t] * (-c))
    if not pos and not neg:
        return Expr("zero")
    cur = pos[0] if pos else Expr("neg", (neg[0],))
    start_neg = 0 if pos else 1
    for t in pos[1:]:
        cur = Expr("add", (cur, t))
    for t in neg[start_neg:]:
        cur = Expr("sub", (cur, t))
    return cur


def _factor_common_exp_ext(expr: Expr) -> tuple[Expr, Expr] | None:
    """Factor a common ``exp(a)`` out of ``mul`` or ``div`` numerators in a sum."""
    terms = _flatten_terms(expr)
    if len(terms) < 2:
        return None
    term_exps = []
    term_pows = []
    for _, t in terms:
        pows = _flatten_mul_powers(t)
        exps = {f.args[0] for f, p in pows.items() if p > 0 and f.op == "exp"}
        if not exps:
            return None
        term_exps.append(exps)
        term_pows.append(pows)
    common = set.intersection(*term_exps)
    if not common:
        return None
    a = min(common, key=_render_ext)
    target = Expr("exp", (a,))
    rem_terms = []
    for (s, _), pows in zip(terms, term_pows):
        new_pows = dict(pows)
        new_pows[target] -= 1
        if new_pows[target] == 0:
            del new_pows[target]
        rem_terms.append((s, _rebuild_mul_powers(new_pows)))
    return a, _rebuild_sum_sorted(rem_terms)


def _norm_mod2pi(expr: Expr) -> Expr:
    """Normalize modulo ``exp(Log u) = u``, ``Log(exp u) = u (mod 2pi*i)``,
    ``exp(0) = 1``, ``Log(1) = 0``, ``Log(A*B) = Log(A) + Log(B) (mod 2pi*i)``,
    and distributive common-factor pulling inside ``Log``."""
    memo: dict[Expr, Expr] = {}

    def visit(e: Expr) -> Expr:
        if e in memo:
            return memo[e]
        args = tuple(visit(a) for a in e.args)
        cur = Expr(e.op, args, e.index)
        if cur.op == "log" and cur.args[0].op == "one":
            res = Expr("zero")
        elif cur.op == "exp" and cur.args[0].op == "zero":
            res = Expr("one")
        elif cur.op == "exp" and cur.args[0].op == "log":
            res = visit(cur.args[0].args[0])
        elif cur.op == "log" and cur.args[0].op == "exp":
            res = visit(cur.args[0].args[0])
        elif cur.op in {"add", "sub", "neg"}:
            rebuilt = _rebuild_sum_sorted(_flatten_terms(cur))
            res = cur if rebuilt == cur else visit(rebuilt)
        elif cur.op in {"mul", "div"}:
            rebuilt = _rebuild_mul_powers(_flatten_mul_powers(cur))
            res = cur if rebuilt == cur else visit(rebuilt)
        elif cur.op == "exp" and cur.args[0].op in {"add", "sub", "neg"}:
            split = _split_exp_sum(cur.args[0])
            res = cur if split == cur else visit(split)
        elif cur.op == "log" and cur.args[0].op in {"mul", "div"}:
            # mod 2*pi*i: log(A * B) = log(A) + log(B), log(A / B) = log(A) - log(B)
            pows = _flatten_mul_powers(cur.args[0])
            terms = [(sgn, Expr("log", (base,))) for base, sgn in pows.items()]
            res = visit(_rebuild_sum_sorted(terms))
        elif cur.op == "log":
            # Pull common exp(a) factor out of Log(exp(a)*B - exp(a)*C) -> a + Log(B - C)
            factored = _factor_common_exp_ext(cur.args[0])
            if factored is not None:
                a, rem = factored
                res = visit(Expr("add", (a, Expr("log", (rem,)))))
            else:
                res = cur
        else:
            res = cur
        memo[e] = res
        return res

    return visit(expr)


def canonical_mod2pi(tree: Node) -> tuple[Expr, str]:
    """Return ``(expr, rendered)`` canonical form modulo ``2*pi*i`` cancellation."""
    e = _norm_mod2pi(_mod2pi_from_tree(tree))
    return e, _render_ext(e)


def classify_rule_value(lhs: Node, rhs: Node, label: str = "generic") -> dict[str, object]:
    """Separate the ~99% cancellation clutter from genuinely distinct rules.

    Tiers:
    - ``"useless_global_cancellation"``: collapses modulo ``2*pi*i`` and holds globally;
    - ``"sector_cancellation"``: collapses modulo ``2*pi*i``, value is its exact non-global domain;
    - ``"non_cancellation"``: survives full exp/Log/distributive normalization.
    """
    le, ls = canonical_mod2pi(lhs)
    re, rs = canonical_mod2pi(rhs)
    collapses = (le == re)
    if not collapses:
        tier = "non_cancellation"
    elif label == "global":
        tier = "useless_global_cancellation"
    else:
        tier = "sector_cancellation"
    return {
        "tier": tier,
        "collapses_mod2pi": collapses,
        "lhs_norm": ls,
        "rhs_norm": rs,
        "label": label,
    }


def is_trivial_cancellation(lhs: Node, rhs: Node) -> bool:
    """Fast pre-verification screen: True when ``lhs`` and ``rhs`` collapse identically
    under exp/Log cancellation + distributive factor pulling modulo ``2*pi*i``."""
    return canonical_mod2pi(lhs)[0] == canonical_mod2pi(rhs)[0]


def canonical_with_unwinding(tree: Node) -> tuple[Expr, dict[Expr, int], list[Expr]]:
    """Reduce ``tree`` modulo ``exp(Log u) = u`` while tracking exact symbolic
    unwinding integers ``K(w) = ceil((Im(w) - pi)/(2*pi))`` and product branch
    defects ``W_mul(A, B)`` so ``tree == core + 2*pi*i * sum(c * K(w))``.

    Returns ``(core_expr, unwinding_coeffs, log_guards)``.
    """
    raw = _mod2pi_from_tree(tree)
    k_terms: dict[Expr, int] = {}
    guards: list[Expr] = []

    def add_k(key: Expr, coeff: int) -> None:
        if coeff:
            k_terms[key] = k_terms.get(key, 0) + coeff
            if k_terms[key] == 0:
                del k_terms[key]

    def visit(e: Expr, sign_ctx: int = 1) -> Expr:
        # Handle log(exp(w)) and exp(arg) BEFORE splitting sums inside exp
        if e.op == "log":
            inner = visit(e.args[0], sign_ctx)
            guards.append(inner)
            if inner.op == "one":
                return Expr("zero")
            if inner.op == "exp":
                w = inner.args[0]
                add_k(Expr("K_exp", (w,)), -sign_ctx)
                return w
            if inner.op in {"mul", "div"}:
                pows = _flatten_mul_powers(inner)
                add_k(Expr("K_prod", (inner,)), -sign_ctx)
                terms = [(sgn, Expr("log", (base,))) for base, sgn in pows.items()]
                return visit(_rebuild_sum_sorted(terms), sign_ctx)
            factored = _factor_common_exp_ext(inner)
            if factored is not None:
                a, rem = factored
                add_k(Expr("K_pull", (a, rem)), -sign_ctx)
                return visit(Expr("add", (a, Expr("log", (rem,)))), sign_ctx)
            return Expr("log", (inner,))
        if e.op == "exp":
            # exp(w + 2*pi*i*k) == exp(w): discard unwinding defects strictly inside exp(...)
            snap = dict(k_terms)
            inner = visit(e.args[0], sign_ctx)
            k_terms.clear()
            k_terms.update(snap)
            if inner.op == "zero":
                return Expr("one")
            if inner.op == "log":
                return inner.args[0]
            if inner.op in {"add", "sub", "neg"}:
                split = _split_exp_sum(inner)
                return split if split == Expr("exp", (inner,)) else visit(split, sign_ctx)
            return Expr("exp", (inner,))
        args = tuple(visit(a, sign_ctx) for a in e.args)
        cur = Expr(e.op, args, e.index)
        if cur.op in {"add", "sub", "neg"}:
            rebuilt = _rebuild_sum_sorted(_flatten_terms(cur))
            return cur if rebuilt == cur else visit(rebuilt, sign_ctx)
        if cur.op in {"mul", "div"}:
            rebuilt = _rebuild_mul_powers(_flatten_mul_powers(cur))
            return cur if rebuilt == cur else visit(rebuilt, sign_ctx)
        return cur

    # Track sign through top-level subtraction/negation via a clean recursive pass
    def eval_with_sign(e: Expr, sgn: int) -> Expr:
        if e.op == "sub":
            a = eval_with_sign(e.args[0], sgn)
            b = eval_with_sign(e.args[1], -sgn)
            return _rebuild_sum_sorted(_flatten_terms(Expr("sub", (a, b))))
        if e.op == "add":
            a = eval_with_sign(e.args[0], sgn)
            b = eval_with_sign(e.args[1], sgn)
            return _rebuild_sum_sorted(_flatten_terms(Expr("add", (a, b))))
        if e.op == "neg":
            a = eval_with_sign(e.args[0], -sgn)
            return _rebuild_sum_sorted(_flatten_terms(Expr("neg", (a,))))
        return visit(e, sgn)

    core = _norm_mod2pi(eval_with_sign(raw, 1))
    return core, k_terms, guards


def analyze_mod2pi_cancellation(lhs: Node, rhs: Node) -> dict[str, object]:
    """Symbolically dissect a Log cancellation modulo ``2*pi*i``.

    Computes ``core(lhs)``, ``core(rhs)``, and the exact unwinding defect
    ``Delta_K = K(lhs) - K(rhs)`` such that ``lhs == rhs`` iff ``Delta_K == 0``
    (plus ``Log`` nonzero guards).  If ``core(lhs) == core(rhs)`` and ``Delta_K``
    vanishes identically after cancellation, the rule is ``redundant_global``.
    """
    lc, lk, lg = canonical_with_unwinding(lhs)
    rc, rk, rg = canonical_with_unwinding(rhs)
    delta_k: dict[Expr, int] = dict(lk)
    for term, coeff in rk.items():
        delta_k[term] = delta_k.get(term, 0) - coeff
        if delta_k[term] == 0:
            del delta_k[term]
    same_core = (lc == rc)
    if not same_core:
        kind = "non_cancellation"
    elif not delta_k:
        kind = "redundant_global"
    else:
        kind = "sector_log_cancellation"
    defect_str = " + ".join(
        f"{c}*{t.op}({_render_ext(t.args[0])})" for t, c in sorted(delta_k.items(), key=lambda kv: _render_ext(kv[0]))
    ) or "0"
    return {
        "classification": kind,
        "is_log_cancellation": same_core,
        "core_lhs": _render_ext(lc),
        "core_rhs": _render_ext(rc),
        "delta_k_terms": len(delta_k),
        "delta_k": defect_str,
        "guard_count": len(lg) + len(rg),
    }
