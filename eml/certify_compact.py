"""Kernel-check the compact gadgets of ``eml.compact`` against ``EML.Compact``.

Each Python tree is bound to its Lean template by definitional equality, so the
certificate covers the exact syntax the search produced.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from eml import compact
from eml.canonical import serialize
from eml.lean_verify import ALLOWED_AXIOMS, LEAN_PROJECT, ProofResult, lean_tree
from eml.tree import depth, internal_count, node_count, one, var

x, y = var("x"), var("y")

# label: (python tree, Lean template, Lean instance theorem, target, domain)
GADGETS = {
    "compact_mul_xy": (compact.mul_tree(x, y), "mulTree xTree yTree", "mul_xy",
                       "x*y", "x, y != 0; x != exp(e)"),
    "compact_square_x": (compact.square_tree(x), "squareTree xTree", "square_x",
                         "x^2", "x != 0; x != exp(e)"),
    "compact_reciprocal_x": (compact.reciprocal_tree(x), "reciprocalTree xTree", "reciprocal_x",
                             "1/x", "x != 0; x != exp(e)"),
    "compact_neg_x_strip": (compact.neg_tree(x), "negTree xTree", "neg_x",
                            "-x", "-pi < Im x <= pi; x != e"),
    "compact_neg_x_global": (compact.neg_global_tree(x), "negGlobalTree xTree", "neg_x_global",
                             "-x", "x != 0"),
    "compact_x_plus_one": (compact.add_tree(x, one()), "addTree xTree .one", "x_plus_one",
                           "x+1", "x != 0"),
    "compact_add_xy_global": (compact.add_global_tree(x, y), "addGlobalTree xTree yTree",
                              "add_xy_global", "x+y",
                              "x, y, x+y != 0; x, y != exp(e)"),
    # Remaining Exp 6 sweep finds.
    "compact_div_xy": (compact.div_tree(x, y), "divTree xTree yTree", "div_xy",
                       "x/y", "x, y != 0; y != exp(e)"),
    "compact_exp_neg_x": (compact.exp_neg_tree(x), "expNegTree xTree", "exp_neg_x",
                          "exp(-x)", "x not in e + 2*pi*i*Z"),
    "compact_inv_e": (compact.inv_e_tree(), "invETree", "inv_e", "1/e", "constant"),
    "compact_exp_x_plus_one": (compact.exp_plus_one_tree(x), "expPlusOneTree xTree",
                               "exp_x_plus_one", "exp(x)+1", "all complex x"),
    "compact_two": (compact.two_tree(), "twoCompactTree", "two", "2", "constant"),
    "compact_x_minus_two": (compact.minus_two_tree(x), "minusTwoTree xTree", "x_minus_two",
                            "x-2", "x != 0"),
    # Exp 7 spine-search records.
    "spine_two": (compact.two_nine_tree(), "twoNineTree", "two_nine", "2", "constant"),
    "spine_x_minus_two": (compact.dec_tree(compact.dec_tree(x)), "decTree (decTree xTree)",
                          "x_minus_two_ten", "x-2", "x != 0, 1"),
    "spine_ln_two": (compact.ln_two_tree(), "lnTwoTree", "ln_two", "log 2", "constant"),
    "spine_half": (compact.half_tree(), "halfTree", "half", "1/2", "constant"),
    "spine_two_x": (compact.mul_tree(compact.two_nine_tree(), x), "mulTree twoNineTree xTree",
                    "two_x", "2x", "x != 0"),
    "spine_half_x": (compact.div_tree(x, compact.two_nine_tree()), "divTree xTree twoNineTree",
                     "half_x", "x/2", "x != 0"),
    "spine_ln_x": (compact.ln_tree(x), "lnTree xTree", "ln_x", "log x (principal)",
                   "x != 0, 1; log x != e (negative real axis included)"),
    "spine_x_cubed": (compact.cube_tree(x), "cubeTree xTree", "x_cubed", "x^3",
                      "x != 0; x != exp(e)"),
    "spine_x_pow_x": (compact.pow_self_tree(x), "powSelfTree xTree", "x_pow_x",
                      "x^x (principal)", "x != 0, 1; log x != e"),
    "spine_sqrt_x": (compact.sqrt_tree(x), "sqrtTree xTree", "sqrt_x", "sqrt x (principal)",
                     "x != 0, 1; log x != e"),
    "spine_ln_x_plus_1": (compact.ln_tree(compact.plus_one_tree(x)),
                          "lnTree (plusOneTree xTree)", "ln_x_plus_one",
                          "log(x+1) (principal)", "x != 0, -1; log(x+1) != e"),
    "spine_add_xy_real": (compact.add_real_tree(x, y), "addRealTree xTree yTree", "add_xy_real",
                          "x+y", "x, y real; y != e"),
    "spine_x_plus_one_real": (compact.add_real_tree(x, one()), "addRealTree xTree .one",
                              "x_plus_one_real", "x+1", "x real"),
    "spine_sinh_x": (compact.sinh_tree(x), "sinhTree xTree", "sinh_x", "sinh x",
                     "x not in i*pi*Z; log(2 exp x) != e"),
    "spine_cosh_x": (compact.cosh_tree(x), "coshTree xTree", "cosh_x", "cosh x",
                     "x != 0; cosh x != 0; log(2 exp x) != e"),
    "spine_tanh_x": (compact.tanh_tree(x), "tanhTree xTree", "tanh_x", "tanh x",
                     "x != 0; sinh x, cosh x != 0; log(exp(2x) + 1) != e"),
    "const_neg_ln_two": (compact.neg_ln_two_tree(), "negLnTwoTree", "neg_ln_two", "-log 2",
                         "constant (minimal: 14)"),
    "const_half": (compact.half_fifteen_tree(), "halfFifteenTree", "half_fifteen", "1/2",
                   "constant (minimal: 15)"),
    "const_three": (compact.nat_tree(3), "natTree 3", "three_fourteen", "3",
                    "constant (minimal: 14)"),
    "const_four": (compact.nat_tree(4), "natTree 4", "four_nineteen", "4",
                   "constant (minimal: 19)"),
    "spine_x_plus_two": (compact.plus_nat_tree(x, 2), "plusNatTree xTree 2", "x_plus_two",
                         "x+2", "x != 0"),
    "exhaustive_x_cubed": (compact.pow_tree(x, 2), "powTree xTree 2", "x_cubed_twelve", "x^3",
                           "x != 0; log x, 2 log x != e"),
    "const_neg_i": (compact.neg_i_tree(), "negITree", "neg_i_twenty_nine", "-i",
                    "constant (29; lower bound 20)"),
    "const_i": (compact.i_compact_tree(), "iCompactTree", "i_thirty_three", "i",
                "constant (33; lower bound 20)"),
    "const_pi": (compact.pi_compact_tree(), "piCompactTree", "pi_forty_eight", "pi",
                 "constant (48; lower bound 20)"),
}


def render(label: str) -> str:
    tree, template, theorem, _, _ = GADGETS[label]
    return f"""import EML.Compact
