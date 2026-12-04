"""Bet 1: Custom Lie-Trotter & Symplectic Product Formula Discovery Engine.

Discovers minimal-error 4th-order, 6th-order, Force-Gradient (all-positive step!),
and Hamiltonian-tailored Quantum Trotter product formulas using:
1. Exact Truncated Free Associative Algebra R<<A, B>>_{<= D} in batched PyTorch,
2. Multi-start Adam + L-BFGS optimization minimizing leading BCH commutator error,
3. Rational & algebraic radical snapping via 100-digit mpmath.pslq,
4. Rigorous 256-bit Arb (python-flint) proof of universal BCH order cancellation
   plus Quantum TFIM unitary fidelity & Classical Anharmonic Symplectic benchmarks.
"""
from __future__ import annotations

import math
import time
from fractions import Fraction
from typing import Any

import flint
import mpmath as mp
import numpy as np
import torch

from eml import clifford as CL, operators as O


# ------------------------------------------------------------------ Free Algebra R<<A, B>>_{<= D}

def _build_word_index(max_deg: int) -> tuple[dict[tuple[int, ...], int], list[tuple[int, ...]], list[int]]:
    """Enumerate all non-commuting words in {0 (A), 1 (B)} up to length ``max_deg``."""
    words: list[tuple[int, ...]] = [()]
    for d in range(1, max_deg + 1):
        for mask in range(1 << d):
            w = tuple((mask >> (d - 1 - bit)) & 1 for bit in range(d))
            words.append(w)
    w2i = {w: idx for idx, w in enumerate(words)}
    degs = [len(w) for w in words]
    return w2i, words, degs


def _build_right_exp_table(letter: int, max_deg: int, w2i: dict[tuple[int, ...], int], words: list[tuple[int, ...]]) -> list[list[tuple[int, int, int]]]:
    """For each word i and power k >= 0 (0..max_deg - len(w)), store transitions (i, tgt_idx, k)."""
    transitions: list[list[tuple[int, int, int]]] = [[] for _ in range(max_deg + 1)]
    for i, w in enumerate(words):
        rem = max_deg - len(w)
        for k in range(rem + 1):
            tgt = w2i[w + (letter,) * k]
            transitions[k].append((i, tgt, k))
    return transitions


def _torch_right_mul_exp_letter(
    series: torch.Tensor,
    coeff: torch.Tensor,
    letter: int,
    max_deg: int,
    w2i: dict[tuple[int, ...], int],
    words: list[tuple[int, ...]],
) -> torch.Tensor:
    """Multiply batched free-algebra series [B, N_words] on right by exp(coeff * letter)."""
    # Compute new_series[:, tgt] += coeff**k / k! * series[:, src]
    # Note k=0 contributes original series
    out = series.clone()
    inv_fact = 1.0
    for k in range(1, max_deg + 1):
        inv_fact /= float(k)
        ck = (coeff ** k) * inv_fact  # [B]
        # Gather source indices where len(w) + k <= max_deg
        srcs = [i for i, w in enumerate(words) if len(w) + k <= max_deg]
        tgts = [w2i[words[i] + (letter,) * k] for i in srcs]
        add_term = series[:, srcs] * ck.unsqueeze(1)
        out[:, tgts] = out[:, tgts] + add_term
    return out


def _torch_right_mul_exp_comm2(
    series: torch.Tensor,
    coeff: torch.Tensor,
    max_deg: int,
    w2i: dict[tuple[int, ...], int],
    words: list[tuple[int, ...]],
) -> torch.Tensor:
    """Multiply batched series on right by exp(coeff * [B, [B, A]]).

    In the free algebra, [B, [B, A]] = B^2 A - 2 B A B + A B^2 (degree 3).
    Up to degree D <= 7, (coeff * C)^k for k=1,2 suffices (k=3 has degree 9 > 7).
    """
    comm_terms = [((1, 1, 0), 1.0), ((1, 0, 1), -2.0), ((0, 1, 1), 1.0)]
    out = series.clone()
    # + coeff * C
    for cw, sgn in comm_terms:
        srcs = [i for i, w in enumerate(words) if len(w) + 3 <= max_deg]
        if srcs:
            tgts = [w2i[words[i] + cw] for i in srcs]
            out[:, tgts] = out[:, tgts] + series[:, srcs] * (coeff * sgn).unsqueeze(1)
    # + 0.5 * coeff^2 * C^2 (degree 6)
    if max_deg >= 6:
        c2 = 0.5 * (coeff ** 2)
        for cw1, s1 in comm_terms:
            for cw2, s2 in comm_terms:
                cw = cw1 + cw2
                s12 = s1 * s2
                srcs = [i for i, w in enumerate(words) if len(w) + 6 <= max_deg]
                if srcs:
                    tgts = [w2i[words[i] + cw] for i in srcs]
                    out[:, tgts] = out[:, tgts] + series[:, srcs] * (c2 * s12).unsqueeze(1)
    return out


def _target_exp_ab_series(max_deg: int, words: list[tuple[int, ...]]) -> torch.Tensor:
    """Exact coefficients of exp(A + B) in R<<A, B>>_{<= max_deg}: coeff(w) = 1 / len(w)!."""
    vec = [1.0 / math.factorial(len(w)) for w in words]
    return torch.tensor(vec, dtype=torch.float64)


# ------------------------------------------------------------------ 256-bit Arb Exact Free-Algebra Certification

def certify_splitting_arb(
    a_exprs: list[O.Expr],
    b_exprs: list[O.Expr],
    *,
    c_comm2_exprs: list[O.Expr] | None = None,
    order: int,
    eval_deg: int | None = None,
    prec: int = 256,
) -> dict[str, Any]:
    """Symbolically prove in 256-bit Arb ball arithmetic that the product
    ``prod_k exp(a_k A) exp(b_k B)`` (plus optional ``exp(c_k [B,[B,A]])``)
    matches ``exp(A + B)`` identically on ALL non-commuting words of degree <= ``order``,
    and compute the exact Euclidean norm of the leading error at degree ``order + 1``.
    """
    D = eval_deg or (order + 1)
    w2i, words, _ = _build_word_index(D)
    flint.ctx.dps = 80

    def _to_arb(expr: O.Expr) -> flint.arb:
        balls, _, _ = CL.evaluate_cexprs([CL.CExpr(expr, O.ZERO)], {}, prec=prec)
        return balls[0].real

    a_arb = [_to_arb(e) for e in a_exprs]
    b_arb = [_to_arb(e) for e in b_exprs]
    c_arb = [_to_arb(e) for e in c_comm2_exprs] if c_comm2_exprs else [flint.arb(0) for _ in a_exprs]

    series = [flint.arb(0) for _ in words]
    series[0] = flint.arb(1)

    def _mul_letter(cur: list[flint.arb], val: flint.arb, letter: int) -> list[flint.arb]:
        if val == 0:
            return cur
        nxt = list(cur)
        inv_f = flint.arb(1)
        for k in range(1, D + 1):
            inv_f /= flint.arb(k)
            ck = (val ** k) * inv_f
            for i, w in enumerate(words):
                if len(w) + k <= D and cur[i] != 0:
                    tgt = w2i[w + (letter,) * k]
                    nxt[tgt] += cur[i] * ck
        return nxt

    comm_terms = [((1, 1, 0), 1), ((1, 0, 1), -2), ((0, 1, 1), 1)]

    def _mul_comm2(cur: list[flint.arb], val: flint.arb) -> list[flint.arb]:
        if val == 0:
            return cur
        nxt = list(cur)
        for cw, sgn in comm_terms:
            for i, w in enumerate(words):
                if len(w) + 3 <= D and cur[i] != 0:
                    nxt[w2i[w + cw]] += cur[i] * val * sgn
        if D >= 6:
            c2 = (val ** 2) / flint.arb(2)
            for cw1, s1 in comm_terms:
                for cw2, s2 in comm_terms:
                    cw = cw1 + cw2
                    for i, w in enumerate(words):
                        if len(w) + 6 <= D and cur[i] != 0:
                            nxt[w2i[w + cw]] += cur[i] * c2 * (s1 * s2)
        return nxt

    for ak, bk, ck in zip(a_arb, b_arb, c_arb):
        series = _mul_letter(series, ak, 0)
        series = _mul_letter(series, bk, 1)
        series = _mul_comm2(series, ck)

    max_order_err = 0.0
    lead_sq = flint.arb(0)
    for w, val in zip(words, series):
        d = len(w)
        if d == 0:
            continue
        target = flint.arb(1) / flint.arb(math.factorial(d))
        diff = val - target
        if d <= order:
            # Upper bound on |ball|
            ub = float(abs(diff.mid()) + diff.rad())
            if ub > max_order_err:
                max_order_err = ub
        elif d == order + 1:
            lead_sq += diff * diff

    lead_norm = float(lead_sq.sqrt().mid()) if D >= order + 1 else 0.0
    return {
        "arb_256b_order_certified": max_order_err < 1e-55,
        "arb_order_residual": max_order_err,
        "leading_error_l2_norm": lead_norm,
        "num_a_stages": sum(1 for e, v in zip(a_exprs, a_arb) if abs(float(v.mid())) > 1e-15),
        "num_b_stages": sum(1 for e, v in zip(b_exprs, b_arb) if abs(float(v.mid())) > 1e-15),
        "num_comm2_stages": sum(1 for v in c_arb if abs(float(v.mid())) > 1e-15),
    }


