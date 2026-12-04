"""Multi-Notation Layer Predictor & Arb 256-bit EML Certifier.

Systematically enumerates typed algebraic / operator / circuit expressions by
operator depth (layer-by-layer), detects candidate identities via phase-aware
or exact concrete-probe collision hashing, removes structural/trivial rewrites,
and certifies every surviving law in 256-bit Arb interval arithmetic compiled
down to shared EML circuits.

Supported notations:
  - ``clifford``: ``Cl(3,0)`` geometric algebra (``*``, ``^``, ``·``, ``_|``, ``~``,
    grade projections, commutators/anticommutators) + ``Cl(1,3)`` Dirac gamma
    matrices (``γ0..γ3, γ5, P_L, P_R``) + ``ℍ`` quaternions.
  - ``dirac``: Strictly typed Hilbert-space Dirac bra-ket algebra
    (``Ket``, ``Bra``, ``Op``, ``Scalar``, ``|u⟩⟨v|``, ``⟨u|v⟩``, ``Tr``, ``†``).
  - ``quantum``: 1-qubit & 2-qubit Clifford+T / controlled gate word identities
    (both exact ``U = V`` and projective ``U ≡ e^{iφ} V``, the unitary analogue of
    ``mod 2πi``) plus automated quantum algorithm synthesis (``Bell``, ``SWAP``,
    ``Grover``, ``Deutsch``, ``QFT_2``).
"""
from __future__ import annotations

import itertools
import time
from dataclasses import asdict
from fractions import Fraction
from typing import Any

import numpy as np

from eml import algebra_layer as AL, clifford as CL, quantum_algo as QA, quat_tree as QT
from eml.keys import value_keys

NOTATION_LIST = ("clifford", "dirac", "quantum")

_TWO_CM = CL.CExpr(CL.O.const(2), CL.O.ZERO)


def _norm_pair_key(lhs: str, rhs: str) -> tuple[str, str]:
    return (lhs, rhs) if lhs <= rhs else (rhs, lhs)


def _interleave_by_group(items: list[dict[str, Any]], key_fn, limit: int) -> list[dict[str, Any]]:
    """Round-robin pick items across diversity buckets while preserving per-bucket ordering."""
    buckets: dict[Any, list[dict[str, Any]]] = {}
    for item in items:
        buckets.setdefault(key_fn(item), []).append(item)
    out: list[dict[str, Any]] = []
    keys = list(buckets.keys())
    idx = 0
    while len(out) < limit:
        added = False
        for k in keys:
            b = buckets[k]
            if idx < len(b):
                out.append(b[idx])
                added = True
                if len(out) >= limit:
                    break
        if not added:
            break
        idx += 1
    return out


def _is_trivial_rewriting(lhs_str: str, rhs_str: str, l_op: str, r_op: str, lhs: AL.AlgExpr | None = None, rhs: AL.AlgExpr | None = None) -> bool:
    """Filter definitional expansions, self-vanishing pairs, or double-involution tautologies."""
    if lhs_str == rhs_str:
        return True
    if lhs is not None and rhs is not None:
        # Filter X = involute(involute(X)), rev(rev(X)), dagger(dagger(X)), cl_conj(cl_conj(X))
        for expr_a, expr_b in ((lhs, rhs), (rhs, lhs)):
            if expr_a.args and expr_a.args[0].args and expr_a.op in ("dagger", "conj", "rev", "inv_grade", "cl_conj"):
                if expr_a.args[0].op == expr_a.op and expr_a.args[0].args[0] == expr_b:
                    return True
        # Filter trivial self-canceling commutators/subtracts [A,A] == [B,B] or (X-X) == (Y-Y)
        if lhs.op in ("comm", "sub", "ga_wedge") and len(lhs.args) == 2 and lhs.args[0] == lhs.args[1]:
            if rhs.op in ("comm", "sub", "ga_wedge") and len(rhs.args) == 2 and rhs.args[0] == rhs.args[1]:
                return True
        # Filter scalar-2 linearity boilerplate (2 * invol(X)) = invol(2 * X) or 2*<M>_k = <2*M>_k
        if (lhs.op in ("two", "inv_grade", "grade") and rhs.op in ("two", "inv_grade", "grade")) and "2 *" in lhs_str and "2 *" in rhs_str:
            return True
    # Avoid reporting bare definition [A, B] = (A * B - B * A) unless simplified further
    if l_op == "comm" and r_op == "sub" and lhs_str.count("*") == 0 and rhs_str.count("*") == 2:
        return True
    if r_op == "comm" and l_op == "sub" and rhs_str.count("*") == 0 and lhs_str.count("*") == 2:
        return True
    if l_op == "anticomm" and r_op == "add" and lhs_str.count("*") == 0 and rhs_str.count("*") == 2:
        return True
    if r_op == "anticomm" and l_op == "add" and rhs_str.count("*") == 0 and lhs_str.count("*") == 2:
        return True
    return False


# ------------------------------------------------------------------ 1. Clifford Notation Predictor (Cl(3,0) + Cl(1,3))

_CL_ZERO = AL.AlgExpr("0", "MV")
_CL_ONE = AL.AlgExpr("1_mv", "MV")


def _format_clifford(e: AL.AlgExpr) -> str:
    if not e.args:
        return {"1_mv": "1", "I3": "e012"}.get(e.op, e.op)
    op = e.op
    a = e.args
    if op == "neg":
        return f"-({_format_clifford(a[0])})"
    if op == "rev":
        return f"~({_format_clifford(a[0])})"
    if op == "inv_grade":
        return f"({_format_clifford(a[0])})^"
    if op == "cl_conj":
        return f"bar({_format_clifford(a[0])})"
    if op == "grade":
        return f"<{_format_clifford(a[0])}>_{e.tag}"
    if op == "ga_dot":
        return f"({_format_clifford(a[0])} · {_format_clifford(a[1])})"
    if op == "ga_lc":
        return f"({_format_clifford(a[0])} _| {_format_clifford(a[1])})"
    if op == "ga_wedge":
        return f"({_format_clifford(a[0])} ^ {_format_clifford(a[1])})"
    if op == "ga_mul":
        return f"({_format_clifford(a[0])} * {_format_clifford(a[1])})"
    if op == "comm":
        return f"[{_format_clifford(a[0])}, {_format_clifford(a[1])}]"
    if op == "anticomm":
        return f"{{{_format_clifford(a[0])}, {_format_clifford(a[1])}}}"
    if op == "add":
        return f"({_format_clifford(a[0])} + {_format_clifford(a[1])})"
    if op == "sub":
        return f"({_format_clifford(a[0])} - {_format_clifford(a[1])})"
    if op == "two":
        return f"(2 * {_format_clifford(a[0])})"
    if op == "dagger":
        return f"({_format_clifford(a[0])})†"
    if op == "tr":
        return f"Tr({_format_clifford(a[0])})"
    return AL.format_alg(e)


