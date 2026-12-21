"""Numerical inverse search over scalar port graphs with a SplitMix64 join."""
from dataclasses import dataclass
import operator
from pathlib import Path
import sys
from time import perf_counter

import mpmath as mp
import numpy as np

from eml.anti_circle import check_rule4_impossibility
from eml.godel import CanonicalDag
from eml.mined_kernels import Kernel
from eml.math_ir import PortGraphIR, ScalarExpr as S
from eml.tree import NUM_LEAVES, Node

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eml-core-rs"))
import eml_core_rs as native


def _log_l(a):
    v = np.log(a)
    return np.where((a.imag == 0) & (a.real < 0), v.real - 1j * np.pi, v)


def _lse(a, b):
    shift = np.maximum(a.real, b.real)
    return shift + _log_l(np.exp(a - shift) + np.exp(b - shift))


UNARY = {
    "neg": np.negative, "inv": np.reciprocal, "exp": np.exp, "log_l": _log_l,
    "sqr": np.square, "sqrt": np.sqrt, "cosh": np.cosh, "sinh": np.sinh,
    "cos": np.cos, "sin": np.sin,
}
BINARY = {
    "add": (np.add, operator.add), "sub": (np.subtract, operator.sub),
    "mul": (np.multiply, operator.mul), "div": (np.divide, operator.truediv),
    "eml": (lambda a, b: np.exp(a) - np.log(b), S.eml),
    "lse": (_lse, lambda a, b: a.lse(b, 1)),
}


@dataclass
class DecodeResult:
    solved: bool = False
    impossible: bool = False
    reason: str = ""
    ir: PortGraphIR | None = None
    dag: Node | None = None
    dag_godel_id: int | None = None
    ir_box_count: int = 0
    eml_dag_size: int = 0
    eml_tree_internals: int = 0
    dagn_godel_bits: int = 0
    candidates_checked: int = 0
    max_rel_err: float | None = None
    search_cost: int | None = None
    kernel: Kernel | None = None


def _points(coords):
    columns = [np.asarray(v, dtype=complex) for v in coords]
    if (not columns or columns[0].ndim != 1 or not columns[0].size or
        any(c.shape != columns[0].shape or not np.all(np.isfinite(c)) for c in columns)):
        raise ValueError("expected equal-length finite coordinate vectors")
    return columns


def _error(values, target):
    values = np.asarray(values, dtype=complex)
    if not np.all(np.isfinite(values)):
        return np.inf
    return float(np.max(abs(values - target) / np.maximum(abs(target), 1e-300)))


def _wrappers(t):
    # Each entry is the inverse image, the forward constructor and its box cost.
    yield t, lambda u: u, 0
    yield -t, S.neg, 1
    yield 1/t, S.inv, 1
    yield t*t, S.sqrt, 1
    yield np.sqrt(t), S.sqr, 1
    yield -np.sqrt(t), S.sqr, 1
    yield np.log(t), S.exp, 1
    yield np.exp(t), S.log_l, 1
    for delta in (-1, 1):
        shift = (lambda u: (u-1).inv()) if delta == -1 else (lambda u: (u+1).inv())
        inner = 1/t - delta
        yield inner, shift, 2
        yield np.log(inner), lambda u, s=shift: s(u.exp()), 3
    yield (1+t)/(1-t), lambda u: (u-1)/(u+1), 3


def _required(a, t):
    return (t-a, a-t, t+a, t/a, a/t, t*a,
            np.log(np.exp(t)-np.exp(a)), np.exp(np.exp(a)-t))


JOINS = (operator.add, operator.sub, lambda a,b: b-a, operator.mul,
         operator.truediv, lambda a,b: b/a, BINARY["lse"][1], S.eml)


