"""Quantization- and energy-aware symbolic rewrite search for EML DAGs and vector ops.

Connects the Lean-verified EML rewrite engine (``eml.verified_rewrites``) directly
to bit-exact Log8 numerical simulation (matching ``r1_q14_model.encode(..., "Log8")``)
and silicon-anchored energy modeling (``docs/research/R2_4WAY_POST_ROUTE_SILICON.json``):

    C(T) = alpha * Gates(T) + beta * Depth(T) + gamma * QuantizationError(T) + delta * Energy(T)

Pipeline:
    Original math function / DAG
      -> Generate algebraically equivalent representations (Lean-verified scalar
         EML rewrites or formally checked vector-invariance rewrites)
      -> Verify exact mathematical equivalence (Lean 4 for scalar EML; float64
         invariance check <= 1e-11 for vector/attention rewrites)
      -> Simulate bit-exact Log8 execution on calibration probe batch
      -> Measure QuantizationError(T) and silicon-grounded Energy(T)
      -> Select optimal representation under C(T) and extract Pareto frontier
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from eml.circuit import Circuit
from eml.math_ir import LoweredEmlArtifact
from eml.tree import Leaf
from eml.verified_rewrites import (
    Rewrite,
    RewriteAudit,
    _admit,
    _build_outputs,
    _candidates,
    _cost,
    _dependencies,
    _instantiate,
    _matches,
    _replace,
    _source,
)

ROOT = Path(__file__).resolve().parents[1]
SILICON_JSON = ROOT / "docs" / "research" / "R2_4WAY_POST_ROUTE_SILICON.json"

# Post-route Nangate45 SDF-annotated active energy of tile16_r2_log8 (0 DRC,
# EXACT 16-group parity, 0 unannotated pins) from R2_4WAY_POST_ROUTE_SILICON.json.
DEFAULT_R2_LOG8_SDF_PJ_PER_MAC = 3.6243
DEFAULT_VEC_ALU_PJ_PER_OP = 0.45
DEFAULT_WIRE_PJ_PER_BYTE = 0.35


# ---------------------------------------------------------------------------
# Bit-exact Log8 encoder/decoder (NumPy twin of r1_q14_model.encode(..., "Log8"))
# ---------------------------------------------------------------------------

def log8_encode(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Encode array along its last axis using exact 1/8-octave Log8 codes.

    Bit-exact NumPy twin of ``experiments/eml_lm_scaling/r1_q14_model.encode(x, 'Log8')``:
      * Per-vector peak scale along ``axis=-1`` (zero vector gets scale 1.0)
      * Magnitude codes 1..127 representing ``2^(-(c-1)/8) * scale``
      * Sign bit in bit 7 (``+128`` for negative values)
      * Flush to code ``0`` strictly below ``2^-16.75 * scale``
    """
    arr = np.asarray(x, dtype=np.float64)
    scale = np.max(np.abs(arr), axis=-1, keepdims=True)
    scale = np.where(scale == 0.0, 1.0, scale)
    y = arr / scale
    a = np.abs(y)
    # Match torch.round (round-to-even via np.rint) and clamp_min(2**-16)
    mag = np.clip(np.rint(1.0 - 8.0 * np.log2(np.maximum(a, 2.0**-16))), 1.0, 127.0).astype(
        np.uint8
    )
    signed = mag + np.where(y < 0.0, np.uint8(128), np.uint8(0))
    codes = np.where(a < 2.0**-16.75, np.uint8(0), signed).astype(np.uint8)
    return codes, scale


def log8_dequant(x: np.ndarray) -> tuple[np.ndarray, float]:
    """Round-trip ``x`` through Log8 encode/decode along the last axis.

    Returns ``(decoded_float64, flush_rate)`` where ``flush_rate`` is the fraction
    of non-zero entries flushed to code 0 (below ``2^-16.75 * scale``).
    """
    arr = np.asarray(x, dtype=np.float64)
    codes, scale = log8_encode(arr)
    mag = (codes & np.uint8(127)).astype(np.float64)
    val = np.where(mag == 0.0, 0.0, scale * np.exp2(-(mag - 1.0) / 8.0))
    decoded = np.where(codes >= np.uint8(128), -val, val)
    nz = arr != 0.0
    nz_count = int(np.count_nonzero(nz))
    flushed = int(np.count_nonzero(nz & (codes == np.uint8(0))))
    flush_rate = (flushed / nz_count) if nz_count else 0.0
    return decoded, flush_rate


