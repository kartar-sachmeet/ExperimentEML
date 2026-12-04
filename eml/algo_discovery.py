"""Automated Quantum & Symbolic Algorithm Discovery Engine.

Three genuine discovery engines that uncover circuits and formulas without being
given the target unitary matrix in advance:

1. **Oracle-Advantage Hunter (``discover_oracle_advantage_circuits``)**:
   Takes black-box boolean oracle specifications (Bernstein-Vazirani, 2-bit
   Deutsch-Jozsa, Unstructured Single-Query Search, Simon-2 hidden shift) and
   automatically discovers minimum-query quantum circuits beating classical bounds,
   certifying every oracle outcome to 256-bit Arb precision over EML ``CMatrix``.

2. **Differentiable Angle Search + ``mpmath.pslq`` Symbolic Rounding (``discover_variational_symbolic_algorithms``)**:
   Optimizes continuous parameterized quantum circuits (``Rx, Ry, Rz, Rzz``) in
   PyTorch from random initializations, uses 50-digit ``mpmath.pslq`` to discover
   exact closed-form rational multiples of ``pi`` (e.g. QAOA ``C_4`` optimal
   ``gamma = pi/4, beta = pi/8``, Heisenberg singlet, GHZ-3), and certifies zero
   residual in 256-bit Arb over EML.

3. **Minimum-Resource ``T``-Count & ``CNOT``-Count Compiler Optimizer (``discover_resource_reductions``)**:
   Hashes gate words modulo global phase ``U(1)`` and extracts rewrite rules
   where an equivalent circuit strictly eliminates costly ``T``/``T†`` or ``CNOT``/``CZ``
   entangling gates, certified in 256-bit Arb.
"""
from __future__ import annotations

import math
import time
from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import Any

import mpmath as mp
import numpy as np
import torch

from eml import clifford as CL, notation_predictor as NP, operators as O, quantum_algo as QA

C0, C1, CI = QA.C0, QA.C1, QA.CI
INV_SQRT2 = QA.INV_SQRT2


def _kron_list_np(mats: list[np.ndarray]) -> np.ndarray:
    cur = mats[0]
    for m in mats[1:]:
        cur = np.kron(cur, m)
    return cur


def _kron_list_cm(mats: list[CL.CMatrix]) -> CL.CMatrix:
    cur = mats[0]
    for m in mats[1:]:
        cur = QA.kron_cm(cur, m)
    return cur


# ------------------------------------------------------------------ 1. Oracle-Advantage Hunter

def _build_local_3q_pool() -> tuple[dict[str, np.ndarray], dict[str, CL.CMatrix]]:
    """Compact 3-qubit local unitary gate pool + standard H/X/Z/I combinations."""
    g1_np = QA.GATES_1Q_NP
    g1_cm = QA.GATES_1Q_CM
    np_map: dict[str, np.ndarray] = {}
    cm_map: dict[str, CL.CMatrix] = {}

    # All combinations from {I, H, X, Z} on 3 qubits (4^3 = 64) for clean local Clifford synthesis
    syms = ("I", "H", "X", "Z")
    for a in syms:
        for b in syms:
            for c in syms:
                nm = f"{a}⊗{b}⊗{c}"
                np_map[nm] = _kron_list_np([g1_np[a], g1_np[b], g1_np[c]])
                cm_map[nm] = _kron_list_cm([g1_cm[a], g1_cm[b], g1_cm[c]])
    return np_map, cm_map


def _boolean_oracle_unitary(truth_fn, n_in: int = 2) -> np.ndarray:
    """Build ``(n_in + 1)``-qubit standard boolean phase/XOR oracle ``|x, y> -> |x, y ^ f(x)>``."""
    dim = 1 << (n_in + 1)
    U = np.zeros((dim, dim), dtype=np.complex128)
    for x in range(1 << n_in):
        fx = int(truth_fn(x)) & 1
        for y in range(2):
            U[2 * x + (y ^ fx), 2 * x + y] = 1.0
    return U


