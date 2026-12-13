"""Typed expressions, shared scalar port graphs and pure EML circuits.

Compact arithmetic gadgets have the admissibility conditions documented in
eml.compact. Verification evaluates the actual emitted circuit at a probe.
LOG_L chooses the generated logarithm (imaginary part in [-pi, pi)).
"""

from __future__ import annotations

import cmath
import math
import operator
from dataclasses import dataclass
from functools import cache, cached_property, lru_cache
from fractions import Fraction

import numpy as np
from scipy.linalg import expm, logm

from eml import canonical, compact as C, constants, exact_eval, godel, tree
from eml.clifford import Signature, blade_product


class Arithmetic:
    def __add__(self, b):
        return self._apply("ADD", b)

    def __sub__(self, b):
        return self._apply("SUB", b)

    def __mul__(self, b):
        return self._apply("MUL", b)

    def __truediv__(self, b):
        return self._apply("DIV", b)

    def __radd__(self, a):
        return self.lift(a) + self

    def __rsub__(self, a):
        return self.lift(a) - self

    def __rmul__(self, a):
        return self.lift(a) * self

    def __rtruediv__(self, a):
        return self.lift(a) / self

    def __neg__(self):
        return self.neg()

    def neg(self):
        return self._apply("NEG")

    def inv(self):
        return self._apply("INV")

    def exp(self):
        return self._apply("EXP")

    def log_l(self):
        return self._apply("LOG_L")

    def sqr(self):
        return self._apply("SQR")

    def sqrt(self):
        return self._apply("SQRT")

    def cosh(self):
        return self._apply("COSH")

    def sinh(self):
        return self._apply("SINH")

    def cos(self):
        return self._apply("COS")

    def sin(self):
        return self._apply("SIN")

    def eml(self, b):
        return self._apply("EML", b)

    def lse(self, b, temp=None):
        return self._apply("LSE", b, var("z") if temp is None else temp)


@dataclass(frozen=True, eq=False)
class ScalarExpr(Arithmetic):
    op: str
    args: tuple = ()
    value: str | int | None = None

    @staticmethod
    def lift(value):
        if isinstance(value, ScalarExpr):
            return value
        if isinstance(value, float):
            value = Fraction(str(value))
        if isinstance(value, Fraction):
            if value.denominator > 1:
                return const_int(value.numerator) / value.denominator
            value = value.numerator
        return const_int(operator.index(value))

    def _apply(self, op, *args):
        return _box(op, (self, *(self.lift(a) for a in args)))

    def to_ir(self):
        return PortGraphIR(self)

    def evaluate(self, env=None):
        return self.to_ir().evaluate(env)[0]

    def jet(self, tangents):
        """Seed each variable with a supplied scalar direction (default zero)."""

        def visit(e, args):
            if args:
                return args[0]._apply(e.op, *args[1:])
            return DualJetExpr(e, tangents.get(e.value, 0) if e.op == "LEAF" else 0)

        return self.to_ir().map(visit)[0]

    @staticmethod
    def var(name):
        return var(name)

    @staticmethod
    def const_int(n):
        return const_int(n)

    @staticmethod
    def one():
        return one()

    @staticmethod
    def e():
        return one().exp()

    @staticmethod
    def i():
        return _box("CONST_I")

    @staticmethod
    def pi():
        return _box("CONST_PI")


def _box(op, args=(), value=None):
    return _intern_box(op, args, value)


@lru_cache(maxsize=65536)
def _intern_box(op, args, value):
    return ScalarExpr(op, args, value)


def const_int(n):
    n = operator.index(n)
    if n == 1:
        return one()
    if n == -1:
        return _box("CONST_NEG_ONE", value=-1)
    if n < 0:
        return -const_int(-n)
    return _box("CONST_NAT", value=n)


def var(name):
    tree.var(name)
    return _box("LEAF", value=name)


def one():
    return _box("LEAF", value=1)


e, i, pi = ScalarExpr.e, ScalarExpr.i, ScalarExpr.pi
eml, lse = ScalarExpr.eml, ScalarExpr.lse
neg, inv, exp, log_l = ScalarExpr.neg, ScalarExpr.inv, ScalarExpr.exp, ScalarExpr.log_l
sqr, sqrt = ScalarExpr.sqr, ScalarExpr.sqrt
cosh, sinh, cos, sin = ScalarExpr.cosh, ScalarExpr.sinh, ScalarExpr.cos, ScalarExpr.sin