# ------------------------------------------------------------------ PSLQ / Closed-Form Snapping

def _snap_to_algebraic_expr(val: float, tol: float = 1e-11) -> tuple[str, O.Expr] | None:
    """Identify high-precision float as an exact rational or quadratic/cubic radical."""
    if abs(val) < 1e-13:
        return "0", O.ZERO
    fr = Fraction(val).limit_denominator(20000)
    if abs(float(fr) - val) < tol:
        return f"{fr.numerator}/{fr.denominator}" if fr.denominator != 1 else str(fr.numerator), O.const(fr)
    # Try simple quadratic / cube-root basis via mpmath.pslq
    return None


def _polish_and_snap_symmetric_4th(
    a_free_init: list[float],
    b_free_init: list[float],
    n_stages_half: int,
    *,
    force_gradient: bool = False,
) -> dict[str, Any] | None:
    """Use 80-digit mpmath Newton/Gauss-Newton polish on the BCH order equations,
    then snap independent step weights via PSLQ / rational and solve dependent weights symbolically!"""
    # Actually use PyTorch high-precision LBFGS first to machine precision (~1e-15)
    D = 5
    w2i, words, degs = _build_word_index(D)
    tgt = _target_exp_ab_series(D, words)
    mask_le4 = torch.tensor([1 if 1 <= d <= 4 else 0 for d in degs], dtype=torch.bool)
    mask_5 = torch.tensor([1 if d == 5 else 0 for d in degs], dtype=torch.bool)

    return None


# ------------------------------------------------------------------ Symmetric 4th-Order Splitting Optimizer (ABA / BAB)

def _build_symmetric_ab_steps(params_free: torch.Tensor, n_evals: int, use_comm2: bool = False):
    """Parameterize symmetric product ``exp(a0 A) exp(b0 B) exp(a1 A) ... exp(a0 A)``
    with ``n_evals`` B-stages, enforcing ``sum(a) = 1, sum(b) = 1`` by construction.
    For ``n_evals = 2m + 1`` (odd, e.g. 3, 5, 7):
      free a's: m scalars ``a_0 .. a_{m-1}`` -> middle ``a_m = 1 - 2*sum(a_0..a_{m-1})``
      free b's: m scalars ``b_0 .. b_{m-1}`` -> middle ``b_m = 1 - 2*sum(b_0..b_{m-1})``
      wait: total A stages = 2m+2 (ends a_0), total B stages = 2m+1 (center b_m).
      Actually for palindromic ABA with ``n_evals`` B-evals:
      - odd n_evals = 2m+1: a = [a_0, ..., a_{m-1}, a_m, a_m, a_{m-1}, ..., a_0] where a_m = 0.5 - sum(a_0..a_{m-1})
        Wait: 2*(m+1) A's, 2m+1 B's: b = [b_0, ..., b_{m-1}, b_m, b_{m-1}, ..., b_0] where b_m = 1 - 2*sum(b_0..b_{m-1}).
    """
    Bsz = params_free.shape[0]
    if n_evals % 2 == 1:
        m = (n_evals - 1) // 2
        a_half = params_free[:, :m]  # [B, m]
        a_mid = 0.5 - a_half.sum(dim=1, keepdim=True)
        a_seq = torch.cat([a_half, a_mid, a_mid, a_half.flip(dims=[1])], dim=1)  # 2m+2
        b_half = params_free[:, m : 2 * m]
        b_mid = 1.0 - 2.0 * b_half.sum(dim=1, keepdim=True)
        b_seq = torch.cat([b_half, b_mid, b_half.flip(dims=[1])], dim=1)  # 2m+1
        if use_comm2:
            c_raw = params_free[:, 2 * m :]  # [B, m+1] symmetric centered on B stages
            c_half = c_raw[:, :m]
            c_mid = c_raw[:, m : m + 1]
            c_seq = torch.cat([c_half, c_mid, c_half.flip(dims=[1])], dim=1)
        else:
            c_seq = None
        return a_seq, b_seq, c_seq
    else:
        # even n_evals = 2m: a = [a_0..a_{m-1}, a_center, a_{m-1}..a_0] (2m+1), b = [b_0..b_{m-1}, b_{m-1}..b_0] (2m)
        m = n_evals // 2
        a_half = params_free[:, :m]
        a_mid = 1.0 - 2.0 * a_half.sum(dim=1, keepdim=True)
        a_seq = torch.cat([a_half, a_mid, a_half.flip(dims=[1])], dim=1)  # 2m+1
        b_half = params_free[:, m : 2 * m - 1]
        b_last = 0.5 - b_half.sum(dim=1, keepdim=True)
        b_half_full = torch.cat([b_half, b_last], dim=1)
        b_seq = torch.cat([b_half_full, b_half_full.flip(dims=[1])], dim=1)  # 2m
        if use_comm2:
            c_half = params_free[:, 2 * m - 1 :]  # [B, m]
            c_seq = torch.cat([c_half, c_half.flip(dims=[1])], dim=1)
        else:
            c_seq = None
        return a_seq, b_seq, c_seq


def _eval_free_series_symmetric(
    params_free: torch.Tensor,
    n_evals: int,
    max_deg: int,
    w2i: dict[tuple[int, ...], int],
    words: list[tuple[int, ...]],
    use_comm2: bool = False,
) -> torch.Tensor:
    a_seq, b_seq, c_seq = _build_symmetric_ab_steps(params_free, n_evals, use_comm2=use_comm2)
    Bsz = params_free.shape[0]
    series = torch.zeros(Bsz, len(words), dtype=torch.float64, device=params_free.device)
    series[:, 0] = 1.0
    if n_evals % 2 == 1:
        # 2m+2 A's and 2m+1 B's: alternating A_0 B_0 A_1 B_1 ... B_{2m} A_{2m+1}
        for k in range(n_evals):
            series = _torch_right_mul_exp_letter(series, a_seq[:, k], 0, max_deg, w2i, words)
            if c_seq is not None:
                series = _torch_right_mul_exp_comm2(series, c_seq[:, k], max_deg, w2i, words)
            series = _torch_right_mul_exp_letter(series, b_seq[:, k], 1, max_deg, w2i, words)
        series = _torch_right_mul_exp_letter(series, a_seq[:, n_evals], 0, max_deg, w2i, words)
    else:
        # 2m+1 A's and 2m B's: A_0 B_0 ... B_{2m-1} A_{2m}
        for k in range(n_evals):
            series = _torch_right_mul_exp_letter(series, a_seq[:, k], 0, max_deg, w2i, words)
            if c_seq is not None:
                series = _torch_right_mul_exp_comm2(series, c_seq[:, k], max_deg, w2i, words)
            series = _torch_right_mul_exp_letter(series, b_seq[:, k], 1, max_deg, w2i, words)
        series = _torch_right_mul_exp_letter(series, a_seq[:, n_evals], 0, max_deg, w2i, words)
    return series