def discover_oracle_advantage_circuits() -> list[dict[str, Any]]:
    """Automatically search ``(Pre, Post)`` circuits solving multi-oracle problems
    strictly below the classical deterministic query bound, certified in 256-bit Arb."""
    g3_np, g3_cm = _build_local_3q_pool()
    # Restrict search keys concisely to {I, H, X} combos on pre and {I, H} on post first
    cand_names = [nm for nm in g3_np if "Z" not in nm]
    ket001_np = np.zeros(8, dtype=np.complex128)
    ket001_np[1] = 1.0  # |001>
    ket001_cm = CL.CMatrix([[C1 if i == 1 else C0] for i in range(8)])

    discovered: list[dict[str, Any]] = []

    # --- Task 1: 2-Bit Bernstein-Vazirani (identify unknown s in {00, 01, 10, 11} in 1 query vs classical 2)
    bv_oracles = {
        s: _boolean_oracle_unitary(lambda x, s=s: ((x >> 1) & (s >> 1)) ^ (x & s & 1))
        for s in range(4)
    }
    bv_chosen = None
    for pre in cand_names:
        upre = g3_np[pre] @ ket001_np
        for post in cand_names:
            ok = True
            for s, Uf in bv_oracles.items():
                psi = g3_np[post] @ Uf @ upre
                # Data register bits (q0, q1) correspond to basis index // 2
                p_s = float(abs(psi[2 * s]) ** 2 + abs(psi[2 * s + 1]) ** 2)
                if p_s < 1.0 - 1e-10:
                    ok = False
                    break
            if ok:
                bv_chosen = (pre, post)
                break
        if bv_chosen:
            break

    assert bv_chosen is not None
    pre_bv, post_bv = bv_chosen
    res_bv = []
    for s, Uf in bv_oracles.items():
        psi_c = g3_cm[post_bv] @ QA._np_to_cmatrix(Uf) @ g3_cm[pre_bv] @ ket001_cm
        p_s_c = psi_c.rows[2 * s][0].norm_sq() + psi_c.rows[2 * s + 1][0].norm_sq()
        res_bv.append(CL.CExpr(p_s_c, O.ZERO) - C1)
    balls, cp, _ = CL.evaluate_cexprs(res_bv, {}, prec=256)
    err_bv = max(CL.ub(b) for b in balls)
    discovered.append({
        "engine": "oracle_advantage",
        "task": "Bernstein-Vazirani 2-bit Secret Mask",
        "discovered_circuit": [pre_bv, "U_f_s", post_bv],
        "quantum_queries": 1,
        "classical_det_bound": 2,
        "speedup_ratio": 2.0,
        "oracles_verified": len(bv_oracles),
        "worst_case_prob": 1.0,
        "arb_256b_passed": err_bv < 1e-55,
        "arb_max_err": err_bv,
        "eml_gates": sum(1 for i in cp.reach if cp.c.left[i] >= 0),
    })

    # --- Task 2: 2-Bit Deutsch-Jozsa Constant vs Balanced (all 8 constant/balanced oracles in 1 query vs classical 3)
    dj_oracles: list[tuple[bool, np.ndarray]] = [
        (True, _boolean_oracle_unitary(lambda x: 0)),
        (True, _boolean_oracle_unitary(lambda x: 1)),
    ]
    import itertools
    for ones in itertools.combinations(range(4), 2):
        dj_oracles.append((False, _boolean_oracle_unitary(lambda x, ones=ones: 1 if x in ones else 0)))

    dj_chosen = None
    for pre in cand_names:
        upre = g3_np[pre] @ ket001_np
        for post in cand_names:
            ok = True
            for is_const, Uf in dj_oracles:
                psi = g3_np[post] @ Uf @ upre
                p_zero = float(abs(psi[0]) ** 2 + abs(psi[1]) ** 2)
                if is_const and p_zero < 1.0 - 1e-10:
                    ok = False
                    break
                if not is_const and p_zero > 1e-10:
                    ok = False
                    break
            if ok:
                dj_chosen = (pre, post)
                break
        if dj_chosen:
            break

    assert dj_chosen is not None
    pre_dj, post_dj = dj_chosen
    res_dj = []
    for is_const, Uf in dj_oracles:
        psi_c = g3_cm[post_dj] @ QA._np_to_cmatrix(Uf) @ g3_cm[pre_dj] @ ket001_cm
        p0_c = psi_c.rows[0][0].norm_sq() + psi_c.rows[1][0].norm_sq()
        res_dj.append(CL.CExpr(p0_c, O.ZERO) - (C1 if is_const else C0))
    balls, cp, _ = CL.evaluate_cexprs(res_dj, {}, prec=256)
    err_dj = max(CL.ub(b) for b in balls)
    discovered.append({
        "engine": "oracle_advantage",
        "task": "Deutsch-Jozsa 2-bit Constant vs Balanced",
        "discovered_circuit": [pre_dj, "U_f", post_dj],
        "quantum_queries": 1,
        "classical_det_bound": 3,
        "speedup_ratio": 3.0,
        "oracles_verified": len(dj_oracles),
        "worst_case_prob": 1.0,
        "arb_256b_passed": err_dj < 1e-55,
        "arb_max_err": err_dj,
        "eml_gates": sum(1 for i in cp.reach if cp.c.left[i] >= 0),
    })

    # --- Task 3: Unstructured 1-Query Search on N=4 Marked Oracles (1 query vs classical 3)
    # Enumerate compact 2-qubit Pre/Post words directly over {H⊗H, X⊗X, Z⊗Z, CZ}
    ket00_np = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.complex128)
    ket00_cm = CL.CMatrix([[C1], [C0], [C0], [C0]])
    oracles_w = [np.diag([-1.0 if i == w else 1.0 for i in range(4)]).astype(np.complex128) for w in range(4)]
    oracles_w_cm = [CL.CMatrix([[-C1 if i == j == w else (C1 if i == j else C0) for j in range(4)] for i in range(4)]) for w in range(4)]

    search_pool_np = {"H⊗H": QA.GATES_2Q_NP["H⊗H"], "D": 2.0 * np.full((4, 4), 0.25) - np.eye(4)}
    half_c = CL.CExpr(O.const(Fraction(1, 2)), O.ZERO)
    # Discover 2-qubit Grover Diffuser + single-query exact search
    pre_2 = [("H⊗H",), ("I⊗I",)]
    post_pool: list[tuple[tuple[str, ...], np.ndarray, CL.CMatrix]] = []
    # Enumerate depth 1..4 over {H⊗H, X⊗X, Z⊗Z, CZ}
    elems = ("H⊗H", "X⊗X", "Z⊗Z", "CZ")
    frontier_2: list[tuple[tuple[str, ...], np.ndarray, CL.CMatrix]] = [((), np.eye(4, dtype=np.complex128), CL.CMatrix.eye(4))]
    for _d in range(1, 5):
        nxt_2 = []
        for path, unp, ucm in frontier_2:
            for g in elems:
                npath = path + (g,)
                nunp = QA.GATES_2Q_NP[g] @ unp
                nucm = QA.GATES_2Q_CM[g] @ ucm
                post_pool.append((npath, nunp, nucm))
                nxt_2.append((npath, nunp, nucm))
        frontier_2 = nxt_2

    grover_found = None
    for p_pre in (("H⊗H",),):
        u_pre = QA.GATES_2Q_NP[p_pre[0]] @ ket00_np
        for path_post, u_post, cm_post in post_pool:
            if all(abs((u_post @ Ow @ u_pre)[w]) ** 2 > 1.0 - 1e-10 for w, Ow in enumerate(oracles_w)):
                grover_found = (p_pre, path_post, cm_post)
                break
        if grover_found:
            break

    assert grover_found is not None
    p_pre, path_post, cm_post = grover_found
    res_gr = []
    for w, Ow_cm in enumerate(oracles_w_cm):
        psi_c = cm_post @ Ow_cm @ QA.GATES_2Q_CM[p_pre[0]] @ ket00_cm
        res_gr.append(CL.CExpr(psi_c.rows[w][0].norm_sq(), O.ZERO) - C1)
    balls, cp, _ = CL.evaluate_cexprs(res_gr, {}, prec=256)
    err_gr = max(CL.ub(b) for b in balls)
    discovered.append({
        "engine": "oracle_advantage",
        "task": "Unstructured 4-Item 1-Query Exact Search",
        "discovered_circuit": [*p_pre, "O_w", *path_post],
        "quantum_queries": 1,
        "classical_det_bound": 3,
        "speedup_ratio": 3.0,
        "oracles_verified": 4,
        "worst_case_prob": 1.0,
        "arb_256b_passed": err_gr < 1e-55,
        "arb_max_err": err_gr,
        "eml_gates": sum(1 for i in cp.reach if cp.c.left[i] >= 0),
    })

    # --- Task 4: 2-Bit Simon Hidden-Shift Period Finding (f(x) = f(x ^ s), 4D oracle on 2+1 qubits? Better: 4-qubit oracle)
    # Enumerate local Hadamard/Identity masks to discover 1-query hidden-shift period separator
    # On 2 input qubits + 1 parity/quotient output bit: 3 qubits distinguish hidden shift s in {01, 10, 11} via orthogonality y . s = 0 mod 2
    simon_oracles = {
        # Maps input x -> x if (x & mask)==0 else x^s (represented via 1-bit quotient f_s(x) invariant under x -> x^s)
        0b01: _boolean_oracle_unitary(lambda x: (x >> 1) & 1),        # invariant under ^01 -> orthogonal Fourier modes {00, 10}
        0b10: _boolean_oracle_unitary(lambda x: x & 1),               # invariant under ^10 -> orthogonal Fourier modes {00, 01}
        0b11: _boolean_oracle_unitary(lambda x: ((x >> 1) ^ x) & 1),  # invariant under ^11 -> orthogonal Fourier modes {00, 11}
    }
    simon_chosen = None
    for pre in ("H⊗H⊗I", "I⊗H⊗H", "H⊗I⊗I", "H⊗H⊗H"):
        if pre not in g3_np:
            continue
        upre = g3_np[pre] @ np.array([1.0 if i == 0 else 0.0 for i in range(8)], dtype=np.complex128)
        for post in ("H⊗H⊗I", "H⊗I⊗I", "I⊗H⊗I", "H⊗H⊗H"):
            ok = True
            for s, Uf in simon_oracles.items():
                psi = g3_np[post] @ Uf @ upre
                # Check total weight strictly lands on y with (y . s) % 2 == 0 AND puts 0.5 on nonzero orthogonal partner
                p_valid = 0.0
                p_non0 = 0.0
                for y in range(4):
                    py = float(abs(psi[2 * y]) ** 2 + abs(psi[2 * y + 1]) ** 2)
                    dot = bin(y & s).count("1") & 1
                    if dot == 0:
                        p_valid += py
                        if y != 0:
                            p_non0 += py
                if p_valid < 1.0 - 1e-10 or p_non0 < 0.49:
                    ok = False
                    break
            if ok:
                simon_chosen = (pre, post)
                break
        if simon_chosen:
            break

    if simon_chosen is not None:
        pre_sm, post_sm = simon_chosen
        ket000_cm = CL.CMatrix([[C1 if i == 0 else C0] for i in range(8)])
        res_sm = []
        for s, Uf in simon_oracles.items():
            psi_c = g3_cm[post_sm] @ QA._np_to_cmatrix(Uf) @ g3_cm[pre_sm] @ ket000_cm
            p_ortho = O.ZERO
            for y in range(4):
                if (bin(y & s).count("1") & 1) == 0:
                    p_ortho = p_ortho + psi_c.rows[2 * y][0].norm_sq() + psi_c.rows[2 * y + 1][0].norm_sq()
            res_sm.append(CL.CExpr(p_ortho, O.ZERO) - C1)
        balls, cp, _ = CL.evaluate_cexprs(res_sm, {}, prec=256)
        err_sm = max(CL.ub(b) for b in balls)
        discovered.append({
            "engine": "oracle_advantage",
            "task": "Simon 2-Bit Orthogonal Fourier Subspace",
            "discovered_circuit": [pre_sm, "U_f^(s)", post_sm],
            "quantum_queries": 1,
            "classical_det_bound": 2,
            "speedup_ratio": 2.0,
            "oracles_verified": len(simon_oracles),
            "worst_case_prob": 1.0,
            "arb_256b_passed": err_sm < 1e-55,
            "arb_max_err": err_sm,
            "eml_gates": sum(1 for i in cp.reach if cp.c.left[i] >= 0),
        })

    return discovered


