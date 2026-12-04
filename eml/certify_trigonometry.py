"""Check the exact EML angle and Euler recipes on the closed interval [0,1]."""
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

from eml.canonical import serialize
from eml.lean_verify import ALLOWED_AXIOMS, LEAN_PROJECT, ProofResult, lean_tree
from eml.tree import depth, node_count
from eml.trigonometry import ix_tree, sin_tree, cos_tree

RECIPES = {
    "ix": (ix_tree, "EML.Trigonometry", "ixTree", "Complex.I * (r : ℂ)"),
    "sin": (sin_tree, "EML.EulerTrig", "sinTree", "(Real.sin r : ℂ)"),
    "cos": (cos_tree, "EML.EulerTrig", "cosTree", "(Real.cos r : ℂ)"),
}


def render_trigonometry(label):
    build, module, template, target = RECIPES[label]
    return f"""import {module}
set_option maxRecDepth 10000
set_option maxHeartbeats 2000000
open EML
def constructed_tree : Tree := {lean_tree(build())}
theorem function_identity (env : Env) (r : ℝ) (hr : env 0 = (r : ℂ))
    (h0 : 0 ≤ r) (h1 : r ≤ 1) :
    constructed_tree.Defined env ∧ constructed_tree.eval env = {target} := by
  have binding : constructed_tree = {module}.{template} := by rfl
  rw [binding]
  exact ⟨{module}.{template}_defined env r hr h0 h1,
    {module}.{template}_eval env r hr h0 h1⟩
#print axioms function_identity
"""


def certify(label, lake="lake", timeout=90):
    source = render_trigonometry(label)
    fields = dict(target=label, domain="real_unit_interval", tree_hex=serialize(RECIPES[label][0]()).hex(),
                  source=source, source_sha256=hashlib.sha256(source.encode()).hexdigest())
    with tempfile.TemporaryDirectory(prefix="GeneratedTrig-", dir=LEAN_PROJECT) as td:
        path = Path(td) / "Candidate.lean"
        path.write_text(source)
        try:
            proc = subprocess.run([lake, "env", "lean", str(path)], cwd=LEAN_PROJECT,
                                  capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError as exc:
            return ProofResult(status="unavailable", diagnostics=str(exc), **fields)
        except subprocess.TimeoutExpired:
            return ProofResult(status="timeout", diagnostics="Trigonometry certification timed out", **fields)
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
        tree = RECIPES[label][0]()
        proof = certify(label, args.lake)
        record = {"kind": "eml_function_construction", "label": label, "target": RECIPES[label][3],
                  "domain": proof.domain, "tree_hex": serialize(tree).hex(),
                  "node_count": node_count(tree), "depth": depth(tree),
                  "proof": asdict(proof), "created_at": datetime.now(timezone.utc).isoformat()}
        (args.out_dir / (label + ".json")).write_text(json.dumps(record, indent=2) + "\n")
        print(f"{label}: {proof.status}, {record['node_count']} nodes", flush=True)


if __name__ == "__main__":
    main()