def _log_l(a):
    if a.imag == 0 and a.real < 0:
        return complex(math.log(-a.real), -math.pi)
    return cmath.log(a)


def _lse(a, b, t):
    if t.imag == 0 and t.real <= 0:
        raise ValueError("temperature must be positive")
    if t.imag == 0 and a.imag == b.imag == 0:
        return max(a.real, b.real) + t.real * math.log1p(math.exp(-abs(a - b) / t.real))
    return t * _log_l(cmath.exp(a / t) + cmath.exp(b / t))


_EVAL = dict(
    ADD=operator.add,
    SUB=operator.sub,
    MUL=operator.mul,
    DIV=operator.truediv,
    NEG=operator.neg,
    INV=lambda a: 1 / a,
    SQR=lambda a: a * a,
    EXP=cmath.exp,
    LOG_L=_log_l,
    SQRT=cmath.sqrt,
    SIN=cmath.sin,
    COS=cmath.cos,
    SINH=cmath.sinh,
    COSH=cmath.cosh,
    LSE=_lse,
    EML=lambda a, b: cmath.exp(a) - cmath.log(b),
)


def _ref(e, args, env):
    if args:
        return _EVAL[e.op](*args)
    if e.op == "CONST_I":
        return 1j
    if e.op == "CONST_PI":
        return math.pi
    return complex(env[e.value] if isinstance(e.value, str) else e.value)


@dataclass(frozen=True)
class DualJetExpr(Arithmetic):
    primal: ScalarExpr
    tangent: ScalarExpr

    def __post_init__(self):
        for field in ("primal", "tangent"):
            object.__setattr__(self, field, ScalarExpr.lift(getattr(self, field)))

    @staticmethod
    def lift(a):
        return a if isinstance(a, DualJetExpr) else DualJetExpr(a, 0)

    def _apply(self, op, *args):
        jets = [self.lift(v) for v in args]
        a, da = self.primal, self.tangent
        primal = a._apply(op, *(j.primal for j in jets))
        if jets:
            b, db = jets[0].primal, jets[0].tangent
        if op == "EML":
            d = a.exp() * da - db / b
        elif op == "ADD":
            d = da + db
        elif op == "SUB":
            d = da - db
        elif op == "MUL":
            d = da * b + a * db
        elif op == "DIV":
            d = (da - primal * db) / b
        elif op == "EXP":
            d = primal * da
        elif op == "LOG_L":
            d = da / a
        elif op == "NEG":
            d = -da
        elif op == "INV":
            d = -da / a.sqr()
        elif op == "SQR":
            d = 2 * a * da
        elif op == "SQRT":
            d = da / (2 * primal)
        elif op == "SIN":
            d = a.cos() * da
        elif op == "COS":
            d = -(a.sin() * da)
        elif op == "SINH":
            d = a.cosh() * da
        elif op == "COSH":
            d = a.sinh() * da
        elif op == "LSE":
            t, dt = jets[1].primal, jets[1].tangent
            wa = ((a - primal) / t).exp()
            wb = ((b - primal) / t).exp()
            d = wa * da + wb * db + dt * ((primal - wa * a - wb * b) / t)
        else:
            raise ValueError(op)
        return DualJetExpr(primal, d)

    def to_ir(self):
        return PortGraphIR(self.primal, self.tangent)

    def evaluate(self, env=None):
        return self.to_ir().evaluate(env)