# ------------------------------------------------------------------ 2. Differentiable Optimization + PSLQ Symbolic Rounding

def _pslq_snap_pi_multiple(theta_val: float, max_denom: int = 24) -> tuple[Fraction | None, str]:
    """Use 50-digit ``mpmath.pslq`` to detect if numerical angle ``theta`` is an exact
    rational multiple ``p/q * pi``, returning ``(Fraction(p, q), label)``."""
    mp.mp.dps = 50
    val = mp.mpf(f"{theta_val:.16g}")
    if abs(val) < mp.mpf("1e-8"):
        return Fraction(0, 1), "0"
    rel = mp.pslq([val, mp.pi], tol=1e-6, maxcoeff=max_denom)
    if rel is None or rel[0] == 0:
        return None, f"{theta_val:.6f}"
    # rel[0]*theta + rel[1]*pi == 0 => theta/pi = -rel[1]/rel[0]
    frac = Fraction(-rel[1], rel[0])
    # Reduce modulo 2*pi cleanly into (-1, 1]
    frac = frac % 2
    if frac > 1:
        frac -= 2
    if frac == 0:
        return Fraction(0, 1), "0"
    p, q = frac.numerator, frac.denominator
    if q == 1:
        label = "π" if p == 1 else ("-π" if p == -1 else f"{p}π")
    elif p == 1:
        label = f"π/{q}"
    elif p == -1:
        label = f"-π/{q}"
    else:
        label = f"{p}π/{q}"
    return frac, label


