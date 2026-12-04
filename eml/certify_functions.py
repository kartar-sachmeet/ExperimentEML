"""Kernel-check arithmetic recipes, including definedness at zero inputs."""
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

from eml import real_arithmetic as arithmetic
from eml.canonical import serialize
from eml.lean_verify import ALLOWED_AXIOMS, LEAN_PROJECT, ProofResult, lean_tree
from eml.tree import depth, node_count, var

# Python syntax, Lean template, target, arity, domain.
RECIPES = {
    "negation": (arithmetic.negate_real_tree, "negateRealTree", "-r", 1, "real"),
    "addition": (arithmetic.add_real_tree, "addRealTree", "r + s", 2, "real"),
    "subtraction": (arithmetic.subtract_real_tree, "subtractRealTree", "r - s", 2, "real"),
    "positive_multiplication": (arithmetic.multiply_positive_tree, "multiplyPositiveTree", "r * s", 2, "positive"),
    "multiplication": (arithmetic.multiply_real_tree, "multiplyRealTree", "r * s", 2, "real"),
    "positive_reciprocal": (arithmetic.reciprocal_positive_tree, "reciprocalPositiveTree", "1 / r", 1, "positive"),
    "positive_division": (arithmetic.divide_positive_tree, "dividePositiveTree", "r / s", 2, "positive"),
    "exponential": (arithmetic.exp_tree, "expRealTree", "Real.exp r", 1, "real"),
    "logarithm": (arithmetic.log_template, "logPositiveTree", "Real.log r", 1, "positive"),
}


def recipe_tree(label):
    build, _, _, arity, _ = RECIPES[label]
    return build(*[var(v) for v in ("x", "y")[:arity]])


def render_function(label):
    _, template, target, arity, domain = RECIPES[label]
    module = "EML.ElementaryReal" if label in {"exponential", "logarithm"} else "EML.RealArithmetic"
    operands = "(.var 0)" + (" (.var 1)" if arity == 2 else "")
    params = "(r : ℝ)" + (" (s : ℝ)" if arity == 2 else "")
    hypotheses = "(hr : env 0 = (r : ℂ))"
    arguments = f"{operands} env r"
    if arity == 2:
        hypotheses += " (hs : env 1 = (s : ℂ))"
        arguments += " s (by trivial) (by trivial) hr hs"
    else:
        arguments += " (by trivial) hr"
    if domain == "positive":
        hypotheses += " (hpr : 0 < r)"
        arguments += " hpr"
        if arity == 2:
            hypotheses += " (hps : 0 < s)"
            arguments += " hps"
    return f"""import {module}
set_option maxRecDepth 10000
set_option maxHeartbeats 2000000
open EML
def constructed_tree : Tree := {lean_tree(recipe_tree(label))}
theorem function_identity (env : Env) {params} {hypotheses} :
    constructed_tree.Defined env ∧ constructed_tree.eval env = (({target} : ℝ) : ℂ) := by
  have binding : constructed_tree = {module}.{template} {operands} := by rfl
  rw [binding]
  exact ⟨{module}.{template}_defined {arguments},
    {module}.{template}_eval {arguments}⟩
#print axioms function_identity
"""


def certify(label, lake="lake", timeout=90):
    source = render_function(label)
    domain = "all_real_including_zero" if RECIPES[label][4] == "real" else "positive_real"
    fields = dict(target=label, domain=domain, tree_hex=serialize(recipe_tree(label)).hex(),
                  source=source, source_sha256=hashlib.sha256(source.encode()).hexdigest())
    with tempfile.TemporaryDirectory(prefix="GeneratedFunction-", dir=LEAN_PROJECT) as td:
        path = Path(td) / "Candidate.lean"
        path.write_text(source)
        try:
            proc = subprocess.run([lake, "env", "lean", str(path)], cwd=LEAN_PROJECT,
                                  capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError as exc:
            return ProofResult(status="unavailable", diagnostics=str(exc), **fields)
        except subprocess.TimeoutExpired:
            return ProofResult(status="timeout", diagnostics="Recipe certification timed out", **fields)
    output = proc.stdout + proc.stderr
    if proc.returncode:
        return ProofResult(status="unproven", diagnostics=output, **fields)
    audit = re.search(r"function_identity' depends on axioms:\s*\[([^\]]*)\]", output)
    axioms = tuple(a.strip() for a in audit[1].split(",") if a.strip()) if audit else ()
    audited = audit or "'function_identity' does not depend on any axioms" in output
    return ProofResult(status="verified" if audited and set(axioms) <= ALLOWED_AXIOMS else "error",
                       axioms=axioms, diagnostics=output, **fields)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", nargs="+", choices=RECIPES, default=list(RECIPES))
    parser.add_argument("--lake", default=os.environ.get("EML_LAKE", "lake"))
    parser.add_argument("--out-dir", type=Path, default=Path("function_proofs"))
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for label in args.labels:
        tree = recipe_tree(label)
        proof = certify(label, args.lake)
        record = {"kind": "eml_function_construction", "label": label,
                  "target": RECIPES[label][2], "domain": proof.domain,
                  "tree_hex": serialize(tree).hex(), "node_count": node_count(tree), "depth": depth(tree),
                  "proof": asdict(proof), "created_at": datetime.now(timezone.utc).isoformat()}
        (args.out_dir / (label + ".json")).write_text(json.dumps(record, indent=2) + "\n")
        print(f"{label}: {proof.status}, {record['node_count']} nodes", flush=True)


if __name__ == "__main__":
    main()
