"""EML DAG -> analog translinear silicon compiler ("Yosys for analog translinear").

Every EML gate ``eml(a, b) = exp(a) - ln(b)`` of a shared ``CompiledDagN`` / ``DagArenaN``
circuit becomes one ``EML_TL_CELL``: a temperature-compensated BiCMOS/SiGe HBT (or
subthreshold EKV MOS) translinear cell with

* exponential branch: antilog pair Q1/Q2 with common emitter driven by OA2;
  ``I_exp = I_ref * exp(dV / (n U_T))``, ``dV = k * V_a`` from the inverting attenuator OA1;
* logarithmic branch: log-ratio pair Q3/Q4 with common emitter driven by OA5; OA3 forces
  ``I_C3 = I_b + I_guard`` (Gate-0 guard current clamp, ``I_b > I_min > 0``) and produces
  ``V_b3 = n U_T ln(I_b / I_ref)``;
* Kirchhoff summing junction ``n4``: ``I_out = I_exp - V_b3 / R_L``, read out by the
  transimpedance stage OA4, in zero clock cycles.

Values travel as ratiometric voltages ``V = v * V_U(T) / s_w`` with a static per-wire
gain-staging factor ``s_w`` chosen from a range analysis; ``V_U = I_U * R_unit`` with a PTAT
unit current, so ``V_U / U_T`` is temperature independent to first order.

Epistemic grades used here:
  ANALYTICAL_DEVICE_MNA_SIMULATION  compact-model DC MNA (mna_engine.py); not a PDK, no silicon
  CERTIFIED_ARB_256B                ideal EML reference values in 256-bit Arb ball arithmetic
  ANALYTICAL_HARDWARE_MODEL         noise, bandwidth, energy, ADC/DAC and digital-CMOS figures
"""
from __future__ import annotations

