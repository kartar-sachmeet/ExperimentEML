"""Bit-exact golden model for the B1 signed-LNS backward EML core (Claude, round 1).

Number formats (identical in RTL):
  F36  value word: [35] sign, [34:27] biased exponent E (E == 0 is zero, no
       subnormals, E == 255 never produced), [26:0] fraction. value =
       (-1)^s * 2^(E-127) * (1 + F/2^27).
  LOG  signed fixed point Q8.24 (units 2^-24) holding log2|v|; the tape stores
       two 32-bit LOG words per gate and context (L_exp_x = x*log2(e), L_y).

Every product in the datapath is a log-domain addition; log2 and 2^x use
2048-entry tables with linear interpolation whose slope*remainder product is a
gated shift-add sum in the RTL. Constant multiplications by log2(e) and ln(2)
are fixed shift-add trees. Python below uses `*` freely: it is the oracle, not
the hardware; every product it forms is one the RTL forms by shifts and adds
(checked bit-exactly in CXXRTL).
"""
from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# ----------------------------------------------------------------------------
# Format constants
# ----------------------------------------------------------------------------
FB = 27                      # fraction bits
FMASK = (1 << FB) - 1
EMAX = 254
LQ = 24                      # LOG fractional bits (Q8.24)
L32MIN, L32MAX = -(1 << 31), (1 << 31) - 1

K_LOG, R_LOG, G_LOG = 11, 16, 4     # log2 table: index bits, remainder bits, guard bits
K_EXP, R_EXP, G_EXP = 11, 13, 3     # exp2 table
C_LOG2E = round(math.log2(math.e) * 2**32)   # Q1.32, used as X(Q.28) * C >> 36 -> Q.24
C_LN2 = round(math.log(2) * 2**32)           # Q0.32, used as Ly(Q.24) * C >> 30 -> Q.26


def csd(c: int):
    """Canonical signed digit expansion: list of (shift, +1/-1)."""
    out, i = [], 0
    while c:
        if c & 1:
            d = 2 - (c & 3)
            out.append((i, d))
            c -= d
        c >>= 1
        i += 1
    return out


# ----------------------------------------------------------------------------
# Tables (minimax-centred linear interpolation, first entry exact)
# ----------------------------------------------------------------------------
def _build_table(f, K, unit_bits, convex):
    n = 1 << K
    A = np.zeros(n, dtype=np.int64)
    D = np.zeros(n, dtype=np.int64)
    ts = np.linspace(0.0, 1.0, 257)
    for k in range(n):
        x0, x1 = k / n, (k + 1) / n
        f0, f1 = f(x0), f(x1)
        err = f(x0 + ts / n) - (f0 + (f1 - f0) * ts)   # >= 0 concave, <= 0 convex
        shift = 0.0 if k == 0 else (err.min() if convex else err.max()) / 2
        A[k] = round((f0 + shift) * 2**unit_bits)
        D[k] = round(f1 * 2**unit_bits) - round(f0 * 2**unit_bits)
    return A, D


LOG_A, LOG_D = _build_table(lambda x: np.log2(1.0 + x), K_LOG, LQ + G_LOG, convex=False)
EXP_A, EXP_D = _build_table(lambda x: np.exp2(x) - 1.0, K_EXP, FB + G_EXP, convex=True)
# Rounding constants are folded into the stored A (A' = A + half output ulp), so
# the hardware forms T = A' + floor(D*r / 2^R) and keeps T >> G.
LOG_A = LOG_A + (1 << (G_LOG - 1))
EXP_A = EXP_A + (1 << (G_EXP - 1))
LOG_AW, LOG_DW = 28, 18
EXP_AW, EXP_DW = 30, 20
assert LOG_A.min() >= 0 and LOG_A.max() < 2**LOG_AW and LOG_D.min() >= 0 and LOG_D.max() < 2**LOG_DW
assert EXP_A.min() >= 0 and EXP_A.max() < 2**EXP_AW and EXP_D.min() >= 0 and EXP_D.max() < 2**EXP_DW