set_option maxRecDepth 10000
open EML EML.Compact
def constructed_tree : Tree := {lean_tree(tree)}
theorem binding : constructed_tree = {template} := by rfl
#check @{theorem}
#print axioms binding
#print axioms {theorem}
"""


def certify(label: str, lake: str = "lake", timeout: int = 120) -> ProofResult:
    source = render(label)
    theorem = GADGETS[label][2]
    fields = dict(target=label, domain=GADGETS[label][4],
                  tree_hex=serialize(GADGETS[label][0]).hex(), source=source,
                  source_sha256=hashlib.sha256(source.encode()).hexdigest())
    with tempfile.TemporaryDirectory(prefix="GeneratedCompact-", dir=LEAN_PROJECT) as td:
        path = Path(td) / "Candidate.lean"
        path.write_text(source)
        try:
            proc = subprocess.run([lake, "env", "lean", str(path)], cwd=LEAN_PROJECT,
                                  capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError as exc:
            return ProofResult(status="unavailable", diagnostics=str(exc), **fields)
        except subprocess.TimeoutExpired:
            return ProofResult(status="timeout", diagnostics="Compact certification timed out", **fields)
    output = proc.stdout + proc.stderr
    if proc.returncode:
        return ProofResult(status="unproven", diagnostics=output, **fields)
    axioms: set[str] = set()
    for name in ("binding", theorem):
        audit = re.search(rf"'(?:EML\.Compact\.)?{name}' depends on axioms:\s*\[([^\]]*)\]", output)
        if audit:
            axioms |= {a.strip() for a in audit[1].split(",") if a.strip()}
        elif f"'{name}' does not depend on any axioms" not in output:
            return ProofResult(status="error", diagnostics=output, **fields)
    status = "verified" if axioms <= ALLOWED_AXIOMS else "error"
    return ProofResult(status=status, axioms=tuple(sorted(axioms)), diagnostics=output, **fields)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", nargs="+", choices=GADGETS, default=list(GADGETS))
    parser.add_argument("--lake", default=os.environ.get("EML_LAKE", "lake"))
    parser.add_argument("--out-dir", type=Path, default=Path("function_proofs"))
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for label in args.labels:
        tree, _, theorem, target, domain = GADGETS[label]
        proof = certify(label, args.lake)
        record = {"kind": "eml_function_construction", "label": label, "target": target,
                  "domain": domain, "lean_theorem": f"EML.Compact.{theorem}",
                  "tree_hex": serialize(tree).hex(), "node_count": node_count(tree),
                  "internals": internal_count(tree), "depth": depth(tree),
                  "proof": asdict(proof), "created_at": datetime.now(timezone.utc).isoformat()}
        (args.out_dir / (label + ".json")).write_text(json.dumps(record, indent=2) + "\n")
        print(f"{label}: {proof.status}, {record['internals']} internals, depth {record['depth']}",
              flush=True)


if __name__ == "__main__":
    main()