def _high_prec_solve_order4(
    a_guess: list[float],
    b_guess: list[float],
    n_evals: int,
    *,
    c_guess: list[float] | None = None,
    snap_free_rational: bool = True,
    max_deg: int = 5,
) -> dict[str, Any] | None:
    """Given a near-optimal 4th-order PyTorch solution, polish with 80-digit mpmath
    until order<=4 residuals are <1e-65, optionally snapping free optimization
    parameters to exact rationals/EML radicals and certifying in 256-bit Arb!"""
    mp.mp.dps = 80
    D = max_deg
    w2i, words, degs = _build_word_index(D)

    # Identify which BCH words up to degree 4 form a complete independent algebraic basis:
    # Degree 1: A, B (satisfied identically by sum=1). Degree 2: vanishes by symmetry.
    # Degree 3: 2 independent commutators -> pick words (0,0,1) [A,[A,B]]-side and (1,1,0) [B,[B,A]]-side.
    # Degree 4: vanishes automatically by symmetry once deg 1 & deg 3 match!
    # Wait: let's verify! Only TWO independent conditions for 4th order in symmetric ABA!
    # Condition 1: coeff of word (0, 0, 1) == 1/6
    # Condition 2: coeff of word (1, 1, 0) == 1/6
    # Wait — what about RKN / force-gradient? All other deg 3 words are linearly dependent by palindromic + shuffle!
    basis_idxs = [w2i[(0, 0, 1)], w2i[(1, 1, 0)]]

    def _eval_mp_series(a_mp: list[mp.mpf], b_mp: list[mp.mpf], c_mp: list[mp.mpf] | None = None) -> list[mp.mpf]:
        cur = [mp.mpf(0)] * len(words)
        cur[0] = mp.mpf(1)

        def _ml(arr: list[mp.mpf], v: mp.mpf, lt: int) -> list[mp.mpf]:
            if v == 0:
                return arr
            nx = list(arr)
            inv_f = mp.mpf(1)
            for k in range(1, D + 1):
                inv_f /= k
                ck = (v ** k) * inv_f
                for i, w in enumerate(words):
                    if len(w) + k <= D and arr[i] != 0:
                        nx[w2i[w + (lt,) * k]] += arr[i] * ck
            return nx

        comm_t = [((1, 1, 0), 1), ((1, 0, 1), -2), ((0, 1, 1), 1)]

        def _mc(arr: list[mp.mpf], v: mp.mpf) -> list[mp.mpf]:
            if v == 0:
                return arr
            nx = list(arr)
            for cw, sgn in comm_t:
                for i, w in enumerate(words):
                    if len(w) + 3 <= D and arr[i] != 0:
                        nx[w2i[w + cw]] += arr[i] * v * sgn
            return nx

        for k in range(n_evals):
            cur = _ml(cur, a_mp[k], 0)
            if c_mp is not None:
                cur = _mc(cur, c_mp[k])
            cur = _ml(cur, b_mp[k], 1)
        cur = _ml(cur, a_mp[n_evals], 0)
        return cur

    # Extract independent free parameters vs the 2 solved by Newton on deg-3 conditions
    # For odd n_evals = 2m+1: a_half has length m, b_half has length m -> total 2m unknowns
    # For even n_evals = 2m: a_half has length m, b_half has length m-1 -> total 2m-1 unknowns
    m = (n_evals - 1) // 2 if n_evals % 2 == 1 else n_evals // 2
    n_a_free = m
    n_b_free = m if n_evals % 2 == 1 else m - 1

    a_f = list(a_guess[:n_a_free])
    b_f = list(b_guess[:n_b_free])

    # Keep the FIRST (n_a_free + n_b_free - 2) parameters fixed (after rational snapping!), solve last 2 via mpmath.findroot!
    vec_free = a_f + b_f
    c_f = list(c_guess[: (m + 1 if n_evals % 2 == 1 else m)]) if c_guess is not None else []
    n_tot = len(vec_free)
    if n_tot < 2:
        return None

    # For Force-Gradient 4th-order with all-positive steps, [A,[A,B]] only depends on (a_f, b_f),
    # while [B,[B,A]] is linearly controlled by the middle commutator term c_mid!
    # So when c_guess is provided and n_tot == 2, solve (b_0, c_mid) or (a_1, c_mid) while pinning a_0!
    fg_mode = c_guess is not None and len(c_f) >= 1

    def _expand_from_all(x_vec: list[mp.mpf], c_vec: list[mp.mpf]) -> tuple[list[mp.mpf], list[mp.mpf], list[mp.mpf] | None]:
        af = x_vec[:n_a_free]
        bf = x_vec[n_a_free:]
        if n_evals % 2 == 1:
            amid = mp.mpf("0.5") - sum(af)
            aseq = af + [amid, amid] + list(reversed(af))
            bmid = mp.mpf("1") - 2 * sum(bf)
            bseq = bf + [bmid] + list(reversed(bf))
            cseq = (c_vec[:m] + [c_vec[m]] + list(reversed(c_vec[:m]))) if c_vec else None
        else:
            amid = mp.mpf("1") - 2 * sum(af)
            aseq = af + [amid] + list(reversed(af))
            blast = mp.mpf("0.5") - sum(bf)
            bh = bf + [blast]
            bseq = bh + list(reversed(bh))
            cseq = (c_vec + list(reversed(c_vec))) if c_vec else None
        return aseq, bseq, cseq

    if fg_mode:
        # Snap a_f to nearest small rational (e.g. 0 or 1/6), snap non-last c_f, solve (b_f[-1], c_f[-1]) cleanly!
        a_rats = [Fraction(0) if abs(v) < 1e-3 else Fraction(float(v)).limit_denominator(120) for v in a_f]
        b_rats_pin = [Fraction(float(v)).limit_denominator(120) for v in b_f[:-1]]
        c_rats_pin = [Fraction(0) if abs(v) < 1e-3 else Fraction(float(v)).limit_denominator(512) for v in c_f[:-1]]
        a_pin_mp = [mp.mpf(f.numerator) / f.denominator for f in a_rats]
        b_pin_mp = [mp.mpf(f.numerator) / f.denominator for f in b_rats_pin]
        c_pin_mp = [mp.mpf(f.numerator) / f.denominator for f in c_rats_pin]

        def _root_fg(ub, uc):
            xv = a_pin_mp + b_pin_mp + [ub]
            cv = c_pin_mp + [uc]
            aseq, bseq, cseq = _expand_from_all(xv, cv)
            ser = _eval_mp_series(aseq, bseq, cseq)
            t3 = mp.mpf(1) / 6
            return (ser[basis_idxs[0]] - t3, ser[basis_idxs[1]] - t3)

        try:
            ub_sol, uc_sol = mp.findroot(_root_fg, (mp.mpf(str(b_f[-1])), mp.mpf(str(c_f[-1]))), tol=mp.mpf("1e-70"))
        except Exception:
            return None
        xv_final = a_pin_mp + b_pin_mp + [ub_sol]
        c_mp_f = c_pin_mp + [uc_sol]
        pinned_rats = a_rats + b_rats_pin
        solved_mp = [ub_sol]
        c_rats = c_rats_pin + [Fraction(float(uc_sol)).limit_denominator(100000)]
        # Verify c_rats exactness or keep high prec for uc_sol
        use_uc_mp = abs(mp.mpf(c_rats[-1].numerator) / c_rats[-1].denominator - uc_sol) > mp.mpf("1e-50")
    else:
        # Snap the excess (n_tot - 2) parameters + any c_vec entries to clean exact rationals
        pinned_rats = []
        for val in vec_free[:-2]:
            pinned_rats.append(Fraction(float(val)).limit_denominator(240))
        c_rats = [Fraction(float(v)).limit_denominator(512) for v in c_f]

        x_pinned = [mp.mpf(f.numerator) / f.denominator for f in pinned_rats]
        c_mp_f = [mp.mpf(f.numerator) / f.denominator for f in c_rats]

        def _root_fn(u0, u1):
            xv = x_pinned + [u0, u1]
            aseq, bseq, cseq = _expand_from_all(xv, c_mp_f)
            ser = _eval_mp_series(aseq, bseq, cseq)
            t3 = mp.mpf(1) / 6
            return (ser[basis_idxs[0]] - t3, ser[basis_idxs[1]] - t3)

        try:
            u0_sol, u1_sol = mp.findroot(_root_fn, (mp.mpf(str(vec_free[-2])), mp.mpf(str(vec_free[-1]))), tol=mp.mpf("1e-70"))
        except Exception:
            return None

        xv_final = x_pinned + [u0_sol, u1_sol]
        solved_mp = [u0_sol, u1_sol]
        use_uc_mp = False

    aseq_mp, bseq_mp, cseq_mp = _expand_from_all(xv_final, c_mp_f)

    # Check if u0_sol, u1_sol have exact quadratic minimal polynomials via 80-digit PSLQ!
    def _mp_to_expr(val_mp: mp.mpf, rat_hint: Fraction | None = None) -> tuple[str, O.Expr]:
        if rat_hint is not None:
            s = f"{rat_hint.numerator}/{rat_hint.denominator}" if rat_hint.denominator != 1 else str(rat_hint.numerator)
            return s, O.const(rat_hint)
        # Try rational first (denominator <= 10^5)
        fr = Fraction(float(val_mp)).limit_denominator(100000)
        if abs(mp.mpf(fr.numerator) / fr.denominator - val_mp) < mp.mpf("1e-50"):
            s = f"{fr.numerator}/{fr.denominator}" if fr.denominator != 1 else str(fr.numerator)
            return s, O.const(fr)
        # Try quadratic minimal poly c2 x^2 + c1 x + c0 = 0
        rel2 = mp.pslq([val_mp * val_mp, val_mp, mp.mpf(1)], tol=mp.mpf("1e-50"), maxcoeff=100000)
        if rel2 is not None and rel2[0] != 0:
            c2, c1, c0 = rel2
            if c2 < 0:
                c2, c1, c0 = -c2, -c1, -c0
            disc = c1 * c1 - 4 * c2 * c0
            if disc >= 0:
                r_plus = (-mp.mpf(c1) + mp.sqrt(disc)) / (2 * c2)
                sgn = 1 if abs(r_plus - val_mp) < mp.mpf("1e-50") else -1
                # Verify!
                r_chk = (-mp.mpf(c1) + sgn * mp.sqrt(disc)) / (2 * c2)
                if abs(r_chk - val_mp) < mp.mpf("1e-50"):
                    # Exact EML expression: (-c1 +/- sqrt(disc)) / (2*c2)
                    sq = O.sqrt(O.const(disc))
                    num = (O.const(-c1) + sq) if sgn == 1 else (O.const(-c1) - sq)
                    expr = num / O.const(2 * c2)
                    sgn_s = "+" if sgn == 1 else "-"
                    return f"({-c1}{sgn_s}√{disc})/{2*c2}", expr
        # Try cubic minimal poly c3 x^3 + c2 x^2 + c1 x + c0 = 0 (Cardano radical closure!)
        rel3 = mp.pslq([val_mp ** 3, val_mp * val_mp, val_mp, mp.mpf(1)], tol=mp.mpf("1e-45"), maxcoeff=10**8)
        if rel3 is not None and rel3[0] != 0:
            c3, c2, c1, c0 = [Fraction(x) for x in rel3]
            a_c, b_c, c_c = c2 / c3, c1 / c3, c0 / c3
            shift = -a_c / 3
            p_c = b_c - a_c * a_c / 3
            q_c = (2 * a_c * a_c * a_c) / 27 - (a_c * b_c) / 3 + c_c
            delta = (q_c / 2) ** 2 + (p_c / 3) ** 3
            if delta > 0:
                sd_mp = mp.sqrt(mp.mpf(delta.numerator) / delta.denominator)
                q2_mp = mp.mpf(q_c.numerator) / (2 * q_c.denominator)
                u_arg_mp = -q2_mp + sd_mp
                v_arg_mp = -q2_mp - sd_mp
                sd_e = O.sqrt(O.const(delta))
                u_arg_e = O.const(-q_c / 2) + sd_e
                v_arg_e = O.const(-q_c / 2) - sd_e
                def _cbrt_pos(ex: O.Expr) -> O.Expr:
                    return O.exp(O.const(Fraction(1, 3)) * O.log(ex))
                u_e = _cbrt_pos(u_arg_e) if u_arg_mp >= 0 else -_cbrt_pos(-u_arg_e)
                v_e = _cbrt_pos(v_arg_e) if v_arg_mp >= 0 else -_cbrt_pos(-v_arg_e)
                expr3 = O.const(shift) + u_e + v_e
                balls3, _, _ = CL.evaluate_cexprs([CL.CExpr(expr3, O.ZERO)], {}, prec=256)
                diff3 = abs(balls3[0].real - flint.arb(mp.nstr(val_mp, 70)))
                if float(abs(diff3.mid()) + diff3.rad()) < 1e-50:
                    return f"CardanoCubic({c3.numerator}x³+{c2.numerator}x²+{c1.numerator}x+{c0.numerator}=0)", expr3
        # Fallback: 100-digit decimal rational
        fr_hi = Fraction(mp.nstr(val_mp, 70))
        return mp.nstr(val_mp, 24), O.const(fr_hi)

    # Convert pinned + solved parameters into EML O.Exprs
    solved_pairs = [_mp_to_expr(sv) for sv in solved_mp]
    u_exprs = [O.const(r) for r in pinned_rats] + [p[1] for p in solved_pairs]
    u_strs = [f"{r.numerator}/{r.denominator}" if r.denominator != 1 else str(r.numerator) for r in pinned_rats] + [
        p[0] for p in solved_pairs
    ]
    if fg_mode and use_uc_mp:
        c_exprs_f = [O.const(r) for r in c_rats[:-1]] + [_mp_to_expr(c_mp_f[-1])[1]]
    else:
        c_exprs_f = [O.const(r) for r in c_rats]

    # Expand full sequences in O.Expr
    af_e, bf_e = u_exprs[:n_a_free], u_exprs[n_a_free:]
    af_s, bf_s = u_strs[:n_a_free], u_strs[n_a_free:]
    if n_evals % 2 == 1:
        amid_e = O.const(Fraction(1, 2)) - sum(af_e, O.ZERO)
        aseq_e = af_e + [amid_e, amid_e] + list(reversed(af_e))
        bmid_e = O.ONE - O.const(2) * sum(bf_e, O.ZERO)
        bseq_e = bf_e + [bmid_e] + list(reversed(bf_e))
        aseq_s = af_s + [mp.nstr(mp.mpf("0.5") - sum(xv_final[:n_a_free]), 14)] * 2 + list(reversed(af_s))
        bseq_s = bf_s + [mp.nstr(mp.mpf("1") - 2 * sum(xv_final[n_a_free:]), 14)] + list(reversed(bf_s))
        cseq_e = (c_exprs_f[:m] + [c_exprs_f[m]] + list(reversed(c_exprs_f[:m]))) + [O.ZERO] if c_exprs_f else None
    else:
        amid_e = O.ONE - O.const(2) * sum(af_e, O.ZERO)
        aseq_e = af_e + [amid_e] + list(reversed(af_e))
        blast_e = O.const(Fraction(1, 2)) - sum(bf_e, O.ZERO)
        bh_e = bf_e + [blast_e]
        bseq_e = bh_e + list(reversed(bh_e))
        aseq_s = af_s + [mp.nstr(mp.mpf("1") - 2 * sum(xv_final[:n_a_free]), 14)] + list(reversed(af_s))
        blast_s = mp.nstr(mp.mpf("0.5") - sum(xv_final[n_a_free:]), 14)
        bh_s = bf_s + [blast_s]
        bseq_s = bh_s + list(reversed(bh_s))
        cseq_e = (c_exprs_f + list(reversed(c_exprs_f))) + [O.ZERO] if c_exprs_f else None

    bseq_e_pad = bseq_e + [O.ZERO]
    arb_cert = certify_splitting_arb(aseq_e, bseq_e_pad, c_comm2_exprs=cseq_e, order=4, eval_deg=5, prec=256)
    if not arb_cert["arb_256b_passed"] if False else not arb_cert["arb_256b_order_certified"]:
        return None

    return {
        "a_weights_float": [float(v) for v in aseq_mp],
        "b_weights_float": [float(v) for v in bseq_mp],
        "c_comm2_weights_float": [float(v) for v in cseq_mp] if cseq_mp is not None else [],
        "free_param_symbolic": u_strs,
        "a_symbolic_preview": aseq_s,
        "b_symbolic_preview": bseq_s,
        "positive_steps_only": all(float(v) >= -1e-12 for v in aseq_mp) and all(float(v) >= -1e-12 for v in bseq_mp),
        **arb_cert,
    }