# ---------------------------------------------------------------------------
# Cost & Energy Models
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class HardwareEnergyModel:
    """ANALYTICAL_HARDWARE_MODEL anchored to post-route Nangate45 SDF silicon.

    Values default from ``docs/research/R2_4WAY_POST_ROUTE_SILICON.json``
    (``tile16_r2_log8.sdf_energy_pj_per_mac = 3.6243 pJ/MAC``).
    """

    log8_mac_pj: float = DEFAULT_R2_LOG8_SDF_PJ_PER_MAC
    vec_alu_pj: float = DEFAULT_VEC_ALU_PJ_PER_OP
    wire_byte_pj: float = DEFAULT_WIRE_PJ_PER_BYTE
    source: str = "docs/research/R2_4WAY_POST_ROUTE_SILICON.json:tile16_r2_log8.sdf_energy_pj_per_mac"
    grade: str = "ANALYTICAL_HARDWARE_MODEL"

    @classmethod
    def from_silicon_json(cls, path: Path = SILICON_JSON) -> "HardwareEnergyModel":
        if not path.exists():
            return cls()
        data = json.loads(path.read_text())
        pj = float(data["designs"]["tile16_r2_log8"]["sdf_energy_pj_per_mac"])
        return cls(log8_mac_pj=pj)

    def scalar_dag_energy_pj(self, gates: int, live_nodes: int) -> float:
        """Estimated per-lane energy (pJ) for evaluating a lowered EML DAG."""
        # Each EML gate executes one Log8-domain PE-equivalent op plus 2 byte reads/1 write.
        return gates * (self.log8_mac_pj + 3.0 * self.wire_byte_pj) + live_nodes * 0.0

    def vector_op_energy_pj(self, log8_macs: int, vec_alu_ops: int, bytes_moved: int) -> float:
        return (
            log8_macs * self.log8_mac_pj
            + vec_alu_ops * self.vec_alu_pj
            + bytes_moved * self.wire_byte_pj
        )


@dataclass(frozen=True)
class CompositeObjective:
    """Multi-objective cost C(T) = alpha*Gates + beta*Depth + gamma*QuantErr + delta*Energy."""

    alpha: float = 1.0
    beta: float = 0.0
    gamma: float = 100.0
    delta: float = 0.0

    def __post_init__(self) -> None:
        for name, val in (
            ("alpha", self.alpha),
            ("beta", self.beta),
            ("gamma", self.gamma),
            ("delta", self.delta),
        ):
            if val < 0.0 or not np.isfinite(val):
                raise ValueError(f"{name} must be finite and non-negative, got {val}")

    def score(self, gates: int, depth: int, quant_error: float, energy_pj: float) -> float:
        return float(
            self.alpha * gates
            + self.beta * depth
            + self.gamma * quant_error
            + self.delta * energy_pj
        )


@dataclass(frozen=True)
class CostBreakdown:
    gates: int
    depth: int
    quant_error: float
    energy_pj: float
    total_cost: float
    nonfinite_rate: float = 0.0
    flush_rate: float = 0.0


@dataclass(frozen=True)
class ScalarProbeBatch:
    """Real-valued probe batch (x, y, z) for Log8 EML DAG evaluation."""

    x: np.ndarray
    y: np.ndarray
    z: np.ndarray

    def __post_init__(self) -> None:
        vecs = [np.asarray(v, dtype=np.float64).reshape(-1) for v in (self.x, self.y, self.z)]
        if not vecs[0].size or any(v.shape != vecs[0].shape or not np.isfinite(v).all() for v in vecs):
            raise ValueError("x, y, z must be equal-length non-empty finite 1D arrays")
        for name, v in zip(("x", "y", "z"), vecs, strict=True):
            v = v.copy()
            v.flags.writeable = False
            object.__setattr__(self, name, v)


# ---------------------------------------------------------------------------
# Scalar EML DAG Log8 Simulator & Lean-Verified Quant-Aware Rewrite Search
# ---------------------------------------------------------------------------

