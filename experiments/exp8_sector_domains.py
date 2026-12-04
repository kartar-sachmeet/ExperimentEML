"""Reproduce the analytic sector example, including Python-to-Lean binding.

    .venv/bin/python experiments/exp8_sector_domains.py --lean

No rulebook is changed. Numerical checks remain evidence; the optional Lean
run checks the exact Python trees under the stated half-open sector guards.
"""
from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml.exact_eval import Ambiguous, evaluate
from eml.lean_verify import lean_tree
from eml.sectors import equal_lift_sectors, lift_tree
from eml.tree import Leaf

ROOT = Path(__file__).resolve().parent.parent


def check_lean(lhs, rhs, lake):
    source = f"""import EML.Sectors
import EML.Compact
open EML
def lhs : Tree := {lean_tree(lhs)}
def rhs : Tree := {lean_tree(rhs)}
theorem lhs_binding : lhs = EML.Sectors.liftTree EML.Compact.iCompactTree (.var 0) := rfl
theorem rhs_binding : rhs = EML.Sectors.liftTree .one (.var 0) := rfl
theorem bound_sector (env : Env)
    (hlo : Real.sin 1 - Real.pi ≤ (Complex.log (env 0)).im)
    (hhi : (Complex.log (env 0)).im < Real.pi) :
    lhs.eval env = rhs.eval env := by
  rw [lhs_binding, rhs_binding]
  exact EML.Sectors.sine_sector _ _ env (EML.Compact.i_thirty_three env).2 hlo hhi
theorem bound_defined (env : Env) (hx : env 0 ≠ 0) :
    lhs.Defined env ∧ rhs.Defined env := by
  rw [lhs_binding, rhs_binding]
  exact ⟨EML.Sectors.liftTree_defined _ _ env (EML.Compact.i_thirty_three env).1 trivial hx,
    EML.Sectors.liftTree_defined _ _ env trivial trivial hx⟩
#print axioms bound_sector
#print axioms bound_defined
"""
    subprocess.run([lake, "build", "EML.Sectors"], cwd=ROOT / "lean", check=True)
    with tempfile.TemporaryDirectory(prefix="eml-sector-") as tmp:
        path = Path(tmp) / "SectorBinding.lean"
        path.write_text(source)
        result = subprocess.run([lake, "env", "lean", str(path)], cwd=ROOT / "lean",
                                capture_output=True, text=True, check=True)
    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", action="store_true")
    parser.add_argument("--lake", default=str(Path.home() / ".elan/bin/lake"))
    parser.add_argument("--points", type=int, default=256)
    args = parser.parse_args()
    if args.points < 1:
        parser.error("--points must be positive")
    lhs, rhs = lift_tree(Leaf(8), Leaf(1)), lift_tree(Leaf(0), Leaf(1))
    counts = {"agree_with_sector": 0, "disagree_with_sector": 0, "unchecked": 0}
    with mp.workdps(80):
        alpha = mp.sin(1) / mp.pi
        sectors = equal_lift_sectors(alpha, mp.mpf(0))
        rng = random.Random(819)
        points = [(mp.mpf(rng.uniform(-1, 1)), mp.mpf(rng.uniform(0.2, 2)))
                  for _ in range(args.points)]
        points += [(alpha - 1 + delta, mp.mpf(1)) for delta in
                   (-mp.mpf("1e-25"), mp.mpf(0), mp.mpf("1e-25"))]
        points += [(mp.mpf(1), mp.mpf(1))]
        for phase, radius in points:
            value = -radius if phase == 1 else radius * mp.exp(mp.j * mp.pi * phase)
            predicted = any(s.contains(phase) for s in sectors)
            try:
                actual = abs(evaluate(lhs, {"x": value}) - evaluate(rhs, {"x": value})) < mp.mpf("1e-60")
            except Ambiguous:
                counts["unchecked"] += 1
                continue
            counts["agree_with_sector" if actual == predicted else "disagree_with_sector"] += 1
        report = {"schema": "R(a,x) = eml(a,eml(eml(a,x),1))", "example": "a=i, b=1",
                  "domain": "x != 0 and sin(1)-pi <= Arg(x) < pi",
                  "threshold_decimal": mp.nstr(mp.sin(1) - mp.pi, 45),
                  "precision_digits": 80, "random_seed": 819, "checks": counts,
                  "endpoint_note": "Exact lower endpoint is analytically included; its numerical cut is unchecked.",
                  "interval_union_completeness": "analytic construction plus rational-grid regression tests; not kernel-checked",
                  "lean_status": "not run"}
    if args.lean:
        report["lean_status"] = "kernel-checked sufficient sector and definedness, bound to exact Python trees"
        report["lean_axioms"] = check_lean(lhs, rhs, args.lake)
    path = Path(__file__).with_name("exp8_sector_domains_summary.json")
    path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if counts["disagree_with_sector"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