def _rewrite(e, defined, nz):
    a, *rest = e.args
    b = rest[0] if rest else None
    if e.op in ("EXP", "EML") and (b is None or b is one()):
        if a.op == "LOG_L" and a.args[0] in nz:
            return a.args[0]
        if e.op == "EML":
            return a.exp()
    if e.op == "LOG_L" and a.op == "EXP" and a.args == (one(),):
        return one()
    if e.op == a.op == "NEG" or e.op == a.op == "INV" and a.args[0] in nz:
        return a.args[0]
    if e.op == "ADD" and a.op == "NEG" and a.args == (b,) and b in defined:
        return const_int(0)
    if e.op == "ADD" and b.op == "NEG" and b.args == (a,) and a in defined:
        return const_int(0)
    if e.op == "SUB" and a is b and a in defined:
        return const_int(0)
    if e.op in ("MUL", "DIV") and b is one():
        return a
    if e.op == "MUL" and a is one():
        return b
    if e.op == "DIV" and a is b and a in nz:
        return one()
    if e.op == "DIV" and a is const_int(0) and b in nz:
        return const_int(0)
    if e.op == "MUL" and a is i() and b is i():
        return const_int(-1)
    if e.op == "MUL" and a is const_int(-1):
        return -b
    if e.op == "MUL" and b is const_int(-1):
        return -a
    if e.op == "NEG" and a is one():
        return const_int(-1)
    if e.op == "NEG" and a is const_int(-1):
        return one()
    zero = const_int(0)
    if e.op in ("ADD", "SUB") and b is zero:
        return a
    if e.op == "ADD" and a is zero:
        return b
    if e.op == "SUB" and a is zero:
        return -b
    if e.op == "NEG" and a is zero:
        return zero
    if e.op == "MUL" and (a is zero and b in defined or b is zero and a in defined):
        return zero
    return e


class PortGraphIR:
    """Topologically ordered, structurally interned scalar wires and ordered outputs."""

    def __init__(self, *outputs):
        self.nodes = []
        self.trace = []
        seen, boxes = {}, {}
        stack = list(reversed(outputs))
        while stack:
            n = stack[-1]
            if n in seen:
                stack.pop()
                continue
            missing = [a for a in n.args if a not in seen]
            if missing:
                stack.extend(reversed(missing))
                continue
            key = n.op, tuple(seen[a] for a in n.args), n.value
            if key not in boxes:
                boxes[key] = _box(*key)
                self.nodes.append(boxes[key])
            seen[n] = boxes[key]
            stack.pop()
        self.outputs = tuple(seen[a] for a in outputs)

    def map(self, fn):
        wires = {}
        for n in self.nodes:
            wires[n] = fn(n, tuple(wires[a] for a in n.args))
        return tuple(wires[o] for o in self.outputs)

    def evaluate(self, env=None):
        return self.map(lambda e, args: _ref(e, args, env or {}))

    def optimize_2cells(self, max_passes=8, *, nonzero=()):
        """Return a new graph. Explicit nonzero assumptions also imply definedness."""
        graph = self
        trace = list(self.trace)
        for _ in range(max_passes):
            nz = {var(v) if isinstance(v, str) else v for v in nonzero}
            defined = set(nz)

            def visit(n, args):
                e = _box(n.op, args, n.value)
                op = e.op
                if not args:
                    defined.add(e)
                    if not isinstance(e.value, str) and e.value != 0:
                        nz.add(e)
                elif all(a in defined for a in args):
                    guards = {
                        "EML": args[-1],
                        "DIV": args[-1],
                        "LOG_L": args[0],
                        "INV": args[0],
                    }
                    if op != "LSE" and (op not in guards or guards[op] in nz):
                        defined.add(e)
                        if (
                            op == "EXP"
                            or op in ("INV", "NEG", "MUL", "DIV", "SQRT", "SQR")
                            and all(a in nz for a in args)
                        ):
                            nz.add(e)
                out = _rewrite(e, defined, nz) if args else e
                if out is not e:
                    trace.append((op, e, out))
                    if e in defined:
                        defined.add(out)
                    if e in nz:
                        nz.add(out)
                return out

            before = len(trace)
            graph = PortGraphIR(*graph.map(visit))
            if len(trace) == before:
                break
        if graph is self:
            graph = PortGraphIR(*self.outputs)
        graph.trace = trace
        return graph

    def lower(self):
        pool = {}
        # Remember canonical children by identity so each gadget boundary is O(1).
        memo = {}

        def intern(n):
            stack = [n]
            while stack:
                raw = stack[-1]
                if id(raw) in memo:
                    stack.pop()
                    continue
                if isinstance(raw, tree.Leaf):
                    result = pool.setdefault(raw.id, raw)
                elif id(raw.left) not in memo:
                    stack.append(raw.left)
                    continue
                elif id(raw.right) not in memo:
                    stack.append(raw.right)
                    continue
                else:
                    left, right = memo[id(raw.left)][1], memo[id(raw.right)][1]
                    key = id(left), id(right)
                    result = pool.get(key)
                    if result is None:
                        pool[key] = result = tree.EML(left, right)
                memo[id(raw)] = (raw, result)
                memo[id(result)] = (result, result)
                stack.pop()
            return memo[id(n)][1]

        roots = self.map(lambda e, args: intern(_lower(e, args)))
        return LoweredEmlArtifact(roots, sum(isinstance(k, tuple) for k in pool))


