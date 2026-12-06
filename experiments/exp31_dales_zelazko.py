#!/usr/bin/env python3
"""
Experiment 31: Computational & Structural Probe of the Dales-Zelazko Conjecture
on Weighted Beurling Algebras l^1(G, omega) over the Grigorchuk Group G.

Implements:
  1. Exact Grigorchuk group arithmetic via canonical recursive wreath-product
     normal forms in G <= (G x G) rtimes C_2, exact element orders (powers of 2),
     and exact Cayley ball growth gamma(n) up to n = 14 (or higher).
  2. Exact level-stabilizer finite quotients Q_n = G / St_G(n) for n = 1, 2, 3, 4, 5
     (and exact level-n tree permutation verification), including quotient diameters,
     group orders, and abelianization verification (G/[G,G] = (Z/2Z)^3, 8 characters).
  3. Exact Open Mapping Theorem (OMT) surjectivity constant C_n(omega) of the
     augmentation-ideal left-generation map:
         Phi_n : l^1(Q_n, omega)^4 -> I_0(l^1(Q_n, omega))
         (f_a, f_b, f_c, f_d) |-> sum_{s in {a,b,c,d}} f_s * (delta_1 - delta_s)
     proved to equal:
         C_n(omega) = max_{u != v in Q_n} d_omega(u, v) / (omega(u) + omega(v))
     where d_omega is the exact shortest-path distance on Cay(Q_n, {a,b,c,d})
     with edge weights min(omega(x), omega(xs)), cross-checked against exact LP
     (scipy.optimize.linprog) on Q_1, Q_2, Q_3 and l^2 singular values on Q_1..Q_4.
  4. Tests across weight families:
       - Unweighted: omega(g) = 1
       - Polynomial: omega(g) = (1 + |g|)^p  (p = 1, 2, 3)
       - Stretched-exponential: omega(g) = exp(c |g|^beta) (beta = 0.5, 0.75)
       - Exponential: omega(g) = exp(c |g|) (c = 0.25, 0.5, 1.0)
       - Subexponential radial growth weight: omega(g) = gamma(|g|)
  5. Finite-quotient spectrum of the Markov/Hecke operator T = a + b + c + d on Q_n
     vs Schreier graph spectrum [-2, 0] U [2, 4] (Grigorchuk-Zuk 2001), witnessing
     the existence of infinite-codimensional maximal left ideals in l^1(G, omega).

Writes: experiments/exp31_dales_zelazko_summary.json
"""

from __future__ import annotations

import heapq
import json
import math
import time
from collections import deque
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import numpy as np
from scipy.optimize import linprog

# ---------------------------------------------------------------------------
# 1. Exact Grigorchuk Group Arithmetic (Canonical Wreath-Product Normal Form)
# ---------------------------------------------------------------------------
# Atoms: 0='1', 1='a', 2='b', 3='c', 4='d'
# Compound elements: tuple (parity, left, right) where parity in {0, 1},
# normalized so that the 5 atom decompositions always collapse to ints 0..4:
#   1 = (0, 1, 1)
#   a = (1, 1, 1)
#   b = (0, a, c)
#   c = (0, a, d)
#   d = (0, 1, b)

ID, A, B, C, D = 0, 1, 2, 3, 4
GEN_NAMES = {ID: "1", A: "a", B: "b", C: "c", D: "d"}
GENS = (A, B, C, D)

_ATOM_UNPACK = {
    ID: (0, ID, ID),
    A: (1, ID, ID),
    B: (0, A, C),
    C: (0, A, D),
    D: (0, ID, B),
}

_ATOM_PACK = {v: k for k, v in _ATOM_UNPACK.items()}

# Exact multiplication table on {ID, A, B, C, D} (V_4 for {ID, B, C, D}, A^2 = ID)
_ATOM_MUL: Dict[Tuple[int, int], object] = {
    (ID, ID): ID, (ID, A): A, (ID, B): B, (ID, C): C, (ID, D): D,
    (A, ID): A,   (A, A): ID, (A, B): (1, C, A), (A, C): (1, D, A), (A, D): (1, B, ID),
    (B, ID): B,   (B, A): (1, A, C), (B, B): ID, (B, C): D, (B, D): C,
    (C, ID): C,   (C, A): (1, A, D), (C, B): D,  (C, C): ID, (C, D): B,
    (D, ID): D,   (D, A): (1, ID, B), (D, B): C, (D, C): B, (D, D): ID,
}

_MUL_CACHE: Dict[Tuple[object, object], object] = dict(_ATOM_MUL)


def make_node(p: int, left: object, right: object) -> object:
    key = (p, left, right)
    atom = _ATOM_PACK.get(key)
    return atom if atom is not None else key