import dataclasses
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
for p in (str(REPO), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from mna_engine import (KB, QE, Circuit, netlist_to_circuit, parse_netlist,  # noqa: E402
                        solve_dc, thermal_voltage)

T0 = 300.15  # TNOM = 27 C
GRADES = {
    "mna": "ANALYTICAL_DEVICE_MNA_SIMULATION",
    "ref": "CERTIFIED_ARB_256B",
    "hw": "ANALYTICAL_HARDWARE_MODEL",
}


# =====================================================================================
# Technology parameters
# =====================================================================================

@dataclass(frozen=True)
class TLParams:
    technology: str = "bicmos_sige"          # or "subthreshold_ekv"
    # value encoding
    I_U0: float = 10e-6                      # unit current at TNOM (value 1)
    V_U0: float = 0.25                       # unit voltage at TNOM (value 1)
    I_max: float = 200e-6                    # max branch current before gain staging
    I_leak: float = 1e-12                   # usable signal/reference floor
    I_compliance: float = 1e-2               # absolute branch-current envelope
    V_lin: float = 1.2                       # max linear wire swing
    V_sat: float = 1.5                       # op-amp output clip
    V_rail: float = 1.65                     # +-rails
    range_margin: float = 1.25
    # temperature compensation
    ptat: bool = True
    ptat_residual_per_K: float = 50e-6       # imperfect PTAT: I_U ~ T * (1 + eps (T - T0))
    # op-amp macro
    A0: float = 1e5
    sigma_vos: float = 0.2e-3                # input offset sigma at TNOM (bipolar, untrimmed)
    opamp_iq: float = 20e-6                  # quiescent current per op-amp
    gbw_per_amp: float = 2.5e12              # Hz per ampere of quiescent current
    en_opamp: float = 8e-9                   # V/sqrt(Hz)
    # devices (BJT SiGe HBT)
    IS: float = 2e-17
    BF: float = 200.0
    BR: float = 2.0
    VA: float = 80.0
    RE: float = 8.0                          # ohm at area 1 (scaled 1/area)
    XTI: float = 3.5
    EG: float = 1.12
    CJE: float = 20e-15
    CJC: float = 10e-15
    area: float = 4.0
    A_IS: float = 0.01                       # Pelgrom: sigma(dIS/IS) = A_IS / sqrt(area)
    sigma_is: float | None = 0.005           # explicit override (None -> Pelgrom)
    # devices (EKV subthreshold MOS)
    n_slope: float = 1.3
    VT0: float = 0.45
    KP: float = 300e-6
    W: float = 40e-6
    L: float = 4e-6
    A_VT: float = 4e-9                       # V*m: sigma(VT) = A_VT / sqrt(W L)
    # passives
    R_A1: float = 20e3
    sigma_r: float = 0.001
    guard_frac: float = 1e-6                 # I_guard = guard_frac * I_U0
    C_node: float = 0.2e-12

    def __post_init__(self):
        if not 0 < self.I_leak < self.I_U0 <= self.I_max <= self.I_compliance:
            raise ValueError("require leakage < unit current <= staging target <= compliance")
        if min(self.V_rail, self.V_sat, self.V_lin) <= 0:
            raise ValueError("positive voltage limits required")

    @property
    def swing(self):
        return min(self.V_sat, self.V_rail)

    def replace(self, **kw):
        return dataclasses.replace(self, **kw)

    @property
    def is_ekv(self):
        return self.technology == "subthreshold_ekv"

    @property
    def slope(self):
        return self.n_slope if self.is_ekv else 1.0

    @property
    def R_unit(self):
        return self.V_U0 / self.I_U0

    @property
    def sigma_is_eff(self):
        if self.is_ekv:
            return self.A_VT / math.sqrt(self.W * self.L) / (self.n_slope * thermal_voltage(T0))
        return self.sigma_is if self.sigma_is is not None else self.A_IS / math.sqrt(self.area)

    def I_U(self, T, ptat=None):
        ptat = self.ptat if ptat is None else ptat
        if not ptat:
            return self.I_U0 * np.ones_like(np.asarray(T, float))
        T = np.asarray(T, float)
        return self.I_U0 * (T / T0) * (1 + self.ptat_residual_per_K * (T - T0))

    def V_U(self, T, ptat=None):
        return self.I_U(T, ptat) * self.R_unit


def bicmos_sige(**kw) -> TLParams:
    return TLParams(**kw)


def subthreshold_ekv(**kw) -> TLParams:
    base = dict(technology="subthreshold_ekv", I_U0=10e-9, I_max=200e-9, A0=1e4,
                sigma_vos=1.0e-3, opamp_iq=200e-9, en_opamp=60e-9, R_A1=20e6)
    base.update(kw)
    return TLParams(**base)


# =====================================================================================
# DAG representation (refs: -1 = constant 1, -2-s = variable s, >=0 gate index)
# =====================================================================================

@dataclass
class EmlDag:
    gates: tuple
    roots: tuple
    n_vars: int
    var_names: dict = field(default_factory=dict)

    @property
    def n_gates(self):
        return len(self.gates)

    def depths(self):
        d = []
        for a, b in self.gates:
            d.append(1 + max(d[a] if a >= 0 else 0, d[b] if b >= 0 else 0))
        return d

    @property
    def depth(self):
        d = self.depths()
        return max((d[r] for r in self.roots if r >= 0), default=0)

    def levels(self):
        d = self.depths()
        out = {}
        for g, k in enumerate(d):
            out.setdefault(k, []).append(g)
        return [out[k] for k in sorted(out)]

    def tree_size(self):
        s = []
        for a, b in self.gates:
            s.append(1 + (s[a] if a >= 0 else 0) + (s[b] if b >= 0 else 0))
        return sum(s[r] for r in self.roots if r >= 0)

    def wire(self, ref):
        """Wire id: 0 = const one, 1+s = variable s, 1+n_vars+g = gate g."""
        if ref == -1:
            return 0
        if ref < -1:
            return 1 + (-2 - ref)
        return 1 + self.n_vars + ref

    @property
    def n_wires(self):
        return 1 + self.n_vars + self.n_gates

    def fanout(self):
        f = np.zeros(self.n_wires, int)
        for a, b in self.gates:
            f[self.wire(a)] += 1
            f[self.wire(b)] += 1
        for r in self.roots:
            f[self.wire(r)] += 1
        return f


def dag_from_compiled(cd) -> EmlDag:
    """From eml.lagrangian_compiler.CompiledDagN (shared gates, zero-based variable slots)."""
    n_vars = (max(cd.names) + 1) if cd.names else 0
    return EmlDag(tuple(tuple(g) for g in cd.gates), tuple(cd.roots), n_vars,
                  {s: str(v) for s, v in cd.names.items()})


def dag_from_trees(trees, n_vars=None) -> EmlDag:
    """Hash-cons TreeN roots (eml.tree_n) into a shared DAG."""
    from eml import tree_n as T
    if isinstance(trees, (T.EmlN, T.VarN, T.OneN)):
        trees = [trees]
    memo, gates = {}, []
    maxvar = -1

    def ref(t):
        nonlocal maxvar
        stack = [(t, False)]
        while stack:
            node, ready = stack.pop()
            if isinstance(node, T.OneN):
                memo[node] = -1
                continue
            if isinstance(node, T.VarN):
                maxvar = max(maxvar, node.index)
                memo[node] = -2 - node.index
                continue
            if isinstance(node, T.MacroIN):
                raise ValueError("macro i leaf is not realizable by a real translinear cell")
            if node in memo:
                continue
            if ready:
                key = (memo[node.left], memo[node.right])
                if ("g",) + key in memo:
                    memo[node] = memo[("g",) + key]
                else:
                    gates.append(key)
                    memo[("g",) + key] = len(gates) - 1
                    memo[node] = len(gates) - 1
            else:
                stack.extend(((node, True), (node.right, False), (node.left, False)))
        return memo[t]

    roots = tuple(ref(t) for t in trees)
    nv = (maxvar + 1) if n_vars is None else n_vars
    return EmlDag(tuple(gates), roots, nv, {})


def dag_to_trees(dag: EmlDag):
    from eml import tree_n as T
    wires = {-1: T.ONE_N}
    for s in range(dag.n_vars):
        wires[-2 - s] = T.VarN(s)
    for g, (a, b) in enumerate(dag.gates):
        wires[g] = T.EmlN(wires[a], wires[b])
    return [wires[r] for r in dag.roots]


def godel_roundtrip(dag: EmlDag, max_prefix_bytes=2_000_000) -> dict:
    """Encode through the native Rust DagArenaN Goedel codec and decode back.

    The Python wire format is the unfolded prefix serialization, so DAGs whose tree
    expansion exceeds ``max_prefix_bytes`` are skipped (reported, not hidden)."""
    from eml import tree_n as T
    if dag.tree_size() * 2 + 1 > max_prefix_bytes:
        return dict(godel_bits=None, roundtrip_equal=None,
                    skipped=f"unfolded prefix ~{2 * dag.tree_size() + 1} bytes > {max_prefix_bytes}")
    code = T.dagn_godel_encode(dag_to_trees(dag), dag.n_vars)
    back = dag_from_trees(T.dagn_godel_decode(code), dag.n_vars)
    same = (back.n_gates == dag.n_gates and _canon(back) == _canon(dag))
    return dict(godel_bits=int(code).bit_length(), roundtrip_equal=bool(same))


def _canon(dag):
    out = []
    memo = {}

    def key(r):
        if r < 0:
            return r
        return memo[r]
    for g, (a, b) in enumerate(dag.gates):
        memo[g] = ("e", key(a), key(b))
    return tuple(key(r) for r in dag.roots)


def unshare(dag: EmlDag, cap=50_000) -> EmlDag:
    """Unfold the shared DAG into a tree circuit (one cell per use)."""
    if dag.tree_size() > cap:
        raise ValueError(f"tree has {dag.tree_size()} cells > cap {cap}")
    gates = []

    def build(r):
        if r < 0:
            return r
        a, b = dag.gates[r]
        ra, rb = build(a), build(b)
        gates.append((ra, rb))
        return len(gates) - 1
    sys.setrecursionlimit(max(10000, sys.getrecursionlimit()))
    roots = tuple(build(r) for r in dag.roots)
    return EmlDag(tuple(gates), roots, dag.n_vars, dict(dag.var_names))


# =====================================================================================
# Ideal references
# =====================================================================================

def ideal_eval(dag: EmlDag, X):
    """Complex principal-branch evaluation. X: (P, n_vars). Returns wire values (P, n_wires)."""
    X = np.atleast_2d(np.asarray(X, complex))
    P = X.shape[0]
    W = np.zeros((P, dag.n_wires), complex)
    W[:, 0] = 1.0
    if dag.n_vars:
        W[:, 1:1 + dag.n_vars] = X[:, :dag.n_vars]
    off = 1 + dag.n_vars
    with np.errstate(all="ignore"):
        for g, (a, b) in enumerate(dag.gates):
            W[:, off + g] = np.exp(W[:, dag.wire(a)]) - np.log(W[:, dag.wire(b)])
    return W


def ideal_roots(dag, X):
    W = ideal_eval(dag, X)
    return W[:, [dag.wire(r) for r in dag.roots]]


def arb_reference(dag: EmlDag, X, prec=256, return_info=False):
    """256-bit Arb reference for the roots with Gate-0 cut-exact phase tracking.

    A wire is kept as ``r + k*pi*i`` (real Arb ball r, exact integer k) while it stays in
    that class: exp(r + k pi i) = (-1)^k e^r and Log(negative real) = ln|r| + pi i are then
    exact, so no ball ever straddles the negative real axis because of rounding. Other
    values fall back to complex ``acb``; a Log argument whose ball meets the cut is counted
    as ``cut_ambiguous`` (never silently resolved).
    Returns (values, max_radius) or (values, max_radius, info).
    """
    import flint
    old = flint.ctx.prec
    flint.ctx.prec = prec
    pi = flint.arb.pi()
    ambiguous = 0
    try:
        X = np.atleast_2d(np.asarray(X, complex))
        out = np.zeros((X.shape[0], len(dag.roots)), complex)
        rad = 0.0
        for p in range(X.shape[0]):
            w = {-1: ("r", flint.arb(1), 0)}
            for s in range(dag.n_vars):
                z = X[p, s]
                w[-2 - s] = (("r", flint.arb(float(z.real)), 0) if z.imag == 0
                             else ("c", flint.acb(float(z.real), float(z.imag))))
            for g, (a, b) in enumerate(dag.gates):
                A, Bv = w[a], w[b]
                ea = (A[1].exp() * (-1 if A[2] % 2 else 1)) if A[0] == "r" else A[1].exp()
                lb_real, kb, lb_c = None, 0, None
                if Bv[0] == "r" and Bv[2] == 0 and (Bv[1] > 0 or Bv[1] < 0):
                    if Bv[1] > 0:
                        lb_real = Bv[1].log()
                    else:
                        lb_real, kb = (-Bv[1]).log(), 1
                else:
                    zb = flint.acb(Bv[1], Bv[2] * pi) if Bv[0] == "r" else Bv[1]
                    if zb.real < 0 and not (zb.imag > 0 or zb.imag < 0):
                        ambiguous += 1
                    if Bv[0] == "r" and Bv[2] == 0:
                        ambiguous += 1  # ball contains zero
                    lb_c = zb.log()
                if A[0] == "r" and lb_real is not None:
                    w[g] = ("r", ea - lb_real, -kb)
                else:
                    za = flint.acb(ea) if A[0] == "r" else ea
                    w[g] = ("c", za - (flint.acb(lb_real, kb * pi) if lb_real is not None else lb_c))
            for j, r in enumerate(dag.roots):
                Z = w[r]
                if Z[0] == "r":
                    out[p, j] = complex(float(Z[1].mid()), float(Z[2] * math.pi))
                    rad = max(rad, float(Z[1].rad()))
                else:
                    z = Z[1]
                    out[p, j] = complex(float(z.real.mid()), float(z.imag.mid()))
                    rad = max(rad, float(z.real.rad()), float(z.imag.rad()))
        info = dict(cut_ambiguous=ambiguous, prec=prec)
        return (out, rad, info) if return_info else (out, rad)
    finally:
        flint.ctx.prec = old


# =====================================================================================
# Compiler: range analysis + per-cell design
# =====================================================================================

@dataclass
class TLCompiled:
    dag: EmlDag
    params: TLParams
    s_w: np.ndarray            # per-wire voltage gain staging
    s_e: np.ndarray            # per-gate exp-current scale
    s_bI: np.ndarray           # per-gate log-input-current scale
    k_gain: np.ndarray         # per-gate attenuator ratio RA2/RA1
    guard_static: np.ndarray   # per-gate bool: b <= 0 / complex on calibration set
    complex_wire: np.ndarray   # per-wire bool
    stats: dict

    @property
    def n_cells(self):
        return self.dag.n_gates

    def design(self, T, ptat=None, params=None):
        """Nominal component values at temperature T (fixed resistors, PTAT currents).

        Resistors and staging are fixed at compile time; ``params`` may override the
        temperature/current-reference behaviour (PTAT, residual, guard current)."""
        P = params or self.params
        IU = float(P.I_U(T, ptat))
        g = np.arange(self.dag.n_gates)
        sa = self.s_w[[self.dag.wire(a) for a, _ in self.dag.gates]] if self.dag.n_gates else np.zeros(0)
        sb = self.s_w[[self.dag.wire(b) for _, b in self.dag.gates]] if self.dag.n_gates else np.zeros(0)
        so = self.s_w[1 + self.dag.n_vars + g]
        return dict(
            RA1=np.full(len(g), P.R_A1), RA2=P.R_A1 * self.k_gain,
            RIN=P.R_unit * self.s_bI / sb,
            RL=self.s_e * P.slope * thermal_voltage(T0) / P.I_U0,
            RF=self.s_e * P.R_unit / so,
            IREF2=IU / self.s_e, IREF4=IU / self.s_bI,
            IGUARD=np.full(len(g), P.guard_frac * P.I_U0),
            s_a=sa, s_b=sb, s_out=so,
        )


def compile_translinear(dag: EmlDag, X_cal, params: TLParams | None = None) -> TLCompiled:
    P = params or TLParams()
    W = ideal_eval(dag, X_cal)
    absre = np.abs(W.real)
    finite = np.isfinite(W).all(axis=0)
    cplx = (np.abs(W.imag) > 1e-9 * np.maximum(1, np.abs(W.real))).any(axis=0) | ~finite
    vmax = np.where(np.isfinite(absre), absre, 0).max(axis=0)
    s_w = np.maximum(1.0, P.range_margin * vmax * P.V_U0 / min(P.V_lin, P.swing))
    n = dag.n_gates
    s_e = np.ones(n); s_bI = np.ones(n); guard = np.zeros(n, bool)
    a_min = np.zeros(n)
    a_max = np.zeros(n); b_min = np.zeros(n); b_max = np.zeros(n)
    for g, (a, b) in enumerate(dag.gates):
        wa, wb = W[:, dag.wire(a)], W[:, dag.wire(b)]
        ar = np.where(np.isfinite(wa.real), wa.real, 0.0)
        br = np.where(np.isfinite(wb.real), wb.real, 0.0)
        guard[g] = bool(cplx[dag.wire(a)] or cplx[dag.wire(b)] or np.any(br <= 0))
        a_min[g] = ar.min()
        a_max[g] = ar.max()
        bpos = br[br > 0]
        b_min[g] = bpos.min() if bpos.size else 0.0
        b_max[g] = bpos.max() if bpos.size else 1.0
        s_e[g] = max(1.0, P.range_margin * math.exp(min(a_max[g], 700)) * P.I_U0 / P.I_max)
        s_bI[g] = max(1.0, P.range_margin * b_max[g] * P.I_U0 / P.I_max)
    staging_limit = P.I_U0 / P.I_leak
    range_failed = bool(np.any(s_e > staging_limit) or np.any(s_bI > staging_limit) or not finite.all())
    for g,(a,b) in enumerate(dag.gates):
        low_a = W[:,dag.wire(a)].real.min()
        range_failed |= bool(low_a < math.log(P.I_leak / P.I_U0) + math.log(s_e[g])
                             or 0 < b_min[g] < P.I_leak / P.I_U0 * s_bI[g])
    # Limit actual components even in a diagnostic compilation of an impossible design.
    s_e = np.minimum(s_e, staging_limit)
    s_bI = np.minimum(s_bI, staging_limit)
    sa = s_w[[dag.wire(a) for a, _ in dag.gates]] if n else np.zeros(0)
    k_gain = P.slope * sa * thermal_voltage(T0) / P.V_U0
    i_exp_min = P.I_U0 / s_e * np.exp(np.minimum(a_min, 700))
    i_log_min = np.where(b_min > 0, b_min * P.I_U0 / s_bI, 0.0)
    pos = i_log_min[i_log_min > 0]
    branch_min = np.concatenate([pos, i_exp_min, P.I_U0 / s_e, P.I_U0 / s_bI])
    dyn = P.I_max / branch_min.min() if n and not range_failed else float("inf")
    stats = dict(
        cells=n, depth=dag.depth, tree_cells=dag.tree_size(),
        guard_static_trips=int(guard.sum()),
        complex_wires=int(cplx.sum()),
        max_wire_scale=float(s_w.max()) if s_w.size else 1.0,
        max_exp_scale=float(s_e.max()) if n else 1.0,
        max_abs_value=float(vmax.max()) if vmax.size else 0.0,
        min_log_current_A=float(pos.min()) if pos.size else None,
        current_dynamic_range_dB=float(20 * math.log10(dyn)) if np.isfinite(dyn) else None,
        max_exp_argument=float(a_max.max()) if n else 0.0,
        current_range_or_overflow_failure=range_failed,
        realizable=bool(not guard.any() and not range_failed and not cplx.any()),
    )
    return TLCompiled(dag, P, s_w, s_e, s_bI, k_gain, guard, cplx, stats)


# =====================================================================================
# SPICE netlist emission
# =====================================================================================

def _fmt(x):
    return f"{float(x):.10g}"


def _mismatch_draw(comp: TLCompiled, rng, n_samples, T, sigma_is=None, sigma_vos=None, sigma_r=None):
    """Per-gate, per-sample mismatch: arrays (n_gates, n_samples)."""
    P = comp.params
    n = comp.dag.n_gates
    sis = P.sigma_is_eff if sigma_is is None else sigma_is
    svos = P.sigma_vos if sigma_vos is None else sigma_vos
    sr = P.sigma_r if sigma_r is None else sigma_r
    z = lambda: rng.standard_normal((n, n_samples))  # noqa: E731
    d = {f"dIS{k}": sis * z() for k in (1, 2, 3, 4)}
    tfac = float(T) / T0  # bipolar offset drift ~ PTAT
    d.update({f"VOS{k}": svos * tfac * z() for k in (1, 2, 3, 4, 5)})
    d.update({f"dR_{k}": sr * z() for k in ("RA1", "RA2", "RIN", "RL", "RF")})
    return d


def _instance_params(comp, T, mm=None, j=0, ptat=None):
    P = comp.params
    D = comp.design(T, ptat)
    UT = float(thermal_voltage(T))
    out = []
    for g in range(comp.dag.n_gates):
        f = (lambda key: 1.0) if mm is None else (lambda key: 1.0 + mm[f"dR_{key}"][g, j])
        prm = dict(
            RA1=D["RA1"][g] * f("RA1"), RA2=D["RA2"][g] * f("RA2"), RIN=D["RIN"][g] * f("RIN"),
            RL=D["RL"][g] * f("RL"), RF=D["RF"][g] * f("RF"),
            IREF2=D["IREF2"][g], IREF4=D["IREF4"][g], IGUARD=D["IGUARD"][g],
            A0=P.A0, VSAT=P.swing, IQ=P.opamp_iq,
        )
        for k in (1, 2, 3, 4, 5):
            prm[f"VOS{k}"] = 0.0 if mm is None else mm[f"VOS{k}"][g, j]
        for k in (1, 2, 3, 4):
            dis = 0.0 if mm is None else mm[f"dIS{k}"][g, j]
            if P.is_ekv:
                # dI/I = -dVT/(n UT)  ->  gate-referred threshold shift
                prm[f"DVT{k}"] = -dis * P.n_slope * UT
            else:
                prm[f"AQ{k}"] = P.area * math.exp(dis)
        out.append(prm)
    return out


_CELL_PORTS = "va vb out vcc vee"


def _cell_body(P: TLParams):
    """SPICE body of EML_TL_CELL. Device lines differ for BJT and EKV technologies."""
    if P.is_ekv:
        def dev(nm, c, b, e, k):
            return [f"VDT{k} {b} {b}_g{k} DC {{DVT{k}}}",
                    f"M{nm} {c} {b}_g{k} {e} vee NEKV W={_fmt(P.W)} L={_fmt(P.L)}"]
    else:
        def dev(nm, c, b, e, k):
            return [f"Q{nm} {c} {b} {e} QNPN {{AQ{k}}}"]
    L = ["* --- exponential branch: inverting attenuator + antilog pair (Q1 out, Q2 ref)",
         "RA1 va n1 {RA1}",
         "RA2 n1 o1 {RA2}",
         "XOA1 0 n1 o1 vcc vee OPAMP A0={A0} VSAT={VSAT} VOS={VOS1} IQ={IQ}"]
    L += dev("2", "nc2", "o1", "ne", 2)
    L += ["IREF2 vcc nc2 DC {IREF2}",
          "XOA2 0 nc2 ne vcc vee OPAMP A0={A0} VSAT={VSAT} VOS={VOS2} IQ={IQ}"]
    L += dev("1", "n4", "0", "ne", 1)
    L += ["* --- logarithmic branch: Gate-0 guard clamp + log-ratio pair (Q3 in, Q4 ref)",
          "RIN vb n3 {RIN}",
          "IGUARD vcc n3 DC {IGUARD}",
          "XOA3 n3 0 b3 vcc vee OPAMP A0={A0} VSAT={VSAT} VOS={VOS3} IQ={IQ}"]
    L += dev("3", "n3", "b3", "nl", 3)
    L += dev("4", "nc4", "0", "nl", 4)
    L += ["IREF4 vcc nc4 DC {IREF4}",
          "XOA5 0 nc4 nl vcc vee OPAMP A0={A0} VSAT={VSAT} VOS={VOS5} IQ={IQ}",
          "* --- KCL summing junction n4: I_out = I_exp - V_b3/RL ; TIA readout",
          "RL b3 n4 {RL}",
          "RF n4 out {RF}",
          "XOA4 0 n4 out vcc vee OPAMP A0={A0} VSAT={VSAT} VOS={VOS4} IQ={IQ}"]
    return L


def emit_spice_netlist(dag_or_comp, name="eml_tl", *, X_cal=None, inputs=None, T=T0,
                       params: TLParams | None = None, mc_seed=None, ptat=None) -> str:
    """Emit a flat-instantiated SPICE (.cir) netlist of the compiled translinear circuit.

    ``inputs``: one input vector (n_vars,) driving the DC input sources. ``mc_seed``: draw
    one Monte Carlo mismatch instance (IS via BJT area factor / VT via gate offset source,
    op-amp offsets, resistor ratios). Output nodes and scales are recorded in ``*@`` comments.
    """
    comp = dag_or_comp if isinstance(dag_or_comp, TLCompiled) else compile_translinear(
        dag_or_comp, X_cal if X_cal is not None else np.ones((1, max(1, dag_or_comp.n_vars))), params)
    P, dag = comp.params, comp.dag
    if comp.stats["current_range_or_overflow_failure"]:
        raise ValueError("design exceeds current range or finite representation")
    mm = None
    if mc_seed is not None:
        mm = _mismatch_draw(comp, np.random.default_rng(mc_seed), 1, T)
    inst = _instance_params(comp, T, mm, 0, ptat)
    VU = float(P.V_U(T, ptat))
    x = np.zeros(dag.n_vars) if inputs is None else np.asarray(inputs, float).ravel()
    ln = [f"* {name}: EML DAG -> translinear EML_TL_CELL netlist ({P.technology})",
          f"* grade: {GRADES['mna']}; generated by translinear_compiler.py; not a foundry PDK",
          f"* cells={dag.n_gates} depth={dag.depth} vars={dag.n_vars} roots={len(dag.roots)}",
          "* value encoding: V(wire) = v * VU(T) / s_w  (ratiometric, PTAT unit current)",
          f"*@VU {_fmt(VU)}",
          f"*@TECH {P.technology}"]
    for j, r in enumerate(dag.roots):
        ln.append(f"*@OUT {j} {_wire_node(dag, r)} {_fmt(comp.s_w[dag.wire(r)])}")
    for g in np.flatnonzero(comp.guard_static):
        ln.append(f"*@GUARD XG{g} DOMAIN_GUARD_TRIPPED")
    ln += [".OPTIONS TNOM=27 GMIN=1e-12 RELTOL=1e-9",
           f".TEMP {_fmt(T - 273.15)}"]
    if P.is_ekv:
        ln.append(f".MODEL NEKV NMOS(LEVEL=44 VTO={_fmt(P.VT0)} KP={_fmt(P.KP)} "
                  f"NSLOPE={_fmt(P.n_slope)} TCV=1m)")
    else:
        ln.append(f".MODEL QNPN NPN(IS={_fmt(P.IS)} BF={_fmt(P.BF)} BR={_fmt(P.BR)} VAF={_fmt(P.VA)} "
                  f"RE={_fmt(P.RE)} CJE={_fmt(P.CJE)} CJC={_fmt(P.CJC)} XTI={_fmt(P.XTI)} EG={_fmt(P.EG)})")
    ln += [".SUBCKT OPAMP inp inn out vcc vee PARAMS: A0=1e5 VSAT=1.5 VOS=0 IQ=20u",
           "B1 out 0 V={VSAT}*tanh({A0}*(V(inp)-V(inn)+{VOS})/{VSAT})",
           "IQ vcc vee DC {IQ}",
           ".ENDS OPAMP"]
    defaults = "RA1=20k RA2=1k RIN=25k RL=2.5k RF=25k IREF2=10u IREF4=10u IGUARD=10p A0=1e5 VSAT=1.5 IQ=20u " \
               "VOS1=0 VOS2=0 VOS3=0 VOS4=0 VOS5=0 " + \
               ("DVT1=0 DVT2=0 DVT3=0 DVT4=0" if P.is_ekv else "AQ1=1 AQ2=1 AQ3=1 AQ4=1")
    ln.append(f".SUBCKT EML_TL_CELL {_CELL_PORTS} PARAMS: {defaults}")
    ln += _cell_body(P)
    ln.append(".ENDS EML_TL_CELL")
    ln += ["* --- bias rails and ratiometric input sources",
           f"VCC vcc 0 DC {_fmt(P.V_rail)}",
           f"VEE vee 0 DC {_fmt(-P.V_rail)}",
           f"VONE w_one 0 DC {_fmt(VU / comp.s_w[0])}"]
    for s in range(dag.n_vars):
        ln.append(f"VX{s} w_x{s} 0 DC {_fmt(x[s] * VU / comp.s_w[1 + s])}")
    ln.append("* --- one EML_TL_CELL per shared EML gate")
    for g, (a, b) in enumerate(dag.gates):
        kv = " ".join(f"{k}={_fmt(v)}" for k, v in inst[g].items())
        ln.append(f"XG{g} {_wire_node(dag, a)} {_wire_node(dag, b)} w_g{g} vcc vee EML_TL_CELL {kv}")
    ln += [".OP", ".END"]
    return "\n".join(ln) + "\n"


def _wire_node(dag, ref):
    if ref == -1:
        return "w_one"
    if ref < -1:
        return f"w_x{-2 - ref}"
    return f"w_g{ref}"


def netlist_meta(text: str) -> dict:
    meta = dict(outputs=[], VU=None, guards=[])
    for line in text.splitlines():
        if line.startswith("*@VU"):
            meta["VU"] = float(line.split()[1])
        elif line.startswith("*@OUT"):
            _, j, node, s = line.split()
            meta["outputs"].append((int(j), node, float(s)))
        elif line.startswith("*@GUARD"):
            meta["guards"].append(line.split()[1])
        elif line.startswith("*@TECH"):
            meta["tech"] = line.split()[1]
    return meta


def check_netlist_connectivity(text: str) -> dict:
    """Check subcircuit port counts and structural DC paths to ground."""
    parsed = parse_netlist(text)
    ckt, info = netlist_to_circuit(parsed)
    # Conductive paths only: current sources, MOS gates and op-amp inputs
    # consume no DC voltage constraint. Ignore solver GMIN in topology audits.
    graph = {i:set() for i in range(-1,ckt.n_nodes)}
    def link(i,j):
        graph[i].add(j)
        graph[j].add(i)
    for i,j,*_ in (*ckt.R,*ckt.V):
        link(i,j)
    for out,*_ in ckt.E:
        link(out,-1)
    for c,b,e,*_ in ckt.Q:
        link(c,b)
        link(b,e)
    for d,g,s,bulk,*_ in ckt.M:
        link(d,s)
    seen,stack = {-1},[-1]
    while stack:
        unseen = graph[stack.pop()]-seen
        seen.update(unseen)
        stack.extend(unseen)
    dangling = sorted(name for name,i in ckt.nodes.items() if i not in seen)
    return dict(nodes=ckt.n_nodes, unknowns=ckt.n_unknowns, devices=info["devices"],
                dangling=dangling, ok=not dangling, analyses=parsed.analyses,
                subckts=sorted(parsed.subckts))


def simulate_netlist(text: str, backend="sparse") -> dict:
    """Solve the whole flattened netlist with one global MNA Newton-Raphson."""
    ckt, info = netlist_to_circuit(text)
    meta = netlist_meta(text)
    res = solve_dc(ckt, 1, backend=backend)
    vals = []
    for j, node, s in sorted(meta["outputs"]):
        vals.append(float(res.v(node)[0]) * s / meta["VU"])
    return dict(values=np.array(vals), converged=bool(res.converged.all()),
                iterations=res.iterations, unknowns=ckt.n_unknowns, devices=info["devices"])


# =====================================================================================
# Per-cell batched MNA simulation (levelized; exact for ideal-output op-amp stages)
# =====================================================================================

def _cell_circuit(P: TLParams, prm: dict, T):
    c = Circuit(T=T)
    c.add_V("va", "0", prm["VA"], "VA")
    c.add_V("vb", "0", prm["VB"], "VB")
    c.add_V("vcc", "0", P.V_rail, "VCC")
    c.add_V("vee", "0", -P.V_rail, "VEE")
    A0, VS = P.A0, P.swing

    def dev(nm, cc, bb, ee, k):
        if P.is_ekv:
            c.add_V(bb, f"{bb}_g{k}", prm[f"DVT{k}"], f"VDT{k}")
            c.add_M(cc, f"{bb}_g{k}", ee, "vee",
                    dict(N=P.n_slope, VT0=P.VT0, KP=P.KP, TCV=1e-3, W=P.W, L=P.L), nm)
        else:
            c.add_Q(cc, bb, ee, dict(IS=P.IS, BF=P.BF, BR=P.BR, VA=P.VA, RE=P.RE, XTI=P.XTI,
                                     EG=P.EG, AREA=prm[f"AQ{k}"]), nm)
    c.add_R("va", "n1", prm["RA1"], "RA1")
    c.add_R("n1", "o1", prm["RA2"], "RA2")
    c.add_E("o1", "0", "n1", A0, VS, prm["VOS1"], "OA1")
    dev("Q2", "nc2", "o1", "ne", 2)
    c.add_I("vcc", "nc2", prm["IREF2"], "IREF2")
    c.add_E("ne", "0", "nc2", A0, VS, prm["VOS2"], "OA2")
    dev("Q1", "n4", "0", "ne", 1)
    c.add_R("vb", "n3", prm["RIN"], "RIN")
    c.add_I("vcc", "n3", prm["IGUARD"], "IGUARD")
    c.add_E("b3", "n3", "0", A0, VS, prm["VOS3"], "OA3")
    dev("Q3", "n3", "b3", "nl", 3)
    dev("Q4", "nc4", "0", "nl", 4)
    c.add_I("vcc", "nc4", prm["IREF4"], "IREF4")
    c.add_E("nl", "0", "nc4", A0, VS, prm["VOS5"], "OA5")
    c.add_R("b3", "n4", prm["RL"], "RL")
    c.add_R("n4", "out", prm["RF"], "RF")
    c.add_E("out", "0", "n4", A0, VS, prm["VOS4"], "OA4")
    for k in range(5):
        c.add_I("vcc", "vee", P.opamp_iq, f"OA{k + 1}.IQ")
    return c


def _initial_guess(c: Circuit, P: TLParams, prm, T, B):
    UT = thermal_voltage(T) * np.ones(B)
    n = P.slope
    x = np.zeros((B, c.n_unknowns))
    if P.is_ekv:
        vp0 = (P.V_rail - P.VT0) / n
        ispec = 2 * n * P.KP * (P.W / P.L) * UT ** 2

        def vsrc(I):
            return -P.V_rail + vp0 - UT * np.log(np.maximum(I, 1e-30) / ispec)
    else:
        IS = P.IS * P.area

        def vsrc(I):
            return -UT * np.log(np.maximum(I, 1e-30) / IS)
    va, vb = prm["VA"], prm["VB"]
    ib = np.maximum(vb / prm["RIN"], 0) + prm["IGUARD"]
    k = prm["RA2"] / prm["RA1"]
    a = k * va / (n * UT)
    guess = dict(va=va, vb=vb, vcc=P.V_rail, vee=-P.V_rail, o1=-k * va,
                 ne=vsrc(prm["IREF2"]), nl=vsrc(prm["IREF4"]),
                 b3=n * UT * np.log(ib / prm["IREF4"]))
    guess["out"] = np.clip(prm["RF"] * (prm["IREF2"] * np.exp(np.minimum(a, 50)) - guess["b3"] / prm["RL"]),
                           -P.swing, P.swing)
    # virtual grounds settle where A(vp - vn + V_os) = 0 (0 V would saturate the stages)
    guess.update(n1=prm["VOS1"], nc2=prm["VOS2"], n3=-prm["VOS3"], nc4=prm["VOS5"], n4=prm["VOS4"])
    if P.is_ekv:
        guess["o1_g2"] = guess["o1"] - prm["DVT2"]; guess["b3_g3"] = guess["b3"] - prm["DVT3"]
        guess["0_g1"] = -prm["DVT1"]; guess["0_g4"] = -prm["DVT4"]
    for nm, v in guess.items():
        if nm in c.nodes:
            x[:, c.nodes[nm]] = v
    for a_, b_, r, nm in c.R:
        if nm.endswith(".RE") and b_ >= 0:
            x[:, a_] = x[:, b_]
    return x


def simulate_translinear_mna(comp: TLCompiled, X, *, T=T0, n_mc=0, seed=0, ptat=None,
                             sigma_is=None, sigma_vos=None, sigma_r=None,
                             params_override: TLParams | None = None, return_wires=False):
    """Levelized nonlinear MNA of the whole compiled circuit.

    Each topological level of cells is solved as one batched Newton-Raphson (batch =
    cells x Monte Carlo trials x input points). Because every cell output is an op-amp
    (VCVS) output, downstream loading does not feed back, so this equals the global
    netlist solve (verified by ``simulate_netlist`` in the tests).

    Returns dict with ``values`` (S, P, roots) in value units, ``converged`` fraction,
    ``guard_dynamic`` (gates whose OA3 saturated / log input current <= guard current).
    """
    P = params_override or comp.params
    if comp.stats["current_range_or_overflow_failure"]:
        raise ValueError("design exceeds current range or finite representation")
    dag = comp.dag
    X = np.atleast_2d(np.asarray(X, float))
    Pn = X.shape[0]
    S = max(1, n_mc)
    B0 = S * Pn
    VU = float(P.V_U(T, ptat))
    rng = np.random.default_rng(seed)
    mm = _mismatch_draw(comp, rng, S, T, sigma_is, sigma_vos, sigma_r) if n_mc > 0 else None
    D = comp.design(T, ptat, P)
    wires = {0: np.full(B0, VU / comp.s_w[0])}
    for s in range(dag.n_vars):
        wires[1 + s] = np.tile(X[:, s], S) * VU / comp.s_w[1 + s]
    off = 1 + dag.n_vars
    conv_all, it_all = [], 0
    guard_dyn = np.zeros(dag.n_gates, bool)
    sat_out = np.zeros(dag.n_gates, bool)
    current_fault = np.zeros(dag.n_gates, bool)
    for level in dag.levels():
        G = np.array(level)
        nG = len(G)
        rep = lambda arr: np.repeat(np.asarray(arr)[G], B0)  # noqa: E731
        prm = dict(VA=np.concatenate([wires[dag.wire(dag.gates[g][0])] for g in G]),
                   VB=np.concatenate([wires[dag.wire(dag.gates[g][1])] for g in G]))
        for key in ("RA1", "RA2", "RIN", "RL", "RF", "IREF2", "IREF4", "IGUARD"):
            prm[key] = rep(D[key])
        for k in (1, 2, 3, 4, 5):
            prm[f"VOS{k}"] = (np.zeros(nG * B0) if mm is None else
                              np.concatenate([np.repeat(mm[f"VOS{k}"][g], Pn) for g in G]))
        if mm is not None:
            for key in ("RA1", "RA2", "RIN", "RL", "RF"):
                prm[key] = prm[key] * (1 + np.concatenate([np.repeat(mm[f"dR_{key}"][g], Pn) for g in G]))
        UT = float(thermal_voltage(T))
        for k in (1, 2, 3, 4):
            dis = (np.zeros(nG * B0) if mm is None else
                   np.concatenate([np.repeat(mm[f"dIS{k}"][g], Pn) for g in G]))
            if P.is_ekv:
                prm[f"DVT{k}"] = -dis * P.n_slope * UT
            else:
                prm[f"AQ{k}"] = P.area * np.exp(dis)
        B = nG * B0
        c = _cell_circuit(P, prm, T)
        x0 = _initial_guess(c, P, prm, T, B)
        res = solve_dc(c, B, x0=x0)
        conv_all.append(res.converged)
        it_all += res.iterations
        vout = res.v("out").reshape(nG, B0)
        b3 = res.v("b3").reshape(nG, B0)
        ib = (prm["VB"] / prm["RIN"]).reshape(nG, B0)
        # Recover collector/drain currents by KCL at the two summing nodes.
        n3,n4 = res.v("n3"),res.v("n4")
        exp_i = (res.v("out")-n4)/prm["RF"] + (res.v("b3")-n4)/prm["RL"] - 1e-12*n4
        log_i = (prm["VB"]-n3)/prm["RIN"] + prm["IGUARD"] - 1e-12*n3
        for branch in (exp_i,log_i,prm["IREF2"],prm["IREF4"]):
            bad = (~np.isfinite(branch)) | (branch < P.I_leak) | (branch > P.I_compliance)
            current_fault[G] |= bad.reshape(nG,B0).any(axis=1)
        for node in ("out", "o1", "ne", "nl", "b3"):
            at_rail = np.abs(res.v(node)) >= 0.98 * P.swing
            sat_out[G] |= at_rail.reshape(nG, B0).any(axis=1)
        for j, g in enumerate(G):
            wires[off + g] = vout[j]
            guard_dyn[g] = bool(np.any(ib[j] <= prm["IGUARD"].reshape(nG, B0)[j]) or
                                np.any(np.abs(b3[j]) > 0.98 * P.swing))
    vals = np.stack([wires[dag.wire(r)] * comp.s_w[dag.wire(r)] / VU for r in dag.roots], axis=-1)
    out = dict(values=vals.reshape(S, Pn, len(dag.roots)),
               converged=float(np.mean(np.concatenate(conv_all))) if conv_all else 1.0,
               newton_iterations=it_all, guard_dynamic=guard_dyn, saturated=sat_out,
               guard_dynamic_trips=int(guard_dyn.sum()), saturated_cells=int(sat_out.sum()),
               T=float(T), VU=VU)
    out["current_compliance_cells"] = int(current_fault.sum())
    out["operating_point_valid"] = bool(not current_fault.any() and not sat_out.any()
                                        and not guard_dyn.any() and out["converged"] == 1
                                        and np.all(np.abs(X*VU/comp.s_w[1:off]) <= P.V_rail))
    if return_wires:
        out["wires"] = {k: v.reshape(S, Pn) * comp.s_w[k] / VU for k, v in wires.items()}
    return out


def ideal_device_params(P: TLParams) -> TLParams:
    """Near-ideal devices: used to validate the MNA solver against the Arb reference."""
    return P.replace(A0=1e9, BF=1e9, BR=1e9, VA=1e9, RE=0.0, sigma_vos=0.0, sigma_r=0.0,
                     sigma_is=0.0, guard_frac=1e-12, ptat_residual_per_K=0.0, V_sat=50.0)


# =====================================================================================
# Noise, bandwidth, energy (ANALYTICAL_HARDWARE_MODEL)
# =====================================================================================

def adjoint_sensitivities(dag: EmlDag, W_row, root=0):
    """d(root)/d(wire) by reverse mode on ideal real values (|.| for complex)."""
    adj = np.zeros(dag.n_wires)
    adj[dag.wire(dag.roots[root])] = 1.0
    off = 1 + dag.n_vars
    for g in range(dag.n_gates - 1, -1, -1):
        a, b = dag.gates[g]
        w = adj[off + g]
        if w == 0:
            continue
        va = W_row[dag.wire(a)]
        vb = W_row[dag.wire(b)]
        adj[dag.wire(a)] += w * float(np.abs(np.exp(va)))
        adj[dag.wire(b)] += w * float(-1 / np.abs(vb)) if np.abs(vb) > 0 else 0.0
    return adj


def cell_physics(comp: TLCompiled, X, T=T0):
    """Per-cell currents, bandwidth, noise PSD (value^2/Hz) and power at nominal operation."""
    P, dag = comp.params, comp.dag
    D = comp.design(T)
    W = ideal_eval(dag, X).real
    W = np.where(np.isfinite(W), W, 0.0)
    n = dag.n_gates
    UT = float(thermal_voltage(T))
    IU = float(P.I_U(T))
    q, kT = QE, KB * T
    rows = []
    for g, (a, b) in enumerate(dag.gates):
        av = W[:, dag.wire(a)]
        bv = np.maximum(W[:, dag.wire(b)], 1e-30)
        I2 = D["IREF2"][g]
        I1 = I2 * np.exp(np.minimum(av, 50))
        I4 = D["IREF4"][g]
        I3 = bv * IU / comp.s_bI[g] + D["IGUARD"][g]
        k = comp.k_gain[g]
        se = comp.s_e[g]
        so = D["s_out"][g]
        RF, RL, RIN = D["RF"][g], D["RL"][g], D["RIN"][g]
        nUT = P.slope * UT
        en2 = P.en_opamp ** 2
        S_exp = (2 * q * I1 / I2 ** 2 + np.exp(2 * np.minimum(av, 50)) *
                 (2 * q / I2 + ((1 + k) ** 2 * en2 + 4 * kT * P.R_A1 * k * (k + 1)) / nUT ** 2))
        S_log = 2 * q / I3 + 2 * q / I4 + (4 * kT / RIN + en2 / RIN ** 2) / I3 ** 2
        S_sum = (4 * kT / RL + 4 * kT / RF) * (se / IU) ** 2 + en2 * (1 + RF / RL) ** 2 * (so / float(P.V_U(T))) ** 2
        gbw = P.gbw_per_amp * P.opamp_iq
        f_op = gbw / (1 + max(RF / RL, k))
        f_log = np.min(I3) / (2 * math.pi * nUT * P.C_node)
        f_ref = min(I2, I4) / (2 * math.pi * nUT * P.C_node)
        f_cell = float(min(f_op, f_log, f_ref))
        I_branch = np.mean(I1 + I2 + I3 + I4 + np.abs(W[:, 1 + dag.n_vars + g]) * IU / se)
        p_cell = 2 * P.V_rail * (5 * P.opamp_iq + I_branch)
        rows.append(dict(S=np.asarray(S_exp + S_log + S_sum), f=f_cell, P=float(p_cell),
                         I3_min=float(np.min(I3)), I1_max=float(np.max(I1))))
    return rows


def analog_cost(comp: TLCompiled, X, bits, T=T0):
    """Latency, energy per evaluation and integrated output noise for a target precision."""
    rows = cell_physics(comp, X, T)
    dag = comp.dag
    if not rows:
        return dict(latency_s=0.0, energy_J=0.0, noise_rms=np.zeros(len(dag.roots)), power_W=0.0)
    tset = np.array([(bits + 1) * math.log(2) / (2 * math.pi * r["f"]) for r in rows])
    arrive = np.zeros(dag.n_gates)
    for g, (a, b) in enumerate(dag.gates):
        arrive[g] = tset[g] + max(arrive[a] if a >= 0 else 0.0, arrive[b] if b >= 0 else 0.0)
    latency = float(max(arrive[r] for r in dag.roots if r >= 0))
    power = float(sum(r["P"] for r in rows))
    W = ideal_eval(dag, X).real
    W = np.where(np.isfinite(W), W, 0.0)
    off = 1 + dag.n_vars
    noise = []
    for j in range(len(dag.roots)):
        var = 0.0
        for p in range(W.shape[0]):
            adj = adjoint_sensitivities(dag, W[p], j)
            var += sum(adj[off + g] ** 2 * rows[g]["S"][p] * (math.pi / 2) * rows[g]["f"]
                       for g in range(dag.n_gates))
        noise.append(math.sqrt(var / W.shape[0]))
    return dict(latency_s=latency, energy_J=power * latency, power_W=power,
                noise_rms=np.array(noise), f_min_Hz=float(min(r["f"] for r in rows)),
                min_log_current_A=float(min(r["I3_min"] for r in rows)),
                max_exp_current_A=float(max(r["I1_max"] for r in rows)))


# ADC/DAC and digital CMOS models -------------------------------------------------------

ADC_FOM_WALDEN = 5e-15     # J per conversion step (state-of-the-art SAR, low/mid resolution)
ADC_FOM_SCHREIER_DB = 180  # dB, thermal-noise-limited high-resolution regime
DIGITAL_GATE_16B = {"28nm": 1.6e-12, "7nm": 0.30e-12}  # J per EML gate (exp+ln+sub) at 16 bit
DIGITAL_FLOOR = {"28nm": 40e-15, "7nm": 8e-15}


def adc_energy(bits, fom_w=ADC_FOM_WALDEN, fom_s_db=ADC_FOM_SCHREIER_DB):
    """E_ADC = max(FoM_W * 2^ENOB, Schreier thermal bound) per conversion."""
    bits = np.asarray(bits, float)
    walden = fom_w * 2.0 ** bits
    sndr = 6.02 * bits + 1.76
    schreier = 0.5 * 10 ** ((sndr - fom_s_db) / 10)
    return np.maximum(walden, schreier)


def dac_energy(bits):
    return 0.5 * adc_energy(bits)


def digital_gate_energy(bits, node="28nm"):
    bits = np.asarray(bits, float)
    return DIGITAL_GATE_16B[node] * (bits / 16.0) ** 2 + DIGITAL_FLOOR[node]


def enob_from_error(err_rms, full_scale):
    if not np.isfinite([err_rms, full_scale]).all() or err_rms < 0 or full_scale <= 0:
        return float("nan")
    if err_rms == 0:
        return 24.0
    return float(np.clip(math.log2(full_scale / (math.sqrt(12) * err_rms)), -10, 24))


def crossover_table(n_inputs, n_outputs, n_gates, enob_analog, analog_energy_fn,
                    bits_range=range(4, 17), native_ops=None):
    """ADC/DAC crossover kill-test. analog_energy_fn(bits) -> analog core J/eval."""
    rows = []
    for b in bits_range:
        e_core = analog_energy_fn(b)
        feasible = bool(np.isfinite(enob_analog) and enob_analog >= b)
        ana_sensor = n_outputs * float(adc_energy(b)) + e_core
        ana_dio = n_inputs * float(dac_energy(b)) + ana_sensor
        row = dict(bits=b, analog_feasible=feasible, analog_core_J=e_core,
                   analog_sensor_native_J=ana_sensor, analog_digital_io_J=ana_dio,
                   adc_J=float(adc_energy(b)), dac_J=float(dac_energy(b)),
                   input_dac_total_J=n_inputs*float(dac_energy(b)),
                   output_adc_total_J=n_outputs*float(adc_energy(b)))
        for node in DIGITAL_GATE_16B:
            eg = float(digital_gate_energy(b, node))
            ops_lit = n_gates * eg
            ops_nat = (native_ops if native_ops is not None else n_gates) * 0.5 * eg
            row[f"digital_{node}_eml_literal_J"] = ops_lit
            row[f"digital_{node}_native_J"] = ops_nat
            row[f"digital_{node}_sensor_native_J"] = n_inputs * float(adc_energy(b)) + ops_nat
            row[f"winner_sensor_{node}"] = ("analog" if feasible and ana_sensor < row[f"digital_{node}_sensor_native_J"]
                                            else "digital")
            row[f"winner_digital_io_{node}"] = ("analog" if feasible and ana_dio < ops_nat else "digital")
        rows.append(row)
    cross = {}
    for node in DIGITAL_GATE_16B:
        for mode in ("sensor", "digital_io"):
            wins = [r["bits"] for r in rows if r[f"winner_{mode}_{node}"] == "analog"]
            cross[f"{mode}_{node}_max_analog_win_bits"] = max(wins) if wins else None
    return rows, cross


# =====================================================================================
# Standard workloads
# =====================================================================================

def standard_workloads():
    """The four nonlinear EML workloads, lowered by eml.lagrangian_compiler (real mode)."""
    import sympy as sp
    from eml.lagrangian_compiler import lower_to_eml_dagn, science_catalog, var
    rng = np.random.default_rng(20261213)
    W = {}
    x, y = var(0, "x"), var(1, "y")
    lse = (x.exp() + y.exp()).log_l()
    cd = lower_to_eml_dagn([lse], real=True)
    Xl = np.column_stack([rng.uniform(-2, 2, 12), rng.uniform(-2, 2, 12)])
    W["sm_partition_lse"] = dict(dag=dag_from_compiled(cd), X=Xl, inputs=2, outputs=1,
                                 native_ops=int(sp.count_ops(lse.expr)),
                                 description="2-input softmax partition / log-sum-exp ln(e^x+e^y)")
    cat = science_catalog()
    hill = cat["bio_hill_allosteric_switch"]
    Xh = np.column_stack([rng.uniform(0.3, 3.0, 12), np.ones(12), rng.uniform(1.0, 3.0, 12)])
    W["bio_hill_switch"] = dict(dag=dag_from_compiled(hill.compiled), X=Xh, inputs=3, outputs=1,
                                native_ops=7, description="cooperative Hill / sigmoid switch 1/(1+(K/S)^n)")
    fhn = cat["bio_fitzhugh_nagumo_neuron"].system.block("step")
    Xf = np.column_stack([rng.uniform(-1.5, 1.5, 8), rng.uniform(-0.4, 1.0, 8), np.full(8, 0.5),
                          np.full(8, 0.08), np.full(8, 0.7), np.full(8, 0.8), np.full(8, 0.1)])
    W["bio_fitzhugh_nagumo"] = dict(dag=dag_from_compiled(fhn), X=Xf, inputs=7, outputs=2,
                                    native_ops=30, description="FitzHugh-Nagumo RK2-midpoint step (v, w)")
    ratio = x / y
    cd = lower_to_eml_dagn([ratio], real=True)
    g = rng.uniform(0.8, 1.25, 12)
    Xr = np.column_stack([g * rng.uniform(0.5, 2.0, 12), g * rng.uniform(0.5, 2.0, 12)])
    W["sensor_ratio_frontend"] = dict(dag=dag_from_compiled(cd), X=Xr, inputs=2, outputs=1,
                                      native_ops=1,
                                      description="calibration-free dual-channel ratio x/y (common gain g cancels)")
    return W


def chain_workload(kind: str, d: int, n_points=10, seed=7):
    """Depth-d cascades: 'log_chain' (b-port, attenuating), 'exp_chain' (a-port,
    amplifying) and 'exp_tower' (exp(exp(...)), dynamic-range explosion)."""
    rng = np.random.default_rng(seed + d)
    if kind == "log_chain":
        gates, prev = [], -2  # var 0 = x0
        for k in range(1, d + 1):
            gates.append((-2 - k, prev))
            prev = len(gates) - 1
        dag = EmlDag(tuple(gates), (prev,), d + 1)
        X = np.column_stack([rng.uniform(1.0, 3.0, n_points)] +
                            [rng.uniform(0.5, 1.0, n_points) for _ in range(d)])
        return dag, X
    if kind == "exp_chain":
        gates, prev = [], -2
        for k in range(1, d + 1):
            gates.append((prev, -2 - k))
            prev = len(gates) - 1
        dag = EmlDag(tuple(gates), (prev,), d + 1)
        X = np.zeros((n_points, d + 1))
        X[:, 0] = rng.uniform(0.2, 0.8, n_points)
        w = X[:, 0].copy()
        for k in range(1, d + 1):
            u = rng.uniform(0.2, 0.8, n_points)
            X[:, k] = np.exp(np.exp(w) - u)
            w = u
        return dag, X
    if kind == "exp_tower":
        gates, prev = [], -2
        for _ in range(d):
            gates.append((prev, -1))
            prev = len(gates) - 1
        dag = EmlDag(tuple(gates), (prev,), 1)
        X = rng.uniform(0.0, 1.0, (n_points, 1))
        return dag, X
    raise ValueError(kind)


def evaluate_accuracy(comp: TLCompiled, X, *, T=T0, n_mc=16, seed=0, ptat=None, bits=10, **kw):
    """MNA vs Arb reference: systematic + mismatch error, analytical noise, ENOB."""
    ref, rad = arb_reference(comp.dag, X)
    sim = simulate_translinear_mna(comp, X, T=T, n_mc=n_mc, seed=seed, ptat=ptat, **kw)
    vals = sim["values"]
    err = vals - ref.real[None]
    finite = np.isfinite(err)
    err_f = np.where(finite, err, np.nan)
    cost = analog_cost(comp, X, bits, T)
    noise = cost["noise_rms"]
    span = np.ptp(ref.real, axis=0)
    fs = np.maximum(np.maximum(span, np.abs(ref.real).max(axis=0)), 1e-12)  # FS = max(span, peak |out|)
    rms_static = np.sqrt(np.nanmean(err_f ** 2, axis=(0, 1)))
    rms_total = np.sqrt(rms_static ** 2 + noise ** 2)
    enob = [enob_from_error(r, f) for r, f in zip(rms_total, fs)]
    rel = np.nanmax(np.abs(err_f) / np.maximum(np.abs(ref.real[None]), 1e-12))
    return dict(ref_imag_max=float(np.abs(ref.imag).max()), arb_radius=rad,
                rms_error=rms_static.tolist(), noise_rms=noise.tolist(),
                rms_total=rms_total.tolist(), full_scale=fs.tolist(), enob=enob,
                enob_min=min(enob) if sim["operating_point_valid"] and np.all(np.isfinite(enob)) else float("nan"),
                max_rel_error=float(rel) if np.isfinite(rel) else None,
                nonfinite=int((~finite).sum()), converged=sim["converged"],
                guard_dynamic_trips=sim["guard_dynamic_trips"], saturated_cells=sim["saturated_cells"],
                energy_J=cost["energy_J"], latency_s=cost["latency_s"], power_W=cost["power_W"],
                f_min_Hz=cost.get("f_min_Hz"), sim=sim, cost=cost)
