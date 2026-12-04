"""The eml gate as a reversible quantum circuit (X, CNOT, Toffoli).

    U_eml |a>|b>|r>|0...0> = |a>|b>|r XOR approx_eml(a, b)>|0...0>

``a, b`` are ``n``-qubit two's-complement fixed-point registers (``F + G``
fraction bits).  The construction follows the hardware gate
(``hardware/eml_gate.py``): multiplicative normalisation with the table
``L[k] = ln(1 + 2^-k)``, but with a **fixed schedule** (a quantum circuit
cannot branch on data): every data-dependent ``if`` becomes a comparison bit
held in an ancilla, which controls the arithmetic that follows.  The
comparison bits and overwritten intermediates are garbage; Bennett's trick
(compute, copy the output with CNOTs, run the computation backwards) returns
every ancilla to ``|0>``.

Building blocks: Cuccaro's ripple-carry adder (2n Toffolis, one ancilla),
subtraction by complementing, controlled addition through an ANDed copy,
constant loading with X / CNOT, and controlled shifts into fresh registers.

The circuit acts on basis states as a permutation, so ``run`` simulates it
exactly on any computational basis state (integers as bitsets); on a
superposition it acts linearly.  This is a real, finite-precision arithmetic
oracle, not an exact complex EML operator or a quantum speedup claim.
``encode_inputs`` selects the supported W-bit input grid: positive b and
exp(a) no larger than the positive W-bit range.  The output retains guard
bits; numerical error must be measured separately from reversibility.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class Circuit:
    nq: int = 0
    gates: list = field(default_factory=list)

    def alloc(self, w: int) -> list[int]:
        r = list(range(self.nq, self.nq + w))
        self.nq += w
        return r

    def x(self, t):
        self.gates.append((t,))

    def cx(self, c, t):
        self.gates.append((c, t))

    def ccx(self, a, b, t):
        self.gates.append((a, b, t))

    def toffolis(self) -> int:
        return sum(1 for g in self.gates if len(g) == 3)


def run_sliced(gates, columns: list) -> list:
    """Bit-sliced simulation of many basis states at once.

    ``columns[q]`` is an integer whose bit ``j`` is qubit ``q`` in sample
    ``j``; each gate becomes one XOR (with an AND for a Toffoli) on these
    integers, so N samples cost one pass over the gates.  Returns the
    updated columns (the list is modified in place).
    """
    for g in gates:
        if len(g) == 1:
            columns[g[0]] = ~columns[g[0]]
        elif len(g) == 2:
            columns[g[1]] ^= columns[g[0]]
        else:
            columns[g[2]] ^= columns[g[0]] & columns[g[1]]
    return columns


def to_columns(nq: int, registers_values) -> tuple[list, int]:
    """Columns for samples given as ``[(register, [v_0, v_1, ...]), ...]``
    (vectorised: one ``packbits`` per qubit, linear in the sample count)."""
    import numpy as np
    cols, count = [0] * nq, None
    for reg, values in registers_values:
        count = len(values) if count is None else count
        words = _as_uint_words(values, len(reg))
        for i, q in enumerate(reg):
            bits = ((words[i // 64] >> np.uint64(i % 64)) & np.uint64(1)).astype(np.uint8)
            cols[q] = int.from_bytes(np.packbits(bits, bitorder="little").tobytes(), "little")
    return cols, count or 0


def _as_uint_words(values, width: int):
    """Split nonnegative integers (any width) into 64-bit limbs: a list of arrays."""
    import numpy as np
    limbs = (width + 63) // 64
    out = [np.zeros(len(values), dtype=np.uint64) for _ in range(limbs)]
    for j, v in enumerate(values):
        for k in range(limbs):
            out[k][j] = (v >> (64 * k)) & 0xFFFFFFFFFFFFFFFF
    return out


def from_columns(columns, reg, count: int) -> list[int]:
    """Register values of every sample (``~`` columns are masked to ``count`` bits)."""
    import numpy as np
    mask = (1 << count) - 1
    nbytes = (count + 7) // 8
    limbs = (len(reg) + 63) // 64
    acc = [np.zeros(count, dtype=np.uint64) for _ in range(limbs)]
    for i, q in enumerate(reg):
        word = columns[q] & mask
        bits = np.unpackbits(np.frombuffer(word.to_bytes(nbytes, "little"), dtype=np.uint8),
                             bitorder="little")[:count].astype(np.uint64)
        acc[i // 64] |= bits << np.uint64(i % 64)
    if limbs == 1:
        return [int(v) for v in acc[0]]
    return [sum(int(acc[k][j]) << (64 * k) for k in range(limbs)) for j in range(count)]


def run(gates, state: int) -> int:
    """Apply a gate list to a computational basis state (bitset)."""
    for g in gates:
        if len(g) == 1:
            state ^= 1 << g[0]
        elif len(g) == 2:
            if state >> g[0] & 1:
                state ^= 1 << g[1]
        elif state >> g[0] & 1 and state >> g[1] & 1:
            state ^= 1 << g[2]
    return state


# ------------------------------------------------------------------ arithmetic

class Rev:
    """Register arithmetic on ``n``-qubit two's-complement registers."""

    def __init__(self, n: int, reuse: int = 0):
        self.n, self.c = n, Circuit()
        self.anc = self.c.alloc(1)[0]          # Cuccaro carry ancilla, always returned to 0
        self.reuse = reuse
        self._free: list[list[int]] = []        # registers known to be back at |0>

    def reg(self):
        return self.c.alloc(self.n)

    def tmp(self):
        """A register in |0> for a temporary that the caller returns to |0>
        and then ``release``s; with ``reuse`` it comes from the pool."""
        return self._free.pop() if self.reuse and self._free else self.reg()

    def release(self, reg):
        if self.reuse:
            self._free.append(reg)

    def load(self, reg, value: int, ctrl=None):
        for i in range(self.n):
            if (value >> i) & 1:
                self.c.x(reg[i]) if ctrl is None else self.c.cx(ctrl, reg[i])

    def copy(self, src, dst, shift: int = 0):
        """dst ^= src >> shift (arithmetic; negative shift = left shift)."""
        n = self.n
        for i in range(n):
            j = i + shift
            if 0 <= j < n:
                self.c.cx(src[j], dst[i])
            elif j >= n:
                self.c.cx(src[n - 1], dst[i])

    def add(self, a, b):
        """b += a (mod 2^n), Cuccaro et al. 2004: 2n Toffolis."""
        c, n = self.c, self.n
        prev = self.anc
        for i in range(n):                                   # MAJ
            c.cx(a[i], b[i]); c.cx(a[i], prev); c.ccx(prev, b[i], a[i])
            prev = a[i]
        for i in reversed(range(n)):                         # UMA
            p = self.anc if i == 0 else a[i - 1]
            c.ccx(p, b[i], a[i]); c.cx(a[i], p); c.cx(p, b[i])

    def sub(self, a, b):
        """b -= a  (b - a = ~(~b + a))."""
        for q in b:
            self.c.x(q)
        self.add(a, b)
        for q in b:
            self.c.x(q)

    def cadd(self, ctrl, a, b, sub=False):
        """b ±= a if ctrl: add the AND-copy, then clear it."""
        t = self.tmp()
        for i in range(self.n):
            self.c.ccx(ctrl, a[i], t[i])
        (self.sub if sub else self.add)(t, b)
        for i in range(self.n):
            self.c.ccx(ctrl, a[i], t[i])
        self.release(t)                                     # clean again
        return t

    def addc(self, value: int, b, ctrl=None, sub=False):
        """b ±= constant (if ctrl)."""
        t = self.tmp()
        self.load(t, value % (1 << self.n), ctrl)
        (self.sub if sub else self.add)(t, b)
        self.load(t, value % (1 << self.n), ctrl)
        self.release(t)

    def ge_const(self, z, value: int):
        """New qubit = [z >= value]; the difference register is garbage."""
        if not -(1 << (self.n - 1)) <= value < (1 << (self.n - 1)):
            raise ValueError("comparison constant must fit the signed register")
        w = self.tmp() if self.reuse >= 2 else self.reg()
        self.copy(z, w)
        self.addc(value, w, sub=True)
        out = self.c.alloc(1)[0]
        # Subtraction's sign alone is wrong when it overflows.  If the
        # operands have different signs, z's sign decides the comparison.
        zs, ws = z[self.n - 1], w[self.n - 1]
        if value >= 0:
            self.c.x(zs)
            self.c.x(ws)
            self.c.ccx(zs, ws, out)
            self.c.x(ws)
            self.c.x(zs)
        else:
            self.c.x(out)
            self.c.ccx(zs, ws, out)
        if self.reuse >= 2:                     # uncompute the difference: w -> z -> 0
            self.addc(value, w)
            self.copy(z, w)
            self.release(w)
        return out

    def select_shift(self, ctrl, x, s: int):
        """New register = (x >> s if ctrl else x)  (s < 0: left shift)."""
        n, new = self.n, self.reg()
        for i in range(n):
            j = i + s
            src = x[j] if 0 <= j < n else (x[n - 1] if j >= n else None)
            if src is not None:
                self.c.ccx(ctrl, src, new[i])
            self.c.x(ctrl)
            self.c.ccx(ctrl, x[i], new[i])
            self.c.x(ctrl)
        return new