def _ga_op_np(op: str, tag: int, sig: CL.Signature, *arrs: np.ndarray) -> np.ndarray:
    a = arrs[0]
    D = sig.dim
    if op == "neg":
        return -a
    if op == "two":
        return 2.0 * a
    if op == "rev":
        signs = np.array([(-1.0) ** ((m.bit_count() * (m.bit_count() - 1)) // 2) for m in range(D)])
        return a * signs
    if op == "inv_grade":
        signs = np.array([(-1.0) ** m.bit_count() for m in range(D)])
        return a * signs
    if op == "cl_conj":
        signs = np.array([(-1.0) ** ((m.bit_count() * (m.bit_count() + 1)) // 2) for m in range(D)])
        return a * signs
    if op == "grade":
        mask = np.array([1.0 if m.bit_count() == tag else 0.0 for m in range(D)])
        return a * mask
    b = arrs[1]
    if op == "add":
        return a + b
    if op == "sub":
        return a - b
    if op == "ga_mul":
        return AL._ga_mul_np(a, b, sig)
    if op == "comm":
        return AL._ga_mul_np(a, b, sig) - AL._ga_mul_np(b, a, sig)
    if op == "anticomm":
        return AL._ga_mul_np(a, b, sig) + AL._ga_mul_np(b, a, sig)
    P = a.shape[0]
    out = np.zeros((P, D), dtype=np.complex128)
    for ma in range(D):
        ga = ma.bit_count()
        for mb in range(D):
            gb = mb.bit_count()
            if op == "ga_wedge" and (ma & mb):
                continue
            if op == "ga_dot" and (ga == 0 or gb == 0):
                continue
            if op == "ga_lc" and ga > gb:
                continue
            sgn, mout = CL.blade_product(sig, ma, mb)
            if sgn == 0:
                continue
            if op == "ga_dot" and mout.bit_count() != abs(ga - gb):
                continue
            if op == "ga_lc" and mout.bit_count() != (gb - ga):
                continue
            out[:, mout] += sgn * a[:, ma] * b[:, mb]
    return out


def _compile_cl3(e: AL.AlgExpr, env: dict[str, CL.Multivector]) -> CL.Multivector:
    if not e.args:
        return env[e.op]
    op = e.op
    a = e.args
    if op == "neg":
        return -_compile_cl3(a[0], env)
    if op == "two":
        return _TWO_CM * _compile_cl3(a[0], env)
    if op == "rev":
        return _compile_cl3(a[0], env).reverse()
    if op == "inv_grade":
        return _compile_cl3(a[0], env).involute()
    if op == "cl_conj":
        return _compile_cl3(a[0], env).clifford_conj()
    if op == "grade":
        return _compile_cl3(a[0], env).grade(e.tag)
    l = _compile_cl3(a[0], env)
    r = _compile_cl3(a[1], env)
    if op == "add":
        return l + r
    if op == "sub":
        return l - r
    if op == "ga_mul":
        return l * r
    if op == "ga_wedge":
        return l.wedge(r)
    if op == "ga_dot":
        return l.dot(r)
    if op == "ga_lc":
        return l.left_contract(r)
    if op == "comm":
        return (l * r) - (r * l)
    if op == "anticomm":
        return (l * r) + (r * l)
    raise KeyError(op)


def _compile_gamma(e: AL.AlgExpr, env: dict[str, CL.CMatrix]) -> CL.CMatrix:
    if not e.args:
        return env[e.op]
    op = e.op
    a = e.args
    if op == "neg":
        return -_compile_gamma(a[0], env)
    if op == "dagger":
        return _compile_gamma(a[0], env).dagger()
    l = _compile_gamma(a[0], env)
    r = _compile_gamma(a[1], env)
    if op == "ga_mul":
        return l @ r
    if op == "add":
        return l + r
    if op == "sub":
        return l - r
    if op == "comm":
        return (l @ r) - (r @ l)
    if op == "anticomm":
        return (l @ r) + (r @ l)
    raise KeyError(op)


def _certify_clifford_candidates(
    cands: list[dict[str, Any]],
    *,
    sig3: CL.Signature,
    verify_limit: int,
    prec: int = 256,
) -> list[dict[str, Any]]:
    def _vec(prefix: str) -> CL.Multivector:
        return CL.Multivector.vector(
            sig3,
            [CL.CExpr(CL.O.var(f"{prefix}r{k}"), CL.O.var(f"{prefix}i{k}")) for k in range(3)],
        )

    def _mv(prefix: str) -> CL.Multivector:
        return CL.Multivector(
            sig3,
            {m: CL.CExpr(CL.O.var(f"{prefix}r{m}"), CL.O.var(f"{prefix}i{m}")) for m in range(sig3.dim)},
        )

    env_cl3 = {
        "0": CL.Multivector(sig3),
        "1_mv": CL.Multivector.scalar(sig3, 1),
        "I3": CL.Multivector.basis(sig3, 0, 1, 2),
        "u": _vec("u"),
        "v": _vec("v"),
        "w": _vec("w"),
        "M": _mv("m"),
        "N": _mv("n"),
    }
    vals = {}
    for idx, pfx in enumerate(("u", "v", "w")):
        for k in range(3):
            vals[f"{pfx}r{k}"] = 0.37 * (idx + 1) - 0.19 * (k + 1)
            vals[f"{pfx}i{k}"] = -0.23 * (idx + 2) + 0.31 * k
    for idx, pfx in enumerate(("m", "n")):
        for m in range(sig3.dim):
            vals[f"{pfx}r{m}"] = 0.21 * (m + 1) * (1 if idx == 0 else -1) + 0.13
            vals[f"{pfx}i{m}"] = -0.17 * (m + 2) + (0.29 if idx else -0.11)

    g0, g1, g2, g3 = CL.DIRAC_GAMMAS
    g5 = CL.gamma5(CL.DIRAC_GAMMAS)
    P_L, P_R = CL.chiral_projectors(CL.DIRAC_GAMMAS)
    env_gamma = {
        "0_g": CL.CMatrix([[0] * 4 for _ in range(4)]),
        "I4": CL.CMatrix.eye(4),
        "γ0": g0,
        "γ1": g1,
        "γ2": g2,
        "γ3": g3,
        "γ5": g5,
        "P_L": P_L,
        "P_R": P_R,
    }

    verified = []
    # Deduplicate trivial rewrites before Arb loop and prioritize rich identities
    for item in cands:
        if len(verified) >= verify_limit:
            break
        subfamily = item["subfamily"]
        if subfamily == "Cl(3,0)":
            dl = _compile_cl3(item["lhs_expr"], env_cl3)
            dr = _compile_cl3(item["rhs_expr"], env_cl3)
            diff = dl - dr
            cexprs = list(diff.coeffs.values())
            use_vals = vals
        else:
            ml = _compile_gamma(item["lhs_expr"], env_gamma)
            mr = _compile_gamma(item["rhs_expr"], env_gamma)
            cexprs = [
                ml.rows[i][j] - mr.rows[i][j]
                for i in range(4)
                for j in range(4)
                if not (ml.rows[i][j] - mr.rows[i][j]).is_zero
            ]
            use_vals = {}

        if not cexprs:
            max_err = 0.0
            gates = 0
        else:
            balls, cp, _ = CL.evaluate_cexprs(cexprs, use_vals, prec=prec)
            max_err = max(CL.ub(b) for b in balls)
            gates = sum(1 for i in cp.reach if cp.c.left[i] >= 0)

        if max_err < 1e-55:
            verified.append({
                "notation": "clifford",
                "subfamily": subfamily,
                "alg_type": item["alg_type"],
                "lhs": item["lhs"],
                "rhs": item["rhs"],
                "ops_cost": item["ops_cost"],
                "arb_256b_passed": True,
                "arb_max_err": max_err,
                "eml_gates": gates,
            })
    return verified


def predict_clifford_identities(
    *,
    max_ops: int = 2,
    max_terms: int = 600,
    verify_limit: int = 32,
    seed: int = 2026,
) -> dict[str, Any]:
    """Bottom-up layer predictor over ``Cl(3,0)`` multivectors/vectors AND
    ``Cl(1,3)`` spacetime Dirac gamma operators (``γ0..γ3, γ5, P_L, P_R``)."""
    t0 = time.time()
    rng = np.random.default_rng(seed)
    n_probes = 5
    sig3 = CL.Signature(3, 0, 0)

    def _cvec():
        out = np.zeros((n_probes, sig3.dim), dtype=np.complex128)
        for k in range(3):
            out[:, 1 << k] = rng.normal(size=n_probes) + 1j * rng.normal(size=n_probes)
        return out

    def _cmv():
        return (rng.normal(size=(n_probes, sig3.dim)) + 1j * rng.normal(size=(n_probes, sig3.dim))).astype(np.complex128)

    zero_v = np.zeros((n_probes, sig3.dim), dtype=np.complex128)
    one_v = np.zeros((n_probes, sig3.dim), dtype=np.complex128)
    one_v[:, 0] = 1.0
    i3_v = np.zeros((n_probes, sig3.dim), dtype=np.complex128)
    i3_v[:, 7] = 1.0

    # Pool A: Cl(3,0) vectors + multivectors
    base_atoms: list[tuple[AL.AlgExpr, np.ndarray, str]] = [
        (_CL_ZERO, zero_v, "zero"),
        (_CL_ONE, one_v, "scalar"),
        (AL.AlgExpr("I3", "MV"), i3_v, "blade"),
        (AL.AlgExpr("u", "MV"), _cvec(), "vec"),
        (AL.AlgExpr("v", "MV"), _cvec(), "vec"),
        (AL.AlgExpr("w", "MV"), _cvec(), "vec"),
        (AL.AlgExpr("M", "MV"), _cmv(), "mv"),
        (AL.AlgExpr("N", "MV"), _cmv(), "mv"),
    ]

    layers_exprs: list[list[AL.AlgExpr]] = [[a[0] for a in base_atoms]]
    vals_map: dict[AL.AlgExpr, np.ndarray] = {a[0]: a[1] for a in base_atoms}
    reps: dict[bytes, AL.AlgExpr] = {}
    for a, v, _ in base_atoms:
        reps[value_keys(v.reshape(-1), bits=28).tobytes()] = a

    cands: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str]] = set()
    total_explored = len(base_atoms)

    def _try_register(expr: AL.AlgExpr, arr: np.ndarray, subfamily: str, alg_type: str, *, force: bool = False) -> bool:
        nonlocal total_explored
        if not force and total_explored >= max_terms:
            return False
        total_explored += 1
        vals_map[expr] = arr
        key = value_keys(arr.reshape(-1), bits=28).tobytes()
        if key in reps:
            hit = reps[key]
            lhs, rhs = (expr, hit) if AL.alg_ops_cost(expr) >= AL.alg_ops_cost(hit) else (hit, expr)
            ls, rs = _format_clifford(lhs), _format_clifford(rhs)
            if _is_trivial_rewriting(ls, rs, lhs.op, rhs.op, lhs, rhs):
                return False
            npk = _norm_pair_key(ls, rs)
            if npk in seen_pairs:
                return False
            vl, vr = vals_map[lhs], vals_map[rhs]
            err = float(np.max(np.abs(vl - vr)) / max(1.0, float(np.max(np.abs(vl)))))
            if err < 1e-10:
                seen_pairs.add(npk)
                cands.append({
                    "subfamily": subfamily,
                    "alg_type": alg_type,
                    "lhs_expr": lhs,
                    "rhs_expr": rhs,
                    "lhs": ls,
                    "rhs": rs,
                    "ops_cost": max(AL.alg_ops_cost(lhs), AL.alg_ops_cost(rhs)),
                    "probe_err": err,
                })
            return False
        reps[key] = expr
        vals_map[expr] = arr
        return True

    # Layer-by-layer Cl(3,0) expansion
    vec_pool = [e for e, _, k in base_atoms if k == "vec"]
    all_atoms = [e for e, _, k in base_atoms if k not in ("zero", "scalar")]

    for cost in range(1, max_ops + 1):
        layer_new: list[AL.AlgExpr] = []
        prev_all = [e for prev in layers_exprs for e in prev if e != _CL_ZERO and e != _CL_ONE]
        # Unary ops on prev layer (cost - 1)
        for a in layers_exprs[cost - 1]:
            if a in (_CL_ZERO, _CL_ONE):
                continue
            for uop, tag in (("rev", 0), ("inv_grade", 0), ("cl_conj", 0), ("neg", 0), ("two", 0), ("grade", 0), ("grade", 1), ("grade", 2)):
                e = AL.AlgExpr(uop, "MV", (a,), tag=tag)
                arr = _ga_op_np(uop, tag, sig3, vals_map[a])
                if _try_register(e, arr, "Cl(3,0)", "MV"):
                    layer_new.append(e)
        # Binary ops splitting cost - 1 = c1 + c2
        for c1 in range(cost):
            c2 = cost - 1 - c1
            lefts = [e for e in layers_exprs[c1] if e != _CL_ZERO and e != _CL_ONE]
            rights = [e for e in layers_exprs[c2] if e != _CL_ZERO and e != _CL_ONE]
            for a in lefts:
                for b in rights:
                    if total_explored >= max_terms:
                        break
                    # Focus binary combinations on crisp geometric/vector subterms
                    if c1 == 0 and c2 == 0 and a == b and a not in vec_pool:
                        continue
                    ops_bin = ("ga_mul", "ga_wedge", "ga_dot", "ga_lc", "comm", "anticomm", "add", "sub")
                    for bop in ops_bin:
                        # Skip redundant symmetric swaps when operands identical
                        if bop in ("ga_dot", "add", "anticomm") and str(a) > str(b):
                            continue
                        e = AL.AlgExpr(bop, "MV", (a, b))
                        arr = _ga_op_np(bop, 0, sig3, vals_map[a], vals_map[b])
                        if _try_register(e, arr, "Cl(3,0)", "MV"):
                            layer_new.append(e)
                if total_explored >= max_terms:
                    break
        # Higher-order geometric layer probes (BAC-CAB contraction, rotor reflection, duality)
        if cost == 2:
            u, v, w = vec_pool[0], vec_pool[1], vec_pool[2]
            I3 = AL.AlgExpr("I3", "MV")
            specials = [
                AL.AlgExpr("ga_lc", "MV", (u, AL.AlgExpr("ga_wedge", "MV", (v, w)))),
                AL.AlgExpr("sub", "MV", (
                    AL.AlgExpr("ga_mul", "MV", (AL.AlgExpr("ga_dot", "MV", (u, v)), w)),
                    AL.AlgExpr("ga_mul", "MV", (AL.AlgExpr("ga_dot", "MV", (u, w)), v)),
                )),
                AL.AlgExpr("ga_mul", "MV", (AL.AlgExpr("ga_mul", "MV", (v, u)), v)),
                AL.AlgExpr("sub", "MV", (
                    AL.AlgExpr("two", "MV", (AL.AlgExpr("ga_mul", "MV", (AL.AlgExpr("ga_dot", "MV", (u, v)), v)),)),
                    AL.AlgExpr("ga_mul", "MV", (AL.AlgExpr("ga_dot", "MV", (v, v)), u)),
                )),
                AL.AlgExpr("add", "MV", (
                    AL.AlgExpr("ga_dot", "MV", (u, v)),
                    AL.AlgExpr("ga_wedge", "MV", (u, v)),
                )),
                AL.AlgExpr("ga_mul", "MV", (u, I3)),
                AL.AlgExpr("ga_mul", "MV", (I3, u)),
                AL.AlgExpr("ga_wedge", "MV", (AL.AlgExpr("ga_wedge", "MV", (u, v)), w)),
                AL.AlgExpr("grade", "MV", (AL.AlgExpr("ga_mul", "MV", (u, AL.AlgExpr("ga_wedge", "MV", (v, w)))),), tag=3),
            ]
            for sp in specials:
                arr = _eval_cl3_expr_np(sp, vals_map, sig3)
                _try_register(sp, arr, "Cl(3,0)", "MV", force=True)
        layers_exprs.append(layer_new)
        if total_explored >= max_terms:
            break

    # Pool B: Cl(1,3) Spacetime Dirac Gamma Algebra (γ0..γ3, γ5, P_L, P_R)
    def _cm_to_np(M: CL.CMatrix) -> np.ndarray:
        vals_np, _, _ = CL.evaluate_cexprs([c for r in M.rows for c in r], {}, prec=64)
        return np.array([complex(z) for z in vals_np], dtype=np.complex128).reshape(M.nrows, M.ncols)

    g_np = {
        "0_g": np.zeros((4, 4), dtype=np.complex128),
        "I4": np.eye(4, dtype=np.complex128),
        "γ0": _cm_to_np(CL.DIRAC_GAMMAS[0]),
        "γ1": _cm_to_np(CL.DIRAC_GAMMAS[1]),
        "γ2": _cm_to_np(CL.DIRAC_GAMMAS[2]),
        "γ3": _cm_to_np(CL.DIRAC_GAMMAS[3]),
        "γ5": _cm_to_np(CL.gamma5(CL.DIRAC_GAMMAS)),
        "P_L": _cm_to_np(CL.chiral_projectors(CL.DIRAC_GAMMAS)[0]),
        "P_R": _cm_to_np(CL.chiral_projectors(CL.DIRAC_GAMMAS)[1]),
    }
    g_vals = {AL.AlgExpr(nm, "Op"): arr for nm, arr in g_np.items()}
    g_reps: dict[bytes, AL.AlgExpr] = {value_keys(arr.reshape(-1), bits=28).tobytes(): AL.AlgExpr(nm, "Op") for nm, arr in g_np.items()}

    gamma_ops = [AL.AlgExpr(nm, "Op") for nm in ("γ0", "γ1", "γ2", "γ3", "γ5", "P_L", "P_R")]
    for a in gamma_ops:
        for uop in ("neg", "dagger"):
            e = AL.AlgExpr(uop, "Op", (a,))
            arr = -g_vals[a] if uop == "neg" else np.conj(g_vals[a].T)
            key = value_keys(arr.reshape(-1), bits=28).tobytes()
            if key in g_reps:
                hit = g_reps[key]
                ls, rs = _format_clifford(e), _format_clifford(hit)
                npk = _norm_pair_key(ls, rs)
                if ls != rs and npk not in seen_pairs:
                    seen_pairs.add(npk)
                    cands.append({
                        "subfamily": "Cl(1,3)_Dirac",
                        "alg_type": "Dirac4x4",
                        "lhs_expr": e,
                        "rhs_expr": hit,
                        "lhs": ls,
                        "rhs": rs,
                        "ops_cost": 1,
                        "probe_err": 0.0,
                    })
            else:
                g_reps[key] = e
                g_vals[e] = arr
    for a in gamma_ops:
        for b in gamma_ops:
            for bop in ("ga_mul", "anticomm", "add"):
                if bop in ("anticomm", "add") and str(a) > str(b):
                    continue
                e = AL.AlgExpr(bop, "Op", (a, b))
                va, vb = g_vals[a], g_vals[b]
                arr = va @ vb if bop == "ga_mul" else ((va @ vb + vb @ va) if bop == "anticomm" else (va + vb))
                total_explored += 1
                key = value_keys(arr.reshape(-1), bits=28).tobytes()
                if key in g_reps:
                    hit = g_reps[key]
                    lhs, rhs = (e, hit) if AL.alg_ops_cost(e) >= AL.alg_ops_cost(hit) else (hit, e)
                    ls, rs = _format_clifford(lhs), _format_clifford(rhs)
                    if not _is_trivial_rewriting(ls, rs, lhs.op, rhs.op, lhs, rhs):
                        npk = _norm_pair_key(ls, rs)
                        if npk not in seen_pairs and np.max(np.abs(arr - g_vals[hit])) < 1e-10:
                            seen_pairs.add(npk)
                            cands.append({
                                "subfamily": "Cl(1,3)_Dirac",
                                "alg_type": "Dirac4x4",
                                "lhs_expr": lhs,
                                "rhs_expr": rhs,
                                "lhs": ls,
                                "rhs": rs,
                                "ops_cost": max(AL.alg_ops_cost(lhs), AL.alg_ops_cost(rhs)),
                                "probe_err": float(np.max(np.abs(arr - g_vals[hit]))),
                            })
                else:
                    g_reps[key] = e
                    g_vals[e] = arr

    # Interleave rich Cl(3,0) laws and Cl(1,3) Dirac laws cleanly
    cands.sort(key=lambda d: (-d["ops_cost"], d["rhs"] in ("0", "0_g"), d["subfamily"], d["lhs"]))
    chosen = _interleave_by_group(cands, lambda d: d["subfamily"], verify_limit)
    verified = _certify_clifford_candidates(chosen, sig3=sig3, verify_limit=verify_limit, prec=256)
    return {
        "notation": "clifford",
        "max_ops": max_ops,
        "terms_explored": total_explored,
        "distinct_classes": len(reps) + len(g_reps),
        "raw_candidates": len(cands),
        "verified": verified,
        "seconds": round(time.time() - t0, 3),
    }


def _eval_cl3_expr_np(e: AL.AlgExpr, cache: dict[AL.AlgExpr, np.ndarray], sig3: CL.Signature) -> np.ndarray:
    if e in cache:
        return cache[e]
    args = [_eval_cl3_expr_np(a, cache, sig3) for a in e.args]
    res = _ga_op_np(e.op, e.tag, sig3, *args)
    cache[e] = res
    return res


# ------------------------------------------------------------------ 2. Dirac Bra-Ket Notation Predictor

def predict_dirac_identities(
    *,
    max_ops: int = 3,
    max_terms: int = 550,
    verify_limit: int = 32,
    seed: int = 2026,
) -> dict[str, Any]:
    """Bottom-up layer predictor over strictly typed Dirac bra-ket algebra
    (``Ket``, ``Bra``, ``Op``, ``Scalar``, commutators ``[A,B]``, ``|u⟩⟨v|``, ``Tr``)."""
    t0 = time.time()
    probes = AL._build_algebra_probes(seed=seed, n_probes=6, hilbert_dim=3)
    cache: dict[AL.AlgExpr, np.ndarray] = {}

    u, v, w = AL.ket("|u⟩"), AL.ket("|v⟩"), AL.ket("|w⟩")
    A, B = AL.op_var("A"), AL.op_var("B")
    zero_s = AL.AlgExpr("0_s", "Scalar")
    probes["zeros_s"] = np.zeros((probes["n_probes"],), dtype=np.complex128)

    def _eval(e: AL.AlgExpr) -> np.ndarray:
        if e in cache:
            return cache[e]
        if e.op == "0_s":
            res = probes["zeros_s"]
        elif e.op == "comm":
            va, vb = _eval(e.args[0]), _eval(e.args[1])
            res = va @ vb - vb @ va
        elif e.op == "anticomm":
            va, vb = _eval(e.args[0]), _eval(e.args[1])
            res = va @ vb + vb @ va
        elif e.op == "add":
            res = _eval(e.args[0]) + _eval(e.args[1])
        elif e.op == "sub":
            res = _eval(e.args[0]) - _eval(e.args[1])
        else:
            res = AL.eval_alg_probes(e, probes, cache)
        cache[e] = res
        return res

    # Seed cost 0 atoms (+ cost 1 derived bras/adjoints)
    reps: dict[tuple[str, bytes], AL.AlgExpr] = {}
    seen_pairs: set[tuple[str, str]] = set()
    cands: list[dict[str, Any]] = []
    explored = 0

    def _submit(e: AL.AlgExpr, subfamily: str = "Hilbert_BraKet") -> bool:
        nonlocal explored
        if explored >= max_terms:
            return False
        explored += 1
        arr = _eval(e)
        sig = (e.alg_type, value_keys(arr.reshape(-1), bits=28).tobytes())
        if sig in reps:
            hit = reps[sig]
            lhs, rhs = (e, hit) if AL._key(e) >= AL._key(hit) else (hit, e)
            ls = AL.format_alg(lhs).replace("⟨|", "⟨").replace("⟩|", "").replace("||", "|").replace("⟩⟩", "⟩").replace("⟨⟨", "⟨")
            rs = AL.format_alg(rhs).replace("⟨|", "⟨").replace("⟩|", "").replace("||", "|").replace("⟩⟩", "⟩").replace("⟨⟨", "⟨")
            # Cleaner standard bra-ket rendering
            def _clean_bk(e_x: AL.AlgExpr) -> str:
                if not e_x.args:
                    return e_x.op
                op_x = e_x.op
                ax = e_x.args
                if op_x == "ket_to_bra":
                    inner_s = _clean_bk(ax[0])
                    return f"⟨{inner_s[1:-1]}|" if inner_s.startswith("|") and inner_s.endswith("⟩") else f"({inner_s})†"
                if op_x == "inner":
                    b_s = _clean_bk(ax[0]).removesuffix("|")
                    k_s = _clean_bk(ax[1]).removeprefix("|")
                    return f"{b_s}|{k_s}"
                if op_x == "outer":
                    k_s = _clean_bk(ax[0])
                    b_s = _clean_bk(ax[1])
                    return f"{k_s}{b_s}"
                if op_x == "dagger":
                    return f"({_clean_bk(ax[0])})†"
                if op_x == "conj":
                    return f"({_clean_bk(ax[0])})*"
                if op_x == "tr":
                    return f"Tr({_clean_bk(ax[0])})"
                if op_x == "apply" or op_x == "bra_op":
                    return f"({_clean_bk(ax[0])} {_clean_bk(ax[1])})"
                if op_x == "mul":
                    return f"({_clean_bk(ax[0])} * {_clean_bk(ax[1])})"
                if op_x == "comm":
                    return f"[{_clean_bk(ax[0])}, {_clean_bk(ax[1])}]"
                if op_x == "anticomm":
                    return f"{{{_clean_bk(ax[0])}, {_clean_bk(ax[1])}}}"
                if op_x == "scale":
                    return f"({_clean_bk(ax[0])} · {_clean_bk(ax[1])})"
                if op_x in ("add", "sub"):
                    sym_c = "+" if op_x == "add" else "-"
                    return f"({_clean_bk(ax[0])} {sym_c} {_clean_bk(ax[1])})"
                return AL.format_alg(e_x)

            ls, rs = _clean_bk(lhs), _clean_bk(rhs)
            if _is_trivial_rewriting(ls, rs, lhs.op, rhs.op, lhs, rhs):
                return False
            # Filter double involution
            if lhs.args and lhs.args[0].args and lhs.op in ("dagger", "conj") and lhs.args[0].op == lhs.op and lhs.args[0].args[0] == rhs:
                return False
            if lhs.op == "dagger" and lhs.args[0].op == "ket_to_bra" and lhs.args[0].args[0] == rhs:
                return False
            npk = _norm_pair_key(ls, rs)
            if npk in seen_pairs:
                return False
            vl, vr = _eval(lhs), _eval(rhs)
            err = float(np.max(np.abs(vl - vr)) / max(1.0, float(np.max(np.abs(vl)))))
            if err < 1e-10:
                seen_pairs.add(npk)
                cands.append({
                    "family": "dirac_braket",
                    "subfamily": subfamily,
                    "alg_type": lhs.alg_type,
                    "lhs_expr": lhs,
                    "rhs_expr": rhs,
                    "lhs": ls,
                    "rhs": rs,
                    "ops_cost": max(AL.alg_ops_cost(lhs), AL.alg_ops_cost(rhs)),
                    "probe_err": err,
                })
            return False
        reps[sig] = e
        return True

    kets = [u, v, w]
    bras = [AL.bra(u), AL.bra(v), AL.bra(w)]
    ops = [A, B]
    scalars: list[AL.AlgExpr] = [zero_s]

    for x in kets + bras + ops + scalars:
        _submit(x)

    # Layer-by-layer typed growth
    for _depth in range(1, max_ops + 1):
        if explored >= max_terms:
            break
        new_kets, new_bras, new_ops, new_scalars = [], [], [], []

        for op_e in ops[:6]:
            for op_u in (AL.dagger, AL.tr):
                ne = op_u(op_e)
                if _submit(ne):
                    (new_scalars if ne.alg_type == "Scalar" else new_ops).append(ne)
            for k in kets[:5]:
                ne = AL.apply_op(op_e, k)
                if _submit(ne):
                    new_kets.append(ne)
            for b in bras[:5]:
                ne = AL.bra_op(b, op_e)
                if _submit(ne):
                    new_bras.append(ne)

        for k in kets[:5]:
            ne = AL.dagger(k)
            if _submit(ne):
                new_bras.append(ne)
            for b in bras[:5]:
                ne_o = AL.outer(k, b)
                if _submit(ne_o):
                    new_ops.append(ne_o)
                ne_i = AL.inner(b, k)
                if _submit(ne_i):
                    new_scalars.append(ne_i)

        for s in scalars[:10]:
            if s == zero_s:
                continue
            ne = AL.dagger(s)
            if _submit(ne):
                new_scalars.append(ne)
            for k in kets[:3]:
                _submit(AL.scale_alg(s, k))
            for o in ops[:4]:
                _submit(AL.scale_alg(s, o))

        # Binary operator products, commutators, anticommutators
        for o1 in ops[:6]:
            for o2 in ops[:6]:
                for bop, sym in (("mul", False), ("comm", False), ("anticomm", True)):
                    if bop == "comm" and o1 == o2:
                        continue
                    if sym and str(o1) > str(o2):
                        continue
                    ne = AL.op_mul(o1, o2) if bop == "mul" else AL.AlgExpr(bop, "Op", (o1, o2))
                    if _submit(ne):
                        new_ops.append(ne)

        # Scalar traces of operator products & commutators
        for o1 in new_ops[:6]:
            ne_tr = AL.tr(o1)
            if _submit(ne_tr):
                new_scalars.append(ne_tr)

        kets = list(dict.fromkeys(kets + new_kets))[:10]
        bras = list(dict.fromkeys(bras + new_bras))[:10]
        ops = list(dict.fromkeys(ops + new_ops))[:12]
        scalars = list(dict.fromkeys(scalars + new_scalars))[:16]

    def _compile_dirac(e: AL.AlgExpr, env_sym: dict[str, Any]):
        if not e.args:
            return CL.C_ZERO if e.op == "0_s" else env_sym[e.op]
        if e.op == "ket_to_bra":
            return env_sym["_to_bra"](_compile_dirac(e.args[0], env_sym))
        if e.op == "dagger":
            return _compile_dirac(e.args[0], env_sym).dagger()
        if e.op == "conj":
            return _compile_dirac(e.args[0], env_sym).conj()
        if e.op == "inner":
            return (_compile_dirac(e.args[0], env_sym) @ _compile_dirac(e.args[1], env_sym)).rows[0][0]
        if e.op in ("outer", "apply", "bra_op", "mul"):
            return _compile_dirac(e.args[0], env_sym) @ _compile_dirac(e.args[1], env_sym)
        if e.op == "tr":
            return _compile_dirac(e.args[0], env_sym).trace()
        if e.op == "scale":
            s = _compile_dirac(e.args[0], env_sym)
            x = _compile_dirac(e.args[1], env_sym)
            return CL.CMatrix([[s * c for c in r] for r in x.rows])
        l = _compile_dirac(e.args[0], env_sym)
        r = _compile_dirac(e.args[1], env_sym)
        if e.op == "comm":
            return (l @ r) - (r @ l)
        if e.op == "anticomm":
            return (l @ r) + (r @ l)
        if e.op == "add":
            return l + r
        if e.op == "sub":
            return l - r
        raise KeyError(e.op)

    cands.sort(key=lambda d: (-d["ops_cost"], d["alg_type"], d["lhs"]))
    chosen = _interleave_by_group(cands, lambda d: d["alg_type"], verify_limit)

    def _col(prefix: str) -> CL.CMatrix:
        return CL.CMatrix([[CL.CExpr(CL.O.var(f"{prefix}r{i}"), CL.O.var(f"{prefix}i{i}"))] for i in range(2)])

    def _mat(prefix: str) -> CL.CMatrix:
        return CL.CMatrix([
            [CL.CExpr(CL.O.var(f"{prefix}r{i}{j}"), CL.O.var(f"{prefix}i{i}{j}")) for j in range(2)]
            for i in range(2)
        ])

    env_sym = {
        "|u⟩": _col("u"), "|v⟩": _col("v"), "|w⟩": _col("w"),
        "_to_bra": lambda col: col.dagger(),
        "A": _mat("a"), "B": _mat("b"),
    }
    values = {
        "ur0": 0.7, "ui0": -0.3, "ur1": 1.1, "ui1": 0.4,
        "vr0": -0.5, "vi0": 0.9, "vr1": 0.8, "vi1": -0.2,
        "wr0": 0.3, "wi0": 0.6, "wr1": -1.2, "wi1": 0.5,
        "ar00": 0.6, "ai00": 0.2, "ar01": -0.4, "ai01": 0.9,
        "ar10": 1.2, "ai10": -0.7, "ar11": 0.3, "ai11": 0.5,
        "br00": -0.8, "bi00": 0.4, "br01": 0.5, "bi01": -0.3,
        "br10": 0.9, "bi10": 0.1, "br11": -0.2, "bi11": 1.1,
    }

    verified = []
    for item in chosen:
        sl = _compile_dirac(item["lhs_expr"], env_sym)
        sr = _compile_dirac(item["rhs_expr"], env_sym)
        if isinstance(sl, CL.CExpr):
            diff_cexprs = [sl - sr]
        else:
            diff_cexprs = [sl.rows[i][j] - sr.rows[i][j] for i in range(sl.nrows) for j in range(sl.ncols)]
        if not diff_cexprs:
            max_err, gates = 0.0, 0
        else:
            balls, cp, _ = CL.evaluate_cexprs(diff_cexprs, values, prec=256)
            max_err = max(CL.ub(b) for b in balls)
            gates = sum(1 for i in cp.reach if cp.c.left[i] >= 0)
        if max_err < 1e-55:
            verified.append({
                "notation": "dirac",
                "subfamily": item["subfamily"],
                "alg_type": item["alg_type"],
                "lhs": item["lhs"],
                "rhs": item["rhs"],
                "ops_cost": item["ops_cost"],
                "arb_256b_passed": True,
                "arb_max_err": max_err,
                "eml_gates": gates,
            })

    return {
        "notation": "dirac",
        "max_ops": max_ops,
        "terms_explored": explored,
        "distinct_classes": len(reps),
        "raw_candidates": len(cands),
        "verified": verified,
        "seconds": round(time.time() - t0, 3),
    }


# ------------------------------------------------------------------ 3. Quantum Circuit & Gate-Word Notation Predictor

_SDAG_CM = CL.CMatrix([[QA.C1, QA.C0], [QA.C0, -QA.CI]])
_TDAG_CM = CL.CMatrix([[QA.C1, QA.C0], [QA.C0, QA.T_PHASE.conj()]])
_SWAP_CM = CL.CMatrix([
    [QA.C1, QA.C0, QA.C0, QA.C0],
    [QA.C0, QA.C0, QA.C1, QA.C0],
    [QA.C0, QA.C1, QA.C0, QA.C0],
    [QA.C0, QA.C0, QA.C0, QA.C1],
])
_CS_CM = CL.CMatrix([
    [QA.C1, QA.C0, QA.C0, QA.C0],
    [QA.C0, QA.C1, QA.C0, QA.C0],
    [QA.C0, QA.C0, QA.C1, QA.C0],
    [QA.C0, QA.C0, QA.C0, QA.CI],
])


def _gate_pools() -> tuple[dict[str, tuple[np.ndarray, CL.CMatrix]], dict[str, tuple[np.ndarray, CL.CMatrix]]]:
    q1 = {
        "I": (QA.GATES_1Q_NP["I"], QA.I2_CM),
        "X": (QA.GATES_1Q_NP["X"], QA.X_CM),
        "Y": (QA.GATES_1Q_NP["Y"], QA.Y_CM),
        "Z": (QA.GATES_1Q_NP["Z"], QA.Z_CM),
        "H": (QA.GATES_1Q_NP["H"], QA.H_CM),
        "S": (QA.GATES_1Q_NP["S"], QA.S_CM),
        "S†": (np.conj(QA.GATES_1Q_NP["S"].T), _SDAG_CM),
        "T": (QA.GATES_1Q_NP["T"], QA.T_CM),
        "T†": (np.conj(QA.GATES_1Q_NP["T"].T), _TDAG_CM),
    }
    q2 = {
        "I⊗I": (np.eye(4, dtype=np.complex128), CL.CMatrix.eye(4)),
        "CNOT_01": (QA.GATES_2Q_NP["CNOT_01"], QA.CNOT_01_CM),
        "CNOT_10": (QA.GATES_2Q_NP["CNOT_10"], QA.CNOT_10_CM),
        "CZ": (QA.GATES_2Q_NP["CZ"], QA.CZ_CM),
        "SWAP": (np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=np.complex128), _SWAP_CM),
        "CS": (np.diag([1.0, 1.0, 1.0, 1j]).astype(np.complex128), _CS_CM),
    }
    for nm in ("H", "X", "Z", "S"):
        q2[f"{nm}⊗I"] = (QA.GATES_2Q_NP[f"{nm}⊗I"], QA.GATES_2Q_CM[f"{nm}⊗I"])
        q2[f"I⊗{nm}"] = (QA.GATES_2Q_NP[f"I⊗{nm}"], QA.GATES_2Q_CM[f"I⊗{nm}"])
    for nm_pair in ("H⊗H", "X⊗X", "Z⊗Z"):
        q2[nm_pair] = (QA.GATES_2Q_NP[nm_pair], QA.GATES_2Q_CM[nm_pair])
    return q1, q2


def _mine_unitary_layer(
    gate_map: dict[str, tuple[np.ndarray, CL.CMatrix]],
    *,
    subfamily: str,
    max_depth: int,
    max_words: int,
    gen_names: tuple[str, ...],
) -> tuple[list[dict[str, Any]], int, int]:
    """Enumerate unitary gate words layer-by-layer and detect BOTH exact (`U = V`)
    and projective (`U ≡ e^{iφ} V`) quantum circuit identities."""
    dim = next(iter(gate_map.values()))[0].shape[0]
    ident = "I" if dim == 2 else "I⊗I"
    id_np, _ = gate_map[ident]

    reps: dict[bytes, tuple[str, ...]] = {QA._proj_hash(id_np): (ident,)}
    mats: dict[tuple[str, ...], np.ndarray] = {(ident,): id_np}
    frontier: list[tuple[str, ...]] = []
    for g in gen_names:
        mat, _ = gate_map[g]
        h = QA._proj_hash(mat)
        word = (g,)
        mats[word] = mat
        if h not in reps:
            reps[h] = word
            frontier.append(word)

    cands: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str]] = set()
    explored = 1 + len(gen_names)

    for depth in range(2, max_depth + 1):
        nxt: list[tuple[str, ...]] = []
        for w in frontier:
            if explored >= max_words:
                break
            wm = mats[w]
            for g in gen_names:
                if explored >= max_words:
                    break
                # Avoid trivial adjacent identity insertion
                if g == w[-1] and g in ("X", "Y", "Z", "H", "CNOT_01", "CNOT_10", "CZ", "SWAP", "H⊗I", "I⊗H", "H⊗H", "X⊗I", "I⊗X", "Z⊗I", "I⊗Z"):
                    # Keep depth=2 self-inverse law X*X=I, skip deeper immediate cancellations
                    if depth > 2:
                        continue
                if {g, w[-1]} in ({"S", "S†"}, {"T", "T†"}) and depth > 2:
                    continue
                nw = w + (g,)
                mat = wm @ gate_map[g][0]
                explored += 1
                h = QA._proj_hash(mat)
                if h in reps:
                    hit = reps[h]
                    # Check exact vs global-phase congruence
                    ref = mats[hit]
                    tr_ov = complex(np.trace(np.conj(ref.T) @ mat)) / dim
                    if abs(abs(tr_ov) - 1.0) > 1e-8:
                        continue
                    exact_diff = float(np.max(np.abs(mat - ref)))
                    is_exact = exact_diff < 1e-9
                    # Skip trivial commuting swap AB = BA? Wait: commuting vs anticommuting is informative!
                    # Filter only identity A*I already avoided.
                    lw = " * ".join(nw)
                    rw = " * ".join(hit)
                    npk = _norm_pair_key(lw, rw)
                    if lw != rw and npk not in seen_pairs:
                        seen_pairs.add(npk)
                        phase_str = "1" if is_exact else f"{tr_ov.real:+.4g}{tr_ov.imag:+.4g}j".replace("+0j", "").replace("-0j", "")
                        cands.append({
                            "subfamily": subfamily,
                            "lhs_words": nw,
                            "rhs_words": hit,
                            "lhs": lw,
                            "rhs": rw,
                            "exact_equality": is_exact,
                            "global_phase": phase_str,
                            "phase_complex": tr_ov,
                            "ops_cost": len(nw),
                        })
                else:
                    reps[h] = nw
                    mats[nw] = mat
                    nxt.append(nw)
        frontier = nxt
        if not frontier or explored >= max_words:
            break

    return cands, explored, len(reps)


def _synthesize_qft2_and_algos() -> list[dict[str, Any]]:
    return [asdict(a) for a in QA.discover_quantum_algorithms()]


def predict_quantum_identities(
    *,
    max_depth: int = 3,
    max_words: int = 750,
    verify_limit: int = 36,
    include_algorithms: bool = True,
) -> dict[str, Any]:
    """Layer predictor over 1-qubit & 2-qubit unitary gate notation (discovering exact
    and modulo-global-phase circuit identities) + automated algorithm synthesis."""
    t0 = time.time()
    q1, q2 = _gate_pools()

    c1, exp1, cls1 = _mine_unitary_layer(
        q1,
        subfamily="1Q_Clifford+T",
        max_depth=max(3, max_depth),
        max_words=max_words // 2,
        gen_names=("X", "Y", "Z", "H", "S", "S†", "T"),
    )
    c2, exp2, cls2 = _mine_unitary_layer(
        q2,
        subfamily="2Q_Stabilizer+SWAP",
        max_depth=min(3, max_depth),
        max_words=max_words,
        gen_names=("CNOT_01", "CNOT_10", "CZ", "H⊗I", "I⊗H", "H⊗H", "X⊗I", "I⊗Z", "SWAP"),
    )

    # Balance exact vs mod-U(1) global phase across 1Q and 2Q gates
    all_cands = c1 + c2
    all_cands.sort(key=lambda d: (-d["ops_cost"], d["subfamily"], not d["exact_equality"], d["lhs"]))
    chosen_q = _interleave_by_group(all_cands, lambda d: (d["subfamily"], d["exact_equality"]), verify_limit)

    verified = []
    for item in chosen_q:
        pool = q1 if item["subfamily"].startswith("1Q") else q2
        dim = 2 if item["subfamily"].startswith("1Q") else 4
        ul = CL.CMatrix.eye(dim)
        for g in item["lhs_words"]:
            ul = ul @ pool[g][1]
        ur = CL.CMatrix.eye(dim)
        for g in item["rhs_words"]:
            ur = ur @ pool[g][1]

        if item["exact_equality"]:
            cexprs = [ul.rows[i][j] - ur.rows[i][j] for i in range(dim) for j in range(dim) if not (ul.rows[i][j] - ur.rows[i][j]).is_zero]
        else:
            # Verify projective identity |Tr(U† V)/dim|^2 == 1 in 256-bit Arb
            ov = (ur.dagger() @ ul).trace()
            cexprs = [ov * ov.conj() - CL.CExpr(CL.O.const(dim * dim), CL.O.ZERO)]

        if not cexprs:
            max_err, gates = 0.0, 0
        else:
            balls, cp, _ = CL.evaluate_cexprs(cexprs, {}, prec=256)
            max_err = max(CL.ub(b) for b in balls)
            gates = sum(1 for i in cp.reach if cp.c.left[i] >= 0)

        if max_err < 1e-55:
            verified.append({
                "notation": "quantum",
                "subfamily": item["subfamily"],
                "alg_type": "Unitary(exact)" if item["exact_equality"] else "Unitary(mod U(1))",
                "lhs": item["lhs"],
                "rhs": item["rhs"],
                "exact_equality": item["exact_equality"],
                "global_phase": item["global_phase"],
                "ops_cost": item["ops_cost"],
                "arb_256b_passed": True,
                "arb_max_err": max_err,
                "eml_gates": gates,
            })

    algos = _synthesize_qft2_and_algos() if include_algorithms else []
    exact_count = sum(1 for x in verified if x["exact_equality"])
    return {
        "notation": "quantum",
        "max_depth": max_depth,
        "terms_explored": exp1 + exp2,
        "distinct_classes": cls1 + cls2,
        "raw_candidates": len(all_cands),
        "verified": verified,
        "exact_count": exact_count,
        "mod_phase_count": len(verified) - exact_count,
        "algorithms": algos,
        "seconds": round(time.time() - t0, 3),
    }


def predict_notation(
    notation: str = "all",
    *,
    max_ops: int = 2,
    verify_limit: int = 24,
    seed: int = 2026,
) -> dict[str, Any]:
    """Unified entry point running Clifford, Dirac Bra-Ket, and/or Quantum layer predictors."""
    key = notation.strip().lower()
    if key == "clifford":
        return predict_clifford_identities(max_ops=max(1, min(3, max_ops)), verify_limit=verify_limit, seed=seed)
    if key == "dirac":
        return predict_dirac_identities(max_ops=max(1, min(3, max_ops)), verify_limit=verify_limit, seed=seed)
    if key == "quantum":
        return predict_quantum_identities(max_depth=max(2, min(4, max_ops + 1)), verify_limit=verify_limit)
    if key == "all":
        t0 = time.time()
        cl = predict_clifford_identities(max_ops=max(1, min(3, max_ops)), verify_limit=verify_limit, seed=seed)
        dr = predict_dirac_identities(max_ops=max(1, min(3, max_ops)), verify_limit=verify_limit, seed=seed)
        qa = predict_quantum_identities(max_depth=max(2, min(4, max_ops + 1)), verify_limit=verify_limit)
        return {
            "notation": "all",
            "clifford": cl,
            "dirac": dr,
            "quantum": qa,
            "total_verified": len(cl["verified"]) + len(dr["verified"]) + len(qa["verified"]),
            "total_algorithms": len(qa["algorithms"]),
            "seconds": round(time.time() - t0, 3),
        }
    raise ValueError(f"Unknown notation {notation!r}. Choose one of: 'clifford', 'dirac', 'quantum', 'all'.")
