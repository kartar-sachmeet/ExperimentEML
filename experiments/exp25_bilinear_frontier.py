"""Deterministic integer flip walks, Arb checks and Lean proofs for four tensor products."""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import tempfile
from itertools import combinations_with_replacement, product
from pathlib import Path

import numpy as np
from flint import arb, ctx

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eml import bilinear_tensor_gpu as existing

ST = tuple(np.array(x) for x in (
    [[1,0,0,1],[0,0,1,1],[1,0,0,0],[0,0,0,1],[1,1,0,0],[-1,0,1,0],[0,1,0,-1]],
    [[1,0,0,1],[1,0,0,0],[0,1,0,-1],[-1,0,1,0],[0,0,0,1],[1,1,0,0],[0,0,1,1]],
    [[1,0,0,1],[0,0,1,-1],[0,1,0,1],[1,0,1,0],[-1,1,0,0],[0,0,0,1],[1,0,0,0]],
))
HEADER = ROOT / "generated_hw/fast_bilinear_kernels.h"
STEPS = 40_000
RESTARTS = 12
TRIALS = 2000
CLIFFORD_COORDINATE_TRIALS = 1024


def vector(expr, symbol, size, offset=0, brackets=False):
    indexes = r"\[(\d+)\]" if brackets else r"(\d+)"
    terms = re.findall(rf"([+-]?)(\d*)\*?{symbol}{indexes}", expr.replace(" ", "").replace("LL", "").replace("(", "").replace(")", ""))
    row = np.zeros(size, dtype=np.int64)
    for sign, magnitude, index in terms:
        row[int(index) - offset] += (-1 if sign == "-" else 1) * int(magnitude or 1)
    return row


def read_kernel(name, na, nb, rank, nc):
    body = HEADER.read_text().split(f"void {name}(", 1)[1].split("\n}", 1)[0]
    factors = re.findall(r"(?:int64_t|__int128) m\d+ = \((.*?)\) \* \((.*?)\);", body)
    outputs = re.findall(r"out\[\d+\] = (?:eml_bilinear_low64\()?(.*?);", body)
    return (
        np.array([vector(a, "a", na, brackets=True) for a, _ in factors[:rank]]),
        np.array([vector(b, "b", nb, brackets=True) for _, b in factors[:rank]]),
        np.array([vector(expr, "m", len(factors))[:rank] for expr in outputs[:nc]]).T,
    )


def named_factors(source, na, nb):
    factors = re.findall(r"m\d+\s*=\s*\(([^()]*)\)\(([^()]*)\)", source)
    outputs = re.findall(r"c\d+\s*=\s*([^\n]+)", source)
    return (
        np.array([vector(a, "a", na, 1) for a, _ in factors]),
        np.array([vector(b, "b", nb, 1) for _, b in factors]),
        np.array([vector(expr, "m", len(factors), 1) for expr in outputs]).T,
    )


def reference(m, k, n):
    return existing.build_rect_matmul_tensor(m, k, n)[0].astype(np.int64)


def reconstruction(uvw):
    return np.einsum("ri,rj,rk->ijk", *uvw)


def clifford_rule(negative_mask):
    tensor = np.zeros((16, 16, 16), dtype=np.int64)
    for a, b in product(range(16), repeat=2):
        swaps = sum((a >> (j + 1)).bit_count() for j in range(4) if b & (1 << j))
        sign = (-1) ** (swaps + (a & b & negative_mask).bit_count())
        tensor[a, b, a ^ b] = sign
    return tensor


def blade_basis(generators, identity, multiply, squared_norm):
    blades = []
    for mask in range(16):
        blade = identity
        for j, generator in enumerate(generators):
            if mask & (1 << j):
                blade = multiply(blade, generator)
        blades.append(blade.ravel())
    basis = np.array(blades)
    assert np.array_equal(basis @ basis.T, squared_norm * np.eye(16, dtype=int))
    return basis