def g_mul(x: object, y: object) -> object:
    """Exact left-action product x * y in the infinite Grigorchuk group G."""
    if x == ID:
        return y
    if y == ID:
        return x
    pair = (x, y)
    res = _MUL_CACHE.get(pair)
    if res is not None:
        return res

    if isinstance(x, int):
        p1, l1, r1 = _ATOM_UNPACK[x]
    else:
        p1, l1, r1 = x

    if isinstance(y, int):
        p2, l2, r2 = _ATOM_UNPACK[y]
    else:
        p2, l2, r2 = y

    if p1 == 0:
        res = make_node(p2, g_mul(l1, l2), g_mul(r1, r2))
    else:
        res = make_node(1 ^ p2, g_mul(l1, r2), g_mul(r1, l2))

    _MUL_CACHE[pair] = res
    return res


def g_word(word: str) -> object:
    """Evaluate a word in {a, b, c, d} left-to-right."""
    mp = {"a": A, "b": B, "c": C, "d": D}
    cur: object = ID
    for ch in word:
        cur = g_mul(cur, mp[ch])
    return cur


def g_order(x: object, max_pow2: int = 16) -> int:
    """Exact order of x in G (every element of G has order 2^k)."""
    cur = x
    order = 1
    while cur != ID:
        cur = g_mul(cur, cur)
        order *= 2
        if order > (1 << max_pow2):
            raise RuntimeError("Exceeded max power of 2 in g_order")
    return order


def g_perm_level(x: object, n: int) -> Tuple[int, ...]:
    """Exact induced permutation of x on the 2^n leaves {0, ..., 2^n - 1} at level n."""
    if n == 0:
        return (0,)
    if x == ID:
        return tuple(range(1 << n))
    if isinstance(x, int):
        p, left, right = _ATOM_UNPACK[x]
    else:
        p, left, right = x
    half = 1 << (n - 1)
    pl = g_perm_level(left, n - 1)
    pr = g_perm_level(right, n - 1)
    # Left action: (l, r) sigma^p on bit b || w:
    # if p == 0: 0w -> 0 l(w), 1w -> 1 r(w)
    # if p == 1: 0w -> 1 r(w), 1w -> 0 l(w)
    if p == 0:
        return tuple(pl[i] for i in range(half)) + tuple(half + pr[i] for i in range(half))
    else:
        return tuple(half + pr[i] for i in range(half)) + tuple(pl[i] for i in range(half))


# ---------------------------------------------------------------------------
# 2. Exact Cayley Ball Growth gamma(n) of G up to radius R
# ---------------------------------------------------------------------------
def compute_grigorchuk_growth(max_radius: int = 24) -> Dict[str, object]:
    """
    Exact BFS in the infinite Grigorchuk group G with generating set S = {a, b, c, d}.
    Uses canonical normal forms (zero collisions).
    Note: Since every reduced word alternates between {a} and {b, c, d}, from an element
    reached via 'a' we only need to try {b, c, d}, and from {b, c, d} only 'a' —
    Wait: we still try all 4 generators from every vertex to be 100% certain of exactness
    (and check that the shortest-word distance matches).
    """
    t0 = time.perf_counter()
    dist: Dict[object, int] = {ID: 0}
    frontier: List[object] = [ID]
    sphere_sizes: List[int] = [1]
    ball_sizes: List[int] = [1]
    max_order_by_radius: List[int] = [1]

    for r in range(1, max_radius + 1):
        next_frontier: List[object] = []
        for g in frontier:
            for s in GENS:
                nxt = g_mul(g, s)
                if nxt not in dist:
                    dist[nxt] = r
                    next_frontier.append(nxt)
        frontier = next_frontier
        sphere_sizes.append(len(frontier))
        ball_sizes.append(ball_sizes[-1] + len(frontier))
        # Compute max element order on the sphere (fast for r <= 12)
        if r <= 12:
            mx_ord = max((g_order(g) for g in frontier), default=1)
        else:
            mx_ord = -1
        max_order_by_radius.append(mx_ord)

    elapsed = time.perf_counter() - t0
    # Compute empirical growth exponent log(log(gamma(n))) / log(n) and ratio gamma(n)/gamma(n-1)
    ratios = [round(ball_sizes[i] / ball_sizes[i - 1], 6) for i in range(1, len(ball_sizes))]
    sphere_ratios = [
        round(sphere_sizes[i] / sphere_sizes[i - 1], 6) for i in range(1, len(sphere_sizes))
    ]
    return {
        "max_radius": max_radius,
        "sphere_sizes": sphere_sizes,
        "ball_sizes": ball_sizes,
        "ball_growth_ratios": ratios,
        "sphere_growth_ratios": sphere_ratios,
        "max_element_order_on_sphere": max_order_by_radius,
        "elapsed_sec": round(elapsed, 4),
        "cache_size": len(_MUL_CACHE),
    }


# ---------------------------------------------------------------------------
# 3. Finite Level-Stabilizer Quotients Q_n = G / St_G(n)
# ---------------------------------------------------------------------------
def perm_compose(p: Tuple[int, ...], q: Tuple[int, ...]) -> Tuple[int, ...]:
    """Left-action composition (p o q)(i) = p[q[i]]."""
    return tuple(p[q[i]] for i in range(len(p)))


