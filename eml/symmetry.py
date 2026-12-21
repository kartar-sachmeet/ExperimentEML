"""Symmetries of the EML operator and of its laws (Exp 8 symmetry thread).

Three layers:

1. **The operator.**  ``eml(a, b) = exp(a) - Log(b)`` has
   * left-slot periodicity ``a -> a + 2*pi*i*n`` (exact);
   * right-slot translation covariance ``eml(a, b*exp(-t)) = eml(a, b) + t``,
     exact for real ``t``; for complex ``t`` it holds up to ``2*pi*i*K``
     where ``K`` is the unwinding number of ``Arg b - Im t``;
   * complex conjugation: ``eml(conj a, conj b) = conj eml(a, b)`` off the
     negative real axis and ``conj eml(a, b) - 2*pi*i`` on it.  On whole trees
     ``T(conj z) = conj T_low(z)`` with no exception, where ``T_low`` uses the
     other closed branch ``Log_low`` (``Arg`` in ``[-pi, pi)``), which is the
     ``flip`` mode of :meth:`eml.circuit.Circuit.evaluate_ball`;
   * the exp/Log swap ``dml(a, b) = Log a - exp b = -eml(b, a)`` (the paper's
     "-EML" variant).
   Lean: ``lean/EML/Symmetry.lean``.

2. **The law set.**  Tree maps (variable renaming, structural mirror,
   substitutions ``x -> exp x`` / ``x -> L x``, specialisations) applied to a
   rule basis; each image is re-judged by the Exp 8 filter chain
   (``eml.laws.judge``) and tested for derivability (``eml.ruler``).
   Conjugation acts on values, not trees: it is measured by evaluating every
   rule with the other branch (``{1,x,y}``) or with ``i -> -i`` (``{1,x,i}``).

3. **Continuous groups.**  Local and global covariance of small trees under
   ``U(1)`` (``z -> e^{i theta} z``), the diagonal ``U(1)`` on ``(x, y)`` and
   ``SO(2)`` on real pairs, by exhaustive enumeration (``eml.lawlib``).

All numerical results are probe evidence; only the Lean file is proof.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

import numpy as np

from eml.canonical import deserialize, serialize
from eml.circuit import Circuit
from eml.tree import EML, Leaf, Node, internal_count, one, pretty

X, Y = Leaf(1), Leaf(2)
VARS = (1, 2, 3)
PREC = 160


# ====================================================================== trees

def L(t: Node) -> Node:
    """The log template ``eml(1, eml(eml(1, t), 1))``."""
    return EML(one(), EML(EML(one(), t), one()))


def E(t: Node) -> Node:
    return EML(t, one())


def subst(t: Node, mapping: dict) -> Node:
    """Simultaneous substitution of leaf ids (``{leaf_id: tree}``)."""
    if isinstance(t, Leaf):
        return mapping.get(t.id, t)
    return EML(subst(t.left, mapping), subst(t.right, mapping))


def mirror(t: Node) -> Node:
    """Swap the two children at every node."""
    if isinstance(t, Leaf):
        return t
    return EML(mirror(t.right), mirror(t.left))


def leaf_ids(t: Node) -> set:
    if isinstance(t, Leaf):
        return {t.id}
    return leaf_ids(t.left) | leaf_ids(t.right)


TRANSFORMS = {
    "swap_xy": lambda t: subst(t, {1: Y, 2: X}),
    "mirror": mirror,
    "exp_x": lambda t: subst(t, {1: E(X)}),
    "exp_y": lambda t: subst(t, {2: E(Y)}),
    "exp_xy": lambda t: subst(t, {1: E(X), 2: E(Y)}),
    "log_x": lambda t: subst(t, {1: L(X)}),
    "log_y": lambda t: subst(t, {2: L(Y)}),
    "log_xy": lambda t: subst(t, {1: L(X), 2: L(Y)}),
    "exp_then_log_x": lambda t: subst(t, {1: E(L(X))}),     # sigma_L after sigma_exp
    "log_then_exp_x": lambda t: subst(t, {1: L(E(X))}),     # sigma_exp after sigma_L
    "diag_y_to_x": lambda t: subst(t, {2: X}),
    "y_to_1": lambda t: subst(t, {2: one()}),
}


def canonical_rule(lhs: Node, rhs: Node) -> bytes:
    """A key for ``lhs = rhs`` up to orientation and renaming of x, y, z."""
    best = None
    for perm in itertools.permutations(VARS):
        m = {v: Leaf(p) for v, p in zip(VARS, perm)}
        a, b = serialize(subst(lhs, m)), serialize(subst(rhs, m))
        key = min(a + b"|" + b, b + b"|" + a)
        best = key if best is None or key < best else best
    return best


# ====================================================================== balls

def ball(tree: Node, env: dict | None = None, prec: int = PREC, flip: bool = False):
    """``(acb value, number of cut sites)`` of ``tree``; ``env`` maps leaf ids
    to numbers.  ``flip`` evaluates with ``Log_low`` (the other closed branch)
    at every site.  Raises ``ZeroDivisionError`` on a log of (a ball around) 0."""
    c = Circuit()
    root = c.from_tree(tree)
    vals, sites = c.evaluate_ball(prec, env or {}, flip=flip)
    return vals[root], len(sites)


def conj(v, prec: int = PREC):
    """Exact conjugate (built at ``prec`` so flint does not round to 53 bits)."""
    from flint import acb
    return _arith(lambda: acb(v.real, -v.imag), 2 * prec)


def verdict(u, v, prec: int = PREC) -> str:
    """``equal`` / ``differ`` / ``unknown`` for two enclosures."""
    from flint import ctx
    old = ctx.prec
    ctx.prec = prec
    try:
        if not (u.is_finite() and v.is_finite()):
            return "unknown"
        d = u - v
        if not d.contains(0):
            return "differ"
        scale = 1 + float(abs(v).mid())
        return "equal" if float(d.rad()) < 2.0 ** (-prec // 2) * scale else "unknown"
    finally:
        ctx.prec = old


def to_complex(v) -> complex:
    return complex(float(v.real.mid()), float(v.imag.mid()))


def two_pi_i(prec: int = PREC):
    from flint import acb, arb, ctx
    old = ctx.prec
    ctx.prec = prec
    try:
        return acb(0, 2 * arb.pi())
    finally:
        ctx.prec = old


def _arith(f, prec=PREC):
    from flint import ctx
    old = ctx.prec
    ctx.prec = prec
    try:
        return f()
    finally:
        ctx.prec = old


# ====================================================================== 1. operator

def eml_ball(a, b, low: bool = False, prec: int = PREC):
    """``exp a - Log b`` on acb values; ``low`` uses ``Log_low``."""
    from flint import acb, arb

    def f():
        if low and b.imag.contains(0) and b.real < 0:
            lb = (-b).log() - acb(0, arb.pi())
        else:
            lb = b.log()
        return a.exp() - lb
    return _arith(f, prec)


def dml_ball(a, b, prec: int = PREC):
    """The exp/Log swap ``Log a - exp b``."""
    return _arith(lambda: a.log() - b.exp(), prec)


def _acb(z: complex):
    from flint import acb
    return acb(z.real, z.imag)


def operator_checks(n: int = 400, seed: int = 8) -> dict:
    """Pointwise operator symmetries on random complex points, on exact
    negative reals (the cut) and on real inputs.  Counts per check."""
    rng = np.random.default_rng(seed)
    out: dict = {}
    pts = [(complex(*rng.normal(0, 2, 2)), complex(*rng.normal(0, 2, 2))) for _ in range(n)]
    cut = [(complex(*rng.normal(0, 2, 2)), complex(-rng.uniform(0.05, 6), 0.0))
           for _ in range(n // 4)]
    tpi = two_pi_i()

    def tally(name, ok):
        d = out.setdefault(name, {"equal": 0, "differ": 0, "unknown": 0})
        d[ok] += 1

    for a, b in pts:
        A, B = _acb(a), _acb(b)
        tally("conj_off_cut", verdict(eml_ball(conj(A), conj(B)), conj(eml_ball(A, B))))
        k = int(rng.integers(-3, 4))
        tally("periodic_left", verdict(eml_ball(_arith(lambda: A + k * tpi), B), eml_ball(A, B)))
        t = float(rng.normal(0, 2))
        Bt = _arith(lambda: B * _acb(complex(-t)).exp())
        tally("right_translate_real", verdict(eml_ball(A, Bt), _arith(lambda: eml_ball(A, B) + t)))
        tc = complex(*rng.normal(0, 2, 2))
        Btc = _arith(lambda: B * _acb(-tc).exp())
        th = math.atan2(b.imag, b.real) - tc.imag      # unwinding prediction
        K = math.floor((math.pi - th) / (2 * math.pi))  # th + 2 pi K in (-pi, pi]
        pred = _arith(lambda: eml_ball(A, B) + _acb(tc) - K * tpi)
        tally("right_translate_complex_unwound", verdict(eml_ball(A, Btc), pred))
        tally("right_translate_complex_naive",
              verdict(eml_ball(A, Btc), _arith(lambda: eml_ball(A, B) + _acb(tc))))
        tally("dml_is_neg_swapped_eml",
              verdict(dml_ball(A, B), _arith(lambda: -eml_ball(B, A))))
        tally("low_branch_equals_principal_off_cut", verdict(eml_ball(A, B, low=True), eml_ball(A, B)))
    for a, b in cut:
        A, B = _acb(a), _acb(b)
        lhs, rhs = eml_ball(conj(A), conj(B)), conj(eml_ball(A, B))
        tally("conj_on_cut_naive", verdict(lhs, rhs))
        tally("conj_on_cut_minus_2pi_i", verdict(lhs, _arith(lambda: rhs - tpi)))
        tally("conj_on_cut_via_low_branch", verdict(lhs, conj(eml_ball(A, B, low=True))))
    return out


def random_tree(rng, n: int, leaves=(0, 1)) -> Node:
    if n == 0:
        return Leaf(int(rng.choice(leaves)))
    k = int(rng.integers(0, n))
    return EML(random_tree(rng, k, leaves), random_tree(rng, n - 1 - k, leaves))


def tree_conj_checks(n_trees: int = 300, size: int = 7, seed: int = 9) -> dict:
    """``T(conj z) = conj T_low(z)`` (Lean ``eval_conj``) and how often the
    naive ``T(conj z) = conj T(z)`` fails, on random one-variable trees at
    generic, real and imaginary points."""
    rng = np.random.default_rng(seed)
    res = {kind: {"evaluated": 0, "theorem_equal": 0, "theorem_differ": 0, "theorem_unknown": 0,
                  "naive_equal": 0, "naive_differ": 0, "naive_unknown": 0,
                  "with_cut_sites": 0}
           for kind in ("generic", "real", "imag")}
    for _ in range(n_trees):
        t = random_tree(rng, int(rng.integers(1, size + 1)))
        for kind in res:
            r = rng.normal(0, 2, 2)
            z = {"generic": complex(*r), "real": complex(r[0], 0), "imag": complex(0, r[0])}[kind]
            try:
                v_conj, _ = ball(t, {1: z.conjugate()})
                v, s = ball(t, {1: z})
                v_low, _ = ball(t, {1: z}, flip=True)
            except (ZeroDivisionError, ValueError):
                continue
            if not (v_conj.is_finite() and v.is_finite() and v_low.is_finite()):
                continue
            d = res[kind]
            d["evaluated"] += 1
            d["with_cut_sites"] += s > 0
            d["theorem_" + verdict(v_conj, conj(v_low))] += 1
            d["naive_" + verdict(v_conj, conj(v))] += 1
    return res


def dual_constant_sets(max_n: int = 9, prec: int = 120) -> dict:
    """Distinct constants (leaf 1 only) per size for ``eml`` and for the
    exp/Log swap ``dml``, and how many values the two share (rounded to
    ``1e-20``); evaluation by Arb with the principal branch."""
    def build(op):
        levels = [[_acb(1)]]
        seen_all = {}
        for n in range(1, max_n + 1):
            vals = {}
            for k in range(n):
                for a in levels[k]:
                    for b in levels[n - 1 - k]:
                        try:
                            v = op(a, b)
                        except (ZeroDivisionError, ValueError):
                            continue
                        if not v.is_finite() or float(v.rad()) > 1e-25 or abs(to_complex(v)) > 1e12:
                            continue
                        z = to_complex(v)
                        key = (round(z.real, 12), round(z.imag, 12))
                        if key not in seen_all and key not in vals:
                            vals[key] = v
            for kk in vals:
                seen_all[kk] = n
            levels.append(list(vals.values()))
        return levels, seen_all

    def safe_eml(a, b):
        if b.contains(0):
            raise ZeroDivisionError
        return eml_ball(a, b, prec=prec)

    def safe_dml(a, b):
        if a.contains(0):
            raise ZeroDivisionError
        return dml_ball(a, b, prec=prec)

    le, se = build(safe_eml)
    ld, sd = build(safe_dml)
    shared = set(se) & set(sd)
    neg_e = {(-k[0], -k[1]) for k in se}
    return {
        "max_size": max_n,
        "eml_new_values_per_size": [len(x) for x in le[1:]],
        "dml_new_values_per_size": [len(x) for x in ld[1:]],
        "shared_values": len(shared),
        "dml_values_that_are_negated_eml_values": len(set(sd) & neg_e),
        "examples_shared": sorted(shared, key=lambda k: (max(se[k], sd[k]), k))[:8],
        "eml_e_size": se.get((round(math.e, 12), 0.0)),
        "dml_minus_e_size": sd.get((round(-math.e, 12), 0.0)),
    }


# ====================================================================== 2. law set

@dataclass
class RuleRec:
    lhs: Node
    rhs: Node
    holds: tuple
    name: str
    mod2pi: bool
    label: str
    record: dict


def load_rules(path, live_only: bool = True) -> list[RuleRec]:
    """Rules of a rulebook; by default only live ones (``eml.rulebook.live``:
    current verifier stamp, positive grade).  ``live_only=False`` returns
    every record, refuted and stale ones included, for audits."""
    from eml import rulebook
    out = []
    for r in (rulebook.live(path) if live_only else rulebook.load(path)):
        out.append(RuleRec(deserialize(bytes.fromhex(r["lhs_hex"])),
                           deserialize(bytes.fromhex(r["rhs_hex"])),
                           tuple(r["holds"]), r["name"], bool(r.get("mod2pi")),
                           r["label"], r))
    return out


def stratum_points(strata, n_random: int = 6, seed: int = 31) -> dict:
    """Main + held-out probes of each stratum, plus ``n_random`` draws."""
    from eml.lawlib import Points, STRATA, sample
    pts = Points.default()
    out = {}
    for s in strata:
        cols = np.concatenate([pts.cols([s]), pts.cols([s], "hold")])
        xs, ys = list(pts.x[cols]), list(pts.y[cols])
        rng = np.random.default_rng(seed + STRATA.index(s))
        xs += list(sample(s, rng, n_random))
        ys += list(sample(s, rng, n_random))
        out[s] = list(zip(xs, ys))
    return out


def _side_values(t: Node, env: dict, flip: bool):
    try:
        v, _ = ball(t, env, flip=flip)
        return v if v.is_finite() else None
    except (ZeroDivisionError, ValueError):
        return None


def law_status(lhs, rhs, points, env_fn, flip=False) -> dict:
    """Counts of equal / differ / unknown / unevaluable over ``points``."""
    c = {"equal": 0, "differ": 0, "unknown": 0, "unevaluable": 0}
    for p in points:
        env = env_fn(p)
        a, b = _side_values(lhs, env, flip), _side_values(rhs, env, flip)
        if a is None or b is None:
            c["unevaluable"] += 1
        else:
            c[verdict(a, b)] += 1
    return c


def conj_action_xy(rules: list[RuleRec], n_random: int = 6) -> dict:
    """Conjugation on ``{1,x,y}`` laws: does each rule hold with ``Log_low``
    on its claimed strata, and does ``T(conj z) = conj T_low(z)`` hold for
    every side at every probe (the Lean theorem, checked numerically)?"""
    from eml.lawlib import STRATA
    pts = stratum_points(STRATA, n_random)
    per_rule, theorem = [], {"equal": 0, "differ": 0, "unknown": 0}
    no_claim = [r.name for r in rules if not r.holds]
    for r in rules:
        if not r.holds:             # refuted: nothing claimed, nothing verified
            continue
        ok_low = True
        detail = {}
        for s in r.holds:
            env_fn = lambda p: {1: p[0], 2: p[1]}
            st_low = law_status(r.lhs, r.rhs, pts[s], env_fn, flip=True)
            st_pr = law_status(r.lhs, r.rhs, pts[s], env_fn, flip=False)
            detail[s] = {"principal": st_pr, "low": st_low}
            # success needs a conclusive probe, not just no difference
            ok_low &= st_low["differ"] == 0 and st_low["equal"] > 0
            for t in (r.lhs, r.rhs):
                for p in pts[s][:4]:
                    a = _side_values(t, {1: p[0].conjugate(), 2: p[1].conjugate()}, False)
                    b = _side_values(t, {1: p[0], 2: p[1]}, True)
                    if a is None or b is None:
                        continue
                    theorem[verdict(a, conj(b))] += 1
        per_rule.append({"name": r.name, "holds_with_low_branch": ok_low, "strata": detail})
    return {"rules": len(rules), "no_claimed_strata": no_claim,
            "hold_with_low_branch_on_all_claimed_strata": sum(p["holds_with_low_branch"] for p in per_rule),
            "eval_conj_checks": theorem,
            "failures": [p for p in per_rule if not p["holds_with_low_branch"]]}


def lean_row(r: RuleRec) -> dict:
    """``lean_status`` / ``lean_exp_status`` of a rule, from the exact-tree
    binding of its own trees only (``eml.rulebook.lean_fields``), never the
    stored statuses."""
    from eml import rulebook
    f = rulebook.lean_fields(dict(r.record, lhs_hex=serialize(r.lhs).hex(),
                                  rhs_hex=serialize(r.rhs).hex()))
    return {"lean_status": f["lean_status"], "lean_exp_status": f["lean_exp_status"]}


def conj_action_xi(rules: list[RuleRec], n_random: int = 4) -> dict:
    """Conjugation on ``{1,x,i}`` laws maps the constant ``i`` to ``-i``:
    which rules still hold on every claimed stratum with ``i -> -i``?

    A rule that already fails with ``+i`` at some probe of a claimed stratum
    (Arb, branch-exact sites) is reported under ``unsound_with_plus_i`` and
    left out of the invariance count.  So is a rule with a claimed stratum
    where no probe was conclusive (``inconclusive``): zero differences
    among unevaluable probes are not evidence."""
    from eml import rulebook
    from eml.lawlib import STRATA
    pts = stratum_points(STRATA, n_random)
    by_label: dict = {}
    survivors, failures, unsound, low_fail, no_claim, inconclusive = 0, [], [], 0, [], []
    for r in rules:
        if not r.holds:             # refuted: nothing claimed, so not sound
            no_claim.append({"name": r.name, "lhs": pretty(r.lhs), "rhs": pretty(r.rhs),
                             "label": r.label})
            continue
        ok, bad_strata, bad_plus, unsure = True, [], [], []
        for s in r.holds:
            st_i = law_status(r.lhs, r.rhs, pts[s], lambda p: {1: p[0], 8: 1j})
            if st_i["differ"]:
                bad_plus.append(s)
            elif not st_i["equal"]:
                unsure.append(s)
            st = law_status(r.lhs, r.rhs, pts[s], lambda p: {1: p[0], 8: -1j})
            if st["differ"] or not st["equal"]:
                ok = False
                bad_strata.append(s)
            # law_conj_iff: with -i and the other branch it must hold again
            st_low = law_status(r.lhs, r.rhs, pts[s], lambda p: {1: p[0], 8: -1j}, flip=True)
            low_fail += bool(st_low["differ"]) and s not in bad_plus
        rec = {"name": r.name, "lhs": pretty(r.lhs), "rhs": pretty(r.rhs), "holds": list(r.holds),
               **lean_row(r)}
        if bad_plus:
            unsound.append(dict(rec, fails_with_plus_i=bad_plus))
            continue
        if unsure:
            inconclusive.append(dict(rec, no_conclusive_probe=unsure))
            continue
        survivors += ok
        d = by_label.setdefault(r.label, [0, 0])
        d[0] += ok
        d[1] += 1
        if not ok:
            failures.append(dict(rec, fails_with_minus_i=bad_strata))
    return {"rules": len(rules),
            "sound_at_probes": len(rules) - len(unsound) - len(no_claim) - len(inconclusive),
            "no_claimed_strata": no_claim, "inconclusive": inconclusive,
            "invariant_under_i_to_minus_i": survivors,
            "by_label": {k: {"invariant": v[0], "total": v[1]} for k, v in by_label.items()},
            "unsound_with_plus_i": unsound,
            "rule_strata_failing_with_minus_i_and_low_branch": low_fail,
            "failures": failures}


def _judge_one(args):
    from eml import laws
    lhs, rhs = args
    idn = laws.judge(lhs, rhs)
    return idn.holds, idn.fails, idn.mod2pi, idn.label


def transform_images(rules: list[RuleRec], names=None, workers: int | None = None) -> list[dict]:
    """Apply each tree map to every rule; judge each image with the Exp 8
    filter chain.  Returns one record per (transform, rule)."""
    import multiprocessing as mp
    names = names or list(TRANSFORMS)
    basis = {canonical_rule(r.lhs, r.rhs): r.name for r in rules}
    recs, jobs = [], []
    for tn in names:
        f = TRANSFORMS[tn]
        for r in rules:
            a, b = f(r.lhs), f(r.rhs)
            rec = {"transform": tn, "rule": r.name, "label": r.label, "holds": list(r.holds),
                   "lhs": a, "rhs": b}
            if a == b:
                rec["kind"] = "trivial"
            elif (a, b) == (r.lhs, r.rhs):
                rec["kind"] = "fixed"
            else:
                key = canonical_rule(a, b)
                rec["basis_match"] = basis.get(key)
                if key == canonical_rule(r.lhs, r.rhs):
                    rec["kind"] = "fixed_up_to_renaming"
                else:
                    rec["kind"] = "judge"
                    jobs.append(len(recs))
            recs.append(rec)
    args = [(recs[k]["lhs"], recs[k]["rhs"]) for k in jobs]
    if workers == 1:
        res = [_judge_one(a) for a in args]
    else:
        with mp.get_context("fork").Pool(workers) as pool:
            res = pool.map(_judge_one, args, chunksize=4)
    for k, (h, f, m, lab) in zip(jobs, res):
        recs[k].update(image_holds=list(h), image_fails=list(f), image_mod2pi=m, image_label=lab)
    return recs


def derivability(recs: list[dict], rules: list[RuleRec], budget=None, workers=None) -> None:
    """Mark each judged, alive image ``derivable`` from the basis (within
    ``budget``) on its own stratum profile."""
    from eml import ruler
    from eml.lawlib import Points
    budget = budget or ruler.Budget()
    rs = [ruler.rule_from_record(r.record, name=r.name) for r in rules]
    idx = [k for k, r in enumerate(recs) if r.get("image_holds")]
    jobs = [(recs[k]["lhs"], recs[k]["rhs"], tuple(recs[k]["image_holds"]), -1, None) for k in idx]
    res = ruler.derivable_all(jobs, rs, budget, Points.default(), workers)
    for k, (ok, st) in zip(idx, res):
        recs[k]["derivable"] = bool(ok)
        recs[k]["stop"] = st.stop


# ====================================================================== 3. continuous groups

def _points(x, y=None):
    from eml.lawlib import Points
    x = np.asarray(x, complex)
    y = x.copy() if y is None else np.asarray(y, complex)
    return Points(x, y, {"all": slice(0, len(x))}, {"all": slice(0, 0)})


BASE = np.array([0.73 + 0.41j, -0.37 + 1.12j, 1.38 - 0.62j, -0.91 - 0.83j,
                 0.52 + 1.71j, 1.94 + 0.27j])
BASE_Y = np.array([1.21 - 0.36j, 0.64 + 0.88j, -1.07 + 0.49j, 0.45 - 1.33j,
                   -1.62 - 0.21j, 0.83 + 1.47j])
THETAS = (0.05, 0.11, 2 * np.pi / 3)      # two local angles, one global


def _consistent(v: np.ndarray, rtol=1e-6) -> bool:
    return bool(np.all(np.abs(v - v[0]) <= rtol * (1 + np.abs(v[0]))))


def classify_covariance(base: np.ndarray, rots: list) -> dict:
    """Given values at base points and at rotated points (one array per angle
    in ``THETAS``), classify: constant, homogeneous of degree ``lam``
    (``T(e^{it}z) = e^{i lam t} T(z)``), log-type (``T(e^{it}z) = T(z) + i mu t``),
    or none; ``global`` if the law also holds at the large angle."""
    if _consistent(np.concatenate([base] + rots), 1e-9):
        return {"type": "constant"}
    out = {"type": "none"}
    with np.errstate(all="ignore"):
        if np.all(np.abs(base) > 1e-12):
            lams = [np.log(r / base) / (1j * t) for r, t in zip(rots[:2], THETAS[:2])]
            allv = np.concatenate(lams)
            if np.all(np.isfinite(allv)) and _consistent(allv):
                lam = complex(allv[0])
                glob = np.allclose(rots[2], np.exp(1j * lam * THETAS[2]) * base, rtol=1e-6, atol=1e-9)
                return {"type": "homogeneous", "degree": lam, "global": bool(glob)}
        mus = [(r - base) / (1j * t) for r, t in zip(rots[:2], THETAS[:2])]
        allm = np.concatenate(mus)
        if np.all(np.isfinite(allm)) and _consistent(allm):
            mu = complex(allm[0])
            glob = np.allclose(rots[2], base + 1j * mu * THETAS[2], rtol=1e-6, atol=1e-9)
            return {"type": "log", "coefficient": mu, "global": bool(glob)}
    return out


def _fmt(z: complex) -> str:
    re = float(f"{z.real:.6g}") if abs(z.real) > 1e-12 * (1 + abs(z)) else 0.0
    im = float(f"{z.imag:.6g}") if abs(z.imag) > 1e-12 * (1 + abs(z)) else 0.0
    return f"{re:.6g}" if im == 0 else f"{re:.6g}{im:+.6g}i"


ARB_PREC, ARB_TOL = 200, 1e-30


def _tree_vals(tree: Node, envs: list) -> list | None:
    out = []
    for env in envs:
        try:
            v, _ = ball(tree, env, prec=ARB_PREC)
        except (ZeroDivisionError, ValueError):
            return None
        if not v.is_finite() or float(v.rad()) > 1e-40 * (1 + float(abs(v).mid())):
            return None
        out.append(v)
    return out


def _close(u, v, tol=ARB_TOL) -> bool:
    return float(abs(u - v).upper()) <= tol * (1 + float(abs(v).mid()))


def arb_u1(tree: Node, xs, ys=None) -> dict:
    """U(1) covariance of ``tree`` under ``x -> e^{it} x`` (and ``y`` too,
    diagonally, when ``ys`` is given), verified in Arb at ``ARB_PREC`` bits
    with rotations computed exactly in Arb: two local angles and ``2 pi / 3``."""
    from flint import acb, arb, ctx
    old = ctx.prec
    ctx.prec = ARB_PREC
    try:
        ths = [arb(THETAS[0]), arb(THETAS[1]), 2 * arb.pi() / 3]
        us = [acb(0, t).exp() for t in ths]
        X0 = [_acb(complex(x)) for x in xs]
        Y0 = [_acb(complex(y)) for y in ys] if ys is not None else None

        def envs(u):
            if Y0 is None:
                return [{1: u * x} for x in X0]
            return [{1: u * x, 2: u * y} for x, y in zip(X0, Y0)]
        base = _tree_vals(tree, envs(acb(1)))
        rots = [_tree_vals(tree, envs(u)) for u in us]
        ctx.prec = ARB_PREC
        if base is None or any(r is None for r in rots):
            return {"type": "unevaluable"}
        allv = base + [v for r in rots for v in r]
        if all(_close(v, base[0]) for v in allv):
            return {"type": "constant"}
        if all(not v.contains(0) for v in base):
            lams = [(r[j] / base[j]).log() / acb(0, ths[t]) for t, r in enumerate(rots[:2])
                    for j in range(len(base))]
            if all(_close(l, lams[0], 1e-25) for l in lams):
                lam = lams[0]
                glob = all(_close(rots[2][j], (acb(0, ths[2]) * lam).exp() * base[j], 1e-25)
                           for j in range(len(base)))
                return {"type": "homogeneous", "degree": to_complex(lam), "global": glob}
        mus = [(r[j] - base[j]) / acb(0, ths[t]) for t, r in enumerate(rots[:2])
               for j in range(len(base))]
        if all(_close(m, mus[0], 1e-25) for m in mus):
            mu = mus[0]
            glob = all(_close(rots[2][j], base[j] + acb(0, ths[2]) * mu, 1e-25)
                       for j in range(len(base)))
            return {"type": "log", "coefficient": to_complex(mu), "global": glob}
        return {"type": "none"}
    finally:
        ctx.prec = old


def arb_so2(tree: Node, xs=None, ys=None) -> bool:
    """Non-constant and invariant under two rotations of the real pair (x, y)."""
    from flint import acb, arb, ctx
    xs = REAL_X if xs is None else xs
    ys = REAL_Y if ys is None else ys
    old = ctx.prec
    ctx.prec = ARB_PREC
    try:
        X0, Y0 = [arb(float(x)) for x in xs], [arb(float(y)) for y in ys]
        sets = []
        for t in (arb(0), arb(0.3), arb(1.1)):
            c, s = t.cos(), t.sin()
            sets.append([{1: acb(c * x - s * y), 2: acb(s * x + c * y)} for x, y in zip(X0, Y0)])
        vals = [_tree_vals(tree, e) for e in sets]
        ctx.prec = ARB_PREC
        if any(v is None for v in vals):
            return False
        if all(_close(v, vals[0][0]) for v in vals[0]):
            return False
        return all(_close(a, b) for r in vals[1:] for a, b in zip(r, vals[0]))
    finally:
        ctx.prec = old


def arb_swap(tree: Node) -> bool:
    """``T(x, y) = T(y, x)`` at the generic base points, in Arb."""
    a = _tree_vals(tree, [{1: complex(x), 2: complex(y)} for x, y in zip(BASE, BASE_Y)])
    b = _tree_vals(tree, [{1: complex(y), 2: complex(x)} for x, y in zip(BASE, BASE_Y)])
    if a is None or b is None:
        return False
    return _arith(lambda: all(_close(u, v) for u, v in zip(a, b)), ARB_PREC)


def _tag(c: dict) -> str:
    tag = c["type"]
    if tag == "homogeneous":
        tag += f" deg={_fmt(c['degree'])}"
    elif tag == "log":
        tag += f" coef={_fmt(c['coefficient'])}"
    if "global" in c:
        tag += " global" if c["global"] else " local-only"
    return tag


def _key(k) -> bytes:
    return k.tobytes() if hasattr(k, "tobytes") else bytes(str(k), "ascii")


def u1_census(max_n: int = 6, leaves=("1", "x")) -> dict:
    """One-variable trees under ``x -> e^{i theta} x``: exhaustive classes
    (deduped on all probe values); a float screen picks candidates and every
    covariant class is re-verified in Arb (``arb_u1``)."""
    from eml.keys import value_keys
    from eml.lawlib import LawLibrary
    cols = [BASE] + [BASE * np.exp(1j * t) for t in THETAS]
    lib = LawLibrary.build(max_n, leaves, _points(np.concatenate(cols)))
    good = ~(lib.bad | lib.amb).any(1) & lib.has_var
    P = len(BASE)
    keys = value_keys(lib.vals, bits=36, tiny=1e-10)
    seen, tally, examples, float_hits = set(), {}, {}, 0
    for i in np.nonzero(good)[0]:
        k = _key(keys[i])
        if k in seen:
            continue
        seen.add(k)
        v = lib.vals[i]
        c = classify_covariance(v[:P], [v[P * (j + 1):P * (j + 2)] for j in range(3)])
        if c["type"] != "none":
            float_hits += 1
            c = arb_u1(lib.tree(int(i)), BASE)
        tag = _tag(c)
        tally[tag] = tally.get(tag, 0) + 1
        if tag not in examples:
            examples[tag] = (int(lib.internals[i]), pretty(lib.tree(int(i))))
    return {"max_size": max_n, "trees": len(lib), "classes_with_x_evaluable": len(seen),
            "float_screen_candidates": float_hits,
            "types": dict(sorted(tally.items(), key=lambda kv: -kv[1])),
            "smallest_example": examples}


REAL_X = np.array([0.73, -1.37, 1.88, -0.41, 2.31, -2.12])
REAL_Y = np.array([1.19, 0.64, -1.53, -0.88, 0.37, 1.71])


def two_var_census(max_n: int = 6) -> dict:
    """``{1,x,y}`` trees: diagonal U(1) covariance on complex pairs, SO(2)
    invariance on real pairs, and x<->y symmetry.  Float screen, then Arb."""
    from eml.keys import value_keys
    from eml.lawlib import LawLibrary
    blocks_x = [BASE] + [BASE * np.exp(1j * t) for t in THETAS]
    blocks_y = [BASE_Y] + [BASE_Y * np.exp(1j * t) for t in THETAS]
    for t in (0.0, 0.3, 1.1):
        c, s = math.cos(t), math.sin(t)
        blocks_x.append(c * REAL_X - s * REAL_Y)
        blocks_y.append(s * REAL_X + c * REAL_Y)
    blocks_x.append(BASE_Y)
    blocks_y.append(BASE)
    lib = LawLibrary.build(max_n, ("1", "x", "y"),
                           _points(np.concatenate(blocks_x), np.concatenate(blocks_y)))
    P = len(BASE)
    blk = lambda v, j: v[P * j:P * (j + 1)]
    ok = ~(lib.bad | lib.amb)
    keys = value_keys(lib.vals, bits=36, tiny=1e-10)
    uses = np.zeros(len(lib), np.int8)          # bit 1: x, bit 2: y
    for i, s in enumerate(lib.leaves):
        uses[i] = {"x": 1, "y": 2}.get(s, 0)
    for i in range(len(lib.leaves), len(lib)):
        uses[i] = uses[lib.left[i]] | uses[lib.right[i]]
    seen = set()
    res = {"diag_u1": {}, "diag_u1_both_vars": {}, "so2_float_candidates": 0,
           "so2_invariant_nonconstant": 0, "so2_examples": [],
           "swap_float_candidates": 0, "swap_symmetric_both_vars": 0, "swap_examples": [],
           "classes": 0, "degree0_both_vars_examples": []}
    for i in range(len(lib)):
        if uses[i] == 0:
            continue
        k = _key(keys[i])
        if k in seen:
            continue
        seen.add(k)
        v, g = lib.vals[i], ok[i]
        res["classes"] += 1
        tree = None
        if g[:4 * P].all():
            c = classify_covariance(blk(v, 0), [blk(v, 1), blk(v, 2), blk(v, 3)])
            if c["type"] != "none":
                tree = lib.tree(i)
                c = arb_u1(tree, BASE, BASE_Y)
            tag = _tag(c)
            res["diag_u1"][tag] = res["diag_u1"].get(tag, 0) + 1
            if uses[i] == 3:
                res["diag_u1_both_vars"][tag] = res["diag_u1_both_vars"].get(tag, 0) + 1
                if (c["type"] == "homogeneous" and abs(c["degree"]) < 1e-12
                        and len(res["degree0_both_vars_examples"]) < 6):
                    res["degree0_both_vars_examples"].append(pretty(tree))
        if uses[i] == 3 and g[4 * P:7 * P].all():
            r0, r1, r2 = blk(v, 4), blk(v, 5), blk(v, 6)
            if np.allclose(r0, r1, rtol=1e-8, atol=1e-10) and np.allclose(r0, r2, rtol=1e-8, atol=1e-10):
                res["so2_float_candidates"] += 1
                if arb_so2(lib.tree(i)):
                    res["so2_invariant_nonconstant"] += 1
                    if len(res["so2_examples"]) < 5:
                        res["so2_examples"].append(pretty(lib.tree(i)))
        if uses[i] == 3 and g[:P].all() and g[7 * P:8 * P].all():
            if np.allclose(blk(v, 0), blk(v, 7), rtol=1e-8, atol=1e-10):
                res["swap_float_candidates"] += 1
                if arb_swap(lib.tree(i)):
                    res["swap_symmetric_both_vars"] += 1
                    if len(res["swap_examples"]) < 6:
                        res["swap_examples"].append(pretty(lib.tree(i)))
    for key in ("diag_u1", "diag_u1_both_vars"):
        res[key] = dict(sorted(res[key].items(), key=lambda kv: -kv[1]))
    res["max_size"], res["trees"] = max_n, len(lib)
    return res


def so2_invariant_tree():
    """``x^2 + y^2`` from certified gadgets: ``mul`` (``EML.Compact``) and
    the total real adder (``EML.Ladder.add_xy_total``)."""
    from eml import compact, ladder
    return ladder.add_total(compact.square_tree(X), compact.square_tree(Y))


def check_so2_tree(t: Node, n: int = 40, seed: int = 5) -> dict:
    """Ball check at random real pairs: ``t(x, y) = x^2 + y^2`` (exact target
    in Arb) and invariance under a random rotation (relative error)."""
    rng = np.random.default_rng(seed)
    c = {"target_equal": 0, "target_other": 0, "unevaluable": 0}
    worst_rot = 0.0
    for _ in range(n):
        x, y = rng.normal(0, 2, 2)
        th = rng.uniform(0, 2 * np.pi)
        x2, y2 = x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th)
        a = _side_values(t, {1: complex(x), 2: complex(y)}, False)
        b = _side_values(t, {1: complex(x2), 2: complex(y2)}, False)
        if a is None or b is None:
            c["unevaluable"] += 1
            continue
        X_, Y_ = _acb(complex(x)), _acb(complex(y))
        target = _arith(lambda: X_ * X_ + Y_ * Y_)
        c["target_equal" if verdict(a, target) == "equal" else "target_other"] += 1
        worst_rot = max(worst_rot, abs(to_complex(a) - to_complex(b)) / (1 + abs(to_complex(a))))
    return {"size": internal_count(t), "checks": c, "worst_rotation_rel_error_float": worst_rot}