def clifford_seeds():
    x = np.array([[0, 1], [1, 0]])
    z = np.diag([1, -1])
    j = x @ z
    one = np.eye(2, dtype=int)
    real = blade_basis([np.kron(x, one), np.kron(z, one), np.kron(j, j), np.kron(j, x)],
                       np.eye(4, dtype=int), np.matmul, 4)
    # Kronecker factor indices are (outer row, outer column, inner row, inner column).
    real = real.reshape(16, 2, 2, 2, 2).transpose(0, 1, 3, 2, 4).reshape(16, 16)
    q = np.eye(4, dtype=int)
    qref = np.zeros((4, 4, 4), dtype=int)
    qref[0] = q
    qref[:, 0] = q
    for a, b, c in [(1, 2, 3), (2, 3, 1), (3, 1, 2)]:
        qref[a, a, 0] = -1
        qref[a, b, c] = 1
        qref[b, a, c] = -1
    quaternion = blade_basis([x[..., None] * q[0], *(z[..., None] * unit for unit in q[1:])],
                             one[..., None] * q[0],
                             lambda a, b: np.einsum("ija,jkb,abc->ikc", a, b, qref), 2)
    quat = read_kernel("dual_quat_24mult", 8, 8, 8, 4)
    quat = (quat[0][:, :4], quat[1][:, :4], quat[2])
    assert np.array_equal(reconstruction(quat), 2 * qref)
    for name, negative, inner, basis in (
        ("cl31", 8, ST, real), ("cl13", 14, quat, quaternion)
    ):
        raw = tuple(np.kron(outer, factor) for outer, factor in zip(ST, inner))
        uvw = tuple(factor @ basis.T for factor in raw)
        rng = np.random.default_rng(310 + negative)
        best = uvw
        # A -> P A Q^T, B -> Q B R^T, C -> P C R^T preserves the product.
        # Search signed permutations of matrix coordinates before integer flips.
        size = 4 if name == "cl31" else 2
        coordinates = basis.reshape(16, 2, 2, 2, 2).transpose(0, 1, 3, 2, 4).reshape(
            16, size, size, -1) if size == 4 else basis.reshape(16, 2, 2, 4)
        for _ in range(CLIFFORD_COORDINATE_TRIALS):
            p, q, r = [np.eye(size, dtype=int)[rng.permutation(size)] *
                       rng.choice([-1, 1], size=(size, 1)) for _ in range(3)]
            maps = [np.einsum("ij,bjkc,lk->bilc", x, coordinates, y)
                    for x, y in ((p, q), (q, r), (p, r))]
            if size == 4:
                maps = [m.reshape(16, 2, 2, 2, 2).transpose(0, 1, 3, 2, 4) for m in maps]
            candidate = tuple(factor @ matrix.reshape(16, 16).T
                              for factor, matrix in zip(raw, maps))
            if additions(candidate) < additions(best):
                best = candidate
        seeds = [("matrix-algebra construction", uvw, 4),
                 ("signed matrix coordinates", best, 4)]
        yield name, clifford_rule(negative), seeds


def symmetric_layout(n):
    pairs = list(combinations_with_replacement(range(n), 2))
    return np.eye(len(pairs), dtype=int)[[pairs.index(tuple(sorted((i, j))))
                                         for i, j in product(range(n), repeat=2)]]


def plain_scheme(m, k, n):
    a, b, c = zip(*[(i*k+h, h*n+j, i*n+j) for i, h, j in product(range(m), range(k), range(n))])
    return np.eye(m*k, dtype=int)[list(a)], np.eye(k*n, dtype=int)[list(b)], np.eye(m*n, dtype=int)[list(c)]


def symmetric_blocks(rect):
    layout = symmetric_layout(5).reshape(5, 5, 15)
    outputs = np.eye(25, dtype=int).reshape(5, 5, 25)
    groups = (np.arange(2), np.arange(2, 5))
    blocks = []
    for i, h, j in product(groups, repeat=3):
        m, k, n = len(i), len(h), len(j)
        left = layout[np.ix_(i, h)].reshape(m*k, 15)
        right = layout[np.ix_(h, j)].reshape(k*n, 15)
        out = outputs[np.ix_(i, j)].reshape(m*n, 25)
        if i is h is j:
            name = "sym2_matmul_6mult" if m == 2 else "sym3_matmul_18mult"
            if m == 3:
                local_layout = symmetric_layout(3)
                select = np.argmax(local_layout, axis=0)
                u, v, w = read_kernel(name, 6, 6, 18, 9)
                blocks.append((u @ left[select], v @ right[select], w @ out))
                continue
        if i is h or h is j:
            # Each symmetric matrix-vector product uses one term per unordered pair.
            size, columns = (m, n) if i is h else (n, m)
            u, v, w = [], [], []
            for col in range(columns):
                for row, other in combinations_with_replacement(range(size), 2):
                    aa = np.zeros((size, size), dtype=int)
                    bb = np.zeros((size, columns), dtype=int)
                    cc = np.zeros_like(bb)
                    if row == other:
                        aa[row, row] = 1
                        aa[row, row+1:] = -1
                        aa[:row, row] = -1
                        bb[row, col] = cc[row, col] = 1
                    else:
                        aa[row, other] = 1
                        bb[[row, other], col] = cc[[row, other], col] = 1
                    u.append(aa.ravel())
                    v.append(bb.ravel() if i is h else bb.T.ravel())
                    w.append(cc.ravel() if i is h else cc.T.ravel())
            # For the transposed product the symmetric coordinate forms are unchanged.
            factors = (np.array(u), np.array(v), np.array(w))
            if i is not h:
                factors = factors[1], factors[0], factors[2]
        elif (m, k, n) == (2, 3, 2):
            factors = rect
        else:
            factors = plain_scheme(m, k, n)
        u, v, w = factors
        blocks.append((u @ left, v @ right, w @ out))
    return tuple(np.concatenate(axis) for axis in zip(*blocks))