def write_tables(d: Path = HERE):
    with open(d / "log_rom.hex", "w") as fh:
        for a, b in zip(LOG_A, LOG_D):
            fh.write("%012x\n" % ((int(a) << LOG_DW) | int(b)))
    with open(d / "exp_rom.hex", "w") as fh:
        for a, b in zip(EXP_A, EXP_D):
            fh.write("%013x\n" % ((int(a) << EXP_DW) | int(b)))


# ----------------------------------------------------------------------------
# Scalar conversion helpers (host side, exact)
# ----------------------------------------------------------------------------
def f36_from_float(x: float) -> int:
    """Round a Python float to F36 (round half up on magnitude)."""
    if x == 0.0 or not math.isfinite(x):
        if math.isfinite(x):
            return 0
        raise ValueError("non-finite")
    s = 1 if x < 0 else 0
    fr = Fraction(abs(x))
    e = math.floor(math.log2(abs(x)))
    while fr >= Fraction(2) ** (e + 1):
        e += 1
    while fr < Fraction(2) ** e:
        e -= 1
    m = fr / Fraction(2) ** e * (1 << FB)          # in [2^27, 2^28)
    mi = math.floor(m + Fraction(1, 2))
    if mi == 1 << (FB + 1):
        mi >>= 1
        e += 1
    E = e + 127
    if E > EMAX:
        return (s << 35) | (EMAX << FB) | FMASK
    if E < 1:
        return 0
    return (s << 35) | (E << FB) | (mi - (1 << FB))


def f36_to_float(w) -> np.ndarray:
    w = np.asarray(w, dtype=np.int64)
    s = (w >> 35) & 1
    E = (w >> FB) & 255
    F = w & FMASK
    v = np.ldexp((F + (1 << FB)).astype(np.float64), (E - 127 - FB).astype(np.int64))
    v = np.where(E == 0, 0.0, v)
    return np.where(s == 1, -v, v)


# ----------------------------------------------------------------------------
# Vectorised bit-exact primitives (int64 numpy arrays)
# ----------------------------------------------------------------------------
I = np.int64


def unpack(w):
    w = np.asarray(w, dtype=I)
    return (w >> 35) & 1, (w >> FB) & 255, w & FMASK


def pack(s, E, F):
    out = (I(s) << 35) | (I(E) << FB) | I(F)
    return np.where(E == 0, 0, out).astype(I)


def bitlen(x):
    """bit_length for 0 <= x < 2^53 (exact via frexp)."""
    x = np.asarray(x, dtype=I)
    _, e = np.frexp(x.astype(np.float64))
    return np.where(x == 0, 0, e).astype(I)


def fneg(w):
    w = np.asarray(w, dtype=I)
    return np.where(((w >> FB) & 255) == 0, 0, w ^ (I(1) << 35)).astype(I)


def fshr(w, k):
    """Multiply by 2^-k (exponent decrement, flush to zero)."""
    s, E, F = unpack(w)
    E2 = E - k
    return np.where((E == 0) | (E2 < 1), 0, pack(s, np.maximum(E2, 0), F)).astype(I)