def _lower(e, args):
    if e.op == "LEAF":
        return tree.one() if e.value == 1 else tree.var(e.value)
    if e.op == "CONST_NAT":
        if e.value <= 8:
            return C.nat_tree(e.value)
        result = tree.one()
        two = C.two_nine_tree()
        for bit in bin(e.value)[3:]:
            result = C.mul_tree(two, result)
            if bit == "1":
                result = C.plus_one_tree(result)
        return result
    if e.op == "CONST_NEG_ONE":
        return C.neg_one_tree()
    if e.op == "CONST_PI":
        return C.pi_compact_tree()
    if e.op == "CONST_I":
        return C.i_compact_tree()
    exp = constants.exp_tree
    ops = dict(
        EML=tree.EML,
        EXP=exp,
        LOG_L=constants.log_template,
        NEG=lambda a: C.div_tree(a, C.neg_one_tree()),
        INV=C.reciprocal_tree,
        ADD=C.add_global_tree,
        SUB=lambda a, b: C.add_global_tree(a, C.neg_global_tree(b)),
        MUL=C.mul_tree,
        DIV=C.div_tree,
        SQR=C.square_tree,
        SQRT=C.sqrt_tree,
        COSH=C.cosh_tree,
        SINH=C.sinh_tree,
        COS=lambda a: C.cosh_tree(C.mul_tree(C.i_compact_tree(), a)),
        SIN=lambda a: C.div_tree(
            C.sinh_tree(C.mul_tree(C.i_compact_tree(), a)), C.i_compact_tree()
        ),
        LSE=lambda a, b, t: C.mul_tree(
            t,
            constants.log_template(
                C.add_global_tree(exp(C.div_tree(a, t)), exp(C.div_tree(b, t)))
            ),
        ),
    )
    return ops[e.op](*args)


@dataclass(frozen=True)
class LoweredEmlArtifact:
    outputs: tuple[tree.Node, ...]
    dag_size: int

    @cached_property
    def tree_internals(self):
        return sum(map(tree.internal_count, self.outputs))

    @property
    def compression_ratio(self):
        return self.tree_internals / self.dag_size if self.dag_size else 1.0

    @cached_property
    def dag_godel_ids(self):
        return tuple(map(godel.dag_godel_encode, self.outputs))

    @cached_property
    def canonical_hex(self):
        return tuple(canonical.serialize(o).hex() for o in self.outputs)

    def evaluate(self, env=None):
        return tuple(exact_eval.evaluate(o, env) for o in self.outputs)


def to_lean_tree(node):
    """Emit shared let bindings, with the expected type EML.Tree at each binding."""
    lines = []

    def gate(a, b):
        name = f"t{len(lines)}"
        lines.append(f"let {name} : EML.Tree := .eml {a} {b}")
        return name

    def leaf(n):
        if n.id == 0:
            return ".one"
        if tree.is_var(n):
            return f"(.var {n.id-1})"
        raise ValueError("expected a pure EML tree")

    result = tree.fold(node, leaf, gate)
    return "(\n" + "\n".join("  " + s for s in [*lines, result]) + "\n)"


@dataclass(frozen=True)
class QuatEndoExpr:
    """Complex-linear maps on two formal ports. Coefficients may depend on z."""

    rows: tuple

    def __matmul__(self, other):
        # Substitute both inner linear forms into each outer row simultaneously.
        return QuatEndoExpr(
            tuple(
                tuple(a * other.rows[0][j] + b * other.rows[1][j] for j in range(2))
                for a, b in self.rows
            )
        )

    def __add__(self, other):
        return QuatEndoExpr(
            tuple(
                tuple(a + b for a, b in zip(r, s))
                for r, s in zip(self.rows, other.rows)
            )
        )

    def __neg__(self):
        return QuatEndoExpr(tuple(tuple(-a for a in row) for row in self.rows))

    def scalar_part(self):
        return (self.rows[0][0] + self.rows[1][1]) / 2

    def norm_sq(self):
        (a, b), (c, d) = self.rows
        return a * d - b * c

    def to_ir(self):
        return PortGraphIR(
            *(a * var("x") + b * var("y") for a, b in self.rows)
        ).optimize_2cells()

    def evaluate(self, u, v, **params):
        return self.to_ir().evaluate(dict(params, x=u, y=v))


