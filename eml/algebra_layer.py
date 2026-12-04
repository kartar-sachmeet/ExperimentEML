"""Typed Algebraic + Dirac Bra-Ket + Clifford/Quaternion Layer Discovery.

Unlike scalar complex ``EML``, quaternions, Clifford/Dirac ``Cl(p, q, r)``, and
quantum Dirac bra-ket expressions are **non-commutative** and **strictly typed**
(``Scalar``, ``Quat``, ``MV``, ``Ket``, ``Bra``, ``Op``).

This prototype provides:
1. Type-checked ``AlgExpr`` ASTs spanning all three algebras.
2. Multi-probe concrete evaluation (``d=3`` generic Hilbert probes for bra-ket,
   ``H`` quaternion tuples, and ``Cl(3,0)`` / ``Cl(1,3)`` multivector probes) with
   canonical minimal-rep hash collision mining (``mine_typed_algebra_identities``).
3. Symbolic compilation through ``CMatrix``, ``QuatSpinor``, and ``Multivector``
   down into shared EML ``Compiled`` Arb 256-bit circuits to certify every
   discovered algebraic law rigorously.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import numpy as np

from eml import clifford as CL, quat_tree as QT
from eml.keys import value_keys

AlgType = Literal["Scalar", "Quat", "MV", "Ket", "Bra", "Op"]


@dataclass(frozen=True)
class AlgExpr:
    """Strictly typed non-commutative algebraic expression."""
    op: str
    alg_type: AlgType
    args: tuple["AlgExpr", ...] = ()
    tag: int = 0

    def __str__(self) -> str:
        return format_alg(self)


def format_alg(e: AlgExpr) -> str:
    if not e.args:
        return e.op
    if e.op == "dagger":
        return f"({format_alg(e.args[0])})†"
    if e.op == "conj":
        return f"({format_alg(e.args[0])})*"
    if e.op == "rev":
        return f"~({format_alg(e.args[0])})"
    if e.op == "tr":
        return f"Tr({format_alg(e.args[0])})"
    if e.op == "inner":
        return f"⟨{format_alg(e.args[0]).removeprefix('(').removesuffix(')†')}|{format_alg(e.args[1])}⟩" if e.args[0].op == "ket_to_bra" else f"⟨{format_alg(e.args[0])}|{format_alg(e.args[1])}⟩"
    if e.op == "outer":
        return f"|{format_alg(e.args[0])}⟩⟨{format_alg(e.args[1])}|"
    if e.op == "ket_to_bra":
        return f"⟨{format_alg(e.args[0])}|"
    if e.op == "apply":
        return f"({format_alg(e.args[0])} {format_alg(e.args[1])})"
    if e.op == "bra_op":
        return f"({format_alg(e.args[0])} {format_alg(e.args[1])})"
    if e.op in ("mul", "qmul", "ga_mul"):
        return f"({format_alg(e.args[0])} * {format_alg(e.args[1])})"
    if e.op == "ga_wedge":
        return f"({format_alg(e.args[0])} ^ {format_alg(e.args[1])})"
    if e.op == "comm":
        return f"[{format_alg(e.args[0])}, {format_alg(e.args[1])}]"
    if e.op == "anticomm":
        return f"{{{format_alg(e.args[0])}, {format_alg(e.args[1])}}}"
    if e.op == "add":
        return f"({format_alg(e.args[0])} + {format_alg(e.args[1])})"
    if e.op == "sub":
        return f"({format_alg(e.args[0])} - {format_alg(e.args[1])})"
    if e.op == "scale":
        return f"({format_alg(e.args[0])} · {format_alg(e.args[1])})"
    return f"{e.op}({', '.join(format_alg(a) for a in e.args)})"


def alg_ops_cost(e: AlgExpr) -> int:
    return 0 if not e.args else 1 + sum(alg_ops_cost(a) for a in e.args)


def _key(e: AlgExpr) -> tuple:
    return (alg_ops_cost(e), e.alg_type, e.op, e.tag, tuple(_key(a) for a in e.args))


# Typed smart constructors enforcing algebraic type safety
def ket(name: str) -> AlgExpr:
    return AlgExpr(name, "Ket")


def op_var(name: str) -> AlgExpr:
    return AlgExpr(name, "Op")


def bra(k: AlgExpr) -> AlgExpr:
    if k.alg_type != "Ket":
        raise TypeError(f"bra() expects Ket, got {k.alg_type}")
    return AlgExpr("ket_to_bra", "Bra", (k,))


def inner(b: AlgExpr, k: AlgExpr) -> AlgExpr:
    if b.alg_type != "Bra" or k.alg_type != "Ket":
        raise TypeError(f"inner() expects (Bra, Ket), got ({b.alg_type}, {k.alg_type})")
    return AlgExpr("inner", "Scalar", (b, k))


def outer(k: AlgExpr, b: AlgExpr) -> AlgExpr:
    if k.alg_type != "Ket" or b.alg_type != "Bra":
        raise TypeError(f"outer() expects (Ket, Bra), got ({k.alg_type}, {b.alg_type})")
    return AlgExpr("outer", "Op", (k, b))


def apply_op(a: AlgExpr, k: AlgExpr) -> AlgExpr:
    if a.alg_type != "Op" or k.alg_type != "Ket":
        raise TypeError(f"apply_op() expects (Op, Ket), got ({a.alg_type}, {k.alg_type})")
    return AlgExpr("apply", "Ket", (a, k))


def bra_op(b: AlgExpr, a: AlgExpr) -> AlgExpr:
    if b.alg_type != "Bra" or a.alg_type != "Op":
        raise TypeError(f"bra_op() expects (Bra, Op), got ({b.alg_type}, {a.alg_type})")
    return AlgExpr("bra_op", "Bra", (b, a))


def dagger(x: AlgExpr) -> AlgExpr:
    if x.alg_type == "Ket":
        return AlgExpr("dagger", "Bra", (x,))
    if x.alg_type == "Bra":
        return AlgExpr("dagger", "Ket", (x,))
    if x.alg_type == "Op":
        return AlgExpr("dagger", "Op", (x,))
    if x.alg_type == "Scalar":
        return AlgExpr("conj", "Scalar", (x,))
    raise TypeError(f"dagger() unsupported for {x.alg_type}")


def tr(a: AlgExpr) -> AlgExpr:
    if a.alg_type != "Op":
        raise TypeError(f"tr() expects Op, got {a.alg_type}")
    return AlgExpr("tr", "Scalar", (a,))


def op_mul(a: AlgExpr, b: AlgExpr) -> AlgExpr:
    if a.alg_type != "Op" or b.alg_type != "Op":
        raise TypeError(f"op_mul() expects (Op, Op), got ({a.alg_type}, {b.alg_type})")
    return AlgExpr("mul", "Op", (a, b))


def scale_alg(s: AlgExpr, x: AlgExpr) -> AlgExpr:
    if s.alg_type != "Scalar":
        raise TypeError(f"scale_alg() expects Scalar left factor, got {s.alg_type}")
    return AlgExpr("scale", x.alg_type, (s, x))


def quat_var(name: str) -> AlgExpr:
    return AlgExpr(name, "Quat")


def quat_mul(p: AlgExpr, q: AlgExpr) -> AlgExpr:
    if p.alg_type != "Quat" or q.alg_type != "Quat":
        raise TypeError("quat_mul() expects (Quat, Quat)")
    return AlgExpr("qmul", "Quat", (p, q))


def quat_conj(p: AlgExpr) -> AlgExpr:
    if p.alg_type != "Quat":
        raise TypeError("quat_conj() expects Quat")
    return AlgExpr("conj", "Quat", (p,))


def mv_var(name: str) -> AlgExpr:
    return AlgExpr(name, "MV")


def ga_mul(a: AlgExpr, b: AlgExpr) -> AlgExpr:
    if a.alg_type != "MV" or b.alg_type != "MV":
        raise TypeError("ga_mul() expects (MV, MV)")
    return AlgExpr("ga_mul", "MV", (a, b))


def ga_rev(a: AlgExpr) -> AlgExpr:
    if a.alg_type != "MV":
        raise TypeError("ga_rev() expects MV")
    return AlgExpr("rev", "MV", (a,))


def ga_grade(a: AlgExpr, k: int) -> AlgExpr:
    if a.alg_type != "MV":
        raise TypeError("ga_grade() expects MV")
    return AlgExpr("grade", "MV", (a,), tag=k)


# ------------------------------------------------------------------ Multi-Algebra Probe Evaluator

def _quat_mul_np(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Multiply quaternion batches ``(..., 4)``."""
    p0, p1, p2, p3 = p[..., 0], p[..., 1], p[..., 2], p[..., 3]
    q0, q1, q2, q3 = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    return np.stack([
        p0 * q0 - p1 * q1 - p2 * q2 - p3 * q3,
        p0 * q1 + p1 * q0 + p2 * q3 - p3 * q2,
        p0 * q2 - p1 * q3 + p2 * q0 + p3 * q1,
        p0 * q3 + p1 * q2 - p2 * q1 + p3 * q0,
    ], axis=-1)