def _eval_dag_exact_real(c: Circuit, roots: tuple[int, ...], live: list[int], probe: ScalarProbeBatch):
    """Exact real float64 evaluation of a lowered EML DAG on ``probe``."""
    n = probe.x.size
    env = {
        0: np.ones(n, dtype=np.float64),
        1: probe.x,
        2: probe.y,
        3: probe.z,
    }
    vals: dict[int, np.ndarray] = {}
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        for j in live:
            l = c.left[j]
            if l < 0:
                leaf_id = -l - 1
                if leaf_id not in env:
                    raise ValueError(f"Unsupported leaf id {leaf_id} in real DAG eval")
                vals[j] = env[leaf_id]
            else:
                a = vals[l]
                b = vals[c.right[j]]
                log_b = np.where(b > 0.0, np.log(np.where(b > 0.0, b, 1.0)), np.nan)
                vals[j] = np.exp(a) - log_b
    return tuple(vals[r] for r in roots)


def eval_dag_log8(
    c: Circuit,
    roots: tuple[int, ...],
    live: list[int],
    probe: ScalarProbeBatch,
    *,
    exact_ref: tuple[np.ndarray, ...] | None = None,
    domain_penalty: float = 10.0,
) -> tuple[float, float, float]:
    """Simulate bit-exact Log8 intermediate-wire execution on a lowered EML DAG.

    Each live wire vector (length = len(probe.x)) is quantized with per-vector
    Log8 before entering downstream ``eml(a, b) = exp(a) - ln(b)`` gates, and the
    gate output is quantized back to Log8.

    Returns ``(quant_error, nonfinite_rate, mean_flush_rate)``.
    If Log8 quantization causes a domain failure (e.g., ``b_q <= 0`` or ``exp(a_q)``
    overflow where the exact reference was finite), those entries incur
    ``domain_penalty`` in ``quant_error`` and are tracked in ``nonfinite_rate``.
    """
    ref = _eval_dag_exact_real(c, roots, live, probe) if exact_ref is None else exact_ref
    n = probe.x.size
    env = {
        0: np.ones(n, dtype=np.float64),
        1: probe.x,
        2: probe.y,
        3: probe.z,
    }
    vals: dict[int, np.ndarray] = {}
    flushes: list[float] = []
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        for j in live:
            l = c.left[j]
            if l < 0:
                q_leaf, fl = log8_dequant(env[-l - 1])
                vals[j] = q_leaf
                flushes.append(fl)
            else:
                a_q = vals[l]
                b_q = vals[c.right[j]]
                valid_b = np.isfinite(b_q) & (b_q > 0.0)
                log_b = np.where(valid_b, np.log(np.where(valid_b, b_q, 1.0)), np.nan)
                raw = np.exp(a_q) - log_b
                if np.isfinite(raw).all():
                    q_out, fl = log8_dequant(raw)
                    vals[j] = q_out
                    flushes.append(fl)
                else:
                    # Quantize finite lanes only; preserve NaN/Inf on failed lanes
                    finite = np.isfinite(raw)
                    out = np.full_like(raw, np.nan)
                    if np.any(finite):
                        q_fin, fl = log8_dequant(raw[finite])
                        out[finite] = q_fin
                        flushes.append(fl)
                    vals[j] = out

    rel_errs = []
    total_valid_ref = 0
    total_bad_q = 0
    for r_val, q_val in zip(ref, (vals[r] for r in roots), strict=True):
        ref_ok = np.isfinite(r_val)
        n_ref = int(np.count_nonzero(ref_ok))
        if n_ref == 0:
            continue
        total_valid_ref += n_ref
        q_ok = ref_ok & np.isfinite(q_val)
        bad = int(np.count_nonzero(ref_ok & ~np.isfinite(q_val)))
        total_bad_q += bad
        if np.any(q_ok):
            diff_sq = float(np.sum((q_val[q_ok] - r_val[q_ok]) ** 2))
            ref_sq = float(np.sum(r_val[q_ok] ** 2))
            l2_rel = float(np.sqrt(diff_sq / max(ref_sq, 1e-24)))
        else:
            l2_rel = domain_penalty
        if bad > 0:
            l2_rel += domain_penalty * (bad / n_ref)
        rel_errs.append(l2_rel)

    quant_err = float(np.mean(rel_errs)) if rel_errs else 0.0
    nonfinite_rate = (total_bad_q / total_valid_ref) if total_valid_ref else 0.0
    mean_flush = float(np.mean(flushes)) if flushes else 0.0
    return quant_err, nonfinite_rate, mean_flush