def quat_from_components(q0, q1, q2, q3):
    a, b, c, d = map(ScalarExpr.lift, (q0, q1, q2, q3))
    return QuatEndoExpr(((a + i() * b, c + i() * d), (-c + i() * d, a - i() * b)))


def quat_id():
    return quat_from_components(1, 0, 0, 0)


def quat_i():
    return quat_from_components(0, 1, 0, 0)


def quat_j():
    return quat_from_components(0, 0, 1, 0)


def quat_k():
    return quat_from_components(0, 0, 0, 1)


class CliffordExpr:
    """Sparse multivector. The output port order is ascending blade mask."""

    def __init__(self, signature, coeffs):
        self.signature = signature
        self.coeffs = {}
        for mask, value in sorted(coeffs.items()):
            if not 0 <= mask < signature.dim:
                raise ValueError("invalid blade mask")
            value = ScalarExpr.lift(value).to_ir().optimize_2cells().outputs[0]
            if value is not const_int(0):
                self.coeffs[mask] = value

    @classmethod
    def basis(cls, sig, index):
        if not 0 <= index < sig.n:
            raise IndexError(index)
        return cls(sig, {1 << index: 1})

    def __add__(self, other):
        if self.signature != other.signature:
            raise ValueError("incompatible signatures")
        return CliffordExpr(
            self.signature,
            {
                m: self.coeffs.get(m, 0) + other.coeffs.get(m, 0)
                for m in self.coeffs.keys() | other.coeffs.keys()
            },
        )

    def _product(self, other, wedge):
        if self.signature != other.signature:
            raise ValueError("incompatible signatures")
        out = {}
        for m, a in self.coeffs.items():
            for n, b in other.coeffs.items():
                if wedge and m & n:
                    continue
                sign, mask = blade_product(self.signature, m, n)
                out[mask] = out.get(mask, 0) + sign * a * b
        return CliffordExpr(self.signature, out)

    def __mul__(self, other):
        return self._product(other, False)

    def __xor__(self, other):
        return self._product(other, True)

    def grade(self, k):
        return CliffordExpr(
            self.signature, {m: v for m, v in self.coeffs.items() if m.bit_count() == k}
        )

    def exp_bivector(self):
        """Exponentiate a bivector in dimension <=4 via its central square.

        For a decomposable blade the closed form also handles zero angles.
        General spectral formulas apply on the open set of nonzero eigenroots.
        """
        sig = self.signature
        if any(m.bit_count() != 2 for m in self.coeffs) or sig.n > 4:
            raise ValueError("expected a bivector in dimension <=4")
        identity = CliffordExpr(sig, {0: 1})
        if not self.coeffs:
            return identity
        if len(self.coeffs) == 1:
            ((m, v),) = self.coeffs.items()
            square, _ = blade_product(sig, m, m)
            if square < 0:
                return CliffordExpr(sig, {0: v.cos(), m: v.sin()})
            if square > 0:
                return CliffordExpr(sig, {0: v.cosh(), m: v.sinh()})
            return identity + self
        square = (self * self).coeffs
        scalar = square.get(0, const_int(0))
        top = sig.dim - 1

        def spectral(root_sq):
            if root_sq is const_int(0):
                return identity + self
            r = root_sq.sqrt()
            return CliffordExpr(sig, {0: r.cosh()}) + self * CliffordExpr(
                sig, {0: r.sinh() / r}
            )

        if sig.n < 4 or top not in square:
            return spectral(scalar)
        sign, _ = blade_product(sig, top, top)
        if not sign:
            raise ValueError("degenerate pseudoscalar")
        eigen = i() if sign < 0 else one()
        terms = [
            CliffordExpr(sig, {0: one() / 2, top: s / (2 * eigen)})
            * spectral(scalar + s * eigen * square[top])
            for s in (1, -1)
        ]
        return terms[0] + terms[1]

    def to_ir(self):
        return PortGraphIR(*self.coeffs.values())

    def evaluate(self, env=None):
        return dict(zip(self.coeffs, self.to_ir().evaluate(env)))