def fadd(a, b):
    a = np.asarray(a, dtype=I)
    b = np.asarray(b, dtype=I)
    a, b = np.broadcast_arrays(a, b)
    sa, Ea, Fa = unpack(a)
    sb, Eb, Fb = unpack(b)
    ka = (Ea << FB) | Fa
    kb = (Eb << FB) | Fb
    sw = kb > ka
    s1 = np.where(sw, sb, sa); E1 = np.where(sw, Eb, Ea); F1 = np.where(sw, Fb, Fa)
    s2 = np.where(sw, sa, sb); E2 = np.where(sw, Ea, Eb); F2 = np.where(sw, Fa, Fb)
    m1 = ((F1 | (I(1) << FB)) << 3)
    t2 = ((F2 | (I(1) << FB)) << 3)
    d = E1 - E2
    dc = np.minimum(d, 31)
    sh = t2 >> dc
    st = ((t2 & ((I(1) << dc) - 1)) != 0).astype(I)
    m2 = np.where(d >= 31, 1, sh | st)
    m2 = np.where(E2 == 0, 0, m2)
    S = np.where(s1 == s2, m1 + m2, m1 - m2)
    p = bitlen(S) - 1
    Sn = np.where(p == 31, S >> 1, S << np.clip(30 - p, 0, 31))
    En = np.where(p == 31, E1 + 1, E1 - (30 - p))
    mant = (Sn >> 3) + ((Sn >> 2) & 1)
    carry = mant >> (FB + 1)
    mant = np.where(carry == 1, mant >> 1, mant)
    En = En + carry
    ovf = En > EMAX
    res = pack(s1, np.clip(En, 0, EMAX), np.where(ovf, FMASK, mant & FMASK))
    res = np.where(ovf, (s1 << 35) | (I(EMAX) << FB) | FMASK, res)
    res = np.where((S == 0) | (En < 1), 0, res)
    res = np.where(Ea == 0, b, np.where(Eb == 0, a, res))
    return res.astype(I)


def flog2(w):
    """Return (L Q8.24 int64, sign, is_zero)."""
    s, E, F = unpack(w)
    k = F >> R_LOG
    r = F & ((1 << R_LOG) - 1)
    T = LOG_A[k] + ((LOG_D[k] * r) >> R_LOG)
    frac = T >> G_LOG
    L = np.minimum(((E - 127) << LQ) + frac, L32MAX)    # only the largest F36 reaches 2^31
    return L.astype(I), s, (E == 0)


def fexp2(L):
    """2^(L/2^24) as F36 (positive). Returns (word, ovf, udf)."""
    L = np.asarray(L, dtype=I)
    n = L >> LQ
    q = L & ((1 << LQ) - 1)
    k = q >> R_EXP
    r = q & ((1 << R_EXP) - 1)
    T = EXP_A[k] + ((EXP_D[k] * r) >> R_EXP)
    F = np.minimum(T >> G_EXP, FMASK)
    E = n + 127
    ovf = E > EMAX
    udf = E < 1
    w = np.where(ovf, (I(EMAX) << FB) | FMASK, (np.clip(E, 0, EMAX) << FB) | F)
    w = np.where(udf, 0, w)
    return w.astype(I), ovf, udf


def _mul_split(x, c, rshift):
    """floor((x*c + 2^(rshift-1)) / 2^rshift) exactly in int64 (c < 2^33)."""
    chi, clo = c >> 16, c & 0xFFFF
    A = x * I(chi)
    B = x * I(clo)
    return (A + ((B + (I(1) << (rshift - 1))) >> 16)) >> (rshift - 16)


def x_to_q28(w):
    """F36 -> signed fixed Q7.28 (truncate), saturation flag for |x| >= 128."""
    s, E, F = unpack(w)
    m = F | (I(1) << FB)
    up = np.clip(E - 126, 0, 7)
    dn = np.clip(126 - E, 0, 63)
    X = np.where(E >= 126, m << up, m >> dn)
    X = np.where(E == 0, 0, X)
    sat = E >= 134
    return np.where(s == 1, -X, X).astype(I), sat, s


def fixed26_to_f36(q):
    """Signed fixed (units 2^-26, |q| < 2^34) -> F36, round half up."""
    q = np.asarray(q, dtype=I)
    s = (q < 0).astype(I)
    m = np.abs(q)
    p = bitlen(m) - 1
    sh = p - FB
    rnd = np.where(sh >= 1, (m + (I(1) << np.clip(sh - 1, 0, 62))) >> np.clip(sh, 0, 62), 0)
    mant = np.where(sh >= 1, rnd, m << np.clip(-sh, 0, 62))
    carry = mant >> (FB + 1)
    mant = np.where(carry == 1, mant >> 1, mant)
    E = 127 + p - 26 + carry
    w = (s << 35) | (np.clip(E, 0, 255) << FB) | (mant & FMASK)
    return np.where(m == 0, 0, w).astype(I)


