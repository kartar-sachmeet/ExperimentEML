"""Batched nonlinear Modified Nodal Analysis (MNA) DC solver with Newton-Raphson.

Device models (DC):
  * R, independent I and V sources;
  * saturating op-amp macro ``B out 0 V=VSAT*tanh(A0*(V(inp)-V(inn)+VOS)/VSAT)``
    (finite open-loop gain, input offset, output clipping at the rails);
  * NPN BJT, Ebers-Moll transport model with Early effect (Gummel-Poon q_b = 1 - Vbc/VA),
    finite BF/BR and ohmic emitter resistance RE (internal node), area factor scaling
    IS*area and RE/area as in SPICE, IS(T) with XTI/EG;
  * NMOS simplified EKV (constant slope factor n, bulk-referred, forward minus reverse
    ln^2 interpolation valid from weak to strong inversion; no mobility degradation,
    no short-channel effects).

The solver works on a batch: one topology, element parameters given per batch member,
so Monte Carlo trials, temperatures and input points are solved in one vectorized
Newton loop. Junction voltages use SPICE ``pnjlim`` limiting; every node has GMIN to
ground. Two linear-solve backends: batched dense LU (small circuits) and one sparse
LU on the block-diagonal batch system (large netlists).

Epistemic grade: ANALYTICAL_DEVICE_MNA_SIMULATION. These are compact DC device models,
not a foundry PDK; nothing here is a silicon measurement.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sps
import scipy.sparse.linalg as spla

KB = 1.380649e-23
QE = 1.602176634e-19
GMIN = 1e-12
EXP_LIM = 80.0


def thermal_voltage(T):
    return KB * np.asarray(T, float) / QE


# ---------------------------------------------------------------------------------
# Circuit description
# ---------------------------------------------------------------------------------

@dataclass
class Circuit:
    """Flat circuit. Node '0' (or 'gnd') is ground. Parameters may be scalars or (B,)."""

    nodes: dict = field(default_factory=dict)
    R: list = field(default_factory=list)      # (n1, n2, ohms, name)
    I: list = field(default_factory=list)      # (n+, n-, amps, name): flows n+ -> source -> n-
    V: list = field(default_factory=list)      # (n+, n-, volts, name)
    E: list = field(default_factory=list)      # (out, inp, inn, A0, VSAT, VOS, name)
    Q: list = field(default_factory=list)      # (c, b, e, params-dict, name) NPN
    M: list = field(default_factory=list)      # (d, g, s, b, params-dict, name) NMOS EKV
    T: object = 300.15

    def node(self, name):
        name = str(name)
        if name.lower() in ("0", "gnd"):
            return -1
        if name not in self.nodes:
            self.nodes[name] = len(self.nodes)
        return self.nodes[name]

    def add_R(self, a, b, r, name=""):
        self.R.append((self.node(a), self.node(b), r, name))

    def add_I(self, a, b, i, name=""):
        self.I.append((self.node(a), self.node(b), i, name))

    def add_V(self, a, b, v, name=""):
        self.V.append((self.node(a), self.node(b), v, name))

    def add_E(self, out, inp, inn, A0, vsat, vos=0.0, name=""):
        self.E.append((self.node(out), self.node(inp), self.node(inn), A0, vsat, vos, name))

    def add_Q(self, c, b, e, params, name=""):
        """NPN; params keys IS BF BR VA RE XTI EG AREA. RE>0 creates an internal node."""
        p = dict(params)
        re_ohm = p.get("RE", 0.0)
        area = p.get("AREA", 1.0)
        if np.any(np.asarray(re_ohm) > 0):
            ei = f"{name or 'q'}#ei{len(self.Q)}"
            self.add_R(ei, e, np.asarray(re_ohm) / np.asarray(area), f"{name}.RE")
            e = ei
        self.Q.append((self.node(c), self.node(b), self.node(e), p, name))

    def add_M(self, d, g, s, b, params, name=""):
        self.M.append((self.node(d), self.node(g), self.node(s), self.node(b), dict(params), name))

    @property
    def n_nodes(self):
        return len(self.nodes)

    @property
    def n_unknowns(self):
        return self.n_nodes + len(self.V) + len(self.E)


# ---------------------------------------------------------------------------------
# Newton-Raphson solver
# ---------------------------------------------------------------------------------

def _bcast(x, B):
    a = np.asarray(x, float)
    return np.broadcast_to(a, (B,)) if a.ndim == 0 else a


def _pnjlim(vnew, vold, vt, vcrit):
    """SPICE junction-voltage limiting (vectorized)."""
    out = vnew.copy()
    m = (vnew > vcrit) & (np.abs(vnew - vold) > 2 * vt)
    if np.any(m):
        vo = vold[m]
        vn = vnew[m]
        t = vt[m]
        arg = 1 + (vn - vo) / t
        lim = np.where(vo > 0,
                       np.where(arg > 0, vo + t * np.log(np.maximum(arg, 1e-300)), vcrit[m]),
                       t * np.log(np.maximum(vn / t, 1e-300)))
        out[m] = np.clip(lim, vo - 2*t, vo + 2*t)
    return out


def _safe_exp(x):
    """exp with linear continuation above EXP_LIM; returns (value, derivative)."""
    xc = np.minimum(x, EXP_LIM)
    e = np.exp(xc)
    val = np.where(x > EXP_LIM, e * (1 + x - EXP_LIM), e)
    return val, e


class _Stamper:
    def __init__(self, N, B):
        self.N, self.B = N, B
        self.rows, self.cols, self.vals = [], [], []
        self.f = np.zeros((B, N + 1))

    def J(self, r, c, v):
        r, c = np.broadcast_arrays(np.atleast_1d(r), np.atleast_1d(c))
        v = np.asarray(v, float)
        if v.ndim == 1:  # per-batch value for a single entry
            v = v[:, None]
        self.rows.append(np.where(r < 0, self.N, r))
        self.cols.append(np.where(c < 0, self.N, c))
        self.vals.append(np.broadcast_to(v, (self.B, len(r))))

    def F(self, r, v):
        r = np.atleast_1d(r)
        r = np.where(r < 0, self.N, r)
        v = np.broadcast_to(np.asarray(v, float).reshape(self.B, -1), (self.B, len(r)))
        np.add.at(self.f, (slice(None), r), v)

    def assemble(self):
        rows = np.concatenate(self.rows)
        cols = np.concatenate(self.cols)
        vals = np.concatenate(self.vals, axis=1)
        keep = (rows < self.N) & (cols < self.N)
        return rows[keep], cols[keep], vals[:, keep], self.f[:, : self.N]


@dataclass
class SolveResult:
    x: np.ndarray            # (B, n_unknowns)
    converged: np.ndarray    # (B,) bool
    iterations: int
    circuit: Circuit
    max_residual: np.ndarray

    def v(self, node):
        idx = self.circuit.nodes[node] if isinstance(node, str) else node
        return self.x[:, idx]

    def branch_current(self, kind, k):
        off = self.circuit.n_nodes + (k if kind == "V" else len(self.circuit.V) + k)
        return self.x[:, off]


def _device_eval(ckt, x, B, vt, lim_state):
    """Return lists of linearized device stamps (BJT and MOS) evaluated at limited voltages."""
    nn = ckt.n_nodes

    def volt(idx):
        idx = np.asarray(idx)
        v = np.zeros((B, len(idx)))
        m = idx >= 0
        v[:, m] = x[:, idx[m]]
        return v

    out = {}
    if ckt.Q:
        c = np.array([q[0] for q in ckt.Q]); b = np.array([q[1] for q in ckt.Q]); e = np.array([q[2] for q in ckt.Q])
        P = lim_state["Qp"]
        vbe = volt(b) - volt(e)
        vbc = volt(b) - volt(c)
        if "vbe" in lim_state:
            vbe = _pnjlim(vbe, lim_state["vbe"], P["vt"], P["vcrit"])
            vbc = _pnjlim(vbc, lim_state["vbc"], P["vt"], P["vcrit"])
        lim_state["vbe"], lim_state["vbc"] = vbe, vbc
        IS, BF, BR, VA, t = P["IS"], P["BF"], P["BR"], P["VA"], P["vt"]
        eF, dF = _safe_exp(vbe / t)
        eR, dR = _safe_exp(vbc / t)
        IF = IS * (eF - 1); IR = IS * (eR - 1)
        gF = IS * dF / t; gR = IS * dR / t
        qb = 1 - vbc / VA
        qbc = np.maximum(qb, 0.05)
        dq = np.where(qb > 0.05, -1 / VA, 0.0)
        Ic = (IF - IR) * qbc - IR / BR
        Ib = IF / BF + IR / BR
        dIc_be = gF * qbc
        dIc_bc = -gR * qbc + (IF - IR) * dq - gR / BR
        dIb_be = gF / BF
        dIb_bc = gR / BR
        out["Q"] = (c, b, e, vbe, vbc, Ic, Ib, dIc_be, dIc_bc, dIb_be, dIb_bc)
    if ckt.M:
        d = np.array([m[0] for m in ckt.M]); g = np.array([m[1] for m in ckt.M])
        s = np.array([m[2] for m in ckt.M]); bb = np.array([m[3] for m in ckt.M])
        P = lim_state["Mp"]
        vg, vs, vd, vb_ = volt(g) - volt(bb), volt(s) - volt(bb), volt(d) - volt(bb), None
        n, VT0, Ispec, t = P["n"], P["VT0"], P["Ispec"], P["vt"]
        vp = (vg - VT0) / n

        def branch(vx):
            u = (vp - vx) / (2 * t)
            uc = np.minimum(u, 40.0)
            lg = np.where(u > 40.0, u, np.log1p(np.exp(uc)))
            sig = 1 / (1 + np.exp(-np.clip(u, -700, 700)))
            i = Ispec * lg * lg
            di_du = Ispec * 2 * lg * sig
            return i, di_du / (2 * t)  # derivative wrt (vp - vx)

        iF, gFm = branch(vs)
        iR, gRm = branch(vd)
        Id = iF - iR
        # dId/dvg = (gF - gR)/n ; dId/dvs = -gF ; dId/dvd = +gR ; bulk = -(sum)
        out["M"] = (d, g, s, bb, Id, (gFm - gRm) / n, -gFm, gRm)
    return out


def solve_dc(ckt: Circuit, B: int = 1, x0=None, *, max_iter=60, vtol=1e-9, itol=1e-13,
             backend="auto", gain_steps=None, gmin_steps=False, _fallback=True):
    """Solve the DC operating point of ``ckt`` for a batch of B parameter sets.

    gain_steps: optional sequence of op-amp gain caps used as a continuation homotopy
    (the solution at each cap seeds the next); the final step uses the true A0.
    """
    N = ckt.n_unknowns
    nn = ckt.n_nodes
    T = _bcast(ckt.T, B)
    vt = thermal_voltage(T)
    lim = {}
    if ckt.Q:
        def qp(key, default):
            return np.stack([_bcast(q[3].get(key, default), B) for q in ckt.Q], axis=1)
        T0 = 300.15
        IS0 = qp("IS", 1e-16) * qp("AREA", 1.0)
        XTI = qp("XTI", 3.0); EG = qp("EG", 1.12)
        Tm = T[:, None]
        IS = IS0 * (Tm / T0) ** XTI * np.exp(EG * QE / KB * (1 / T0 - 1 / Tm))
        vtm = np.broadcast_to(vt[:, None], IS.shape)
        lim["Qp"] = dict(IS=IS, BF=qp("BF", 100.0), BR=qp("BR", 1.0), VA=qp("VA", 50.0),
                         vt=vtm, vcrit=vtm * np.log(vtm / (math.sqrt(2) * IS)))
    if ckt.M:
        def mp(key, default):
            return np.stack([_bcast(m[4].get(key, default), B) for m in ckt.M], axis=1)
        T0 = 300.15
        Tm = T[:, None]
        n = mp("N", 1.3)
        VT0 = mp("VT0", 0.45) - mp("TCV", 1.0e-3) * (Tm - T0)
        KP = mp("KP", 300e-6) * (Tm / T0) ** (-1.5)
        WL = mp("W", 10e-6) / mp("L", 1e-6)
        vtm = np.broadcast_to(vt[:, None], n.shape)
        lim["Mp"] = dict(n=n, VT0=VT0, Ispec=2 * n * KP * WL * vtm ** 2, vt=vtm)

    x = np.zeros((B, N)) if x0 is None else np.array(np.broadcast_to(x0, (B, N)), float)
    use_sparse = backend == "sparse" or (backend == "auto" and N > 200)

    # ---- vectorized element tables -------------------------------------------------
    def stack(vals):
        return np.stack([_bcast(v, B) for v in vals], axis=1) if vals else np.zeros((B, 0))
    Ra = np.array([e[0] for e in ckt.R], int); Rb = np.array([e[1] for e in ckt.R], int)
    G = 1.0 / stack([e[2] for e in ckt.R]) if ckt.R else np.zeros((B, 0))
    Ia = np.array([e[0] for e in ckt.I], int); Ib_ = np.array([e[1] for e in ckt.I], int)
    Iv = stack([e[2] for e in ckt.I])
    Va = np.array([e[0] for e in ckt.V], int); Vb = np.array([e[1] for e in ckt.V], int)
    Vv = stack([e[2] for e in ckt.V]); Vr = nn + np.arange(len(ckt.V))
    Eo = np.array([e[0] for e in ckt.E], int); Ep = np.array([e[1] for e in ckt.E], int)
    Em = np.array([e[2] for e in ckt.E], int)
    EA = stack([e[3] for e in ckt.E]); ES = stack([e[4] for e in ckt.E]); EV = stack([e[5] for e in ckt.E])
    Er = nn + len(ckt.V) + np.arange(len(ckt.E))
    ones = lambda k: np.ones((B, k))

    def newton(x, cap, gmin, active):
        lim.pop("vbe", None); lim.pop("vbc", None)
        conv = np.zeros(B, bool)
        kcl = np.full(B, np.inf)
        it_used = 0
        A = np.minimum(EA, cap) if cap is not None else EA
        for it in range(max_iter):
            it_used += 1
            xp = np.concatenate([x[:, :nn], np.zeros((B, 1))], axis=1)  # index -1 -> ground
            st = _Stamper(N, B)
            idx = np.arange(nn)
            st.J(idx, idx, np.full((B, nn), gmin))
            st.F(idx, gmin * x[:, :nn])
            if len(Ra):
                i = G * (xp[:, Ra] - xp[:, Rb])
                st.J(np.concatenate([Ra, Ra, Rb, Rb]), np.concatenate([Ra, Rb, Ra, Rb]),
                     np.concatenate([G, -G, -G, G], axis=1))
                st.F(np.concatenate([Ra, Rb]), np.concatenate([i, -i], axis=1))
            if len(Ia):
                st.F(np.concatenate([Ia, Ib_]), np.concatenate([Iv, -Iv], axis=1))
            if len(Va):
                ib = x[:, Vr]
                st.F(np.concatenate([Va, Vb]), np.concatenate([ib, -ib], axis=1))
                k = len(Va)
                st.J(np.concatenate([Va, Vb, Vr, Vr]), np.concatenate([Vr, Vr, Va, Vb]),
                     np.concatenate([ones(k), -ones(k), ones(k), -ones(k)], axis=1))
                st.F(Vr, xp[:, Va] - xp[:, Vb] - Vv)
            if len(Eo):
                ib = x[:, Er]
                u = A * (xp[:, Ep] - xp[:, Em] + EV) / ES
                th = np.tanh(u)
                s2 = 1 - th * th
                k = len(Eo)
                st.F(Eo, ib)
                st.J(Eo, Er, ones(k))
                st.F(Er, xp[:, Eo] - ES * th)
                st.J(np.concatenate([Er, Er, Er]), np.concatenate([Eo, Ep, Em]),
                     np.concatenate([ones(k), -A * s2, A * s2], axis=1))
            dev = _device_eval(ckt, x, B, vt, lim)
            if "Q" in dev:
                c, b, e, vbe, vbc, Ic, Ib, dce, dcc, dbe, dbc = dev["Q"]
                # linearize about limited voltages: I(x) ~ I(vlim) + g (v(x) - vlim)
                dvbe = (xp[:, b] - xp[:, e]) - vbe
                dvbc = (xp[:, b] - xp[:, c]) - vbc
                Icl = Ic + dce * dvbe + dcc * dvbc
                Ibl = Ib + dbe * dvbe + dbc * dvbc
                st.F(c, Icl); st.F(b, Ibl); st.F(e, -(Icl + Ibl))
                # d/dvb = d/dvbe + d/dvbc ; d/dve = -d/dvbe ; d/dvc = -d/dvbc
                for row, gbe, gbc in ((c, dce, dcc), (b, dbe, dbc)):
                    st.J(row, b, gbe + gbc); st.J(row, e, -gbe); st.J(row, c, -gbc)
                    st.J(e, b, -(gbe + gbc)); st.J(e, e, gbe); st.J(e, c, gbc)
            if "M" in dev:
                d, g, s, bb, Id, gg, gs, gd = dev["M"]
                st.F(d, Id); st.F(s, -Id)
                gb = -(gg + gs + gd)
                for col, gv in ((g, gg), (s, gs), (d, gd), (bb, gb)):
                    st.J(d, col, gv); st.J(s, col, -gv)

            rows, cols, vals, f = st.assemble()
            if use_sparse:
                Rr = (rows[None, :] + N * np.arange(B)[:, None]).ravel()
                Cc = (cols[None, :] + N * np.arange(B)[:, None]).ravel()
                Jm = sps.csc_matrix((vals.ravel(), (Rr, Cc)), shape=(B * N, B * N))
                try:
                    dx = spla.spsolve(Jm, -f.ravel()).reshape(B, N)
                except Exception:  # pragma: no cover
                    dx = np.full((B, N), np.nan)
            else:
                flat = rows * N + cols
                Jd = np.zeros((B, N * N))
                np.add.at(Jd, (slice(None), flat), vals)
                Jd = Jd.reshape(B, N, N)
                try:
                    dx = np.linalg.solve(Jd, -f[..., None])[..., 0]
                except np.linalg.LinAlgError:
                    dx = np.stack([np.linalg.lstsq(Jd[j], -f[j], rcond=None)[0] for j in range(B)])
            finite_step = np.isfinite(dx).all(axis=1)
            dx[~finite_step] = 0
            dx[~active] = 0.0
            step = np.max(np.abs(dx[:, :nn]), axis=1) if nn else np.zeros(B)
            scale = np.where(step > 2.0, 2.0 / np.maximum(step, 1e-300), 1.0)
            if len(Eo):
                # op-amp input limiter: |u| may grow at most geometrically per iteration
                dxp = np.concatenate([dx[:, :nn], np.zeros((B, 1))], axis=1)
                du = A * (dxp[:, Ep] - dxp[:, Em]) / ES
                un = u + du
                flip = (np.sign(un) != np.sign(u)) & (np.abs(u) > 1.0)
                L = np.where(flip, 0.5, np.maximum(3.0, 3.0 * np.abs(u)))
                over = (np.abs(un) > L) & ~(flip & (np.abs(un) <= L))
                tgt = np.where(flip, np.sign(un) * L, np.sign(un) * L)
                su = np.where(over, (tgt - u) / np.where(du == 0, 1, du), 1.0)
                su = np.clip(su, 1e-3, 1.0)
                scale = np.minimum(scale, su.min(axis=1))
            x = x + dx * scale[:, None]
            kcl = np.max(np.abs(f[:, :nn]), axis=1) if nn else np.zeros(B)
            cur_scale = np.max(np.abs(x[:, nn:]), axis=1) if N > nn else np.zeros(B)
            source_ok = (np.abs(f[:,nn:]) <= vtol + 1e-9*np.abs(x[:, :nn]).max(axis=1)[:,None]).all(axis=1)
            conv = (finite_step & source_ok & (step * scale < vtol + 1e-9 * np.max(np.abs(x[:, :nn]), axis=1))
                    & (kcl < itol + 1e-9 * cur_scale)) | ~active
            if np.all(conv) and it > 0:
                break
        return x, conv & active | ~active, kcl, it_used

    total_it = 0
    active = np.ones(B, bool)
    x_start = x.copy()
    if gmin_steps:
        for gm in (1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8, 1e-9, 1e-10, 1e-11):
            x, _, _, n_it = newton(x, None, gm, active)
            total_it += n_it
    for cap in list(gain_steps or []):
        x, _, _, n_it = newton(x, cap, GMIN, active)
        total_it += n_it
    x, conv, res, n_it = newton(x, None, GMIN, active)
    total_it += n_it
    if not np.all(conv) and _fallback:
        # solve only the failing members, as a sub-batch, with convergence aids:
        # op-amp gain continuation from the starting point, then GMIN stepping
        bad = np.flatnonzero(~conv)
        sub = _subset(ckt, bad, B)
        steps = (1.0, 10.0, 100.0, 1e3, 1e4, 1e5) if len(Eo) else ()
        r2 = solve_dc(sub, len(bad), x0=x_start[bad], max_iter=max_iter, vtol=vtol, itol=itol,
                      backend=backend, gain_steps=steps, _fallback=False)
        if not r2.converged.all():
            r3 = solve_dc(sub, len(bad), x0=r2.x, max_iter=max_iter, vtol=vtol, itol=itol,
                          backend=backend, gmin_steps=True, _fallback=False)
            better = r3.converged | ~r2.converged
            r2.x[better] = r3.x[better]
            r2.converged[better] = r3.converged[better]
            r2.max_residual[better] = r3.max_residual[better]
            total_it += r3.iterations
        x[bad] = r2.x
        conv[bad] = r2.converged
        res[bad] = r2.max_residual
        total_it += r2.iterations
    return SolveResult(x, conv, total_it, ckt, res)


def _subset(ckt: Circuit, idx, B):
    """Circuit restricted to batch members idx (per-batch parameter arrays sliced)."""
    def sl(v):
        a = np.asarray(v)
        return a[idx] if a.ndim == 1 and a.shape[0] == B else v

    def sld(d):
        return {k: sl(v) for k, v in d.items()}
    c = Circuit(nodes=dict(ckt.nodes), T=sl(ckt.T))
    c.R = [(a, b, sl(r), n) for a, b, r, n in ckt.R]
    c.I = [(a, b, sl(i), n) for a, b, i, n in ckt.I]
    c.V = [(a, b, sl(v), n) for a, b, v, n in ckt.V]
    c.E = [(o, p, m, sl(A), sl(s), sl(v), n) for o, p, m, A, s, v, n in ckt.E]
    c.Q = [(cc, b, e, sld(p), n) for cc, b, e, p, n in ckt.Q]
    c.M = [(d, g, s, b, sld(p), n) for d, g, s, b, p, n in ckt.M]
    return c


# ---------------------------------------------------------------------------------
# SPICE netlist parser (the subset emitted by translinear_compiler.emit_spice_netlist)
# ---------------------------------------------------------------------------------

_SI = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9,
       "p": 1e-12, "f": 1e-15}


def spice_number(tok: str) -> float:
    t = tok.strip().lower()
    m = re.fullmatch(r"([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)(meg|[tgkmunpf])?[a-z]*", t)
    if not m:
        raise ValueError(f"bad SPICE number {tok!r}")
    return float(m.group(1)) * (_SI[m.group(2)] if m.group(2) else 1.0)


def _eval_expr(expr: str, params: dict) -> float:
    expr = expr.strip()
    if expr.startswith("{") and expr.endswith("}"):
        expr = expr[1:-1]
    try:
        return spice_number(expr)
    except ValueError:
        pass
    if not re.fullmatch(r"[A-Za-z0-9_+\-*/(). eE]+", expr):
        raise ValueError(f"unsupported expression {expr!r}")
    names = {k.upper(): v for k, v in params.items()}

    def sub(mt):
        w = mt.group(0)
        if re.fullmatch(r"\d+\.?\d*[eE][-+]?\d+|\d+\.?\d*", w):
            return w
        if w.upper() in names:
            return repr(float(names[w.upper()]))
        raise ValueError(f"unknown parameter {w}")
    py = re.sub(r"\d+\.?\d*[eE][-+]?\d+|[A-Za-z_][A-Za-z0-9_]*|\d+\.?\d*", sub, expr)
    return float(eval(py, {"__builtins__": {}}, {}))  # noqa: S307 - sanitized arithmetic


_OPAMP_RE = re.compile(
    r"V\s*=\s*\{?(?P<vsat>[^*{}]+)\}?\s*\*\s*tanh\(\s*\{?(?P<a0>[^*{}]+)\}?\s*\*\s*\(\s*V\((?P<p>[^)]+)\)\s*-\s*V\((?P<n>[^)]+)\)\s*\+\s*\{?(?P<vos>[^){}]+)\}?\s*\)\s*/\s*\{?(?P<vsat2>[^){}]+)\}?\s*\)",
    re.I)


@dataclass
class ParsedNetlist:
    title: str
    models: dict
    subckts: dict
    elements: list
    temp_c: float
    analyses: list
    params: dict


def _logical_lines(text):
    out = []
    for raw in text.splitlines():
        line = raw.split(";")[0].rstrip()
        if not line.strip() or line.lstrip().startswith("*"):
            continue
        if line.lstrip().startswith("+") and out:
            out[-1] += " " + line.lstrip()[1:]
        else:
            out.append(line.strip())
    return out


def _split_params(tokens):
    pos, kv = [], {}
    for t in tokens:
        if "=" in t:
            k, v = t.split("=", 1)
            kv[k.strip().upper()] = v.strip()
        else:
            pos.append(t)
    return pos, kv


def parse_netlist(text: str) -> ParsedNetlist:
    lines = text.splitlines()
    title = lines[0].lstrip("* ").strip() if lines else ""
    models, subckts, elements, analyses, params = {}, {}, [], [], {}
    temp_c = 27.0
    cur = None
    for line in _logical_lines(text):
        low = line.lower()
        if low.startswith(".model"):
            m = re.match(r"\.model\s+(\S+)\s+(\w+)\s*\((.*)\)\s*$", line, re.I)
            if not m:
                raise ValueError(f"bad .MODEL: {line}")
            kv = {}
            for tok in re.findall(r"(\w+)\s*=\s*([^\s)]+)", m.group(3)):
                kv[tok[0].upper()] = spice_number(tok[1])
            models[m.group(1).upper()] = (m.group(2).upper(), kv)
        elif low.startswith(".subckt"):
            toks = line.split()
            name = toks[1].upper()
            rest = toks[2:]
            if any(t.upper() == "PARAMS:" for t in rest):
                k = [t.upper() for t in rest].index("PARAMS:")
                ports, defaults = rest[:k], _split_params(rest[k + 1:])[1]
            else:
                ports, defaults = _split_params(rest)
            cur = dict(name=name, ports=ports, defaults=defaults, body=[])
            subckts[name] = cur
        elif low.startswith(".ends"):
            cur = None
        elif low.startswith(".temp"):
            temp_c = spice_number(line.split()[1])
        elif low.startswith(".param"):
            for k, v in re.findall(r"(\w+)\s*=\s*(\S+)", line[6:]):
                params[k.upper()] = _eval_expr(v, params)
        elif low.startswith(".op") or low.startswith(".dc") or low.startswith(".tran"):
            analyses.append(line.split()[0].upper())
        elif low.startswith(".end"):
            break
        elif low.startswith("."):
            continue
        else:
            (cur["body"] if cur is not None else elements).append(line)
    return ParsedNetlist(title, models, subckts, elements, temp_c, analyses, params)


def netlist_to_circuit(text_or_parsed, *, T=None) -> tuple[Circuit, dict]:
    """Flatten a parsed netlist into a Circuit. Returns (circuit, info)."""
    p = parse_netlist(text_or_parsed) if isinstance(text_or_parsed, str) else text_or_parsed
    ckt = Circuit(T=(p.temp_c + 273.15) if T is None else T)
    info = dict(devices={"R": 0, "I": 0, "V": 0, "B": 0, "Q": 0, "M": 0, "X": 0},
                instance_nodes={}, element_names=[])

    def emit(line, nmap, params, prefix):
        toks = line.split()
        name = toks[0]
        kind = name[0].upper()
        full = prefix + name

        def nd(t):
            if t.lower() in ("0", "gnd"):
                return "0"
            return nmap.get(t, prefix + t)
        info["element_names"].append(full)
        if kind == "X":
            pos, kv = _split_params(toks[1:])
            sub = p.subckts[pos[-1].upper()]
            conn = pos[:-1]
            if len(conn) != len(sub["ports"]):
                raise ValueError(f"{full}: {len(conn)} nodes for {len(sub['ports'])} ports")
            child_map = {port: nd(c) for port, c in zip(sub["ports"], conn)}
            child_params = dict(params)
            for k, v in sub["defaults"].items():
                child_params[k] = _eval_expr(v, child_params)
            for k, v in kv.items():
                child_params[k] = _eval_expr(v, params)
            info["devices"]["X"] += 1
            info["instance_nodes"][full] = list(child_map.values())
            for body in sub["body"]:
                emit(body, child_map, child_params, full + ".")
            return
        info["devices"][kind] = info["devices"].get(kind, 0) + 1
        if kind == "R":
            ckt.add_R(nd(toks[1]), nd(toks[2]), _eval_expr(toks[3], params), full)
        elif kind == "I":
            val = toks[3:]
            if val and val[0].upper() == "DC":
                val = val[1:]
            ckt.add_I(nd(toks[1]), nd(toks[2]), _eval_expr(val[0], params), full)
        elif kind == "V":
            val = toks[3:]
            if val and val[0].upper() == "DC":
                val = val[1:]
            ckt.add_V(nd(toks[1]), nd(toks[2]), _eval_expr(val[0], params), full)
        elif kind == "B":
            m = _OPAMP_RE.search(line)
            if not m or toks[2] not in ("0", "gnd"):
                raise ValueError(f"unsupported B source: {line}")
            ckt.add_E(nd(toks[1]), nd(m.group("p")), nd(m.group("n")),
                      _eval_expr(m.group("a0"), params), _eval_expr(m.group("vsat"), params),
                      _eval_expr(m.group("vos"), params), full)
        elif kind == "Q":
            pos, kv = _split_params(toks[1:])
            mtype, mp = p.models[pos[3].upper()]
            if mtype != "NPN":
                raise ValueError("only NPN supported")
            area = _eval_expr(pos[4], params) if len(pos) > 4 else 1.0
            ckt.add_Q(nd(pos[0]), nd(pos[1]), nd(pos[2]),
                      dict(IS=mp.get("IS", 1e-16), BF=mp.get("BF", 100), BR=mp.get("BR", 1),
                           VA=mp.get("VAF", mp.get("VA", 50)), RE=mp.get("RE", 0.0),
                           XTI=mp.get("XTI", 3.0), EG=mp.get("EG", 1.12), AREA=area), full)
        elif kind == "M":
            pos, kv = _split_params(toks[1:])
            mtype, mp = p.models[pos[4].upper()]
            W = _eval_expr(kv.get("W", "10u"), params)
            L = _eval_expr(kv.get("L", "1u"), params)
            dvt = _eval_expr(kv.get("DVT0", "0"), params) if "DVT0" in kv else 0.0
            ckt.add_M(nd(pos[0]), nd(pos[1]), nd(pos[2]), nd(pos[3]),
                      dict(N=mp.get("NSLOPE", 1.3), VT0=mp.get("VTO", 0.45) + dvt,
                           KP=mp.get("KP", 300e-6), TCV=mp.get("TCV", 1e-3), W=W, L=L), full)
        else:
            raise ValueError(f"unsupported element {name}")

    for line in p.elements:
        emit(line, {}, dict(p.params), "")
    return ckt, info
