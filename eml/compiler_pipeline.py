"""Compile multi-sorted programs, schedule their joint DAG and audit proposed laws."""

from __future__ import annotations

import cmath
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cached_property

import mpmath as mp

from eml import exact_eval
from eml import math_ir as ir
from eml.anti_circle import AntiCirclePipeline
from eml.circuit import Circuit
from eml.hardware_feedback import ProfileBatch, compare
from eml.macros import expand
from eml.quat_tree import PairTree
from eml.tree import LEAF_SYMBOLS, VAR_IDS, Node, fold
from eml.verified_rewrites import RewriteAudit, parse_objective, rewrite


@dataclass(frozen=True)
class WavefrontSchedule:
    total_dag_gates: int
    total_tree_internals: int
    num_wavefronts: int
    level_widths: tuple[int, ...]
    max_parallel_width: int
    mean_parallelism: float


def schedule_dag_wavefronts(trees: Sequence[Node]) -> WavefrontSchedule:
    """Count one launch per non-leaf depth and one lane per distinct gate."""
    if not trees:
        raise ValueError("a schedule needs at least one output")
    circuit = Circuit()
    memo = {}
    roots = [circuit.from_tree(expand(t), memo) for t in trees]
    depths = circuit.depths()
    widths = [0] * int(max(depths))
    for wire, depth in enumerate(depths):
        if depth:
            widths[depth - 1] += 1
        elif -circuit.left[wire] - 1 not in {0, *VAR_IDS}:
            raise ValueError("structural markers are not EML program inputs")
    gates = sum(widths)
    sizes = circuit.sizes()
    return WavefrontSchedule(
        gates,
        sum(sizes[r] for r in roots),
        len(widths),
        tuple(widths),
        max(widths, default=0),
        gates / max(1, len(widths)),
    )


Program = (
    ir.ScalarExpr
    | ir.DualJetExpr
    | ir.QuatEndoExpr
    | ir.CliffordExpr
    | ir.TropicalLSEExpr
    | PairTree
)


def _port_graph(expr: Program) -> ir.PortGraphIR:
    if isinstance(expr, PairTree):

        def leaf(n):
            return ir.one() if n.id == 0 else ir.var(LEAF_SYMBOLS[n.id])

        return ir.PortGraphIR(
            *(fold(expand(t), leaf, ir.eml) for t in (expr.left, expr.right))
        )
    if isinstance(expr, ir.QuatEndoExpr):
        # QuatEndoExpr.to_ir() already optimizes. Capture the unsimplified
        # application so that the receipt accounts for those rewrites too.
        x, y = ir.var("x"), ir.var("y")
        return ir.PortGraphIR(*(a * x + b * y for a, b in expr.rows))
    if isinstance(expr, ir.CliffordExpr) and not expr.coeffs:
        # Give the zero multivector one explicit scalar blade output.
        return ir.const_int(0).to_ir()
    if isinstance(
        expr, (ir.ScalarExpr, ir.DualJetExpr, ir.CliffordExpr, ir.TropicalLSEExpr)
    ):
        return expr.to_ir()
    raise TypeError(f"unsupported Layer-3 expression: {type(expr).__name__}")


def _reference(expr, env):
    if isinstance(expr, PairTree):
        return tuple(exact_eval.evaluate(t, env) for t in (expr.left, expr.right))
    if isinstance(expr, ir.QuatEndoExpr):
        return tuple(
            a.evaluate(env) * env["x"] + b.evaluate(env) * env["y"]
            for a, b in expr.rows
        )
    if isinstance(expr, ir.CliffordExpr):
        return tuple(expr.evaluate(env).values()) or (0,)
    if isinstance(expr, ir.DualJetExpr):
        return expr.evaluate(env)
    if isinstance(expr, ir.TropicalLSEExpr):
        # Layer 1 implements the finite-temperature log-semiring realization.
        return (expr.smooth().evaluate(env),)
    return (expr.evaluate(env),)


