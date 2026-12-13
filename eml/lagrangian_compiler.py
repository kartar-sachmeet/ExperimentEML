"""Indexed symbolic calculus and variational systems compiled to pure TreeN EML.

Scalar variables have an integer wire index and an optional display name. Matrix
inputs use the last axis for variables. Results use the last axis for outputs.
Prefix bytes unfold sharing by definition and are materialized only on request.
"""

from __future__ import annotations

import cmath
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from functools import cache, cached_property, reduce
from itertools import product
import math
import operator

import numpy as np
import sympy as sp

from eml import compact as C, constants, exact_eval
from eml.tree import EML, Leaf


class LogL(sp.Function):
    """Generated logarithm, with imaginary part in [-pi, pi)."""

    nargs = 1

    @classmethod
    def eval(cls, x):
        if x == 1:
            return sp.S.Zero

    def fdiff(self, argindex=1):
        return 1 / self.args[0]


class Eml(sp.Function):
    nargs = 2

    def fdiff(self, argindex=1):
        return sp.exp(self.args[0]) if argindex == 1 else -1 / self.args[1]


def _raw(x):
    if isinstance(x, ExprN):
        return x.expr
    if isinstance(x, float):
        return sp.Rational(str(x))
    if isinstance(x, complex):
        return _raw(float(x.real)) + sp.I * _raw(float(x.imag))
    return sp.sympify(x)


class ExprN:
    """Hash-consed scalar over SymPy's exact commutative arithmetic DAG."""

    __slots__ = ("expr",)

    def __new__(cls, x):
        return _intern(_raw(x))

    def __setattr__(self, key, value):
        raise AttributeError("immutable expression")

    def __repr__(self):
        return str(self.expr)

    def __add__(self, b):
        return ExprN(self.expr + _raw(b))

    __radd__ = __add__

    def __sub__(self, b):
        return ExprN(self.expr - _raw(b))

    def __rsub__(self, a):
        return ExprN(_raw(a) - self.expr)

    def __mul__(self, b):
        return ExprN(self.expr * _raw(b))

    __rmul__ = __mul__

    def __truediv__(self, b):
        return ExprN(self.expr / _raw(b))

    def __rtruediv__(self, a):
        return ExprN(_raw(a) / self.expr)

    def __pow__(self, b):
        return ExprN(self.expr ** _raw(b))

    def __neg__(self):
        return ExprN(-self.expr)

    neg = __neg__

    def inv(self):
        return 1 / self

    def sqr(self):
        return self**2

    def sqrt(self):
        return ExprN(sp.sqrt(self.expr))

    def exp(self):
        return ExprN(sp.exp(self.expr))

    def log_l(self):
        return ExprN(LogL(self.expr))

    def sin(self):
        return ExprN(sp.sin(self.expr))

    def cos(self):
        return ExprN(sp.cos(self.expr))

    def sinh(self):
        return ExprN(sp.sinh(self.expr))

    def cosh(self):
        return ExprN(sp.cosh(self.expr))

    def eml(self, b):
        return ExprN(Eml(self.expr, _raw(b)))

    def diff(self, variable):
        return diff(self, variable)

    def subs(self, env):
        return ExprN(self.expr.xreplace({_raw(k): _raw(v) for k, v in env.items()}))

    def simplify(self):
        return ExprN(sp.simplify(self.expr))

    @staticmethod
    def var(index, name=None):
        return var(index, name)

    @staticmethod
    def const_int(n):
        return ExprN(operator.index(n))

    @staticmethod
    def pi():
        return ExprN(sp.pi)

    @staticmethod
    def i():
        return ExprN(sp.I)


@cache
def _intern(expr):
    value = object.__new__(ExprN)
    object.__setattr__(value, "expr", expr)
    return value


def var(index, name=None):
    if isinstance(index, str) and index.startswith("v_"):
        index = int(index[2:])
    index = operator.index(index)
    if not 0 <= index <= 0xFFFFFFFF:
        raise ValueError("wire variable index must fit uint32")
    return ExprN(sp.Symbol(f"v_{index}" + (f"__{name}" if name else "")))


const_int, i, pi, eml = ExprN.const_int, ExprN.i, ExprN.pi, ExprN.eml
exp, log_l, sqr, sqrt, neg, inv = (
    ExprN.exp,
    ExprN.log_l,
    ExprN.sqr,
    ExprN.sqrt,
    ExprN.neg,
    ExprN.inv,
)
sin, cos, sinh, cosh = ExprN.sin, ExprN.cos, ExprN.sinh, ExprN.cosh


def _slot(sym):
    return int(sym.name.split("__", 1)[0].removeprefix("v_"))


def _variable(expr, v):
    if isinstance(v, ExprN):
        return v.expr
    return next((s for s in expr.free_symbols if _slot(s) == v), var(v).expr)


@cache
def diff(expr, var_idx):
    expr = _raw(expr)
    return ExprN(sp.diff(expr, _variable(expr, var_idx)))


def _postorder(roots):
    seen = set()
    stack = [(e, False) for e in roots]
    while stack:
        e, ready = stack.pop()
        if e in seen:
            continue
        if ready or not e.args:
            seen.add(e)
            yield e
        else:
            stack.append((e, True))
            stack.extend((a, False) for a in e.args)


