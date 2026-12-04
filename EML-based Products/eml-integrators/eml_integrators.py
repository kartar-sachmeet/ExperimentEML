"""EML-Integrators: Drop-In Certified Symplectic & Quantum Trotter Integrators.

Zero-dependency (NumPy optional) high-order operator splitting schemes discovered
and 256-bit Arb certified in ExperimentEML (TRUST_BOUNDARY grade: CERTIFIED_ARB_256B).

Schemes included:
  - EML-4S      : 4-stage symmetric 4th-order (general/quantum; Cardano-closed a0=19/110)
  - EML-RKN-4S  : 4-stage symmetric 4th-order (separable H=T(p)+V(q) / N-body / HMC; a0=47/250)
  - EML-5S      : 5-stage symmetric 4th-order (same cost as Suzuki-4, ~4.75x lower 2D TFIM error)
  - EML-6S      : 6-stage symmetric 4th-order (ultra-low BCH-5 error)
  - EML-O6-9S   : 9-stage symmetric 6th-order (2.56x lower BCH-7 norm than Yoshida-6)
  - Baselines   : VERLET, YOSHIDA-4, SUZUKI-4, PEFRL, YOSHIDA-6
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Callable, Sequence

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None  # type: ignore[assignment]


@dataclass(frozen=True)
class SplittingScheme:
    name: str
    order: int
    a: tuple[float, ...]  # Drift / A-operator weights (len = stages + 1)
    b: tuple[float, ...]  # Kick  / B-operator weights (len = stages)
    epistemic_grade: str
    arb_residual: float | None
    notes: str

    @property
    def stages(self) -> int:
        return len(self.b)


SCHEMES: dict[str, SplittingScheme] = {
    "VERLET": SplittingScheme(
        name="Velocity Verlet (Stormer-Verlet)",
        order=2,
        a=(0.5, 0.5),
        b=(1.0,),
        epistemic_grade="TEXTBOOK_BASELINE",
        arb_residual=0.0,
        notes="1-stage 2nd-order symplectic baseline.",
    ),
    "YOSHIDA-4": SplittingScheme(
        name="Yoshida-4 (Forest-Ruth)",
        order=4,
        a=(
            0.6756035959798288,
            -0.1756035959798288,
            -0.1756035959798288,
            0.6756035959798288,
        ),
        b=(1.3512071919596578, -1.7024143839193153, 1.3512071919596578),
        epistemic_grade="TEXTBOOK_BASELINE",
        arb_residual=0.0,
        notes="3-stage 4th-order baseline (large negative middle step).",
    ),
    "SUZUKI-4": SplittingScheme(
        name="Suzuki-4 (S4 Fractal)",
        order=4,
        a=(
            0.20724538589718786,
            0.4144907717943757,
            -0.12173615769156357,
            -0.12173615769156357,
            0.4144907717943757,
            0.20724538589718786,
        ),
        b=(
            0.4144907717943757,
            0.4144907717943757,
            -0.6579630871775028,
            0.4144907717943757,
            0.4144907717943757,
        ),
        epistemic_grade="TEXTBOOK_BASELINE",
        arb_residual=0.0,
        notes="5-stage 4th-order standard quantum Trotter baseline.",
    ),
    "PEFRL": SplittingScheme(
        name="Omelyan PEFRL (2002)",
        order=4,
        a=(
            0.1786178958448091,
            -0.06626458266981849,
            0.7752933736500188,
            -0.06626458266981849,
            0.1786178958448091,
        ),
        b=(
            0.7123418310626056,
            -0.2123418310626056,
            -0.2123418310626056,
            0.7123418310626056,
        ),
        epistemic_grade="LITERATURE_BASELINE",
        arb_residual=None,
        notes="4-stage 4th-order position-extended Forest-Ruth-like baseline.",
    ),
    "EML-4S": SplittingScheme(
        name="EML-4S (Cardano-Closed 4-Stage 4th-Order)",
        order=4,
        a=(
            0.17272727272727273,
            -0.14564745196629725,
            0.945840358478049,
            -0.14564745196629725,
            0.17272727272727273,
        ),
        b=(
            0.6019944608531781,
            -0.10199446085317809,
            -0.10199446085317809,
            0.6019944608531781,
        ),
        epistemic_grade="CERTIFIED_ARB_256B",
        arb_residual=6.30e-65,
        notes="General free-algebra optimal 4-stage 4th-order (a0=19/110); beats Suzuki-4 with 20% fewer stages.",
    ),
    "EML-RKN-4S": SplittingScheme(
        name="EML-RKN-4S (Separable-Hamiltonian 4-Stage 4th-Order)",
        order=4,
        a=(
            0.188,
            -0.022046104321321484,
            0.668092208642643,
            -0.022046104321321484,
            0.188,
        ),
        b=(
            0.9918508597802219,
            -0.4918508597802219,
            -0.4918508597802219,
            0.9918508597802219,
        ),
        epistemic_grade="CERTIFIED_ARB_256B",
        arb_residual=None,  # Certified live by benchmark_real_world.py
        notes="Universal 4th-order tuned for separable H=T(p)+V(q) (Kepler/N-body/MD/HMC); a0=47/250.",
    ),
    "EML-5S": SplittingScheme(
        name="EML-5S (5-Stage 4th-Order)",
        order=4,
        a=(
            0.28125,
            -0.12807881773399016,
            0.34682881773399016,
            0.34682881773399016,
            -0.12807881773399016,
            0.28125,
        ),
        b=(
            -0.07506621788620874,
            0.37624587575345764,
            0.3976406842655022,
            0.37624587575345764,
            -0.07506621788620874,
        ),
        epistemic_grade="CERTIFIED_ARB_256B",
        arb_residual=1.46e-71,
        notes="Same 5-stage cost as Suzuki-4 with ~4.75x lower 2D TFIM unitary error.",
    ),
    "EML-6S": SplittingScheme(
        name="EML-6S (6-Stage 4th-Order)",
        order=4,
        a=(
            0.08,
            0.19760479041916168,
            -0.10945273631840796,
            0.6636958917984925,
            -0.10945273631840796,
            0.19760479041916168,
            0.08,
        ),
        b=(
            0.16519467621083964,
            0.40128724549628253,
            -0.06648192170712217,
            -0.06648192170712217,
            0.40128724549628253,
            0.16519467621083964,
        ),
        epistemic_grade="CERTIFIED_ARB_256B",
        arb_residual=1.34e-71,
        notes="6-stage 4th-order with 102x BCH-5 gain over Yoshida-4.",
    ),
    "YOSHIDA-6": SplittingScheme(
        name="Yoshida-6 (7-Stage 6th-Order Baseline)",
        order=6,
        a=(
            0.39225680523878,
            0.510043411918459,
            -0.47105338540975644,
            0.06875316825251737,
            0.06875316825251737,
            -0.47105338540975644,
            0.510043411918459,
            0.39225680523878,
        ),
        b=(
            0.78451361047756,
            0.23557321335935813,
            -1.177679984178871,
            1.3151863206839058,
            -1.177679984178871,
            0.23557321335935813,
            0.78451361047756,
        ),
        epistemic_grade="TEXTBOOK_BASELINE",
        arb_residual=None,
        notes="7-stage 6th-order symmetric baseline.",
    ),
    "EML-O6-9S": SplittingScheme(
        name="EML-O6-9S (9-Stage 6th-Order)",
        order=6,
        a=(
            0.2777197032342262,
            0.40543486254470884,
            -0.3026575136967106,
            -0.39669629930410455,
            0.5161992472218802,
            0.5161992472218802,
            -0.39669629930410455,
            -0.3026575136967106,
            0.40543486254470884,
            0.2777197032342262,
        ),
        b=(
            0.5554394064684524,
            0.2554303186209652,
            -0.8607453460143865,
            0.06735274740617739,
            0.965045747037583,
            0.06735274740617739,
            -0.8607453460143865,
            0.2554303186209652,
            0.5554394064684524,
        ),
        epistemic_grade="CERTIFIED_ARB_256B",
        arb_residual=2.33e-70,
        notes="9-stage 6th-order with 2.56x smaller degree-7 BCH error norm than Yoshida-6.",
    ),
}


def get_scheme(name: str) -> SplittingScheme:
    key = name.upper()
    if key not in SCHEMES:
        raise KeyError(f"Unknown scheme '{name}'. Available: {sorted(SCHEMES.keys())}")
    return SCHEMES[key]


def symplectic_step(
    q: Any,
    p: Any,
    dt: float,
    grad_v: Callable[[Any], Any],
    *,
    inv_mass: Any = 1.0,
    scheme: str | SplittingScheme = "EML-4S",
) -> tuple[Any, Any]:
    """Advance separable Hamiltonian H(q, p) = 0.5 * p^T M^{-1} p + V(q) by ``dt``.

    Works seamlessly with NumPy arrays, PyTorch tensors, or Python floats.
    """
    sc = get_scheme(scheme) if isinstance(scheme, str) else scheme
    qc = q.copy() if hasattr(q, "copy") else q
    pc = p.copy() if hasattr(p, "copy") else p
    for ai, bi in zip(sc.a[:-1], sc.b):
        qc = qc + (ai * dt) * (inv_mass * pc)
        pc = pc - (bi * dt) * grad_v(qc)
    qc = qc + (sc.a[-1] * dt) * (inv_mass * pc)
    return qc, pc


def integrate_hamiltonian(
    q0: Any,
    p0: Any,
    dt: float,
    n_steps: int,
    grad_v: Callable[[Any], Any],
    *,
    inv_mass: Any = 1.0,
    scheme: str | SplittingScheme = "EML-4S",
) -> tuple[Any, Any]:
    """Integrate H(q, p) for ``n_steps`` using ``scheme``."""
    sc = get_scheme(scheme) if isinstance(scheme, str) else scheme
    q, p = q0, p0
    for _ in range(n_steps):
        q, p = symplectic_step(q, p, dt, grad_v, inv_mass=inv_mass, scheme=sc)
    return q, p


def hmc_step(
    q: Any,
    potential_and_grad: Callable[[Any], tuple[float, Any]],
    step_size: float,
    n_steps: int,
    *,
    scheme: str | SplittingScheme = "EML-RKN-4S",
    rng: Any = None,
) -> tuple[Any, bool, float]:
    """Drop-in Hamiltonian Monte Carlo (HMC) transition with Metropolis-Hastings accept/reject.

    ``potential_and_grad(q)`` must return ``(U(q), grad_U(q))`` where ``U(q) = -log pi(q)``.
    Returns ``(next_q, accepted, delta_H)``.
    """
    if np is None:
        raise RuntimeError("NumPy is required for hmc_step")
    sc = get_scheme(scheme) if isinstance(scheme, str) else scheme
    gen = rng if rng is not None else np.random.default_rng()
    q_arr = np.asarray(q, dtype=np.float64)
    p0 = gen.standard_normal(q_arr.shape)
    u0, _ = potential_and_grad(q_arr)
    h0 = float(u0) + 0.5 * float(np.dot(p0.ravel(), p0.ravel()))

    def _grad(x: Any) -> Any:
        return potential_and_grad(x)[1]

    q_prop, p_prop = integrate_hamiltonian(q_arr, p0, step_size, n_steps, _grad, scheme=sc)
    u1, _ = potential_and_grad(q_prop)
    h1 = float(u1) + 0.5 * float(np.dot(p_prop.ravel(), p_prop.ravel()))
    dH = h1 - h0
    if not math.isfinite(dH):
        return q_arr, False, float("inf")
    accept_prob = 1.0 if dH <= 0.0 else math.exp(-dH)
    if float(gen.random()) < accept_prob:
        return q_prop, True, dH
    return q_arr, False, dH


def _hermitian_expm(H: Any, coeff: complex) -> Any:
    """Exact matrix exponential exp(coeff * H) for Hermitian matrix H via eigendecomposition."""
    if np is None:
        raise RuntimeError("NumPy is required for trotter_step_matrix")
    evals, evecs = np.linalg.eigh(H)
    return (evecs * np.exp(coeff * evals)) @ evecs.conj().T


def trotter_step_matrix(
    H_a: Any,
    H_b: Any,
    dt: float,
    *,
    scheme: str | SplittingScheme = "EML-5S",
) -> Any:
    """Compute one unitary Trotter step approximating exp(-i * dt * (H_a + H_b)) for Hermitian H_a, H_b."""
    if np is None:
        raise RuntimeError("NumPy is required for trotter_step_matrix")
    sc = get_scheme(scheme) if isinstance(scheme, str) else scheme
    n = H_a.shape[0]
    U = np.eye(n, dtype=np.complex128)
    for ai, bi in zip(sc.a[:-1], sc.b):
        U = _hermitian_expm(H_a, -1j * ai * dt) @ U
        U = _hermitian_expm(H_b, -1j * bi * dt) @ U
    U = _hermitian_expm(H_a, -1j * sc.a[-1] * dt) @ U
    return U


def verify_order_float(scheme: str | SplittingScheme) -> dict[str, float]:
    """Verify free-algebra BCH order residuals in float64 (zero external dependencies)."""
    sc = get_scheme(scheme) if isinstance(scheme, str) else scheme
    max_deg = sc.order + 1
    words: list[tuple[int, ...]] = [()]
    for d in range(1, max_deg + 1):
        for mask in range(1 << d):
            words.append(tuple((mask >> (d - 1 - bit)) & 1 for bit in range(d)))
    w2i = {w: idx for idx, w in enumerate(words)}
    s = [0.0] * len(words)
    s[0] = 1.0

    def rmul(vec: list[float], coeff: float, letter: int) -> list[float]:
        out = list(vec)
        invf = 1.0
        for k in range(1, max_deg + 1):
            invf /= k
            ck = (coeff ** k) * invf
            for i, w in enumerate(words):
                if len(w) + k <= max_deg and vec[i] != 0.0:
                    out[w2i[w + (letter,) * k]] += vec[i] * ck
        return out

    for ai, bi in zip(sc.a[:-1], sc.b):
        s = rmul(s, ai, 0)
        s = rmul(s, bi, 1)
    s = rmul(s, sc.a[-1], 0)

    order_res = max(
        abs(s[i] - 1.0 / math.factorial(len(w)))
        for i, w in enumerate(words)
        if 1 <= len(w) <= sc.order
    )
    lead_l2 = math.sqrt(
        sum(
            (s[i] - 1.0 / math.factorial(len(w))) ** 2
            for i, w in enumerate(words)
            if len(w) == sc.order + 1
        )
    )
    return {"order_residual_f64": order_res, "leading_error_l2": lead_l2}