def eml_fwd(x, y):
    """z = exp(x) - ln(y). Returns z, Lexp(tape), Ly(tape), gate0, ovf."""
    X, sat, sx = x_to_q28(x)
    Eq = _mul_split(X, C_LOG2E, 36)                      # Q.24, |Eq| < 2^32
    Eq = np.where(sat, np.where(sx == 1, -(I(1) << 33), (I(1) << 33) - 1), Eq)
    expx, ovf1, _ = fexp2(Eq)
    Ly, sy, zy = flog2(y)
    Ly = np.where(zy, L32MIN, Ly)
    gate0 = (sy == 1) | zy
    lnq = _mul_split(Ly, C_LN2, 30)                       # units 2^-26
    lny = fixed26_to_f36(lnq)
    z = fadd(expx, fneg(lny))
    ovf = ovf1 | ((((z >> FB) & 255) == EMAX) & ((z & FMASK) == FMASK))
    Lexp = np.clip(Eq, L32MIN, L32MAX)
    return z, Lexp.astype(I), Ly.astype(I), gate0, ovf


def eml_bwd(g, Lexp, Ly, gate0):
    """Adjoint contributions dl = g*exp(x), dr = -g/y (log-domain)."""
    Lg, sg, zg = flog2(g)
    el, ovl, _ = fexp2(Lg + Lexp)
    er, ovr, _ = fexp2(Lg - Ly)
    dl = np.where(zg | (el == 0), 0, el | (sg << 35))
    dr = np.where(zg | gate0 | (er == 0), 0, er | ((1 - sg) << 35))
    ovf = (ovl | (ovr & ~gate0)) & ~zg
    return dl.astype(I), dr.astype(I), ovf


# ----------------------------------------------------------------------------
# EML DAG builder (mirrors eml-core-rs EmlBuilder; constants are leaves)
# ----------------------------------------------------------------------------
class Builder:
    def __init__(self, margin_add=True):
        self.margin_add = margin_add
        self.nodes = []          # ('one',) ('const', name, value) ('w', i) ('d', name) ('eml', l, r)
        self.idx = {}
        self.one = self._leaf(("one",))
        E = math.e
        self.zero = self.const("zero", 0.0)
        self.ln_two = self.const("ln_two", math.log(2))
        self.inv_e = self.const("inv_e", math.exp(-1))
        self.anchor_c = self.const("anchor_c", math.exp(-math.exp(E)))

    def _leaf(self, key):
        if key not in self.idx:
            self.idx[key] = len(self.nodes)
            self.nodes.append(key)
        return self.idx[key]

    def const(self, name, v):
        return self._leaf(("const", name, v))

    def weight(self, i):
        return self._leaf(("w", i))

    def data(self, name):
        return self._leaf(("d", name))

    def eml(self, l, r):
        return self._leaf(("eml", l, r))

    def exp(self, x):
        return self.eml(x, self.one)

    def ln_pos(self, p):
        return self.eml(self.one, self.exp(self.eml(self.one, p)))

    def one_minus(self, x):
        return self.eml(self.zero, self.exp(x))

    def plus_one(self, x):
        return self.eml(self.ln_two, self.exp(self.one_minus(x)))

    def neg(self, x):
        return self.one_minus(self.plus_one(x))

    def sub_pos(self, p, y):
        return self.eml(self.ln_pos(p), self.exp(y))

    def anchor_softplus(self, u):
        return self.ln_pos(self.eml(u, self.anchor_c))

    def add(self, u, v):
        if u == self.zero:
            return v
        if v == self.zero:
            return u
        pu = self.anchor_softplus(u)
        if self.margin_add:
            # Unit-margin anchor P(u) + 1: P - u >= 1 for every u. The Rust anchor
            # P(u) = ln(e^u + e^e) has P - u = ln(1 + e^(e-u)), which cancels to 0
            # for u >~ 12 at a 27-bit mantissa (u >~ 37 in fp64).
            pu = self.plus_one(pu)
        return self.sub_pos(pu, self.sub_pos(self.sub_pos(pu, u), v))

    def sub(self, u, v):
        return u if v == self.zero else self.add(u, self.neg(v))

    def softplus(self, x):
        return self.ln_pos(self.eml(x, self.inv_e))

    def lse2(self, a, b):
        return self.add(a, self.softplus(self.sub(b, a)))

    def lse_many(self, xs):
        cur = list(xs)
        while len(cur) > 1:
            cur = [self.lse2(cur[i], cur[i + 1]) if i + 1 < len(cur) else cur[i]
                   for i in range(0, len(cur), 2)]
        return cur[0]