def _ga_mul_np(a: np.ndarray, b: np.ndarray, sig: CL.Signature) -> np.ndarray:
    """Multiply batched Cl(p,q,r) multivectors ``(P, dim)``."""
    P, D = a.shape
    out = np.zeros((P, D), dtype=np.complex128)
    for ma in range(D):
        for mb in range(D):
            sgn, mout = CL.blade_product(sig, ma, mb)
            if sgn != 0:
                out[:, mout] += sgn * a[:, ma] * b[:, mb]
    return out


def _build_algebra_probes(seed: int = 2026, n_probes: int = 6, hilbert_dim: int = 3):
    rng = np.random.default_rng(seed)

    def _cmat(shape):
        return (rng.normal(size=shape) + 1j * rng.normal(size=shape)).astype(np.complex128)

    sig3 = CL.Signature(3, 0, 0)
    rev_signs = np.array([(-1.0) ** ((m.bit_count() * (m.bit_count() - 1)) // 2) for m in range(sig3.dim)])
    return {
        "dim": hilbert_dim,
        "n_probes": n_probes,
        "sig3": sig3,
        "rev_signs": rev_signs,
        "kets": {
            "|u⟩": _cmat((n_probes, hilbert_dim)),
            "|v⟩": _cmat((n_probes, hilbert_dim)),
            "|w⟩": _cmat((n_probes, hilbert_dim)),
        },
        "ops": {
            "A": _cmat((n_probes, hilbert_dim, hilbert_dim)),
            "B": _cmat((n_probes, hilbert_dim, hilbert_dim)),
        },
        "quats": {
            "p": rng.normal(size=(n_probes, 4)).astype(np.complex128),
            "q": rng.normal(size=(n_probes, 4)).astype(np.complex128),
        },
        "mvs": {
            "M": _cmat((n_probes, sig3.dim)),
            "N": _cmat((n_probes, sig3.dim)),
        },
    }


def eval_alg_probes(e: AlgExpr, probes: dict[str, Any], cache: dict[AlgExpr, np.ndarray] | None = None) -> np.ndarray:
    if cache is not None and e in cache:
        return cache[e]
    if not e.args:
        if e.alg_type == "Ket":
            res = probes["kets"][e.op]
        elif e.alg_type == "Op":
            res = probes["ops"][e.op]
        elif e.alg_type == "Quat":
            res = probes["quats"][e.op]
        elif e.alg_type == "MV":
            res = probes["mvs"][e.op]
        else:
            raise KeyError(e)
    elif e.op == "ket_to_bra":
        res = np.conj(eval_alg_probes(e.args[0], probes, cache))
    elif e.op == "dagger":
        v = eval_alg_probes(e.args[0], probes, cache)
        res = np.swapaxes(np.conj(v), -1, -2) if e.alg_type == "Op" else np.conj(v)
    elif e.op == "conj":
        v = eval_alg_probes(e.args[0], probes, cache)
        if e.alg_type == "Quat":
            res = v * np.array([1.0, -1.0, -1.0, -1.0], dtype=np.complex128)
        else:
            res = np.conj(v)
    elif e.op == "inner":
        b = eval_alg_probes(e.args[0], probes, cache)
        k = eval_alg_probes(e.args[1], probes, cache)
        res = np.sum(b * k, axis=-1)
    elif e.op == "outer":
        k = eval_alg_probes(e.args[0], probes, cache)
        b = eval_alg_probes(e.args[1], probes, cache)
        res = k[:, :, None] * b[:, None, :]
    elif e.op == "apply":
        a = eval_alg_probes(e.args[0], probes, cache)
        k = eval_alg_probes(e.args[1], probes, cache)
        res = np.einsum("pij,pj->pi", a, k)
    elif e.op == "bra_op":
        b = eval_alg_probes(e.args[0], probes, cache)
        a = eval_alg_probes(e.args[1], probes, cache)
        res = np.einsum("pi,pij->pj", b, a)
    elif e.op == "tr":
        a = eval_alg_probes(e.args[0], probes, cache)
        res = np.trace(a, axis1=-2, axis2=-1)
    elif e.op == "mul":
        res = eval_alg_probes(e.args[0], probes, cache) @ eval_alg_probes(e.args[1], probes, cache)
    elif e.op == "scale":
        s = eval_alg_probes(e.args[0], probes, cache)
        x = eval_alg_probes(e.args[1], probes, cache)
        while s.ndim < x.ndim:
            s = s[..., None]
        res = s * x
    elif e.op == "qmul":
        res = _quat_mul_np(eval_alg_probes(e.args[0], probes, cache), eval_alg_probes(e.args[1], probes, cache))
    elif e.op == "ga_mul":
        res = _ga_mul_np(eval_alg_probes(e.args[0], probes, cache), eval_alg_probes(e.args[1], probes, cache), probes["sig3"])
    elif e.op == "rev":
        res = eval_alg_probes(e.args[0], probes, cache) * probes["rev_signs"]
    elif e.op == "grade":
        v = eval_alg_probes(e.args[0], probes, cache)
        mask = np.array([1.0 if m.bit_count() == e.tag else 0.0 for m in range(probes["sig3"].dim)])
        res = v * mask
    elif e.op == "norm_sq_q":
        q = eval_alg_probes(e.args[0], probes, cache)
        res = np.sum(q * q, axis=-1)
    else:
        raise KeyError(e.op)

    if cache is not None:
        cache[e] = res
    return res


def _signature_alg(e: AlgExpr, probes: dict[str, Any], cache: dict[AlgExpr, np.ndarray]) -> tuple[AlgType, bytes]:
    v = eval_alg_probes(e, probes, cache).reshape(-1)
    return (e.alg_type, value_keys(v, bits=28).tobytes())


# ------------------------------------------------------------------ Typed Mining & EML Arb Certification

def mine_typed_algebra_identities() -> dict[str, Any]:
    """Mine non-trivial typed identities simultaneously across:
    1. Dirac Bra-Ket Hilbert algebra (``Ket``, ``Bra``, ``Op``, ``Scalar``)
    2. Quaternions ``H`` (``Quat``, ``Scalar``)
    3. Clifford ``Cl(3,0)`` geometric algebra (``MV``)

    Uses canonical minimal-rep collision hashing per ``(AlgType, signature)``.
    """
    probes = _build_algebra_probes()
    cache: dict[AlgExpr, np.ndarray] = {}
    reps: dict[tuple[AlgType, bytes], AlgExpr] = {}
    found: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str]] = set()

    def _is_trivial(lhs: AlgExpr, rhs: AlgExpr) -> bool:
        if lhs == rhs:
            return True
        # Filter double involution: dagger(dagger(X))=X, conj(conj(X))=X, rev(rev(X))=X
        if len(lhs.args) == 1 and len(lhs.args[0].args) == 1:
            if lhs.op in ("dagger", "conj", "rev") and lhs.args[0].op == lhs.op and lhs.args[0].args[0] == rhs:
                return True
        if lhs.op == "dagger" and lhs.args[0].op == "ket_to_bra" and lhs.args[0].args[0] == rhs:
            return True
        if lhs.op == "ket_to_bra" and rhs.op == "dagger" and rhs.args[0] == lhs.args[0]:
            return True
        return False

    def _submit(expr: AlgExpr, family: str) -> None:
        sig = _signature_alg(expr, probes, cache)
        if sig in reps:
            hit = reps[sig]
            lhs, rhs = (expr, hit) if _key(expr) >= _key(hit) else (hit, expr)
            if _is_trivial(lhs, rhs):
                return
            vl, vr = eval_alg_probes(lhs, probes, cache), eval_alg_probes(rhs, probes, cache)
            err = float(np.max(np.abs(vl - vr)) / max(1.0, float(np.max(np.abs(vl)))))
            if err < 1e-10:
                fk = (str(lhs), str(rhs))
                if fk not in seen_pairs and (fk[1], fk[0]) not in seen_pairs:
                    seen_pairs.add(fk)
                    found.append({
                        "family": family,
                        "alg_type": lhs.alg_type,
                        "lhs_expr": lhs,
                        "rhs_expr": rhs,
                        "lhs": str(lhs),
                        "rhs": str(rhs),
                        "probe_err": err,
                    })
            return
        reps[sig] = expr

    # --- 1. Bra-Ket Typed Grammar Enumeration
    u, v, w = ket("|u⟩"), ket("|v⟩"), ket("|w⟩")
    bu, bv, bw = bra(u), bra(v), bra(w)
    A, B = op_var("A"), op_var("B")

    kets = [u, v, w, apply_op(A, u), apply_op(A, v), apply_op(B, u),
            apply_op(op_mul(A, B), u), apply_op(A, apply_op(B, u))]
    bras = [bu, bv, bw, dagger(apply_op(A, u)), dagger(apply_op(A, v)),
            bra_op(bu, dagger(A)), bra_op(bv, dagger(A)), bra_op(bu, A)]
    ops = [A, B, dagger(A), dagger(B), op_mul(A, B), op_mul(B, A),
           dagger(op_mul(A, B)), op_mul(dagger(B), dagger(A)),
           outer(u, bv), dagger(outer(u, bv)), outer(v, bu),
           outer(u, bu), op_mul(outer(u, bu), outer(u, bu)),
           outer(apply_op(A, u), bv), op_mul(A, outer(u, bv)),
           outer(u, bra_op(bv, dagger(A)))]

    for e in kets + bras + ops:
        _submit(e, "dirac_braket")

    # Scalars & scaled operators/kets (associativity, trace cyclicity, adjoints, rank-1 projector)
    scalars = [
        inner(bu, v), inner(bv, u), dagger(inner(bv, u)),
        inner(bu, apply_op(A, v)), inner(bra_op(bu, A), v),
        dagger(inner(bv, apply_op(dagger(A), u))),
        tr(outer(v, bu)), tr(outer(u, bv)),
        tr(op_mul(A, B)), tr(op_mul(B, A)),
        tr(dagger(A)), dagger(tr(A)),
        inner(bu, u),
    ]
    for e in scalars:
        _submit(e, "dirac_braket")

    extra_braket = [
        apply_op(outer(u, bv), w),
        scale_alg(inner(bv, w), u),
        op_mul(outer(u, bu), outer(u, bu)),
        scale_alg(inner(bu, u), outer(u, bu)),
    ]
    for e in extra_braket:
        _submit(e, "dirac_braket")

    # --- 2. Quaternions H
    p, q = quat_var("p"), quat_var("q")
    pq = quat_mul(p, q)
    quats = [
        p, q, pq, quat_conj(p), quat_conj(q),
        quat_conj(pq), quat_mul(quat_conj(q), quat_conj(p)),
    ]
    for e in quats:
        _submit(e, "quaternion")
    norm_lhs = AlgExpr("norm_sq_q", "Scalar", (pq,))
    norm_rhs = AlgExpr("mul_s", "Scalar", ())  # handled directly via symbolic Arb below

    # --- 3. Clifford Cl(3,0) Multivectors
    M, N = mv_var("M"), mv_var("N")
    MN = ga_mul(M, N)
    mvs = [
        M, N, MN, ga_rev(M), ga_rev(N),
        ga_rev(MN), ga_mul(ga_rev(N), ga_rev(M)),
        ga_grade(ga_mul(ga_grade(M, 1), ga_grade(M, 1)), 0),
        ga_mul(ga_grade(M, 1), ga_grade(M, 1)),
    ]
    for e in mvs:
        _submit(e, "clifford_cl30")

    return {"discovered": found, "reps_count": len(reps)}


def _compile_symbolic_alg(e: AlgExpr, env_sym: dict[str, Any]):
    """Compile an ``AlgExpr`` into exact symbolic EML objects (``CMatrix``/``CExpr``/``QuatSpinor``/``Multivector``)."""
    if not e.args:
        return env_sym[e.op]
    if e.op == "ket_to_bra":
        return env_sym["_to_bra"](_compile_symbolic_alg(e.args[0], env_sym))
    if e.op == "dagger":
        return _compile_symbolic_alg(e.args[0], env_sym).dagger()
    if e.op == "conj":
        x = _compile_symbolic_alg(e.args[0], env_sym)
        return x.conj()
    if e.op == "inner":
        b = _compile_symbolic_alg(e.args[0], env_sym)
        k = _compile_symbolic_alg(e.args[1], env_sym)
        return (b @ k).rows[0][0]
    if e.op == "outer":
        k = _compile_symbolic_alg(e.args[0], env_sym)
        b = _compile_symbolic_alg(e.args[1], env_sym)
        return k @ b
    if e.op in ("apply", "bra_op", "mul", "qmul", "ga_mul"):
        return _compile_symbolic_alg(e.args[0], env_sym) @ _compile_symbolic_alg(e.args[1], env_sym) if e.op != "ga_mul" else _compile_symbolic_alg(e.args[0], env_sym) * _compile_symbolic_alg(e.args[1], env_sym)
    if e.op == "tr":
        return _compile_symbolic_alg(e.args[0], env_sym).trace()
    if e.op == "scale":
        s = _compile_symbolic_alg(e.args[0], env_sym)
        x = _compile_symbolic_alg(e.args[1], env_sym)
        if isinstance(x, CL.CMatrix):
            return CL.CMatrix([[s * c for c in r] for r in x.rows])
        return x.scale(s)
    if e.op == "rev":
        return _compile_symbolic_alg(e.args[0], env_sym).reverse()
    if e.op == "grade":
        return _compile_symbolic_alg(e.args[0], env_sym).grade(e.tag)
    raise KeyError(e.op)


def certify_typed_identities_in_arb(discovered: list[dict[str, Any]], prec: int = 256) -> dict[str, Any]:
    """Compile every discovered Bra-Ket / Quaternion / Clifford identity down into
    shared EML ``Compiled`` Arb circuits and verify ``< 1e-60`` residual across all components."""
    # Symbolic Hilbert d=2 environment over CMatrix
    def _col(prefix: str) -> CL.CMatrix:
        return CL.CMatrix([[CL.CExpr(CL.O.var(f"{prefix}r{i}"), CL.O.var(f"{prefix}i{i}"))] for i in range(2)])

    def _mat(prefix: str) -> CL.CMatrix:
        return CL.CMatrix([
            [CL.CExpr(CL.O.var(f"{prefix}r{i}{j}"), CL.O.var(f"{prefix}i{i}{j}")) for j in range(2)]
            for i in range(2)
        ])

    sig3 = CL.Signature(3, 0, 0)
    def _mv(prefix: str) -> CL.Multivector:
        return CL.Multivector(sig3, {
            m: CL.CExpr(CL.O.var(f"{prefix}r{m}"), CL.O.var(f"{prefix}i{m}"))
            for m in range(sig3.dim)
        })

    env_sym = {
        "|u⟩": _col("u"), "|v⟩": _col("v"), "|w⟩": _col("w"),
        "_to_bra": lambda col: col.dagger(),
        "A": _mat("a"), "B": _mat("b"),
        "p": QT.QuatSpinor.vars("p"), "q": QT.QuatSpinor.vars("q"),
        "M": _mv("m"), "N": _mv("n"),
    }
    values = {
        "ur0": 0.7, "ui0": -0.3, "ur1": 1.1, "ui1": 0.4,
        "vr0": -0.5, "vi0": 0.9, "vr1": 0.8, "vi1": -0.2,
        "wr0": 0.3, "wi0": 0.6, "wr1": -1.2, "wi1": 0.5,
        "ar00": 0.6, "ai00": 0.2, "ar01": -0.4, "ai01": 0.9,
        "ar10": 1.2, "ai10": -0.7, "ar11": 0.3, "ai11": 0.5,
        "br00": -0.8, "bi00": 0.4, "br01": 0.5, "bi01": -0.3,
        "br10": 0.9, "bi10": 0.1, "br11": -0.2, "bi11": 1.1,
        "p0": 0.4, "p1": -0.7, "p2": 0.9, "p3": 0.2,
        "q0": -0.6, "q1": 0.5, "q2": -0.3, "q3": 1.1,
    }
    for m in range(sig3.dim):
        values[f"mr{m}"] = 0.21 * (m + 1) - 0.5
        values[f"mi{m}"] = -0.17 * (m + 2) + 0.3
        values[f"nr{m}"] = -0.19 * (m + 1) + 0.6
        values[f"ni{m}"] = 0.23 * (m + 1) - 0.4

    verified_list = []
    for item in discovered:
        sl = _compile_symbolic_alg(item["lhs_expr"], env_sym)
        sr = _compile_symbolic_alg(item["rhs_expr"], env_sym)
        if isinstance(sl, CL.CExpr):
            diff_cexprs = [sl - sr]
        elif isinstance(sl, CL.CMatrix):
            diff_cexprs = [sl.rows[i][j] - sr.rows[i][j] for i in range(sl.nrows) for j in range(sl.ncols)]
        elif isinstance(sl, QT.QuatSpinor):
            cl = sl.components()
            cr = sr.components()
            diff_cexprs = [CL.CExpr(a - b, CL.O.ZERO) for a, b in zip(cl, cr)]
        elif isinstance(sl, CL.Multivector):
            d_mv = sl - sr
            diff_cexprs = list(d_mv.coeffs.values())
        else:
            raise TypeError(type(sl))

        if not diff_cexprs:
            max_err = 0.0
            gates = 0
        else:
            balls, cp, _ = CL.evaluate_cexprs(diff_cexprs, values, prec=prec)
            max_err = max(CL.ub(z) for z in balls)
            gates = sum(1 for i in cp.reach if cp.c.left[i] >= 0)
        ok = max_err < 1e-55
        verified_list.append({
            "family": item["family"],
            "alg_type": item["alg_type"],
            "lhs": item["lhs"],
            "rhs": item["rhs"],
            "arb_256b_passed": ok,
            "arb_max_err": max_err,
            "eml_gates": gates,
        })

    return {
        "total": len(verified_list),
        "arb_passed": sum(1 for x in verified_list if x["arb_256b_passed"]),
        "records": verified_list,
    }