def grad(expr, variables):
    """Reverse accumulation with a single adjoint per shared expression."""
    root = _raw(expr)
    adj = {root: sp.S.One}
    for node in reversed(list(_postorder([root]))):
        if not node.args or node not in adj:
            continue
        args = node.args
        if node.is_Add:
            weights = (1,) * len(args)
        elif node.is_Mul:
            weights = [sp.Mul(*(args[:j] + args[j + 1 :])) for j in range(len(args))]
        elif node.is_Pow:
            a, b = args
            weights = [b * a ** (b - 1), node * sp.log(a)]
        else:
            weights = [node.fdiff(j + 1) for j in range(len(args))]
        for child, w in zip(args, weights):
            if not child.is_number:
                adj[child] = adj.get(child, 0) + adj[node] * w
    return tuple(ExprN(adj.get(_variable(root, v), 0)) for v in variables)


def jacobian(outputs, variables):
    return TensorN([grad(e, variables) for e in outputs])


def hessian(expr, variables):
    return jacobian(grad(expr, variables), variables)


def poisson_bracket(f, g, q_vars, p_vars):
    return sum(
        (
            diff(f, q) * diff(g, p) - diff(f, p) * diff(g, q)
            for q, p in zip(q_vars, p_vars, strict=True)
        ),
        ExprN(0),
    )


class TensorN:
    def __init__(self, entries):
        data = np.asarray(entries, dtype=object)
        self.data = np.empty(data.shape, object)
        for k in np.ndindex(data.shape):
            self.data[k] = ExprN(data[k])
        self.data.setflags(write=False)

    @property
    def shape(self):
        return self.data.shape

    def __getitem__(self, index):
        return self.data[index]

    def lower(self):
        return lower_to_eml_dagn(tuple(self.data.flat))


def einsum_n(spec, *tensors):
    """Einstein contraction with explicit output indices, including diagonals."""
    inputs, output = spec.replace(" ", "").split("->")
    labels = inputs.split(",")
    arrays = [
        t.data if isinstance(t, TensorN) else np.asarray(t, dtype=object)
        for t in tensors
    ]
    dims = {}
    for lab, a in zip(labels, arrays, strict=True):
        for k, n in zip(lab, a.shape, strict=True):
            if dims.setdefault(k, n) != n:
                raise ValueError("inconsistent index dimension")
    if len(set(output)) != len(output) or set(output) - dims.keys():
        raise ValueError("invalid output indices")
    result = np.full(tuple(dims[k] for k in output), ExprN(0), dtype=object)
    for idx in product(*(range(n) for n in dims.values())):
        pos = dict(zip(dims, idx))
        terms = [ExprN(a[tuple(pos[k] for k in lab)]) for lab, a in zip(labels, arrays)]
        if ExprN(0) in terms:
            continue
        result[tuple(pos[k] for k in output)] += math.prod(terms)
    return TensorN(result) if output else result.item()


def _uleb(n):
    out = bytearray()
    while n >= 128:
        out.append(128 + (n & 127))
        n >>= 7
    out.append(n)
    return bytes(out)


class _Arena:
    """Negative wires encode leaves (-1 is one), nonnegative wires encode gates."""

    def __init__(self):
        self.gates = []
        self.unique = {}

    def gate(self, a, b):
        key = (a, b)
        if key not in self.unique:
            self.unique[key] = len(self.gates)
            self.gates.append(key)
        return self.unique[key]

    def import_tree(self, root):
        # Integer children in a gadget are references to already interned wires.
        memo = {}
        stack = [root]
        while stack:
            node = stack[-1]
            key = id(node)
            if key in memo:
                stack.pop()
            elif isinstance(node, int):
                memo[key] = node
            elif isinstance(node, Leaf):
                memo[key] = -1 - node.id
            elif id(node.left) not in memo:
                stack.append(node.left)
            elif id(node.right) not in memo:
                stack.append(node.right)
            else:
                memo[key] = self.gate(memo[id(node.left)], memo[id(node.right)])
        return memo[id(root)]


def _nat(n):
    if n <= 8:
        return C.nat_tree(n) if n != 1 else Leaf(0)
    out = Leaf(0)
    for bit in bin(n)[3:]:
        out = C.mul_tree(C.two_nine_tree(), out)
        if bit == "1":
            out = C.plus_one_tree(out)
    return out


def _positive_parts(t):
    p = C.add_real_tree(constants.log_template(C.exp_plus_one_tree(t)), Leaf(0))
    return p, C.subtract_tree(p, t)


def _real_scale(t, factor):
    """Scale a real wire by a nonzero rational, including t=0."""
    magnitude = abs(factor)
    if magnitude == 1:
        result = t
    else:
        numerator, denominator = int(magnitude.p), int(magnitude.q)
        p, n = _positive_parts(t)

        def scale_positive(x):
            if numerator != 1:
                x = C.mul_tree(_nat(numerator), x)
            if denominator != 1:
                x = C.div_tree(x, _nat(denominator))
            return x

        result = C.subtract_tree(scale_positive(p), scale_positive(n))
    if factor < 0:
        result = C.add_real_tree(C.subtract_tree(Leaf(0), result), C.neg_one_tree())
    return result