def build_tropical_lm_head(d_model=2, vocab=4, margin_add=True):
    """Tropical signed-LSE projection head of the continuous causal EML-LM
    (eml-core-rs build_continuous_causal_lm_dag), with an in-DAG cross-entropy:
      logit_v = LSE_j(h_j + Wp[v,j]) - LSE_j(-h_j + Wn[v,j]) + b_v
      loss    = LSE_v(logit_v) - LSE_v(logit_v + m_v),  m_v = 0 (target) or -30
    Inputs h_j and -h_j are data leaves; weights are 2*d*V + V leaves."""
    b = Builder(margin_add)
    nw = 0
    W = {}
    for v in range(vocab):
        for j in range(d_model):
            W[("p", v, j)] = b.weight(nw); nw += 1
        for j in range(d_model):
            W[("n", v, j)] = b.weight(nw); nw += 1
        W[("b", v)] = b.weight(nw); nw += 1
    h = [b.data("h%d" % j) for j in range(d_model)]
    nh = [b.data("nh%d" % j) for j in range(d_model)]
    m = [b.data("m%d" % v) for v in range(vocab)]
    logits = []
    for v in range(vocab):
        pos = b.lse_many([b.add(h[j], W[("p", v, j)]) for j in range(d_model)])
        neg = b.lse_many([b.add(nh[j], W[("n", v, j)]) for j in range(d_model)])
        logits.append(b.add(b.sub(pos, neg), W[("b", v)]))
    lz = b.lse_many(logits)
    lt = b.lse_many([b.add(logits[v], m[v]) for v in range(vocab)])
    loss = b.sub(lz, lt)
    return b, nw, loss, logits


# ----------------------------------------------------------------------------
# Compiler: slot allocation + backward flags
# ----------------------------------------------------------------------------
OP_EML, OP_SEED = 0, 1