@dataclass(frozen=True)
class ProbeResult:
    inputs: tuple[complex, complex, complex]
    max_abs_error: float | None
    exclusion: str | None = None


@dataclass(frozen=True)
class CompilationReceipt:
    name: str
    boxes_before: int
    boxes_after: int
    rewrites: tuple
    artifact: ir.LoweredEmlArtifact
    schedule: WavefrontSchedule
    probes: tuple[ProbeResult, ...]
    rewrite_audit: RewriteAudit | None = None

    @property
    def outputs(self):
        return self.artifact.outputs

    @property
    def dag_size(self):
        return self.artifact.dag_size

    @property
    def tree_internals(self):
        return self.artifact.tree_internals

    @property
    def compression_ratio(self):
        return self.artifact.compression_ratio

    @property
    def dag_godel_ids(self):
        return self.artifact.dag_godel_ids

    @cached_property
    def lean_trees(self):
        return tuple(map(ir.to_lean_tree, self.outputs))

    @property
    def verified(self):
        return any(p.max_abs_error is not None for p in self.probes)


def _verify(name, expr, artifact):
    points = [(0.41, 0.65, 0.8), (0.73, 0.34, 0.55)]
    if not isinstance(expr, ir.TropicalLSEExpr):
        points.append((0.41 + 0.17j, 0.65 - 0.19j, 0.8))
    results = []
    with mp.workdps(max(80, mp.mp.dps)):
        for point in points:
            env = dict(zip("xyz", point))
            try:
                expected = _reference(expr, env)
            except (ArithmeticError, ValueError) as error:
                results.append(ProbeResult(point, None, f"reference: {error}"))
                continue
            try:
                actual = artifact.evaluate(env)
            except (
                ArithmeticError,
                exact_eval.EvalReject,
                exact_eval.Ambiguous,
            ) as error:
                results.append(ProbeResult(point, None, f"lowered circuit: {error}"))
                continue
            errors = []
            for port, (a, b) in enumerate(zip(expected, actual, strict=True)):
                a, b = complex(a), complex(b)
                if (
                    not cmath.isfinite(a)
                    or not cmath.isfinite(b)
                    or not cmath.isclose(a, b, rel_tol=1e-9, abs_tol=1e-10)
                ):
                    raise ValueError(
                        f"{name}: output {port} at {env} expected {a}, got {b}"
                    )
                errors.append(abs(a - b))
            results.append(ProbeResult(point, max(errors)))
    if all(r.exclusion for r in results):
        reasons = ", ".join(str(r.exclusion) for r in results)
        raise ValueError(f"{name}: no admissible verification probe ({reasons})")
    return tuple(results)


def _plan(original, profile, objective="gates"):
    candidate, audit = (
        rewrite(original)
        if objective == "gates"
        else rewrite(original, objective=objective)
    )
    if profile is None or not audit.steps:
        return candidate, audit
    measurement = compare(profile, original, candidate)
    if measurement.accepted:
        return candidate, replace(audit, measurement=measurement)
    return original, replace(
        audit, steps=(), rejected_steps=audit.steps, measurement=measurement
    )


def compile_algebraic_program(
    expr: Program,
    *,
    name: str = "unnamed",
    verify_probes: bool = True,
    verified_rewrites: bool = False,
    profile: ProfileBatch | None = None,
    objective: str = "gates",
) -> CompilationReceipt:
    parse_objective(objective)
    if profile is not None and not verified_rewrites:
        raise ValueError("Profiling requires verified_rewrites=True")
    if objective != "gates" and not verified_rewrites:
        raise ValueError("Objective selection requires verified_rewrites=True")
    graph = _port_graph(expr)
    optimized = graph.optimize_2cells()
    artifact = optimized.lower()
    audit = None
    if verified_rewrites:
        artifact, audit = _plan(artifact, profile, objective)
    schedule = schedule_dag_wavefronts(artifact.outputs)
    probes = _verify(name, expr, artifact) if verify_probes else ()
    return CompilationReceipt(
        name,
        len(graph.nodes),
        len(optimized.nodes),
        tuple(optimized.trace),
        artifact,
        schedule,
        probes,
        audit,
    )