def _real_product(a, b):
    """Zero-safe on real inputs using positive parts, p(x)-n(x)=x.

    p=1+log(1+exp(x)), n=p-x. All four compact products see positive factors.
    As with other compact gadgets, logarithm/strip guards apply and extreme
    inputs can exceed the floating-point range.
    """
    p, n = _positive_parts(a)
    r, s = _positive_parts(b)
    return C.subtract_tree(
        C.add_real_tree(C.mul_tree(p, r), C.mul_tree(n, s)),
        C.add_real_tree(C.mul_tree(p, s), C.mul_tree(n, r)),
    )


def _lower(outputs, real):
    arena = _Arena()
    wires = {}
    names = {}
    build = lambda fn, *xs: arena.import_tree(fn(*xs))
    add = C.add_real_tree if real else C.add_global_tree
    mul = _real_product if real is True else C.mul_tree

    def power(w, n):
        if n == 0:
            return -1
        if n < 0:
            return power(build(C.reciprocal_tree, w), -n)
        if n == 1:
            return w
        half = power(w, n // 2)
        square = build(mul, half, half)
        return build(mul, square, w) if n % 2 else square

    for e in _postorder([_raw(o) for o in outputs]):
        args = [wires[a] for a in e.args]
        if isinstance(e, sp.Symbol):
            slot = _slot(e)
            if names.setdefault(slot, e) != e:
                raise ValueError("conflicting names for one variable index")
            w = -2 - slot
        elif e.is_Rational:
            n, d = int(e.p), int(e.q)
            w = build(_nat, abs(n))
            if n < 0:
                w = build(C.subtract_tree, -1, build(_nat, 1 - n))
            if d != 1:
                w = build(C.div_tree, w, build(_nat, d))
        elif e == sp.I:
            w = build(C.i_compact_tree)
        elif e == sp.pi:
            w = build(C.pi_compact_tree)
        elif e == sp.E:
            w = build(C.e_tree)
        elif e.is_Add or e.is_Mul:
            fn = add if e.is_Add else mul
            if real and e.is_Mul and e.args[0].is_Rational:
                w = reduce(lambda a, b: build(fn, a, b), args[1:])
                w = build(_real_scale, w, e.args[0])
            else:
                w = reduce(lambda a, b: build(fn, a, b), args)
        elif e.is_Pow:
            a, b = e.args
            if b.is_Integer:
                w = power(args[0], int(b))
            elif b == sp.S.Half and not real:
                w = build(C.sqrt_tree, args[0])
            else:
                # Principal log of the base for complex powers.
                w = arena.gate(
                    build(
                        mul,
                        args[1],
                        build(constants.log_template if real else C.ln_tree, args[0]),
                    ),
                    -1,
                )
        elif e.func == Eml:
            w = arena.gate(*args)
        else:
            funcs = {
                sp.exp: constants.exp_tree,
                LogL: constants.log_template,
                sp.log: C.ln_tree,
                sp.cosh: C.cosh_tree,
                sp.sinh: C.sinh_tree,
                sp.cos: lambda a: C.cosh_tree(C.mul_tree(C.i_compact_tree(), a)),
                sp.sin: lambda a: C.div_tree(
                    C.sinh_tree(C.mul_tree(C.i_compact_tree(), a)), C.i_compact_tree()
                ),
                sp.tan: lambda a: C.div_tree(
                    C.tanh_tree(C.mul_tree(C.i_compact_tree(), a)), C.i_compact_tree()
                ),
            }
            if e.func not in funcs:
                raise ValueError(f"unsupported scalar operation {e.func}")
            w = build(funcs[e.func], *args)
        wires[e] = w
    return CompiledDagN.from_arena(
        arena, [wires[_raw(o)] for o in outputs], names, real_domain=real
    )


def lower_to_eml_dagn(outputs, *, real=False):
    """Lower on the certified compact gadgets' admissible domain.

    Real mode uses positive-part multiplication to include zero-valued states.
    Fractional powers in this mode require positive real bases. Both backends
    report undefined gates and numerically unresolved logarithm cuts.
    """
    return _lower(tuple(outputs), real)


@dataclass(frozen=True)
class CompiledDagN:
    """Pure circuit with zero-based ordered roots and shared internal gate IDs.

    serialized_outputs costs space proportional to the *unfolded* prefix bytes.
    to_tree_n(), select() and eval_compiled() retain structural sharing.
    """

    gates: tuple
    roots: tuple
    names: dict
    real_domain: bool = False

    @classmethod
    def from_arena(cls, arena, roots, names, real_domain=False):
        # Lowering power exponents and rational literals may leave dead wires.
        live = set(roots)
        for j in range(len(arena.gates) - 1, -1, -1):
            if j in live:
                live.update(arena.gates[j])
        remap = {j: j for j in live if j < 0}
        gates = []
        for j, (a, b) in enumerate(arena.gates):
            if j in live:
                remap[j] = len(gates)
                gates.append((remap[a], remap[b]))
        return cls(
            tuple(gates),
            tuple(remap[j] for j in roots),
            {s: v for s, v in names.items() if -2 - s in live},
            real_domain,
        )

    @property
    def dag_size(self):
        return len(self.gates)

    @cached_property
    def tree_internals(self):
        sizes = []
        for a, b in self.gates:
            sizes.append(1 + (sizes[a] if a >= 0 else 0) + (sizes[b] if b >= 0 else 0))
        return sum(sizes[j] for j in self.roots if j >= 0)

    @cached_property
    def serialized_outputs(self):
        def serialize(root):
            out = bytearray()
            stack = [root]
            while stack:
                w = stack.pop()
                if w >= 0:
                    out.append(255)
                    a, b = self.gates[w]
                    stack.extend((b, a))
                elif w >= -4:
                    out.append(-1 - w)
                else:
                    out.extend(b"\xfe" + _uleb(-2 - w))
            return bytes(out)

        return tuple(serialize(r) for r in self.roots)

    def to_tree_n(self):
        from eml import tree_n

        wires = {-1: tree_n.ONE_N, **{-2 - s: tree_n.VarN(s) for s in self.names}}
        for j, (a, b) in enumerate(self.gates):
            wires[j] = tree_n.EmlN(wires[a], wires[b])
        return tuple(wires[r] for r in self.roots)

    def select(self, indices):
        return self.from_arena(
            self, [self.roots[j] for j in indices], self.names, self.real_domain
        )

    def _inputs(self, env):
        if isinstance(env, Mapping):
            result = {}
            for slot, s in self.names.items():
                keys = (
                    slot,
                    ExprN(s),
                    s,
                    str(s),
                    str(s).partition("__")[2],
                    f"v_{slot}",
                )
                for k in keys:
                    if k in env:
                        result[slot] = np.asarray(env[k], complex)
                        break
                else:
                    raise KeyError(f"missing {s}")
            return result
        a = np.asarray(env, complex)
        if not a.ndim or (self.names and a.shape[-1] <= max(self.names)):
            raise ValueError("expected (..., number_of_variables) input")
        return {k: a[..., k] for k in self.names}

    @cached_property
    def _layout(self):
        # Dense, topological registers for a fast scalar interpreter and batched NumPy.
        indices = tuple(sorted(self.names))
        refs = {-1: 0, **{-2 - s: j + 1 for j, s in enumerate(indices)}}
        pairs = []
        for j, (a, b) in enumerate(self.gates):
            refs[j] = len(indices) + 1 + j
            pairs.append((refs[a], refs[b]))
        return indices, pairs, tuple(refs[r] for r in self.roots)

    def eval_compiled(self, env):
        values = self._inputs(env)
        indices, pairs, roots = self._layout
        for v in values.values():
            if not np.isfinite(v).all():
                raise ValueError("nonfinite input")
            if self.real_domain and np.any(v.imag):
                raise ValueError("real-valued inputs required")
        if not isinstance(env, Mapping) and not indices and np.asarray(env).ndim > 1:
            return np.broadcast_to(
                self._scalar([]), (*np.asarray(env).shape[:-1], len(roots))
            ).copy()
        if all(v.ndim == 0 for v in values.values()):
            scalars = [complex(values[s]) for s in indices]
            return np.asarray(self._scalar(scalars))
        arrays = np.broadcast_arrays(*(values[s] for s in indices))
        shape = arrays[0].shape
        wires = [np.ones(shape, complex), *arrays]
        tags = [exact_eval.leaf_k(a) for a in wires]
        with np.errstate(all="ignore"):
            for a, b in pairs:
                v, k, amb, _ = exact_eval.eml_exact(
                    wires[a], tags[a], wires[b], tags[b]
                )
                if np.any(amb):
                    raise exact_eval.Ambiguous("undetermined logarithm cut")
                if not np.all(np.isfinite(v)):
                    raise ValueError("undefined or overflowing EML gate")
                wires.append(v)
                tags.append(k)
        return np.stack([wires[r] for r in roots], axis=-1)

    def _scalar(self, inputs):
        """Scalar specialization of Gate 0, retaining the exact imaginary-pi tag."""
        _, pairs, roots = self._layout
        vals = [1.0, *inputs]
        tags = [0, *[0 if v.imag == 0 else 99 for v in inputs]]
        for a, b in pairs:
            x, y = vals[a], vals[b]
            ka, kb = tags[a], tags[b]
            if ka != 99 and kb == 0:
                e = math.exp(x.real)
                if ka % 2:
                    e = -e
                v = e - math.log(abs(y.real))
                k = -1 if y.real < 0 else 0
                if k:
                    v = complex(v, -math.pi)
            else:
                e = (
                    cmath.exp(x)
                    if ka == 99
                    else (-1 if ka % 2 else 1) * math.exp(x.real)
                )
                if (
                    kb == 99
                    and y.real < 0
                    and abs(y.imag) <= exact_eval.CUT_TOL * abs(y)
                ):
                    raise exact_eval.Ambiguous("undetermined logarithm cut")
                g = (
                    cmath.log(y)
                    if kb != 0
                    else complex(math.log(abs(y.real)), math.pi if y.real < 0 else 0)
                )
                v = e - g
                k = 99 if ka == 99 or kb != 0 else (-1 if y.real < 0 else 0)
            if not cmath.isfinite(v):
                raise ValueError("nonfinite EML gate")
            vals.append(v)
            tags.append(k)
        return tuple(vals[r] for r in roots)


class Metric4D:
    """Levi-Civita geometry in any dimension. Coordinates fix index order."""

    def __init__(self, metric, coordinates):
        self.coordinates = tuple(coordinates)
        self.n = len(coordinates)
        self.metric = TensorN(metric)
        g = sp.Matrix([[_raw(v) for v in row] for row in self.metric.data])
        if g.shape != (self.n, self.n) or g != g.T:
            raise ValueError("expected a symmetric metric")
        self.inverse = TensorN(g.inv().tolist())

    @cached_property
    def christoffel(self):
        n = self.n
        g = self.metric

        def component(l, m, v):
            return (
                sum(
                    (
                        self.inverse[l, s]
                        * (
                            diff(g[v, s], self.coordinates[m])
                            + diff(g[m, s], self.coordinates[v])
                            - diff(g[m, v], self.coordinates[s])
                        )
                        for s in range(n)
                    ),
                    ExprN(0),
                )
                / 2
            ).simplify()

        return TensorN(
            [
                [[component(l, m, v) for v in range(n)] for m in range(n)]
                for l in range(n)
            ]
        )

    def geodesic_acceleration(self, velocities):
        contraction = einsum_n("ijk,j,k->i", self.christoffel, velocities, velocities)
        return tuple(-a for a in contraction.data)

    @cached_property
    def riemann(self):
        n = self.n
        G = self.christoffel
        R = np.full((n,) * 4, ExprN(0), object)
        for i, j, k, l in np.ndindex(R.shape):
            if k >= l:
                continue
            v = diff(G[i, l, j], self.coordinates[k]) - diff(
                G[i, k, j], self.coordinates[l]
            )
            for s in range(n):
                v += G[i, k, s] * G[s, l, j] - G[i, l, s] * G[s, k, j]
            R[i, j, k, l] = v.simplify()
            R[i, j, l, k] = -R[i, j, k, l]
        return TensorN(R)

    @cached_property
    def ricci(self):
        result = einsum_n("ijil->jl", self.riemann)
        return TensorN([[v.simplify() for v in row] for row in result.data])

    @cached_property
    def kretschmann(self):
        down = einsum_n("ai,ijkl->ajkl", self.metric, self.riemann)
        up = self.riemann
        for spec in ("bj,ijkl->ibkl", "ck,ibkl->ibcl", "dl,ibcl->ibcd"):
            up = einsum_n(spec, self.inverse, up)
        return einsum_n("abcd,abcd->", down, up).simplify()


class GrassmannExpr:
    """Sparse exterior algebra in canonical increasing generator order."""

    def __init__(self, m, coeffs):
        if m < 0 or any(k < 0 or k >= 1 << m for k in coeffs):
            raise ValueError("invalid blade")
        self.m = m
        self.coeffs = {k: ExprN(v) for k, v in coeffs.items() if _raw(v) != 0}

    @classmethod
    def theta(cls, m, j):
        return cls(m, {1 << j: 1})

    def exp(self):
        return exp_grassmann(self)

    def log(self):
        return log_grassmann(self)

    def _lift(self, v):
        if isinstance(v, GrassmannExpr):
            if v.m != self.m:
                raise ValueError("different Grassmann algebras")
            return v
        return GrassmannExpr(self.m, {0: v})

    def __getitem__(self, mask):
        return self.coeffs.get(mask, ExprN(0))

    def __add__(self, v):
        v = self._lift(v)
        return GrassmannExpr(
            self.m, {k: self[k] + v[k] for k in self.coeffs.keys() | v.coeffs.keys()}
        )

    __radd__ = __add__

    def __neg__(self):
        return GrassmannExpr(self.m, {k: -v for k, v in self.coeffs.items()})

    def __sub__(self, v):
        return self + -self._lift(v)

    def __rsub__(self, v):
        return -self + v

    def __mul__(self, v):
        out = {}
        other = self._lift(v)
        for a, x in self.coeffs.items():
            for b, y in other.coeffs.items():
                if a & b:
                    continue
                swaps = sum(
                    (a >> (j + 1)).bit_count()
                    for j in range(b.bit_length())
                    if b & (1 << j)
                )
                mask = a | b
                out[mask] = out.get(mask, ExprN(0)) + (-1) ** swaps * x * y
        return GrassmannExpr(self.m, out)

    __rmul__ = __mul__

    def eml(self, v):
        return exp_grassmann(self) - log_grassmann(self._lift(v))


def exp_grassmann(x):
    body = x[0]
    soul = x - body
    term = result = x._lift(1)
    for n in range(1, x.m + 1):
        term = term * soul * Fraction(1, n)
        if not term.coeffs:
            break
        result = result + term
    return result * body.exp()


def log_grassmann(x):
    """Principal log on the body and its finite Taylor jet off zero."""
    body = x[0]
    if body.expr == 0:
        raise ValueError("log requires invertible body")
    soul = (x - body) * body.inv()
    result = x._lift(ExprN(sp.log(body.expr)))
    power = x._lift(1)
    for n in range(1, x.m + 1):
        power = power * soul
        if not power.coeffs:
            break
        result += power * Fraction((-1) ** (n - 1), n)
    return result


def berezin_integrate(expr, variables):
    """Left derivatives, with differentials listed in written (outer-first) order."""
    for j in reversed(tuple(variables)):
        if not 0 <= j < expr.m:
            raise IndexError(j)
        bit = 1 << j
        expr = GrassmannExpr(
            expr.m,
            {
                m ^ bit: (-1) ** ((m & (bit - 1)).bit_count()) * v
                for m, v in expr.coeffs.items()
                if m & bit
            },
        )
    return expr


@dataclass
class CompiledDynamicalSystem:
    state_vars: tuple
    groups: dict
    compiled: CompiledDagN
    ports: dict
    method: str

    def values(self, group, env):
        return self.block(group).eval_compiled(env)

    @cached_property
    def _blocks(self):
        return {}

    def block(self, group):
        if group not in self._blocks:
            self._blocks[group] = self.compiled.select(self.ports[group])
        return self._blocks[group]

    def step(self, env):
        return self.values("step", env)


def _system(state, groups, method, real=True):
    outputs = []
    ports = {}
    for group, terms in groups.items():
        ports[group] = tuple(range(len(outputs), len(outputs) + len(terms)))
        outputs.extend(terms)
    return CompiledDynamicalSystem(
        tuple(state), groups, lower_to_eml_dagn(outputs, real=real), ports, method
    )


def _midpoint(rates, state, dt):
    mid = {q: q + dt * f / 2 for q, f in zip(state, rates, strict=True)}
    return tuple(q + dt * f.subs(mid) for q, f in zip(state, rates))


def compile_ode_flow(
    rates,
    state_vars,
    dt_var_or_val,
    *,
    method="rk2_midpoint",
    observables=None,
    real=True,
):
    if method != "rk2_midpoint":
        raise ValueError("ODE flow supports rk2_midpoint")
    state = tuple(state_vars)
    rates = tuple(map(ExprN, rates))
    J = jacobian(rates, state)
    mat = sp.Matrix([[_raw(x) for x in row] for row in J.data])
    groups = dict(
        rates=rates,
        step=_midpoint(rates, state, ExprN(dt_var_or_val)),
        jacobian=tuple(J.data.flat),
        trace=(ExprN(mat.trace()),),
        determinant=(ExprN(mat.det()),),
    )
    groups.update(observables or {})
    return _system(state, groups, method, real)


def compile_hamiltonian(H, q_vars, p_vars, dt_var_or_val, *, method="stormer_verlet"):
    q, p = tuple(q_vars), tuple(p_vars)
    if len(q) != len(p) or len(set(q + p)) != len(q + p):
        raise ValueError("expected disjoint conjugate pairs")
    H, dt = ExprN(H), ExprN(dt_var_or_val)
    dq, dp = grad(H, p), tuple(-v for v in grad(H, q))
    if method == "stormer_verlet":
        if any(f.expr.has(*(v.expr for v in q)) for f in dq):
            raise ValueError("explicit Störmer-Verlet requires a separable Hamiltonian")
        half = tuple(v + dt * f / 2 for v, f in zip(p, dp))
        next_q = tuple(v + dt * f.subs(dict(zip(p, half))) for v, f in zip(q, dq))
        step = next_q + tuple(
            v + dt * f.subs(dict(zip(q, next_q))) / 2 for v, f in zip(half, dp)
        )
    elif method == "rk2_midpoint":
        step = _midpoint(dq + dp, q + p, dt)
    else:
        raise ValueError("unknown Hamiltonian integrator")
    return _system(q + p, dict(hamiltonian=(H,), rates=dq + dp, step=step), method)


def compile_lagrangian(L, q_vars, dq_vars, acceleration_vars=None, *, time_var=None):
    q, v = tuple(q_vars), tuple(dq_vars)
    if len(q) != len(v) or len(set(q + v)) != len(q + v):
        raise ValueError("expected distinct coordinate/velocity pairs")
    L = ExprN(L)
    if acceleration_vars is None:
        symbols = L.expr.free_symbols | {a.expr for a in q + v}
        if time_var is not None:
            symbols.add(time_var.expr)
        first = max(map(_slot, symbols), default=-1) + 1
        acceleration_vars = tuple(var(first + j, f"ddq{j}") for j in range(len(q)))
    acc = tuple(acceleration_vars)
    if len(acc) != len(q):
        raise ValueError("acceleration count mismatch")
    momenta, forces = grad(L, v), grad(L, q)
    residuals = []
    for p, f in zip(momenta, forces):
        total = sum((diff(p, k) * w for k, w in zip(q + v, v + acc)), ExprN(0))
        if time_var is not None:
            total += diff(p, time_var)
        residuals.append((total - f).simplify())
    energy = (sum((p * w for p, w in zip(momenta, v)), ExprN(0)) - L).simplify()
    return _system(
        q + v,
        dict(
            lagrangian=(L,),
            momenta=momenta,
            forces=forces,
            residuals=tuple(residuals),
            energy=(energy,),
            energy_rate=(-diff(L, time_var) if time_var is not None else ExprN(0),),
        ),
        "euler_lagrange",
    )


def analyze_emergence_bifurcation(
    system, env, *, diffusion=None, equilibria=(), tol=1e-7
):
    """Local two-species stability and continuum diffusion dispersion relation.

    A Hopf candidate requires a crossing and nonlinear information for a cycle
    certificate. Multiple attracting equilibria require separate witnesses.
    """
    if len(system.state_vars) != 2:
        raise ValueError("expected a two-state flow")

    def at(point):
        rates = system.values("rates", point)
        array = system.values("jacobian", point)
        if max(np.max(np.abs(rates.imag)), np.max(np.abs(array.imag))) > tol:
            raise ValueError("emergence analysis requires real values")
        if np.max(np.abs(rates)) > tol:
            raise ValueError("probe must be an equilibrium")
        return array.real.reshape(2, 2)

    j = at(env)
    trace, det = float(j.trace()), float(np.linalg.det(j))
    stable = trace < -tol and det > tol
    band = None
    if diffusion is not None:
        du, dv = diffusion
        if min(du, dv) <= 0:
            raise ValueError("diffusivities must be positive")
        weighted = dv * j[0, 0] + du * j[1, 1]
        discriminant = weighted**2 - 4 * du * dv * det
        if stable and weighted > 0 and discriminant > 0:
            band = tuple(
                (weighted + s * math.sqrt(discriminant)) / (2 * du * dv)
                for s in (-1, 1)
            )
    steady = []
    for point in [env, *equilibria]:
        mat = at(point)
        if mat.trace() < -tol and np.linalg.det(mat) > tol:
            if isinstance(point, Mapping):

                def coordinate(v):
                    slot = _slot(v.expr)
                    for key in (
                        v,
                        slot,
                        v.expr,
                        str(v),
                        str(v).partition("__")[2],
                        f"v_{slot}",
                    ):
                        if key in point:
                            return point[key]
                    raise KeyError(f"missing equilibrium coordinate {v}")

                state = np.asarray([coordinate(v) for v in system.state_vars], float)
            else:
                state = np.asarray(point, float)[
                    [_slot(v.expr) for v in system.state_vars]
                ]
            if not any(np.allclose(state, old, atol=tol, rtol=0) for old in steady):
                steady.append(state)

    return dict(
        trace=trace,
        determinant=det,
        stable=stable,
        unstable=bool(np.max(np.linalg.eigvals(j).real) > tol),
        hopf_candidate=abs(trace) <= tol and det > tol,
        oscillatory_instability=trace > tol and trace**2 < 4 * det,
        bistable=len(steady) >= 2,
        turing_instability=band is not None,
        unstable_k_squared=band,
    )


@dataclass(frozen=True)
class ScienceModel:
    name: str
    domain: str
    variables: tuple
    system: CompiledDynamicalSystem
    metric: Metric4D | None = None

    @property
    def compiled(self):
        return self.system.compiled


def _variables(names):
    return tuple(var(j, s) for j, s in enumerate(names.split()))


@cache
def science_catalog():
    """Dimensionless models. GR uses proper time, c=G=1 and an equatorial initial plane."""
    models = {}

    def add(name, domain, variables, system, metric=None):
        models[name] = ScienceModel(name, domain, variables, system, metric)

    def scalar(value):
        return _system((), {"value": (value,)}, "observable")

    v = _variables("t r theta phi ut ur utheta uphi rs dt")
    t, r, theta, phi, ut, ur, uth, uph, rs, dt = v
    lapse = 1 - rs / r
    metric = Metric4D(
        np.diag([-lapse, 1 / lapse, r**2, r**2 * theta.sin() ** 2]), v[:4]
    )
    plane = {theta: pi() / 2, uth: ExprN(0)}
    accel = tuple(a.subs(plane) for a in metric.geodesic_acceleration(v[4:8]))
    rates = (ut, ur, ExprN(0), uph) + accel
    # Coordinates theta and utheta are carried through on the invariant plane.
    groups = dict(
        rates=rates,
        step=_midpoint(rates, v[:8], dt),
        killing_energy=(lapse * ut,),
        angular_momentum=(r**2 * uph,),
        christoffel=tuple(
            metric.christoffel[idx].subs(plane).simplify()
            for idx in np.ndindex((4, 4, 4))
        ),
    )
    add(
        "gr_schwarzschild_geodesic_4d",
        "physics",
        v,
        _system(v[:8], groups, "rk2_midpoint", real=True),
        metric,
    )

    v = _variables("x y px py dt")
    x, y, px, py, dt = v
    H = (px**2 + py**2) / 2 - 1 / (x**2 + y**2).sqrt()
    add("phys_kepler_2d", "physics", v, compile_hamiltonian(H, v[:2], v[2:4], dt))
    v = _variables("phi p mu lam dt")
    x, p, mu, lam, dt = v
    add(
        "phys_higgs_mexican_hat",
        "physics",
        v,
        compile_hamiltonian(p**2 / 2 - mu**2 * x**2 + lam * x**4, [x], [p], dt),
    )
    v = _variables("Ex Ey Ez Bx By Bz")
    ex, ey, ez, bx, by, bz = v
    F = TensorN(
        [[0, ex, ey, ez], [-ex, 0, -bz, by], [-ey, bz, 0, -bx], [-ez, -by, bx, 0]]
    )
    eta = TensorN(np.diag([-1, 1, 1, 1]))
    raised = einsum_n("ia,jb,ab->ij", eta, eta, F)
    add("phys_maxwell_f2", "physics", v, scalar(-einsum_n("ij,ij->", F, raised) / 4))

    v = _variables("r p m De a re dt")
    r, p, m, D, a, re, dt = v
    H = p**2 / (2 * m) + D * (1 - (-a * (r - re)).exp()) ** 2
    add("chem_morse_bond", "chemistry", v, compile_hamiltonian(H, [r], [p], dt))
    v = _variables("T dG")
    T, dG = v
    add("chem_eyring_arrhenius", "chemistry", v, scalar(T * (-dG / T).exp()))
    v = _variables("u v A B dt")
    u, w, A, B, dt = v
    reaction = u**2 * w
    add(
        "chem_brusselator_clock",
        "chemistry",
        v,
        compile_ode_flow([A - (B + 1) * u + reaction, B * u - reaction], v[:2], dt),
    )

    v = _variables("v w I eps a b dt")
    u, w, I, eps, a, b, dt = v
    add(
        "bio_fitzhugh_nagumo_neuron",
        "biology",
        v,
        compile_ode_flow([u - u**3 / 3 - w + I, eps * (u + a - b * w)], v[:2], dt),
    )
    v = _variables("S K n")
    s, k, n = v
    add(
        "bio_hill_allosteric_switch",
        "biology",
        v,
        scalar(1 / (1 + (-n * (s.log_l() - k.log_l())).exp())),
    )
    v = _variables("u v alpha beta delta gamma dt")
    u, w, a, b, d, g, dt = v
    H = d * u - g * u.log_l() + b * w - a * w.log_l()
    add(
        "bio_lotka_volterra",
        "biology",
        v,
        compile_ode_flow(
            [a * u - b * u * w, d * u * w - g * w],
            v[:2],
            dt,
            observables={"hamiltonian": (H,)},
        ),
    )
    return models


def mine_science_commonalities(*, native=False):
    """Pool exact EML gates; report motif instances by structural matching with holes."""
    models = science_catalog()
    arena = _Arena()
    sets = {}
    for name, model in models.items():
        mapping = {}
        for j, (a, b) in enumerate(model.compiled.gates):
            mapping[j] = arena.gate(mapping.get(a, a), mapping.get(b, b))
        sets[name] = set(mapping.values())

    def match(pattern, wire, bindings):
        if pattern == -1:
            return wire == -1
        if isinstance(pattern, int):
            return bindings.setdefault(pattern, wire) == wire
        if isinstance(pattern, Leaf):
            return wire == -1
        if wire < 0:
            return False
        a, b = arena.gates[wire]
        return match(pattern.left, a, bindings) and match(pattern.right, b, bindings)

    def top(e):
        return lower_to_eml_dagn([e], real=True)

    def pattern(c):
        nodes = []
        for a, b in c.gates:
            nodes.append(EML(nodes[a] if a >= 0 else a, nodes[b] if b >= 0 else b))
        return nodes[c.roots[0]]

    u, w = var(0), var(1)
    templates = {
        "sigmoid / Fermi-Dirac occupation": pattern(top(1 / (1 + u.exp()))),
        "Boltzmann / Hawking thermal factor": pattern(top((-w / u).exp())),
        "generated logarithm": constants.log_template(-2),
        "nonlinear square feedback": _real_product(-2, -2),
    }
    motifs = {}
    for label, t in templates.items():
        matches = {j for j in range(len(arena.gates)) if match(t, j, {})}
        motifs[label] = {
            name: tuple(sorted(gates & matches))
            for name, gates in sets.items()
            if gates & matches
        }
    separate = sum(map(len, sets.values()))
    # Cross-check the logistic kernel against two independently parameterized
    # statistical/ML reference programs. The two-class softmax depends on a
    # logit difference, and Fermi occupation on an energy difference over T.
    references = {}
    for label, expr, motif in [
        (
            "Fermi-Dirac",
            1 / (1 + ((u - w) / var(2)).exp()),
            "sigmoid / Fermi-Dirac occupation",
        ),
        (
            "two-class softmax",
            1 / (1 + (w - u).exp()),
            "sigmoid / Fermi-Dirac occupation",
        ),
        (
            "thermal Boltzmann weight",
            (-w / u).exp(),
            "Boltzmann / Hawking thermal factor",
        ),
    ]:
        ref = top(expr)
        refs = {}
        for j, (a, b) in enumerate(ref.gates):
            refs[j] = arena.gate(refs.get(a, a), refs.get(b, b))
        if match(templates[motif], refs[ref.roots[0]], {}):
            references[label] = motif
    clock = models["chem_brusselator_clock"].system
    emergence = {
        "chemical_clock": analyze_emergence_bifurcation(clock, [1, 2.5, 1, 2.5, 0.01]),
        "diffusion_driven": analyze_emergence_bifurcation(
            clock, [1, 1.7, 1, 1.7, 0.01], diffusion=(1, 16)
        ),
    }
    joint = len(set.union(*sets.values()))
    report = dict(
        separate_dag_size=separate,
        joint_dag_size=joint,
        compression_ratio=separate / joint,
        motifs=motifs,
        emergence=emergence,
        reference_kernels=references,
        per_domain={
            dom: len(
                set.union(*(sets[n] for n, m in models.items() if m.domain == dom))
            )
            for dom in ("physics", "chemistry", "biology")
        },
        pairwise_shared={(n, m): len(sets[n] & sets[m]) for n in sets for m in sets},
    )

    if native:
        from eml.tree_n import analyze_commonalities_n

        # Native input is prefix-serialized. Send each unique gate as a compact
        # depth-one witness on synthetic register variables, preserving exact
        # gate-set intersections without expanding the catalog trees.
        from eml.tree_n import EmlN, VarN

        def witness(j):
            a, b = arena.gates[j]

            def encode(w):
                return VarN(2 * w if w >= 0 else -2 * w - 1)

            return EmlN(encode(a), encode(b))

        report["native_gate_sets"] = analyze_commonalities_n(
            [[witness(j) for j in sorted(wires)] for wires in sets.values()], top_k=0
        )
    return report