def compile_program(b: Builder, nw: int, loss: int, ns_max: int):
    """Slots: weights at 0..nw-1, then constants/ONE/data, then a register-allocated
    temporary pool. Returns dict with program words and layout.

    Instruction (34 bits): [33:32] op, [31] gz, [30] fl, [29] fr, [28] wl, [27] wr,
                           [26:18] dst, [17:9] left, [8:0] right
    Backward semantics (reverse order): g = gz ? 0 : bar[dst];
       bar[left]  = fl ? g*e^x : bar[left]  + g*e^x   (if wl)
       bar[right] = fr ? -g/y  : bar[right] - g/y     (if wr)
    fl/fr mark the last forward use (first reverse use), so the slot holding a
    node's value is overwritten by its adjoint without a clearing pass."""
    nodes = b.nodes
    gates = [i for i, n in enumerate(nodes) if n[0] == "eml"]
    # live gates only (reachable from loss)
    need = set()
    stack = [loss]
    while stack:
        u = stack.pop()
        if u in need:
            continue
        need.add(u)
        if nodes[u][0] == "eml":
            stack += [nodes[u][1], nodes[u][2]]
    gates = [g for g in gates if g in need]
    slot = {}
    for i, n in enumerate(nodes):
        if n[0] == "w":
            slot[i] = n[1]
    nxt = nw
    leaf_kind = {}
    for i, n in enumerate(nodes):
        if n[0] in ("one", "const", "d"):
            slot[i] = nxt; nxt += 1
            leaf_kind[i] = n
    pool_base = nxt
    pos = {g: k for k, g in enumerate(gates)}
    last_use = {}
    for k, g in enumerate(gates):
        _, l, r = nodes[g]
        assert l != r, "eml(u,u) not supported (left == right)"
        last_use[l] = k
        last_use[r] = k
    for i, n in enumerate(nodes):
        if n[0] == "w":
            assert i in last_use, "every weight must be consumed"
    free = []
    hi = pool_base
    prog = []
    meta = []
    for k, g in enumerate(gates):
        _, l, r = nodes[g]
        # free operand slots whose last use is this gate (gate temporaries only)
        rel = [u for u in (l, r) if nodes[u][0] == "eml" and last_use[u] == k]
        for u in rel:
            free.append(slot[u])
        if free:
            free.sort()
            s = free.pop(0)
        else:
            s = hi; hi += 1
        slot[g] = s
    assert hi <= ns_max, "slot budget exceeded: %d > %d" % (hi, ns_max)
    for k, g in enumerate(gates):
        _, l, r = nodes[g]
        kind = lambda u: nodes[u][0]
        wl = kind(l) in ("eml", "w")
        wr = kind(r) in ("eml", "w")
        fl = last_use[l] == k
        fr = last_use[r] == k
        gz = (g not in last_use) and g != loss
        word = ((OP_EML << 32) | (int(gz) << 31) | (int(fl) << 30) | (int(fr) << 29)
                | (int(wl) << 28) | (int(wr) << 27) | (slot[g] << 18) | (slot[l] << 9) | slot[r])
        prog.append(word)
        meta.append((g, l, r))
    # SEED of the loss slot, executed first in reverse order
    prog.append((OP_SEED << 32) | (1 << 30) | (1 << 28) | (slot[loss] << 18) | (slot[loss] << 9) | slot[loss])
    meta.append((loss, loss, loss))
    return dict(prog=prog, meta=meta, slot=slot, nslots=hi, pool_base=pool_base,
                nw=nw, leaf_kind=leaf_kind, gates=gates, loss_slot=slot[loss])


def decode(word):
    return dict(op=(word >> 32) & 3, gz=(word >> 31) & 1, fl=(word >> 30) & 1, fr=(word >> 29) & 1,
                wl=(word >> 28) & 1, wr=(word >> 27) & 1, dst=(word >> 18) & 511,
                left=(word >> 9) & 511, right=word & 511)