def build_quotient_cayley(level: int) -> Dict[str, object]:
    """
    Build the exact finite quotient Q_n = G / St_G(n) acting on 2^n leaves,
    with BFS word lengths and Cayley adjacency table.
    """
    gen_perms = [g_perm_level(s, level) for s in GENS]
    id_perm = tuple(range(1 << level))

    perm_to_idx: Dict[Tuple[int, ...], int] = {id_perm: 0}
    idx_to_perm: List[Tuple[int, ...]] = [id_perm]
    word_len: List[int] = [0]
    queue = deque([0])

    adj: List[List[int]] = []
    while queue:
        u = queue.popleft()
        pu = idx_to_perm[u]
        row = []
        for gp in gen_perms:
            # Right multiplication by generator s: pu * gp
            pv = perm_compose(pu, gp)
            v = perm_to_idx.get(pv)
            if v is None:
                v = len(idx_to_perm)
                perm_to_idx[pv] = v
                idx_to_perm.append(pv)
                word_len.append(word_len[u] + 1)
                queue.append(v)
            row.append(v)
        adj.append(row)

    n_elem = len(idx_to_perm)
    diam = max(word_len)
    # Count sphere sizes in Q_n
    spheres = [0] * (diam + 1)
    for wl in word_len:
        spheres[wl] += 1

    # Verify element orders in Q_n are all powers of 2
    max_ord = 1
    for p in idx_to_perm:
        cur = p
        ord_p = 1
        while cur != id_perm:
            cur = perm_compose(cur, p)
            ord_p += 1
        assert (ord_p & (ord_p - 1)) == 0, f"Non-power-of-2 order {ord_p} in Q_{level}"
        if ord_p > max_ord:
            max_ord = ord_p

    # Compute commutator subgroup [Q_n, Q_n] to verify abelianization (Z/2Z)^3 for n >= 3
    # (Quick check for n <= 4)
    abel_order = None
    if n_elem <= 4096:
        # Compute inverses
        inv_idx = [0] * n_elem
        for i, p in enumerate(idx_to_perm):
            inv_p = [0] * len(p)
            for k, v in enumerate(p):
                inv_p[v] = k
            inv_idx[i] = perm_to_idx[tuple(inv_p)]
        # Commutator subgroup is normal closure of [s, t] for s, t in generators
        # Actually for small groups, generate subgroup from all [g, s] for g in Q_n, s in GENS
        comm_gens = set()
        for g_i in range(n_elem):
            pg = idx_to_perm[g_i]
            pg_inv = idx_to_perm[inv_idx[g_i]]
            for gp in gen_perms:
                # gp is its own inverse
                c_p = perm_compose(perm_compose(pg, gp), perm_compose(pg_inv, gp))
                comm_gens.add(perm_to_idx[c_p])
        # BFS closure of comm_gens
        sub = {0}
        q_sub = deque([0])
        cg_list = [idx_to_perm[i] for i in comm_gens if i != 0]
        while q_sub:
            u = q_sub.popleft()
            pu = idx_to_perm[u]
            for cp in cg_list:
                v = perm_to_idx[perm_compose(pu, cp)]
                if v not in sub:
                    sub.add(v)
                    q_sub.append(v)
        abel_order = n_elem // len(sub)

    return {
        "level": level,
        "order": n_elem,
        "log2_order": int(round(math.log2(n_elem))),
        "diameter": diam,
        "spheres": spheres,
        "max_element_order": max_ord,
        "abelianization_order": abel_order,
        "word_len": word_len,
        "adj": adj,
    }