def compile_and_mine_suite(
    named_programs: Sequence[tuple[str, str, Program]],
    *,
    candidate_laws: Sequence[tuple[str, Node, Node]] = (),
    targets: Mapping[str, object] | None = None,
    governance: AntiCirclePipeline | None = None,
    verify_probes: bool = True,
    verified_rewrites: bool = False,
    profile: ProfileBatch | None = None,
    objective: str = "gates",
) -> dict:
    """Screen targets, compile eligible programs, mine shared gates, and audit laws.

    A program name doubles as its target unless overridden in targets. A conditional
    impossibility defers the search with the hypothesis preserved in target_audits.
    Law candidates are supplied explicitly as (label, lhs, rhs) triples.
    """
    from eml.commonalities import ModelSpec, mine_commonalities

    parse_objective(objective)
    if profile is not None and not verified_rewrites:
        raise ValueError("Profiling requires verified_rewrites=True")
    if objective != "gates" and not verified_rewrites:
        raise ValueError("Objective selection requires verified_rewrites=True")
    gatekeeper = governance if governance is not None else AntiCirclePipeline()
    programs = tuple(named_programs)
    names = {name for name, _, _ in programs}
    if len(names) != len(programs):
        raise ValueError("program names must be unique")
    if targets and targets.keys() - names:
        raise ValueError("a target refers to an unknown program name")
    receipts, target_audits, catalog = {}, {}, []
    for name, domain, expr in programs:
        verdict = gatekeeper.audit_target((targets or {}).get(name, name))
        target_audits[name] = verdict
        if verdict.status in {"IMPOSSIBLE_INFINITE_SIZE", "CONDITIONAL_INFINITE_SIZE"}:
            continue
        receipts[name] = compile_algebraic_program(
            expr, name=name, verify_probes=verify_probes and not verified_rewrites
        )

    # A per-program saving can destroy sharing across programs. Optimize all ports
    # together and keep the joint cost trace at suite scope.
    joint_audit = None
    if verified_rewrites and receipts:
        roots = tuple(t for r in receipts.values() for t in r.outputs)
        baseline = schedule_dag_wavefronts(roots)
        joint, joint_audit = _plan(
            ir.LoweredEmlArtifact(roots, baseline.total_dag_gates), profile, objective
        )
        offset = 0
    for name, domain, expr in programs:
        if name not in receipts:
            continue
        receipt = receipts[name]
        if verified_rewrites:
            ports = joint.outputs[offset : offset + len(receipt.outputs)]
            offset += len(ports)
            local = schedule_dag_wavefronts(ports)
            artifact = ir.LoweredEmlArtifact(ports, local.total_dag_gates)
            probes = _verify(name, expr, artifact) if verify_probes else ()
            receipt = receipts[name] = replace(
                receipt, artifact=artifact, schedule=local, probes=probes
            )
        catalog.append(
            ModelSpec(name, domain, type(expr).__name__, name, receipt.outputs)
        )
    law_audits = {}
    for label, lhs, rhs in candidate_laws:
        if label in law_audits:
            raise ValueError("law labels must be unique")
        law_audits[label] = gatekeeper.audit_law(lhs, rhs)
    all_outputs = [t for model in catalog for t in model.trees]
    schedule = schedule_dag_wavefronts(all_outputs) if all_outputs else None
    # The native miner accepts uint32 prefix offsets. Check the unfolded byte
    # count while the programs are still compact DAGs, before allocating bytes.
    if schedule and 2 * schedule.total_tree_internals + len(all_outputs) > 0xFFFFFFFF:
        raise ValueError(
            "expanded programs exceed the native miner's uint32 input limit"
        )
    return dict(
        receipts=receipts,
        commonalities=mine_commonalities(catalog) if catalog else None,
        schedule=schedule,
        target_audits=target_audits,
        law_audits=law_audits,
        **({"rewrite_audit": joint_audit} if verified_rewrites else {}),
    )