@dataclass(frozen=True)
class TropicalLSEExpr:
    op: str
    args: tuple

    @classmethod
    def lift(cls, a):
        return a if isinstance(a, cls) else cls("scalar", (ScalarExpr.lift(a),))

    @classmethod
    def var(cls, name):
        return cls.lift(var(name))

    def trop_add(self, b):
        return TropicalLSEExpr("max", (self, self.lift(b)))

    def trop_mul(self, b):
        return TropicalLSEExpr("plus", (self, self.lift(b)))

    def evaluate(self, env=None):
        if self.op == "scalar":
            v = complex(self.args[0].evaluate(env))
            if v.imag:
                raise ValueError("expected real tropical input")
            return v.real
        a, b = (s.evaluate(env) for s in self.args)
        return max(a, b) if self.op == "max" else a + b

    def smooth(self, temp=None):
        if self.op == "scalar":
            return self.args[0]
        if isinstance(temp, (int, float, Fraction)) and temp <= 0:
            raise ValueError("temperature must be positive")
        if isinstance(temp, (float, Fraction)):
            temp = ScalarExpr.lift(Fraction(str(temp)))
        a, b = (s.smooth(temp) for s in self.args)
        return a.lse(b, temp) if self.op == "max" else a + b

    def to_ir(self, temp=None):
        return self.smooth(temp).to_ir()


def trop_add(a, b):
    return TropicalLSEExpr.lift(a).trop_add(b)


def trop_mul(a, b):
    return TropicalLSEExpr.lift(a).trop_mul(b)


class Matrix2x2Model:
    @staticmethod
    def eml(a, b):
        b = np.asarray(b, dtype=complex)
        spectrum = np.linalg.eigvals(b)
        if np.any(
            (spectrum.real <= 0) & (abs(spectrum.imag) <= 1e-14 * (1 + abs(spectrum)))
        ):
            raise ValueError("matrix logarithm on the spectral cut")
        return expm(a) - logm(b)

    def evaluate(self, node, env):
        def leaf(n):
            if n.id == 0:
                return np.eye(2, dtype=complex)
            a = np.asarray(env[tree.LEAF_SYMBOLS[n.id]], dtype=complex)
            if a.shape != (2, 2):
                raise ValueError("expected a 2x2 matrix")
            return a

        return tree.fold(node, leaf, self.eml)


class PadicRescaledModel:
    """Evaluate integer lifts, carrying one guard digit down each log input."""

    def __init__(self, p=3, prec=10, *, iwasawa=True):
        if (
            p < 3
            or p % 2 == 0
            or any(p % k == 0 for k in range(3, math.isqrt(p) + 1, 2))
        ):
            raise ValueError("expected an odd prime")
        if prec < 1:
            raise ValueError("expected positive precision")
        self.p, self.prec, self.iwasawa = p, prec, iwasawa

    def _eml(self, a, b, prec):
        p = self.p
        modulus = p**prec
        if b % p == 0:
            raise ValueError("logarithm needs a unit")
        power = 1
        if b % p != 1:
            if not self.iwasawa:
                raise ValueError("expected a principal unit")
            power = p - 1
        u = (pow(b, power, p * modulus) - 1) // p
        exponential, logarithm, factorial = 1, 0, 1
        # v_p(n!) <= n/2; v_p(n) <= n/2 for every odd p.
        for n in range(1, 2 * (prec + 1)):
            factorial *= n

            def term(base, denominator, exponent):
                while denominator % p == 0:
                    denominator //= p
                    exponent -= 1
                if exponent >= prec:
                    return 0
                return (
                    pow(base, n, modulus)
                    * p**exponent
                    * pow(denominator, -1, modulus)
                    % modulus
                )

            exponential += term(a, factorial, n)
            logarithm += (1 if n % 2 else -1) * term(u, n, n - 1)
        return (exponential - logarithm * pow(power, -1, modulus)) % modulus

    def eml(self, a, b):
        return self._eml(operator.index(a), operator.index(b), self.prec)

    def evaluate(self, node, env):
        @cache
        def visit(n, prec):
            if isinstance(n, tree.Leaf):
                return 1 if n.id == 0 else operator.index(env[tree.LEAF_SYMBOLS[n.id]])
            return self._eml(visit(n.left, prec), visit(n.right, prec + 1), prec)

        return visit(node, self.prec)