# ------------------------------------------------------------------ the eml gate

def _validate_format(W: int, F: int, G: int):
    if any(type(v) is not int for v in (W, F, G)) or not (1 <= F <= W - 2 and G >= 0):
        raise ValueError("require integer W, F, G with 1 <= F <= W - 2 and G >= 0")


def _register_width(W: int, F: int, G: int):
    return max(W + G + 3, F + G + (F + 2).bit_length() + 2)


def build_eml(W: int = 16, F: int = 10, G: int = 8, reuse: int = 0):
    """Build the forward real approximation on the ``encode_inputs`` domain.

    ``reuse`` trades gates for qubits.  0: every temporary is a fresh
    register.  1: temporaries that controlled and constant additions return
    to |0> are recycled from a pool (the same gates on fewer qubits).  2: also
    uncompute each comparison's difference register and the logarithm step's
    ``y + (y >> k)`` right after use, and recycle them (more gates, fewer
    qubits).

    Returns ``(rev, a, b, result, (W, F, G, register_width))``.  The widened
    result has F+G fractional bits.  Invalid basis inputs still undergo a
    reversible permutation, but have no numerical EML specification.
    """
    _validate_format(W, F, G)
    # Also leave room for -log(b) when fractional precision exceeds the
    # nominal integer range, for example W=32, F=30.
    n = _register_width(W, F, G)
    R = Rev(n, reuse)
    S = 1 << (F + G)
    K = F + G
    L = [round(math.log(2) * S)] + [round(math.log1p(2.0 ** -k) * S) for k in range(1, K + 1)]
    LN2, ONE, TWO = L[0], S, 2 * S
    qpos = W - F
    # Cover the most negative nominal input, not just F+2 multiples of ln2.
    # The latter left z negative at a=-15 for W=10, F=5.
    qneg = ((1 << (W - F - 1)) * S + LN2 - 1) // LN2

    a, b = R.reg(), R.reg()
    # exp: z = a, reduce into [0, ln 2) recording the power of two
    z = R.reg()
    R.copy(a, z)
    neg_bits, pos_bits = [], []
    for _ in range(qneg):                        # while z < 0: z += ln 2
        c = R.c.alloc(1)[0]
        R.c.cx(z[n - 1], c)
        R.addc(LN2, z, ctrl=c)
        neg_bits.append(c)
    for _ in range(qpos):                        # while z >= ln 2: z -= ln 2
        c = R.ge_const(z, LN2)
        R.addc(LN2, z, ctrl=c, sub=True)
        pos_bits.append(c)
    x = R.reg()
    R.load(x, ONE)
    for k in range(1, K + 1):                    # x -> e^z, at most two steps per k
        for _ in range(2):
            c = R.ge_const(z, L[k])
            R.addc(L[k], z, ctrl=c, sub=True)
            t = R.reg()
            R.copy(x, t, shift=k)
            R.cadd(c, t, x)
    for c in pos_bits:                           # x *= 2^q, applied last
        x = R.select_shift(c, x, -1)
    for c in neg_bits:
        x = R.select_shift(c, x, 1)
    # ln: accumulate -ln b onto acc = e^a
    acc = R.reg()
    R.copy(x, acc)
    y = R.reg()
    R.copy(b, y)
    for _ in range(W - F + 1):                   # while y >= 2: y >>= 1, acc -= ln 2
        c = R.ge_const(y, TWO)
        y = R.select_shift(c, y, 1)
        R.addc(LN2, acc, ctrl=c, sub=True)
    for _ in range(F + G + 1):                   # while y < 1: y <<= 1, acc += ln 2
        c = R.ge_const(y, ONE)
        R.c.x(c)
        y = R.select_shift(c, y, -1)
        R.addc(LN2, acc, ctrl=c)
    for k in range(1, K + 1):                    # y -> 2, acc += Σ L[k]
        for _ in range(2):
            t = R.tmp() if reuse >= 2 else R.reg()
            R.copy(y, t)
            sh = R.reg()
            R.copy(y, sh, shift=k)
            R.add(sh, t)                         # t = y + (y >> k)
            c = R.ge_const(t, TWO + 1)           # c = [t > 2] ...
            R.c.x(c)                             # ... so c = [t <= 2]
            if reuse >= 2:                       # t -> y -> 0 before y changes
                R.sub(sh, t)
                R.copy(y, t)
                R.release(t)
            R.cadd(c, sh, y)
            R.addc(L[k], acc, ctrl=c)
    R.addc(LN2, acc, sub=True)                   # acc -= ln 2
    return R, a, b, acc, (W, F, G, n)


