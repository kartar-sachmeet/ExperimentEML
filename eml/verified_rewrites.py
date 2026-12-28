"""Opt-in post-lowering rewrites. Law books supply syntax, Lean supplies authority."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tempfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from eml.canonical import deserialize
from eml.circuit import Circuit
from eml.hardware_feedback import Measurement
from eml.lean_verify import ALLOWED_AXIOMS, LEAN_PROJECT, lean_tree
from eml.math_ir import LoweredEmlArtifact
from eml.tree import EML, Leaf, Node

# Deliberately small portfolio. No theorem identifiers or Lean code from JSON.
SOURCES = (
    ("rules_n6_xy.json", "Laws", "law_9"),
    ("rules_n6_xy.json", "CrackedLaws", "law_17"),
    ("rules_proposed_lean.json", "ProposedLaws", "proposed_law_23"),
    ("rules_proposed_lean.json", "ProposedLaws", "proposed_law_43"),
)

# Extra Lean-verified depth-rebalancing rules admitted for depth / width
# objectives while keeping the default "gates" objective byte-for-byte identical.
DEPTH_SOURCES = (
    ("rules_n6_xy.json", "Laws", "law_32"),
)

# Three-variable Lean-verified chain-rebalancing templates (EML/Laws/Rebalance3Var.lean).
# Leaf(0)=1, Leaf(1)=x (var 0), Leaf(2)=y (var 1), Leaf(3)=z (var 2).
def _depth_3var_rules():
    one, x, y, z = Leaf(0), Leaf(1), Leaf(2), Leaf(3)
    return (
        _Rule(
            "EML.Laws.rebalance_3var_exp_swap",
            EML(EML(z, EML(EML(x, EML(EML(y, one), one)), one)), one),
            EML(EML(y, EML(EML(x, EML(EML(z, one), one)), one)), one),
            symmetric=True,
        ),
        _Rule(
            "EML.Laws.rebalance_3var_chain",
            EML(EML(x, EML(EML(one, EML(EML(y, z), one)), one)), one),
            EML(EML(y, EML(EML(one, EML(EML(x, z), one)), one)), one),
            symmetric=True,
        ),
        _Rule(
            "EML.Laws.rebalance_3var_sum_outer",
            EML(EML(x, EML(EML(one, EML(EML(y, one), one)), one)), z),
            EML(EML(y, EML(EML(one, EML(EML(x, one), one)), one)), z),
            symmetric=True,
        ),
    )


DEPTH_3VAR_NAMES = frozenset({
    ("Laws", "rebalance_3var_exp_swap"),
    ("Laws", "rebalance_3var_chain"),
    ("Laws", "rebalance_3var_sum_outer"),
})


@dataclass(frozen=True)
class _Rule:
    theorem: str
    lhs: Node
    rhs: Node
    symmetric: bool = False


def parse_objective(objective: str) -> tuple[str, int | None]:
    """Validate and parse a rewrite objective: 'gates', 'depth', or 'width=W'."""
    if not isinstance(objective, str):
        raise ValueError(f"Unsupported rewrite objective: {objective!r}")
    if objective in ("gates", "depth"):
        return objective, None
    match = re.fullmatch(r"width=([1-9]\d*)", objective)
    if match:
        return "width", int(match[1])
    raise ValueError(
        f"Unsupported rewrite objective: {objective!r} (expected 'gates', 'depth', or 'width=W')"
    )


def estimated_steps(schedule, width: int | None) -> int:
    """Count wavefront dispatch steps at hardware width W (None = unlimited)."""
    if width is None:
        return schedule.num_wavefronts
    if type(width) is not int or width < 1:
        raise ValueError(f"Width must be a positive integer or None, got {width!r}")
    return sum((lanes + width - 1) // width for lanes in schedule.level_widths)


def _candidates(include_depth_rules: bool = False):
    selected = (*SOURCES, *DEPTH_SOURCES) if include_depth_rules else SOURCES
    rules = []
    for filename, namespace, name in selected:
        book = json.loads((LEAN_PROJECT.parent / "laws" / filename).read_text())
        (row,) = [r for r in book if r["name"] == name]
        sides = [bytes.fromhex(row[k + "_hex"]) for k in ("lhs", "rhs")]
        if any(len(s) > 63 or not set(s) <= {0, 1, 2, 255} for s in sides):
            raise ValueError(f"Unsupported template for {name}")
        if set(sides[0]) & {1, 2} != set(sides[1]) & {1, 2}:
            raise ValueError(f"Asymmetric variables for {name}")
        rules.append(_Rule(f"EML.{namespace}.{name}", *map(deserialize, sides)))
    if include_depth_rules:
        rules.extend(_depth_3var_rules())
    return tuple(rules)


_PRELUDE = """import EML.Substitution
import EML.Laws.Basic

