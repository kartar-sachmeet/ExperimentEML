"""Export EML candidates to a pinned Lean/mathlib project and check proofs.

Proof search is deliberately limited to trusted simplification lemmas. Failure
means unproven, not false. No numerical signature participates in certification.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from eml.canonical import deserialize, serialize
from eml.tree import EML, Leaf, Node
from eml.proof_plan import ProofPlan

LEAN_PROJECT = Path(__file__).resolve().parent.parent / "lean"
ALLOWED_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})

# Whitelisted expressions prevent names or claims from injecting Lean code.
TARGETS = {
    "1": "1", "0": "0", "e": "Complex.exp 1",
    "x": "env 0", "y": "env 1", "z": "env 2",
    "exp(x)": "Complex.exp (env 0)",
    "exp(y)": "Complex.exp (env 1)",
    "ln(x)": "Complex.log (env 0)",
    "ln(y)": "Complex.log (env 1)",
    "exp(exp(x))": "Complex.exp (Complex.exp (env 0))",
    "exp(x)-1": "Complex.exp (env 0) - 1",
    "x_minus_1": "env 0 - 1",
    "ln_ln_x": "Complex.log (Complex.log (env 0))",
    "ln_ln_ln_x": "Complex.log (Complex.log (Complex.log (env 0)))",
    "ln(exp(x))": "env 0",
    "x_plus_1": "env 0 + 1", "neg_x": "-env 0", "-x": "-env 0",
    "inv_x": "(env 0)⁻¹", "x_squared": "(env 0)^2",
    "sqrt_x": "Complex.cpow (env 0) (1 / 2)",
    "exp_neg_x": "Complex.exp (-env 0)",
    "x+y": "env 0 + env 1", "x*y": "env 0 * env 1",
}
TARGET_DEFINED = {
    "ln(x)": "env 0 ≠ 0", "ln(y)": "env 1 ≠ 0",
    "ln_ln_x": "env 0 ≠ 0 ∧ Complex.log (env 0) ≠ 0",
    "ln_ln_ln_x": "env 0 ≠ 0 ∧ Complex.log (env 0) ≠ 0 ∧ Complex.log (Complex.log (env 0)) ≠ 0",
    "inv_x": "env 0 ≠ 0",
}
DOMAINS = {
    "all_complex": "True",
    "off_cut": "∀ i, OffCut (env i)",
    "principal_strip": "∀ i, InStrip (env i)",
    "x_gt_one": "RealGtOne (env 0)",
    "x_real": "RealValue (env 0)",
    "x_positive": "PositiveReal (env 0)",
    "x_gt_e": "RealGtExpOne (env 0)",
}


def lean_tree(tree: Node) -> str:
    if isinstance(tree, Leaf):
        if tree.id == 0:
            return "Tree.one"
        if tree.id in (1, 2, 3):
            return f"(Tree.var {tree.id - 1})"
        if tree.id == 8:
            return "EML.Compact.iCompactTree"
        raise ValueError("Structural markers have no mathematical semantics")
    if not isinstance(tree, EML):
        raise TypeError("Expected a Leaf or EML tree")
    return f"(Tree.eml {lean_tree(tree.left)} {lean_tree(tree.right)})"


def render_candidate(tree: Node, target: str | Node, domain: str = "all_complex") -> str:
    """Generate a closed theorem against a named target or another EML tree."""
    if isinstance(target, str):
        if target not in TARGETS:
            raise ValueError(f"Unsupported target: {target!r}")
        rhs = TARGETS[target]
    else:
        rhs_tree = lean_tree(target)
        rhs = f"({rhs_tree}).eval env"
    if domain not in DOMAINS:
        raise ValueError(f"Unsupported domain: {domain!r}")
    plan = ProofPlan([tree] if isinstance(target, str) else [tree, target], domain)
    certificates, nz_facts = plan.emit()
    root = plan.roots[0]
    if isinstance(target, str):
        target_defined = TARGET_DEFINED.get(target, "True")
        defined_step = "simp [" + ", ".join(["eml", "Complex.exp_ne_zero"] + nz_facts) + "]"
        rhs_rewrite = ""
    else:
        right = plan.roots[1]
        target_defined = f"({lean_tree(target)}).Defined env"
        defined_step = f"exact cert_{right}.1"
        rhs_rewrite = f"      change subtree_{root}.eval env = subtree_{right}.eval env\n"
        rhs_rewrite += f"      rw [cert_{right}.2]\n"
    final_rewrites = []
    if domain == "principal_strip":
        final_rewrites = [f"Complex.log_exp (hdomain {i}).1 (hdomain {i}).2.le" for i in range(3)]
    final_rules = ["eml", "Complex.exp_log"] + nz_facts + final_rewrites + plan.roundtrip_rules()
    return f"""import EML.Substitution
set_option warningAsError true
set_option linter.unusedTactic false
set_option linter.unreachableTactic false
set_option maxHeartbeats 200000
open EML

