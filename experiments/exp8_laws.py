"""Exp 8 driver: the laws of EML up to ``--n`` internal nodes.

Pipeline: enumerate every tree (``eml.lawlib``) -> mine candidate identities
and run the filter chain (``eml.laws``) -> select a basis by equality
saturation (``eml.ruler``) -> certify the basis in Lean
(``eml.certify_laws``) -> curves, soundness re-check, Wilkie candidates.

Outputs (prefix ``--out``, default ``experiments/exp8_laws``):
``_summary.json``, ``laws/rules.json`` (with ``--rules-out``), and
``lean/EML/Laws.lean`` when ``--lean-out`` is given.

Grades: an identity is *probe-true* (passed the chain), *derivable within
budget B* (the e-graph merged its sides), or *Lean-proved*.  ``U_n`` counts
the size-n basis rules with no Lean proof: true at every probe, derivable
from nothing smaller, proved by nothing yet.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import resource
import time
from collections import Counter
from pathlib import Path

import numpy as np

from eml import boundary, laws, ruler
from eml.lawlib import STRATA, LawLibrary
from eml.tree import internal_count, pretty

HERE = Path(__file__).parent
ROOT = HERE.parent


def _peak_gb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20


def soundness(identities, seed: int = 99, boundary_seed: int = 7000) -> list:
    """Fresh random and boundary counterexample searches (new seeds) on every
    claimed stratum.  Returns ``(identity, probe)`` for each identity that
    fails a stratum it claimed; ``probe`` carries the corrected statuses."""
    saved, saved_seed = dict(laws._RANDOM), boundary.SEED
    laws._RANDOM.clear()
    laws._random_values.cache_clear()
    boundary.SEED = boundary_seed
    bad = []
    try:
        for s in STRATA:
            laws.random_points(s, seed)
        for idn in identities:
            probe = laws.Identity(idn.lhs, idn.rhs, dict(idn.status), dict(idn.reason),
                                  idn.unwinding, dict(idn.counterexamples), idn.mod2pi)
            laws._counterexample_search(probe)
            laws._boundary_search(probe)
            if probe.fails != idn.fails:
                bad.append((idn, probe))
    finally:
        laws._RANDOM.clear()
        laws._RANDOM.update(saved)
        laws._random_values.cache_clear()
        boundary.SEED = saved_seed
    return bad


def _unsound_record(idn, probe) -> dict:
    new = [s for s in probe.fails if s not in idn.fails]
    return {"lhs": pretty(idn.lhs), "rhs": pretty(idn.rhs), "strata": new,
            "filters": {s: probe.reason[s] for s in new},
            "counterexamples": {s: probe.counterexamples.get(s) for s in new}}


def run(n: int, leaves=("1", "x"), budget: ruler.Budget = ruler.Budget(), lean: bool = False,
        lean_out: Path | None = None, wilkie: bool = True, verbose: bool = True,
        unwinding: bool = True, schemas: bool = True, prefix: str = "law",
        chunk: int | None = None, workers: int | None = None,
        cache_mined: Path | None = None) -> dict:
    t0 = time.monotonic()
    timing = {}
    lib = LawLibrary.build(n, leaves, verbose=verbose)
    timing["enumerate"] = time.monotonic() - t0
    if verbose:
        print(f"{len(lib):,} trees through {n} internals over leaves {leaves}", flush=True)
    t = time.monotonic()
    if cache_mined is not None and cache_mined.exists():
        mined = pickle.loads(cache_mined.read_bytes())
        if verbose:
            print(f"loaded cached mined identities from {cache_mined}", flush=True)
    else:
        mined = laws.mine(lib, verbose=verbose, workers=workers)
        if cache_mined is not None:
            cache_mined.parent.mkdir(parents=True, exist_ok=True)
            cache_mined.write_bytes(pickle.dumps(mined, protocol=pickle.HIGHEST_PROTOCOL))
            if verbose:
                print(f"saved mined cache to {cache_mined}", flush=True)
    timing["mine"] = time.monotonic() - t
    alive = [i for i in mined.identities if i.alive]
    if verbose:
        print(f"{mined.candidates:,} candidates, {len(alive):,} survive the filters "
              f"({timing['mine']:.0f}s)", flush=True)
    # Select, then re-check every rule with fresh random and boundary
    # searches (validation 5).  A rule that fails a claimed stratum is
    # demoted to what survives and the selection is redone, because other
    # identities may have been derived through it.
    t = time.monotonic()
    unsound_log, rounds = [], 0
    while True:
        sel = ruler.select(alive, budget, lib.points, verbose=verbose, workers=workers,
                           chunk=chunk, unwinding=unwinding)
        rules = sel.rules
        rule_idn = [r.identity for r in rules]
        if verbose:
            print(f"{len(rules)} basis rules, {len(sel.derived)} derived", flush=True)
        ts = time.monotonic()
        bad = soundness(rule_idn)
        timing["soundness"] = timing.get("soundness", 0) + time.monotonic() - ts
        rounds += 1
        unsound_log += [dict(_unsound_record(i, p), round=rounds) for i, p in bad]
        if not bad or rounds >= 3:
            break
        for idn, probe in bad:
            idn.status, idn.reason = probe.status, probe.reason
            idn.counterexamples = probe.counterexamples
        alive = [i for i in alive if i.alive]
        if verbose:
            print(f"soundness: {len(bad)} rules demoted; re-selecting", flush=True)
    unsound = [r for r in unsound_log if r["round"] == rounds]
    timing["select"] = time.monotonic() - t - timing["soundness"]

    # Schemas: anti-unify the basis into 3-variable laws, judge them with
    # the same chain, and select again over identities + schemas.
    schema_info, sel2 = None, None
    if schemas:
        from eml import schemas as schemas_mod
        t = time.monotonic()
        sch = schemas_mod.mine(rules, lib.points, verbose=verbose)
        sel2 = ruler.select(sch.alive + alive, budget, lib.points, verbose=verbose,
                            workers=workers, chunk=chunk, unwinding=unwinding)
        schema_info = schemas_mod.report(sch, sel, sel2, n)
        timing["schemas"] = time.monotonic() - t
        if verbose:
            print(f"schemas: {len(sch.alive)} valid of {sch.candidates} candidates; "
                  f"basis with schemas {len(sel2.rules)} "
                  f"({sum(r.identity.schema for r in sel2.rules)} schemas)", flush=True)

    # Lean
    lean_status = {}
    if lean:
        from eml import certify_laws
        t = time.monotonic()
        names = [f"{prefix}_{k}" for k in range(len(rules))]
        lifted = {nm for nm, r in zip(names, rules)
                  if r.identity.mod2pi and r.identity.label != "global"}
        lean_status = certify_laws.certify(
            [(nm, r.lhs, r.rhs, r.profile) for nm, r in zip(names, rules)], out_path=lean_out,
            lifted=lifted)
        if sel2 is not None:
            srules = [r for r in sel2.rules if r.identity.schema]
            snames = [f"{prefix}schema_{k}" for k in range(len(srules))]
            sstat = certify_laws.certify(
                [(nm, r.lhs, r.rhs, r.profile) for nm, r in zip(snames, srules)],
                out_path=(lean_out.with_name("LawSchemas.lean") if prefix == "law"
                          else lean_out.with_name(lean_out.stem + "Schemas.lean"))
                if lean_out else None,
                lifted={nm for nm, r in zip(snames, srules)
                        if r.identity.mod2pi and r.identity.label != "global"})
            for nm, rec in zip(snames, schema_info["schema_rules"]):
                rec["lean_status"] = sstat[nm]["status"]
                rec["lean_exp_status"] = sstat.get(f"{nm}_exp", {}).get("status")
            schema_info["lean"] = dict(Counter(v["status"] for k, v in sstat.items()
                                               if not k.endswith("_exp")))
            schema_info["lean_exp"] = dict(Counter(v["status"] for k, v in sstat.items()
                                                   if k.endswith("_exp")))
        timing["lean"] = time.monotonic() - t
        if verbose:
            print("Lean:", dict(Counter(v["status"] for k, v in lean_status.items()
                                        if not k.endswith("_exp"))),
                  "exp-lifted:", dict(Counter(v["status"] for k, v in lean_status.items()
                                              if k.endswith("_exp"))), flush=True)

    # Wilkie candidates: size >= 5, Lean-proved, not derivable from B_{<n}
    # with a 10x budget.
    wilkie_out = []
    big = budget.scaled(10)
    if wilkie:
        t = time.monotonic()
        todo = [k for k, idn in enumerate(rule_idn)
                if idn.size >= 5 and not (lean and lean_status[f"{prefix}_{k}"]["status"] != "proved")]
        jobs = [(rules[k].lhs, rules[k].rhs, rules[k].profile, -1, rule_idn[k].size) for k in todo]
        for k, (ok, st) in zip(todo, ruler.derivable_all(jobs, rules, big, lib.points)):
            r, idn = rules[k], rule_idn[k]
            if not ok:
                wilkie_out.append({"rule": f"{prefix}_{k}", "lhs": pretty(r.lhs), "rhs": pretty(r.rhs),
                                   "size": idn.size, "label": idn.label,
                                   "lean": lean_status.get(f"{prefix}_{k}", {}).get("status"),
                                   "attempt": {"stop": st.stop, "iterations": st.iterations,
                                               "applied": st.applied,
                                               "blocked_size": st.blocked_size,
                                               "blocked_guard": st.blocked_guard,
                                               "blocked_numeric": st.blocked_numeric},
                                   "rules_available": sum(internal_count(q.lhs) < idn.size
                                                          for q in rules)})
        timing["wilkie"] = time.monotonic() - t

    # Per-size table and curves.
    gen_keys = lib.keys("generic")
    gen_ok = lib.ok("generic")
    first_level = {}
    for i in np.nonzero(gen_ok)[0]:
        first_level.setdefault(int(gen_keys[i]), int(lib.internals[i]))
    new_classes = Counter(first_level.values())
    cand_by = Counter(i.size for i in mined.identities)
    alive_by = Counter(i.size for i in alive)
    rules_by = Counter(i.size for i in rule_idn)
    derived_by = Counter(i.size for i in sel.derived)
    per_size, cum_rules = [], 0
    for m in range(1, n + 1):
        ks = [k for k, i in enumerate(rule_idn) if i.size == m]
        proved = sum(lean_status.get(f"{prefix}_{k}", {}).get("status") == "proved" for k in ks)
        U = len(ks) - proved if lean else None
        exp_only = sum(lean_status.get(f"{prefix}_{k}", {}).get("status") != "proved"
                       and lean_status.get(f"{prefix}_{k}_exp", {}).get("status") == "proved"
                       for k in ks)
        cum_rules += rules_by[m]
        per_size.append({
            "n": m, "trees": int((lib.internals == m).sum()),
            "new_generic_classes": new_classes[m], "candidates": cand_by[m],
            "surviving": alive_by[m], "B_n": rules_by[m], "D_n": derived_by[m], "U_n": U,
            "lean_proved": proved if lean else None,
            "lean_conjecture": (len(ks) - proved) if lean else None,
            "lean_proved_mod_2pi_only": exp_only if lean else None,
            "U_n_mod_2pi": (U - exp_only) if lean else None,
            "gap_mod_2pi": ((U - exp_only) / alive_by[m]) if (lean and alive_by[m]) else None,
            "basis_cumulative": cum_rules,
            "gap": (U / alive_by[m]) if (lean and alive_by[m]) else None,
        })

    rule_records = []
    for k, (r, idn) in enumerate(zip(rules, rule_idn)):
        rec = idn.record()
        rec.update(name=f"{prefix}_{k}", lean_theorem=f"EML.Laws.{prefix}_{k}",
                   lean_status=lean_status.get(f"{prefix}_{k}", {}).get("status", "not run"),
                   lean_domain=lean_status.get(f"{prefix}_{k}", {}).get("domain"),
                   lean_diagnostics=(lean_status.get(f"{prefix}_{k}", {}).get("diagnostics") or "")[:600],
                   lean_exp_theorem=(f"EML.Laws.{prefix}_{k}_exp" if f"{prefix}_{k}_exp" in lean_status
                                     else None),
                   lean_exp_status=lean_status.get(f"{prefix}_{k}_exp", {}).get("status"))
        rule_records.append(rec)
    digest = hashlib.sha256("|".join(rec["lhs_hex"] + "=" + rec["rhs_hex"]
                                     for rec in rule_records).encode()).hexdigest()

    rejected = Counter(i.rejected_by() for i in mined.identities if not i.alive)
    unchecked = Counter(i.reason[s] for i in alive for s in i.unchecked)
    summary = {
        "max_internals": n, "leaves": list(leaves), "trees": len(lib),
        "budget": budget.describe(), "wilkie_budget": big.describe(),
        "points": {"strata": list(STRATA), "main_per_stratum": 6, "held_out_per_stratum": 4,
                   "random_per_stratum": laws.N_RANDOM},
        "candidates": mined.candidates, "surviving": len(alive),
        "rejected_by_filter": dict(rejected),
        "unchecked_strata": dict(unchecked),
        "failed_strata_of_survivors": dict(Counter(i.reason[s] for i in alive for s in i.fails)),
        "cut_ambiguous_trees": mined.ambiguous_trees,
        "labels": dict(Counter(i.label for i in alive)),
        "categories": dict(Counter(i.category for i in alive)),
        "basis": len(rules), "derived": len(sel.derived),
        "removed_in_minimisation": len(sel.removed_in_minimisation),
        "saturations": sel.stats,
        "rule_labels": dict(Counter(i.label for i in rule_idn)),
        "lean": dict(Counter(v["status"] for k, v in lean_status.items()
                             if not k.endswith("_exp"))) if lean else None,
        "lean_exp": dict(Counter(v["status"] for k, v in lean_status.items()
                                 if k.endswith("_exp"))) if lean else None,
        "per_size": per_size,
        "basis_curve": [p["basis_cumulative"] for p in per_size],
        "gap_curve": [p["gap"] for p in per_size],
        "gap_curve_mod_2pi": [p["gap_mod_2pi"] for p in per_size],
        "soundness_counterexamples": unsound,
        "soundness_demoted": unsound_log,
        "soundness_rounds": rounds,
        "unwinding_guards": unwinding,
        "mod2pi": {"identities": sum(i.mod2pi for i in alive),
                   "rules": sum(i.mod2pi for i in rule_idn),
                   "rules_non_global": sum(i.mod2pi and i.label != "global" for i in rule_idn)},
        "schemas": schema_info,
        "wilkie_candidates": wilkie_out,
        "rules_sha256": digest,
        "timing_s": {k: round(v, 1) for k, v in timing.items()},
        "peak_rss_gb": round(_peak_gb(), 2),
    }
    return {"summary": summary, "rules": rule_records, "identities": alive, "selection": sel,
            "library": lib}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n", type=int, default=6)
    p.add_argument("--leaves", default="1,x")
    p.add_argument("--lean", action="store_true")
    p.add_argument("--lean-out", type=Path, default=None)
    p.add_argument("--rules-out", type=Path, default=None)
    p.add_argument("--out", type=Path, default=HERE / "exp8_laws_summary.json")
    p.add_argument("--no-wilkie", action="store_true")
    p.add_argument("--prefix", default="law",
                   help="Lean theorem name prefix (distinct per leaf set; modules share a namespace)")
    p.add_argument("--chunk", type=int, default=None,
                   help="Prefilter chunk size for ruler.select (defaults to 256 for n >= 7)")
    p.add_argument("--workers", type=int, default=None)
    p.add_argument("--cache-mined", type=Path, default=None,
                   help="Optional pickle cache for mined identities before rule selection")
    args = p.parse_args()
    chunk = (256 if args.n >= 7 else None) if args.chunk is None else (args.chunk or None)
    res = run(args.n, tuple(args.leaves.split(",")), lean=args.lean, lean_out=args.lean_out,
              wilkie=not args.no_wilkie, prefix=args.prefix, chunk=chunk,
              workers=args.workers, cache_mined=args.cache_mined)
    args.out.write_text(json.dumps(res["summary"], indent=2) + "\n")
    if args.rules_out:
        args.rules_out.parent.mkdir(parents=True, exist_ok=True)
        args.rules_out.write_text(json.dumps(res["rules"], indent=2) + "\n")
    print(json.dumps({k: res["summary"][k] for k in ("basis", "derived", "lean", "basis_curve",
                                                     "gap_curve", "rules_sha256")}, indent=2))


if __name__ == "__main__":
    main()