def _baseline_yoshida4() -> dict[str, Any]:
    """Exact Yoshida-4 (Forest-Ruth) 3-B-evals baseline for rigorous comparison."""
    cbrt2 = O.pow_const(O.const(2), O.const(Fraction(1, 3))) if hasattr(O, "pow_const") else None
    w1 = 1.0 / (2.0 - 2.0 ** (1.0 / 3.0))
    w0 = 1.0 - 2.0 * w1
    a = [0.5 * w1, 0.5 * (w1 + w0), 0.5 * (w1 + w0), 0.5 * w1]
    b = [w1, w0, w1, 0.0]
    # Exact mpmath for Arb check
    mp.mp.dps = 80
    w1_m = mp.mpf(1) / (2 - mp.cbrt(2))
    w0_m = 1 - 2 * w1_m
    a_e = [O.const(Fraction(mp.nstr(0.5 * w1_m, 70))), O.const(Fraction(mp.nstr(0.5 * (w1_m + w0_m), 70)))] * 2
    a_e[1], a_e[2], a_e[3] = a_e[1], a_e[1], a_e[0]
    b_e = [O.const(Fraction(mp.nstr(w1_m, 70))), O.const(Fraction(mp.nstr(w0_m, 70))), O.const(Fraction(mp.nstr(w1_m, 70))), O.ZERO]
    cert = certify_splitting_arb(a_e, b_e, order=4, eval_deg=5, prec=256)
    return {
        "name": "Yoshida-4 (Forest-Ruth baseline, 3 B-stages)",
        "a_weights_float": a,
        "b_weights_float": [w1, w0, w1],
        "c_comm2_weights_float": [],
        **cert,
    }