def pareto_frontier(points: list[CostBreakdown]) -> list[CostBreakdown]:
    """Extract non-dominated Pareto points minimizing (gates, depth, quant_error, energy_pj)."""
    unique: dict[tuple[int, int, float, float], CostBreakdown] = {}
    for p in points:
        key = (p.gates, p.depth, round(p.quant_error, 12), round(p.energy_pj, 9))
        if key not in unique or p.total_cost < unique[key].total_cost:
            unique[key] = p
    cand = list(unique.values())
    front = []
    for i, a in enumerate(cand):
        dominated = False
        for j, b in enumerate(cand):
            if i == j:
                continue
            if (
                b.gates <= a.gates
                and b.depth <= a.depth
                and b.quant_error <= a.quant_error + 1e-12
                and b.energy_pj <= a.energy_pj + 1e-12
                and (
                    b.gates < a.gates
                    or b.depth < a.depth
                    or b.quant_error < a.quant_error - 1e-12
                    or b.energy_pj < a.energy_pj - 1e-12
                )
            ):
                dominated = True
                break
        if not dominated:
            front.append(a)
    front.sort(key=lambda p: (p.total_cost, p.quant_error, p.gates, p.depth))
    return front


@dataclass(frozen=True)
class QuantRewriteReport:
    audit: RewriteAudit
    objective: CompositeObjective
    energy_model: HardwareEnergyModel
    initial: CostBreakdown
    final: CostBreakdown
    visited_count: int
    pareto: tuple[CostBreakdown, ...]


def rewrite_quant_aware(
    artifact: LoweredEmlArtifact,
    probe: ScalarProbeBatch,
    objective: CompositeObjective = CompositeObjective(),
    *,
    energy_model: HardwareEnergyModel | None = None,
    budget: int = 128,
    beam_width: int = 4,
    max_gate_growth: float = 0.25,
    include_depth_rules: bool = True,
) -> tuple[LoweredEmlArtifact, QuantRewriteReport]:
    """Lean-verified beam search minimizing C(T) = a*Gates + b*Depth + g*QuantErr + d*Energy.

    Preserves the exact Lean 4 proof admission and domain checks from
    ``eml.verified_rewrites`` without weakening any axiom or domain guard.
    """
    if max_gate_growth < 0.0:
        raise ValueError("max_gate_growth must be non-negative")
    if type(beam_width) is not int or beam_width < 1:
        raise ValueError("beam_width must be a positive integer")
    em = energy_model or HardwareEnergyModel.from_silicon_json()

    # Exact Lean 4 rule admission (identical to verified_rewrites.rewrite)
    rules = _candidates(include_depth_rules=include_depth_rules)
    source = _source(rules)
    fingerprint = _dependencies()
    _admit(source, len(rules), fingerprint)

    c = Circuit()
    memo: dict = {}
    roots = tuple(c.from_tree(t, memo) for t in artifact.outputs)
    live, init_gates, init_depth = _cost(c, roots)
    exact_ref = _eval_dag_exact_real(c, roots, live, probe)

    def evaluate_state(r: tuple[int, ...], nodes: list[int], g: int, d: int) -> CostBreakdown:
        qerr, nf, fl = eval_dag_log8(c, r, nodes, probe, exact_ref=exact_ref)
        epj = em.scalar_dag_energy_pj(g, len(nodes))
        tot = objective.score(g, d, qerr, epj)
        return CostBreakdown(g, d, qerr, epj, tot, nf, fl)

    init_bd = evaluate_state(roots, live, init_gates, init_depth)
    max_gates = init_gates + int(init_gates * max_gate_growth)

    # State tuple: (total_cost, breakdown, live, roots, steps)
    init_state = (init_bd.total_cost, init_bd, live, roots, ())
    best_state = init_state
    beam = [init_state]
    seen = {roots}
    visited_breakdowns = [init_bd]

    while budget > 0 and beam:
        prev_best = best_state[0]
        candidates = []
        for _, s_bd, s_live, s_roots, s_steps in beam:
            for j in reversed(s_live):
                if c.is_leaf(j):
                    continue
                for rule in rules:
                    for reverse in (False, True):
                        a, b = (rule.rhs, rule.lhs) if reverse else (rule.lhs, rule.rhs)
                        if isinstance(a, Leaf) or (
                            isinstance(a.left, Leaf) and isinstance(a.right, Leaf)
                        ):
                            continue
                        bindings = {}
                        if not _matches(a, c, j, bindings):
                            continue
                        budget -= 1
                        trial = _replace(c, s_roots, s_live, j, _instantiate(b, c, bindings))
                        if trial not in seen:
                            seen.add(trial)
                            nodes, size, height = _cost(c, trial)
                            if size <= max_gates:
                                bd = evaluate_state(trial, nodes, size, height)
                                visited_breakdowns.append(bd)
                                step = Rewrite(
                                    rule.theorem,
                                    reverse,
                                    s_bd.gates,
                                    size,
                                    s_bd.depth,
                                    height,
                                )
                                child = (bd.total_cost, bd, nodes, trial, s_steps + (step,))
                                candidates.append((bd.total_cost, len(child[4]), len(candidates), child))
                                if bd.total_cost < best_state[0] - 1e-12:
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
        if best_state[0] < prev_best - 1e-12:
            beam = [best_state]
        else:
            candidates.sort(key=lambda item: (item[0], item[1], item[2]))
            beam = [item[3] for item in candidates[:beam_width]]

    _, final_bd, final_live, final_roots, final_steps = best_state
    if not final_steps or final_bd.total_cost >= init_bd.total_cost - 1e-12:
        out_artifact = artifact
        final_bd = init_bd
        final_steps = ()
    else:
        out_artifact = LoweredEmlArtifact(_build_outputs(c, final_roots, final_live), final_bd.gates)

    obj_label = (
        f"composite(a={objective.alpha:g},b={objective.beta:g},"
        f"g={objective.gamma:g},d={objective.delta:g})"
    )
    audit = RewriteAudit(
        hashlib.sha256(source.encode()).hexdigest(),
        fingerprint,
        tuple(r.theorem for r in rules),
        final_steps,
        objective=obj_label,
    )
    report = QuantRewriteReport(
        audit=audit,
        objective=objective,
        energy_model=em,
        initial=init_bd,
        final=final_bd,
        visited_count=len(visited_breakdowns),
        pareto=tuple(pareto_frontier(visited_breakdowns)),
    )
    return out_artifact, report


