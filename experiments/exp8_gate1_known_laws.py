"""Exp 8 Gate 1: the laws pipeline must rediscover what is already proved.

Runs the full pipeline (``experiments/exp8_laws.run``: enumerate, mine,
select, Lean) on one-variable trees up to ``--n`` internals (default 6), then:

1. **Known identities** (tree = tree, in range): each must be a basis rule
   or derivable from the basis within the budget, with the right domain.
   * K1 ``exp(L x) = x``           global      (``exp_logTree_eval``)
   * K2 ``L(exp x) = x``           strip only  (``log_template_exp``)
   * K3 ``exp(L(exp x)) = exp x``  global      (K1 at ``exp x``)
   * K4 ``exp(L 1) = 1``           ground      (K1 at 1)
   * K5 ``L(e) = 1``               ground      (K2 at 1)
2. **Known gadgets** (tree computes a function): the per-stratum profile
   against the target must match the Lean domain; ``negTree``-type
   constructions must come out strip-only, not global.
3. **Impostors**: each is put through the filter chain against the true
   tree and must be rejected; the filter that caught it is reported.
   * the 9-internal ``-0.6931471762...`` against the 14-internal ``-ln 2``;
   * ``e - e^e`` against ``e^e - e`` (once folded onto one hash);
   * a ~1e-12 near-miss ``1/x``.  The Oct 2026 fake ``1/x`` (~1e-11) was
     not preserved, so the stand-in is built the same way:
     ``eml(-Log x, exp(eps)) = 1/x - eps``, ``eps ~ 1.04e-12`` an
     11-internal constant.

Writes ``exp8_gate1_summary.json``; with ``--lean`` also ``laws/rules.json``
(Lean statuses), and the Lean module only with ``--lean-out``.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import compact, laws, ruler                      # noqa: E402
from eml.constants import log_template                    # noqa: E402
from eml.keys import value_keys                           # noqa: E402
from eml.lawlib import STRATA, vec_eval                   # noqa: E402
from eml.tree import EML, internal_count, one, pretty, var  # noqa: E402
from experiments.exp8_laws import run                     # noqa: E402

HERE = Path(__file__).parent
ROOT = HERE.parent
x = var("x")
ONE = one()
E = EML(ONE, ONE)


def L(t):
    return log_template(t)


ALL = set(STRATA)

KNOWN = {
    "K1 exp(L x) = x": (EML(L(x), ONE), x, "global"),
    "K2 L(exp x) = x": (L(EML(x, ONE)), x, "strip"),
    "K3 exp(L(exp x)) = exp x": (EML(L(EML(x, ONE)), ONE), EML(x, ONE), "global"),
    "K4 exp(L 1) = 1": (EML(L(ONE), ONE), ONE, "global"),
    "K5 L(e) = 1": (L(E), ONE, "global"),
}

GADGETS = {
    # name: (tree, numpy fn, mpmath fn, strata where Lean says it holds,
    #        the target's Log arguments: () for an entire function)
    "x - 1 = eml(L x, e)  [decTree, global]":
        (compact.dec_tree(x), lambda z: z - 1, lambda z: z - 1, ALL, ()),
    "-Log x  [negLogTree, global]":
        (compact.neg_log_tree(x), lambda z: -np.log(z), lambda z: -mp.log(z), ALL, (x,)),
    "exp x = eml(x, 1)  [global]":
        (EML(x, ONE), np.exp, mp.exp, ALL, ()),
    "Log x = L(x)  [off the negative axis: Im Log < pi]":
        (L(x), np.log, mp.log, ALL - {"neg_real"}, (x,)),
    "e - x = eml(1, exp x)  [strip]":
        (EML(ONE, EML(x, ONE)), lambda z: np.e - z, lambda z: mp.e - z,
         {"strip", "pos_real", "neg_real"}, ()),
    "-x  [negTree, strip only]":
        (compact.neg_tree(x), lambda z: -z, lambda z: -z, {"strip", "pos_real", "neg_real"}, ()),
    "-x  [negGlobalTree, global]":
        (compact.neg_global_tree(x), lambda z: -z, lambda z: -z, ALL, ()),
}

IMPOSTOR_LN2 = EML(ONE, EML(E, EML(E, EML(EML(E, ONE), E))))
EPS = EML(E, EML(EML(E, ONE), EML(EML(EML(ONE, EML(EML(E, ONE), ONE)), ONE), ONE)))
IMPOSTORS = {
    "9-internal -0.6931471762 vs -ln 2 (14)": (IMPOSTOR_LN2, compact.neg_ln_two_tree()),
    "e - e^e vs e^e - e": (EML(ONE, EML(EML(E, ONE), ONE)), EML(E, EML(E, ONE))),
    "near-miss 1/x - eps (eps ~ 1.04e-12) vs 1/x": (EML(compact.neg_log_tree(x), EML(EPS, ONE)),
                                                     compact.reciprocal_tree(x)),
}


def known_laws(res, budget) -> dict:
    """Each known law: a basis rule or derivable (empirical tier: the pass
    criterion), and separately its sound status: Lean-proved itself, or
    derivable from Lean-bound rules only."""
    from eml import lean_laws
    rules = res["selection"].rules
    sound = res.get("sound_selection")
    pts = res["library"].points
    alive = {(i.lhs, i.rhs): i for i in res["identities"]}
    out = {}
    for name, (lhs, rhs, want) in KNOWN.items():
        idn = alive.get((lhs, rhs)) or laws.judge(lhs, rhs, points=pts)
        is_rule = any(r.lhs == lhs and r.rhs == rhs for r in rules)
        ok, st = ruler.derivable(lhs, rhs, idn.holds, rules, budget, pts) if idn.alive else (False, None)
        law = lean_laws.lookup(lhs, rhs)
        s_rules = sound.rules if sound is not None else []
        s_ok, s_st = (ruler.derivable(lhs, rhs, idn.holds, s_rules, budget, pts)
                      if idn.alive and s_rules else (False, None))
        label_ok = idn.label == want
        out[name] = {"lhs": pretty(lhs), "rhs": pretty(rhs), "size": internal_count(lhs),
                     "label": idn.label, "expected_label": want, "holds": list(idn.holds),
                     "basis_rule": is_rule, "derivable": ok,
                     "derivability": st.derivability if st is not None else None,
                     "lean_theorem": law.theorem if law is not None else None,
                     "sound": ("lean-proved" if law is not None else
                               "derived from Lean rules" if s_ok else "not sound"),
                     "empirical": "basis rule" if is_rule else (
                         f"derived ({st.derivability})" if ok else "not derived"),
                     "pass": bool(idn.alive and (is_rule or ok) and label_ok)}
    return out


def gadgets(pts) -> dict:
    out = {}
    for name, (tree, f_np, f_mp, want, sites) in GADGETS.items():
        prof = laws.profile_against(tree, f_np, f_mp, pts, target_sites=sites)
        holds = {s for s, v in prof.items() if v == "holds"}
        fails = {s for s, v in prof.items() if v.startswith("fails")}
        # Unchecked strata ("unchecked: <cause>": overflow at probes, a cut the
        # exact evaluator cannot settle) count as neither.
        unchecked = {s for s, v in prof.items() if v.startswith("unchecked")}
        ok = holds <= want and not (want - holds - unchecked)
        out[name] = {"tree": pretty(tree), "internals": internal_count(tree), "profile": prof,
                     "expected_holds": sorted(want, key=STRATA.index),
                     "strip_only": "generic" not in holds and "strip" in holds,
                     "unchecked_expected": sorted(unchecked & want, key=STRATA.index),
                     "pass": bool(ok and not (fails & want))}
    return out


def impostors(pts) -> dict:
    out = {}
    gcols = pts.cols(["generic"])
    for name, (fake, true) in IMPOSTORS.items():
        idn = laws.judge(fake, true, points=pts)
        fv = vec_eval(fake, pts.x, pts.y)[0][gcols]
        tv = vec_eval(true, pts.x, pts.y)[0][gcols]
        with np.errstate(all="ignore"):
            rel = float(np.nanmax(np.abs(fv - tv) / (1 + np.abs(tv))))
        same_key = bool(value_keys(fv[None])[0] == value_keys(tv[None])[0])
        out[name] = {"fake": pretty(fake), "true": pretty(true),
                     "fake_internals": internal_count(fake), "true_internals": internal_count(true),
                     "max_rel_diff_generic": rel, "same_36bit_key": same_key,
                     "status": idn.status, "reason": idn.reason,
                     "caught_by": sorted(set(v for v in idn.reason.values() if v)),
                     "pass": not idn.alive}
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n", type=int, default=6)
    p.add_argument("--lean", action="store_true")
    p.add_argument("--lean-out", type=Path, default=None,
                   help="write the proved rules as a Lean module (the main {1,x,y} run "
                        "owns lean/EML/Laws.lean)")
    args = p.parse_args()
    budget = ruler.Budget()
    res = run(args.n, ("1", "x"), budget, lean=args.lean, lean_out=args.lean_out)
    pts = res["library"].points
    checks = {"known_laws": known_laws(res, budget), "gadgets": gadgets(pts),
              "impostors": impostors(pts)}
    passed = {k: all(v["pass"] for v in c.values()) for k, c in checks.items()}
    summary = {"gate": 1, "n": args.n, "passed": passed, "all_passed": all(passed.values()),
               **checks, "pipeline": res["summary"]}
    (HERE / "exp8_gate1_summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    if args.lean:
        (ROOT / "laws").mkdir(exist_ok=True)
        (ROOT / "laws" / "rules.json").write_text(json.dumps(res["rules"], indent=2) + "\n")
    for k, c in checks.items():
        print(f"\n== {k}: {'PASS' if passed[k] else 'FAIL'}")
        for name, v in c.items():
            extra = v.get("label") or v.get("caught_by") or v.get("profile")
            if "sound" in v:
                extra = f"{extra}; sound: {v['sound']}; empirical: {v['empirical']}"
            print(f"  {'ok ' if v['pass'] else 'BAD'} {name}: {extra}")
    print("\nGate 1:", "PASS" if summary["all_passed"] else "FAIL")


if __name__ == "__main__":
    main()