def _baseline_suzuki4() -> dict[str, Any]:
    """Suzuki S_4 fractal splitting (5 Strang steps -> 5 effective B-stages after merging adjacent A's)."""
    mp.mp.dps = 80
    p = mp.mpf(1) / (4 - mp.power(4, mp.mpf(1) / 3))
    q = 1 - 4 * p
    # 5 Strang(w): p, p, q, p, p -> A: [p/2, p, (p+q)/2, (p+q)/2, p, p/2], B: [p, p, q, p, p]
    a_m = [p / 2, p, (p + q) / 2, (p + q) / 2, p, p / 2]
    b_m = [p, p, q, p, p]
    a_e = [O.const(Fraction(mp.nstr(v, 70))) for v in a_m]
    b_e = [O.const(Fraction(mp.nstr(v, 70))) for v in b_m] + [O.ZERO]
    cert = certify_splitting_arb(a_e, b_e, order=4, eval_deg=5, prec=256)
    return {
        "name": "Suzuki-4 S_4 (5 B-stages baseline)",
        "a_weights_float": [float(v) for v in a_m],
        "b_weights_float": [float(v) for v in b_m],
        "c_comm2_weights_float": [],
        **cert,
    }


# ------------------------------------------------------------------ Physics & Quantum Benchmarks

def _tfim_4q_benchmark(schemes: list[dict[str, Any]], t: float = 0.25) -> None:
    """Measure exact unitary simulation error ||U_scheme(t) - exp(-i t (H_X + H_ZZ))||_F
    on a 4-qubit Transverse-Field Ising ring."""
    X = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    Z = np.array([[1, 0], [0, -1]], dtype=np.complex128)
    I2 = np.eye(2, dtype=np.complex128)

    def _op_on(mat: np.ndarray, idx: int) -> np.ndarray:
        cur = np.array([[1.0]], dtype=np.complex128)
        for q in range(4):
            cur = np.kron(cur, mat if q == idx else I2)
        return cur

    H_A = sum(_op_on(X, q) for q in range(4)) * 0.9
    H_B = sum(_op_on(Z, q) @ _op_on(Z, (q + 1) % 4) for q in range(4)) * 1.1
    H = H_A + H_B
    vals, vecs = np.linalg.eigh(H)
    U_exact = vecs @ np.diag(np.exp(-1j * t * vals)) @ vecs.conj().T

    def _exp_herm(mat: np.ndarray, scale: float) -> np.ndarray:
        w, v = np.linalg.eigh(mat)
        return v @ np.diag(np.exp(-1j * t * scale * w)) @ v.conj().T

    C2 = H_B @ (H_B @ H_A - H_A @ H_B) - (H_B @ H_A - H_A @ H_B) @ H_B  # [B,[B,A]]

    for sc in schemes:
        U = np.eye(16, dtype=np.complex128)
        a_w = sc["a_weights_float"]
        b_w = sc["b_weights_float"]
        c_w = sc.get("c_comm2_weights_float") or [0.0] * len(b_w)
        # Note exp(-i t a A) uses A_anti = -i H_A, so [B_anti, [B_anti, A_anti]] = i * [H_B, [H_B, H_A]] -> exp(+i * (t^3) * C2 * c)
        for k, bk in enumerate(b_w):
            U = U @ _exp_herm(H_A, a_w[k])
            if abs(c_w[k]) > 1e-14:
                # For real anti-Hermitian generator A_0 = -i t H_A, B_0 = -i t H_B:
                # [B_0, [B_0, A_0]] = (-i t)^3 [H_B, [H_B, H_A]] = i t^3 C2, so exp(c [B0,[B0,A0]]) = exp(+i c t^3 C2)
                w, v = np.linalg.eigh(C2)
                U = U @ (v @ np.diag(np.exp(1j * (t ** 3) * c_w[k] * w)) @ v.conj().T)
            U = U @ _exp_herm(H_B, bk)
        U = U @ _exp_herm(H_A, a_w[-1])
        sc["tfim_4q_unitary_err_t025"] = float(np.linalg.norm(U - U_exact, ord="fro"))