# ---------------------------------------------------------------------------
# Vector / Attention Algebraic Equivalence Validation (center8 & SmoothLog8)
# ---------------------------------------------------------------------------

def _softmax_rows(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits, axis=-1, keepdims=True)
    ex = np.exp(shifted)
    return ex / np.sum(ex, axis=-1, keepdims=True)


@dataclass(frozen=True)
class VectorCandidateResult:
    name: str
    algebraic_identity: str
    fp64_max_abs_diff: float
    breakdown: CostBreakdown
    causal: bool = True
    notes: str = ""


def search_attention_center8(
    q: np.ndarray,
    k: np.ndarray,
    objective: CompositeObjective,
    *,
    causal_only: bool = False,
    energy_model: HardwareEnergyModel | None = None,
) -> tuple[VectorCandidateResult, list[VectorCandidateResult]]:
    """Validate C(T) on attention softmax(q @ k^T / sqrt(d)) equivalents.

    Candidates (all mathematically exact in real arithmetic because softmax is
    invariant to adding any query-dependent constant c_i = q_i . mu to all keys):
      * ``naive``:         encode q, k directly in Log8
      * ``center8``:       k' = k - k[0] (1-byte KV cache, 1 extra subtraction/elem)
      * ``center_mean``:   k' = k - mean(k, axis=0) (non-causal batch reduction)
      * ``center_median``: k' = k - median(k, axis=0) (robust to outlier k[0], higher cost)
    """
    q64 = np.asarray(q, dtype=np.float64)
    k64 = np.asarray(k, dtype=np.float64)
    if q64.ndim != 2 or k64.ndim != 2 or q64.shape[1] != k64.shape[1]:
        raise ValueError("q and k must be 2D matrices with matching head dimension d")
    t_q, d = q64.shape
    t_k = k64.shape[0]
    inv_sqrt_d = 1.0 / np.sqrt(float(d))
    em = energy_model or HardwareEnergyModel.from_silicon_json()

    ref_probs = _softmax_rows((q64 @ k64.T) * inv_sqrt_d)
    ref_norm = float(np.linalg.norm(ref_probs)) + 1e-24
    base_macs = t_q * t_k * d
    base_bytes = (t_q + t_k) * d  # 1 byte per Log8 element
    base_gates = base_macs
    base_depth = int(np.ceil(np.log2(max(d, 2)))) + 2  # dot reduction + softmax

    specs = [
        (
            "naive",
            "softmax((q @ k^T) / sqrt(d))",
            lambda kk: kk,
            0,      # extra gates
            0,      # extra depth
            0,      # extra vec ALU ops
            0,      # extra bytes moved
            True,   # causal streaming KV compatible
            "Direct Log8 encoding of q and k",
        ),
        (
            "center8",
            "softmax((q @ (k - k[0])^T) / sqrt(d)) == softmax((q @ k^T) / sqrt(d))",
            lambda kk: kk - kk[:1, :],
            t_k * d,
            1,
            t_k * d,
            d,      # broadcast k[0] once
            True,   # causal streaming KV compatible
            "Causal streaming-friendly first-key centering (0 extra KV bytes)",
        ),
        (
            "center_mean",
            "softmax((q @ (k - mean(k))^T) / sqrt(d)) == softmax((q @ k^T) / sqrt(d))",
            lambda kk: kk - np.mean(kk, axis=0, keepdims=True),
            2 * t_k * d,
            int(np.ceil(np.log2(max(t_k, 2)))) + 1,
            2 * t_k * d,
            t_k * d,  # extra pass over K for mean
            False,    # non-causal for streaming KV decode
            "Requires full-sequence mean reduction (non-causal for decode)",
        ),
        (
            "center_median",
            "softmax((q @ (k - median(k))^T) / sqrt(d)) == softmax((q @ k^T) / sqrt(d))",
            lambda kk: kk - np.median(kk, axis=0, keepdims=True),
            int(t_k * np.ceil(np.log2(max(t_k, 2))) * d) + t_k * d,
            int(np.ceil(np.log2(max(t_k, 2))) ** 2) + 1,
            int(t_k * np.ceil(np.log2(max(t_k, 2))) * d) + t_k * d,
            2 * t_k * d,
            False,    # non-causal for streaming KV decode
            "Robust to outlier k[0] sink token, but O(T log T) selection cost",
        ),
    ]

    q_log8, fl_q = log8_dequant(q64)
    results: list[VectorCandidateResult] = []
    for name, ident, shift_fn, extra_g, extra_d, extra_alu, extra_bytes, is_causal, notes in specs:
        if causal_only and not is_causal:
            continue
        k_shifted = shift_fn(k64)
        # Verify exact mathematical equivalence in float64 before Log8 scoring!
        cand_fp64 = _softmax_rows((q64 @ k_shifted.T) * inv_sqrt_d)
        fp64_diff = float(np.max(np.abs(cand_fp64 - ref_probs)))
        if fp64_diff > 1e-10:
            raise AssertionError(f"Equivalence check failed for {name}: max diff {fp64_diff}")
        k_log8, fl_k = log8_dequant(k_shifted)
        cand_probs = _softmax_rows((q_log8 @ k_log8.T) * inv_sqrt_d)
        qerr = float(np.linalg.norm(cand_probs - ref_probs) / ref_norm)
        gates = base_gates + extra_g
        depth = base_depth + extra_d
        epj = em.vector_op_energy_pj(base_macs, extra_alu, base_bytes + extra_bytes)
        tot = objective.score(gates, depth, qerr, epj)
        bd = CostBreakdown(gates, depth, qerr, epj, tot, 0.0, 0.5 * (fl_q + fl_k))
        results.append(VectorCandidateResult(name, ident, fp64_diff, bd, is_causal, notes))

    best = min(results, key=lambda r: (r.breakdown.total_cost, r.breakdown.gates, r.name))
    return best, results


