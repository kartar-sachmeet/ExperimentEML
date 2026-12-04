"""Check exact constant constructions against Lean and save dashboard records."""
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
from eml.constants import imaginary_unit_tree, integer_tree, pi_constant_tree
from eml.lean_verify import ALLOWED_AXIOMS, LEAN_PROJECT, ProofResult, lean_tree
from eml.numeric import eval_tree
from eml.tree import depth, node_count, pretty


CONSTANTS = {
    "7": (lambda: integer_tree(7), "EML.Arithmetic", "sevenTree", "7"),
    "37": (lambda: integer_tree(37), "EML.Arithmetic", "thirtySevenTree", "37"),
    "i": (imaginary_unit_tree, "EML.ComplexConstants", "iTree", "Complex.I"),
    "pi": (pi_constant_tree, "EML.ComplexConstants", "piTree", "(Real.pi : ℂ)"),
}


def render_constant(label):
    build, module, name, target = CONSTANTS[label]
    return f"""import {module}
set_option warningAsError true
set_option maxRecDepth 4000
open EML
def constructed_tree : Tree := {lean_tree(build())}
theorem constant_identity : ∀ env : Env,
    constructed_tree.Defined env ∧ constructed_tree.eval env = {target} := by
  intro env
  have binding : constructed_tree = {module}.{name} := by rfl
  rw [binding]
  exact ⟨{module}.{name}_defined env, {module}.{name}_eval env⟩
#print axioms constant_identity
"""


def certify(label, lake="lake", timeout=60):
    tree = CONSTANTS[label][0]()
    source = render_constant(label)
    fields = dict(target=label, domain="all_complex", tree_hex=serialize(tree).hex(), source=source,
                  source_sha256=hashlib.sha256(source.encode()).hexdigest())
    with tempfile.TemporaryDirectory(prefix="GeneratedConstant-", dir=LEAN_PROJECT) as td:
        path = Path(td) / "Candidate.lean"
        path.write_text(source)
        try:
            proc = subprocess.run([lake, "env", "lean", str(path)], cwd=LEAN_PROJECT,
                                  capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError as exc:
            return ProofResult(status="unavailable", diagnostics=str(exc), **fields)
        except subprocess.TimeoutExpired:
            return ProofResult(status="timeout", diagnostics="Constant proof timed out", **fields)
    output = proc.stdout + proc.stderr
    if proc.returncode:
        return ProofResult(status="unproven", diagnostics=output, **fields)
    audit = re.search(r"constant_identity' depends on axioms:\s*\[([^\]]*)\]", output)
    axioms = tuple(a.strip() for a in audit[1].split(",") if a.strip()) if audit else ()
    audited = audit or "'constant_identity' does not depend on any axioms" in output
    status = "verified" if audited and set(axioms) <= ALLOWED_AXIOMS else "error"
    return ProofResult(status=status, axioms=axioms, diagnostics=output, **fields)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", nargs="+", choices=CONSTANTS, default=list(CONSTANTS))
    parser.add_argument("--lake", default=os.environ.get("EML_LAKE", "lake"))
    parser.add_argument("--out-dir", type=Path, default=Path("constant_discoveries"))
    args = parser.parse_args()
    args.out_dir.mkdir(exist_ok=True, parents=True)
    for label in args.labels:
        tree = CONSTANTS[label][0]()
        proof = certify(label, args.lake)
        value = eval_tree(tree, {})
        record = {"kind": "eml_constant_construction", "label": label, "scope": "exact_constant",
                  "method": "derived_construction", "tree_hex": serialize(tree).hex(),
                  "expression": pretty(tree), "depth": depth(tree), "node_count": node_count(tree),
                  "numeric_value": {"real": value.real, "imag": value.imag},
                  "numerical_warning": ("Raw floating evaluation crosses a logarithm branch cut and may return the opposite sign. The exact Lean theorem is the mathematical certificate." if label == "i" else None),
                  "proof": asdict(proof), "created_at": datetime.now(timezone.utc).isoformat()}
        (args.out_dir / (label + ".json")).write_text(json.dumps(record, indent=2) + "\n")
        print(f"{label}: {proof.status}, depth {depth(tree)}, {node_count(tree)} nodes", flush=True)


if __name__ == "__main__":
    main()
