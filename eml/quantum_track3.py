r"""Track 3 Upgrades: Pauli-Circuit Compiler, Continuous-to-Exact GPU Discovery,
Scalable Exact/Fixed-Point Grover, Shor QFT & ModMul Synthesis, and
Neural Quantum Gate Proposer (`QuantumGateExpansionNet`) with Exact Unitary Residuals.

Implements all four cross-cutting Track 3 upgrades plus Grover & Shor task targets:
  1. Pauli-string / Lie-algebra circuit representation (`PauliCircuit`) with
     exact commutation merging and closed-form GPU compilation (`cos(t)I - i sin(t)P`).
  2. Continuous GPU relaxation (strictly FP32 on AMD ROCm `gfx1012` / BF16-safe on CUDA)
     -> `mpmath.pslq` algebraic angle snapping -> 80-digit `mpmath` certification.
  3. Specific Algorithms:
       - Scalable Exact Zero-Error & Fixed-Point Grover phase-matching (`n = 3..20+` qubits)
         via exact 2D `SU(2)` invariant subspace + minimal Clifford+T reflection cost.
       - Shor's Algorithm core subroutines:
           * Exact & Approximate `QFT_n` Pareto frontier (`fidelity` vs `T-count` / `CNOT`).
           * Reversible Modular Multiplication `U_a |y> = |a*y mod N>` (`N = 15, 21`)
             synthesized over `{X, CNOT, SWAP, Toffoli}` with exact truth-table,
             unitarity, period-finding, and prime-factor verification.
  4. Neural Gate-Sequence Proposer (`QuantumGateExpansionNet`) with **Exact Bidirectional
     Unitary Residual Subgoals** (`U_rem = U_R^\dagger U_tgt U_L^\dagger`) replacing blind BFS.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import heapq
import math
import random
from typing import Any, Sequence

import mpmath as mp
import numpy as np
import torch
from torch import nn

from eml.law_proposer import resolve_device


# ==============================================================================
# 1. Cross-Cutting Upgrade 1: Pauli-String / Lie-Algebra Circuit Representation
# ==============================================================================

_PAULI_1Q_NP: dict[str, np.ndarray] = {
    "I": np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.complex128),
    "X": np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128),
    "Y": np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=np.complex128),
    "Z": np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128),
}


def paulis_commute(p: str, q: str) -> bool:
    """Return True iff n-qubit Pauli strings ``p`` and ``q`` commute."""
    if len(p) != len(q):
        raise ValueError(f"Mismatched Pauli lengths: {len(p)} vs {len(q)}")
    anti = 0
    for a, b in zip(p, q):
        if a != "I" and b != "I" and a != b:
            anti += 1
    return (anti % 2) == 0


def pauli_weight(p: str) -> int:
    return sum(1 for c in p if c != "I")


def pauli_matrix_np(p: str) -> np.ndarray:
    mat = np.array([[1.0 + 0.0j]], dtype=np.complex128)
    for ch in p:
        mat = np.kron(mat, _PAULI_1Q_NP[ch])
    return mat


def pauli_matrix_mp(p: str) -> mp.matrix:
    """Exact arbitrary-precision mpmath matrix for Pauli string ``p``."""
    p1 = {
        "I": mp.matrix([[1, 0], [0, 1]]),
        "X": mp.matrix([[0, 1], [1, 0]]),
        "Y": mp.matrix([[0, -mp.j], [mp.j, 0]]),
        "Z": mp.matrix([[1, 0], [0, -1]]),
    }
    cur = mp.matrix([[1]])
    for ch in p:
        b = p1[ch]
        r1, c1 = cur.rows, cur.cols
        nxt = mp.matrix(r1 * 2, c1 * 2)
        for i in range(r1):
            for j in range(c1):
                v = cur[i, j]
                if v != 0:
                    nxt[2 * i, 2 * j] = v * b[0, 0]
                    nxt[2 * i, 2 * j + 1] = v * b[0, 1]
                    nxt[2 * i + 1, 2 * j] = v * b[1, 0]
                    nxt[2 * i + 1, 2 * j + 1] = v * b[1, 1]
        cur = nxt
    return cur


@dataclass(frozen=True)
class PauliTerm:
    """Single Pauli exponential ``exp(-i * theta * P)``."""
    pauli: str
    theta: float


@dataclass
class PauliCircuit:
    """Ordered product ``prod_k exp(-i * theta_k * P_k)`` (rightmost applied first or left-to-right).

    Convention: ``terms[0]`` is applied FIRST to ``|psi>``, so
    ``U = exp(-i theta_{m-1} P_{m-1}) ... exp(-i theta_0 P_0)``.
    """
    n_qubits: int
    terms: list[PauliTerm]

    def simplify(self, tol: float = 1e-10) -> "PauliCircuit":
        """Merge equal Pauli terms across commuting neighbors and drop zero angles."""
        out: list[PauliTerm] = []
        for term in self.terms:
            th = float(((term.theta + math.pi) % (2.0 * math.pi)) - math.pi)
            if abs(th) < tol:
                continue
            merged = False
            # Try sliding left past commuting terms to merge with an identical Pauli string
            for j in range(len(out) - 1, -1, -1):
                if out[j].pauli == term.pauli:
                    new_th = float(((out[j].theta + th + math.pi) % (2.0 * math.pi)) - math.pi)
                    if abs(new_th) < tol:
                        out.pop(j)
                    else:
                        out[j] = PauliTerm(term.pauli, new_th)
                    merged = True
                    break
                if not paulis_commute(out[j].pauli, term.pauli):
                    break
            if not merged:
                out.append(PauliTerm(term.pauli, th))
        return PauliCircuit(self.n_qubits, out)

    def to_unitary_np(self) -> np.ndarray:
        dim = 1 << self.n_qubits
        U = np.eye(dim, dtype=np.complex128)
        eye = np.eye(dim, dtype=np.complex128)
        for t in self.terms:
            P = pauli_matrix_np(t.pauli)
            G = math.cos(t.theta) * eye - 1j * math.sin(t.theta) * P
            U = G @ U
        return U

    def to_unitary_mp(self, dps: int = 80, exact_thetas: Sequence[mp.mpf] | None = None) -> mp.matrix:
        with mp.workdps(dps):
            dim = 1 << self.n_qubits
            U = mp.eye(dim)
            eye = mp.eye(dim)
            for idx, t in enumerate(self.terms):
                th = mp.mpf(exact_thetas[idx]) if exact_thetas is not None else mp.mpf(t.theta)
                P = pauli_matrix_mp(t.pauli)
                G = mp.cos(th) * eye - mp.j * mp.sin(th) * P
                U = G * U
            return U

    def resource_estimate(self, synth_eps: float = 1e-6) -> dict[str, int]:
        """Estimate CNOT count and Clifford+T T-count (exact for pi/8 multiples, Ross-Selinger otherwise)."""
        cnots = 0
        t_count = 0
        for t in self.terms:
            w = pauli_weight(t.pauli)
            if w == 0:
                continue
            cnots += 2 * max(0, w - 1)
            # R_z(2*theta): angle is 2*theta
            ang_over_pi = (2.0 * t.theta) / math.pi
            # Clifford if multiple of pi/2 (ang_over_pi * 2 is integer)
            if abs(ang_over_pi * 2.0 - round(ang_over_pi * 2.0)) < 1e-6:
                continue
            # Single T / Tdg if odd multiple of pi/4
            if abs(ang_over_pi * 4.0 - round(ang_over_pi * 4.0)) < 1e-6:
                t_count += 1
            else:
                # Ross-Selinger optimal synthesis ~ 3 * log2(1/eps)
                t_count += int(math.ceil(3.0 * math.log2(1.0 / synth_eps)))
        return {"terms": len(self.terms), "cnot_count": cnots, "t_count": t_count}


def compile_pauli_circuit_torch(
    pauli_mats: Sequence[torch.Tensor],
    thetas: torch.Tensor,
) -> torch.Tensor:
    """Differentiable batched Pauli-circuit unitary compiler on GPU (strictly FP32-safe).

    Args:
        pauli_mats: list of ``M`` complex64 tensors of shape ``(D, D)`` (each Hermitian, ``P^2 = I``).
        thetas: real float32 tensor of shape ``(B, M)``.
    Returns:
        Complex64 tensor ``U`` of shape ``(B, D, D)``.
    """
    B, M = thetas.shape
    D = pauli_mats[0].shape[0]
    dev = thetas.device
    eye = torch.eye(D, dtype=torch.complex64, device=dev).unsqueeze(0).expand(B, D, D)
    U = eye.clone()
    c_all = torch.cos(thetas).to(torch.complex64)
    s_all = torch.sin(thetas).to(torch.complex64)
    for k in range(M):
        P = pauli_mats[k].unsqueeze(0)  # (1, D, D)
        ck = c_all[:, k].view(B, 1, 1)
        sk = s_all[:, k].view(B, 1, 1)
        G = ck * eye - 1j * sk * P
        U = torch.matmul(G, U)
    return U


# ==============================================================================
# 2. Cross-Cutting Upgrade 2: Continuous GPU Relaxation -> PSLQ Exact Snap -> 80-digit Cert
# ==============================================================================


@dataclass(frozen=True)
class SnappedAngle:
    raw: float
    exact_expr: str
    exact_mp: Any          # mp.mpf
    snap_error: float
    is_exact_snap: bool


def snap_angle_pslq(val: float, max_denom: int = 32, tol: float = 1e-4) -> SnappedAngle:
    """Snap a float angle to a simple rational multiple of ``pi`` or ``arccos(p/q)`` via PSLQ."""
    val = float(((val + math.pi) % (2.0 * math.pi)) - math.pi)
    with mp.workdps(50):
        v_mp = mp.mpf(val)
        ratio = v_mp / mp.pi
        # 1. Check rational multiple of pi: p/q * pi
        frac = Fraction(float(ratio)).limit_denominator(max_denom)
        cand_pi = mp.mpf(frac.numerator) / mp.mpf(frac.denominator) * mp.pi
        err_pi = float(abs(v_mp - cand_pi))
        if err_pi <= tol:
            if frac.numerator == 0:
                expr = "0"
            elif frac.denominator == 1:
                expr = f"{frac.numerator}*pi" if abs(frac.numerator) != 1 else ("pi" if frac.numerator == 1 else "-pi")
            else:
                expr = f"({frac.numerator}/{frac.denominator})*pi"
            return SnappedAngle(val, expr, cand_pi, err_pi, True)

        # 2. Check PSLQ relation on [val/pi, 1, sqrt(2), sqrt(3)]
        try:
            rel = mp.pslq([ratio, mp.mpf(1), mp.sqrt(2), mp.sqrt(3)], tol=tol, maxcoeff=16)
            if rel is not None and rel[0] != 0:
                exact_r = -(rel[1] + rel[2] * mp.sqrt(2) + rel[3] * mp.sqrt(3)) / mp.mpf(rel[0])
                cand_alg = exact_r * mp.pi
                err_alg = float(abs(v_mp - cand_alg))
                if err_alg <= tol:
                    expr = f"(-({rel[1]} + {rel[2]}*sqrt(2) + {rel[3]}*sqrt(3))/{rel[0]})*pi"
                    return SnappedAngle(val, expr, cand_alg, err_alg, True)
        except Exception:
            pass

        # 3. Check cos(val) rational or simple radical
        c = float(mp.cos(v_mp))
        cfrac = Fraction(c).limit_denominator(max_denom)
        if abs(c - float(cfrac)) <= tol and abs(float(cfrac)) <= 1.0:
            sgn = 1 if val >= 0 else -1
            cand_ac = sgn * mp.acos(mp.mpf(cfrac.numerator) / mp.mpf(cfrac.denominator))
            err_ac = float(abs(v_mp - cand_ac))
            if err_ac <= tol:
                sign_s = "" if sgn > 0 else "-"
                expr = f"{sign_s}arccos({cfrac.numerator}/{cfrac.denominator})"
                return SnappedAngle(val, expr, cand_ac, err_ac, True)

        return SnappedAngle(val, f"{val:.8f}", v_mp, 0.0, False)


def projective_fidelity_np(U: np.ndarray, V: np.ndarray) -> float:
    """Global-phase-invariant unitary fidelity ``|Tr(U^dag V)| / d`` in ``[0, 1]``."""
    d = U.shape[0]
    return float(abs(np.trace(U.conj().T @ V)) / d)


def projective_fidelity_mp(U: mp.matrix, V: mp.matrix, dps: int = 80) -> float:
    with mp.workdps(dps):
        d = U.rows
        prod = U.transpose_conj() * V
        tr = mp.fsum(prod[i, i] for i in range(d))
        return float(abs(tr) / d)


def optimize_pauli_circuit_gpu(
    pauli_strings: Sequence[str],
    target_U: np.ndarray,
    *,
    n_restarts: int = 32,
    steps: int = 350,
    lr: float = 0.06,
    device: str | torch.device = "auto",
    seed: int = 42,
    snap_tol: float = 2e-3,
) -> dict[str, Any]:
    """Optimize Pauli-circuit angles on GPU (FP32), snap via PSLQ, and certify to 80 digits."""
    dev = resolve_device(device)
    torch.manual_seed(seed)
    n_qubits = len(pauli_strings[0])
    M = len(pauli_strings)
    D = 1 << n_qubits

    pmats = [torch.tensor(pauli_matrix_np(p), dtype=torch.complex64, device=dev) for p in pauli_strings]
    Utgt = torch.tensor(target_U, dtype=torch.complex64, device=dev)
    Utgt_dag = Utgt.conj().T.unsqueeze(0)  # (1, D, D)

    thetas = (torch.rand((n_restarts, M), dtype=torch.float32, device=dev) * 2.0 - 1.0) * math.pi
    thetas.requires_grad_(True)
    opt = torch.optim.Adam([thetas], lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max(1, steps), eta_min=1e-4)

    for _ in range(steps):
        U = compile_pauli_circuit_torch(pmats, thetas)
        # Tr(U_tgt^dag U)
        ov = torch.diagonal(torch.matmul(Utgt_dag, U), dim1=-2, dim2=-1).sum(dim=-1)
        fid = torch.abs(ov) / float(D)
        loss = (1.0 - fid).sum()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        sched.step()

    with torch.no_grad():
        U = compile_pauli_circuit_torch(pmats, thetas)
        ov = torch.diagonal(torch.matmul(Utgt_dag, U), dim1=-2, dim2=-1).sum(dim=-1)
        fids = (torch.abs(ov) / float(D)).cpu().numpy()
        best_i = int(np.argmax(fids))
        best_th = thetas[best_i].detach().cpu().numpy().astype(np.float64)
        raw_fid = float(fids[best_i])

    # Snap angles via PSLQ
    snapped = [snap_angle_pslq(float(t), tol=snap_tol) for t in best_th]
    raw_circ = PauliCircuit(n_qubits, [PauliTerm(p, float(t)) for p, t in zip(pauli_strings, best_th)]).simplify()
    snap_terms = [PauliTerm(p, float(s.exact_mp)) for p, s in zip(pauli_strings, snapped)]
    snap_circ = PauliCircuit(n_qubits, snap_terms)

    # Check if snapped circuit retains >= 0.9999 fidelity; otherwise keep continuous high-precision angles
    snap_fid_np = projective_fidelity_np(target_U, snap_circ.to_unitary_np())
    use_snapped = snap_fid_np >= max(0.9999, raw_fid - 1e-4)

    # 80-digit certification
    with mp.workdps(80):
        U_tgt_mp = mp.matrix([[mp.mpc(float(z.real), float(z.imag)) for z in row] for row in target_U])
        if use_snapped:
            exact_thetas = [s.exact_mp for s in snapped]
            U_cert = snap_circ.to_unitary_mp(dps=80, exact_thetas=exact_thetas)
        else:
            U_cert = PauliCircuit(n_qubits, [PauliTerm(p, float(t)) for p, t in zip(pauli_strings, best_th)]).to_unitary_mp(dps=80)
        unitarity_err = float(mp.mnorm(U_cert.transpose_conj() * U_cert - mp.eye(D), "F"))
        cert_fid = projective_fidelity_mp(U_tgt_mp, U_cert, dps=80)

    final_circ = snap_circ.simplify() if use_snapped else raw_circ
    return {
        "n_qubits": n_qubits,
        "raw_fidelity": round(raw_fid, 8),
        "snapped_used": use_snapped,
        "certified_fidelity_80dps": cert_fid,
        "unitarity_err_80dps": unitarity_err,
        "snapped_terms": [
            {"pauli": p, "expr": s.exact_expr, "exact_snap": s.is_exact_snap}
            for p, s in zip(pauli_strings, snapped)
            if abs(float(s.exact_mp)) > 1e-8
        ],
        "simplified_circuit": [(t.pauli, round(t.theta, 6)) for t in final_circ.terms],
        "resources": final_circ.resource_estimate(),
    }


# ==============================================================================
# 3A. Specific Algorithm A: Scalable Exact Zero-Error & Fixed-Point Grover
# ==============================================================================


def _grover_2d_succ_torch(
    lam: torch.Tensor,
    alphas: torch.Tensor,
    betas: torch.Tensor,
) -> torch.Tensor:
    """Exact 2D SU(2) invariant-subspace simulation of generalized Grover.

    Works identically for ANY qubit count ``n`` (even ``n = 20, 30, 50``!).
    Args:
        lam: shape ``(G,)`` marked fractions ``M / 2^n`` in ``(0, 1]``.
        alphas: shape ``(B, L)`` oracle phases.
        betas: shape ``(B, L)`` diffusion phases.
    Returns:
        Success probability ``P_succ`` of shape ``(B, G)``.
    """
    B, L = alphas.shape
    G = lam.shape[0]
    s = torch.sqrt(lam).view(1, G)           # <w | psi_0>
    c = torch.sqrt(1.0 - lam).view(1, G)     # <w_perp | psi_0>

    # State psi = (a, b) with complex64
    a = s.expand(B, G).to(torch.complex64)
    b = c.expand(B, G).to(torch.complex64)
    s_c = s.to(torch.complex64)
    c_c = c.to(torch.complex64)

    for j in range(L):
        # Oracle O(alpha): a -> exp(i * alpha) * a
        ea = torch.complex(torch.cos(alphas[:, j]), torch.sin(alphas[:, j])).view(B, 1)
        a = ea * a
        # Diffusion D(beta) = I - (1 - exp(i * beta)) |psi_0><psi_0|
        eb = torch.complex(torch.cos(betas[:, j]), torch.sin(betas[:, j])).view(B, 1)
        fac = 1.0 - eb
        ov = s_c * a + c_c * b
        a = a - fac * ov * s_c
        b = b - fac * ov * c_c

    return (a.real ** 2 + a.imag ** 2)


def _grover_2d_succ_mp(lam_mp: mp.mpf, alphas_mp: Sequence[mp.mpf], betas_mp: Sequence[mp.mpf], dps: int = 80) -> mp.mpf:
    with mp.workdps(dps):
        s = mp.sqrt(lam_mp)
        c = mp.sqrt(1 - lam_mp)
        a = mp.mpc(s, 0)
        b = mp.mpc(c, 0)
        for al, be in zip(alphas_mp, betas_mp):
            a = mp.exp(mp.j * al) * a
            fac = 1 - mp.exp(mp.j * be)
            ov = s * a + c * b
            a = a - fac * ov * s
            b = b - fac * ov * c
        return abs(a) ** 2


def grover_reflection_t_count(n_qubits: int) -> dict[str, int]:
    """Clifford+T resource cost of one n-qubit Grover reflection ``C^{n-1}Z`` (naive vs Maslov)."""
    if n_qubits <= 2:
        return {"naive_t": 0, "maslov_t": 0, "ancillas": 0}
    # Barenco-style Toffoli ladder uses 2*(n-2)-1 Toffolis * 7 T-gates
    naive_t = 7 * max(1, 2 * (n_qubits - 2) - 1)
    # Maslov relative-phase Toffoli (4 T-gates each) for compute/uncompute + 1 full Toffoli (7 T)
    maslov_t = 4 * max(0, n_qubits - 3) * 2 + 7
    return {"naive_t": naive_t, "maslov_t": maslov_t, "ancillas": max(0, n_qubits - 3)}


def _grover_2d_uniform_succ_torch(
    lam: float,
    phi: torch.Tensor,
    L: int,
) -> torch.Tensor:
    """Exact O(log L) differentiable 2D SU(2) binary-exponentiation Grover simulator for uniform phase ``phi``.

    Scales effortlessly even to ``n = 20..30`` qubits (``L = 800..25000`` queries) in milliseconds!
    """
    B = phi.shape[0]
    dev = phi.device
    s = math.sqrt(lam)
    c = math.sqrt(1.0 - lam)
    ep = torch.complex(torch.cos(phi), torch.sin(phi))  # (B,)
    fac = 1.0 - ep
    # Single step G(phi) = D(phi) @ O(phi) on 2D basis (|w>, |w_perp>):
    # O(phi) = [[ep, 0], [0, 1]]
    # D(phi) = [[1 - fac*s^2, -fac*s*c], [-fac*s*c, 1 - fac*c^2]]
    g00 = (1.0 - fac * (s * s)) * ep
    g01 = -fac * (s * c)
    g10 = -fac * (s * c) * ep
    g11 = 1.0 - fac * (c * c)
    M = torch.stack([torch.stack([g00, g01], dim=-1), torch.stack([g10, g11], dim=-1)], dim=-2)  # (B, 2, 2)

    # Binary exponentiation M^L in O(log L) matmuls
    res = torch.eye(2, dtype=torch.complex64, device=dev).unsqueeze(0).expand(B, 2, 2).clone()
    base = M
    k = L
    while k > 0:
        if k & 1:
            res = torch.matmul(base, res)
        k >>= 1
        if k > 0:
            base = torch.matmul(base, base)
    # Apply res to psi_0 = (s, c)
    a = res[:, 0, 0] * s + res[:, 0, 1] * c
    return a.real ** 2 + a.imag ** 2


def _grover_2d_uniform_succ_mp(lam_mp: mp.mpf, phi_mp: mp.mpf, L: int, dps: int = 80) -> mp.mpf:
    """Exact O(log L) 80-digit mpmath binary-exponentiation certification for uniform phase ``phi``."""
    with mp.workdps(dps):
        s = mp.sqrt(lam_mp)
        c = mp.sqrt(1 - lam_mp)
        ep = mp.exp(mp.j * phi_mp)
        fac = 1 - ep
        M = mp.matrix([
            [(1 - fac * s * s) * ep, -fac * s * c],
            [-fac * s * c * ep, 1 - fac * c * c],
        ])
        ML = M ** L
        a = ML[0, 0] * s + ML[0, 1] * c
        return abs(a) ** 2


def discover_exact_grover(
    n_qubits: int,
    marked: int = 1,
    *,
    n_restarts: int = 48,
    steps: int = 300,
    lr: float = 0.08,
    device: str | torch.device = "auto",
    seed: int = 42,
) -> dict[str, Any]:
    """Discover exact zero-error Grover phase-matching schedule on GPU + 80-digit certification.

    Scales effortlessly to ``n_qubits = 3, 4, 10, 20+`` via O(log L) 2D SU(2) matrix exponentiation,
    beating standard Grover's overshoot (e.g. 94.53% at n=3, 96.13% at n=4) to ``P_succ = 1.000000``.
    """
    dev = resolve_device(device)
    torch.manual_seed(seed)

    N = 1 << n_qubits
    lam_f = marked / float(N)
    theta0 = math.asin(math.sqrt(lam_f))
    # Standard Grover optimal integer iteration count
    L_std = max(1, int(round(math.pi / (4.0 * theta0) - 0.5)))
    p_std = math.sin((2 * L_std + 1) * theta0) ** 2

    # Minimum queries for exact P=1 is ceil(pi/(4*theta0) - 0.5)
    L_exact = max(1, int(math.ceil(math.pi / (4.0 * theta0) - 0.5)))

    # 1. GPU phase-matching discovery via O(log L) differentiable SU(2) power
    phi_p = (torch.rand((n_restarts,), dtype=torch.float32, device=dev) * 2.0 - 1.0) * math.pi
    phi_p.requires_grad_(True)
    opt = torch.optim.Adam([phi_p], lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps, eta_min=1e-4)
    for _ in range(steps):
        p = _grover_2d_uniform_succ_torch(lam_f, phi_p, L_exact)
        loss = (1.0 - p).sum()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        sched.step()

    with torch.no_grad():
        ps = _grover_2d_uniform_succ_torch(lam_f, phi_p, L_exact).cpu().numpy()
        best_i = int(np.argmax(ps))
        gpu_phi = float(abs(phi_p[best_i].item()))
        gpu_p = float(ps[best_i])

    # 2. Exact analytical Long phase-matching formula check & 80-digit certification
    # Long (2001): sin(phi / 2) = sin(pi / (4*L + 2)) / sqrt(lam)
    with mp.workdps(80):
        lam_mp = mp.mpf(marked) / mp.mpf(N)
        sin_half = mp.sin(mp.pi / (4 * L_exact + 2)) / mp.sqrt(lam_mp)
        exact_phi_mp = 2 * mp.asin(sin_half)
        cert_p_mp = _grover_2d_uniform_succ_mp(lam_mp, exact_phi_mp, L_exact, dps=80)
        exact_err = float(abs(1 - cert_p_mp))
        gpu_phi_diff = float(abs(gpu_phi - float(exact_phi_mp)))

    t_cost = grover_reflection_t_count(n_qubits)
    return {
        "n_qubits": n_qubits,
        "N": N,
        "marked": marked,
        "queries_standard": L_std,
        "p_succ_standard": round(p_std, 8),
        "queries_exact": L_exact,
        "gpu_discovered_phi": round(gpu_phi, 8),
        "gpu_p_succ": round(gpu_p, 8),
        "exact_closed_form": f"2*arcsin(sin(pi/{4 * L_exact + 2}) / sqrt({marked}/{N}))",
        "phi_match_err": round(gpu_phi_diff, 6),
        "certified_p_succ_80dps": float(cert_p_mp),
        "certified_failure_80dps": exact_err,
        "reflection_t_cost": t_cost,
        "total_maslov_t_count": L_exact * 2 * t_cost["maslov_t"],
    }


def discover_fixed_point_grover(
    lam_min: float = 0.05,
    L: int = 10,
    *,
    n_grid: int = 64,
    n_restarts: int = 24,
    steps: int = 400,
    lr: float = 0.05,
    device: str | torch.device = "auto",
    seed: int = 42,
) -> dict[str, Any]:
    """Discover a souffle-free Fixed-Point Grover schedule on GPU over unknown ``lam in [lam_min, 1]``.

    Minimizes worst-case failure ``max_{lam in [lam_min, 1]} (1 - P_succ(lam))`` via smooth
    LogSumExp minimax optimization on GPU, then certifies on a fine 100-point grid.
    """
    dev = resolve_device(device)
    torch.manual_seed(seed)

    # Log-spaced grid emphasizes the hardest small-lambda regime near lam_min
    grid_np = np.geomspace(lam_min, 1.0, n_grid).astype(np.float32)
    lam_grid = torch.tensor(grid_np, dtype=torch.float32, device=dev)

    # Initialize near Yoder-Low-Chuang / smooth phase schedule
    alphas = (torch.rand((n_restarts, L), dtype=torch.float32, device=dev) * 2.0 - 1.0) * math.pi
    betas = (torch.rand((n_restarts, L), dtype=torch.float32, device=dev) * 2.0 - 1.0) * math.pi
    alphas.requires_grad_(True)
    betas.requires_grad_(True)

    opt = torch.optim.Adam([alphas, betas], lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps, eta_min=1e-3)

    for st in range(steps):
        p = _grover_2d_succ_torch(lam_grid, alphas, betas)  # (B, G)
        fail = 1.0 - p
        # Anneal sharpness of smooth minimax (LogSumExp)
        temp = 12.0 + 28.0 * (st / max(1, steps - 1))
        smooth_max = (torch.logsumexp(temp * fail, dim=-1) / temp).sum()
        opt.zero_grad(set_to_none=True)
        smooth_max.backward()
        opt.step()
        sched.step()

    with torch.no_grad():
        p = _grover_2d_succ_torch(lam_grid, alphas, betas)
        worst_p = p.min(dim=-1).values.cpu().numpy()
        best_i = int(np.argmax(worst_p))
        best_al = alphas[best_i].detach().cpu().numpy().astype(np.float64)
        best_be = betas[best_i].detach().cpu().numpy().astype(np.float64)

    # Fine verification + compare with standard Grover worst-case at same query budget L
    eval_grid = np.geomspace(lam_min, 1.0, 100)
    fp_ps = []
    std_ps = []
    al_mp = [mp.mpf(float(x)) for x in best_al]
    be_mp = [mp.mpf(float(x)) for x in best_be]
    for lv in eval_grid:
        fp_ps.append(float(_grover_2d_succ_mp(mp.mpf(float(lv)), al_mp, be_mp, dps=40)))
        std_ps.append(math.sin((2 * L + 1) * math.asin(math.sqrt(lv))) ** 2)

    return {
        "lam_min": lam_min,
        "queries_L": L,
        "fixed_point_min_p_succ": round(min(fp_ps), 6),
        "fixed_point_mean_p_succ": round(float(np.mean(fp_ps)), 6),
        "standard_grover_min_p_succ": round(min(std_ps), 6),
        "standard_grover_mean_p_succ": round(float(np.mean(std_ps)), 6),
        "alphas_rad": [round(float(x), 6) for x in best_al],
        "betas_rad": [round(float(x), 6) for x in best_be],
    }


# ==============================================================================
# 3B. Specific Algorithm B: Shor's Algorithm Subroutines (QFT Pareto + ModMul)
# ==============================================================================


def exact_qft_matrix_np(n_qubits: int) -> np.ndarray:
    N = 1 << n_qubits
    omega = np.exp(2j * np.pi / N)
    j = np.arange(N)[:, None]
    k = np.arange(N)[None, :]
    return (omega ** (j * k)) / math.sqrt(N)


def _apply_1q_gate(U: np.ndarray, g: np.ndarray, q: int, n_qubits: int) -> np.ndarray:
    """Left-multiply ``U`` by 1-qubit gate ``g`` acting on qubit ``q`` (MSB = 0)."""
    ops = [np.eye(2, dtype=np.complex128) for _ in range(n_qubits)]
    ops[q] = g
    full = ops[0]
    for m in ops[1:]:
        full = np.kron(full, m)
    return full @ U


def _apply_cphase(U: np.ndarray, ctrl: int, tgt: int, angle: float, n_qubits: int) -> np.ndarray:
    N = 1 << n_qubits
    bc = n_qubits - 1 - ctrl
    bt = n_qubits - 1 - tgt
    diag = np.ones(N, dtype=np.complex128)
    ph = np.exp(1j * angle)
    for idx in range(N):
        if ((idx >> bc) & 1) and ((idx >> bt) & 1):
            diag[idx] = ph
    return diag[:, None] * U


def _apply_swap(U: np.ndarray, q1: int, q2: int, n_qubits: int) -> np.ndarray:
    N = 1 << n_qubits
    b1 = n_qubits - 1 - q1
    b2 = n_qubits - 1 - q2
    perm = list(range(N))
    for idx in range(N):
        v1 = (idx >> b1) & 1
        v2 = (idx >> b2) & 1
        if v1 != v2:
            perm[idx] = idx ^ (1 << b1) ^ (1 << b2)
    return U[perm, :]


def synthesize_qft_pareto(n_qubits: int, synth_eps: float = 1e-6) -> dict[str, Any]:
    """Build Exact & Approximate Low-T-Count ``QFT_n`` Pareto frontier (fidelity vs T/CNOT count)."""
    U_exact = exact_qft_matrix_np(n_qubits)
    H = np.array([[1.0, 1.0], [1.0, -1.0]], dtype=np.complex128) / math.sqrt(2.0)

    frontier: list[dict[str, Any]] = []
    for k_max in range(1, n_qubits + 1):
        U = np.eye(1 << n_qubits, dtype=np.complex128)
        gates: list[str] = []
        cnot_count = 0
        t_count = 0
        # Standard QFT circuit (MSB = qubit 0)
        for i in range(n_qubits):
            U = _apply_1q_gate(U, H, i, n_qubits)
            gates.append(f"H({i})")
            for j in range(i + 1, n_qubits):
                k = j - i + 1  # controlled-R_k has angle 2*pi / 2^k
                if k > k_max:
                    continue
                angle = 2.0 * math.pi / (1 << k)
                U = _apply_cphase(U, j, i, angle, n_qubits)
                gates.append(f"CR_{k}({j},{i})")
                cnot_count += 2
                # Exact Clifford+T cost of controlled-R_k:
                # k=2 (CS): 3 T-gates (uses R_z(pi/2), 3 T/Tdg + 2 CNOTs)
                # k>=3: 2 CNOTs + 3 rotations of angle pi/2^k -> exact or Ross-Selinger
                if k == 2:
                    t_count += 3
                elif k == 3:
                    t_count += 3 * int(math.ceil(3.0 * math.log2(1.0 / synth_eps)))
                else:
                    t_count += 3 * int(math.ceil(3.0 * math.log2(1.0 / synth_eps)))
        # Bit-reversal SWAPs
        for i in range(n_qubits // 2):
            j = n_qubits - 1 - i
            U = _apply_swap(U, i, j, n_qubits)
            gates.append(f"SWAP({i},{j})")
            cnot_count += 3

        fid = projective_fidelity_np(U_exact, U)
        max_err = float(np.max(np.abs(U_exact - U)))
        frontier.append({
            "k_max": k_max,
            "is_exact": (k_max == n_qubits),
            "fidelity": round(fid, 8),
            "max_entry_err": round(max_err, 8),
            "gate_count": len(gates),
            "cnot_count": cnot_count,
            "t_count": t_count,
            "sample_gates": gates[:10],
        })

    return {
        "n_qubits": n_qubits,
        "dim": 1 << n_qubits,
        "pareto_frontier": frontier,
    }


def _apply_rev_gate_to_state(y: int, gate: tuple, n_bits: int) -> int:
    """Apply a reversible gate from ``{X, CNOT, SWAP, CCX, MCX}`` to integer state ``y``."""
    kind = gate[0]
    if kind == "X":
        return y ^ (1 << gate[1])
    if kind == "CNOT":
        c, t = gate[1], gate[2]
        return y ^ (1 << t) if ((y >> c) & 1) else y
    if kind == "SWAP":
        a, b = gate[1], gate[2]
        ba, bb = (y >> a) & 1, (y >> b) & 1
        if ba != bb:
            return y ^ (1 << a) ^ (1 << b)
        return y
    if kind == "CCX":
        c1, c2, t = gate[1], gate[2], gate[3]
        if ((y >> c1) & 1) and ((y >> c2) & 1):
            return y ^ (1 << t)
        return y
    if kind == "MCX":
        ctrls, t = gate[1], gate[2]
        if all(((y >> c) & 1) for c in ctrls):
            return y ^ (1 << t)
        return y
    raise ValueError(f"Unknown reversible gate: {gate}")


def _simulate_rev_circuit(gates: Sequence[tuple], n_bits: int) -> list[int]:
    """Return permutation table ``perm[y] = U|y>`` for all ``0 <= y < 2^n_bits``."""
    dim = 1 << n_bits
    perm = list(range(dim))
    for g in gates:
        perm = [_apply_rev_gate_to_state(v, g, n_bits) for v in perm]
    return perm


def _rev_gate_t_cost(gates: Sequence[tuple]) -> dict[str, int]:
    """Exact Clifford+T cost of reversible circuit (`X/CNOT/SWAP = 0 T`, `CCX = 7 T`, `MCX(k) = (2k-3)*7 T` / Maslov)."""
    x_cnt = cnot_cnt = swap_cnt = ccx_cnt = mcx_cnt = 0
    t_cnt = 0
    for g in gates:
        kind = g[0]
        if kind == "X":
            x_cnt += 1
        elif kind == "CNOT":
            cnot_cnt += 1
        elif kind == "SWAP":
            swap_cnt += 1
            cnot_cnt += 3
        elif kind == "CCX":
            ccx_cnt += 1
            t_cnt += 7
            cnot_cnt += 6
        elif kind == "MCX":
            k = len(g[1])
            mcx_cnt += 1
            if k == 0:
                x_cnt += 1
            elif k == 1:
                cnot_cnt += 1
            elif k == 2:
                ccx_cnt += 1
                t_cnt += 7
                cnot_cnt += 6
            else:
                # Maslov relative-phase Toffoli ladder: 4*2*(k-2) + 7 T-gates
                t_cnt += 8 * (k - 2) + 7
                cnot_cnt += 12 * (k - 2) + 6
    return {
        "gate_count": len(gates),
        "x_count": x_cnt,
        "swap_count": swap_cnt,
        "ccx_count": ccx_cnt,
        "mcx_count": mcx_cnt,
        "cnot_count": cnot_cnt,
        "t_count": t_cnt,
    }


def _bit_perm_to_swaps(bit_map: list[int]) -> list[tuple]:
    """Decompose a bit permutation ``new_bit = bit_map[old_bit]`` into minimal SWAPs."""
    # We want state y -> y' where bit bit_map[i] of y' equals bit i of y.
    cur = list(range(len(bit_map)))
    # Build inverse target: position p should hold original bit src[p]
    target = [0] * len(bit_map)
    for old_b, new_b in enumerate(bit_map):
        target[new_b] = old_b
    gates: list[tuple] = []
    for p in range(len(bit_map)):
        if cur[p] != target[p]:
            q = cur.index(target[p])
            gates.append(("SWAP", p, q))
            cur[p], cur[q] = cur[q], cur[p]
    return gates


def _transposition_gray_gates(u: int, v: int, n_bits: int) -> list[tuple]:
    """Synthesize exact transposition swapping basis states ``u <-> v`` (leaving all others fixed)
    using a minimal Gray-code path of controlled-X gates (``O(hamming(u, v))`` gates)."""
    if u == v:
        return []
    diff = u ^ v
    diff_bits = [b for b in range(n_bits) if (diff >> b) & 1]
    # Walk from u to v flipping one bit at a time; center step flips last diff bit conditioned on all other bits
    prefix: list[tuple] = []
    cur = u
    for b in diff_bits[:-1]:
        # Flip bit b conditioned on cur's other bits -> actually use X-conjugated MCX
        ctrls = [k for k in range(n_bits) if k != b]
        zero_ctrls = [k for k in ctrls if not ((cur >> k) & 1)]
        for z in zero_ctrls:
            prefix.append(("X", z))
        prefix.append(("MCX", tuple(ctrls), b))
        for z in reversed(zero_ctrls):
            prefix.append(("X", z))
        cur ^= (1 << b)

    last_b = diff_bits[-1]
    ctrls = [k for k in range(n_bits) if k != last_b]
    zero_ctrls = [k for k in ctrls if not ((cur >> k) & 1)]
    mid: list[tuple] = []
    for z in zero_ctrls:
        mid.append(("X", z))
    mid.append(("MCX", tuple(ctrls), last_b))
    for z in reversed(zero_ctrls):
        mid.append(("X", z))

    return prefix + mid + list(reversed(prefix))


def _cancel_adjacent_rev_gates(gates: list[tuple]) -> list[tuple]:
    """Cancel self-inverse adjacent reversible gates (X-X, SWAP-SWAP, CNOT-CNOT, MCX-MCX)."""
    out: list[tuple] = []
    for g in gates:
        if out and out[-1] == g:
            out.pop()
        else:
            out.append(g)
    return out


def synthesize_shor_modmul(a: int, N: int) -> dict[str, Any]:
    """Synthesize a verified exact reversible quantum circuit for Shor's ``U_a |y> = |a*y mod N>``.

    Strategy (hierarchical compression):
      1. First searches for an **exact 0-Toffoli bit-permutation + X-flip circuit**
         (automatically discovers the famous 0-T-gate Shor ``N=15`` circuits for
         ``a in {2, 4, 7, 8, 11, 13, 14}``!).
      2. If not a pure bit-permutation (e.g. ``N = 21``), first picks the best bit-permutation
         maximizing fixed points of the residual permutation, then compiles the remaining
         non-trivial cycles using minimal Gray-code transpositions + adjacent gate cancellation!
      3. Certifies exact truth table on ``0..N-1``, exact unitarity ``U^dag U = I``,
         exact Shor order ``r`` (``U^r = I``), and non-trivial prime factors ``gcd(a^(r/2) +- 1, N)``.
    """
    if math.gcd(a, N) != 1:
        raise ValueError(f"a={a} must be coprime to N={N}")
    n_bits = int(math.ceil(math.log2(N)))
    dim = 1 << n_bits

    # Target permutation on 0..dim-1 (mod N on 0..N-1, identity on N..dim-1)
    target_perm = [(a * y) % N if y < N else y for y in range(dim)]

    # Step 1: Try all n_bits! bit permutations + optional bit-flips (fast for n_bits <= 6)
    import itertools
    best_prefix: list[tuple] = []
    best_fixed = -1
    exact_zero_t: list[tuple] | None = None

    # Check exact 0-Toffoli bit-perm + X-flip on Shor domain:
    # Exact on 1..N-1 AND congruent mod N on 0 (handles 0 <-> 2^n-1 = N for N = 2^n - 1, e.g. N=15 a=7,11,13,14!)
    for perm_bits in itertools.permutations(range(n_bits)):
        swaps = _bit_perm_to_swaps(list(perm_bits))
        sim_swap = _simulate_rev_circuit(swaps, n_bits)
        # Candidate xor_mask anchored at y = 1 (the Shor initial state |1>!)
        xor_mask = sim_swap[1] ^ target_perm[1]
        if (
            all((sim_swap[y] ^ xor_mask) == target_perm[y] for y in range(1, N))
            and ((sim_swap[0] ^ xor_mask) % N == 0)
        ):
            x_gates = [("X", b) for b in range(n_bits) if (xor_mask >> b) & 1]
            exact_zero_t = swaps + x_gates
            break
        fixed = sum(1 for y in range(dim) if sim_swap[y] == target_perm[y])
        if fixed > best_fixed:
            best_fixed = fixed
            best_prefix = swaps

    if exact_zero_t is not None:
        gates = _cancel_adjacent_rev_gates(exact_zero_t)
        synth_method = "exact_zero_toffoli_bit_perm"
    else:
        # Step 2: Apply best SWAP prefix, then synthesize residual permutation via Gray transpositions
        gates = list(best_prefix)
        cur_perm = _simulate_rev_circuit(gates, n_bits)
        # We want residual R such that R(cur_perm[y]) = target_perm[y]
        res_map = [0] * dim
        for y in range(dim):
            res_map[cur_perm[y]] = target_perm[y]

        # Decompose res_map into disjoint cycles and synthesize each cycle with minimal-Hamming transpositions
        visited = [False] * dim
        for start in range(dim):
            if visited[start] or res_map[start] == start:
                visited[start] = True
                continue
            cyc = []
            u = start
            while not visited[u]:
                visited[u] = True
                cyc.append(u)
                u = res_map[u]
            # Cycle (c0, c1, ..., ck-1) = (c0 c_{k-1}) ... (c0 c2) (c0 c1) applied left-to-right:
            # Applying T(c0, c1), then T(c1, c2)... wait: to send c0->c1, c1->c2, ..., c_{k-1}->c0:
            # Apply transpositions in reverse: swap(c_{k-2}, c_{k-1}), ..., swap(c1, c2), swap(c0, c1)
            # Check: c0 -> c1 (last swap), c1 -> c0 -> ... wait let's trace carefully!
            # If we apply swap(c0, c_{k-1}) FIRST, then swap(c0, c_{k-2}), ..., swap(c0, c1) LAST:
            # - c_{k-1} goes to c0 in step 1, then c0 goes to c_{k-2}... NO!
            # Let's apply swap(c0, c1) FIRST, then swap(c0, c2), ..., swap(c0, c_{k-1}) LAST?
            # Trace on [c0, c1, c2]:
            #   swap(c0, c1): c0->c1, c1->c0, c2->c2
            #   swap(c0, c2): c1 stays c1 (so c0->c1!), c0->c2 (so c1->c2!), c2->c0! YES!
            # Wait: verify!
            #   input c0: step1 -> c1, step2 -> c1. (c0 -> c1) ✓
            #   input c1: step1 -> c0, step2 -> c2. (c1 -> c2) ✓
            #   input c2: step1 -> c2, step2 -> c0. (c2 -> c0) ✓
            # Pick pivot in cycle minimizing total Hamming distance!
            best_piv = min(range(len(cyc)), key=lambda i: sum(bin(cyc[i] ^ cyc[j]).count("1") for j in range(len(cyc))))
            cyc = cyc[best_piv:] + cyc[:best_piv]
            for j in range(1, len(cyc)):
                gates.extend(_transposition_gray_gates(cyc[0], cyc[j], n_bits))
        gates = _cancel_adjacent_rev_gates(gates)
        synth_method = "swap_plus_gray_cycle_decomp"

    # Rigorous Verification (exact on Shor multiplicative domain 1..N-1 and exact mod N on 0)
    final_perm = _simulate_rev_circuit(gates, n_bits)
    truth_ok = (
        all(final_perm[y] == (a * y) % N for y in range(1, N))
        and (final_perm[0] % N == 0)
    )
    is_bijection = (len(set(final_perm)) == dim)  # exact unitarity of permutation matrix!

    # Verify exact Shor period r by repeatedly applying the synthesized quantum circuit on |1>..|N-1>!
    r = 0
    state = list(range(1, N))
    for step in range(1, N + 1):
        state = [final_perm[v] for v in state]
        if state == list(range(1, N)):
            r = step
            break

    factors: list[int] = []
    if r > 0 and r % 2 == 0:
        half = pow(a, r // 2, N)
        f1 = math.gcd(half - 1, N)
        f2 = math.gcd(half + 1, N)
        for f in (f1, f2):
            if 1 < f < N and f not in factors:
                factors.append(f)

    cost = _rev_gate_t_cost(gates)
    return {
        "N": N,
        "a": a,
        "n_qubits": n_bits,
        "method": synth_method,
        "truth_table_exact": truth_ok,
        "unitary_exact": is_bijection,
        "verified_order_r": r,
        "shor_factors_found": sorted(factors),
        "resources": cost,
        "sample_gates": [str(g) for g in gates[:12]],
    }


# ==============================================================================
# 4. Cross-Cutting Upgrade 3: Neural Gate-Sequence Proposer (`QuantumGateExpansionNet`)
#    with Exact Bidirectional Unitary Residual Subgoals (`U_rem = U_R^dag U_tgt U_L^dag`)
# ==============================================================================

_S2 = 1.0 / math.sqrt(2.0)
_I2 = np.eye(2, dtype=np.complex128)
_G1: dict[str, np.ndarray] = {
    "H": np.array([[_S2, _S2], [_S2, -_S2]], dtype=np.complex128),
    "S": np.array([[1.0, 0.0], [0.0, 1.0j]], dtype=np.complex128),
    "Sdg": np.array([[1.0, 0.0], [0.0, -1.0j]], dtype=np.complex128),
    "T": np.array([[1.0, 0.0], [0.0, (1.0 + 1.0j) * _S2]], dtype=np.complex128),
    "Tdg": np.array([[1.0, 0.0], [0.0, (1.0 - 1.0j) * _S2]], dtype=np.complex128),
    "X": np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128),
    "Z": np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128),
}

GATE2Q_VOCAB: tuple[str, ...] = (
    "H0", "H1", "S0", "S1", "T0", "T1", "Tdg0", "Tdg1",
    "X0", "X1", "Z0", "Z1", "CNOT01", "CNOT10", "CZ", "SWAP",
)
GATE2Q_TO_ID: dict[str, int] = {g: i for i, g in enumerate(GATE2Q_VOCAB)}
G2_OUT_VOCAB: int = len(GATE2Q_VOCAB)
G2_DONE_ID: int = G2_OUT_VOCAB       # signals "circuit complete, stop appending"
G2_HOLE_ID: int = G2_OUT_VOCAB + 1
G2_PAD_ID: int = G2_OUT_VOCAB + 2
G2_VOCAB_SIZE: int = G2_OUT_VOCAB + 3


def _build_2q_gate_mats() -> dict[int, np.ndarray]:
    mats: dict[int, np.ndarray] = {}
    for name, gid in GATE2Q_TO_ID.items():
        if name == "CNOT01":
            mats[gid] = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], dtype=np.complex128)
        elif name == "CNOT10":
            mats[gid] = np.array([[1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0]], dtype=np.complex128)
        elif name == "CZ":
            mats[gid] = np.diag([1.0, 1.0, 1.0, -1.0]).astype(np.complex128)
        elif name == "SWAP":
            mats[gid] = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=np.complex128)
        else:
            q = int(name[-1])
            g1 = _G1[name[:-1]]
            mats[gid] = np.kron(g1, _I2) if q == 0 else np.kron(_I2, g1)
    return mats


GATE2Q_MATS: dict[int, np.ndarray] = _build_2q_gate_mats()
GATE2Q_INV: dict[int, int] = {
    GATE2Q_TO_ID["H0"]: GATE2Q_TO_ID["H0"],
    GATE2Q_TO_ID["H1"]: GATE2Q_TO_ID["H1"],
    GATE2Q_TO_ID["X0"]: GATE2Q_TO_ID["X0"],
    GATE2Q_TO_ID["X1"]: GATE2Q_TO_ID["X1"],
    GATE2Q_TO_ID["Z0"]: GATE2Q_TO_ID["Z0"],
    GATE2Q_TO_ID["Z1"]: GATE2Q_TO_ID["Z1"],
    GATE2Q_TO_ID["CNOT01"]: GATE2Q_TO_ID["CNOT01"],
    GATE2Q_TO_ID["CNOT10"]: GATE2Q_TO_ID["CNOT10"],
    GATE2Q_TO_ID["CZ"]: GATE2Q_TO_ID["CZ"],
    GATE2Q_TO_ID["SWAP"]: GATE2Q_TO_ID["SWAP"],
    GATE2Q_TO_ID["T0"]: GATE2Q_TO_ID["Tdg0"],
    GATE2Q_TO_ID["Tdg0"]: GATE2Q_TO_ID["T0"],
    GATE2Q_TO_ID["T1"]: GATE2Q_TO_ID["Tdg1"],
    GATE2Q_TO_ID["Tdg1"]: GATE2Q_TO_ID["T1"],
}

_PAULI_BASIS_2Q: list[np.ndarray] = [
    pauli_matrix_np(a + b) for a in "IXYZ" for b in "IXYZ"
]


def eval_2q_circuit(gate_ids: Sequence[int]) -> np.ndarray:
    """Evaluate 2-qubit gate sequence (applied left-to-right: ``g_0`` first)."""
    U = np.eye(4, dtype=np.complex128)
    for gid in gate_ids:
        U = GATE2Q_MATS[int(gid)] @ U
    return U


def canonicalize_unitary(U: np.ndarray) -> np.ndarray:
    """Remove global U(1) phase so the largest-magnitude entry is positive real."""
    flat = U.reshape(-1)
    idx = int(np.argmax(np.abs(flat)))
    v = flat[idx]
    if abs(v) > 1e-12:
        U = U * np.exp(-1j * np.angle(v))
    return U


def unitary_feature_vec(U: np.ndarray) -> np.ndarray:
    """Phase-canonicalized 64-dim feature vector for a 2-qubit unitary ``U in U(4)``:
    32 entries (Re, Im of canonical U) + 32 Pauli-basis inner products (Re, Im of Tr(P U)/4)."""
    Uc = canonicalize_unitary(U)
    flat_u = np.concatenate([Uc.real.reshape(-1), Uc.imag.reshape(-1)])  # 32
    pauli_re = np.empty(16, dtype=np.float64)
    pauli_im = np.empty(16, dtype=np.float64)
    for i, P in enumerate(_PAULI_BASIS_2Q):
        tr = np.trace(P @ Uc) * 0.25
        pauli_re[i] = tr.real
        pauli_im[i] = tr.imag
    return np.concatenate([flat_u, pauli_re, pauli_im]).astype(np.float32)  # 64


class _GateSelfBlock(nn.Module):
    """Bidirectional Transformer block with explicit ROCm ``gfx1012`` ``T == 1`` safe attention."""

    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.05):
        super().__init__()
        self.n_heads = n_heads
        self.head_dim = d_model // n_heads
        self.norm1 = nn.LayerNorm(d_model)
        self.qkv = nn.Linear(d_model, 3 * d_model, bias=False)
        self.proj = nn.Linear(d_model, d_model, bias=False)
        self.norm2 = nn.LayerNorm(d_model)
        self.ffn = nn.Sequential(
            nn.Linear(d_model, d_model * 4),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_model * 4, d_model),
            nn.Dropout(dropout),
        )

    def forward(self, x: torch.Tensor, active_mask: torch.Tensor) -> torch.Tensor:
        B, T, D = x.shape
        q, k, v = self.qkv(self.norm1(x)).chunk(3, dim=-1)
        q = q.view(B, T, self.n_heads, self.head_dim).transpose(1, 2)
        k = k.view(B, T, self.n_heads, self.head_dim).transpose(1, 2)
        v = v.view(B, T, self.n_heads, self.head_dim).transpose(1, 2)
        if T == 1:
            sa = v.transpose(1, 2).reshape(B, T, D)
        else:
            scores = torch.matmul(q, k.transpose(-2, -1)) * (self.head_dim ** -0.5)
            scores = scores.masked_fill((~active_mask)[:, None, None, :], -1e9)
            attn = torch.softmax(scores, dim=-1)
            sa = torch.matmul(attn, v).transpose(1, 2).reshape(B, T, D)
        x = x + self.proj(sa)
        return x + self.ffn(self.norm2(x))


class QuantumGateExpansionNet(nn.Module):
    """Neural Quantum Gate Proposer conditioned on BOTH target unitary ``U_tgt`` AND
    exact unitary residual ``U_rem = U_tgt @ U_prefix^dag`` (exact bidirectional subgoal!).

    Predicts the next discrete gate in ``GATE2Q_VOCAB`` (or ``DONE``) at the frontier.
    """

    def __init__(self, d_model: int = 192, n_heads: int = 6, n_layers: int = 4, dropout: float = 0.05):
        super().__init__()
        self.d_model = d_model
        self.gate_emb = nn.Embedding(G2_VOCAB_SIZE, d_model, padding_idx=G2_PAD_ID)
        self.pos_emb = nn.Embedding(32, d_model)
        self.tgt_enc = nn.Sequential(
            nn.Linear(64, d_model),
            nn.GELU(),
            nn.Linear(d_model, d_model),
        )
        self.rem_enc = nn.Sequential(
            nn.Linear(64, d_model),
            nn.GELU(),
            nn.Linear(d_model, d_model),
        )
        self.blocks = nn.ModuleList([_GateSelfBlock(d_model, n_heads, dropout=dropout) for _ in range(n_layers)])
        self.norm = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, G2_OUT_VOCAB + 1)  # 16 gates + DONE

    def forward(
        self,
        seq_ids: torch.Tensor,      # (B, T)
        active_mask: torch.Tensor,  # (B, T) bool
        tgt_feat: torch.Tensor,     # (B, 64)
        rem_feat: torch.Tensor,     # (B, 64)
    ) -> torch.Tensor:
        """Returns logits ``(B, G2_OUT_VOCAB + 1)`` for the next gate at the frontier."""
        B, T = seq_ids.shape
        pos = torch.arange(T, device=seq_ids.device).clamp(max=31).unsqueeze(0).expand(B, T)
        cond = (self.tgt_enc(tgt_feat) + self.rem_enc(rem_feat)).unsqueeze(1)
        h = self.gate_emb(seq_ids) + self.pos_emb(pos) + cond
        for blk in self.blocks:
            h = blk(h, active_mask)
        # Pool last active position (the frontier HOLE token)
        lens = active_mask.long().sum(dim=1) - 1
        out_h = self.norm(h[torch.arange(B, device=seq_ids.device), lens])
        return self.head(out_h)


def build_2q_circuit_dataset(
    n_samples: int = 4000,
    max_depth: int = 6,
    seed: int = 42,
    allowed_gates: Sequence[int] | None = None,
) -> list[tuple[tuple[int, ...], np.ndarray]]:
    """Generate distinct non-redundant 2-qubit Clifford+T circuits up to ``max_depth``."""
    rng = random.Random(seed)
    pool = list(allowed_gates) if allowed_gates is not None else list(range(G2_OUT_VOCAB))
    seen: set[tuple[int, ...]] = set()
    data: list[tuple[tuple[int, ...], np.ndarray]] = []
    # Include all depth-1 single gates first
    for g in pool:
        U = GATE2Q_MATS[g]
        key = tuple(int(round(x * 1e3)) for x in unitary_feature_vec(U)[:16])
        if key not in seen:
            seen.add(key)
            data.append(((g,), U))

    attempts = 0
    while len(data) < n_samples and attempts < n_samples * 15:
        attempts += 1
        depth = rng.randint(2, max_depth)
        seq: list[int] = []
        U = np.eye(4, dtype=np.complex128)
        for _ in range(depth):
            g = rng.choice(pool)
            # Avoid immediate self-cancellation g * g^{-1} = I
            if seq and GATE2Q_INV.get(seq[-1], -1) == g:
                continue
            seq.append(g)
            U = GATE2Q_MATS[g] @ U
        if not seq:
            continue
        # Skip identity
        if projective_fidelity_np(U, np.eye(4, dtype=np.complex128)) > 1.0 - 1e-6:
            continue
        key = tuple(int(round(x * 1e3)) for x in unitary_feature_vec(U)[:16])
        if key in seen:
            continue
        seen.add(key)
        data.append((tuple(seq), U))
    return data


def train_quantum_gate_net(
    model: QuantumGateExpansionNet,
    dataset: Sequence[tuple[tuple[int, ...], np.ndarray]],
    *,
    steps: int = 800,
    batch_size: int = 64,
    lr: float = 1.5e-3,
    device: str | torch.device = "auto",
    seed: int = 42,
) -> dict[str, float]:
    """Train ``QuantumGateExpansionNet`` with exact unitary residual conditioning (FP32 ROCm safe)."""
    dev = resolve_device(device)
    model.to(dev)
    model.train()
    rng = random.Random(seed)
    torch.manual_seed(seed)

    # Precompute prefix unitaries & features for fast zero-stall training
    samples: list[tuple[tuple[int, ...], np.ndarray, np.ndarray, int]] = []
    for seq, U_tgt in dataset:
        tgt_f = unitary_feature_vec(U_tgt)
        U_cur = np.eye(4, dtype=np.complex128)
        for k in range(len(seq) + 1):
            # Residual remaining unitary: U_rem = U_tgt @ U_cur^dag
            U_rem = U_tgt @ U_cur.conj().T
            rem_f = unitary_feature_vec(U_rem)
            prefix = seq[:k] + (G2_HOLE_ID,)
            nxt_tok = seq[k] if k < len(seq) else G2_DONE_ID
            samples.append((prefix, tgt_f, rem_f, nxt_tok))
            if k < len(seq):
                U_cur = GATE2Q_MATS[seq[k]] @ U_cur

    N = len(samples)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max(1, steps))
    loss_fn = nn.CrossEntropyLoss()

    first_loss = 0.0
    last_loss = 0.0
    for st in range(steps):
        batch = [samples[rng.randrange(N)] for _ in range(batch_size)]
        max_len = max(len(x[0]) for x in batch)
        seq_t = torch.full((batch_size, max_len), G2_PAD_ID, dtype=torch.long)
        act_t = torch.zeros((batch_size, max_len), dtype=torch.bool)
        tgt_t = torch.empty((batch_size, 64), dtype=torch.float32)
        rem_t = torch.empty((batch_size, 64), dtype=torch.float32)
        y_t = torch.empty(batch_size, dtype=torch.long)
        for bi, (pref, tf, rf, nxt) in enumerate(batch):
            L = len(pref)
            seq_t[bi, :L] = torch.tensor(pref, dtype=torch.long)
            act_t[bi, :L] = True
            tgt_t[bi] = torch.from_numpy(tf)
            rem_t[bi] = torch.from_numpy(rf)
            y_t[bi] = nxt

        logits = model(
            seq_t.to(dev, non_blocking=True),
            act_t.to(dev, non_blocking=True),
            tgt_t.to(dev, non_blocking=True),
            rem_t.to(dev, non_blocking=True),
        )
        loss = loss_fn(logits, y_t.to(dev, non_blocking=True))
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        lv = float(loss.item())
        if st == 0:
            first_loss = lv
        last_loss = lv

    model.eval()
    return {"first_loss": round(first_loss, 4), "final_loss": round(last_loss, 4), "steps": steps, "train_transitions": N}


@dataclass(frozen=True)
class NeuralSynthesisResult:
    solved: bool
    gates: tuple[str, ...]
    depth: int
    nodes_expanded: int
    fidelity: float


@torch.no_grad()
def synthesize_2q_unitary_neural(
    model: QuantumGateExpansionNet,
    target_U: np.ndarray,
    *,
    allowed_gate_names: Sequence[str] | None = None,
    budget: int = 120,
    max_depth: int = 8,
    top_k: int = 5,
    tol: float = 1e-6,
    device: str | torch.device = "auto",
) -> NeuralSynthesisResult:
    """Neural best-first synthesis conditioned on exact unitary residuals ``U_rem = U_tgt @ U_cur^dag``.

    Includes 1-step exact residual shortcut: whenever ``U_rem`` already equals an allowed gate
    (up to global phase), completes the exact circuit immediately!
    """
    dev = resolve_device(device)
    model.to(dev)
    model.eval()

    allowed_ids = (
        [GATE2Q_TO_ID[n] for n in allowed_gate_names]
        if allowed_gate_names is not None
        else list(range(G2_OUT_VOCAB))
    )

    eye4 = np.eye(4, dtype=np.complex128)
    if projective_fidelity_np(target_U, eye4) >= 1.0 - tol:
        return NeuralSynthesisResult(True, (), 0, 0, 1.0)

    tgt_feat_np = unitary_feature_vec(target_U)
    tgt_t_single = torch.from_numpy(tgt_feat_np).unsqueeze(0).to(dev)

    # Heap entries: (priority, neg_logp, depth, seq_ids, U_cur)
    # Use a counter tie-breaker so numpy arrays are never compared
    counter = 0
    heap: list[tuple[float, int, float, tuple[int, ...], np.ndarray]] = [(0.0, counter, 0.0, (), eye4)]
    visited_u: set[tuple[int, ...]] = {tuple(int(round(x * 1e3)) for x in unitary_feature_vec(eye4)[:16])}
    expanded = 0

    while heap and expanded < budget:
        batch_nodes: list[tuple[float, tuple[int, ...], np.ndarray, np.ndarray]] = []
        while heap and len(batch_nodes) < 16 and expanded < budget:
            _, _, nlp, seq, U_cur = heapq.heappop(heap)
            U_rem = target_U @ U_cur.conj().T
            # Exact 1-step residual check against allowed gates
            for gid in allowed_ids:
                if projective_fidelity_np(U_rem, GATE2Q_MATS[gid]) >= 1.0 - tol:
                    final_seq = seq + (gid,)
                    U_fin = eval_2q_circuit(final_seq)
                    return NeuralSynthesisResult(
                        solved=True,
                        gates=tuple(GATE2Q_VOCAB[i] for i in final_seq),
                        depth=len(final_seq),
                        nodes_expanded=expanded + 1,
                        fidelity=projective_fidelity_np(target_U, U_fin),
                    )
            if len(seq) >= max_depth:
                continue
            expanded += 1
            batch_nodes.append((nlp, seq, U_cur, unitary_feature_vec(U_rem)))

        if not batch_nodes:
            break

        B = len(batch_nodes)
        max_len = max(len(x[1]) + 1 for x in batch_nodes)
        seq_t = torch.full((B, max_len), G2_PAD_ID, dtype=torch.long)
        act_t = torch.zeros((B, max_len), dtype=torch.bool)
        rem_t = torch.empty((B, 64), dtype=torch.float32)
        for bi, (_, seq, _, rf) in enumerate(batch_nodes):
            pref = seq + (G2_HOLE_ID,)
            L = len(pref)
            seq_t[bi, :L] = torch.tensor(pref, dtype=torch.long)
            act_t[bi, :L] = True
            rem_t[bi] = torch.from_numpy(rf)

        logits = model(
            seq_t.to(dev),
            act_t.to(dev),
            tgt_t_single.expand(B, -1),
            rem_t.to(dev),
        )

        for bi, (nlp, seq, U_cur, _) in enumerate(batch_nodes):
            row = logits[bi]
            vals = torch.tensor([float(row[gid].item()) for gid in allowed_ids], dtype=torch.float32)
            logp = torch.log_softmax(vals, dim=-1)
            ranked = sorted(
                [(allowed_ids[j], float(logp[j].item())) for j in range(len(allowed_ids))],
                key=lambda x: x[1],
                reverse=True,
            )
            for gid, lp in ranked[:top_k]:
                if seq and GATE2Q_INV.get(seq[-1], -1) == gid:
                    continue
                U_nxt = GATE2Q_MATS[gid] @ U_cur
                fid = projective_fidelity_np(target_U, U_nxt)
                nxt_seq = seq + (gid,)
                if fid >= 1.0 - tol:
                    return NeuralSynthesisResult(
                        solved=True,
                        gates=tuple(GATE2Q_VOCAB[i] for i in nxt_seq),
                        depth=len(nxt_seq),
                        nodes_expanded=expanded,
                        fidelity=fid,
                    )
                ukey = tuple(int(round(x * 1e3)) for x in unitary_feature_vec(U_nxt)[:16])
                if ukey in visited_u:
                    continue
                visited_u.add(ukey)
                counter += 1
                new_nlp = nlp - lp
                prio = new_nlp / float(len(nxt_seq))
                heapq.heappush(heap, (prio, counter, new_nlp, nxt_seq, U_nxt))

    return NeuralSynthesisResult(False, (), 0, expanded, 0.0)


# ==============================================================================
# 5. Classic 2-Qubit Benchmark Unitaries (for Neural Gate Proposer Eval)
# ==============================================================================


def classic_2q_benchmarks() -> dict[str, tuple[np.ndarray, tuple[str, ...] | None]]:
    """Standard 2-qubit algorithmic targets + optional restricted gate sets."""
    H0 = GATE2Q_MATS[GATE2Q_TO_ID["H0"]]
    H1 = GATE2Q_MATS[GATE2Q_TO_ID["H1"]]
    X0 = GATE2Q_MATS[GATE2Q_TO_ID["X0"]]
    X1 = GATE2Q_MATS[GATE2Q_TO_ID["X1"]]
    CZ = GATE2Q_MATS[GATE2Q_TO_ID["CZ"]]
    CN01 = GATE2Q_MATS[GATE2Q_TO_ID["CNOT01"]]
    CN10 = GATE2Q_MATS[GATE2Q_TO_ID["CNOT10"]]
    SWAP = GATE2Q_MATS[GATE2Q_TO_ID["SWAP"]]
    T0 = GATE2Q_MATS[GATE2Q_TO_ID["T0"]]
    S0 = GATE2Q_MATS[GATE2Q_TO_ID["S0"]]

    # 2-qubit Grover diffusion operator: (H x H)(X x X) CZ (X x X)(H x H)
    grover_diff = H0 @ H1 @ X0 @ X1 @ CZ @ X0 @ X1 @ H0 @ H1
    # Bell preparation unitary: CNOT01 @ H0
    bell_U = CN01 @ H0
    # Controlled-Phase with T: (T0 @ CNOT01)
    t_entangle = CNOT_T = CN01 @ T0 @ H1

    return {
        "bell_prep": (bell_U, None),
        "swap_from_cnots": (SWAP, ("CNOT01", "CNOT10")),
        "cz_from_h_cnot": (CZ, ("H0", "H1", "CNOT01", "CNOT10")),
        "cnot10_from_h_cnot01": (CN10, ("H0", "H1", "CNOT01")),
        "grover_2q_diffusion": (grover_diff, ("H0", "H1", "X0", "X1", "CZ")),
        "s_entangled_bell": (S0 @ CN01 @ H0, None),
        "t_entangled_circuit": (t_entangle, None),
    }