def search_bilinear_smoothlog8(
    x: np.ndarray,
    w: np.ndarray,
    objective: CompositeObjective,
    *,
    alphas: tuple[float, ...] = (0.0, 0.2, 0.35, 0.5, 0.65, 0.8),
    folded_offline: bool = True,
    energy_model: HardwareEnergyModel | None = None,
) -> tuple[VectorCandidateResult, list[VectorCandidateResult]]:
    """Validate C(T) on bilinear projection X @ W^T with SmoothLog8 diagonal scaling.

    For ``folded_offline=True`` (the real LayerNorm/SwiGLU fold in ``qat_log8.py``),
    runtime MACs and energy are identical across all alphas, while a tiny offline
    rewrite penalty (or ``folded_offline=False`` runtime scale cost) distinguishes
    identity (``alpha=0.0``) when ``gamma=0``.
    """
    x64 = np.asarray(x, dtype=np.float64)
    w64 = np.asarray(w, dtype=np.float64)
    if x64.ndim != 2 or w64.ndim != 2 or x64.shape[1] != w64.shape[1]:
        raise ValueError("x [T, K] and w [N, K] must be 2D with matching K")
    t, k_dim = x64.shape
    n_dim = w64.shape[0]
    em = energy_model or HardwareEnergyModel.from_silicon_json()

    ref_y = x64 @ w64.T
    ref_norm = float(np.linalg.norm(ref_y)) + 1e-24
    act_max = np.max(np.abs(x64), axis=0)
    w_max = np.max(np.abs(w64), axis=0)
    base_macs = t * n_dim * k_dim
    base_bytes = (t + n_dim) * k_dim
    base_depth = int(np.ceil(np.log2(max(k_dim, 2))))

    results: list[VectorCandidateResult] = []
    for a in alphas:
        if a == 0.0:
            s = np.ones(k_dim, dtype=np.float64)
            name = "naive_identity"
            extra_g = 0
            extra_d = 0
            extra_alu = 0
            extra_bytes = 0
        else:
            raw_s = np.power(np.maximum(act_max, 1e-5), a) / np.power(
                np.maximum(w_max, 1e-5), 1.0 - a
            )
            s = np.where(act_max > 0.0, np.clip(raw_s, 1e-3, 1e3), 1.0)
            name = f"smooth_alpha_{a:g}"
            if folded_offline:
                # Zero runtime hardware ops; 1 compile-time scale transform token so
                # gamma=0 prefers untouched identity when there is no quant gain.
                extra_g = 1
                extra_d = 0
                extra_alu = 0
                extra_bytes = 0
            else:
                extra_g = t * k_dim
                extra_d = 1
                extra_alu = t * k_dim
                extra_bytes = k_dim

        x_s = x64 / s[None, :]
        w_s = w64 * s[None, :]
        fp64_diff = float(np.max(np.abs((x_s @ w_s.T) - ref_y)))
        if fp64_diff > 1e-8 * (float(np.max(np.abs(ref_y))) + 1.0):
            raise AssertionError(f"SmoothLog8 equivalence failed at alpha={a}: {fp64_diff}")
        xq, fl_x = log8_dequant(x_s)
        wq, fl_w = log8_dequant(w_s)
        qerr = float(np.linalg.norm((xq @ wq.T) - ref_y) / ref_norm)
        gates = base_macs + extra_g
        depth = base_depth + extra_d
        epj = em.vector_op_energy_pj(base_macs, extra_alu, base_bytes + extra_bytes)
        tot = objective.score(gates, depth, qerr, epj)
        bd = CostBreakdown(gates, depth, qerr, epj, tot, 0.0, 0.5 * (fl_x + fl_w))
        ident = "(X / s) @ (W * s)^T == X @ W^T" if a > 0.0 else "X @ W^T"
        results.append(VectorCandidateResult(name, ident, fp64_diff, bd))

    best = min(results, key=lambda r: (r.breakdown.total_cost, r.breakdown.gates, r.name))
    return best, results


def report_to_dict(report: QuantRewriteReport) -> dict[str, Any]:
    return {
        "audit": {
            "objective": report.audit.objective,
            "source_sha256": report.audit.source_sha256,
            "theorems": list(report.audit.theorems),
            "steps": [asdict(st) for st in report.audit.steps],
        },
        "objective": asdict(report.objective),
        "energy_model": asdict(report.energy_model),
        "initial": asdict(report.initial),
        "final": asdict(report.final),
        "visited_count": report.visited_count,
        "pareto": [asdict(p) for p in report.pareto],
    }