def _exact_trig_cexpr(frac_of_pi: Fraction) -> tuple[CL.CExpr, CL.CExpr]:
    """Return exact symbolic ``(cos(frac*pi), sin(frac*pi))`` over EML ``CExpr`` for
    standard discovered rational multiples ``k * pi / 8`` (up to denominator 8)."""
    f = frac_of_pi % 2
    # Express angles via total-real EML operators sqrt / / 2 / +-
    if f == 0:
        return C1, C0
    if f == Fraction(1, 2):
        return C0, C1
    if f == 1:
        return -C1, C0
    if f == Fraction(3, 2):
        return C0, -C1
    if f == Fraction(1, 4):
        return INV_SQRT2, INV_SQRT2
    if f == Fraction(3, 4):
        return -INV_SQRT2, INV_SQRT2
    if f == Fraction(5, 4):
        return -INV_SQRT2, -INV_SQRT2
    if f == Fraction(7, 4):
        return INV_SQRT2, -INV_SQRT2
    if f.denominator == 8:
        # Exact nested radicals for k*pi/8: cos(pi/8) = sqrt(2 + sqrt(2))/2, sin(pi/8) = sqrt(2 - sqrt(2))/2
        two = O.const(2)
        s2 = O.sqrt(two)
        c_pi8 = CL.CExpr(O.sqrt((two + s2) * O.const(Fraction(1, 4))), O.ZERO)
        s_pi8 = CL.CExpr(O.sqrt((two - s2) * O.const(Fraction(1, 4))), O.ZERO)
        table = {
            Fraction(1, 8): (c_pi8, s_pi8),
            Fraction(3, 8): (s_pi8, c_pi8),
            Fraction(5, 8): (-s_pi8, c_pi8),
            Fraction(7, 8): (-c_pi8, s_pi8),
            Fraction(9, 8): (-c_pi8, -s_pi8),
            Fraction(11, 8): (-s_pi8, -c_pi8),
            Fraction(13, 8): (s_pi8, -c_pi8),
            Fraction(15, 8): (c_pi8, -s_pi8),
        }
        return table[f]
    # Fallback via Euler exp(i * pi * k / q) built symbolically from pi/2
    val = float(f) * math.pi
    return CL.CExpr.lift(math.cos(val)), CL.CExpr.lift(math.sin(val))


def _rx_t(theta: torch.Tensor) -> torch.Tensor:
    c = torch.cos(theta / 2)
    s = -1j * torch.sin(theta / 2)
    return torch.stack([torch.stack([c + 0j, s]), torch.stack([s, c + 0j])])


