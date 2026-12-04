"""Geometric (Clifford) algebra Cl(p, q, r) and Dirac operators over EML.

Builds two closely connected non-commutative operator layers above
``eml.operators.Expr`` and compiles them into shared EML circuits verified in
Arb ball arithmetic:

1. **Complex expressions (``CExpr``) over total real arithmetic**:
   Represents complex scalars ``re + i*im`` as pairs of ``eml.operators.Expr``.
   Exact zero components remain ``O.ZERO``, avoiding redundant gates in sparse
   multivectors and spinor matrices, and compiling cleanly with ``T.Ops()``
   total real arithmetic (exact through ``0``).

2. **General Clifford / Geometric Algebra ``Cl(p, q, r)``**:
   Arbitrary signature ``(p, q, r)`` where ``p`` generators square to ``+1``,
   ``q`` to ``-1``, and ``r`` to ``0`` (degenerate / projective GA).
   Supports sparse ``Multivector`` fields over the ``2^(p+q+r)`` basis blades:
   - Geometric product (``*``), exterior/wedge product (``^``), left/right
     contractions, Hestenes dot product, scalar product.
   - Grade projection ``<M>_k``, reverse, grade involution, Clifford conjugate,
     versor inverse, sandwich / rotor action ``R X ~R`` (Euclidean rotors via
     trig or hyperbolic boosts via ``cosh/sinh`` in ``exp``), pseudoscalar dual.
   - **Vector derivative / Dirac operator on multivector fields**:
     ``nabla = sum_k e^k d/dx_k``, satisfying ``nabla^2 = sum_k g^{kk} d_k^2``
     (Laplacian / d'Alembertian) and unified multivector field equations.
   - Embedding into ``Linear`` matrix operators over EML states.

3. **Spacetime Dirac Operators (``Cl(1,3)`` spinors & ``gamma^mu``)**:
   - Standard Dirac, Weyl (chiral), and Majorana ``4 x 4`` gamma matrices
     satisfying ``{gamma^mu, gamma^nu} = 2 eta^{mu nu} I_4``.
   - Chirality ``gamma^5 = i gamma^0 gamma^1 gamma^2 gamma^3``, projectors
     ``P_L, P_R``, spin tensor ``sigma^{mu nu} = (i/2)[gamma^mu, gamma^nu]``.
   - Differential Dirac operator ``slashed_partial(psi) = gamma^mu d_mu psi``
     and massive operator ``(i gamma^mu d_mu - m) psi``, verifying the operator
     identity ``slashed_partial^2 psi = Box psi`` (Klein-Gordon), on-shell
     momentum eigenspinors ``(slashed(p) - m) u(p) = 0``, and compiled Dirac
     wavefunction solutions.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from typing import Iterable

from flint import acb, arb, ctx

from eml import compact as C, operators as O, transformer as T


# ------------------------------------------------------------------ 1. Complex Expr (total-real backed)

_SCALAR_TYPES = (int, float, complex, Fraction, O.Expr)


@dataclass(frozen=True)
class CExpr:
    """Complex symbolic expression ``re + i*im`` over ``eml.operators.Expr``."""
    re: O.Expr
    im: O.Expr = O.ZERO

    @classmethod
    def lift(cls, v) -> "CExpr":
        if isinstance(v, CExpr):
            return v
        if isinstance(v, complex):
            if v.real == int(v.real) and v.imag == int(v.imag):
                return cls(O.const(int(v.real)), O.const(int(v.imag)))
            return cls(O.lift(Fraction(v.real).limit_denominator(10**12)),
                       O.lift(Fraction(v.imag).limit_denominator(10**12)))
        if isinstance(v, (O.Expr, int, float, Fraction)):
            return cls(O.lift(v), O.ZERO)
        raise TypeError(f"Cannot lift {type(v).__name__} to CExpr")

    @property
    def is_zero(self) -> bool:
        return self.re is O.ZERO and self.im is O.ZERO

    def __bool__(self) -> bool:
        return not self.is_zero

    def __neg__(self) -> "CExpr":
        return CExpr(-self.re, -self.im)

    def __add__(self, o) -> "CExpr":
        if not isinstance(o, (CExpr,) + _SCALAR_TYPES):
            return NotImplemented
        o = CExpr.lift(o)
        return CExpr(self.re + o.re, self.im + o.im)

    def __radd__(self, o) -> "CExpr":
        if not isinstance(o, (CExpr,) + _SCALAR_TYPES):
            return NotImplemented
        return CExpr.lift(o) + self

    def __sub__(self, o) -> "CExpr":
        if not isinstance(o, (CExpr,) + _SCALAR_TYPES):
            return NotImplemented
        o = CExpr.lift(o)
        return CExpr(self.re - o.re, self.im - o.im)

    def __rsub__(self, o) -> "CExpr":
        if not isinstance(o, (CExpr,) + _SCALAR_TYPES):
            return NotImplemented
        return CExpr.lift(o) - self

    def __mul__(self, o) -> "CExpr":
        if not isinstance(o, (CExpr,) + _SCALAR_TYPES):
            return NotImplemented
        o = CExpr.lift(o)
        if self.is_zero or o.is_zero:
            return C_ZERO
        if self.im is O.ZERO and o.im is O.ZERO:
            return CExpr(self.re * o.re, O.ZERO)
        return CExpr(
            self.re * o.re - self.im * o.im,
            self.re * o.im + self.im * o.re,
        )

    def __rmul__(self, o) -> "CExpr":
        if not isinstance(o, (CExpr,) + _SCALAR_TYPES):
            return NotImplemented
        return CExpr.lift(o) * self

    def conj(self) -> "CExpr":
        return CExpr(self.re, -self.im)

    def norm_sq(self) -> O.Expr:
        return self.re * self.re + self.im * self.im

    def __truediv__(self, o) -> "CExpr":
        if not isinstance(o, (CExpr,) + _SCALAR_TYPES):
            return NotImplemented
        o = CExpr.lift(o)
        if o.im is O.ZERO:
            return CExpr(self.re / o.re, self.im / o.re)
        denom = o.norm_sq()
        num = self * o.conj()
        return CExpr(num.re / denom, num.im / denom)

    def __rtruediv__(self, o) -> "CExpr":
        if not isinstance(o, (CExpr,) + _SCALAR_TYPES):
            return NotImplemented
        return CExpr.lift(o) / self

    def derivative(self, wrt: str) -> "CExpr":
        return CExpr(O.derivative(self.re, wrt), O.derivative(self.im, wrt))

    def substitute(self, sigma: dict) -> "CExpr":
        return CExpr(O.substitute(self.re, sigma), O.substitute(self.im, sigma))

    def __repr__(self) -> str:
        if self.im is O.ZERO:
            return repr(self.re)
        if self.re is O.ZERO:
            return f"({self.im})*i"
        return f"({self.re} + {self.im}*i)"


C_ZERO = CExpr(O.ZERO, O.ZERO)
C_ONE = CExpr(O.ONE, O.ZERO)
C_I = CExpr(O.ZERO, O.ONE)


def cexp_real(z: CExpr) -> CExpr:
    """``exp(re)`` for real ``z.re`` (requires ``z.im == 0``)."""
    if z.im is not O.ZERO:
        raise ValueError("cexp_real requires purely real argument; use cexp_hyperbolic or complex mode")
    return CExpr(O.exp(z.re), O.ZERO)


def cosh_expr(x: O.Expr) -> O.Expr:
    """``(exp(x) + exp(-x)) / 2`` using total-real ``O.Expr``."""
    return (O.exp(x) + O.exp(-x)) / O.const(2)


def sinh_expr(x: O.Expr) -> O.Expr:
    """``(exp(x) - exp(-x)) / 2`` using total-real ``O.Expr``."""
    return (O.exp(x) - O.exp(-x)) / O.const(2)


def evaluate_cexprs(
    exprs: Iterable[CExpr],
    values: dict,
    prec: int = 256,
    target: float = 1e-40,
    max_prec: int | None = None,
) -> tuple[list[acb], T.Compiled, O.Compiler]:
    """Compile a list of ``CExpr`` into ONE shared total-real EML circuit and
    evaluate them as Arb ``acb`` balls."""
    exprs = list(exprs)
    comp = O.Compiler()
    # Map non-zero components through the shared Compiler; exact 0 maps to None.
    roots = []
    slots = []
    for z in exprs:
        re_idx = im_idx = None
        if z.re is not O.ZERO:
            re_idx = len(roots)
            roots.append(comp(z.re))
        if z.im is not O.ZERO:
            im_idx = len(roots)
            roots.append(comp(z.im))
        slots.append((re_idx, im_idx))

    if not roots:
        cp = T.Compiled([])
        return [acb(0) for _ in exprs], cp, comp

    cp = T.Compiled(roots)
    balls, _ = cp.evaluate(comp.env(values), prec, target=target, max_prec=max_prec)
    old, ctx.prec = ctx.prec, cp.last_prec
    try:
        out = []
        for re_idx, im_idx in slots:
            rb = balls[re_idx].real if re_idx is not None else arb(0)
            ib = balls[im_idx].real if im_idx is not None else arb(0)
            out.append(acb(rb, ib))
        return out, cp, comp
    finally:
        ctx.prec = old


def ub(z) -> float:
    return float(abs(z).upper())


# ------------------------------------------------------------------ 2. Geometric / Clifford Algebra Cl(p, q, r)

@dataclass(frozen=True)
class Signature:
    """Clifford signature ``Cl(p, q, r)`` with ``n = p + q + r`` generators:
    ``e_0..e_{p-1}`` square to ``+1``,
    ``e_p..e_{p+q-1}`` square to ``-1``,
    ``e_{p+q}..e_{n-1}`` square to ``0`` (degenerate / projective GA).
    """
    p: int
    q: int = 0
    r: int = 0

    def __post_init__(self) -> None:
        if min(self.p, self.q, self.r) < 0:
            raise ValueError("Signature counts p, q, r must be non-negative")

    @property
    def n(self) -> int:
        return self.p + self.q + self.r

    @property
    def dim(self) -> int:
        return 1 << self.n

    def square(self, idx: int) -> int:
        if idx < self.p:
            return 1
        if idx < self.p + self.q:
            return -1
        return 0

    def metric(self, idx: int) -> int:
        return self.square(idx)

    def blade_name(self, mask: int) -> str:
        if mask == 0:
            return "1"
        bits = [str(k) for k in range(self.n) if (mask >> k) & 1]
        return "e" + "".join(bits)


@lru_cache(maxsize=64)
def _mul_table(sig: Signature) -> dict[tuple[int, int], tuple[int, int]]:
    """Cached exact multiplication table ``(mask_a, mask_b) -> (sign_in_{-1,0,1}, out_mask)``."""
    n = sig.n
    table: dict[tuple[int, int], tuple[int, int]] = {}
    for a in range(1 << n):
        for b in range(1 << n):
            # Count swaps needed to reorder generators in canonical index order.
            swaps = 0
            for k in range(n):
                if (b >> k) & 1:
                    # Bit k in b must move past every bit j > k in a.
                    above = a >> (k + 1)
                    swaps += above.bit_count()
            sign = -1 if (swaps & 1) else 1
            overlap = a & b
            for k in range(n):
                if (overlap >> k) & 1:
                    sign *= sig.square(k)
                    if sign == 0:
                        break
            table[(a, b)] = (sign, a ^ b) if sign != 0 else (0, 0)
    return table


def blade_product(sig: Signature, a: int, b: int) -> tuple[int, int]:
    """Multiply canonical basis blades ``e_a * e_b`` -> ``(coeff, mask_out)``."""
    if sig.n <= 6:
        return _mul_table(sig)[(a, b)]
    swaps = 0
    n = sig.n
    for k in range(n):
        if (b >> k) & 1:
            swaps += (a >> (k + 1)).bit_count()
    sign = -1 if (swaps & 1) else 1
    overlap = a & b
    for k in range(n):
        if (overlap >> k) & 1:
            sign *= sig.square(k)
            if sign == 0:
                return (0, 0)
    return (sign, a ^ b)


class Multivector:
    """Sparse element of ``Cl(p, q, r)`` with ``CExpr`` coefficients."""

    def __init__(self, sig: Signature, coeffs: dict[int, CExpr] | None = None):
        self.sig = sig
        clean: dict[int, CExpr] = {}
        if coeffs:
            for mask, val in coeffs.items():
                z = CExpr.lift(val)
                if not z.is_zero:
                    clean[mask] = z
        self.coeffs: dict[int, CExpr] = clean

    @classmethod
    def scalar(cls, sig: Signature, val) -> "Multivector":
        return cls(sig, {0: CExpr.lift(val)})

    @classmethod
    def basis(cls, sig: Signature, *indices: int, coeff=1) -> "Multivector":
        """Canonical basis blade ``coeff * e_{i0} e_{i1} ...`` (accounts for order & squares)."""
        cur = cls.scalar(sig, coeff)
        for idx in indices:
            if not (0 <= idx < sig.n):
                raise IndexError(f"Basis index {idx} out of range for n={sig.n}")
            cur = cur * cls(sig, {1 << idx: C_ONE})
        return cur

    @classmethod
    def vector(cls, sig: Signature, comps: Iterable) -> "Multivector":
        comps = list(comps)
        if len(comps) != sig.n:
            raise ValueError(f"Expected {sig.n} vector components, got {len(comps)}")
        return cls(sig, {1 << k: CExpr.lift(c) for k, c in enumerate(comps)})

    @property
    def is_zero(self) -> bool:
        return not self.coeffs

    def __getitem__(self, mask: int) -> CExpr:
        return self.coeffs.get(mask, C_ZERO)

    def _same_sig(self, other: "Multivector") -> None:
        if self.sig != other.sig:
            raise ValueError(f"Signature mismatch: {self.sig} vs {other.sig}")

    def __neg__(self) -> "Multivector":
        return Multivector(self.sig, {m: -v for m, v in self.coeffs.items()})

    def __add__(self, other) -> "Multivector":
        if not isinstance(other, Multivector):
            other = Multivector.scalar(self.sig, other)
        self._same_sig(other)
        out = dict(self.coeffs)
        for m, v in other.coeffs.items():
            out[m] = out[m] + v if m in out else v
        return Multivector(self.sig, out)

    def __radd__(self, other) -> "Multivector":
        return Multivector.scalar(self.sig, other) + self

    def __sub__(self, other) -> "Multivector":
        if not isinstance(other, Multivector):
            other = Multivector.scalar(self.sig, other)
        return self + (-other)

    def __rsub__(self, other) -> "Multivector":
        return Multivector.scalar(self.sig, other) - self

    def __mul__(self, other) -> "Multivector":
        if not isinstance(other, Multivector):
            s = CExpr.lift(other)
            if s.is_zero:
                return Multivector(self.sig)
            return Multivector(self.sig, {m: v * s for m, v in self.coeffs.items()})
        self._same_sig(other)
        out: dict[int, CExpr] = {}
        sig = self.sig
        for a, va in self.coeffs.items():
            for b, vb in other.coeffs.items():
                sign, mask = blade_product(sig, a, b)
                if sign == 0:
                    continue
                term = (va * vb) if sign == 1 else -(va * vb)
                out[mask] = out[mask] + term if mask in out else term
        return Multivector(sig, out)

    def __rmul__(self, other) -> "Multivector":
        s = CExpr.lift(other)
        if s.is_zero:
            return Multivector(self.sig)
        return Multivector(self.sig, {m: s * v for m, v in self.coeffs.items()})

    def __truediv__(self, scalar) -> "Multivector":
        s = CExpr.lift(scalar)
        return Multivector(self.sig, {m: v / s for m, v in self.coeffs.items()})

    def wedge(self, other: "Multivector") -> "Multivector":
        """Exterior / outer product ``A ^ B``."""
        self._same_sig(other)
        out: dict[int, CExpr] = {}
        sig = self.sig
        for a, va in self.coeffs.items():
            for b, vb in other.coeffs.items():
                if a & b:
                    continue
                sign, mask = blade_product(sig, a, b)
                if sign == 0:
                    continue
                term = (va * vb) if sign == 1 else -(va * vb)
                out[mask] = out[mask] + term if mask in out else term
        return Multivector(sig, out)

    def __xor__(self, other: "Multivector") -> "Multivector":
        return self.wedge(other)

    def left_contract(self, other: "Multivector") -> "Multivector":
        """Left contraction ``A _| B``: keeps grade ``grade(B) - grade(A)``."""
        self._same_sig(other)
        out: dict[int, CExpr] = {}
        sig = self.sig
        for a, va in self.coeffs.items():
            ga = a.bit_count()
            for b, vb in other.coeffs.items():
                gb = b.bit_count()
                if ga > gb:
                    continue
                sign, mask = blade_product(sig, a, b)
                if sign != 0 and mask.bit_count() == gb - ga:
                    term = (va * vb) if sign == 1 else -(va * vb)
                    out[mask] = out[mask] + term if mask in out else term
        return Multivector(sig, out)

    def right_contract(self, other: "Multivector") -> "Multivector":
        """Right contraction ``A |_ B``: keeps grade ``grade(A) - grade(B)``."""
        self._same_sig(other)
        out: dict[int, CExpr] = {}
        sig = self.sig
        for a, va in self.coeffs.items():
            ga = a.bit_count()
            for b, vb in other.coeffs.items():
                gb = b.bit_count()
                if gb > ga:
                    continue
                sign, mask = blade_product(sig, a, b)
                if sign != 0 and mask.bit_count() == ga - gb:
                    term = (va * vb) if sign == 1 else -(va * vb)
                    out[mask] = out[mask] + term if mask in out else term
        return Multivector(sig, out)

    def dot(self, other: "Multivector") -> "Multivector":
        """Hestenes symmetric inner product (for grades >= 1): keeps ``|grade(A) - grade(B)|``."""
        self._same_sig(other)
        out: dict[int, CExpr] = {}
        sig = self.sig
        for a, va in self.coeffs.items():
            ga = a.bit_count()
            if ga == 0:
                continue
            for b, vb in other.coeffs.items():
                gb = b.bit_count()
                if gb == 0:
                    continue
                sign, mask = blade_product(sig, a, b)
                if sign != 0 and mask.bit_count() == abs(ga - gb):
                    term = (va * vb) if sign == 1 else -(va * vb)
                    out[mask] = out[mask] + term if mask in out else term
        return Multivector(sig, out)

    def grade(self, k: int) -> "Multivector":
        """Grade-k projection ``<M>_k``."""
        return Multivector(self.sig, {m: v for m, v in self.coeffs.items() if m.bit_count() == k})

    def scalar_part(self) -> CExpr:
        return self[0]

    def reverse(self) -> "Multivector":
        """Reversion ``~M`` (flips basis blade order; sign ``(-1)^(k(k-1)/2)``)."""
        out = {}
        for m, v in self.coeffs.items():
            k = m.bit_count()
            out[m] = -v if ((k * (k - 1)) // 2) & 1 else v
        return Multivector(self.sig, out)

    def involute(self) -> "Multivector":
        """Grade involution ``M^`` (sign ``(-1)^k``)."""
        return Multivector(self.sig, {m: (-v if m.bit_count() & 1 else v) for m, v in self.coeffs.items()})

    def clifford_conj(self) -> "Multivector":
        """Clifford conjugate ``M_bar = ~(M^)`` (sign ``(-1)^(k(k+1)/2)``)."""
        out = {}
        for m, v in self.coeffs.items():
            k = m.bit_count()
            out[m] = -v if ((k * (k + 1)) // 2) & 1 else v
        return Multivector(self.sig, out)

    def norm_sq(self) -> CExpr:
        """``<M * ~M>_0``."""
        return (self * self.reverse()).scalar_part()

    def versor_inv(self) -> "Multivector":
        """``~M / <M * ~M>_0`` (exact inverse for invertible blades / versors)."""
        return self.reverse() / self.norm_sq()

    def sandwich(self, x: "Multivector") -> "Multivector":
        """Spinor / versor sandwich ``R * x * ~R`` (for unit rotors/versors)."""
        return self * x * self.reverse()

    def reflect(self, n: "Multivector") -> "Multivector":
        """Reflect ``self`` across hyperplane orthogonal to unit/non-null vector ``n``: ``-n * self * n^{-1}``."""
        return -(n * self * n.versor_inv())

    def dual(self) -> "Multivector":
        """Hodge/Clifford dual ``M * I^{-1}`` wrt full pseudoscalar ``I = e_0..e_{n-1}``."""
        pseudo = Multivector(self.sig, {(1 << self.sig.n) - 1: C_ONE})
        return self * pseudo.versor_inv()

    def derivative(self, wrt: str) -> "Multivector":
        return Multivector(self.sig, {m: v.derivative(wrt) for m, v in self.coeffs.items()})

    def substitute(self, sigma: dict) -> "Multivector":
        return Multivector(self.sig, {m: v.substitute(sigma) for m, v in self.coeffs.items()})

    def left_mul_linear(self) -> "CLinear":
        """Embed left multiplication ``X -> self * X`` as a ``2^n x 2^n`` ``CLinear`` map."""
        d = self.sig.dim
        rows = [[C_ZERO for _ in range(d)] for _ in range(d)]
        for a, va in self.coeffs.items():
            for b in range(d):
                sign, m = blade_product(self.sig, a, b)
                if sign != 0:
                    term = va if sign == 1 else -va
                    rows[m][b] = rows[m][b] + term
        return CLinear.matrix(rows)

    def evaluate(
        self,
        values: dict,
        prec: int = 256,
        target: float = 1e-40,
        max_prec: int | None = None,
    ) -> tuple[dict[int, acb], T.Compiled]:
        """Compile all non-zero blades into one shared total-real EML circuit and evaluate in Arb."""
        masks = sorted(self.coeffs.keys())
        balls, cp, _ = evaluate_cexprs([self.coeffs[m] for m in masks], values, prec, target, max_prec)
        return dict(zip(masks, balls)), cp

    def __repr__(self) -> str:
        if not self.coeffs:
            return "0"
        parts = [f"({v})*{self.sig.blade_name(m)}" if m else repr(v)
                 for m, v in sorted(self.coeffs.items())]
        return " + ".join(parts)


def boost_rotor(bivector_unit: Multivector, rapidity: O.Expr) -> Multivector:
    """Lorentz boost / hyperbolic rotor ``exp(-rapidity/2 * B) = cosh(eta/2) - sinh(eta/2) * B``
    for a unit timelike bivector ``B^2 = +1``. Compiles cleanly in total real arithmetic."""
    half = rapidity / O.const(2)
    return Multivector.scalar(bivector_unit.sig, cosh_expr(half)) - (sinh_expr(half) * bivector_unit)


def vector_derivative(
    field: Multivector,
    coords: Iterable[str],
    reciprocal: bool = True,
) -> Multivector:
    """Geometric Algebra Dirac / vector derivative ``nabla M = sum_k e^k d_k M``.

    When ``reciprocal=True`` (default), uses the reciprocal basis ``e^k = g^{kk} e_k``
    for non-degenerate generators (so ``nabla^2 = sum_k g^{kk} d_k^2`` matches the
    metric Laplacian / Minkowski d'Alembertian ``Box`` directly).
    """
    sig = field.sig
    coords = list(coords)
    if len(coords) != sig.n:
        raise ValueError(f"Expected {sig.n} coordinate names, got {len(coords)}")
    acc = Multivector(sig)
    for k, name in enumerate(coords):
        sq = sig.square(k)
        if sq == 0:
            if reciprocal:
                raise ValueError(f"Degenerate direction e_{k} has no reciprocal frame e^{k}")
            ek = Multivector.basis(sig, k)
        else:
            ek = Multivector.basis(sig, k, coeff=sq if reciprocal else 1)
        acc = acc + (ek * field.derivative(name))
    return acc


def blade_commutator(A: Multivector, B: Multivector) -> Multivector:
    """Commutator product ``(A*B - B*A)/2`` (Lie bracket in geometric algebra)."""
    return (A * B - B * A) / O.const(2)


def blade_anticommutator(A: Multivector, B: Multivector) -> Multivector:
    """Anticommutator product ``(A*B + B*A)/2``."""
    return (A * B + B * A) / O.const(2)


# ------------------------------------------------------------------ 3. Complex Linear Maps & Matrices

class CMatrix:
    """Dense matrix of ``CExpr`` entries (supports ``@``, ``+``, ``-``, ``*``, trace, commutator)."""

    def __init__(self, rows: list[list]):
        self.rows = [[CExpr.lift(c) for c in r] for r in rows]
        self.nrows = len(self.rows)
        self.ncols = len(self.rows[0]) if self.nrows else 0

    @classmethod
    def eye(cls, n: int) -> "CMatrix":
        return cls([[C_ONE if i == j else C_ZERO for j in range(n)] for i in range(n)])

    def __neg__(self) -> "CMatrix":
        return CMatrix([[-c for c in r] for r in self.rows])

    def __add__(self, other: "CMatrix") -> "CMatrix":
        return CMatrix([[a + b for a, b in zip(ra, rb)] for ra, rb in zip(self.rows, other.rows)])

    def __sub__(self, other: "CMatrix") -> "CMatrix":
        return CMatrix([[a - b for a, b in zip(ra, rb)] for ra, rb in zip(self.rows, other.rows)])

    def __mul__(self, scalar) -> "CMatrix":
        s = CExpr.lift(scalar)
        return CMatrix([[c * s for c in r] for r in self.rows])

    def __rmul__(self, scalar) -> "CMatrix":
        s = CExpr.lift(scalar)
        return CMatrix([[s * c for c in r] for r in self.rows])

    def __matmul__(self, other):
        if isinstance(other, list):
            # Matrix acting on a column spinor/vector.
            out = []
            for r in self.rows:
                acc = C_ZERO
                for a, x in zip(r, other):
                    acc = acc + a * CExpr.lift(x)
                out.append(acc)
            return out
        # Matrix-matrix product.
        out = []
        for i in range(self.nrows):
            row = []
            for j in range(other.ncols):
                acc = C_ZERO
                for k in range(self.ncols):
                    acc = acc + self.rows[i][k] * other.rows[k][j]
                row.append(acc)
            out.append(row)
        return CMatrix(out)

    def dagger(self) -> "CMatrix":
        return CMatrix([[self.rows[j][i].conj() for j in range(self.nrows)] for i in range(self.ncols)])

    def trace(self) -> CExpr:
        acc = C_ZERO
        for i in range(min(self.nrows, self.ncols)):
            acc = acc + self.rows[i][i]
        return acc

    def is_zero_structural(self) -> bool:
        return all(c.is_zero for r in self.rows for c in r)

    def evaluate(self, values: dict | None = None, prec: int = 256) -> tuple[list[list[acb]], T.Compiled]:
        flat = [c for r in self.rows for c in r]
        vals, cp, _ = evaluate_cexprs(flat, values or {}, prec=prec)
        grid = [[vals[i * self.ncols + j] for j in range(self.ncols)] for i in range(self.nrows)]
        return grid, cp


class CLinear:
    """Complex linear operator on ``n`` state components via symbolic substitution,
    mirroring ``eml.operators.Linear`` over ``CExpr``."""

    def __init__(self, rows: list[CExpr]):
        self.rows = list(rows)
        self.n = len(self.rows)

    @classmethod
    def matrix(cls, M) -> "CLinear":
        mat = M.rows if isinstance(M, CMatrix) else M
        n = len(mat)
        vs = [CExpr(O.var(f"cv{k}"), O.ZERO) for k in range(n)]
        rows = []
        for r in mat:
            acc = C_ZERO
            for c, v in zip(r, vs):
                acc = acc + CExpr.lift(c) * v
            rows.append(acc)
        return cls(rows)

    def __call__(self, state: list[CExpr]) -> list[CExpr]:
        # Substitute real/imag parts independently by encoding state components into cv{k}
        # when state is real, or applying directly via CMatrix when complex.
        mat = self.coefficients()
        return mat @ state

    def __matmul__(self, other: "CLinear") -> "CLinear":
        return CLinear.matrix(self.coefficients() @ other.coefficients())

    def coefficients(self) -> CMatrix:
        return CMatrix([[r.derivative(f"cv{k}") for k in range(self.n)] for r in self.rows])


# ------------------------------------------------------------------ 4. Spacetime Dirac Matrices & Differential Operators

MINKOWSKI_METRIC = (1, -1, -1, -1)

# Pauli 2x2 matrices as CMatrix
PAULI_0 = CMatrix.eye(2)
PAULI_1 = CMatrix([[0, 1], [1, 0]])
PAULI_2 = CMatrix([[0, -C_I], [C_I, 0]])
PAULI_3 = CMatrix([[1, 0], [0, -1]])


def _block2(A: CMatrix, B: CMatrix, C_mat: CMatrix, D: CMatrix) -> CMatrix:
    return CMatrix([
        A.rows[0] + B.rows[0],
        A.rows[1] + B.rows[1],
        C_mat.rows[0] + D.rows[0],
        C_mat.rows[1] + D.rows[1],
    ])


def _z2() -> CMatrix:
    return CMatrix([[0, 0], [0, 0]])


def dirac_gammas(rep: str = "dirac") -> tuple[CMatrix, CMatrix, CMatrix, CMatrix]:
    """Return ``(gamma^0, gamma^1, gamma^2, gamma^3)`` in the chosen representation:

    - ``'dirac'``: Dirac-Pauli representation (``gamma^0 = diag(I, -I)``)
    - ``'weyl'``: Chiral / Weyl representation (``gamma^5 = diag(-I, I)``)
    - ``'majorana'``: Purely imaginary representation (``i gamma^mu`` real)
    """
    Z = _z2()
    if rep == "dirac":
        g0 = _block2(PAULI_0, Z, Z, -PAULI_0)
        g1 = _block2(Z, PAULI_1, -PAULI_1, Z)
        g2 = _block2(Z, PAULI_2, -PAULI_2, Z)
        g3 = _block2(Z, PAULI_3, -PAULI_3, Z)
        return (g0, g1, g2, g3)
    if rep == "weyl":
        g0 = _block2(Z, PAULI_0, PAULI_0, Z)
        g1 = _block2(Z, PAULI_1, -PAULI_1, Z)
        g2 = _block2(Z, PAULI_2, -PAULI_2, Z)
        g3 = _block2(Z, PAULI_3, -PAULI_3, Z)
        return (g0, g1, g2, g3)
    if rep == "majorana":
        g0 = _block2(Z, PAULI_2, PAULI_2, Z)
        g1 = _block2(C_I * PAULI_3, Z, Z, C_I * PAULI_3)
        g2 = _block2(Z, -PAULI_2, PAULI_2, Z)
        g3 = _block2(-C_I * PAULI_1, Z, Z, -C_I * PAULI_1)
        return (g0, g1, g2, g3)
    raise ValueError(f"Unknown gamma representation: {rep!r}")


DIRAC_GAMMAS = dirac_gammas("dirac")
WEYL_GAMMAS = dirac_gammas("weyl")
MAJORANA_GAMMAS = dirac_gammas("majorana")


def gamma5(gammas: tuple[CMatrix, CMatrix, CMatrix, CMatrix] = DIRAC_GAMMAS) -> CMatrix:
    """Chirality matrix ``gamma^5 = i * gamma^0 @ gamma^1 @ gamma^2 @ gamma^3``."""
    return C_I * (gammas[0] @ gammas[1] @ gammas[2] @ gammas[3])


def chiral_projectors(gammas: tuple[CMatrix, CMatrix, CMatrix, CMatrix] = DIRAC_GAMMAS) -> tuple[CMatrix, CMatrix]:
    """``(P_L, P_R) = ((I - gamma^5)/2, (I + gamma^5)/2)``."""
    g5 = gamma5(gammas)
    half = CExpr(O.const(Fraction(1, 2)), O.ZERO)
    I4 = CMatrix.eye(4)
    return (half * (I4 - g5), half * (I4 + g5))


def sigma_tensor(
    mu: int,
    nu: int,
    gammas: tuple[CMatrix, CMatrix, CMatrix, CMatrix] = DIRAC_GAMMAS,
) -> CMatrix:
    """Lorentz spin generator ``sigma^{mu nu} = (i/2) [gamma^mu, gamma^nu]``."""
    half_i = CExpr(O.ZERO, O.const(Fraction(1, 2)))
    return half_i * (gammas[mu] @ gammas[nu] - gammas[nu] @ gammas[mu])


def feynman_slash(
    vec4: Iterable,
    gammas: tuple[CMatrix, CMatrix, CMatrix, CMatrix] = DIRAC_GAMMAS,
    metric: tuple[int, int, int, int] = MINKOWSKI_METRIC,
) -> CMatrix:
    """Feynman slash ``slashed(p) = sum_mu eta_{mu mu} p^mu gamma^mu``."""
    v = [CExpr.lift(x) for x in vec4]
    if len(v) != 4:
        raise ValueError("Expected 4-vector")
    acc = CMatrix([[0] * 4 for _ in range(4)])
    for g, p, eta in zip(gammas, v, metric):
        acc = acc + ((CExpr.lift(eta) * p) * g)
    return acc


def dirac_slash(
    psi: list,
    coords: tuple[str, str, str, str] = ("t", "x", "y", "z"),
    gammas: tuple[CMatrix, CMatrix, CMatrix, CMatrix] = DIRAC_GAMMAS,
) -> list[CExpr]:
    """Apply covariant spacetime Dirac derivative ``slashed(partial) psi = sum_{mu=0}^3 gamma^mu d_{x^mu} psi``."""
    psi_c = [CExpr.lift(c) for c in psi]
    acc = [C_ZERO, C_ZERO, C_ZERO, C_ZERO]
    for mu, name in enumerate(coords):
        dpsi = [c.derivative(name) for c in psi_c]
        term = gammas[mu] @ dpsi
        acc = [a + b for a, b in zip(acc, term)]
    return acc


def dirac_operator(
    psi: list,
    mass,
    coords: tuple[str, str, str, str] = ("t", "x", "y", "z"),
    gammas: tuple[CMatrix, CMatrix, CMatrix, CMatrix] = DIRAC_GAMMAS,
) -> list[CExpr]:
    """Apply massive Dirac operator ``(i gamma^mu d_mu - m) psi`` (units ``hbar = c = 1``)."""
    psi_c = [CExpr.lift(c) for c in psi]
    m = CExpr.lift(mass)
    sl = dirac_slash(psi_c, coords=coords, gammas=gammas)
    return [C_I * s - m * p for s, p in zip(sl, psi_c)]


def klein_gordon(
    psi: list,
    coords: tuple[str, str, str, str] = ("t", "x", "y", "z"),
    metric: tuple[int, int, int, int] = MINKOWSKI_METRIC,
) -> list[CExpr]:
    """Apply d'Alembertian ``Box psi = (d_t^2 - d_x^2 - d_y^2 - d_z^2) psi`` componentwise."""
    psi_c = [CExpr.lift(c) for c in psi]
    out = []
    for comp in psi_c:
        acc = C_ZERO
        for eta, name in zip(metric, coords):
            acc = acc + CExpr.lift(eta) * comp.derivative(name).derivative(name)
        out.append(acc)
    return out


def dirac_eigenspinor_u(
    p1: O.Expr,
    p2: O.Expr,
    p3: O.Expr,
    mass: O.Expr,
    spin: int = 0,
    gammas: tuple[CMatrix, CMatrix, CMatrix, CMatrix] = DIRAC_GAMMAS,
) -> tuple[O.Expr, list[CExpr]]:
    """Construct positive-energy Dirac eigenspinor ``u^(s)(p)`` in Dirac representation:

        u^(s)(p) = (slashed(p) + m) e_s

    where ``E = sqrt(p^2 + m^2)`` and ``s in {0, 1}``. Since ``(slashed(p) - m)(slashed(p) + m)
    = p^2 - m^2 = 0``, ``u^(s)(p)`` is an exact solution of ``(slashed(p) - m) u = 0``."""
    if spin not in (0, 1):
        raise ValueError("spin must be 0 or 1")
    E = O.sqrt(mass * mass + p1 * p1 + p2 * p2 + p3 * p3)
    m = CExpr.lift(mass)
    op = feynman_slash((E, p1, p2, p3), gammas=gammas) + m * CMatrix.eye(4)
    basis = [C_ONE if i == spin else C_ZERO for i in range(4)]
    return E, op @ basis


def plane_wave_mode(
    energy: O.Expr,
    p1: O.Expr,
    p2: O.Expr,
    p3: O.Expr,
    coords: tuple[str, str, str, str] = ("t", "x", "y", "z"),
) -> O.Expr:
    """Wick-analytic exponential mode ``exp(E t + p.x)`` or real evanescent mode.
    For oscillatory Lorentzian plane waves ``exp(-i (E t - p.x))``, combine with
    complex ``T.Ops('real', 'compact')`` via ``exp(-i_gate * phase)``."""
    t, x, y, z = (O.var(c) for c in coords)
    return O.exp(energy * t - p1 * x - p2 * y - p3 * z)


I_COMPACT_EXPR = O.from_tree(C.i_compact_tree())


def oscillatory_plane_wave(
    energy: O.Expr,
    p1: O.Expr,
    p2: O.Expr,
    p3: O.Expr,
    coords: tuple[str, str, str, str] = ("t", "x", "y", "z"),
) -> O.Expr:
    """Complex oscillatory plane wave ``exp(-i (E t - p1 x - p2 y - p3 z))`` as an
    ``O.Expr`` using the constant tree ``i_compact_tree()``. Evaluate with
    ``O.evaluate(..., ops=T.Ops('real', 'compact'))`` away from zero intermediates."""
    t, x, y, z = (O.var(c) for c in coords)
    phase = energy * t - p1 * x - p2 * y - p3 * z
    return O.exp(-I_COMPACT_EXPR * phase)


def eval_spinor(
    spinor: list,
    values: dict,
    prec: int = 256,
    target: float = 1e-40,
    max_prec: int | None = None,
) -> tuple[list[acb], T.Compiled]:
    """Compile a 4-component ``CExpr`` spinor to one shared total-real EML circuit."""
    balls, cp, _ = evaluate_cexprs([CExpr.lift(c) for c in spinor], values, prec, target, max_prec)
    return balls, cp