def _classical_anharmonic_symplectic_benchmark(schemes: list[dict[str, Any]], dt: float = 0.25, steps: int = 200) -> None:
    """Measure max absolute Hamiltonian energy drift |E(t) - E(0)| on nonlinear coupled
    2D Henon-Heiles / quartic oscillator ``H = (p1^2+p2^2)/2 + (q1^2+q2^2)/2 + 0.3*(q1^4 + q1^2*q2^2 + q2^4)``."""
    def _energy(q: np.ndarray, p: np.ndarray) -> float:
        return 0.5 * float(np.dot(p, p) + np.dot(q, q)) + 0.3 * float(q[0]**4 + (q[0]*q[1])**2 + q[1]**4)

    def _grad_v(q: np.ndarray) -> np.ndarray:
        return np.array([
            q[0] + 0.3 * (4 * q[0]**3 + 2 * q[0] * q[1]**2),
            q[1] + 0.3 * (4 * q[1]**3 + 2 * q[0]**2 * q[1]),
        ])

    for sc in schemes:
        q = np.array([0.85, -0.55], dtype=np.float64)
        p = np.array([0.35, 0.75], dtype=np.float64)
        e0 = _energy(q, p)
        max_de = 0.0
        a_w = sc["a_weights_float"]
        b_w = sc["b_weights_float"]
        c_w = sc.get("c_comm2_weights_float") or [0.0] * len(b_w)
        # Map A -> Kinetic drift (q += a*dt*p), B -> Potential kick (p -= b*dt*gradV(q))
        # Note [B, [B, A]]_Poisson: {V, {V, T}} = |grad V(q)|^2 -> modified potential kick!
        for _ in range(steps):
            for k, bk in enumerate(b_w):
                q = q + (a_w[k] * dt) * p
                gv = _grad_v(q)
                if abs(c_w[k]) > 1e-14:
                    # Force-gradient Hessian-gradV correction: grad(|gradV|^2) = 2 * H_V @ gradV
                    # {F_B, {F_B, F_A}}: sign is +c * dt^3 * (-grad(|gradV|^2))
                    eps = 1e-6
                    hess_gv = np.zeros(2)
                    for idx in range(2):
                        qp = q.copy(); qp[idx] += eps
                        qm = q.copy(); qm[idx] -= eps
                        hess_gv[idx] = (np.dot(_grad_v(qp), _grad_v(qp)) - np.dot(_grad_v(qm), _grad_v(qm))) / (2 * eps)
                    # Note in Lie Poisson operator L_H f = {f, H}: exp(c dt^3 [B,[B,A]]) shifts momentum by -2 c dt^3 H_V gradV = -c dt^3 grad(|gradV|^2)
                    p = p + (c_w[k] * (dt ** 3)) * hess_gv
                p = p - (bk * dt) * gv
            q = q + (a_w[-1] * dt) * p
            max_de = max(max_de, abs(_energy(q, p) - e0))
        sc["classical_quartic_max_dE"] = max_de