class Layer2GpuMitmDecoder:
    def __init__(self, px, py, pz=None, *, use_z=None, bank_max_cost=2, backend="vulkan",
                 kernels=()):
        self.kernels = tuple(kernels)
        self.use_z = pz is not None if use_z is None else use_z
        self.coords = _points((px, py, pz) if self.use_z else (px, py))
        if not isinstance(bank_max_cost, int) or bank_max_cost < 0:
            raise ValueError("bank_max_cost must be a nonnegative integer")
        self.bank_max_cost = bank_max_cost
        self.backend = backend
        self.gpu_backend_used = None
        self.bank_build_ms = None

    def _keys(self, rows):
        return native.gpu_value_keys(rows, bits=34, tiny=1e-10, backend=self.backend)

    @np.errstate(all="ignore")
    def build_bank(self):
        if self.bank_build_ms is not None:
            return
        start = perf_counter()
        info = native.gpu_info()
        self.gpu_backend_used = info["active_backend"] if self.backend == "auto" else self.backend
        self.device_name = info["device_name"]
        self.index, self.exprs, self.costs = {}, [], []
        rows = []

        def insert(matrix, make, cost):
            valid = np.flatnonzero(np.isfinite(matrix).all(axis=1))
            for j, key in zip(valid, self._keys(matrix[valid])):
                bucket = self.index.setdefault(int(key), [])
                if any(np.allclose(rows[i], matrix[j], rtol=1e-10, atol=1e-20)
                       for i in bucket):
                    continue
                bucket.append(len(rows))
                rows.append(matrix[j].copy())
                self.exprs.append(make(j))
                self.costs.append(cost)

        numbers = [1, 2, 4] + ([8] if self.use_z else [])
        atoms = [S.const_int(v) for v in numbers] + [S.e(), S.i(), S.pi()]
        constants = numbers + [np.e, 1j, np.pi]
        atoms += [S.var(k) for k in "xyz"[:len(self.coords)]]
        insert(np.array([np.full_like(self.coords[0], v) for v in constants] + self.coords),
               atoms.__getitem__, 0)
        levels = [(0, len(rows))]
        # The last unary fringe is a right-hand lookup index only.
        for cost in range(1, self.bank_max_cost + 2):
            matrix = np.array(rows)
            start_idx = len(rows)
            lo, hi = levels[-1]
            for name, op in UNARY.items():
                insert(op(matrix[lo:hi]), lambda j: getattr(self.exprs[lo+j], name)(), cost)
            if cost <= self.bank_max_cost:
                for k in range(cost):
                    l0, l1 = levels[k]
                    r0, r1 = levels[cost-1-k]
                    for name, (op, construct) in BINARY.items():
                        if name in ("add", "mul", "lse") and k > cost-1-k:
                            continue
                        # Bound temporary storage even for asymmetric cost splits.
                        width = r1-r0
                        if width == 0:
                            continue
                        for first in range(l0, l1, max(1, 32768//width)):
                            stop = min(l1, first + max(1, 32768//width))
                            left, right = np.indices((stop-first, width)).reshape(2, -1)
                            left += first
                            right += r0
                            if l0 == r0 and name in ("add", "mul", "lse"):
                                keep = left <= right
                                left, right = left[keep], right[keep]
                            insert(op(matrix[left], matrix[right]),
                                   lambda j: construct(self.exprs[left[j]], self.exprs[right[j]]),
                                   cost)
            levels.append((start_idx, len(rows)))
        self.bank_size = levels[self.bank_max_cost][1]
        self.matrix = np.array(rows[:self.bank_size])
        # Add a lookup-only fringe after normal enumeration. Each reusable
        # expression costs one macro call and never grows the Cartesian bank.
        self.kernel_rows = {}
        self._kernel_values = {}
        if self.kernels:
            envs = [dict(zip("xyz", p)) for p in zip(*self.coords)]
            for kernel in self.kernels:
                if not self.use_z and 3 in bytes.fromhex(kernel.tree_hex):
                    continue
                expr = kernel.expression()
                try:
                    values = np.array([expr.evaluate(env) for env in envs], dtype=complex)
                except (ArithmeticError, ValueError):
                    continue
                if not np.isfinite(values).all():
                    continue
                start_idx = len(rows)
                insert(values[None, :], lambda _: expr, 1)
                if len(rows) > start_idx:
                    self.kernel_rows[start_idx] = kernel
                    self._kernel_values[kernel] = rows[start_idx]
        self.bank_build_ms = 1000 * (perf_counter()-start)

    @np.errstate(all="ignore")
    def decode(self, target_vals, heldout_vals, hx, hy, hz=None, *, descriptor=None):
        if descriptor is not None:
            verdict = check_rule4_impossibility(getattr(descriptor, "__name__", descriptor))
            if verdict.status in ("IMPOSSIBLE_INFINITE_SIZE", "CONDITIONAL_INFINITE_SIZE"):
                return DecodeResult(impossible=True, reason=f"{verdict.status}: {verdict.reason}")
            if callable(descriptor) and verdict.status == "UNKNOWN":
                verdict = check_rule4_impossibility(descriptor)
                if verdict.lower_bound == np.inf:
                    return DecodeResult(impossible=True, reason=verdict.reason)
        held = _points((hx, hy, hz) if self.use_z else (hx, hy))
        target, expected = (np.asarray(v, dtype=complex) for v in (target_vals, heldout_vals))
        if (target.shape != self.coords[0].shape or expected.shape != held[0].shape
                or not np.isfinite(target).all() or not np.isfinite(expected).all()):
            raise ValueError("target vectors must be finite and match probe lengths")
        self.build_bank()
        checked = 0
        seen = set()
        train_env, hold_env = ([dict(zip("xyz", p)) for p in zip(*coords)]
                               for coords in (self.coords, held))
        wrappers = [w for w in _wrappers(target) if np.isfinite(w[0]).all()]
        direct = self._keys(np.stack([w[0] for w in wrappers]))
        # Also exclude disguised copies such as multiplying a mined answer by one.
        copies = {k for k, v in self._kernel_values.items() if _error(v, target) <= 1e-9}
        hits = {}
        for (_, wrap, depth), key in zip(wrappers, direct):
            for i in self.index.get(key, ()):
                kernel = self.kernel_rows.get(i)
                if kernel is not None and depth == 0:
                    continue
                hits.setdefault(depth+self.costs[i], []).append((wrap(self.exprs[i]), kernel))

        # Schedule each inverse join once at its lower cost bound. Queue its
        # collisions by actual grammar cost so a deeper wrapper cannot win early.
        for cost in range(2*self.bank_max_cost + 6):
            for (inner, wrap, depth) in wrappers:
                left_cost = cost-depth-1
                if not 0 <= left_cost <= self.bank_max_cost:
                    continue
                lo, hi = np.searchsorted(self.costs[:self.bank_size], [left_cost, left_cost+1])
                if lo == hi:
                    continue
                a = self.matrix[lo:hi]
                required = np.concatenate(_required(a, inner))
                valid = np.flatnonzero(np.isfinite(required).all(axis=1))
                for row, key in zip(valid, self._keys(required[valid])):
                    bucket = self.index.get(key)
                    if bucket:
                        op, j = divmod(int(row), len(a))
                        for i in bucket:
                            expr = JOINS[op](self.exprs[lo+j], self.exprs[i])
                            hits.setdefault(cost+self.costs[i], []).append((wrap(expr), self.kernel_rows.get(i)))
            for expr, kernel in hits.pop(cost, ()):
                if kernel in copies or expr in seen:
                    continue
                seen.add(expr)
                checked += 1
                graph = expr.to_ir().optimize_2cells()
                try:
                    if _error([graph.evaluate(p)[0] for p in train_env], target) > 1e-9:
                        continue
                    ir_error = _error([graph.evaluate(p)[0] for p in hold_env], expected)
                    if ir_error > 1e-9:
                        continue
                    artifact = graph.lower()
                    with mp.workdps(80):
                        dag_error = _error([artifact.evaluate(p)[0] for p in hold_env], expected)
                    if dag_error > 1e-9:
                        continue
                except (ArithmeticError, ValueError):
                    continue
                dag = CanonicalDag.from_tree(artifact.outputs[0])
                counts = [0]*NUM_LEAVES
                for left, right in dag.nodes:
                    counts.append(1+counts[left]+counts[right])
                code = dag.encode()
                return DecodeResult(True, ir=graph, dag=dag.to_tree(), dag_godel_id=code,
                                    ir_box_count=sum(n.op != "LEAF" for n in graph.nodes),
                                    eml_dag_size=dag.size, eml_tree_internals=counts[dag.root],
                                    dagn_godel_bits=code.bit_length(), candidates_checked=checked,
                                    max_rel_err=max(ir_error, dag_error), search_cost=cost, kernel=kernel)
        return DecodeResult(reason="No verified match in search grammar", candidates_checked=checked)