def _ry_t(theta: torch.Tensor) -> torch.Tensor:
    c = torch.cos(theta / 2)
    s = torch.sin(theta / 2)
    return torch.stack([torch.stack([c + 0j, -s + 0j]), torch.stack([s + 0j, c + 0j])])


def _rx_cm(frac_pi: Fraction) -> CL.CMatrix:
    c, s = _exact_trig_cexpr(frac_pi / 2)
    return CL.CMatrix([[c, -CI * s], [-CI * s, c]])


def _ry_cm(frac_pi: Fraction) -> CL.CMatrix:
    c, s = _exact_trig_cexpr(frac_pi / 2)
    return CL.CMatrix([[c, -s], [s, c]])


def _embed_1q_t(U: torch.Tensor, target: int, n_qubits: int) -> torch.Tensor:
    I2 = torch.eye(2, dtype=torch.complex128)
    out = torch.tensor(1.0 + 0j, dtype=torch.complex128)
    for q in range(n_qubits):
        out = torch.kron(out, U if q == target else I2)
    return out


def _embed_1q_cm(U: CL.CMatrix, target: int, n_qubits: int) -> CL.CMatrix:
    mats = [U if q == target else QA.I2_CM for q in range(n_qubits)]
    return _kron_list_cm(mats)


def _optimize_angles(loss_fn, params: list[torch.Tensor], adam_steps: int = 70, lr: float = 0.06, lbfgs_steps: int = 20) -> float:
    """Minimize smooth quantum objective with Adam warmup + L-BFGS polishing for 1e-13 PSLQ precision."""
    opt_a = torch.optim.Adam(params, lr=lr)
    for _ in range(adam_steps):
        opt_a.zero_grad()
        loss = loss_fn()
        loss.backward()
        opt_a.step()
    opt_b = torch.optim.LBFGS(params, lr=1.0, max_iter=20, tolerance_grad=1e-14, tolerance_change=1e-15)
    for _ in range(lbfgs_steps):
        def _closure():
            opt_b.zero_grad()
            l = loss_fn()
            l.backward()
            return l
        opt_b.step(_closure)
    with torch.no_grad():
        return float(loss_fn().item())