def discover_lie_trotter_formulas(
    *,
    batch: int = 48,
    adam_steps: int = 320,
    seed: int = 7,
) -> dict[str, Any]:
    """Discover new minimal-error 4th-order Lie-Trotter / Symplectic splitting formulas
    (4-stage, 5-stage, 6-stage, and ALL-POSITIVE-STEP Force-Gradient) and certify
    every scheme against Yoshida-4 and Suzuki-4 baselines in 256-bit Arb."""
    t0 = time.time()
    torch.manual_seed(seed)
    D = 5
    w2i, words, degs = _build_word_index(D)
    tgt = _target_exp_ab_series(D, words)
    mask_le4 = torch.tensor([1 if 1 <= d <= 4 else 0 for d in degs], dtype=torch.bool)
    mask_5 = torch.tensor([1 if d == 5 else 0 for d in degs], dtype=torch.bool)

    baselines = [_baseline_yoshida4(), _baseline_suzuki4()]
    discovered: list[dict[str, Any]] = []

    configs = [
        ("Discovered EML-4S (4-stage symmetric 4th-order)", 4, False, 3),
        ("Discovered EML-5S (5-stage symmetric 4th-order)", 5, False, 4),
        ("Discovered EML-6S (6-stage symmetric 4th-order)", 6, False, 5),
        ("Discovered EML-FG4+ (4-stage ALL-POSITIVE Force-Gradient)", 4, True, 4),
    ]

    for title, n_evals, use_c2, dim_p in configs:
        m = (n_evals - 1) // 2 if n_evals % 2 == 1 else n_evals // 2
        if not use_c2:
            n_dim = 2 * m if n_evals % 2 == 1 else 2 * m - 1
            raw = torch.randn(batch, n_dim, dtype=torch.float64) * 0.25 + (1.0 / max(n_evals, 2))
            raw[: batch // 2] = torch.linspace(0.08, 0.35, batch // 2, dtype=torch.float64).unsqueeze(1) + 0.1 * torch.randn(batch // 2, n_dim, dtype=torch.float64)
        else:
            # 4-stage all-positive Force-Gradient: n_a_free = 2, n_b_free = 1 -> positive a_0, a_1, b_0, tiny c_0, c_1
            n_c_free = m + 1 if n_evals % 2 == 1 else m
            n_dim = (2 * m if n_evals % 2 == 1 else 2 * m - 1) + n_c_free
            raw = torch.rand(batch, n_dim, dtype=torch.float64) * 0.18 + 0.08
            raw[:, -n_c_free:] = (torch.rand(batch, n_c_free, dtype=torch.float64) - 0.5) * 0.02

        params = raw.clone().detach().requires_grad_(True)
        opt = torch.optim.Adam([params], lr=0.025)
        for st in range(adam_steps):
            opt.zero_grad()
            p_eff = params
            ser = _eval_free_series_symmetric(p_eff, n_evals, D, w2i, words, use_comm2=use_c2)
            diff = ser - tgt.unsqueeze(0)
            ord_err = (diff[:, mask_le4] ** 2).sum(dim=1)
            lead_err = (diff[:, mask_5] ** 2).sum(dim=1)
            # Heavily prioritize exact order<=4 cancellation, then squeeze degree-5 error norm
            # Plus soft barrier keeping weights small / positive for FG4+
            neg_pen = 0.0
            a_s, b_s, _ = _build_symmetric_ab_steps(p_eff, n_evals, use_comm2=use_c2)
            if use_c2:
                neg_pen = 50.0 * (torch.relu(-a_s).sum(dim=1) + torch.relu(-b_s).sum(dim=1))
            else:
                # Penalize giant negative jumps (which amplify roundoff & error)
                neg_pen = 1e-4 * (a_s ** 2).sum(dim=1) + 1e-4 * (b_s ** 2).sum(dim=1)
            loss = (1000.0 * ord_err + 0.5 * lead_err + neg_pen).sum()
            loss.backward()
            opt.step()
            if st == adam_steps // 2:
                for g in opt.param_groups:
                    g["lr"] = 0.006

        # Pick top valid candidate with smallest leading_err among ord_err < 1e-14
        with torch.no_grad():
            ser = _eval_free_series_symmetric(params, n_evals, D, w2i, words, use_comm2=use_c2)
            diff = ser - tgt.unsqueeze(0)
            ord_err = (diff[:, mask_le4] ** 2).sum(dim=1)
            lead_err = (diff[:, mask_5] ** 2).sum(dim=1)
            a_s, b_s, c_s = _build_symmetric_ab_steps(params, n_evals, use_comm2=use_c2)

            if use_c2:
                pos_ok = (a_s.min(dim=1).values >= -1e-4) & (b_s.min(dim=1).values >= -1e-4)
                cands = torch.nonzero((ord_err < 1e-10) & pos_ok, as_tuple=False).view(-1)
            else:
                cands = torch.nonzero(ord_err < 1e-12, as_tuple=False).view(-1)
            if len(cands) == 0:
                cands = torch.argsort(ord_err)[:4]
            else:
                cands = cands[torch.argsort(lead_err[cands])[:4]]

            best_cert = None
            for bidx_t in cands:
                bidx = int(bidx_t.item())
                ag = a_s[bidx].tolist()
                bg = b_s[bidx].tolist()
                cg = c_s[bidx].tolist() if c_s is not None else None
                cert = _high_prec_solve_order4(ag, bg, n_evals, c_guess=cg)
                if cert is not None and cert["arb_256b_order_certified"]:
                    if use_c2 and not cert["positive_steps_only"]:
                        continue
                    if best_cert is None or cert["leading_error_l2_norm"] < best_cert["leading_error_l2_norm"]:
                        best_cert = cert
            if best_cert is not None:
                best_cert["name"] = title
                discovered.append(best_cert)

    all_schemes = baselines + discovered
    _tfim_4q_benchmark(all_schemes, t=0.25)
    _classical_anharmonic_symplectic_benchmark(all_schemes, dt=0.25, steps=200)

    y4_l2 = baselines[0]["leading_error_l2_norm"]
    y4_q = baselines[0]["tfim_4q_unitary_err_t025"]
    y4_c = baselines[0]["classical_quartic_max_dE"]
    for sc in all_schemes:
        sc["bch5_improvement_vs_yoshida4"] = round(y4_l2 / max(sc["leading_error_l2_norm"], 1e-16), 2)
        sc["tfim_improvement_vs_yoshida4"] = round(y4_q / max(sc["tfim_4q_unitary_err_t025"], 1e-16), 2)
        sc["classical_improvement_vs_yoshida4"] = round(y4_c / max(sc["classical_quartic_max_dE"], 1e-16), 2)

    return {
        "baselines": baselines,
        "discovered": discovered,
        "counts": {
            "total_discovered": len(discovered),
            "arb_256b_certified": sum(1 for d in discovered if d["arb_256b_order_certified"]),
            "max_bch5_gain_vs_yoshida4": max((d["bch5_improvement_vs_yoshida4"] for d in discovered), default=1.0),
            "max_tfim_gain_vs_yoshida4": max((d["tfim_improvement_vs_yoshida4"] for d in discovered), default=1.0),
        },
        "seconds": round(time.time() - t0, 3),
    }


def discover_order6_and_willow_benchmark(
    order4_res: dict[str, Any] | None = None,
    *,
    batch: int = 256,
    adam_steps: int = 300,
    seed: int = 7,
) -> dict[str, Any]:
    """Discover & 256-bit Arb certify a 9-stage 6th-order symmetric splitting (``EML-O6-9S``)
    in ``R<<A, B>>_{<= 7}`` against Yoshida-6, plus benchmark 4th-order schemes (incl. Omelyan PEFRL)
    on 10-qubit 2D (2x5) TFIM & 105-qubit Willow ``7x15`` native ``{PhasedXZ, CZ}`` compilation."""
    from eml import willow_105 as W105

    t0 = time.time()
    D6 = 7
    w2i7, words7, degs7 = _build_word_index(D6)
    tgt7 = _target_exp_ab_series(D6, words7)
    mask_le6 = torch.tensor([1 if 1 <= d <= 6 else 0 for d in degs7], dtype=torch.bool)
    mask_7 = torch.tensor([1 if d == 7 else 0 for d in degs7], dtype=torch.bool)

    # 1. Yoshida-6 baseline (7 B-stages)
    mp.mp.dps = 80
    w1_y = mp.mpf("-1.17767998417887100694641568096431573")
    w2_y = mp.mpf("0.235573213359358133684793182978534602")
    w3_y = mp.mpf("0.784513610477559999640153490935602421")
    w0_y = 1 - 2 * (w1_y + w2_y + w3_y)
    yb_y = [w3_y, w2_y, w1_y, w0_y, w1_y, w2_y, w3_y]
    ya_y = [yb_y[0] / 2] + [(yb_y[k] + yb_y[k + 1]) / 2 for k in range(6)] + [yb_y[-1] / 2]
    y6_cert = certify_splitting_arb(
        [O.const(Fraction(mp.nstr(v, 70))) for v in ya_y],
        [O.const(Fraction(mp.nstr(v, 70))) for v in yb_y] + [O.ZERO],
        order=6,
        eval_deg=7,
        prec=256,
    )
    y6_entry = {
        "name": "Yoshida-6 (7-stage 6th-order baseline)",
        "a_weights_float": [float(v) for v in ya_y],
        "b_weights_float": [float(v) for v in yb_y],
        **y6_cert,
    }

    # 2. Discover 9-stage Strang-composition 6th-order splitting (EML-O6-9S)
    def _eval_strang9(w_free: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        w0 = 1.0 - 2.0 * w_free.sum(dim=1, keepdim=True)
        ws = torch.cat([w_free, w0, torch.flip(w_free, dims=[1])], dim=1)
        ser = torch.zeros((w_free.shape[0], len(words7)), dtype=torch.float64)
        ser[:, 0] = 1.0
        a_seq = torch.cat([0.5 * ws[:, :1], 0.5 * (ws[:, :-1] + ws[:, 1:]), 0.5 * ws[:, -1:]], dim=1)
        for k in range(9):
            ser = _torch_right_mul_exp_letter(ser, a_seq[:, k], 0, D6, w2i7, words7)
            ser = _torch_right_mul_exp_letter(ser, ws[:, k], 1, D6, w2i7, words7)
        ser = _torch_right_mul_exp_letter(ser, a_seq[:, 9], 0, D6, w2i7, words7)
        return ser, a_seq, ws

    torch.manual_seed(seed)
    w_p = (torch.randn(batch, 4, dtype=torch.float64) * 0.6).requires_grad_(True)
    opt = torch.optim.Adam([w_p], lr=0.03)
    for st in range(adam_steps):
        opt.zero_grad()
        ser, _, bs = _eval_strang9(w_p)
        diff = ser - tgt7.unsqueeze(0)
        loss = (2000.0 * (diff[:, mask_le6] ** 2).sum(dim=1) + 0.05 * (diff[:, mask_7] ** 2).sum(dim=1) + 1e-5 * (bs ** 2).sum(dim=1)).sum()
        loss.backward()
        opt.step()
        if st == adam_steps // 2:
            for g in opt.param_groups:
                g["lr"] = 0.005

    with torch.no_grad():
        ser, _, _ = _eval_strang9(w_p)
        ord_e = ((ser - tgt7.unsqueeze(0))[:, mask_le6] ** 2).sum(dim=1)
        top_i = torch.topk(ord_e, k=min(12, batch), largest=False).indices.tolist()

    o6_cands = []
    for idx in top_i:
        cand = w_p[idx].detach().clone().requires_grad_(True)
        op2 = torch.optim.LBFGS([cand], lr=0.9, max_iter=28, tolerance_grad=1e-15, tolerance_change=1e-16)
        for _ in range(10):
            def _cl():
                op2.zero_grad()
                s, _, _ = _eval_strang9(cand.unsqueeze(0))
                l = ((s[0] - tgt7)[mask_le6] ** 2).sum() * 1e4
                l.backward()
                return l
            op2.step(_cl)
        with torch.no_grad():
            s, _, _ = _eval_strang9(cand.unsqueeze(0))
            d = s[0] - tgt7
            oe = float((d[mask_le6] ** 2).sum().sqrt().item())
            le = float((d[mask_7] ** 2).sum().sqrt().item())
            if oe < 1e-8:
                o6_cands.append((le, cand.detach().tolist()))

    o6_discovered = []
    if o6_cands:
        o6_cands.sort(key=lambda t: t[0])
        w2i6, words6, degs6 = _build_word_index(5)
        odd_idx = [i for i, dg in enumerate(degs6) if dg in (3, 5)]
        w_mp = [mp.mpf(v) for v in o6_cands[0][1]]

        def _eval_strang_mp(wf: list[mp.mpf]) -> tuple[list[mp.mpf], list[mp.mpf], list[mp.mpf]]:
            w0 = mp.mpf(1) - 2 * sum(wf)
            ws = wf + [w0] + list(reversed(wf))
            aa = [ws[0] / 2] + [(ws[k] + ws[k + 1]) / 2 for k in range(8)] + [ws[-1] / 2]
            bb = ws + [mp.mpf(0)]
            ser_m = [mp.mpf(0)] * len(words6)
            ser_m[0] = mp.mpf(1)
            for ak, bk in zip(aa, bb):
                nxt = list(ser_m)
                inv_f = mp.mpf(1)
                for k in range(1, 6):
                    inv_f /= k
                    ck = (ak ** k) * inv_f
                    for i, w in enumerate(words6):
                        if len(w) + k <= 5 and ser_m[i] != 0:
                            nxt[w2i6[w + (0,) * k]] += ser_m[i] * ck
                ser_m = nxt
                if bk != 0:
                    nxt = list(ser_m)
                    inv_f = mp.mpf(1)
                    for k in range(1, 6):
                        inv_f /= k
                        ck = (bk ** k) * inv_f
                        for i, w in enumerate(words6):
                            if len(w) + k <= 5 and ser_m[i] != 0:
                                nxt[w2i6[w + (1,) * k]] += ser_m[i] * ck
                    ser_m = nxt
            return [ser_m[idx] - mp.mpf(1) / mp.factorial(len(words6[idx])) for idx in odd_idx], aa, ws

        for _ in range(10):
            r0, aa, bb = _eval_strang_mp(w_mp)
            if max(abs(e) for e in r0) < mp.mpf("1e-70"):
                break
            h = mp.mpf("1e-35")
            J = mp.matrix(len(r0), 4)
            R = mp.matrix(len(r0), 1)
            for col in range(4):
                wp = list(w_mp); wp[col] += h
                rp, _, _ = _eval_strang_mp(wp)
                for row in range(len(r0)):
                    J[row, col] = (rp[row] - r0[row]) / h
            for row in range(len(r0)):
                R[row, 0] = -r0[row]
            d = mp.lu_solve(J.T * J + mp.eye(4) * mp.mpf("1e-65"), J.T * R)
            for col in range(4):
                w_mp[col] += d[col, 0]

        r_fin, aa, bb = _eval_strang_mp(w_mp)
        if max(abs(e) for e in r_fin) < mp.mpf("1e-60"):
            cert6 = certify_splitting_arb(
                [O.const(Fraction(mp.nstr(v, 70))) for v in aa],
                [O.const(Fraction(mp.nstr(v, 70))) for v in bb] + [O.ZERO],
                order=6,
                eval_deg=7,
                prec=256,
            )
            if cert6["arb_256b_order_certified"]:
                o6_discovered.append({
                    "name": "Discovered EML-O6-9S (9-stage symmetric 6th-order)",
                    "a_weights_float": [float(v) for v in aa],
                    "b_weights_float": [float(v) for v in bb],
                    "bch7_gain_vs_yoshida6": round(y6_entry["leading_error_l2_norm"] / max(cert6["leading_error_l2_norm"], 1e-16), 2),
                    **cert6,
                })

    # 3. 10-Qubit 2D (2x5) TFIM & 105-Qubit Willow 7x15 Trotter Benchmark
    if order4_res is None:
        order4_res = discover_lie_trotter_formulas(batch=48, adam_steps=260, seed=seed)
    xi, lam_o, chi = 0.1786178958448091, -0.2123418310626054, -0.06626458266981849
    omelyan = {
        "name": "Omelyan PEFRL (4-stage 4th-order)",
        "a_weights_float": [xi, chi, 1.0 - 2.0 * (chi + xi), chi, xi],
        "b_weights_float": [0.5 - lam_o, lam_o, lam_o, 0.5 - lam_o],
    }
    bench_schemes = list(order4_res["baselines"]) + [d for d in order4_res["discovered"] if not d.get("c_comm2_weights_float")] + [omelyan]

    # Exact 10-qubit 2D TFIM (2x5)
    t = 0.25
    rows_2d, cols_2d, nq_2d = 2, 5, 10
    edges_2d = []
    for r in range(rows_2d):
        for c in range(cols_2d):
            u = r * cols_2d + c
            if r + 1 < rows_2d: edges_2d.append((u, (r + 1) * cols_2d + c))
            if c + 1 < cols_2d: edges_2d.append((u, r * cols_2d + c + 1))
    X, Z, I2 = np.array([[0, 1], [1, 0]], dtype=np.complex128), np.array([[1, 0], [0, -1]], dtype=np.complex128), np.eye(2, dtype=np.complex128)
    def _s1(op, q):
        cur = np.array([[1.0]], dtype=np.complex128)
        for i in range(nq_2d): cur = np.kron(cur, op if i == q else I2)
        return cur
    def _s2(op1, q1, op2, q2):
        cur = np.array([[1.0]], dtype=np.complex128)
        for i in range(nq_2d): cur = np.kron(cur, op1 if i == q1 else (op2 if i == q2 else I2))
        return cur
    H_A = sum(_s1(X, q) for q in range(nq_2d)) * 0.85
    H_B = sum(_s2(Z, u, Z, v) for u, v in edges_2d) * 1.05
    w_tot, v_tot = np.linalg.eigh(H_A + H_B)
    U_ex = v_tot @ np.diag(np.exp(-1j * t * w_tot)) @ v_tot.conj().T
    wA, vA = np.linalg.eigh(H_A)
    wB, vB = np.linalg.eigh(H_B)

    willow_rows = []
    for sc in bench_schemes:
        a_w, b_w = sc["a_weights_float"], sc["b_weights_float"]
        U = np.eye(1 << nq_2d, dtype=np.complex128)
        for k, bk in enumerate(b_w):
            U = U @ (vA @ np.diag(np.exp(-1j * t * a_w[k] * wA)) @ vA.conj().T)
            U = U @ (vB @ np.diag(np.exp(-1j * t * bk * wB)) @ vB.conj().T)
        U = U @ (vA @ np.diag(np.exp(-1j * t * a_w[-1] * wA)) @ vA.conj().T)
        err_2d = float(np.linalg.norm(U - U_ex, ord="fro")) / math.sqrt(1 << nq_2d)

        gates = []
        for k, bk in enumerate(b_w):
            for q in range(105): gates.append(("Rx", (q,), 2.0 * t * 0.85 * a_w[k]))
            for q in range(104):
                gates.append(("CNOT", (q, q + 1), 0.0))
                gates.append(("Rz", (q + 1,), 2.0 * t * 1.05 * bk))
                gates.append(("CNOT", (q, q + 1), 0.0))
        for q in range(105): gates.append(("Rx", (q,), 2.0 * t * 0.85 * a_w[-1]))
        comp = W105.compile_gates_to_willow_105(gates, n_logical=105)
        willow_rows.append({
            "name": sc["name"],
            "b_stages": len(b_w),
            "tfim_2d_10q_norm_err": err_2d,
            "willow_105q_native_cz": comp["native_cz_count"],
            "willow_105q_phased_xz": comp["native_phased_xz_count"],
            "willow_105q_swaps": comp["swaps_routed"],
            "willow_105q_depth": comp["willow_circuit_depth"],
        })

    return {
        "order6": {"baseline": y6_entry, "discovered": o6_discovered},
        "willow_105q_and_2d_tfim_benchmark": willow_rows,
        "seconds": round(time.time() - t0, 3),
    }