def normalize(uvw, divisor):
    factors = [matrix.copy() for matrix in uvw]
    remaining_per_term = []
    for r in range(len(factors[0])):
        remaining = divisor
        for matrix in factors:
            common = math.gcd(remaining, *map(int, matrix[r]))
            matrix[r] //= common
            remaining //= common
        remaining_per_term.append(remaining)
    common_divisor = math.lcm(*remaining_per_term)
    factors[2] *= np.array([common_divisor // d for d in remaining_per_term])[:, None]
    return tuple(factors), common_divisor


def additions(uvw):
    u, v, w = uvw
    return sum(int(np.maximum(np.count_nonzero(matrix, axis=1) - 1, 0).sum())
               for matrix in (u, v, w.T))


def score(uvw, divisor):
    return len(uvw[0]), divisor, additions(uvw)


def walk(binary, tensor, uvw, divisor, seed, prioritize_divisor=False):
    assert np.array_equal(reconstruction(uvw), divisor * tensor)
    lengths = tensor.shape
    data = [len(uvw[0]), *lengths, seed, RESTARTS, STEPS,
            divisor if prioritize_divisor else 1]
    for term in zip(*uvw):
        data.extend(int(x) for factor in term for x in factor)
    proc = subprocess.run([binary], input=" ".join(map(str, data)), text=True,
                          capture_output=True, check=True)
    rank, attempts, moves, reductions, *entries = map(int, proc.stdout.split())
    data = np.array(entries, dtype=np.int64).reshape(rank, sum(lengths))
    best = tuple(np.split(data, np.cumsum(lengths)[:-1], axis=1))
    assert np.array_equal(reconstruction(best), divisor * tensor)
    best, best_divisor = normalize(best, divisor)
    assert np.array_equal(reconstruction(best), best_divisor * tensor)
    return best, best_divisor, dict(seed=seed, attempts=attempts, accepted_moves=moves,
                                   reduction_events=reductions, prioritize_divisor=prioritize_divisor)


def certify(tensor, uvw, divisor, seed):
    # Check all coefficients independently in arbitrary-size integers and Arb.
    exact = tuple(matrix.astype(object) for matrix in uvw)
    shape = tensor.shape
    expected = tensor.astype(object)
    got = sum(np.multiply.outer(np.multiply.outer(a, b), c) for a, b, c in zip(*exact))
    assert np.array_equal(got, divisor * expected)
    ctx.prec = 256
    observed = arb(0)
    ua, va, wa = [[[arb(int(x)) for x in row] for row in matrix] for matrix in uvw]
    sparse = [[[(r, row[i]) for r, row in enumerate(matrix) if row[i]]
               for i in range(size)] for matrix, size in zip((ua, va, wa), shape)]
    for i, j, k in np.ndindex(shape):
        terms = {r: a for r, a in sparse[0][i]}
        terms = {r: terms[r]*b for r, b in sparse[1][j] if r in terms}
        residual = sum((terms[r]*c for r, c in sparse[2][k] if r in terms), arb(0))
        error = abs(residual / divisor - int(tensor[i, j, k])).upper()
        if error > observed:
            observed = error
    assert observed < arb("1e-60")
    rng = np.random.default_rng(seed)
    a = rng.integers(-10**12, 10**12 + 1, (TRIALS, shape[0])).astype(object)
    b = rng.integers(-10**12, 10**12 + 1, (TRIALS, shape[1])).astype(object)
    numerator = ((a @ exact[0].T) * (b @ exact[1].T)) @ exact[2]
    direct = (a[:, :, None] * b[:, None, :]).reshape(TRIALS, -1) @ expected.reshape(-1, shape[2])
    assert np.array_equal(numerator, divisor * direct)
    return dict(arb_grade="CERTIFIED_ARB_256B", arb_bits=ctx.prec,
                arb_max_residual=str(observed), basis_coefficients=tensor.size,
                integer_trial_grade="BOUNDED_FINITE_CHECK", exact_integer_trials=TRIALS,
                integer_input_bounds=[-10**12, 10**12], integer_trial_seed=seed)


def linear(coefficients, variables):
    terms = []
    for value, variable in zip(coefficients, variables):
        value = int(value)
        if value:
            magnitude = f"{abs(value)} * " if abs(value) > 1 else ""
            sign = (" - " if value < 0 else " + ") if terms else ("-" if value < 0 else "")
            terms.append(f"{sign}{magnitude}{variable}")
    return "".join(terms) or "0"


def lean_theorem(name, tensor, uvw, divisor):
    u, v, w = uvw
    a, b = [[f"{p}{i}" for i in range(n)] for p, n in zip("ab", tensor.shape)]
    pairs = [f"({x} * {y})" for x in a for y in b]
    m = [f"m{i}" for i in range(len(u))]
    lines = [f"/-- {len(u)} bilinear products with global divisor {divisor}. -/",
             f"theorem {name}_exact ({' '.join(a + b)} : R) :"]
    for label, left, right in zip(m, u, v):
        lines.append(f"    let {label} : R := ({linear(left, a)}) * ({linear(right, b)})")
    for k, coeff in enumerate(w.T):
        rhs = linear(coeff, m)
        lhs = linear(tensor[:, :, k].ravel(), pairs)
        if divisor != 1:
            lhs = f"{divisor} * ({lhs})"
        lines.append(f"    ({lhs} = {rhs})" + (" ∧" if k + 1 < len(w.T) else " := by"))
    lines.extend(["  dsimp only", "  repeat' first | apply And.intro | ring", ""])
    return "\n".join(lines)

# Integer rank-one tensor moves adapted from the repository's flip graph.
# For a common first factor, (a,b,c)+(a,d,e) becomes
# (a,b+s*d,c)+(a,d,e-s*c). All three choices of common factor are used.
C_SOURCE = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { CAPACITY = 140, WIDTH = 25, LIMIT = 8 };
typedef struct { int8_t f[3][WIDTH]; } Term;
typedef struct { int count; Term terms[CAPACITY]; } Scheme;
static int width[3];
static uint64_t rng;

static uint64_t random_word(void) {
    rng ^= rng >> 12;
    rng ^= rng << 25;
    rng ^= rng >> 27;
    return rng * UINT64_C(0x2545F4914F6CDD1D);
}

static int sign_match(const Term *a, const Term *b, int mode) {
    if (!memcmp(a->f[mode], b->f[mode], width[mode])) return 1;
    for (int i = 0; i < width[mode]; ++i)
        if (a->f[mode][i] != -b->f[mode][i]) return 0;
    return -1;
}

static int weight(const Term *t, int mode) {
    int total = 0;
    for (int i = 0; i < width[mode]; ++i) total += t->f[mode][i] != 0;
    return total;
}

static int support(const Scheme *s) {
    int total = 0;
    for (int i = 0; i < s->count; ++i)
        for (int m = 0; m < 3; ++m) total += weight(&s->terms[i], m);
    return total;
}

/* Smaller scores mean fewer terms need a denominator after content extraction.
   Divisors used by the experiment are powers of two. */
static int division_cost(const Scheme *s, int divisor) {
    if (divisor == 1) return 0;
    int cost = 0;
    for (int i = 0; i < s->count; ++i) {
        int remaining = divisor;
        for (int mode = 0; mode < 3; ++mode) {
            int bits = 0;
            for (int k = 0; k < width[mode]; ++k) bits |= abs(s->terms[i].f[mode][k]);
            while (remaining > 1 && !(bits & 1)) {
                remaining /= 2;
                bits /= 2;
            }
        }
        cost += remaining - 1;
    }
    return cost;
}

static int combine(Term *target, const Term *other, int mode, int sign) {
    for (int i = 0; i < width[mode]; ++i) {
        int x = target->f[mode][i] + sign * other->f[mode][i];
        if (abs(x) > LIMIT) return 0;
        target->f[mode][i] = x;
    }
    return 1;
}

static int reduce(Scheme *s, int index) {
    int reductions = 0;
    while (index < s->count) {
        Term *t = &s->terms[index];
        if (!weight(t, 0) || !weight(t, 1) || !weight(t, 2)) {
            *t = s->terms[--s->count];
            return reductions + 1;
        }
        int merged = 0;
        for (int j = 0; j < s->count && !merged; ++j) {
            if (j == index) continue;
            const Term *other = &s->terms[j];
            int sign[3];
            for (int m = 0; m < 3; ++m) sign[m] = sign_match(t, other, m);
            for (int m = 0; m < 3 && !merged; ++m) {
                int scale = sign[(m+1)%3] * sign[(m+2)%3];
                Term sum = *t;
                if (scale && combine(&sum, other, m, scale)) {
                    *t = sum;
                    s->terms[j] = s->terms[--s->count];
                    if (index == s->count) index = j;
                    ++reductions;
                    merged = 1;
                }
            }
        }
        if (!merged) break;
    }
    return reductions;
}

static int flip(Scheme *s, int i, int j, int mode, int match, int sign) {
    Term a = s->terms[i], b = s->terms[j];
    if (!combine(&a, &b, (mode+1)%3, sign) ||
        !combine(&b, &a, (mode+2)%3, -sign*match)) return 0;
    s->terms[i] = a;
    s->terms[j] = b;
    return 1;
}

/* Split a term and transfer one part to the other term by a flip.
   This enables moves between components of the fixed-rank flip graph. */
static int expand(Scheme *s, int i, int j, int mode, int sign) {
    int bmode = (mode+1)%3, cmode = (mode+2)%3;
    Term a = s->terms[i], b = s->terms[j], transfer = b, rest = b;
    memcpy(transfer.f[cmode], a.f[cmode], WIDTH);
    if (!combine(&rest, &a, cmode, -1) ||
        !combine(&a, &b, mode, sign) ||
        !combine(&transfer, &a, bmode, -sign)) return 0;
    s->terms[i] = a;
    s->terms[j] = transfer;
    s->terms[s->count++] = rest;
    return 1;
}

int main(void) {
    Scheme initial = {0};
    int restarts, steps, divisor;
    unsigned long long seed;
    if (scanf("%d%d%d%d%llu%d%d%d", &initial.count, &width[0], &width[1], &width[2],
              &seed, &restarts, &steps, &divisor) != 8 || initial.count >= CAPACITY - 2) return 1;
    rng = seed;
    for (int i = 0; i < initial.count; ++i)
        for (int m = 0; m < 3; ++m)
            for (int k = 0; k < width[m]; ++k) {
                int x;
                if (scanf("%d", &x) != 1 || abs(x) > 127) return 1;
                initial.terms[i].f[m][k] = x;
            }

    Scheme best = initial;
    int best_support = support(&best);
    int best_division = division_cost(&best, divisor);
    int moves = 0, reductions = 0;
    for (int restart = 0; restart < restarts; ++restart) {
        Scheme current = restart % 3 ? best : initial;
        for (int step = 0; step < steps; ++step) {
            if (step % 521 == 0 && step) current = best;
            int i = random_word() % current.count;
            int j = random_word() % current.count;
            int mode = random_word() % 3;
            int sign = random_word() & 1 ? 1 : -1;
            int moved = 0;
            int previous_count = current.count;
            if (step % 127 == 0 && current.count <= best.count && i != j)
                moved = expand(&current, i, j, mode, sign);
            else {
                for (int trial = 0; trial < current.count && !moved; ++trial, j = (j+1)%current.count) {
                    if (j == i) continue;
                    int match = sign_match(&current.terms[i], &current.terms[j], mode);
                    if (match) moved = flip(&current, i, j, mode, match, sign);
                    if (moved) break;
                }
            }
            if (!moved) continue;
            ++moves;
            // A reduction can move the last term into a different position.
            // Rescan until the scheme reaches a fixed point.
            int merged = reduce(&current, i);
            if (!merged) merged = reduce(&current, j);
            if (!merged && current.count > previous_count)
                merged = reduce(&current, current.count-1);
            while (merged) {
                reductions += merged;
                merged = 0;
                for (int k = 0; k < current.count; ++k) merged += reduce(&current, k);
            }
            if (current.count <= best.count) {
                int cost = support(&current);
                int division = division_cost(&current, divisor);
                if (current.count < best.count || division < best_division ||
                    (division == best_division && cost < best_support)) {
                    best = current;
                    best_support = cost;
                    best_division = division;
                }
            }
        }
    }
    printf("%d %d %d %d\n", best.count, restarts*steps, moves, reductions);
    for (int i = 0; i < best.count; ++i)
        for (int m = 0; m < 3; ++m)
            for (int k = 0; k < width[m]; ++k)
                printf("%d ", best.terms[i].f[m][k]);
    return 0;
}
"""

# Khoruzhii, Gelß and Pokutta, ISSAC 2026. Pinned public Z decomposition.
SYM59_SOURCE = (
    "https://github.com/khoruzhii/flip-cpd/blob/9eeb17f487f14103d7128cf290ae61535d8983b1/"
    "data/schemes_paper/ss-555-rank59-rec-0-0-0-z.txt"
)
SYM59 = """
m1  = (a1 + a2 - a3 + a4 + a5)(b1 - b2 + b3 + b4 + b5)
m2  = (a7 - a8)(2b3 + b4 + b6 - b7 - b8 - b9 - b11)
m3  = (a3 + a7)(b2 - b3 + b7 - b10)
m4  = (a5 + a9 - a12 - a14 + a15)(b5 - b9 + b12 + b14 + b15)
m5  = (a9)(b2 - b5 - b6 + b7 + b8 + 2b9 - b12 - b14 - b15)
m6  = (a2 + a4 - a5 + a6 + a7 + a9 + 2a14)(b2 - b8)
m7  = (a5 - a7 + a8 - a14)(2b2 - b8 - b9)
m8  = (a3 + a4 + a7 + a8 - a10 + a12 + a13 - a14)(b11)
m9  = (a2 + a5 + a6 - a7 + a8 + 2a9 - a12 + a14 + a15)(b9)
m10 = (a1 + a2 - 2a3 + a4 + a5 - a7 + a10 - a11 - a12)(b3)
m11 = (a5 - a14)(b4 - b14)
m12 = (a5 - a15)(b9 - b15)
m13 = (a5)(b1 - b2 + b3 + b4 + b9 - b12 - b14 - b15)
m14 = (a3)(b1 - b2 + 2b3 + b4 + b5 - b7 + b10 + b11 + b12)
m15 = (a3 + a7 - a10 - a11 + 2a12)(b3 - b7 + b10 + b12)
m16 = (a1 + 2a2 - a3 + a4 + a5 + a6 - a7 + a8 + a9)(b2)
m17 = (a8 + a11)(b7 - b11)
m18 = (a4 - a13)(b8 - b13)
m19 = (a3 + a7 - a10 - a11 + a12 + a14)(b11 + b12)
m20 = (a4 + a8 + a11 + a13 - 2a14)(b4 - b8 + b13 + b14)
m21 = (a8 + a13)(b4 - 2b8 + b13)
m22 = (a4 - a14)(b5 - b14)
m23 = (a5 + a9 + a11 - a12 - a14 + a15)(b12 - b14)
m24 = (a5 + a9 - a14 + a15)(b5 - b9 + b12 + b15)
m25 = (a4 + a5 + a8 + a9 + a11 - a12 + a13 - 2a14 + a15)(b14)
m26 = (a4 + a8)(b2 - b4 + b8 - b13)
m27 = (a3 - a12)(b5 + b12)
m28 = (a2 + a4 + a6 - a7 + 2a8 + a9 - a11 + a13 + a14)(b8)
m29 = (a8)(b2 - b4 - b6 + b7 + 2b8 + b9 - b11 - b13 - b14)
m30 = (a2)(b1 - 2b2 + b3 + b4 + b5 + b6 - b7 - b8 - b9)
m31 = (a2 + a3 + a6 + a8 + a9 - a10 + a11 + a12)(b7)
m32 = (a4)(b1 - b2 + b3 + b5 + b8 - b11 - b13 - b14)
m33 = (a4 - a11)(b3 - b11)
m34 = (a5 - a12)(b3 - b12)
m35 = (a5 + a9)(b2 - b5 + b9 - b15)
m36 = (a7 + a11)(b8 + b11)
m37 = (a2 + a4 - a8 - a13)(b4 - b8)
m38 = (a1 + a2 - a3 + a4 - a9 + a12 - a14 - a15)(b5)
m39 = (a3 + a7 - a10 - a11 + a12)(b3 - b7 + b10 + b11 + b12)
m40 = (a7 + a10)(b3 + b10)
m41 = (a1 + a2 - a3 + a5 - a8 + a11 - a13 - a14)(b4)
m42 = (a7)(b2 + b3 - b6 + b8 + b9 + b10 + b11 + b12)
m43 = (a3 - a10)(2b3 - b7 + b10)
m44 = (a7 + a12)(b9 + b12)
m45 = (a4 + a8 + a11 + a13 - a14)(b4 - b8 + b11 + b13 + b14)
m46 = (a4 + a8 + a13 - a14)(b4 - b8 - b11 + b13)
m47 = (a2 + a7 - 2a8)(b2 - b3 - b4 - b6 + b7 + b8)
m48 = (a2 + a5 - a9 - a15)(b5 - b9)
m49 = (a8 + a14)(b9 - b14)
m50 = (a3 + a7 - a10 + a12)(b3 - b7 + b10 - b11)
m51 = (a3 - a11)(b4 + b11)
m52 = (a5 + a9 - a12 + a15)(b5 - b9 + b14 + b15)
m53 = (a9 + a12)(b7 - b12)
m54 = (a9 + a15)(b5 - 2b9 + b15)
m55 = (a2 + a6 - a7 + a8 + a9)(b2 - b6 + b7 + b8 + b9)
m56 = (a3 - a5 + a7 - a9 - a10 - a11 + 2a12 + a14 - a15)(b12)
m57 = (a9 + a14)(b8 - b14)
m58 = (a2 + a3 - a7 - a10)(b3 - b7)
m59 = (a4 + a8 + a11 - a12 + a13 - a14)(b11 + b14)

c1  = m1 - m2 + m3 + m4 - m6 - m7 - m10 + m11 - m13 + m14 - m15 + m16 + m18 - m21 + m22 - m24 - m27 - m28 - m29 - m30 - m32 + m33 + m34 - m36 - m38 + m39 - m41 - m43 - m47 + m48 + m49 + m50 - m51 - m52 + m54
c2  = -m2 + m3 - m6 - m7 + m16 + m18 - m20 - 2m21 - m28 - m29 - m36 - m37 + m40 + m43 + m45 + m46 - m47 + m49 - m58
c3  = m10 + m15 - m33 - m34 - m39 + m40 + 2m43 - m50 - m58
c4  = -m11 - m20 - m21 - m37 + m41 + m45 + m46 + m51
c5  = -m4 - m22 + m24 + m27 + m38 - m48 + m52 - m54
c6  = m2 + m6 + m7 + m12 + m20 + m21 - m26 + m28 + m29 + m30 - m35 + m36 - m45 - m46 + m47 - m48 - m49 - m54
c7  = m2 + m4 + m5 + m6 + m7 + m9 - m15 - m17 - m18 + 2m20 + 3m21 - m24 - m26 + 2m28 + 2m29 + m31 - m35 + 2m36 + m37 + m39 - m42 - m43 + m44 - 2m45 - 2m46 + m47 - 2m49 + m50 - m52 - m53 + m54 - m55 - m57 + m58
c8  = -m15 - m17 + m31 + m39 - m43 + m50 - m53 + m58
c9  = -m18 + m20 + 2m21 + m28 + m36 + m37 - m45 - m46 - m57
c10 = m4 + m9 - m12 - m24 + m44 + m48 - m49 - m52 + 2m54
c11 = m3 + m14 - m15 - m27 + m39 - m43 + m50 - m51
c12 = m3 - m15 + m36 + m39 + m40 - m42 + m44 + m50
c13 = m15 - m39 + m40 + m43 - m50
c14 = -m8 + m36 + m45 - m46 + m51 - m59
c15 = -m4 - m23 + m24 + m27 + m44 - m56
c16 = -m18 - m20 - m22 + m26 + m32 - m33 + m45 + m46
c17 = m17 - m20 - m21 + m26 - m29 + m45 + m46 + m49
c18 = m8 + m17 + m19 + m33 - m39 + m50
c19 = m18 - m20 - m21 + m45 + m46
c20 = -m4 + m22 + m23 + m25 + m49 + m52
c21 = -m4 - m11 - m12 + m13 + m24 - m34 + m35 + m52
c22 = -m4 - m5 + m24 + m35 + m52 + m53 - m54 + m57
c23 = m15 + m19 + m34 - m39 + m53 - m56
c24 = m11 - m20 + m25 + m45 + m57 - m59
c25 = -m4 + m12 + m24 + m52 - m54

"""

# Perminov's published integral 3x3 scheme, arranged as independent linear forms.
MAT333_SOURCE = (
    "https://github.com/dronperminov/FastMatrixMultiplication/blob/"
    "b9778e84aaeb0e145ad3c873a47235975b3bc52a/"
    "schemes/known/a_60_addition/3x3x3_m23_additions60_ZT.json"
)
MAT333_SPARSE = """
m1 = (-a2 - a3)(-b8)
m2 = (-a4 + a5 - a8)(-b5 + b8)
m3 = (a2 - a4)(b1 + b2 - b3 + b5 - b8)
m4 = (-a1 + a4)(-b1 + b3)
m5 = (-a6)(b6 - b9)
m6 = (-a5 - a6 + a8 + a9)(b8)
m7 = (-a9)(-b3 + b8 + b9)
m8 = (-a5 - a6 + a8)(b6 + b8)
m9 = (-a8)(-b4)
m10 = (a2 + a6)(-b6 - b7 + b9)
m11 = (-a1 + a4 - a7 - a9)(b3 - b7)
m12 = (-a7)(b2)
m13 = (a1 + a3 - a4 - a6 + a7 + a9)(-b7)
m14 = (-a1 + a2)(b1 + b2 - b3)
m15 = (-a4)(b3)
m16 = (a1 - a4 + a7)(b1 - b7)
m17 = (a8)(b5 + b6)
m18 = (a2 + a3)(-b7 + b9)
m19 = (-a7 - a9)(b3)
m20 = (-a2)(-b1 - b2 + b3 - b4 - b5 + b6 + b7 + b8 - b9)
m21 = (-a2 + a5)(b4)
m22 = (-a5 - a6)(-b6)
m23 = (a4)(b2 + b5 - b8)
c1 = -m3 + m4 + m5 - m10 - m11 - m13 - m15 + m19 + m20 - m23
c2 = m1 + m3 - m4 - m14 + m23
c3 = m5 - m10 - m11 - m13 - m15 + m18 + m19
c4 = -m3 + m5 - m10 - m15 + m20 + m21 - m23
c5 = -m2 - m8 + m17 - m22 + m23
c6 = m5 - m15 + m22
c7 = -m4 + m9 + m11 + m16 - m19
c8 = m6 - m8 - m12 + m17 - m22
c9 = -m6 - m7 + m8 - m19 + m22

"""


# Smirnov's integer scheme from the same pinned catalog. Each line stores
# row-major coefficients of one rank-one term in trace-factor convention.
SMIRNOV_SOURCE = (
    "https://github.com/dronperminov/FastMatrixMultiplication/blob/"
    "b9778e84aaeb0e145ad3c873a47235975b3bc52a/schemes/known/classic/Smirnov-333-23-139.m"
)
SMIRNOV = """
00000000+ -00-00+00 -++000000
0000+000+ 000-000+0 0-000+000
++0000++0 00000+000 000-00+00
-00+00000 0++000000 0000000+0
000000--0 0-0000000 000-0++0-
0000++000 0000000+0 0+0++0000
000-0000- +00000000 0-0000000
000000+0+ +00000000 00+00000-
0000+0000 0-00+00-0 0000++0-0
0000+00-0 0+0+-0000 00000+000
0000000-- 000+00000 00-00-000
00-0++000 0000++0-0 000+000+0
00+00000+ 000000+0+ +00000000
+00000+00 +0+00-000 00000000+
-0000000+ +0000000+ -0000000+
00-00+000 0000--0++ 0000000+0
0--0++000 0000--000 000+00000
00000-00+ 000000-+0 0+0000000
-00000--0 0-000-000 000+00-0+
-0-000000 00000000+ +00000--0
+00000000 0--00000+ 000000--+
000--0000 0+0000000 0000-00+0
0-000000+ 000+00000 -00000000
"""


def smirnov_seed():
    symbols = {"-": -1, "0": 0, "+": 1}
    terms = np.array([[[symbols[c] for c in form] for form in line.split()]
                      for line in SMIRNOV.strip().splitlines()])
    u, v, trace = terms.transpose(1, 0, 2)
    return u, v, trace.reshape(-1, 3, 3).transpose(0, 2, 1).reshape(-1, 9)


def rectangular_seed():
    return read_kernel("rect232_matmul_11mult", 6, 6, 11, 4)


def mat333_rect_seed(rect):
    """Embed rank 11 on the leading 2x3 @ 3x2 block and add the 15 border terms."""
    left = np.eye(9, dtype=int)[:6]
    right = np.eye(9, dtype=int)[[0, 1, 3, 4, 6, 7]]
    out = np.eye(9, dtype=int)[[0, 1, 3, 4]]
    u, v, w = (factor @ mapping for factor, mapping in zip(rect, (left, right, out)))
    a, b, c = plain_scheme(3, 3, 3)
    border = np.array([i == 2 or j == 2 for i, _, j in product(range(3), repeat=3)])
    return tuple(np.vstack((base, extra[border])) for base, extra in zip((u, v, w), (a, b, c)))


def main():
    rect = rectangular_seed()
    layout = symmetric_layout(5)
    sym = np.einsum("ia,jb,ijk->abk", layout, layout, reference(5, 5, 5))
    cases = [(name, tensor, 256, seeds) for name, tensor, seeds in clifford_seeds()]
    cases.extend([
        ("sym5", sym, 125, [
            ("2+3 symmetric and rectangular blocks", symmetric_blocks(rect), 1),
            ("Khoruzhii–Gelß–Pokutta", named_factors(SYM59, 15, 15), 1),
        ]),
        ("mat333", reference(3, 3, 3), 27, [
            ("Laderman", read_kernel("mat333_23mult", 9, 9, 23, 9), 1),
            ("published 60-addition seed in expanded form", named_factors(MAT333_SPARSE, 9, 9), 1),
            ("rank-11 rectangular block plus border", mat333_rect_seed(rect), 1),
            ("Smirnov", smirnov_seed(), 1),
        ]),
    ])
    compiler = subprocess.run(["gcc", "--version"], check=True, text=True,
                              capture_output=True).stdout.splitlines()[0]
    summary = dict(
        clifford_coordinate_trials=CLIFFORD_COORDINATE_TRIALS,
        compiler=compiler, compiler_flags=["-O3"], search_grade="BOUNDED_FINITE_CHECK",
        search_restarts_per_seed=RESTARTS, search_iterations_per_restart=STEPS,
        additions_model="Nonzero terms minus one per expanded linear form, with no sharing. "
                        "Counts additions and subtractions. Signs and constant scalings are separate.",
        sources={"sym5_published_seed": SYM59_SOURCE, "mat333_sparse_seed": MAT333_SOURCE,
                 "smirnov_seed": SMIRNOV_SOURCE,
                 "flip_graph_method": "https://arxiv.org/abs/2212.01175"},
        kernels={},
    )
    lean = [
        "import Mathlib.Tactic.Ring", "",
        "/-! Cleared-denominator bilinear identities generated by exp25_bilinear_frontier.py.",
        "Clifford basis blades are indexed by increasing generator bit masks.",
        "Symmetric inputs use the row-major upper triangle. Matrix outputs are row-major. -/",
        "", "namespace EML.BilinearFrontier", "",
        "set_option maxRecDepth 4096", "set_option maxHeartbeats 0", "",
        "variable {R : Type*} [CommRing R]", "",
    ]
    with tempfile.TemporaryDirectory(prefix="bilinear-frontier-") as build:
        # Compiler products are temporary and kept outside the repository.
        binary = Path(build) / "flip"
        subprocess.run(["gcc", "-O3", "-std=c99", "-x", "c", "-", "-o", binary],
                       input=C_SOURCE, text=True, check=True)
        for index, (name, tensor, naive, seeds) in enumerate(cases):
            metadata = []
            best = None
            for number, (origin, uvw, divisor) in enumerate(seeds):
                assert np.array_equal(reconstruction(uvw), divisor * tensor), origin
                initial, initial_divisor = normalize(uvw, divisor)
                start = score(initial, initial_divisor)
                candidate, candidate_divisor, budget = walk(binary, tensor, uvw, divisor,
                                                           90210 + 13*index + number,
                                                           prioritize_divisor=name == "cl31" and number == 1)
                found = score(candidate, candidate_divisor)
                metadata.append(dict(origin=origin, initial_score=start, search_score=found, **budget))
                print(f"{name} / {origin}: {start} -> {found}, {budget}", flush=True)
                for factors, d, step in ((initial, initial_divisor, "seed"),
                                         (candidate, candidate_divisor, "walk")):
                    if best is None or score(factors, d) < score(best[0], best[1]):
                        best = factors, d, f"{origin} ({step})"
            uvw, divisor, provenance = best
            rank = len(uvw[0])
            result = dict(multiplications=rank, divisor=divisor, additions=additions(uvw),
                          naive_multiplications=naive, reduction_fraction=(naive-rank)/naive,
                          provenance=provenance, searches=metadata,
                          lean_theorem=f"EML.BilinearFrontier.{name}_exact",
                          **certify(tensor, uvw, divisor, 700 + index))
            if name == "mat333":
                result["rank_below_23_found"] = rank < 23
                result["laderman_additions"] = metadata[0]["initial_score"][2]
            if name == "cl31":
                result["divisor_one_found_at_best_rank"] = divisor == 1
            summary["kernels"][name] = result
            lean.append(lean_theorem(name, tensor, uvw, divisor))
    lean.extend([*(f"#print axioms EML.BilinearFrontier.{name}_exact" for name, *_ in cases),
                 "", "end EML.BilinearFrontier", ""])
    lean_source = "\n".join(lean)
    assert not re.search(r"\b(?:sorry|admit|axiom)\b", lean_source)
    (ROOT / "lean/EML/BilinearFrontier.lean").write_text(lean_source)
    lake = Path.home() / ".elan/bin/lake"
    lean_run = subprocess.run([lake, "env", "lean", "EML/BilinearFrontier.lean"],
                              cwd=ROOT / "lean", text=True, capture_output=True)
    print(lean_run.stdout, end="")
    print(lean_run.stderr, end="", file=sys.stderr)
    lean_run.check_returncode()
    audit = dict(re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", lean_run.stdout))
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    for result in summary["kernels"].values():
        dependencies = [entry.strip() for entry in audit[result["lean_theorem"]].split(",")
                        if entry.strip()]
        assert set(dependencies) <= allowed
        result.update(lean_grade="PROVED_LEAN4", lean_axioms=dependencies)
    summary.update(lean_exit_code=lean_run.returncode, lean_sorry_count=0, lean_custom_axiom_count=0)
    Path(__file__).with_name("exp25_bilinear_frontier_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