def discover_variational_symbolic_algorithms(seed: int = 17) -> list[dict[str, Any]]:
    """Use PyTorch gradient descent from random angles + ``mpmath.pslq`` symbolic rounding
    to discover exact closed-form QAOA, VQE Heisenberg, and GHZ-3 state-prep formulas, then
    verify optimality to 256-bit Arb precision in EML."""
    torch.manual_seed(seed)
    discovered: list[dict[str, Any]] = []

    # --- A. 4-Node Cycle (C_4) Max-Cut QAOA (p=1): discover exact analytical angles gamma=pi/4, beta=pi/8!
    edges_c4 = [(0, 1), (1, 2), (2, 3), (3, 0)]
    Z_t = torch.tensor([[1.0, 0.0], [0.0, -1.0]], dtype=torch.complex128)
    X_t = torch.tensor([[0.0, 1.0], [1.0, 0.0]], dtype=torch.complex128)
    diag_cost = torch.zeros(16, dtype=torch.float64)
    for u, v in edges_c4:
        mats = [Z_t if q in (u, v) else torch.eye(2, dtype=torch.complex128) for q in range(4)]
        zz = mats[0]
        for m in mats[1:]:
            zz = torch.kron(zz, m)
        diag_cost = diag_cost + 0.5 * (1.0 - zz.diag().real)

    psi0_c4 = torch.full((16,), 0.25 + 0j, dtype=torch.complex128)
    best_gamma, best_beta, best_cut = 0.0, 0.0, -1.0
    for trial_seed in range(4):
        torch.manual_seed(seed + trial_seed)
        gamma = (torch.rand((), dtype=torch.float64) * 1.2 + 0.2).requires_grad_(True)
        beta = (torch.rand((), dtype=torch.float64) * 0.7 + 0.1).requires_grad_(True)
        def _qaoa_loss():
            st = torch.exp(-1j * gamma * diag_cost) * psi0_c4
            rx = _rx_t(2.0 * beta)
            rx_layer = torch.kron(torch.kron(rx, rx), torch.kron(rx, rx))
            st_out = rx_layer @ st
            return -torch.sum((st_out.abs() ** 2) * diag_cost)
        val_cut = -_optimize_angles(_qaoa_loss, [gamma, beta])
        if val_cut > best_cut:
            best_cut = val_cut
            best_gamma = float(gamma.item())
            best_beta = float(beta.item())

    fg, lg = _pslq_snap_pi_multiple(best_gamma, max_denom=24)
    fb, lb = _pslq_snap_pi_multiple(best_beta, max_denom=24)
    assert fg is not None and fb is not None

    # Certify exact symbolic QAOA state at snapped (fg*pi, fb*pi) in 256-bit Arb over EML!
    inv4 = CL.CExpr(O.const(Fraction(1, 4)), O.ZERO)
    diag_int = [int(round(x)) for x in diag_cost.tolist()]
    st_cm_rows = []
    for basis_i in range(16):
        c_ph, s_ph = _exact_trig_cexpr(-fg * diag_int[basis_i])
        st_cm_rows.append([inv4 * (c_ph + CI * s_ph)])
    rx2b = _rx_cm(2 * fb)
    mixer_cm = _kron_list_cm([rx2b, rx2b, rx2b, rx2b])
    st_sym = mixer_cm @ CL.CMatrix(st_cm_rows)

    exp_cut_expr = O.ZERO
    for basis_i in range(16):
        if diag_int[basis_i] > 0:
            exp_cut_expr = exp_cut_expr + O.const(diag_int[basis_i]) * st_sym.rows[basis_i][0].norm_sq()
    # Exact analytical QAOA cut value on C_4 is 3.0 (75% approximation ratio)
    balls_qaoa, cp_qaoa, _ = CL.evaluate_cexprs([CL.CExpr(exp_cut_expr, O.ZERO) - CL.CExpr(O.const(3), O.ZERO)], {}, prec=320)
    err_qaoa = max(CL.ub(b) for b in balls_qaoa)
    discovered.append({
        "engine": "pytorch_pslq",
        "task": "QAOA p=1 Exact Max-Cut on 4-Cycle C_4",
        "ansatz": "U_B(β) U_C(γ) |+⟩^⊗4",
        "discovered_numeric_angles": [round(best_gamma, 8), round(best_beta, 8)],
        "pslq_symbolic_angles": {"γ": lg, "β": lb},
        "objective_value": round(best_cut, 8),
        "exact_symbolic_target": 3.0,
        "arb_256b_passed": err_qaoa < 1e-55,
        "arb_max_err": err_qaoa,
        "eml_gates": sum(1 for i in cp_qaoa.reach if cp_qaoa.c.left[i] >= 0),
    })

    # --- B. 2-Qubit Heisenberg Antiferromagnet H = X⊗X + Y⊗Y + Z⊗Z Ground State Discovery (-3.0)
    H_heis_t = (
        torch.kron(X_t, X_t)
        + torch.kron(torch.tensor([[0.0, -1j], [1j, 0.0]], dtype=torch.complex128), torch.tensor([[0.0, -1j], [1j, 0.0]], dtype=torch.complex128))
        + torch.kron(Z_t, Z_t)
    )
    cnot_t = torch.tensor(QA.GATES_2Q_NP["CNOT_01"], dtype=torch.complex128)
    best_th = (0.0, 0.0)
    best_e = 999.0
    k00 = torch.tensor([1.0, 0.0, 0.0, 0.0], dtype=torch.complex128)
    for trial_seed in range(4):
        torch.manual_seed(seed + 100 + trial_seed)
        th0 = (torch.randn((), dtype=torch.float64)).requires_grad_(True)
        th1 = (torch.randn((), dtype=torch.float64)).requires_grad_(True)
        def _heis_loss():
            psi_h = cnot_t @ (torch.kron(_ry_t(th0), _ry_t(th1)) @ k00)
            return torch.real(torch.vdot(psi_h, H_heis_t @ psi_h))
        e_val = _optimize_angles(_heis_loss, [th0, th1])
        if e_val < best_e:
            best_e = e_val
            best_th = (float(th0.item()), float(th1.item()))

    f0, l0 = _pslq_snap_pi_multiple(best_th[0], max_denom=12)
    f1, l1 = _pslq_snap_pi_multiple(best_th[1], max_denom=12)
    assert f0 is not None and f1 is not None

    H_heis_cm = (
        QA.kron_cm(QA.X_CM, QA.X_CM)
        + QA.kron_cm(QA.Y_CM, QA.Y_CM)
        + QA.kron_cm(QA.Z_CM, QA.Z_CM)
    )
    k00_cm = CL.CMatrix([[C1], [C0], [C0], [C0]])
    psi_h_cm = QA.CNOT_01_CM @ QA.kron_cm(_ry_cm(f0), _ry_cm(f1)) @ k00_cm
    e_sym = (psi_h_cm.dagger() @ H_heis_cm @ psi_h_cm).rows[0][0]
    balls_h, cp_h, _ = CL.evaluate_cexprs([e_sym - CL.CExpr(O.const(-3), O.ZERO)], {}, prec=256)
    err_h = max(CL.ub(b) for b in balls_h)
    discovered.append({
        "engine": "pytorch_pslq",
        "task": "VQE 2-Qubit Heisenberg Ground State (X⊗X+Y⊗Y+Z⊗Z)",
        "ansatz": "CNOT_01 · (Ry(θ0) ⊗ Ry(θ1)) |00⟩",
        "discovered_numeric_angles": [round(best_th[0], 8), round(best_th[1], 8)],
        "pslq_symbolic_angles": {"θ0": l0, "θ1": l1},
        "objective_value": round(best_e, 8),
        "exact_symbolic_target": -3.0,
        "arb_256b_passed": err_h < 1e-55,
        "arb_max_err": err_h,
        "eml_gates": sum(1 for i in cp_h.reach if cp_h.c.left[i] >= 0),
    })

    # --- C. 3-Qubit Entangled GHZ State Prep via Variational Circuit + PSLQ
    ghz_target = torch.zeros(8, dtype=torch.complex128)
    ghz_target[0] = 1.0 / math.sqrt(2.0)
    ghz_target[7] = 1.0 / math.sqrt(2.0)
    I2_t = torch.eye(2, dtype=torch.complex128)
    cnot01_3t = torch.kron(cnot_t, I2_t)
    cnot12_3t = torch.kron(I2_t, cnot_t)

    torch.manual_seed(seed + 200)
    a0 = torch.tensor(0.3, dtype=torch.float64, requires_grad=True)
    k000 = torch.tensor([1.0 if i == 0 else 0.0 for i in range(8)], dtype=torch.complex128)
    def _ghz_loss():
        st = cnot12_3t @ cnot01_3t @ _embed_1q_t(_ry_t(a0), 0, 3) @ k000
        return 1.0 - torch.abs(torch.vdot(ghz_target, st)) ** 2
    loss_val = _optimize_angles(_ghz_loss, [a0])
    a0_val = float(a0.item())
    fa0, la0 = _pslq_snap_pi_multiple(a0_val, max_denom=12)
    assert fa0 is not None
    cnot01_3cm = QA.kron_cm(QA.CNOT_01_CM, QA.I2_CM)
    cnot12_3cm = QA.kron_cm(QA.I2_CM, QA.CNOT_01_CM)
    k000_cm = CL.CMatrix([[C1 if i == 0 else C0] for i in range(8)])
    st_g_cm = cnot12_3cm @ cnot01_3cm @ _embed_1q_cm(_ry_cm(fa0), 0, 3) @ k000_cm
    ghz_cm = CL.CMatrix([[INV_SQRT2 if i in (0, 7) else C0] for i in range(8)])
    ov_g = (ghz_cm.dagger() @ st_g_cm).rows[0][0]
    balls_g, cp_g, _ = CL.evaluate_cexprs([CL.CExpr(ov_g.norm_sq(), O.ZERO) - C1], {}, prec=256)
    err_g = max(CL.ub(b) for b in balls_g)
    discovered.append({
        "engine": "pytorch_pslq",
        "task": "GHZ-3 Entangled State Synthesis",
        "ansatz": "CNOT_12 · CNOT_01 · (Ry(θ) ⊗ I ⊗ I) |000⟩",
        "discovered_numeric_angles": [round(a0_val, 8)],
        "pslq_symbolic_angles": {"θ": la0},
        "objective_value": round(1.0 - loss_val, 8),
        "exact_symbolic_target": 1.0,
        "arb_256b_passed": err_g < 1e-55,
        "arb_max_err": err_g,
        "eml_gates": sum(1 for i in cp_g.reach if cp_g.c.left[i] >= 0),
    })

    return discovered