def bennett(R: Rev, out):
    """Compute, CNOT-copy ``out`` into a fresh register, uncompute: all
    ancillas return to |0>."""
    fwd = list(R.c.gates)
    res = R.c.alloc(R.n)
    copy = [(o, r) for o, r in zip(out, res)]
    return fwd + copy + fwd[::-1], res


def encode(v: float, F: int, G: int, n: int) -> int:
    """Encode at internal precision, rejecting signed wraparound."""
    if not math.isfinite(v):
        raise ValueError("fixed-point inputs must be finite")
    scaled = v * (1 << (F + G))
    if not math.isfinite(scaled):
        raise ValueError("input does not fit the signed register")
    value = round(scaled)
    if not -(1 << (n - 1)) <= value < (1 << (n - 1)):
        raise ValueError("input does not fit the signed register")
    return value % (1 << n)


def encode_inputs(a: float, b: float, W: int = 16, F: int = 10, G: int = 8):
    """Quantize to the nominal input grid and validate the supported domain.

    Returns two n-bit encodings, with zero guard bits.  Domain checks apply
    after rounding, so a positive b that rounds to zero is rejected.
    """
    _validate_format(W, F, G)
    if not math.isfinite(a) or not math.isfinite(b):
        raise ValueError("fixed-point inputs must be finite")
    lo, hi = -(1 << (W - 1)), (1 << (W - 1)) - 1
    scaled_a, scaled_b = a * (1 << F), b * (1 << F)
    if not math.isfinite(scaled_a) or not math.isfinite(scaled_b):
        raise ValueError("inputs do not fit the nominal W-bit range")
    ai, bi = round(scaled_a), round(scaled_b)
    if not lo <= ai <= hi or not 1 <= bi <= hi:
        raise ValueError("require nominal W-bit inputs and b > 0 after rounding")
    if ai / (1 << F) > math.log(hi / (1 << F)):
        raise ValueError("exp(a) exceeds the positive nominal W-bit range")
    n = _register_width(W, F, G)
    return (ai << G) % (1 << n), bi << G


def decode(bits: int, F: int, G: int, n: int) -> float:
    if bits >> (n - 1) & 1:
        bits -= 1 << n
    return bits / (1 << (F + G))