# ----------------------------------------------------------------------------
# Functional (sequential per-context) machine: the CXXRTL reference
# ----------------------------------------------------------------------------
class Machine:
    """State of N_LANES x NCTX contexts. slots[sample, slot]; sample = lane*NCTX + ctx."""

    def __init__(self, n_lanes, nctx, ns, nw, hp):
        self.NL, self.NC, self.NS, self.NW = n_lanes, nctx, ns, nw
        self.slots = np.zeros((n_lanes * nctx, ns), dtype=I)
        self.tape = None
        self.G = np.zeros(nw, dtype=I)
        self.W = np.zeros(nw, dtype=I)
        self.M = np.zeros(nw, dtype=I)
        self.V = np.zeros(nw, dtype=I)
        self.t = 0
        self.hp = hp
        self.flags = dict(fwd_gate0=False, fwd_ovf=False, bwd_gate0=False, bwd_ovf=False)

    def forward(self, prog):
        S = self.slots
        tape = []
        for word in prog:
            d = decode(word)
            if d["op"] != OP_EML:
                tape.append(None)
                continue
            z, Lexp, Ly, gate0, ovf = eml_fwd(S[:, d["left"]], S[:, d["right"]])
            S[:, d["dst"]] = z
            tape.append((Lexp, Ly, gate0))
            self.flags["fwd_gate0"] |= bool(gate0.any())
            self.flags["fwd_ovf"] |= bool(ovf.any())
        self.tape = tape

    def backward(self, prog, seed_word):
        S = self.slots
        for pc in range(len(prog) - 1, -1, -1):
            d = decode(prog[pc])
            if d["op"] == OP_SEED:
                S[:, d["dst"]] = seed_word
                continue
            Lexp, Ly, gate0 = self.tape[pc]
            g = np.zeros(S.shape[0], dtype=I) if d["gz"] else S[:, d["dst"]].copy()
            dl, dr, ovf = eml_bwd(g, Lexp, Ly, gate0)
            self.flags["bwd_gate0"] |= bool(gate0.any())
            self.flags["bwd_ovf"] |= bool(ovf.any())
            if d["wl"]:
                S[:, d["left"]] = dl if d["fl"] else fadd(S[:, d["left"]], dl)
            if d["wr"]:
                S[:, d["right"]] = dr if d["fr"] else fadd(S[:, d["right"]], dr)

    def reduce(self):
        S = self.slots.reshape(self.NL, self.NC, self.NS)
        G = None
        for c in range(self.NC):
            lv = [S[l, c, :self.NW] for l in range(self.NL)]
            while len(lv) > 1:
                lv = [fadd(lv[i], lv[i + 1]) for i in range(0, len(lv), 2)]
            G = lv[0].copy() if c == 0 else fadd(G, lv[0])
        self.G = G

    def adamw(self):
        hp = self.hp
        self.t += 1
        bc1, bc2h = bias_corr(self.t, hp)
        g, m, v, w = self.G, self.M, self.V, self.W
        m2 = fadd(m, fshr(fadd(g, fneg(m)), hp["k1"]))
        Lg, _, zg = flog2(g)
        g2 = np.where(zg, 0, fexp2(Lg << 1)[0])
        v2 = fadd(v, fshr(fadd(g2, fneg(v)), hp["k2"]))
        Lv, _, zv = flog2(v2)
        sq = np.where(zv, 0, fexp2((Lv >> 1) + bc2h)[0])
        den = fadd(sq, hp["eps_w"])
        Lden, _, _ = flog2(den)
        Lm, sm, zm = flog2(m2)
        st = fexp2(Lm + bc1 + hp["llr"] - Lden)[0]
        step = np.where(zm | (st == 0), 0, st | (sm << 35))
        wd = fadd(w, fneg(fshr(w, hp["kwd"]))) if hp["wd_en"] else w
        w2 = fadd(wd, fneg(step))
        self.M, self.V, self.W = m2.astype(I), v2.astype(I), w2.astype(I)

    def broadcast(self):
        self.slots[:, :self.NW] = self.W[None, :]


BC_DEPTH = 4096


def bias_corr_table(hp, depth=BC_DEPTH):
    """bc1[t-1] = -log2(1-b1^t), bc2h[t-1] = -0.5*log2(1-b2^t), Q8.24, t = 1..depth."""
    b1 = 1.0 - 2.0 ** -hp["k1"]
    b2 = 1.0 - 2.0 ** -hp["k2"]
    t = np.arange(1, depth + 1, dtype=np.float64)
    bc1 = np.round(-np.log2(-np.expm1(t * np.log(b1))) * 2**LQ).astype(I)
    bc2h = np.round(-0.5 * np.log2(-np.expm1(t * np.log(b2))) * 2**LQ).astype(I)
    return bc1, bc2h


def bias_corr(t, hp):
    bc1, bc2h = hp["_bc"]
    i = min(t, BC_DEPTH) - 1
    return int(bc1[i]), int(bc2h[i])


def write_bc_rom(hp, d: Path = HERE):
    bc1, bc2h = bias_corr_table(hp)
    with open(d / "bc_rom.hex", "w") as fh:
        for a, c in zip(bc1, bc2h):
            fh.write("%016x\n" % (((int(a) & 0xFFFFFFFF) << 32) | (int(c) & 0xFFFFFFFF)))