def candidate_tree : Tree := {lean_tree(tree)}

theorem candidate_identity : ∀ env : Env, ({DOMAINS[domain]}) →
    candidate_tree.Defined env ∧ ({target_defined}) ∧ candidate_tree.eval env = ({rhs}) := by
  intro env hdomain
{certificates}
  constructor
  · exact cert_{root}.1
  · constructor
    · {defined_step}
    · {"skip" if rhs_rewrite else f"change subtree_{root}.eval env = ({rhs})"}
{rhs_rewrite}      rw [cert_{root}.2]
      all_goals simp [{", ".join(final_rules)}]

#print axioms candidate_identity
"""


@dataclass(frozen=True)
class ProofResult:
    status: str
    target: str
    domain: str
    tree_hex: str
    source_sha256: str
    source: str
    axioms: tuple[str, ...] = ()
    diagnostics: str = ""
    obligations: tuple[dict, ...] = ()

    @property
    def verified(self) -> bool:
        return self.status == "verified"


def verify(tree: Node, target: str | Node, domain: str = "all_complex", *,
           lake: str = "lake", timeout: float = 60,
           project: Path = LEAN_PROJECT) -> ProofResult:
    """Check a generated proof; missing tooling or timeout never certifies it.

The trust boundary includes the pinned toolchain, mathlib, and EML.Basic.
Reports are provenance records, not signed attestations; recheck the Lean source
before consuming a report from an untrusted party.
"""
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    source = render_candidate(tree, target, domain)
    plan = ProofPlan([tree] if isinstance(target, str) else [tree, target], domain)
    plan.emit()
    target_label = target if isinstance(target, str) else "tree:" + serialize(target).hex()
    fields = dict(target=target_label, domain=domain, tree_hex=serialize(tree).hex(),
                  source_sha256=hashlib.sha256(source.encode()).hexdigest(), source=source,
                  obligations=tuple(plan.obligations))
    with tempfile.TemporaryDirectory(prefix="GeneratedProof-", dir=project) as td:
        path = Path(td) / "Candidate.lean"
        path.write_text(source)
        try:
            proc = subprocess.run([lake, "env", "lean", str(path)], cwd=project,
                                  capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError as exc:
            return ProofResult(status="unavailable", diagnostics=str(exc), **fields)
        except subprocess.TimeoutExpired:
            return ProofResult(status="timeout", diagnostics="Lean exceeded the time limit", **fields)
    output = proc.stdout + proc.stderr
    if proc.returncode:
        return ProofResult(status="unproven", diagnostics=output, **fields)
    match = re.search(r"candidate_identity' depends on axioms:\s*\[([^\]]*)\]", output)
    no_axioms = "'candidate_identity' does not depend on any axioms" in output
    if not match and not no_axioms:
        return ProofResult(status="error", diagnostics="Missing axiom audit:\n" + output, **fields)
    axioms = tuple(a.strip() for a in match[1].split(",") if a.strip()) if match else ()
    if not set(axioms) <= ALLOWED_AXIOMS:
        return ProofResult(status="error", axioms=axioms,
                           diagnostics="Unexpected axioms:\n" + output, **fields)
    return ProofResult(status="verified", axioms=axioms, diagnostics=output, **fields)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--tree-hex", help="Existing canonical prefix serialization")
    inputs.add_argument("--token-id", type=int, help="Read an existing registry token")
    parser.add_argument("--db", type=Path, default=LEAN_PROJECT.parent / "registry.db")
    claims = parser.add_mutually_exclusive_group(required=True)
    claims.add_argument("--target", choices=TARGETS)
    claims.add_argument("--rhs-tree-hex", help="Prove equality to another serialized EML tree")
    parser.add_argument("--domain", default="all_complex", choices=DOMAINS)
    parser.add_argument("--lake", default=os.environ.get("EML_LAKE", "lake"))
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--out-dir", type=Path, help="Save Candidate.lean and result.json")
    args = parser.parse_args()
    if args.tree_hex is not None:
        tree = deserialize(bytes.fromhex(args.tree_hex))
    else:
        # Read-only SQLite: verification must never mint or rename tokens.
        import sqlite3
        with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as conn:
            row = conn.execute("SELECT canonical_bytes FROM tokens WHERE token_id = ?",
                               (str(args.token_id),)).fetchone()
        if row is None:
            parser.error(f"No token with id {args.token_id}")
        tree = deserialize(row[0])
    target = args.target if args.target is not None else deserialize(bytes.fromhex(args.rhs_tree_hex))
    result = verify(tree, target, args.domain, lake=args.lake, timeout=args.timeout)
    report = asdict(result)
    report["verified"] = result.verified
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "Candidate.lean").write_text(result.source)
        (args.out_dir / "result.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "source"}, indent=2))
    raise SystemExit(0 if result.verified else 1)


if __name__ == "__main__":
    main()