set_option maxRecDepth 10000
set_option maxHeartbeats 400000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

open EML EML.Laws
"""


def _declaration(theorem):
    # Replay just the selected generated proofs against Basic, even on a clean checkout.
    _, group, name = theorem.split(".")
    allowed = {(g, n) for _, g, n in (*SOURCES, *DEPTH_SOURCES)} | set(DEPTH_3VAR_NAMES)
    if (group, name) not in allowed:
        raise ValueError("Unknown theorem")
    declarations = []
    if (group, name) in DEPTH_3VAR_NAMES:
        paths = [LEAN_PROJECT / "EML" / "Laws" / "Rebalance3Var.lean"]
    else:
        paths = sorted((LEAN_PROJECT / "EML" / group).glob("Part*.lean"))
    for path in paths:
        declarations.extend(
            re.findall(
                rf"^theorem {re.escape(name)} .*?(?=^\S|\Z)",
                path.read_text(),
                re.MULTILINE | re.DOTALL,
            )
        )
    (declaration,) = declarations
    return f"namespace EML.{group}\n{declaration}\nend EML.{group}\n"


_AUDIT = """

open EML
namespace CompilerAudit

theorem reflectDefined (t : Tree) (σ : Fin 3 → Tree) (env : Env)
    (h : (t.subst σ).Defined env) :
    t.Defined (fun i => (σ i).eval env) := by
  induction t with
  | one => trivial
  | var => trivial
  | eml a b ia ib =>
    simp only [Tree.subst, Tree.Defined] at h
    exact ⟨ia h.1, ib h.2.1, by simpa only [eval_subst] using h.2.2⟩

"""


def _source(rules):
    parts = [_PRELUDE, *(_declaration(r.theorem) for r in rules), _AUDIT]
    for i, rule in enumerate(rules):
        left, right = lean_tree(rule.lhs), lean_tree(rule.rhs)
        parts.append(f"""theorem checked_{i} (σ : Fin 3 → Tree) (env : Env) :
    (({left}.subst σ).Defined env ↔ ({right}.subst σ).Defined env) ∧
    (({left}.subst σ).Defined env → ({left}.subst σ).eval env = ({right}.subst σ).eval env) := by
  have dom : ({left}.subst σ).Defined env ↔ ({right}.subst σ).Defined env := by
    simp [Tree.subst, Tree.Defined, Tree.eval, EML.eml, Complex.exp_ne_zero,
      and_assoc, and_left_comm, and_comm]
  refine ⟨dom, fun hl => ?_⟩
  rw [eval_subst, eval_subst]
  exact {rule.theorem} _ (reflectDefined _ _ _ hl) (reflectDefined _ _ _ (dom.mp hl))