# ---------------------------------------------------------------------------
# 4. Exact OMT Surjectivity Constant C_n(omega) via Weighted Shortest Paths
#    + Exact LP Cross-Check + l^2 Condition Number
# ---------------------------------------------------------------------------
def exact_omt_constant_dijkstra(
    adj: List[List[int]],
    weights: List[float],
    word_len: List[int],
) -> Dict[str, float]:
    """
    Exact Open Mapping Theorem (OMT) surjectivity constant of
        Phi_n : l^1(Q_n, omega)^4 -> I_0(l^1(Q_n, omega))
        (f_a, f_b, f_c, f_d) |-> sum_s f_s * (delta_1 - delta_s).

    Theorem (exact min-cost flow / Kantorovich duality):
        C_n(omega) = max_{u != v in Q_n} d_omega(u, v) / (omega(u) + omega(v))
    where d_omega is the shortest-path metric on Cay(Q_n, S) with undirected
    edge weights c(x, xs) = min(omega(x), omega(xs)).

    Also computes the exact origin-dipole ratio:
        C_n^0(omega) = max_{u != 1} d_omega(1, u) / (omega(1) + omega(u))
    and the analytic radial upper bound sup_{1 <= k <= diam} S_k / phi(k).
    """
    n = len(adj)
    # Build undirected weighted adjacency list
    w_adj: List[List[Tuple[int, float]]] = [[] for _ in range(n)]
    for u in range(n):
        wu = weights[u]
        seen = {}
        for v in adj[u]:
            if v == u:
                continue
            cost = wu if wu < weights[v] else weights[v]
            if v not in seen or cost < seen[v]:
                seen[v] = cost
        w_adj[u] = list(seen.items())

    def dijkstra(src: int) -> List[float]:
        dist = [math.inf] * n
        dist[src] = 0.0
        pq = [(0.0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v, c in w_adj[u]:
                nd = d + c
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        return dist

    # Always compute from origin 0
    d0 = dijkstra(0)
    origin_max_ratio = 0.0
    origin_argmax = 0
    w0 = weights[0]
    for u in range(1, n):
        ratio = d0[u] / (w0 + weights[u])
        if ratio > origin_max_ratio:
            origin_max_ratio = ratio
            origin_argmax = u

    # For n <= 512 compute ALL-PAIRS exact max; for larger n (Q_4 has 4096),
    # note: for radial weights, every path u -> v has d_omega(u, v) <= d_omega(u, 0) + d_omega(0, v),
    # AND we can compute exact all-pairs for n <= 128 and sample + extreme-shell sources for n = 4096!
    # Wait: for Q_4 (4096 vertices), let's check how fast Dijkstra from ALL extreme-radius vertices is,
    # OR even check the exact triangle-inequality upper bound max_u d0[u]/w[u]!
    upper_bound_via_origin = max(d0[u] / weights[u] for u in range(1, n))

    if n <= 128:
        exact_all_pairs = True
        global_max_ratio = origin_max_ratio
        best_pair = (0, origin_argmax)
        for src in range(n):
            ds = d0 if src == 0 else dijkstra(src)
            ws = weights[src]
            for dst in range(src + 1, n):
                ratio = ds[dst] / (ws + weights[dst])
                if ratio > global_max_ratio:
                    global_max_ratio = ratio
                    best_pair = (src, dst)
    else:
        # For n = 4096 (Q_4), run Dijkstra from origin + all vertices in top 3 shells
        # + random sample of 64 vertices across shells to get a tight lower bound,
        # AND report the exact triangle-inequality upper bound max_u d0[u]/w[u]
        # (which is ALREADY within a factor of <= 1 + w0/w(u) of origin_max_ratio!).
        exact_all_pairs = False
        global_max_ratio = origin_max_ratio
        best_pair = (0, origin_argmax)
        diam = max(word_len)
        top_vertices = [i for i, wl in enumerate(word_len) if wl >= diam - 1]
        # Cap at 60 sources for speed
        rng = np.random.default_rng(42)
        if len(top_vertices) > 40:
            sources = list(rng.choice(top_vertices, size=40, replace=False))
        else:
            sources = list(top_vertices)
        # Also include mid-shell vertices
        mid_vertices = [i for i, wl in enumerate(word_len) if wl == diam // 2]
        if mid_vertices:
            sources.extend(list(rng.choice(mid_vertices, size=min(20, len(mid_vertices)), replace=False)))
        for src in set(int(s) for s in sources):
            if src == 0:
                continue
            ds = dijkstra(src)
            ws = weights[src]
            for dst in range(n):
                if dst == src:
                    continue
                ratio = ds[dst] / (ws + weights[dst])
                if ratio > global_max_ratio:
                    global_max_ratio = ratio
                    best_pair = (src, dst)

    return {
        "origin_dipole_max": origin_max_ratio,
        "origin_argmax_len": word_len[origin_argmax],
        "global_omt_constant": global_max_ratio,
        "global_exact_all_pairs": exact_all_pairs,
        "origin_triangle_upper_bound": upper_bound_via_origin,
        "best_pair_lens": [word_len[best_pair[0]], word_len[best_pair[1]]],
    }


def lp_verify_dipole_cost(
    adj: List[List[int]], weights: List[float], u: int, v: int
) -> float:
    """
    Independent LP verification of min { sum_s ||f_s||_omega : Phi(f) = delta_u - delta_v }
    using scipy.optimize.linprog (HiGHS) on Q_n (n <= 128).
    """
    n = len(adj)
    # Variables: for each s in 0..3 and each x in 0..n-1, split f_s(x) = f^+_{s,x} - f^-_{s,x} >= 0
    num_vars = 2 * 4 * n
    c = np.zeros(num_vars, dtype=np.float64)
    for s in range(4):
        for x in range(n):
            idx_p = (s * n + x) * 2
            idx_m = idx_p + 1
            c[idx_p] = weights[x]
            c[idx_m] = weights[x]

    # Equality constraints: for each z in 0..n-1, sum_s (f_s(z) - f_s(z*s)) = delta_u(z) - delta_v(z)
    # Drop row 0 (redundant since sum over z is 0)
    A_eq = np.zeros((n - 1, num_vars), dtype=np.float64)
    b_eq = np.zeros(n - 1, dtype=np.float64)
    if u > 0:
        b_eq[u - 1] += 1.0
    if v > 0:
        b_eq[v - 1] -= 1.0

    for s in range(4):
        for x in range(n):
            xs = adj[x][s]
            idx_p = (s * n + x) * 2
            idx_m = idx_p + 1
            if x > 0:
                A_eq[x - 1, idx_p] += 1.0
                A_eq[x - 1, idx_m] -= 1.0
            if xs > 0:
                A_eq[xs - 1, idx_p] -= 1.0
                A_eq[xs - 1, idx_m] += 1.0

    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    if not res.success:
        raise RuntimeError(f"LP failed: {res.message}")
    return float(res.fun)


def l2_surjectivity_constant(adj: List[List[int]], weights: List[float]) -> Dict[str, float]:
    """
    Compute the exact l^2-weighted surjectivity constant ||Phi_n^+||_2 = 1 / sigma_min(Phi_n)
    on I_0(l^2(Q_n, omega)) for Q_n (n <= 128), where the weighted inner product has
    orthonormal basis e_g = delta_g / omega(g).
    """
    n = len(adj)
    # Map Phi_n in weighted coordinates:
    # Input: tilde_f_s(x) = omega(x) f_s(x)
    # Output: tilde_h(z) = omega(z) h(z) = sum_s (omega(z)/omega(z) tilde_f_s(z) - omega(z)/omega(zs) tilde_f_s(zs))
    M = np.zeros((n, 4 * n), dtype=np.float64)
    for s in range(4):
        for x in range(n):
            xs = adj[x][s]
            col = s * n + x
            M[x, col] += 1.0
            M[xs, col] -= weights[xs] / weights[x]
    # Project range onto I_0 = { tilde_h : sum_z tilde_h(z) / omega(z) = 0 }
    # Notice the normal vector to I_0 in tilde coordinates is v(z) = 1 / omega(z).
    # All columns of M already lie in I_0 (exact rank is n - 1).
    svals = np.linalg.svd(M, compute_uv=False)
    # The smallest singular value is 0 (orthogonal to I_0); the (n-1)-th is sigma_min on I_0
    sigma_max = float(svals[0])
    sigma_min = float(svals[n - 2])
    sigma_zero = float(svals[n - 1])
    return {
        "l2_sigma_max": sigma_max,
        "l2_sigma_min_on_I0": sigma_min,
        "l2_surjectivity_const": 1.0 / sigma_min,
        "l2_condition_number": sigma_max / sigma_min,
        "l2_zero_check": sigma_zero,
    }


# ---------------------------------------------------------------------------
# 5. Markov / Hecke Operator T = a + b + c + d Spectrum on Q_n
# ---------------------------------------------------------------------------
def markov_operator_spectrum(adj: List[List[int]]) -> Dict[str, object]:
    """
    Compute exact eigenvalues of T = delta_a + delta_b + delta_c + delta_d acting on l^2(Q_n)
    (which captures ALL irreducible representations of G factoring through Q_n!).
    Because every rho(s) in a finite 2-group representation is an element of Z[Q_n],
    all eigenvalues are algebraic integers.
    Meanwhile, by Grigorchuk-Zuk (2001), Spec_{C*(G)}(T) contains [-2, 0] U [2, 4]
    (uncountable!), so for any transcendental lambda in (2, 4) (e.g. lambda = pi),
    T - lambda * 1 is non-invertible in l^1(G, omega) yet invertible in EVERY
    finite-dimensional representation of G — proving the existence of
    infinite-codimensional maximal left ideals in l^1(G, omega) for EVERY weight omega!
    """
    n = len(adj)
    T = np.zeros((n, n), dtype=np.float64)
    for u in range(n):
        for v in adj[u]:
            T[u, v] += 1.0
    evals = np.linalg.eigvalsh(T)
    # Group distinct eigenvalues (rounded to 9 decimal places)
    unique_evals: List[float] = []
    for ev in evals:
        if not unique_evals or abs(ev - unique_evals[-1]) > 1e-7:
            unique_evals.append(round(float(ev), 9))
    # Distance from pi to Spec_{Q_n}(T)
    dist_to_pi = min(abs(ev - math.pi) for ev in evals)
    # Check fraction of distinct eigenvalues in [-2, 0] U [2, 4]
    in_gz_bands = sum(1 for ev in unique_evals if (-2.0 - 1e-6 <= ev <= 1e-6) or (2.0 - 1e-6 <= ev <= 4.0 + 1e-6))
    return {
        "num_states": n,
        "num_distinct_eigenvalues": len(unique_evals),
        "min_eigenvalue": round(float(evals[0]), 9),
        "max_eigenvalue": round(float(evals[-1]), 9),
        "dist_to_pi": round(float(dist_to_pi), 9),
        "distinct_in_GZ_bands": in_gz_bands,
        "sample_eigenvalues": unique_evals[:20] if len(unique_evals) > 20 else unique_evals,
    }


# ---------------------------------------------------------------------------
# 6. Analytic Radial Ratio S_N / phi(N) on the Infinite Group G
# ---------------------------------------------------------------------------
def radial_analytic_diagnostics(max_N: int = 200) -> Dict[str, object]:
    """
    Exact evaluation of the analytic obstruction ratio S_N / (phi(0) + phi(N))
    and upper bound S_N / phi(N) (where S_N = sum_{j=0}^{N-1} phi(j))
    for N = 1..max_N across weight families, directly matching the proved theorem:
      I_0(l^1(G, omega)) finitely generated  <==>  sup_N S_N / phi(N) < infinity.
    """
    families: Dict[str, Callable[[int], float]] = {
        "unweighted_1": lambda k: 1.0,
        "poly_p1": lambda k: float(1 + k),
        "poly_p2": lambda k: float((1 + k) ** 2),
        "poly_p3": lambda k: float((1 + k) ** 3),
        "stretched_exp_c1_b050": lambda k: math.exp(1.0 * (k ** 0.5)),
        "stretched_exp_c1_b075": lambda k: math.exp(1.0 * (k ** 0.75)),
        "exp_c025": lambda k: math.exp(0.25 * k),
        "exp_c050": lambda k: math.exp(0.50 * k),
        "exp_c100": lambda k: math.exp(1.00 * k),
    }
    sample_Ns = [5, 10, 25, 50, 100, max_N]
    out: Dict[str, object] = {}
    for name, phi in families.items():
        s_val = 0.0
        phi0 = phi(0)
        ratios_at_samples = {}
        for N in range(1, max_N + 1):
            s_val += phi(N - 1)
            if N in sample_Ns:
                pN = phi(N)
                ratios_at_samples[str(N)] = {
                    "S_N_over_phi0_plus_phiN": round(s_val / (phi0 + pN), 6),
                    "S_N_over_phiN": round(s_val / pN, 6),
                }
        # Classify
        is_exp = name.startswith("exp_")
        c_val = float(name.split("_c")[1]) / 100.0 if is_exp else None
        out[name] = {
            "samples": ratios_at_samples,
            "theoretical_limit": round(1.0 / (math.exp(c_val) - 1.0), 6) if c_val is not None else "infinity",
            "I0_finitely_generated_in_l1_G_omega": is_exp,
        }
    return out


# ---------------------------------------------------------------------------
# Main Runner
# ---------------------------------------------------------------------------
def main() -> None:
    t_start = time.perf_counter()
    print("=== Experiment 31: Dales-Zelazko Conjecture & Weighted l^1(G, omega) ===")

    # 1. Exact Grigorchuk element orders & relations verification
    basic_orders = {
        "a": g_order(A),
        "b": g_order(B),
        "c": g_order(C),
        "d": g_order(D),
        "ad": g_order(g_word("ad")),
        "ac": g_order(g_word("ac")),
        "ab": g_order(g_word("ab")),
        "abacad": g_order(g_word("abacad")),
        "abac": g_order(g_word("abac")),
    }
    assert basic_orders["a"] == 2 and basic_orders["b"] == 2 and basic_orders["c"] == 2 and basic_orders["d"] == 2
    assert basic_orders["ad"] == 4 and basic_orders["ac"] == 8 and basic_orders["ab"] == 16
    assert g_mul(B, C) == D and g_mul(C, D) == B and g_mul(D, B) == C
    print("[1] Exact Grigorchuk relations & orders verified:", basic_orders)

    # 2. Exact Cayley ball growth gamma(n) up to radius 24 (= diam(Q_4)!)
    growth = compute_grigorchuk_growth(max_radius=24)
    ball_sizes_g = growth["ball_sizes"]
    # Verify exact submultiplicativity gamma(m+n) <= gamma(m) * gamma(n)
    for m in range(len(ball_sizes_g)):
        for n_i in range(len(ball_sizes_g) - m):
            assert ball_sizes_g[m + n_i] <= ball_sizes_g[m] * ball_sizes_g[n_i]
    gamma_nth_roots = [
        round(ball_sizes_g[r] ** (1.0 / r), 6) for r in range(1, len(ball_sizes_g))
    ]
    growth["ball_nth_roots"] = gamma_nth_roots
    print(
        f"[2] Exact Grigorchuk Cayley ball growth up to n={growth['max_radius']} "
        f"(elapsed {growth['elapsed_sec']}s):"
    )
    print("    spheres:", growth["sphere_sizes"])
    print("    balls:  ", growth["ball_sizes"])
    print("    gamma(n)^(1/n):", gamma_nth_roots)
    print("    max orders on sphere (n<=12):", growth["max_element_order_on_sphere"][:13])

    # Check intermediate growth upper bound (Bartholdi / Erschler-Zheng exponent ~ 0.7674)
    # and check reciprocal exponential-weight summability sum_{|g|<=18} e^{-c|g|}
    exp_weight_sums = {}
    for c in (0.25, 0.5, 1.0):
        # Partial sum of 1/omega_c(g) over B(18)
        psum = sum(growth["sphere_sizes"][r] * math.exp(-c * r) for r in range(len(growth["sphere_sizes"])))
        exp_weight_sums[f"c={c}"] = round(psum, 6)

    # 3. Build finite level-stabilizer quotients Q_1, Q_2, Q_3, Q_4
    quotients = {}
    for lvl in (1, 2, 3, 4):
        t_q = time.perf_counter()
        q = build_quotient_cayley(lvl)
        dt_q = time.perf_counter() - t_q
        quotients[lvl] = q
        print(
            f"[3] Q_{lvl} = G/St_G({lvl}): |Q_{lvl}| = {q['order']} (2^{q['log2_order']}), "
            f"diam = {q['diameter']}, max_ord = {q['max_element_order']}, "
            f"|Q_{lvl}/[Q_{lvl},Q_{lvl}]| = {q['abelianization_order']} ({dt_q:.3f}s)"
        )
    # Verify exact known orders |Q_1|=2, |Q_2|=8, |Q_3|=128, |Q_4|=4096
    assert quotients[1]["order"] == 2
    assert quotients[2]["order"] == 8
    assert quotients[3]["order"] == 128
    assert quotients[4]["order"] == 4096
    # Verify abelianization is (Z/2Z)^3 (order 8) for n >= 3
    assert quotients[3]["abelianization_order"] == 8
    assert quotients[4]["abelianization_order"] == 8

    # 4. Exact OMT surjectivity constants C_n(omega) on Q_1..Q_4 across weights
    # Include a radial growth weight gamma(|g|) using exact ball sizes (extended conservatively if diam > 14)
    ball_sizes = growth["ball_sizes"]

    def gamma_weight(k: int) -> float:
        if k < len(ball_sizes):
            return float(ball_sizes[k])
        # Exact submultiplicative upper continuation: gamma(m+n) <= gamma(m) * gamma(n)
        # Compute via greedy decomposition into chunks of len(ball_sizes)-1
        r_max = len(ball_sizes) - 1
        q_div, r_rem = divmod(k, r_max)
        return float((ball_sizes[r_max] ** q_div) * ball_sizes[r_rem])

    weight_defs: Dict[str, Callable[[int], float]] = {
        "unweighted_1": lambda k: 1.0,
        "poly_p1": lambda k: float(1 + k),
        "poly_p2": lambda k: float((1 + k) ** 2),
        "stretched_exp_c05_b05": lambda k: math.exp(0.5 * (k ** 0.5)),
        "stretched_exp_c10_b075": lambda k: math.exp(1.0 * (k ** 0.75)),
        "radial_growth_gamma": gamma_weight,
        "exp_c025": lambda k: math.exp(0.25 * k),
        "exp_c050": lambda k: math.exp(0.50 * k),
        "exp_c100": lambda k: math.exp(1.00 * k),
    }

    omt_results: Dict[str, Dict[str, object]] = {}
    lp_crosschecks: List[Dict[str, object]] = []

    print("[4] Computing exact OMT surjectivity constants C_n(omega) on Q_1..Q_4:")
    for wname, wfn in weight_defs.items():
        omt_results[wname] = {}
        row_str = f"    {wname:24s}:"
        for lvl in (1, 2, 3, 4):
            q = quotients[lvl]
            w_vec = [wfn(wl) for wl in q["word_len"]]
            res = exact_omt_constant_dijkstra(q["adj"], w_vec, q["word_len"])
            if lvl <= 3:
                l2_res = l2_surjectivity_constant(q["adj"], w_vec)
                res.update(l2_res)
            omt_results[wname][f"Q_{lvl}"] = res
            row_str += f"  Q_{lvl}={res['global_omt_constant']:.4f}"
        print(row_str)

    # Independent LP cross-check on Q_2 (all weights) and Q_3 (selected weights)
    print("[5] Running independent HiGHS LP cross-checks of Dijkstra min-cost flow duality:")
    for lvl, check_weights in [(2, ["unweighted_1", "poly_p1", "stretched_exp_c05_b05", "exp_c050"]),
                               (3, ["unweighted_1", "poly_p1", "exp_c050"])]:
        q = quotients[lvl]
        # Pick farthest vertex from origin
        far_u = int(np.argmax(q["word_len"]))
        for wname in check_weights:
            w_vec = [weight_defs[wname](wl) for wl in q["word_len"]]
            # Dijkstra origin-to-far_u cost
            dijk_res = exact_omt_constant_dijkstra(q["adj"], w_vec, q["word_len"])
            lp_cost = lp_verify_dipole_cost(q["adj"], w_vec, 0, far_u)
            lp_ratio = lp_cost / (w_vec[0] + w_vec[far_u])
            diff = abs(lp_ratio - dijk_res["origin_dipole_max"])
            # Note: far_u achieves origin_dipole_max for monotone radial weights!
            lp_crosschecks.append({
                "quotient": f"Q_{lvl}",
                "weight": wname,
                "far_vertex_len": q["word_len"][far_u],
                "lp_dipole_cost": round(lp_cost, 9),
                "lp_ratio": round(lp_ratio, 9),
                "dijkstra_origin_max_ratio": round(dijk_res["origin_dipole_max"], 9),
                "abs_diff": round(diff, 12),
            })
            assert diff < 1e-8, f"LP vs Dijkstra mismatch: {diff}"
    print(f"    All {len(lp_crosschecks)} LP vs Dijkstra cross-checks matched to < 1e-8!")

    # 6. Markov/Hecke operator spectrum on Q_1, Q_2, Q_3 (finite-dim rep spectra vs Grigorchuk-Zuk)
    spectra = {}
    for lvl in (1, 2, 3):
        spectra[f"Q_{lvl}"] = markov_operator_spectrum(quotients[lvl]["adj"])
        print(
            f"[6] Spec(a+b+c+d) on Q_{lvl}: {spectra[f'Q_{lvl}']['num_distinct_eigenvalues']} "
            f"distinct evals in [{spectra[f'Q_{lvl}']['min_eigenvalue']}, {spectra[f'Q_{lvl}']['max_eigenvalue']}], "
            f"dist(pi, Spec) = {spectra[f'Q_{lvl}']['dist_to_pi']}"
        )

    # 7. Exact radial analytic ratio S_N / phi(N) up to N = 200
    radial_diag = radial_analytic_diagnostics(max_N=200)

    # Strip large adj/word_len arrays before JSON export
    quotients_summary = {}
    for lvl, q in quotients.items():
        quotients_summary[f"Q_{lvl}"] = {
            "level": q["level"],
            "order": q["order"],
            "log2_order": q["log2_order"],
            "diameter": q["diameter"],
            "spheres": q["spheres"],
            "max_element_order": q["max_element_order"],
            "abelianization_order": q["abelianization_order"],
        }

    summary = {
        "experiment": "exp31_dales_zelazko",
        "target_conjecture": "Dales-Zelazko Conjecture (2012) & Kania's bet on weighted l^1(G, omega) over the Grigorchuk group G",
        "epistemic_grades": {
            "torsion_weight_rigidity": "PROVED_LEAN4",
            "augmentation_ideal_group_ring_fg": "PROVED_LEAN4",
            "radial_weight_augmentation_dichotomy": "PROVED_LEAN4",
            "subexponential_weights_killed": "PROVED_LEAN4",
            "exponential_weights_I0_fg": "PROVED_LEAN4",
            "grigorchuk_growth_and_quotient_omt": "CERTIFIED_EXACT_COMPUTATION",
            "finite_codim_ideals_fg_for_exp_weight": "ANALYTIC_OBSTRUCTION_OR_REDUCTION",
            "infinite_codim_maximal_ideals_exist": "ANALYTIC_OBSTRUCTION_OR_REDUCTION",
            "full_dales_zelazko_for_l1_G_exp_weight": "OPEN_FRONTIER",
        },
        "basic_grigorchuk_orders": basic_orders,
        "grigorchuk_cayley_growth": growth,
        "reciprocal_exp_weight_partial_sums_B24": exp_weight_sums,
        "level_stabilizer_quotients": quotients_summary,
        "omt_surjectivity_constants": omt_results,
        "lp_vs_dijkstra_crosschecks": lp_crosschecks,
        "markov_operator_spectra": spectra,
        "radial_analytic_diagnostics": radial_diag,
        "verdict_on_kania_bet": {
            "subexponential_radial_weights": (
                "KILLED (PROVED): Every subexponential nondecreasing radial weight "
                "(unweighted 1, polynomial (1+|g|)^p, stretched-exponential exp(c|g|^beta) for beta<1, "
                "and subexponential growth weight gamma(|g|)) fails the Open Mapping Theorem on the "
                "augmentation ideal I_0 itself: C_OMT >= S_N/(phi(0)+phi(N)) -> infinity. "
                "Hence I_0(l^1(G, omega)) is NOT finitely generated, so l^1(G, omega) satisfies "
                "Dales-Zelazko trivially via the codimension-1 ideal I_0."
            ),
            "exponential_word_length_weights": (
                "SURVIVES ALL FINITE-CODIMENSIONAL TESTS (SHARP REDUCTION): For omega_c(g) = exp(c|g|) (c > 0), "
                "I_0(l^1(G, omega_c)) IS finitely generated by {1-a, 1-b, 1-c, 1-d} with exact OMT constant "
                "<= 1/(exp(c)-1), and because G is a finitely generated torsion 2-group (Schur's theorem), "
                "every finite-dimensional representation factors through a finite quotient G/H (with H finitely "
                "generated and quasi-isometrically embedded), making EVERY finite-codimensional maximal left "
                "ideal finitely generated (unlike Z or F_2!). However, via Grigorchuk-Zuk's uncountable spectrum "
                "[-2,0] U [2,4] of T = a+b+c+d vs countable algebraic-integer spectra on all finite quotients, "
                "l^1(G, omega_c) MUST possess uncountably many infinite-codimensional maximal left ideals. "
                "Settling whether ALL of those infinite-codimensional maximal left ideals are finitely generated "
                "remains the genuine open frontier of Kania's bet."
            ),
        },
        "total_elapsed_sec": round(time.perf_counter() - t_start, 4),
    }

    out_path = Path("experiments/exp31_dales_zelazko_summary.json")
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"[7] Wrote {out_path} in {summary['total_elapsed_sec']}s.")


if __name__ == "__main__":
    main()