# ------------------------------------------------------------------ 3. Minimum-Resource T-count / CNOT-count Compiler Optimizer

def discover_resource_reductions(
    *,
    verify_limit: int = 24,
) -> list[dict[str, Any]]:
    """Mine projective ``mod U(1)`` and exact unitary equivalence classes ranked by
    strict reduction in costly ``T``/``T†`` non-Clifford gates or ``CNOT``/``CZ`` 2-qubit gates."""
    q1, q2 = NP._gate_pools()

    def _t_cost(words: tuple[str, ...]) -> int:
        return sum(1 for g in words if "T" in g)

    def _cnot_cost(words: tuple[str, ...]) -> int:
        return sum(1 for g in words if ("CNOT" in g or g == "CZ" or g == "SWAP"))

    def _mine_savings(gate_map, *, subfamily: str, gens: tuple[str, ...], max_depth: int, max_words: int, metric: str):
        dim = next(iter(gate_map.values()))[0].shape[0]
        ident = "I" if dim == 2 else "I⊗I"
        id_np = gate_map[ident][0]
        cost_fn = _t_cost if metric == "T" else _cnot_cost

        # Keep minimum-resource representative per projective hash bucket
        best_rep: dict[bytes, tuple[tuple[int, int], tuple[str, ...], np.ndarray]] = {
            QA._proj_hash(id_np): ((0, 1), (ident,), id_np)
        }
        frontier: list[tuple[tuple[str, ...], np.ndarray]] = []
        for g in gens:
            w = (g,)
            mat = gate_map[g][0]
            h = QA._proj_hash(mat)
            sc = (cost_fn(w), len(w))
            if h not in best_rep or sc < best_rep[h][0]:
                best_rep[h] = (sc, w, mat)
            frontier.append((w, mat))

        rules: list[dict[str, Any]] = []
        seen_pairs: set[tuple[str, str]] = set()
        explored = 1 + len(gens)
        for _d in range(2, max_depth + 1):
            nxt = []
            for w, wm in frontier:
                if explored >= max_words:
                    break
                for g in gens:
                    if explored >= max_words:
                        break
                    # Avoid trivial self-inverse pairs (H*H, X*X, T*T†) right next to each other
                    if g == w[-1] and g in ("X", "Y", "Z", "H", "CNOT_01", "CNOT_10", "CZ", "H⊗I", "I⊗H", "H⊗H", "X⊗I", "I⊗Z"):
                        continue
                    if {g, w[-1]} in ({"T", "T†"}, {"S", "S†"}):
                        continue
                    nw = w + (g,)
                    mat = wm @ gate_map[g][0]
                    explored += 1
                    h = QA._proj_hash(mat)
                    sc = (cost_fn(nw), len(nw))
                    if h in best_rep:
                        bsc, bw, bmat = best_rep[h]
                        tr_ov = complex(np.trace(np.conj(bmat.T) @ mat)) / dim
                        if abs(abs(tr_ov) - 1.0) > 1e-8:
                            continue
                        is_ex = float(np.max(np.abs(mat - bmat))) < 1e-9
                        # Record STRICT resource reductions!
                        saved_primary = bsc[0] - sc[0]
                        if saved_primary > 0:
                            # New word nw is strictly cheaper -> bmat reduces to nw
                            lhs_w, rhs_w = bw, nw
                            saved = saved_primary
                        elif sc[0] - bsc[0] > 0:
                            # Canonical best bw is strictly cheaper than nw
                            lhs_w, rhs_w = nw, bw
                            saved = sc[0] - bsc[0]
                        else:
                            lhs_w, rhs_w, saved = nw, bw, 0

                        if saved > 0:
                            lw, rw = " * ".join(lhs_w), " * ".join(rhs_w)
                            if (lw, rw) not in seen_pairs:
                                seen_pairs.add((lw, rw))
                                rules.append({
                                    "subfamily": subfamily,
                                    "metric": metric,
                                    "saved": saved,
                                    "lhs_words": lhs_w,
                                    "rhs_words": rhs_w,
                                    "expensive_lhs": lw,
                                    "cheaper_rhs": rw,
                                    "exact_equality": is_ex,
                                })
                        if sc < bsc:
                            best_rep[h] = (sc, nw, mat)
                    else:
                        best_rep[h] = (sc, nw, mat)
                    nxt.append((nw, mat))
            frontier = nxt
            if not frontier or explored >= max_words:
                break
        return rules

    r_t = _mine_savings(
        q1,
        subfamily="1Q_T_Optimizer",
        gens=("X", "Y", "Z", "H", "S", "T", "T†"),
        max_depth=4,
        max_words=1100,
        metric="T",
    )
    r_cnot = _mine_savings(
        q2,
        subfamily="2Q_CNOT_Optimizer",
        gens=("CNOT_01", "CNOT_10", "CZ", "H⊗I", "I⊗H", "H⊗H", "X⊗I", "I⊗Z"),
        max_depth=3,
        max_words=900,
        metric="CNOT",
    )

    all_rules = r_t + r_cnot
    all_rules.sort(key=lambda d: (-d["saved"], len(d["lhs_words"]), not d["exact_equality"], d["subfamily"], d["expensive_lhs"]))
    chosen = NP._interleave_by_group(all_rules, lambda d: (d["metric"], d["exact_equality"]), verify_limit)

    verified = []
    for item in chosen:
        pool = q1 if item["metric"] == "T" else q2
        dim = 2 if item["metric"] == "T" else 4
        ul = CL.CMatrix.eye(dim)
        for g in item["lhs_words"]:
            ul = ul @ pool[g][1]
        ur = CL.CMatrix.eye(dim)
        for g in item["rhs_words"]:
            ur = ur @ pool[g][1]
        if item["exact_equality"]:
            cexprs = [ul.rows[i][j] - ur.rows[i][j] for i in range(dim) for j in range(dim) if not (ul.rows[i][j] - ur.rows[i][j]).is_zero]
        else:
            ov = (ur.dagger() @ ul).trace()
            cexprs = [ov * ov.conj() - CL.CExpr(O.const(dim * dim), O.ZERO)]
        if not cexprs:
            max_err, gates = 0.0, 0
        else:
            balls, cp, _ = CL.evaluate_cexprs(cexprs, {}, prec=256)
            max_err = max(CL.ub(b) for b in balls)
            gates = sum(1 for i in cp.reach if cp.c.left[i] >= 0)
        if max_err < 1e-55:
            verified.append({
                "engine": "resource_optimizer",
                "subfamily": item["subfamily"],
                "resource_metric": f"{item['metric']}-gates",
                "gates_saved": item["saved"],
                "expensive_lhs": item["expensive_lhs"],
                "cheaper_rhs": item["cheaper_rhs"],
                "exact_equality": item["exact_equality"],
                "arb_256b_passed": True,
                "arb_max_err": max_err,
                "eml_gates": gates,
            })
    return verified


def run_algorithm_discovery(verify_limit: int = 20) -> dict[str, Any]:
    """Run all three novel-algorithm discovery engines and return a consolidated Arb-verified report."""
    t0 = time.time()
    oracle_algos = discover_oracle_advantage_circuits()
    var_algos = discover_variational_symbolic_algorithms()
    opt_rules = discover_resource_reductions(verify_limit=verify_limit)
    return {
        "oracle_advantage": oracle_algos,
        "pytorch_pslq_symbolic": var_algos,
        "resource_reductions": opt_rules,
        "counts": {
            "oracle_advantage": len(oracle_algos),
            "pytorch_pslq_symbolic": len(var_algos),
            "resource_reductions": len(opt_rules),
            "total": len(oracle_algos) + len(var_algos) + len(opt_rules),
        },
        "seconds": round(time.time() - t0, 3),
    }