#print axioms checked_{i}
""")
    return "".join(parts) + "end CompilerAudit\n"


@dataclass(frozen=True)
class Rewrite:
    theorem: str
    reverse: bool
    gates_before: int
    gates_after: int
    depth_before: int
    depth_after: int


@dataclass(frozen=True)
class RewriteAudit:
    source_sha256: str
    dependency_sha256: str
    theorems: tuple[str, ...]
    steps: tuple[Rewrite, ...]
    measurement: Measurement | None = None
    rejected_steps: tuple[Rewrite, ...] = ()
    objective: str = "gates"


def _check_axioms(output, count):
    for i in range(count):
        prefix = f"'CompilerAudit.checked_{i}' "
        lines = [s for s in output.splitlines() if s.startswith(prefix)]
        if len(lines) != 1:
            raise ValueError(f"Missing or ambiguous Lean audit for rule {i}")
        report = lines[0][len(prefix) :]
        if report == "does not depend on any axioms":
            continue
        match = re.fullmatch(r"depends on axioms: \[([^\]]*)\]", report)
        if not match or not {s.strip() for s in match[1].split(",")} <= ALLOWED_AXIOMS:
            raise ValueError(f"Untrusted Lean result for rule {i}: {report}")


def _dependencies():
    digest = hashlib.sha256()
    for path in [
        LEAN_PROJECT / f
        for f in ("lean-toolchain", "lakefile.toml", "lake-manifest.json")
    ] + sorted((LEAN_PROJECT / "EML").rglob("*.lean")):
        digest.update(str(path.relative_to(LEAN_PROJECT)).encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def _run(*args):
    result = subprocess.run(
        ["lake", *args],
        cwd=LEAN_PROJECT,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=900,
    )
    if result.returncode:
        raise RuntimeError(f"Lean rewrite check failed: {result.stdout[-2000:]}")
    return result.stdout


def _prove(source, count):
    _run("build", "EML.Substitution", "EML.Laws.Basic")
    with tempfile.TemporaryDirectory(prefix="CompilerAudit-") as folder:
        path = Path(folder) / "Audit.lean"
        path.write_text(source)
        _check_axioms(_run("env", "lean", "-j2", str(path)), count)


def _matches(pattern, c, wire, bindings):
    if isinstance(pattern, Leaf):
        if pattern.id == 0:
            return c.left[wire] == -1
        return bindings.setdefault(pattern.id, wire) == wire
    return (
        not c.is_leaf(wire)
        and _matches(pattern.left, c, c.left[wire], bindings)
        and _matches(pattern.right, c, c.right[wire], bindings)
    )


def _instantiate(pattern, c, bindings):
    if isinstance(pattern, Leaf):
        return c.leaf(0) if pattern.id == 0 else bindings[pattern.id]
    return c.eml(
        _instantiate(pattern.left, c, bindings),
        _instantiate(pattern.right, c, bindings),
    )


def _replace(c, roots, live, old, new):
    # Replace every use, including other ports. Only rebuild ancestors of the matched gate.
    wires = {old: new}
    for j in live:
        if j <= old:
            continue
        l, r = c.left[j], c.right[j]
        if l in wires or r in wires:
            wires[j] = c.eml(wires.get(l, l), wires.get(r, r))
    return tuple(wires.get(i, i) for i in roots)


def _cost(c, roots):
    live = sorted(c.reachable(*roots))
    depths = {}
    for j in live:
        if not c.is_leaf(j):
            depths[j] = 1 + max(depths.get(c.left[j], 0), depths.get(c.right[j], 0))
    return live, len(depths), max(depths.values(), default=0)


def _build_outputs(c, roots, live):
    built = {}
    for j in live:
        l = c.left[j]
        built[j] = Leaf(-l - 1) if l < 0 else EML(built[l], built[c.right[j]])
    return tuple(built[j] for j in roots)


def _objective_score(kind, width, c, roots, live, gates, depth):
    if kind == "depth":
        return (depth, gates)
    from eml.compiler_pipeline import schedule_dag_wavefronts

    sched = schedule_dag_wavefronts(_build_outputs(c, roots, live))
    return (estimated_steps(sched, width), depth, gates)


def _optimize(
    artifact,
    rules,
    budget=128,
    *,
    objective="gates",
    max_gate_growth=0.25,
    beam_width=4,
):
    kind, width = parse_objective(objective)
    if max_gate_growth < 0:
        raise ValueError("max_gate_growth must be non-negative")
    if type(beam_width) is not int or beam_width < 1:
        raise ValueError("beam_width must be a positive integer")

    c = Circuit()
    memo = {}
    roots = tuple(c.from_tree(t, memo) for t in artifact.outputs)
    live, gates, depth = _cost(c, roots)

    if kind == "gates":
        steps = []
        # Bound speculative rebuilds. Only accept strict joint reductions with no depth increase.
        while budget > 0:
            best = None
            for j in reversed(live):
                if c.is_leaf(j):
                    continue
                for rule in rules:
                    directions = (False,) if rule.symmetric else (False, True)
                    for reverse in directions:
                        a, b = (rule.rhs, rule.lhs) if reverse else (rule.lhs, rule.rhs)
                        if isinstance(a, Leaf) or (
                            isinstance(a.left, Leaf) and isinstance(a.right, Leaf)
                        ):
                            continue
                        bindings = {}
                        if not _matches(a, c, j, bindings):
                            continue
                        budget -= 1
                        trial = _replace(c, roots, live, j, _instantiate(b, c, bindings))
                        nodes, size, height = _cost(c, trial)
                        if (
                            size < gates
                            and height <= depth
                            and (best is None or (size, height) < best[:2])
                        ):
                            best = (
                                size,
                                height,
                                nodes,
                                trial,
                                Rewrite(rule.theorem, reverse, gates, size, depth, height),
                            )
                        if not budget:
                            break
                    if not budget:
                        break
                if not budget:
                    break
            if best is None:
                break
            gates, depth, live, roots, step = best
            steps.append(step)
        if not steps:
            return artifact, ()
        return LoweredEmlArtifact(_build_outputs(c, roots, live), gates), tuple(steps)

    # Deterministic fixed-budget beam search / lookahead for "depth" and "width=W".
    # Allows gate-increasing intermediate steps within max_gates so multi-step
    # rewrites can unlock later depth or wavefront-step reductions.
    max_gates = gates + int(gates * max_gate_growth)
    initial_score = _objective_score(kind, width, c, roots, live, gates, depth)
    initial_state = (initial_score, gates, depth, live, roots, ())
    best_state = initial_state
    beam = [initial_state]
    seen = {roots}

    while budget > 0 and beam:
        prev_best_score = best_state[0]
        candidates = []
        for state in beam:
            _, s_gates, s_depth, s_live, s_roots, s_steps = state
            for j in reversed(s_live):
                if c.is_leaf(j):
                    continue
                for rule in rules:
                    directions = (False,) if rule.symmetric else (False, True)
                    for reverse in directions:
                        a, b = (rule.rhs, rule.lhs) if reverse else (rule.lhs, rule.rhs)
                        if isinstance(a, Leaf) or (
                            isinstance(a.left, Leaf) and isinstance(a.right, Leaf)
                        ):
                            continue
                        bindings = {}
                        if not _matches(a, c, j, bindings):
                            continue
                        budget -= 1
                        trial = _replace(
                            c, s_roots, s_live, j, _instantiate(b, c, bindings)
                        )
                        if trial not in seen:
                            seen.add(trial)
                            nodes, size, height = _cost(c, trial)
                            if size <= max_gates:
                                score = _objective_score(
                                    kind, width, c, trial, nodes, size, height
                                )
                                step = Rewrite(
                                    rule.theorem, reverse, s_gates, size, s_depth, height
                                )
                                child = (
                                    score,
                                    size,
                                    height,
                                    nodes,
                                    trial,
                                    s_steps + (step,),
                                )
                                candidates.append(
                                    (score, len(child[5]), len(candidates), child)
                                )
                                if score < best_state[0]:
                                    best_state = child
                        if not budget:
                            break
                    if not budget:
                        break
                if not budget:
                    break
            if not budget:
                break
        if not candidates:
            break
        if best_state[0] < prev_best_score:
            beam = [best_state]
        else:
            candidates.sort(key=lambda item: (item[0], item[1], item[2]))
            beam = [item[3] for item in candidates[:beam_width]]

    if best_state[0] >= initial_score or not best_state[5]:
        return artifact, ()
    _, final_gates, _, final_live, final_roots, final_steps = best_state
    return (
        LoweredEmlArtifact(_build_outputs(c, final_roots, final_live), final_gates),
        final_steps,
    )


def rewrite(artifact, *, objective="gates", budget=128):
    """Verify the exact templates before exposing any rewritten artifact."""
    kind, _ = parse_objective(objective)
    rules = _candidates(include_depth_rules=kind != "gates")
    source = _source(rules)
    fingerprint = _dependencies()
    _admit(source, len(rules), fingerprint)
    optimized, steps = _optimize(artifact, rules, budget, objective=objective)
    return optimized, RewriteAudit(
        hashlib.sha256(source.encode()).hexdigest(),
        fingerprint,
        tuple(r.theorem for r in rules),
        steps,
        objective=objective,
    )


@lru_cache(maxsize=4)
def _admit(source, count, fingerprint):
    _prove(source, count)
    if _dependencies() != fingerprint:
        raise RuntimeError("Lean sources changed during proof admission")
