"""Typed FSQJP Primitives for Fast, Branch-Cut-Aware Mathematical Discovery.

A typed, hash-consed DAG primitive system that can express the elementary functions
over three algebraic value sorts plus two invariant extensions:

  * **Sort ``S`` (Sheet / Spiral ``C~*``):** ``Sheet(w)`` storing unwrapped log-polar
    coordinates ``w = u + i*theta`` (projection ``pi(Sheet(w)) = exp(w)``, exact cut-free
    logarithm ``log_S(Sheet(w)) = w``). Eliminates branch cuts for syntactic ``exp``,
    ``log_S``, multiplication, division, reciprocals, powers, roots, and deck shifts.
  * **Sort ``F`` (Flat ``C``):** ``Flat(z)`` in the flat additive plane ``C`` for linear
    arithmetic and entire/meromorphic elementary ops (``sin, cos, tan, sinh, cosh, tanh``).
  * **Sort ``Q`` (Scaled ``Sheet x Flat``):** ``Scaled(w, r)`` representing ``exp(w) * r``,
    closed under ``Q +- Q``, ``Q * Q``, ``Q / Q``, ``S * Q``, ``NEG_Q``, ``INV_Q``, and
    ``DECK_Q``. Computed overflow-free via the Lean-proved **Real-Shift Gauge Symmetry**
    ``(w, r) ~ (w + t, exp(-t) * r)`` for ``t = max(0, Re(w2 - w1)) in R``, which preserves
    BOTH ``proj`` and ``log`` identically (zero ``2*pi*i`` shift even on ``(-inf, 0)``).
  * **Extension ``J`` (Differential 1-Form / Jet ``df``):** Exact forward-mode derivatives
    ``(d/dx, d/dy)``. **Scope:** Jets are invariant under constant deck shifts of the root
    (and additive branch jumps), NOT globally cut-free when a cut-bearing ``Log`` feeds
    multiplicatively (e.g. ``x * log x``) or into another ``Log`` (``log(log(e^x - 1))``).
  * **Extension ``P`` (Homotopy Path-Lifted Germ):** Analytic continuation along a path.
    Discrete sampling (``eval_dag_path``) is faithful only if true phase increments stay
    below ``pi``; use ``eval_dag_path_certified`` with adaptive midpoint subdivision and
    zero-exclusion enclosures to certify winding numbers and reject paths through poles.

Soundness invariants (post Round-2 Claude adversarial audit):
  * Every float-accepted law in ``verify_law_fsq_and_jet`` is confirmed at high precision
    (``mpmath``, escalating to 350 dps), returning tri-state ``PASS | FAIL | UNKNOWN``.
  * ``verify_law_fsq_and_jet`` reports ``proj_verdict`` AND ``log_verdict`` separately,
    classifying rewrite safety as ``CONGRUENT`` (safe under ``Log``) vs
    ``ROOT_OR_EXP_ONLY`` (safe at root / inside ``EXP``, NOT under ``Log``).
  * Subgoal inversion uses a 4-way ``SubgoalStatus`` (``EXACT | FAMILY_2PI_I | INFEASIBLE
    | UNKNOWN``) with cancellation guards so hard pruning never discards true branches.
  * Principal ``Log`` canonicalizes signed ``-0.0`` imaginary parts on ``(-inf, 0)`` to
    ``+pi*i``, matching Lean's ``Complex.log`` and ``mpmath.log`` identically.
"""
from __future__ import annotations

import cmath
import math
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Mapping, Sequence

import numpy as np

from eml.covering import Lifted
from eml.tree import EML, LEAF_SYMBOLS, Leaf, Node

TWO_PI = 2.0 * math.pi


# ------------------------------------------------------------------ Signed-Zero Principal Log (Lean/mpmath parity)

def _principal_log_scalar(z: complex) -> complex:
    """Principal log matching Lean ``Complex.log`` (``Im in (-pi, pi]``; ``-1 -> +pi*i``)."""
    z = complex(z)
    if z == 0:
        raise ZeroDivisionError("principal log(0)")
    if z.imag == 0.0 and z.real < 0.0:
        return complex(math.log(-z.real), math.pi)
    return cmath.log(z)


def _principal_log_vec(z: np.ndarray) -> np.ndarray:
    """Vectorized principal log canonicalizing ``(-r - 0.0j)`` to ``ln(r) + pi*i``."""
    z_clean = np.where((z.imag == 0.0) & (z.real < 0.0), z.real + 0.0j, z)
    return np.log(z_clean)


# ------------------------------------------------------------------ Sorts & Primitive Spec

class Sort(str, Enum):
    SHEET = "S"   # Spiral staircase C~*: Sheet(w), proj = exp(w), log = w
    FLAT = "F"    # Flat additive plane C: Flat(z), proj = z
    SCALED = "Q"  # Factored Sheet x Flat: Scaled(w, r), proj = exp(w) * r


class SubgoalStatus(str, Enum):
    EXACT = "EXACT"               # Unique exact inverse with bounded float error; safe for hard pruning
    FAMILY_2PI_I = "FAMILY_2PI_I" # Unique modulo 2*pi*i*k (k in Z)
    INFEASIBLE = "INFEASIBLE"     # Provably impossible; safe for hard pruning
    UNKNOWN = "UNKNOWN"           # Unsupported, underdetermined, or ill-conditioned


@dataclass(frozen=True)
class PrimitiveSpec:
    name: str
    arg_sorts: tuple[Sort, ...]
    out_sort: Sort
    cut_free: bool              # True iff no principal branch cut is opened by this op
    conditional_cut: str        # "" | "re_r_gt_0" | "principal_flat_log" | "tropical_wall"
    param_kind: str             # "" | "str" | "int"
    description: str


PRIMITIVE_SPECS: dict[str, PrimitiveSpec] = {
    # Leaves / Constants
    "ONE":        PrimitiveSpec("ONE",        (),                       Sort.SHEET,  True,  "",                   "",    "Sheet(0), proj = 1"),
    "I_UNIT":     PrimitiveSpec("I_UNIT",     (),                       Sort.SHEET,  True,  "",                   "",    "Sheet(i*pi/2), proj = +i"),
    "NEG_ONE":    PrimitiveSpec("NEG_ONE",    (),                       Sort.SHEET,  True,  "",                   "",    "Sheet(i*pi), proj = -1 on floor 0"),
    "E_S":        PrimitiveSpec("E_S",        (),                       Sort.SHEET,  True,  "",                   "",    "Sheet(1), proj = e"),
    "ZERO":       PrimitiveSpec("ZERO",       (),                       Sort.FLAT,   True,  "",                   "",    "Flat(0)"),
    "PI_F":       PrimitiveSpec("PI_F",       (),                       Sort.FLAT,   True,  "",                   "",    "Flat(pi)"),
    "CONST_INT":  PrimitiveSpec("CONST_INT",  (),                       Sort.FLAT,   True,  "",                   "int", "Exact integer Flat(k)"),
    "VAR_S":      PrimitiveSpec("VAR_S",      (),                       Sort.SHEET,  True,  "",                   "str", "Sheet-typed input variable"),
    "VAR_F":      PrimitiveSpec("VAR_F",      (),                       Sort.FLAT,   True,  "",                   "str", "Flat-typed input variable"),
    # Pure Spiral (Sheet) Group & Exponential/Logarithmic Core (cut-free)
    "EXP":        PrimitiveSpec("EXP",        (Sort.FLAT,),             Sort.SHEET,  True,  "",                   "",    "Syntactic exp: Flat(a) -> Sheet(a)"),
    "LOG_S":      PrimitiveSpec("LOG_S",      (Sort.SHEET,),            Sort.FLAT,   True,  "",                   "",    "Exact staircase log: Sheet(w) -> Flat(w)"),
    "MUL_S":      PrimitiveSpec("MUL_S",      (Sort.SHEET, Sort.SHEET), Sort.SHEET,  True,  "",                   "",    "Sheet(w1 + w2)"),
    "DIV_S":      PrimitiveSpec("DIV_S",      (Sort.SHEET, Sort.SHEET), Sort.SHEET,  True,  "",                   "",    "Sheet(w1 - w2)"),
    "INV_S":      PrimitiveSpec("INV_S",      (Sort.SHEET,),            Sort.SHEET,  True,  "",                   "",    "Sheet(-w)"),
    "NEG_S":      PrimitiveSpec("NEG_S",      (Sort.SHEET,),            Sort.SHEET,  True,  "",                   "",    "Sheet(w + i*pi); note NEG_S(NEG_S(w)) = DECK(w, 1)"),
    "SQR_S":      PrimitiveSpec("SQR_S",      (Sort.SHEET,),            Sort.SHEET,  True,  "",                   "",    "Sheet(2*w)"),
    "SQRT_S":     PrimitiveSpec("SQRT_S",     (Sort.SHEET,),            Sort.SHEET,  True,  "",                   "",    "Sheet(w/2), cut-free on C~*"),
    "POW_SF":     PrimitiveSpec("POW_SF",     (Sort.SHEET, Sort.FLAT),  Sort.SHEET,  True,  "",                   "",    "Sheet(p * w), global complex power on C~*"),
    "DECK":       PrimitiveSpec("DECK",       (Sort.SHEET,),            Sort.SHEET,  True,  "",                   "int", "Deck shift Sheet(w + 2*pi*i*k)"),
    # Pure Flat Additive & Elementary Operations (cut-free off poles)
    "ADD_F":      PrimitiveSpec("ADD_F",      (Sort.FLAT, Sort.FLAT),   Sort.FLAT,   True,  "",                   "",    "Flat(a + b)"),
    "SUB_F":      PrimitiveSpec("SUB_F",      (Sort.FLAT, Sort.FLAT),   Sort.FLAT,   True,  "",                   "",    "Flat(a - b)"),
    "NEG_F":      PrimitiveSpec("NEG_F",      (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Flat(-a)"),
    "MUL_F":      PrimitiveSpec("MUL_F",      (Sort.FLAT, Sort.FLAT),   Sort.FLAT,   True,  "",                   "",    "Flat(a * b)"),
    "DIV_F":      PrimitiveSpec("DIV_F",      (Sort.FLAT, Sort.FLAT),   Sort.FLAT,   True,  "",                   "",    "Flat(a / b) off b=0"),
    "INV_F":      PrimitiveSpec("INV_F",      (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Flat(1 / a) off a=0"),
    "SQR_F":      PrimitiveSpec("SQR_F",      (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Flat(a^2)"),
    "EXPM1_F":    PrimitiveSpec("EXPM1_F",    (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Stable exp(a) - 1"),
    "SIN_F":      PrimitiveSpec("SIN_F",      (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Entire sin(a)"),
    "COS_F":      PrimitiveSpec("COS_F",      (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Entire cos(a)"),
    "TAN_F":      PrimitiveSpec("TAN_F",      (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Meromorphic tan(a) off cos(a)=0"),
    "SINH_F":     PrimitiveSpec("SINH_F",     (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Entire sinh(a)"),
    "COSH_F":     PrimitiveSpec("COSH_F",     (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Entire cosh(a)"),
    "TANH_F":     PrimitiveSpec("TANH_F",     (Sort.FLAT,),             Sort.FLAT,   True,  "",                   "",    "Meromorphic tanh(a) off cosh(a)=0"),
    "PROJ_S":     PrimitiveSpec("PROJ_S",     (Sort.SHEET,),            Sort.FLAT,   True,  "",                   "",    "Covering projection pi(Sheet(w)) = exp(w) (forgets floor)"),
    "EML_FS":     PrimitiveSpec("EML_FS",     (Sort.FLAT, Sort.SHEET),  Sort.FLAT,   True,  "",                   "",    "Cut-free EML: Flat(exp(a) - w)"),
    # Closed Scaled (Sheet x Flat) Algebra (overflow-free via real-shift gauge t = max(0, Re(w2-w1)))
    "PROMOTE_SQ": PrimitiveSpec("PROMOTE_SQ", (Sort.SHEET,),            Sort.SCALED, True,  "",                   "",    "Scaled(w, 1)"),
    "PROMOTE_FQ": PrimitiveSpec("PROMOTE_FQ", (Sort.FLAT,),             Sort.SCALED, True,  "",                   "",    "Scaled(0, z)"),
    "NEG_Q":      PrimitiveSpec("NEG_Q",      (Sort.SCALED,),           Sort.SCALED, True,  "",                   "",    "Scaled(w, -r)"),
    "INV_Q":      PrimitiveSpec("INV_Q",      (Sort.SCALED,),           Sort.SCALED, True,  "",                   "",    "Scaled(-w, 1/r) off r=0"),
    "DECK_Q":     PrimitiveSpec("DECK_Q",     (Sort.SCALED,),           Sort.SCALED, True,  "",                   "int", "Scaled(w + 2*pi*i*k, r)"),
    "POW_Q_INT":  PrimitiveSpec("POW_Q_INT",  (Sort.SCALED,),           Sort.SCALED, True,  "",                   "int", "Scaled(k*w, r^k) for integer k (cut-free)"),
    "MUL_SQ":     PrimitiveSpec("MUL_SQ",     (Sort.SHEET, Sort.SCALED),Sort.SCALED, True,  "",                   "",    "Scaled(w1 + w2, r2)"),
    "DIV_SQ":     PrimitiveSpec("DIV_SQ",     (Sort.SHEET, Sort.SCALED),Sort.SCALED, True,  "",                   "",    "Scaled(w1 - w2, 1/r2) off r2=0"),
    "MUL_QQ":     PrimitiveSpec("MUL_QQ",     (Sort.SCALED, Sort.SCALED),Sort.SCALED,True,  "",                   "",    "Scaled(w1 + w2, r1 * r2)"),
    "DIV_QQ":     PrimitiveSpec("DIV_QQ",     (Sort.SCALED, Sort.SCALED),Sort.SCALED,True,  "",                   "",    "Scaled(w1 - w2, r1 / r2) off r2=0"),
    "ADD_SS_Q":   PrimitiveSpec("ADD_SS_Q",   (Sort.SHEET, Sort.SHEET), Sort.SCALED, True,  "",                   "",    "Real-shift balanced exp(w1)+exp(w2) in w1 chart"),
    "SUB_SS_Q":   PrimitiveSpec("SUB_SS_Q",   (Sort.SHEET, Sort.SHEET), Sort.SCALED, True,  "",                   "",    "Real-shift balanced exp(w1)-exp(w2) in w1 chart"),
    "ADD_QQ":     PrimitiveSpec("ADD_QQ",     (Sort.SCALED, Sort.SCALED),Sort.SCALED,True,  "",                   "",    "Closed real-shift balanced Q + Q in q1 chart"),
    "SUB_QQ":     PrimitiveSpec("SUB_QQ",     (Sort.SCALED, Sort.SCALED),Sort.SCALED,True,  "",                   "",    "Closed real-shift balanced Q - Q in q1 chart"),
    "EML_FQ":     PrimitiveSpec("EML_FQ",     (Sort.FLAT, Sort.FLAT),   Sort.SCALED, True,  "",                   "",    "Real-shift balanced exp(a)-b in a chart"),
    "LSE_S":      PrimitiveSpec("LSE_S",      (Sort.SHEET, Sort.SHEET), Sort.SCALED, False, "tropical_wall",      "",    "Commutative tropical max_re(w1,w2) sum; explicit wall discontinuity on ties"),
    "PROJ_Q":     PrimitiveSpec("PROJ_Q",     (Sort.SCALED,),           Sort.FLAT,   True,  "",                   "",    "Projection exp(w) * r"),
    # Explicit Branch-Cut Boundary Primitives (ONLY sites opening a principal branch cut!)
    "LOG_Q":      PrimitiveSpec("LOG_Q",      (Sort.SCALED,),           Sort.FLAT,   False, "re_r_gt_0",          "",    "w + Log_prin(r); sufficient cut-free chamber Re(r) > 0, off-cut iff r not in (-inf, 0]"),
    "LOG_F":      PrimitiveSpec("LOG_F",      (Sort.FLAT,),             Sort.FLAT,   False, "principal_flat_log", "",    "Raw principal Log_prin(z); explicit branch-cut hazard"),
    "LOG1P_F":    PrimitiveSpec("LOG1P_F",    (Sort.FLAT,),             Sort.FLAT,   False, "principal_flat_log", "",    "Stable principal Log_prin(1 + z); cut on (-inf, -1]"),
}


# ------------------------------------------------------------------ Typed Hash-Consed DAG (+ Safe Canonicalization)

@dataclass(frozen=True)
class DagNode:
    op: str
    args: tuple[int, ...] = ()
    param: str | int = ""
    sort: Sort = Sort.FLAT


class TypedDag:
    """Hash-consed, statically sort-checked FSQ DAG with optional provably-safe canonicalization."""

    def __init__(self, *, canonicalize: bool = False) -> None:
        self.nodes: list[DagNode] = []
        self._intern: dict[tuple[str, tuple[int, ...], str | int], int] = {}
        self.canonicalize = bool(canonicalize)

    def __len__(self) -> int:
        return len(self.nodes)

    def add(self, op: str, args: Sequence[int] = (), param: str | int | None = None) -> int:
        if op not in PRIMITIVE_SPECS:
            raise ValueError(f"Unknown primitive {op!r}")
        spec = PRIMITIVE_SPECS[op]
        targs = tuple(int(a) for a in args)
        if len(targs) != len(spec.arg_sorts):
            raise TypeError(f"{op} expects {len(spec.arg_sorts)} args, got {len(targs)}")
        for idx, (aid, expected_sort) in enumerate(zip(targs, spec.arg_sorts)):
            if not (0 <= aid < len(self.nodes)):
                raise IndexError(f"Arg {idx} index {aid} out of range for {op}")
            actual = self.nodes[aid].sort
            if actual != expected_sort:
                raise TypeError(
                    f"Sort mismatch in {op} arg {idx}: expected {expected_sort.value}, got {actual.value}"
                )

        # Strict param validation (fixes Low findings: DECK missing param & junk params defeating hash-consing)
        norm_param: str | int
        if spec.param_kind == "":
            if param not in (None, ""):
                raise TypeError(f"{op} does not accept param (got {param!r})")
            norm_param = ""
        elif spec.param_kind == "int":
            if isinstance(param, bool) or not isinstance(param, int):
                raise TypeError(f"{op} requires an int param (got {param!r})")
            norm_param = int(param)
        elif spec.param_kind == "str":
            if not isinstance(param, str) or not param:
                raise TypeError(f"{op} requires a non-empty str param (got {param!r})")
            norm_param = param
        else:
            raise ValueError(f"Unknown param_kind {spec.param_kind!r}")

        # Optional zero-deck-change provably sound canonicalization rules (Claude §5 safe list)
        if self.canonicalize:
            rew = self._try_safe_rewrite(op, targs, norm_param)
            if rew is not None:
                return rew
            if op in ("MUL_S", "ADD_F", "MUL_F", "LSE_S") and targs[0] > targs[1]:
                targs = (targs[1], targs[0])

        key = (op, targs, norm_param)
        hit = self._intern.get(key)
        if hit is not None:
            return hit
        nid = len(self.nodes)
        self.nodes.append(DagNode(op=op, args=targs, param=norm_param, sort=spec.out_sort))
        self._intern[key] = nid
        return nid

    def _try_safe_rewrite(self, op: str, targs: tuple[int, ...], param: str | int) -> int | None:
        """Apply ONLY provably deck-preserving rewrites (never swaps ADD_SS_Q / SUB_SS_Q!)."""
        if op == "LOG_S" and self.nodes[targs[0]].op == "EXP":
            return self.nodes[targs[0]].args[0]
        if op == "EXP" and self.nodes[targs[0]].op == "LOG_S":
            return self.nodes[targs[0]].args[0]
        if op == "NEG_F" and self.nodes[targs[0]].op == "NEG_F":
            return self.nodes[targs[0]].args[0]
        if op == "NEG_Q" and self.nodes[targs[0]].op == "NEG_Q":
            return self.nodes[targs[0]].args[0]
        if op == "INV_S" and self.nodes[targs[0]].op == "INV_S":
            return self.nodes[targs[0]].args[0]
        if op == "SQRT_S" and self.nodes[targs[0]].op == "SQR_S":
            return self.nodes[targs[0]].args[0]
        if op == "SQR_S" and self.nodes[targs[0]].op == "SQRT_S":
            return self.nodes[targs[0]].args[0]
        if op == "DECK":
            k = int(param)
            if k == 0:
                return targs[0]
            inner = self.nodes[targs[0]]
            if inner.op == "DECK":
                return self.add("DECK", inner.args, int(inner.param) + k)
        if op == "DECK_Q":
            k = int(param)
            if k == 0:
                return targs[0]
            inner = self.nodes[targs[0]]
            if inner.op == "DECK_Q":
                return self.add("DECK_Q", inner.args, int(inner.param) + k)
        if op == "PROJ_Q" and self.nodes[targs[0]].op == "PROMOTE_SQ":
            return self.add("PROJ_S", self.nodes[targs[0]].args)
        if op == "LOG_Q" and self.nodes[targs[0]].op == "PROMOTE_SQ":
            return self.add("LOG_S", self.nodes[targs[0]].args)
        if op == "MUL_SQ":
            s, q = targs
            qn = self.nodes[q]
            if qn.op == "ADD_SS_Q":
                return self.add("ADD_SS_Q", (self.add("MUL_S", (s, qn.args[0])), self.add("MUL_S", (s, qn.args[1]))))
            if qn.op == "SUB_SS_Q":
                return self.add("SUB_SS_Q", (self.add("MUL_S", (s, qn.args[0])), self.add("MUL_S", (s, qn.args[1]))))
        return None

    def topo_order(self, root: int) -> list[int]:
        """Iterative post-order topological sort (safe at arbitrary depth > 1,500!)."""
        order: list[int] = []
        state: dict[int, int] = {}  # 1=visiting, 2=done
        stack: list[tuple[int, bool]] = [(root, False)]
        while stack:
            nid, expanded = stack.pop()
            if state.get(nid) == 2:
                continue
            if expanded:
                state[nid] = 2
                order.append(nid)
                continue
            state[nid] = 1
            stack.append((nid, True))
            for a in reversed(self.nodes[nid].args):
                if state.get(a) != 2:
                    stack.append((a, False))
        return order

    # Convenience typed constructors
    def one(self) -> int: return self.add("ONE")
    def i_unit(self) -> int: return self.add("I_UNIT")
    def neg_one(self) -> int: return self.add("NEG_ONE")
    def e_s(self) -> int: return self.add("E_S")
    def zero(self) -> int: return self.add("ZERO")
    def pi_f(self) -> int: return self.add("PI_F")
    def const_int(self, k: int) -> int: return self.add("CONST_INT", param=int(k))
    def var_s(self, name: str) -> int: return self.add("VAR_S", param=name)
    def var_f(self, name: str) -> int: return self.add("VAR_F", param=name)
    def exp(self, a: int) -> int: return self.add("EXP", (a,))
    def log_s(self, s: int) -> int: return self.add("LOG_S", (s,))
    def mul_s(self, a: int, b: int) -> int: return self.add("MUL_S", (a, b))
    def div_s(self, a: int, b: int) -> int: return self.add("DIV_S", (a, b))
    def inv_s(self, a: int) -> int: return self.add("INV_S", (a,))
    def neg_s(self, a: int) -> int: return self.add("NEG_S", (a,))
    def sqr_s(self, a: int) -> int: return self.add("SQR_S", (a,))
    def sqrt_s(self, a: int) -> int: return self.add("SQRT_S", (a,))
    def pow_sf(self, s: int, p: int) -> int: return self.add("POW_SF", (s, p))
    def deck(self, s: int, k: int) -> int: return self.add("DECK", (s,), param=int(k))
    def add_f(self, a: int, b: int) -> int: return self.add("ADD_F", (a, b))
    def sub_f(self, a: int, b: int) -> int: return self.add("SUB_F", (a, b))
    def neg_f(self, a: int) -> int: return self.add("NEG_F", (a,))
    def mul_f(self, a: int, b: int) -> int: return self.add("MUL_F", (a, b))
    def div_f(self, a: int, b: int) -> int: return self.add("DIV_F", (a, b))
    def inv_f(self, a: int) -> int: return self.add("INV_F", (a,))
    def sqr_f(self, a: int) -> int: return self.add("SQR_F", (a,))
    def expm1_f(self, a: int) -> int: return self.add("EXPM1_F", (a,))
    def sin_f(self, a: int) -> int: return self.add("SIN_F", (a,))
    def cos_f(self, a: int) -> int: return self.add("COS_F", (a,))
    def tan_f(self, a: int) -> int: return self.add("TAN_F", (a,))
    def sinh_f(self, a: int) -> int: return self.add("SINH_F", (a,))
    def cosh_f(self, a: int) -> int: return self.add("COSH_F", (a,))
    def tanh_f(self, a: int) -> int: return self.add("TANH_F", (a,))
    def proj_s(self, s: int) -> int: return self.add("PROJ_S", (s,))
    def eml_fs(self, a: int, s: int) -> int: return self.add("EML_FS", (a, s))
    def promote_sq(self, s: int) -> int: return self.add("PROMOTE_SQ", (s,))
    def promote_fq(self, f: int) -> int: return self.add("PROMOTE_FQ", (f,))
    def neg_q(self, q: int) -> int: return self.add("NEG_Q", (q,))
    def inv_q(self, q: int) -> int: return self.add("INV_Q", (q,))
    def deck_q(self, q: int, k: int) -> int: return self.add("DECK_Q", (q,), param=int(k))
    def pow_q_int(self, q: int, k: int) -> int: return self.add("POW_Q_INT", (q,), param=int(k))
    def mul_sq(self, s: int, q: int) -> int: return self.add("MUL_SQ", (s, q))
    def div_sq(self, s: int, q: int) -> int: return self.add("DIV_SQ", (s, q))
    def mul_qq(self, q1: int, q2: int) -> int: return self.add("MUL_QQ", (q1, q2))
    def div_qq(self, q1: int, q2: int) -> int: return self.add("DIV_QQ", (q1, q2))
    def add_ss_q(self, s1: int, s2: int) -> int: return self.add("ADD_SS_Q", (s1, s2))
    def sub_ss_q(self, s1: int, s2: int) -> int: return self.add("SUB_SS_Q", (s1, s2))
    def add_qq(self, q1: int, q2: int) -> int: return self.add("ADD_QQ", (q1, q2))
    def sub_qq(self, q1: int, q2: int) -> int: return self.add("SUB_QQ", (q1, q2))
    def eml_fq(self, a: int, b: int) -> int: return self.add("EML_FQ", (a, b))
    def lse_s(self, s1: int, s2: int) -> int: return self.add("LSE_S", (s1, s2))
    def proj_q(self, q: int) -> int: return self.add("PROJ_Q", (q,))
    def log_q(self, q: int) -> int: return self.add("LOG_Q", (q,))
    def log_f(self, f: int) -> int: return self.add("LOG_F", (f,))
    def log1p_f(self, f: int) -> int: return self.add("LOG1P_F", (f,))

    def cut_sites(self, root: int) -> list[int]:
        return [nid for nid in self.topo_order(root) if not PRIMITIVE_SPECS[self.nodes[nid].op].cut_free]


# ------------------------------------------------------------------ Lifting EML Trees <-> Typed FSQ DAG

def _is_one_leaf(n: Node) -> bool:
    return isinstance(n, Leaf) and n.id == 0


def lift_eml_tree_to_dag(
    tree: Node,
    dag: TypedDag | None = None,
    *,
    var_sorts: Mapping[str, Sort] | None = None,
    use_scaled: bool = True,
) -> tuple[TypedDag, int]:
    """Compile a raw ``eml.tree.Node`` into a hash-consed, statically typed FSQ ``TypedDag``.

    Rules:
      * ``1`` -> ``ONE`` (S); ``i`` -> ``I_UNIT`` (S); vars per ``var_sorts``.
      * ``EML(a, 1)`` -> ``EXP(as_flat(a))`` (S, **syntactic**).
      * ``EML(a, b)`` with ``b != 1``:
        - When ``use_scaled=True`` and ``b = EXP(PROJ_S(s2))`` -> ``SUB_SS_Q(EXP(af), s2)`` (Q).
        - When ``use_scaled=True`` and ``b = EXP(PROJ_Q(q2))`` -> ``SUB_QQ(PROMOTE_SQ(EXP(af)), q2)`` (Q),
          handling arbitrary n-term shared-scale subtractions (closes Claude W3!).
        - Otherwise if ``b`` is ``S`` -> ``EML_FS(af, b)`` (F, cut-free).
        - Otherwise -> ``SUB_F(PROJ_S(EXP(af)), log_of(b))`` (F).
    """
    if dag is None:
        dag = TypedDag()
    memo: dict[Node, int] = {}

    def as_flat(nid: int) -> int:
        s = dag.nodes[nid].sort
        if s == Sort.FLAT:
            return nid
        if s == Sort.SHEET:
            return dag.proj_s(nid)
        return dag.proj_q(nid)

    def log_of(nid: int) -> int:
        s = dag.nodes[nid].sort
        if s == Sort.SHEET:
            return dag.log_s(nid)
        if s == Sort.SCALED:
            return dag.log_q(nid)
        return dag.log_f(nid)

    # Iterative post-order compilation (depth-safe)
    stack: list[tuple[Node, bool]] = [(tree, False)]
    while stack:
        n, ready = stack.pop()
        if n in memo:
            continue
        if isinstance(n, Leaf):
            sym = LEAF_SYMBOLS[n.id]
            if sym == "1":
                memo[n] = dag.one()
            elif sym == "i":
                memo[n] = dag.i_unit()
            else:
                s = var_sorts.get(sym, Sort.SHEET) if var_sorts is not None else Sort.SHEET
                memo[n] = dag.var_s(sym) if s == Sort.SHEET else dag.var_f(sym)
            continue
        assert isinstance(n, EML)
        if not ready:
            stack.append((n, True))
            if not _is_one_leaf(n.right):
                stack.append((n.right, False))
            stack.append((n.left, False))
            continue
        a_id = memo[n.left]
        af = as_flat(a_id)
        if _is_one_leaf(n.right):
            memo[n] = dag.exp(af)
            continue
        b_id = memo[n.right]
        if use_scaled and dag.nodes[b_id].sort == Sort.SHEET:
            b_node = dag.nodes[b_id]
            if b_node.op == "EXP":
                inner_f = dag.nodes[b_node.args[0]]
                if inner_f.op == "PROJ_S":
                    memo[n] = dag.sub_ss_q(dag.exp(af), inner_f.args[0])
                    continue
                if inner_f.op == "PROJ_Q":
                    # Closed Q - Q lifting: handles 3-term and n-term E-007 families,
                    # while avoiding ghost spiral scale when exp(af) cancels identically
                    # (as in R(x, E i 1) = exp(x) - (exp(x) - i) = i in lawi_86!).
                    q2_id = inner_f.args[0]
                    q2_nd = dag.nodes[q2_id]
                    exp_af = dag.exp(af)
                    if not (q2_nd.op == "SUB_SS_Q" and q2_nd.args[0] == exp_af):
                        memo[n] = dag.sub_qq(dag.promote_sq(exp_af), q2_id)
                        continue
            memo[n] = dag.eml_fs(af, b_id)
        elif dag.nodes[b_id].sort == Sort.SHEET:
            memo[n] = dag.eml_fs(af, b_id)
        else:
            memo[n] = dag.sub_f(dag.proj_s(dag.exp(af)), log_of(b_id))

    return dag, memo[tree]


def lower_dag_to_eml(dag: TypedDag, root: int) -> tuple[Node, dict[str, object]]:
    """Lower a ``TypedDag`` back to a pure ``eml.tree.Node`` plus op count & cut-site metadata.

    Uses exact staircase EML macros (``eml(a, 1) = exp(a)``, ``L(u) = eml(1, eml(eml(1, u), 1))``).
    Note: lowering evaluates on the flat/staircase projection; explicit ``DECK`` shifts beyond
    ``0`` are dropped on projection and recorded in ``dropped_deck_ops``.
    """
    _ONE = Leaf(0)
    _I = Leaf(8)
    _VAR_MAP = {"x": Leaf(1), "y": Leaf(2), "z": Leaf(3)}

    def _exp(a: Node) -> Node:
        return EML(a, _ONE)

    def _log(u: Node) -> Node:
        return EML(_ONE, EML(EML(_ONE, u), _ONE))

    def _neg(a: Node) -> Node:
        # -a = eml(1, eml(a, 1)) - e? Exact EML: L(exp(-a)) -> use eml(L(0), exp(a)):
        # 0 = eml(1, eml(1, 1)) - wait: exp(1) - Log(exp(exp(1))) = 0!
        # Simpler: 0 = eml(1, exp(exp(1))) => -a = eml(L(0), exp(a))? No, 0 - a = eml(log(0)...) invalid!
        # Exact compact EML negation: -a = Log(1 / exp(a)) = Log(eml(1, exp(exp(1) - ...))) -> use eml.compact!
        from eml import compact as C
        return C.neg_tree(a)

    def _add(a: Node, b: Node) -> Node:
        from eml import compact as C
        return C.add_tree(a, b)

    def _sub(a: Node, b: Node) -> Node:
        return C.subtract_tree(a, b)

    def _mul(a: Node, b: Node) -> Node:
        return C.mul_tree(a, b)

    def _div(a: Node, b: Node) -> Node:
        return C.div_tree(a, b)

    def _zero() -> Node:
        return EML(_ONE, C.ee_tree())

    def _int_tree(k: int) -> Node:
        if k == 0:
            return _zero()
        if k == 1:
            return _ONE
        if k == -1:
            return C.neg_one_tree()
        if k < 0:
            return _neg(_int_tree(-k))
        if k <= 16:
            return C.nat_tree(k)
        # O(log k) binary addition chain (avoids O(k) explosion on large rational constants!)
        half = _int_tree(k // 2)
        doubled = _add(half, half)
        return doubled if (k % 2 == 0) else _add(doubled, _ONE)

    from eml import compact as C

    # Store lowered tree representing `.proj` for every node
    proj_trees: dict[int, Node] = {}
    dropped_decks = 0
    cut_nodes: list[int] = []

    for nid in dag.topo_order(root):
        nd = dag.nodes[nid]
        op = nd.op
        if not PRIMITIVE_SPECS[op].cut_free:
            cut_nodes.append(nid)
        if op == "ONE":
            proj_trees[nid] = _ONE
        elif op == "I_UNIT":
            proj_trees[nid] = _I
        elif op == "NEG_ONE":
            proj_trees[nid] = C.neg_one_tree()
        elif op == "E_S":
            proj_trees[nid] = _exp(_ONE)
        elif op == "ZERO":
            proj_trees[nid] = _zero()
        elif op == "PI_F":
            proj_trees[nid] = _div(_log(C.neg_one_tree()), _I)
        elif op == "CONST_INT":
            proj_trees[nid] = _int_tree(int(nd.param))
        elif op in ("VAR_S", "VAR_F"):
            nm = str(nd.param)
            if nm not in _VAR_MAP:
                raise ValueError(f"lower_dag_to_eml supports vars x, y, z; got {nm!r}")
            proj_trees[nid] = _VAR_MAP[nm]
        elif op == "EXP":
            proj_trees[nid] = _exp(proj_trees[nd.args[0]])
        elif op in ("LOG_S", "LOG_Q", "LOG_F"):
            proj_trees[nid] = _log(proj_trees[nd.args[0]])
        elif op == "LOG1P_F":
            proj_trees[nid] = _log(_add(_ONE, proj_trees[nd.args[0]]))
        elif op in ("MUL_S", "MUL_F", "MUL_SQ", "MUL_QQ"):
            proj_trees[nid] = _mul(proj_trees[nd.args[0]], proj_trees[nd.args[1]])
        elif op in ("DIV_S", "DIV_F", "DIV_SQ", "DIV_QQ"):
            proj_trees[nid] = _div(proj_trees[nd.args[0]], proj_trees[nd.args[1]])
        elif op in ("INV_S", "INV_F", "INV_Q"):
            proj_trees[nid] = C.reciprocal_tree(proj_trees[nd.args[0]])
        elif op in ("NEG_S", "NEG_F", "NEG_Q"):
            proj_trees[nid] = _neg(proj_trees[nd.args[0]])
        elif op in ("SQR_S", "SQR_F"):
            t = proj_trees[nd.args[0]]
            proj_trees[nid] = _mul(t, t)
        elif op == "SQRT_S":
            proj_trees[nid] = _exp(_div(_log(proj_trees[nd.args[0]]), _add(_ONE, _ONE)))
        elif op == "POW_SF":
            proj_trees[nid] = _exp(_mul(proj_trees[nd.args[1]], _log(proj_trees[nd.args[0]])))
        elif op == "POW_Q_INT":
            k = int(nd.param)
            if k == 0:
                proj_trees[nid] = _ONE
            else:
                proj_trees[nid] = _exp(_mul(_int_tree(k), _log(proj_trees[nd.args[0]])))
        elif op in ("DECK", "DECK_Q"):
            if int(nd.param) != 0:
                dropped_decks += 1
            proj_trees[nid] = proj_trees[nd.args[0]]
        elif op in ("ADD_F", "ADD_SS_Q", "ADD_QQ", "LSE_S"):
            proj_trees[nid] = _add(proj_trees[nd.args[0]], proj_trees[nd.args[1]])
        elif op in ("SUB_F", "SUB_SS_Q", "SUB_QQ"):
            proj_trees[nid] = _sub(proj_trees[nd.args[0]], proj_trees[nd.args[1]])
        elif op == "EXPM1_F":
            proj_trees[nid] = _sub(_exp(proj_trees[nd.args[0]]), _ONE)
        elif op == "SIN_F":
            a = proj_trees[nd.args[0]]
            ia = _mul(_I, a)
            proj_trees[nid] = _div(_sub(_exp(ia), _exp(_neg(ia))), _mul(_add(_ONE, _ONE), _I))
        elif op == "COS_F":
            a = proj_trees[nd.args[0]]
            ia = _mul(_I, a)
            proj_trees[nid] = _div(_add(_exp(ia), _exp(_neg(ia))), _add(_ONE, _ONE))
        elif op == "TAN_F":
            a = proj_trees[nd.args[0]]
            ia = _mul(_I, a)
            e1, e2 = _exp(ia), _exp(_neg(ia))
            proj_trees[nid] = _div(_sub(e1, e2), _mul(_I, _add(e1, e2)))
        elif op == "SINH_F":
            a = proj_trees[nd.args[0]]
            proj_trees[nid] = _div(_sub(_exp(a), _exp(_neg(a))), _add(_ONE, _ONE))
        elif op == "COSH_F":
            a = proj_trees[nd.args[0]]
            proj_trees[nid] = _div(_add(_exp(a), _exp(_neg(a))), _add(_ONE, _ONE))
        elif op == "TANH_F":
            a = proj_trees[nd.args[0]]
            e1, e2 = _exp(a), _exp(_neg(a))
            proj_trees[nid] = _div(_sub(e1, e2), _add(e1, e2))
        elif op in ("PROJ_S", "PROJ_Q", "PROMOTE_SQ", "PROMOTE_FQ"):
            proj_trees[nid] = proj_trees[nd.args[0]]
        elif op == "EML_FS":
            proj_trees[nid] = EML(proj_trees[nd.args[0]], proj_trees[nd.args[1]])
        elif op == "EML_FQ":
            proj_trees[nid] = _sub(_exp(proj_trees[nd.args[0]]), proj_trees[nd.args[1]])
        else:
            raise ValueError(f"Cannot lower op {op!r}")

    out = proj_trees[root]
    # Count unique DAG internals in lowered tree (avoiding exponential tree walk)
    seen_nodes: set[Node] = set()
    st = [out]
    while st:
        u = st.pop()
        if isinstance(u, EML) and u not in seen_nodes:
            seen_nodes.add(u)
            st.append(u.left)
            st.append(u.right)
    return out, {
        "lowered_eml_dag_gates": len(seen_nodes),
        "cut_boundary_nodes": cut_nodes,
        "dropped_deck_ops": dropped_decks,
    }


# ------------------------------------------------------------------ Scalar & Vectorized FSQ Value

@dataclass(frozen=True)
class FSQVal:
    sort: Sort
    w: complex
    r: complex = 1.0 + 0.0j

    def proj(self) -> complex:
        if self.sort == Sort.SHEET:
            return cmath.exp(self.w)
        if self.sort == Sort.FLAT:
            return self.w
        return cmath.exp(self.w) * self.r

    def log_val(self) -> tuple[complex, bool, float]:
        """Return ``(log_value, in_rhp_chamber, re_r_margin)``."""
        if self.sort == Sort.SHEET:
            return self.w, True, math.inf
        if self.sort == Sort.SCALED:
            return self.w + _principal_log_scalar(self.r), (self.r.real > 0.0), float(self.r.real)
        return _principal_log_scalar(self.w), False, float(self.w.real)


# ------------------------------------------------------------------ Vectorized Fast FSQ + Jet Evaluator

@dataclass
class VecEvalResult:
    sort: Sort
    w: np.ndarray              # complex128 (P,)
    r: np.ndarray              # complex128 (P,)
    proj: np.ndarray           # complex128 (P,)
    log_v: np.ndarray          # complex128 (P,) — exact root log (for congruence checks!)
    log_valid: np.ndarray      # bool (P,)
    valid: np.ndarray          # bool (P,)
    in_rhp_chamber: np.ndarray # bool (P,) — True iff zero LOG_F/LOG1P_F/LSE_S & all LOG_Q had Re(r) > 0
    off_cut: np.ndarray        # bool (P,) — True iff all LOG_Q/LOG_F/LOG1P_F avoided (-inf, 0]
    min_re_r: np.ndarray       # float64 (P,)
    jets: dict[str, np.ndarray] | None = None


def _balanced_q_addsub_vec(
    w1: np.ndarray, r1: np.ndarray, w2: np.ndarray, r2: np.ndarray, sgn: float,
    jw1: dict[str, np.ndarray] | None, jr1: dict[str, np.ndarray] | None,
    jw2: dict[str, np.ndarray] | None, jr2: dict[str, np.ndarray] | None,
    jet_vars: Sequence[str],
) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray] | None, dict[str, np.ndarray] | None]:
    """Overflow-free real-shift balanced ``Q +- Q`` preserving the ``w1`` branch identically.

    Uses purely real gauge shift ``t = max(0, Re(w2 - w1)) in R`` (proved in Lean
    ``EML.CoveringScaled.Scaled.log_realShift``):
      ``w = w1 + t``, ``r = exp(-t)*r1 + sgn * exp((w2 - w1) - t)*r2``.
    Both real exponents are ``<= 0``, preventing overflow even at ``Re(w2 - w1) = +800``!
    """
    diff = w2 - w1
    t = np.maximum(0.0, diff.real)  # purely real, constant for local holomorphic differentiation!
    emt = np.exp(-t)
    edt = np.exp(diff - t)
    w_out = w1 + t
    r_out = emt * r1 + sgn * edt * r2
    if jw1 is None:
        return w_out, r_out, None, None
    assert jr1 is not None and jw2 is not None and jr2 is not None
    # Note: because (w, r) -> (w + t, exp(-t)*r) leaves proj = exp(w)*r and log = w + log(r)
    # identically invariant for fixed real t, holomorphic derivatives satisfy:
    #   d(exp(w)*r) = exp(w)*(r*dw + dr)  and  d(w + log r) = dw + dr/r
    # with dw_out = dw1 and dr_out = exp(-t)*dr1 + sgn*exp(diff-t)*(dr2 + r2*(dw2 - dw1))!
    out_jw: dict[str, np.ndarray] = {}
    out_jr: dict[str, np.ndarray] = {}
    for v in jet_vars:
        out_jw[v] = jw1[v]
        out_jr[v] = emt * jr1[v] + sgn * edt * (jr2[v] + r2 * (jw2[v] - jw1[v]))
    return w_out, r_out, out_jw, out_jr


def eval_dag_vec(
    dag: TypedDag,
    root: int,
    env: Mapping[str, tuple[np.ndarray, Sort]],
    *,
    n_probes: int | None = None,
    compute_jet: bool = False,
    jet_vars: Sequence[str] = ("x", "y"),
) -> VecEvalResult:
    """Fast vectorized NumPy evaluation of a ``TypedDag`` with optional Jets and root-log output."""
    if env:
        sample = next(iter(env.values()))[0]
        P = int(np.asarray(sample).shape[0])
    else:
        P = 1 if n_probes is None else int(n_probes)
    ones = np.ones(P, dtype=np.complex128)
    zeros = np.zeros(P, dtype=np.complex128)
    all_true = np.ones(P, dtype=bool)
    inf_arr = np.full(P, np.inf, dtype=np.float64)

    order = dag.topo_order(root)
    w_tbl: dict[int, np.ndarray] = {}
    r_tbl: dict[int, np.ndarray] = {}
    jw_tbl: dict[str, dict[int, np.ndarray]] = {v: {} for v in jet_vars} if compute_jet else {}
    jr_tbl: dict[str, dict[int, np.ndarray]] = {v: {} for v in jet_vars} if compute_jet else {}

    valid = all_true.copy()
    in_rhp = all_true.copy()
    off_cut = all_true.copy()
    min_re_r = inf_arr.copy()

    def _check_finite(arr: np.ndarray) -> None:
        nonlocal valid
        valid &= np.isfinite(arr.real) & np.isfinite(arr.imag)

    def _is_off_cut(z: np.ndarray) -> np.ndarray:
        return ~((z.imag == 0.0) & (z.real <= 0.0))

    with np.errstate(all="ignore"):
        for nid in order:
            nd = dag.nodes[nid]
            op = nd.op

            if op == "ONE":
                w_tbl[nid] = zeros; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zeros
            elif op == "I_UNIT":
                w_tbl[nid] = np.full(P, 1j * (math.pi / 2.0), dtype=np.complex128); r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zeros
            elif op == "NEG_ONE":
                w_tbl[nid] = np.full(P, 1j * math.pi, dtype=np.complex128); r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zeros
            elif op == "E_S":
                w_tbl[nid] = ones; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zeros
            elif op == "ZERO":
                w_tbl[nid] = zeros; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zeros
            elif op == "PI_F":
                w_tbl[nid] = np.full(P, math.pi + 0j, dtype=np.complex128); r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zeros
            elif op == "CONST_INT":
                w_tbl[nid] = np.full(P, complex(int(nd.param)), dtype=np.complex128); r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zeros
            elif op in ("VAR_S", "VAR_F"):
                name = str(nd.param)
                val_arr, ev_sort = env[name]
                arr = np.asarray(val_arr, dtype=np.complex128)
                if op == "VAR_S":
                    if ev_sort == Sort.SHEET:
                        w_tbl[nid] = arr
                        if compute_jet:
                            for v in jet_vars: jw_tbl[v][nid] = ones if v == name else zeros
                    else:
                        # Coercing Flat x into Sheet(log x): d(w)/d(x) = 1 / x (fixes Claude H3/W11!)
                        valid &= np.abs(arr) > 0
                        in_rhp &= False
                        off_cut &= _is_off_cut(arr)
                        w_tbl[nid] = _principal_log_vec(arr)
                        if compute_jet:
                            inv_x = 1.0 / arr
                            for v in jet_vars: jw_tbl[v][nid] = inv_x if v == name else zeros
                    r_tbl[nid] = ones
                else:
                    if ev_sort == Sort.FLAT:
                        w_tbl[nid] = arr
                        if compute_jet:
                            for v in jet_vars: jw_tbl[v][nid] = ones if v == name else zeros
                    else:
                        ex = np.exp(arr)
                        w_tbl[nid] = ex
                        if compute_jet:
                            for v in jet_vars: jw_tbl[v][nid] = ex if v == name else zeros
                    r_tbl[nid] = ones
            elif op in ("EXP", "LOG_S"):
                w_tbl[nid] = w_tbl[nd.args[0]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]]
            elif op == "MUL_S":
                w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] + jw_tbl[v][nd.args[1]]
            elif op == "DIV_S":
                w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] - jw_tbl[v][nd.args[1]]
            elif op == "INV_S":
                w_tbl[nid] = -w_tbl[nd.args[0]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = -jw_tbl[v][nd.args[0]]
            elif op == "NEG_S":
                w_tbl[nid] = w_tbl[nd.args[0]] + 1j * math.pi; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]]
            elif op == "SQR_S":
                w_tbl[nid] = 2.0 * w_tbl[nd.args[0]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = 2.0 * jw_tbl[v][nd.args[0]]
            elif op == "SQRT_S":
                w_tbl[nid] = 0.5 * w_tbl[nd.args[0]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = 0.5 * jw_tbl[v][nd.args[0]]
            elif op == "POW_SF":
                w, p = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                w_tbl[nid] = p * w; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[1]] * w + p * jw_tbl[v][nd.args[0]]
            elif op == "DECK":
                w_tbl[nid] = w_tbl[nd.args[0]] + 1j * (TWO_PI * int(nd.param)); r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]]
            elif op == "ADD_F":
                w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] + jw_tbl[v][nd.args[1]]
            elif op == "SUB_F":
                w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] - jw_tbl[v][nd.args[1]]
            elif op == "NEG_F":
                w_tbl[nid] = -w_tbl[nd.args[0]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = -jw_tbl[v][nd.args[0]]
            elif op == "MUL_F":
                a, b = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                w_tbl[nid] = a * b; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] * b + a * jw_tbl[v][nd.args[1]]
            elif op == "DIV_F":
                a, b = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                valid &= np.abs(b) > 0
                w_tbl[nid] = a / b; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = (jw_tbl[v][nd.args[0]] * b - a * jw_tbl[v][nd.args[1]]) / (b * b)
            elif op == "INV_F":
                a = w_tbl[nd.args[0]]
                valid &= np.abs(a) > 0
                w_tbl[nid] = 1.0 / a; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = -jw_tbl[v][nd.args[0]] / (a * a)
            elif op == "SQR_F":
                a = w_tbl[nd.args[0]]
                w_tbl[nid] = a * a; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = 2.0 * a * jw_tbl[v][nd.args[0]]
            elif op == "EXPM1_F":
                a = w_tbl[nd.args[0]]
                ea = np.exp(a)
                # Use series for tiny |a| to avoid cancellation in exp(a) - 1
                small = np.abs(a) < 1e-4
                w_tbl[nid] = np.where(small, a * (1.0 + a * (0.5 + a / 6.0)), ea - 1.0)
                r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = ea * jw_tbl[v][nd.args[0]]
            elif op == "SIN_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = np.sin(a); r_tbl[nid] = ones
                if compute_jet:
                    ca = np.cos(a)
                    for v in jet_vars: jw_tbl[v][nid] = ca * jw_tbl[v][nd.args[0]]
            elif op == "COS_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = np.cos(a); r_tbl[nid] = ones
                if compute_jet:
                    nsa = -np.sin(a)
                    for v in jet_vars: jw_tbl[v][nid] = nsa * jw_tbl[v][nd.args[0]]
            elif op == "TAN_F":
                a = w_tbl[nd.args[0]]; ca = np.cos(a)
                valid &= np.abs(ca) > 0
                w_tbl[nid] = np.sin(a) / ca; r_tbl[nid] = ones
                if compute_jet:
                    inv_c2 = 1.0 / (ca * ca)
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] * inv_c2
            elif op == "SINH_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = np.sinh(a); r_tbl[nid] = ones
                if compute_jet:
                    cha = np.cosh(a)
                    for v in jet_vars: jw_tbl[v][nid] = cha * jw_tbl[v][nd.args[0]]
            elif op == "COSH_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = np.cosh(a); r_tbl[nid] = ones
                if compute_jet:
                    sha = np.sinh(a)
                    for v in jet_vars: jw_tbl[v][nid] = sha * jw_tbl[v][nd.args[0]]
            elif op == "TANH_F":
                a = w_tbl[nd.args[0]]; cha = np.cosh(a)
                valid &= np.abs(cha) > 0
                w_tbl[nid] = np.tanh(a); r_tbl[nid] = ones
                if compute_jet:
                    inv_ch2 = 1.0 / (cha * cha)
                    for v in jet_vars: jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] * inv_ch2
            elif op == "PROJ_S":
                ew = np.exp(w_tbl[nd.args[0]])
                w_tbl[nid] = ew; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = ew * jw_tbl[v][nd.args[0]]
            elif op == "EML_FS":
                a, w = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                ea = np.exp(a)
                w_tbl[nid] = ea - w; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = ea * jw_tbl[v][nd.args[0]] - jw_tbl[v][nd.args[1]]
            elif op == "PROMOTE_SQ":
                w_tbl[nid] = w_tbl[nd.args[0]]; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]]
                        jr_tbl[v][nid] = zeros
            elif op == "PROMOTE_FQ":
                w_tbl[nid] = zeros; r_tbl[nid] = w_tbl[nd.args[0]]
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = zeros
                        jr_tbl[v][nid] = jw_tbl[v][nd.args[0]]
            elif op == "NEG_Q":
                w_tbl[nid] = w_tbl[nd.args[0]]; r_tbl[nid] = -r_tbl[nd.args[0]]
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]]
                        jr_tbl[v][nid] = -jr_tbl[v][nd.args[0]]
            elif op == "INV_Q":
                rq = r_tbl[nd.args[0]]
                valid &= np.abs(rq) > 0
                w_tbl[nid] = -w_tbl[nd.args[0]]; r_tbl[nid] = 1.0 / rq
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = -jw_tbl[v][nd.args[0]]
                        jr_tbl[v][nid] = -jr_tbl[v][nd.args[0]] / (rq * rq)
            elif op == "DECK_Q":
                w_tbl[nid] = w_tbl[nd.args[0]] + 1j * (TWO_PI * int(nd.param))
                r_tbl[nid] = r_tbl[nd.args[0]]
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]]
                        jr_tbl[v][nid] = jr_tbl[v][nd.args[0]]
            elif op == "POW_Q_INT":
                k = int(nd.param)
                rq = r_tbl[nd.args[0]]
                if k < 0:
                    valid &= np.abs(rq) > 0
                w_tbl[nid] = k * w_tbl[nd.args[0]]
                r_tbl[nid] = rq ** k
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = k * jw_tbl[v][nd.args[0]]
                        jr_tbl[v][nid] = (zeros if k == 0 else k * (rq ** (k - 1)) * jr_tbl[v][nd.args[0]])
            elif op == "MUL_SQ":
                w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = r_tbl[nd.args[1]]
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] + jw_tbl[v][nd.args[1]]
                        jr_tbl[v][nid] = jr_tbl[v][nd.args[1]]
            elif op == "DIV_SQ":
                rq = r_tbl[nd.args[1]]
                valid &= np.abs(rq) > 0
                w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = 1.0 / rq
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] - jw_tbl[v][nd.args[1]]
                        jr_tbl[v][nid] = -jr_tbl[v][nd.args[1]] / (rq * rq)
            elif op == "MUL_QQ":
                r1, r2 = r_tbl[nd.args[0]], r_tbl[nd.args[1]]
                w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = r1 * r2
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] + jw_tbl[v][nd.args[1]]
                        jr_tbl[v][nid] = jr_tbl[v][nd.args[0]] * r2 + r1 * jr_tbl[v][nd.args[1]]
            elif op == "DIV_QQ":
                r1, r2 = r_tbl[nd.args[0]], r_tbl[nd.args[1]]
                valid &= np.abs(r2) > 0
                w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = r1 / r2
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] - jw_tbl[v][nd.args[1]]
                        jr_tbl[v][nid] = (jr_tbl[v][nd.args[0]] * r2 - r1 * jr_tbl[v][nd.args[1]]) / (r2 * r2)
            elif op in ("ADD_SS_Q", "SUB_SS_Q"):
                sgn = 1.0 if op == "ADD_SS_Q" else -1.0
                w1, w2 = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                jw1_d = {v: jw_tbl[v][nd.args[0]] for v in jet_vars} if compute_jet else None
                jr1_d = {v: zeros for v in jet_vars} if compute_jet else None
                jw2_d = {v: jw_tbl[v][nd.args[1]] for v in jet_vars} if compute_jet else None
                jr2_d = {v: zeros for v in jet_vars} if compute_jet else None
                wo, ro, oj_w, oj_r = _balanced_q_addsub_vec(w1, ones, w2, ones, sgn, jw1_d, jr1_d, jw2_d, jr2_d, jet_vars)
                w_tbl[nid] = wo; r_tbl[nid] = ro
                if compute_jet:
                    assert oj_w is not None and oj_r is not None
                    for v in jet_vars: jw_tbl[v][nid] = oj_w[v]; jr_tbl[v][nid] = oj_r[v]
            elif op in ("ADD_QQ", "SUB_QQ"):
                sgn = 1.0 if op == "ADD_QQ" else -1.0
                a0, a1 = nd.args
                jw1_d = {v: jw_tbl[v][a0] for v in jet_vars} if compute_jet else None
                jr1_d = {v: jr_tbl[v][a0] for v in jet_vars} if compute_jet else None
                jw2_d = {v: jw_tbl[v][a1] for v in jet_vars} if compute_jet else None
                jr2_d = {v: jr_tbl[v][a1] for v in jet_vars} if compute_jet else None
                wo, ro, oj_w, oj_r = _balanced_q_addsub_vec(
                    w_tbl[a0], r_tbl[a0], w_tbl[a1], r_tbl[a1], sgn, jw1_d, jr1_d, jw2_d, jr2_d, jet_vars
                )
                w_tbl[nid] = wo; r_tbl[nid] = ro
                if compute_jet:
                    assert oj_w is not None and oj_r is not None
                    for v in jet_vars: jw_tbl[v][nid] = oj_w[v]; jr_tbl[v][nid] = oj_r[v]
            elif op == "EML_FQ":
                # Balanced exp(a) - b = Q(a, 1) - Q(0, b)
                a, b = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                jw1_d = {v: jw_tbl[v][nd.args[0]] for v in jet_vars} if compute_jet else None
                jr1_d = {v: zeros for v in jet_vars} if compute_jet else None
                jw2_d = {v: zeros for v in jet_vars} if compute_jet else None
                jr2_d = {v: jw_tbl[v][nd.args[1]] for v in jet_vars} if compute_jet else None
                wo, ro, oj_w, oj_r = _balanced_q_addsub_vec(a, ones, zeros, b, -1.0, jw1_d, jr1_d, jw2_d, jr2_d, jet_vars)
                w_tbl[nid] = wo; r_tbl[nid] = ro
                if compute_jet:
                    assert oj_w is not None and oj_r is not None
                    for v in jet_vars: jw_tbl[v][nid] = oj_w[v]; jr_tbl[v][nid] = oj_r[v]
            elif op == "LSE_S":
                # Explicit commutative tropical dominant-factored sum (explicit wall jump on ties!)
                w1, w2 = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                in_rhp &= False  # wall discontinuity exists on Re(w1) == Re(w2)
                choose1 = w1.real >= w2.real
                w_dom = np.where(choose1, w1, w2)
                w_min = np.where(choose1, w2, w1)
                ed = np.exp(w_min - w_dom)
                w_tbl[nid] = w_dom
                r_tbl[nid] = 1.0 + ed
                if compute_jet:
                    for v in jet_vars:
                        jd = np.where(choose1, jw_tbl[v][nd.args[0]], jw_tbl[v][nd.args[1]])
                        jm = np.where(choose1, jw_tbl[v][nd.args[1]], jw_tbl[v][nd.args[0]])
                        jw_tbl[v][nid] = jd
                        jr_tbl[v][nid] = ed * (jm - jd)
            elif op == "PROJ_Q":
                ew = np.exp(w_tbl[nd.args[0]]); rv = r_tbl[nd.args[0]]
                w_tbl[nid] = ew * rv; r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = ew * (rv * jw_tbl[v][nd.args[0]] + jr_tbl[v][nd.args[0]])
            elif op == "LOG_Q":
                wq, rq = w_tbl[nd.args[0]], r_tbl[nd.args[0]]
                valid &= np.abs(rq) > 0
                in_rhp &= rq.real > 0.0
                off_cut &= _is_off_cut(rq)
                min_re_r = np.minimum(min_re_r, rq.real)
                w_tbl[nid] = wq + _principal_log_vec(rq); r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] + jr_tbl[v][nd.args[0]] / rq
            elif op == "LOG_F":
                z = w_tbl[nd.args[0]]
                valid &= np.abs(z) > 0
                in_rhp &= False
                off_cut &= _is_off_cut(z)
                min_re_r = np.minimum(min_re_r, z.real)
                w_tbl[nid] = _principal_log_vec(z); r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] / z
            elif op == "LOG1P_F":
                z = w_tbl[nd.args[0]]
                zp1 = 1.0 + z
                valid &= np.abs(zp1) > 0
                in_rhp &= zp1.real > 0.0
                off_cut &= _is_off_cut(zp1)
                min_re_r = np.minimum(min_re_r, zp1.real)
                small = np.abs(z) < 1e-4
                w_tbl[nid] = np.where(small, z * (1.0 - z * (0.5 - z / 3.0)), _principal_log_vec(zp1))
                r_tbl[nid] = ones
                if compute_jet:
                    for v in jet_vars:
                        jw_tbl[v][nid] = jw_tbl[v][nd.args[0]] / zp1
            else:
                raise ValueError(f"Unhandled op {op!r}")

            _check_finite(w_tbl[nid])
            if nd.sort == Sort.SCALED:
                _check_finite(r_tbl[nid])

        rsort = dag.nodes[root].sort
        rw, rr = w_tbl[root], r_tbl[root]
        if rsort == Sort.SHEET:
            rproj = np.exp(rw)
            rlog = rw
            rlog_valid = valid.copy()
        elif rsort == Sort.FLAT:
            rproj = rw
            rlog_valid = valid & (np.abs(rw) > 0)
            rlog = np.where(rlog_valid, _principal_log_vec(rw), np.nan + 0j)
        else:
            rproj = np.exp(rw) * rr
            rlog_valid = valid & (np.abs(rr) > 0)
            rlog = np.where(rlog_valid, rw + _principal_log_vec(rr), np.nan + 0j)
        _check_finite(rproj)
        rlog_valid &= np.isfinite(rlog.real) & np.isfinite(rlog.imag)

        out_jets: dict[str, np.ndarray] | None = None
        if compute_jet:
            out_jets = {}
            for v in jet_vars:
                if rsort == Sort.SHEET:
                    out_jets[v] = rproj * jw_tbl[v][root]
                elif rsort == Sort.FLAT:
                    out_jets[v] = jw_tbl[v][root]
                else:
                    ew = np.exp(rw)
                    out_jets[v] = ew * (rr * jw_tbl[v][root] + jr_tbl[v][root])

    return VecEvalResult(
        sort=rsort,
        w=rw,
        r=rr,
        proj=rproj,
        log_v=rlog,
        log_valid=rlog_valid,
        valid=valid,
        in_rhp_chamber=in_rhp,
        off_cut=off_cut,
        min_re_r=min_re_r,
        jets=out_jets,
    )


# ------------------------------------------------------------------ Arbitrary-Precision mpmath Oracle

def eval_dag_mp(
    dag: TypedDag,
    root: int,
    env: Mapping[str, tuple[object, Sort]],
    *,
    dps: int = 120,
    compute_jet: bool = False,
    jet_vars: Sequence[str] = ("x", "y"),
) -> dict[str, object]:
    """Arbitrary-precision ``mpmath`` FSQ + root-log + optional Jet oracle."""
    import mpmath as mp

    order = dag.topo_order(root)

    def _mp_plog(z: mp.mpc) -> mp.mpc:
        if z == 0:
            raise ZeroDivisionError("mp log(0)")
        if mp.im(z) == 0 and mp.re(z) < 0:
            return mp.mpc(mp.log(-mp.re(z)), mp.pi)
        return mp.log(z)

    with mp.workdps(dps):
        w_tbl: dict[int, mp.mpc] = {}
        r_tbl: dict[int, mp.mpc] = {}
        jw_tbl: dict[str, dict[int, mp.mpc]] = {v: {} for v in jet_vars} if compute_jet else {}
        jr_tbl: dict[str, dict[int, mp.mpc]] = {v: {} for v in jet_vars} if compute_jet else {}
        in_rhp = True
        zero = mp.mpc(0)
        one = mp.mpc(1)

        def _mp_bal_q(a0_w, a0_r, a1_w, a1_r, sgn, a0_jw, a0_jr, a1_jw, a1_jr):
            diff = a1_w - a0_w
            t = max(mp.mpf(0), mp.re(diff))
            emt = mp.exp(-t)
            edt = mp.exp(diff - t)
            wo = a0_w + t
            ro = emt * a0_r + sgn * edt * a1_r
            if not compute_jet:
                return wo, ro, None, None
            ojw = {v: a0_jw[v] for v in jet_vars}
            ojr = {v: emt * a0_jr[v] + sgn * edt * (a1_jr[v] + a1_r * (a1_jw[v] - a0_jw[v])) for v in jet_vars}
            return wo, ro, ojw, ojr

        for nid in order:
            nd = dag.nodes[nid]
            op = nd.op
            if op == "ONE":
                w_tbl[nid] = zero; r_tbl[nid] = one
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zero
            elif op == "I_UNIT":
                w_tbl[nid] = mp.mpc(0, mp.pi / 2); r_tbl[nid] = one
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zero
            elif op == "NEG_ONE":
                w_tbl[nid] = mp.mpc(0, mp.pi); r_tbl[nid] = one
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zero
            elif op == "E_S":
                w_tbl[nid] = one; r_tbl[nid] = one
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zero
            elif op == "ZERO":
                w_tbl[nid] = zero; r_tbl[nid] = one
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zero
            elif op == "PI_F":
                w_tbl[nid] = mp.mpc(mp.pi); r_tbl[nid] = one
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zero
            elif op == "CONST_INT":
                w_tbl[nid] = mp.mpc(int(nd.param)); r_tbl[nid] = one
                if compute_jet:
                    for v in jet_vars: jw_tbl[v][nid] = zero
            elif op in ("VAR_S", "VAR_F"):
                name = str(nd.param)
                val, ev_sort = env[name]
                v_mp = mp.mpc(val)
                if op == "VAR_S":
                    if ev_sort == Sort.SHEET:
                        w_tbl[nid] = v_mp
                        if compute_jet:
                            for jv in jet_vars: jw_tbl[jv][nid] = one if jv == name else zero
                    else:
                        in_rhp = False
                        w_tbl[nid] = _mp_plog(v_mp)
                        if compute_jet:
                            inv_v = one / v_mp
                            for jv in jet_vars: jw_tbl[jv][nid] = inv_v if jv == name else zero
                else:
                    if ev_sort == Sort.FLAT:
                        w_tbl[nid] = v_mp
                        if compute_jet:
                            for jv in jet_vars: jw_tbl[jv][nid] = one if jv == name else zero
                    else:
                        ev = mp.exp(v_mp)
                        w_tbl[nid] = ev
                        if compute_jet:
                            for jv in jet_vars: jw_tbl[jv][nid] = ev if jv == name else zero
                r_tbl[nid] = one
            elif op in ("EXP", "LOG_S"):
                w_tbl[nid] = w_tbl[nd.args[0]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]]
            elif op == "MUL_S":
                w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] + jw_tbl[jv][nd.args[1]]
            elif op == "DIV_S":
                w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] - jw_tbl[jv][nd.args[1]]
            elif op == "INV_S":
                w_tbl[nid] = -w_tbl[nd.args[0]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = -jw_tbl[jv][nd.args[0]]
            elif op == "NEG_S":
                w_tbl[nid] = w_tbl[nd.args[0]] + mp.mpc(0, mp.pi); r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]]
            elif op == "SQR_S":
                w_tbl[nid] = 2 * w_tbl[nd.args[0]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = 2 * jw_tbl[jv][nd.args[0]]
            elif op == "SQRT_S":
                w_tbl[nid] = w_tbl[nd.args[0]] / 2; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] / 2
            elif op == "POW_SF":
                w, p = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                w_tbl[nid] = p * w; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[1]] * w + p * jw_tbl[jv][nd.args[0]]
            elif op == "DECK":
                w_tbl[nid] = w_tbl[nd.args[0]] + mp.mpc(0, 2 * mp.pi * int(nd.param)); r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]]
            elif op == "ADD_F":
                w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] + jw_tbl[jv][nd.args[1]]
            elif op == "SUB_F":
                w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] - jw_tbl[jv][nd.args[1]]
            elif op == "NEG_F":
                w_tbl[nid] = -w_tbl[nd.args[0]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = -jw_tbl[jv][nd.args[0]]
            elif op == "MUL_F":
                a, b = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                w_tbl[nid] = a * b; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] * b + a * jw_tbl[jv][nd.args[1]]
            elif op == "DIV_F":
                a, b = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                w_tbl[nid] = a / b; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars:
                        jw_tbl[jv][nid] = (jw_tbl[jv][nd.args[0]] * b - a * jw_tbl[jv][nd.args[1]]) / (b * b)
            elif op == "INV_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = one / a; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = -jw_tbl[jv][nd.args[0]] / (a * a)
            elif op == "SQR_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = a * a; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = 2 * a * jw_tbl[jv][nd.args[0]]
            elif op == "EXPM1_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = mp.expm1(a); r_tbl[nid] = one
                if compute_jet:
                    ea = mp.exp(a)
                    for jv in jet_vars: jw_tbl[jv][nid] = ea * jw_tbl[jv][nd.args[0]]
            elif op == "SIN_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = mp.sin(a); r_tbl[nid] = one
                if compute_jet:
                    ca = mp.cos(a)
                    for jv in jet_vars: jw_tbl[jv][nid] = ca * jw_tbl[jv][nd.args[0]]
            elif op == "COS_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = mp.cos(a); r_tbl[nid] = one
                if compute_jet:
                    nsa = -mp.sin(a)
                    for jv in jet_vars: jw_tbl[jv][nid] = nsa * jw_tbl[jv][nd.args[0]]
            elif op == "TAN_F":
                a = w_tbl[nd.args[0]]; ca = mp.cos(a); w_tbl[nid] = mp.sin(a) / ca; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] / (ca * ca)
            elif op == "SINH_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = mp.sinh(a); r_tbl[nid] = one
                if compute_jet:
                    cha = mp.cosh(a)
                    for jv in jet_vars: jw_tbl[jv][nid] = cha * jw_tbl[jv][nd.args[0]]
            elif op == "COSH_F":
                a = w_tbl[nd.args[0]]; w_tbl[nid] = mp.cosh(a); r_tbl[nid] = one
                if compute_jet:
                    sha = mp.sinh(a)
                    for jv in jet_vars: jw_tbl[jv][nid] = sha * jw_tbl[jv][nd.args[0]]
            elif op == "TANH_F":
                a = w_tbl[nd.args[0]]; cha = mp.cosh(a); w_tbl[nid] = mp.tanh(a); r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] / (cha * cha)
            elif op == "PROJ_S":
                ew = mp.exp(w_tbl[nd.args[0]]); w_tbl[nid] = ew; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = ew * jw_tbl[jv][nd.args[0]]
            elif op == "EML_FS":
                ea = mp.exp(w_tbl[nd.args[0]]); w_tbl[nid] = ea - w_tbl[nd.args[1]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = ea * jw_tbl[jv][nd.args[0]] - jw_tbl[jv][nd.args[1]]
            elif op == "PROMOTE_SQ":
                w_tbl[nid] = w_tbl[nd.args[0]]; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]]; jr_tbl[jv][nid] = zero
            elif op == "PROMOTE_FQ":
                w_tbl[nid] = zero; r_tbl[nid] = w_tbl[nd.args[0]]
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = zero; jr_tbl[jv][nid] = jw_tbl[jv][nd.args[0]]
            elif op == "NEG_Q":
                w_tbl[nid] = w_tbl[nd.args[0]]; r_tbl[nid] = -r_tbl[nd.args[0]]
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]]; jr_tbl[jv][nid] = -jr_tbl[jv][nd.args[0]]
            elif op == "INV_Q":
                rq = r_tbl[nd.args[0]]; w_tbl[nid] = -w_tbl[nd.args[0]]; r_tbl[nid] = one / rq
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = -jw_tbl[jv][nd.args[0]]; jr_tbl[jv][nid] = -jr_tbl[jv][nd.args[0]] / (rq * rq)
            elif op == "DECK_Q":
                w_tbl[nid] = w_tbl[nd.args[0]] + mp.mpc(0, 2 * mp.pi * int(nd.param)); r_tbl[nid] = r_tbl[nd.args[0]]
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]]; jr_tbl[jv][nid] = jr_tbl[jv][nd.args[0]]
            elif op == "POW_Q_INT":
                k = int(nd.param); rq = r_tbl[nd.args[0]]
                w_tbl[nid] = k * w_tbl[nd.args[0]]; r_tbl[nid] = rq ** k
                if compute_jet:
                    for jv in jet_vars:
                        jw_tbl[jv][nid] = k * jw_tbl[jv][nd.args[0]]
                        jr_tbl[jv][nid] = zero if k == 0 else k * (rq ** (k - 1)) * jr_tbl[jv][nd.args[0]]
            elif op == "MUL_SQ":
                w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = r_tbl[nd.args[1]]
                if compute_jet:
                    for jv in jet_vars:
                        jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] + jw_tbl[jv][nd.args[1]]
                        jr_tbl[jv][nid] = jr_tbl[jv][nd.args[1]]
            elif op == "DIV_SQ":
                rq = r_tbl[nd.args[1]]; w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = one / rq
                if compute_jet:
                    for jv in jet_vars:
                        jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] - jw_tbl[jv][nd.args[1]]
                        jr_tbl[jv][nid] = -jr_tbl[jv][nd.args[1]] / (rq * rq)
            elif op == "MUL_QQ":
                r1, r2 = r_tbl[nd.args[0]], r_tbl[nd.args[1]]
                w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = r1 * r2
                if compute_jet:
                    for jv in jet_vars:
                        jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] + jw_tbl[jv][nd.args[1]]
                        jr_tbl[jv][nid] = jr_tbl[jv][nd.args[0]] * r2 + r1 * jr_tbl[jv][nd.args[1]]
            elif op == "DIV_QQ":
                r1, r2 = r_tbl[nd.args[0]], r_tbl[nd.args[1]]
                w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = r1 / r2
                if compute_jet:
                    for jv in jet_vars:
                        jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] - jw_tbl[jv][nd.args[1]]
                        jr_tbl[jv][nid] = (jr_tbl[jv][nd.args[0]] * r2 - r1 * jr_tbl[jv][nd.args[1]]) / (r2 * r2)
            elif op in ("ADD_SS_Q", "SUB_SS_Q"):
                sgn = 1 if op == "ADD_SS_Q" else -1
                a0, a1 = nd.args
                wo, ro, ojw, ojr = _mp_bal_q(
                    w_tbl[a0], one, w_tbl[a1], one, sgn,
                    {v: jw_tbl[v][a0] for v in jet_vars} if compute_jet else None,
                    {v: zero for v in jet_vars} if compute_jet else None,
                    {v: jw_tbl[v][a1] for v in jet_vars} if compute_jet else None,
                    {v: zero for v in jet_vars} if compute_jet else None,
                )
                w_tbl[nid] = wo; r_tbl[nid] = ro
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = ojw[jv]; jr_tbl[jv][nid] = ojr[jv]
            elif op in ("ADD_QQ", "SUB_QQ"):
                sgn = 1 if op == "ADD_QQ" else -1
                a0, a1 = nd.args
                wo, ro, ojw, ojr = _mp_bal_q(
                    w_tbl[a0], r_tbl[a0], w_tbl[a1], r_tbl[a1], sgn,
                    {v: jw_tbl[v][a0] for v in jet_vars} if compute_jet else None,
                    {v: jr_tbl[v][a0] for v in jet_vars} if compute_jet else None,
                    {v: jw_tbl[v][a1] for v in jet_vars} if compute_jet else None,
                    {v: jr_tbl[v][a1] for v in jet_vars} if compute_jet else None,
                )
                w_tbl[nid] = wo; r_tbl[nid] = ro
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = ojw[jv]; jr_tbl[jv][nid] = ojr[jv]
            elif op == "EML_FQ":
                a0, a1 = nd.args
                wo, ro, ojw, ojr = _mp_bal_q(
                    w_tbl[a0], one, zero, w_tbl[a1], -1,
                    {v: jw_tbl[v][a0] for v in jet_vars} if compute_jet else None,
                    {v: zero for v in jet_vars} if compute_jet else None,
                    {v: zero for v in jet_vars} if compute_jet else None,
                    {v: jw_tbl[v][a1] for v in jet_vars} if compute_jet else None,
                )
                w_tbl[nid] = wo; r_tbl[nid] = ro
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = ojw[jv]; jr_tbl[jv][nid] = ojr[jv]
            elif op == "LSE_S":
                in_rhp = False
                w1, w2 = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
                c1 = mp.re(w1) >= mp.re(w2)
                wd, wm = (w1, w2) if c1 else (w2, w1)
                ed = mp.exp(wm - wd)
                w_tbl[nid] = wd; r_tbl[nid] = 1 + ed
                if compute_jet:
                    for jv in jet_vars:
                        jd = jw_tbl[jv][nd.args[0]] if c1 else jw_tbl[jv][nd.args[1]]
                        jm = jw_tbl[jv][nd.args[1]] if c1 else jw_tbl[jv][nd.args[0]]
                        jw_tbl[jv][nid] = jd; jr_tbl[jv][nid] = ed * (jm - jd)
            elif op == "PROJ_Q":
                ew = mp.exp(w_tbl[nd.args[0]]); rv = r_tbl[nd.args[0]]
                w_tbl[nid] = ew * rv; r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars:
                        jw_tbl[jv][nid] = ew * (rv * jw_tbl[jv][nd.args[0]] + jr_tbl[jv][nd.args[0]])
            elif op == "LOG_Q":
                wq, rq = w_tbl[nd.args[0]], r_tbl[nd.args[0]]
                if mp.re(rq) <= 0:
                    in_rhp = False
                w_tbl[nid] = wq + _mp_plog(rq); r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] + jr_tbl[jv][nd.args[0]] / rq
            elif op == "LOG_F":
                z = w_tbl[nd.args[0]]; in_rhp = False
                w_tbl[nid] = _mp_plog(z); r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] / z
            elif op == "LOG1P_F":
                z = w_tbl[nd.args[0]]; zp1 = one + z
                if mp.re(zp1) <= 0:
                    in_rhp = False
                w_tbl[nid] = _mp_plog(zp1); r_tbl[nid] = one
                if compute_jet:
                    for jv in jet_vars: jw_tbl[jv][nid] = jw_tbl[jv][nd.args[0]] / zp1
            else:
                raise ValueError(f"Unhandled op {op!r}")

        rsort = dag.nodes[root].sort
        if rsort == Sort.SHEET:
            proj = mp.exp(w_tbl[root])
            rlog = w_tbl[root]
        elif rsort == Sort.FLAT:
            proj = w_tbl[root]
            rlog = _mp_plog(proj) if proj != 0 else None
        else:
            proj = mp.exp(w_tbl[root]) * r_tbl[root]
            rlog = (w_tbl[root] + _mp_plog(r_tbl[root])) if r_tbl[root] != 0 else None

        out: dict[str, object] = {"proj": proj, "log": rlog, "sort": rsort, "in_rhp": in_rhp}
        if compute_jet:
            out_j: dict[str, object] = {}
            for jv in jet_vars:
                if rsort == Sort.SHEET:
                    out_j[jv] = proj * jw_tbl[jv][root]
                elif rsort == Sort.FLAT:
                    out_j[jv] = jw_tbl[jv][root]
                else:
                    ew = mp.exp(w_tbl[root])
                    out_j[jv] = ew * (r_tbl[root] * jw_tbl[jv][root] + jr_tbl[jv][root])
            out["jets"] = out_j
        return out


# ------------------------------------------------------------------ Homotopy Path-Lifted Germ Evaluator (P)

@dataclass
class PathEvalResult:
    values: list[FSQVal]
    proj_values: list[complex]
    monodromy_delta: complex
    max_step_phase: float
    chords_exclude_zero: bool      # True iff every consecutive sample pair satisfies |z1-z0| < |z1+z0| (chord avoids 0 & |dtheta| < pi/2)
    certified_subdivision: bool    # True ONLY from eval_dag_path_certified after adaptive midpoint checks!
    cut_site_windings: dict[int, float]
    subdivisions_used: int = 0


def _eval_path_step_state(
    dag: TypedDag,
    order: list[int],
    env: Mapping[str, tuple[complex, Sort]],
    prev_log: dict[int, complex],
    prev_arg: dict[int, complex],
) -> tuple[dict[int, complex], dict[int, complex], dict[int, complex], dict[int, complex], float, bool]:
    """Evaluate one step of a path, returning ``(w_tbl, r_tbl, new_log, new_arg, step_max_dtheta, step_chords_ok)``."""
    w_tbl: dict[int, complex] = {}
    r_tbl: dict[int, complex] = {}
    new_log: dict[int, complex] = {}
    new_arg: dict[int, complex] = {}
    step_max_dtheta = 0.0
    step_chords_ok = True

    def _unwrap(nid: int, arg: complex) -> complex:
        nonlocal step_max_dtheta, step_chords_ok
        if arg == 0:
            raise ZeroDivisionError(f"Path hit singularity 0 at node {nid}")
        new_arg[nid] = arg
        if nid not in prev_log:
            lg = _principal_log_scalar(arg)
        else:
            z_prev = prev_arg[nid]
            # Chord zero-exclusion check: ball centered at midpoint with radius |arg - z_prev|/2
            # strictly excludes 0 iff |arg + z_prev| > |arg - z_prev| (implies |dtheta| < pi/2!).
            if abs(arg + z_prev) <= abs(arg - z_prev):
                step_chords_ok = False
            lg_prev = prev_log[nid]
            dtheta = cmath.phase(arg / z_prev)
            step_max_dtheta = max(step_max_dtheta, abs(dtheta))
            lg = complex(math.log(abs(arg)), lg_prev.imag + dtheta)
        new_log[nid] = lg
        return lg

    def _bal_q_scalar(w1: complex, r1: complex, w2: complex, r2: complex, sgn: float) -> tuple[complex, complex]:
        diff = w2 - w1
        t = max(0.0, diff.real)
        return w1 + t, math.exp(-t) * r1 + sgn * cmath.exp(diff - t) * r2

    for nid in order:
        nd = dag.nodes[nid]
        op = nd.op
        if op == "ONE": w_tbl[nid] = 0j; r_tbl[nid] = 1 + 0j
        elif op == "I_UNIT": w_tbl[nid] = 1j * (math.pi / 2.0); r_tbl[nid] = 1 + 0j
        elif op == "NEG_ONE": w_tbl[nid] = 1j * math.pi; r_tbl[nid] = 1 + 0j
        elif op == "E_S": w_tbl[nid] = 1 + 0j; r_tbl[nid] = 1 + 0j
        elif op == "ZERO": w_tbl[nid] = 0j; r_tbl[nid] = 1 + 0j
        elif op == "PI_F": w_tbl[nid] = math.pi + 0j; r_tbl[nid] = 1 + 0j
        elif op == "CONST_INT": w_tbl[nid] = complex(int(nd.param)); r_tbl[nid] = 1 + 0j
        elif op in ("VAR_S", "VAR_F"):
            val, ev_sort = env[str(nd.param)]
            val = complex(val)
            if op == "VAR_S":
                # Fixes Claude H3/W13: unwrap VAR_S when driven by a Flat path!
                w_tbl[nid] = val if ev_sort == Sort.SHEET else _unwrap(nid, val)
            else:
                w_tbl[nid] = val if ev_sort == Sort.FLAT else cmath.exp(val)
            r_tbl[nid] = 1 + 0j
        elif op in ("EXP", "LOG_S"): w_tbl[nid] = w_tbl[nd.args[0]]; r_tbl[nid] = 1 + 0j
        elif op == "MUL_S": w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = 1 + 0j
        elif op == "DIV_S": w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = 1 + 0j
        elif op == "INV_S": w_tbl[nid] = -w_tbl[nd.args[0]]; r_tbl[nid] = 1 + 0j
        elif op == "NEG_S": w_tbl[nid] = w_tbl[nd.args[0]] + 1j * math.pi; r_tbl[nid] = 1 + 0j
        elif op == "SQR_S": w_tbl[nid] = 2.0 * w_tbl[nd.args[0]]; r_tbl[nid] = 1 + 0j
        elif op == "SQRT_S": w_tbl[nid] = 0.5 * w_tbl[nd.args[0]]; r_tbl[nid] = 1 + 0j
        elif op == "POW_SF": w_tbl[nid] = w_tbl[nd.args[1]] * w_tbl[nd.args[0]]; r_tbl[nid] = 1 + 0j
        elif op == "DECK": w_tbl[nid] = w_tbl[nd.args[0]] + 1j * (TWO_PI * int(nd.param)); r_tbl[nid] = 1 + 0j
        elif op == "ADD_F": w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = 1 + 0j
        elif op == "SUB_F": w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = 1 + 0j
        elif op == "NEG_F": w_tbl[nid] = -w_tbl[nd.args[0]]; r_tbl[nid] = 1 + 0j
        elif op == "MUL_F": w_tbl[nid] = w_tbl[nd.args[0]] * w_tbl[nd.args[1]]; r_tbl[nid] = 1 + 0j
        elif op == "DIV_F": w_tbl[nid] = w_tbl[nd.args[0]] / w_tbl[nd.args[1]]; r_tbl[nid] = 1 + 0j
        elif op == "INV_F": w_tbl[nid] = 1.0 / w_tbl[nd.args[0]]; r_tbl[nid] = 1 + 0j
        elif op == "SQR_F": a = w_tbl[nd.args[0]]; w_tbl[nid] = a * a; r_tbl[nid] = 1 + 0j
        elif op == "EXPM1_F": a = w_tbl[nd.args[0]]; w_tbl[nid] = cmath.exp(a) - 1.0; r_tbl[nid] = 1 + 0j
        elif op == "SIN_F": w_tbl[nid] = cmath.sin(w_tbl[nd.args[0]]); r_tbl[nid] = 1 + 0j
        elif op == "COS_F": w_tbl[nid] = cmath.cos(w_tbl[nd.args[0]]); r_tbl[nid] = 1 + 0j
        elif op == "TAN_F": w_tbl[nid] = cmath.tan(w_tbl[nd.args[0]]); r_tbl[nid] = 1 + 0j
        elif op == "SINH_F": w_tbl[nid] = cmath.sinh(w_tbl[nd.args[0]]); r_tbl[nid] = 1 + 0j
        elif op == "COSH_F": w_tbl[nid] = cmath.cosh(w_tbl[nd.args[0]]); r_tbl[nid] = 1 + 0j
        elif op == "TANH_F": w_tbl[nid] = cmath.tanh(w_tbl[nd.args[0]]); r_tbl[nid] = 1 + 0j
        elif op == "PROJ_S": w_tbl[nid] = cmath.exp(w_tbl[nd.args[0]]); r_tbl[nid] = 1 + 0j
        elif op == "EML_FS": w_tbl[nid] = cmath.exp(w_tbl[nd.args[0]]) - w_tbl[nd.args[1]]; r_tbl[nid] = 1 + 0j
        elif op == "PROMOTE_SQ": w_tbl[nid] = w_tbl[nd.args[0]]; r_tbl[nid] = 1 + 0j
        elif op == "PROMOTE_FQ": w_tbl[nid] = 0j; r_tbl[nid] = w_tbl[nd.args[0]]
        elif op == "NEG_Q": w_tbl[nid] = w_tbl[nd.args[0]]; r_tbl[nid] = -r_tbl[nd.args[0]]
        elif op == "INV_Q": w_tbl[nid] = -w_tbl[nd.args[0]]; r_tbl[nid] = 1.0 / r_tbl[nd.args[0]]
        elif op == "DECK_Q": w_tbl[nid] = w_tbl[nd.args[0]] + 1j * (TWO_PI * int(nd.param)); r_tbl[nid] = r_tbl[nd.args[0]]
        elif op == "POW_Q_INT": k = int(nd.param); w_tbl[nid] = k * w_tbl[nd.args[0]]; r_tbl[nid] = r_tbl[nd.args[0]] ** k
        elif op == "MUL_SQ": w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = r_tbl[nd.args[1]]
        elif op == "DIV_SQ": w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = 1.0 / r_tbl[nd.args[1]]
        elif op == "MUL_QQ": w_tbl[nid] = w_tbl[nd.args[0]] + w_tbl[nd.args[1]]; r_tbl[nid] = r_tbl[nd.args[0]] * r_tbl[nd.args[1]]
        elif op == "DIV_QQ": w_tbl[nid] = w_tbl[nd.args[0]] - w_tbl[nd.args[1]]; r_tbl[nid] = r_tbl[nd.args[0]] / r_tbl[nd.args[1]]
        elif op in ("ADD_SS_Q", "SUB_SS_Q"):
            sgn = 1.0 if op == "ADD_SS_Q" else -1.0
            w_tbl[nid], r_tbl[nid] = _bal_q_scalar(w_tbl[nd.args[0]], 1 + 0j, w_tbl[nd.args[1]], 1 + 0j, sgn)
        elif op in ("ADD_QQ", "SUB_QQ"):
            sgn = 1.0 if op == "ADD_QQ" else -1.0
            a0, a1 = nd.args
            w_tbl[nid], r_tbl[nid] = _bal_q_scalar(w_tbl[a0], r_tbl[a0], w_tbl[a1], r_tbl[a1], sgn)
        elif op == "EML_FQ":
            w_tbl[nid], r_tbl[nid] = _bal_q_scalar(w_tbl[nd.args[0]], 1 + 0j, 0j, w_tbl[nd.args[1]], -1.0)
        elif op == "LSE_S":
            w1, w2 = w_tbl[nd.args[0]], w_tbl[nd.args[1]]
            wd, wm = (w1, w2) if w1.real >= w2.real else (w2, w1)
            w_tbl[nid] = wd; r_tbl[nid] = 1.0 + cmath.exp(wm - wd)
        elif op == "PROJ_Q": w_tbl[nid] = cmath.exp(w_tbl[nd.args[0]]) * r_tbl[nd.args[0]]; r_tbl[nid] = 1 + 0j
        elif op == "LOG_Q":
            lg = _unwrap(nid, r_tbl[nd.args[0]])
            w_tbl[nid] = w_tbl[nd.args[0]] + lg; r_tbl[nid] = 1 + 0j
        elif op == "LOG_F":
            w_tbl[nid] = _unwrap(nid, w_tbl[nd.args[0]]); r_tbl[nid] = 1 + 0j
        elif op == "LOG1P_F":
            w_tbl[nid] = _unwrap(nid, 1.0 + w_tbl[nd.args[0]]); r_tbl[nid] = 1 + 0j
        else:
            raise ValueError(f"Unhandled op {op!r}")

    return w_tbl, r_tbl, new_log, new_arg, step_max_dtheta, step_chords_ok


def eval_dag_path(
    dag: TypedDag,
    root: int,
    path_envs: Sequence[Mapping[str, tuple[complex, Sort]]],
) -> PathEvalResult:
    """Discrete homotopy path evaluator.

    Note: discrete sampling alone cannot rule out aliasing between samples (e.g. ``x^32``
    sampled at 33 points). Use ``eval_dag_path_certified`` for adaptive subdivision and
    pole-crossing rejection.
    """
    order = dag.topo_order(root)
    prev_log: dict[int, complex] = {}
    prev_arg: dict[int, complex] = {}
    start_log: dict[int, complex] = {}
    max_dtheta = 0.0
    chords_ok = True
    out_vals: list[FSQVal] = []
    out_proj: list[complex] = []

    for env in path_envs:
        w_tbl, r_tbl, new_log, new_arg, dth, cok = _eval_path_step_state(dag, order, env, prev_log, prev_arg)
        if not start_log:
            start_log.update(new_log)
        prev_log.update(new_log)
        prev_arg.update(new_arg)
        max_dtheta = max(max_dtheta, dth)
        chords_ok &= cok
        fv = FSQVal(dag.nodes[root].sort, w_tbl[root], r_tbl[root])
        out_vals.append(fv)
        out_proj.append(fv.proj())

    windings = {nid: (prev_log[nid].imag - start_log[nid].imag) / TWO_PI for nid in prev_log}
    delta = (out_proj[-1] - out_proj[0]) if out_proj else 0j
    return PathEvalResult(
        values=out_vals,
        proj_values=out_proj,
        monodromy_delta=delta,
        max_step_phase=max_dtheta,
        chords_exclude_zero=chords_ok,
        certified_subdivision=False,
        cut_site_windings=windings,
    )


def eval_dag_path_certified(
    dag: TypedDag,
    root: int,
    env_fn: Callable[[float], Mapping[str, tuple[complex, Sort]]],
    t_grid: Sequence[float],
    *,
    max_depth: int = 12,
    phase_tol: float = 0.35,
    min_abs_pole: float = 1e-10,
) -> PathEvalResult:
    """Adaptive midpoint-subdivided homotopy path lifting (fixes Claude H2: W12 & W14!).

    On every segment ``[t0, t1]``, evaluates the midpoint ``tm = (t0 + t1)/2`` and checks
    at EVERY cut site (``LOG_Q``, ``LOG_F``, ``LOG1P_F``, ``VAR_S(flat)``):
      1. ``|z_mid| > min_abs_pole`` (pole detection!),
      2. Both half-chords strictly exclude 0 (``|z0 + zm| > 1.5*|zm - z0|`` and
         ``|zm + z1| > 1.5*|z1 - zm|``),
      3. Both half-step phase increments ``< phase_tol`` AND agreement between full-step
         and two-half-step phase changes (catches aliasing like ``x^32`` on 33 points!).
    Subdivides recursively up to ``max_depth``; raises ``ZeroDivisionError`` if the path
    hits or crosses a singularity (``W14``), or raises ``RuntimeError`` if uncertifiable.
    """
    if len(t_grid) < 2:
        raise ValueError("t_grid must have at least 2 points")
    order = dag.topo_order(root)

    # First point
    w0, r0, cur_log, cur_arg, _, _ = _eval_path_step_state(dag, order, env_fn(float(t_grid[0])), {}, {})
    start_log = dict(cur_log)
    out_vals = [FSQVal(dag.nodes[root].sort, w0[root], r0[root])]
    out_proj = [out_vals[0].proj()]
    max_dtheta = 0.0
    subdivisions = 0

    def _advance_segment(t0: float, t1: float, depth: int) -> None:
        nonlocal cur_log, cur_arg, max_dtheta, subdivisions
        tm = 0.5 * (t0 + t1)
        # Evaluate midpoint from cur_log, then t1 from midpoint, AND compare against direct t0 -> t1
        wm, rm, mid_log, mid_arg, dth_m, cok_m = _eval_path_step_state(dag, order, env_fn(tm), cur_log, cur_arg)
        w1_via_m, r1_via_m, end_log_m, end_arg_m, dth_1, cok_1 = _eval_path_step_state(dag, order, env_fn(t1), mid_log, mid_arg)
        _, _, end_log_direct, _, dth_d, cok_d = _eval_path_step_state(dag, order, env_fn(t1), cur_log, cur_arg)

        # Check pole proximity, chord zero-exclusion, phase tolerance, and aliasing consistency
        ok = cok_m and cok_1 and cok_d and (dth_m < phase_tol) and (dth_1 < phase_tol) and (dth_d < 2.0 * phase_tol)
        if ok:
            for nid in mid_arg:
                z0, zm, z1 = cur_arg[nid], mid_arg[nid], end_arg_m[nid]
                if min(abs(z0), abs(zm), abs(z1)) < min_abs_pole:
                    raise ZeroDivisionError(f"Path approached singularity 0 at node {nid} near t={tm}")
                if abs(z0 + zm) <= 1.5 * abs(zm - z0) or abs(zm + z1) <= 1.5 * abs(z1 - zm):
                    ok = False
                    break
                # Aliasing detector: direct phase vs two-half-step phase must agree closely!
                if abs(end_log_m[nid].imag - end_log_direct[nid].imag) > 0.25:
                    ok = False
                    break

        if ok:
            cur_log = end_log_m
            cur_arg = end_arg_m
            max_dtheta = max(max_dtheta, dth_m, dth_1)
            fv_m = FSQVal(dag.nodes[root].sort, wm[root], rm[root])
            fv_1 = FSQVal(dag.nodes[root].sort, w1_via_m[root], r1_via_m[root])
            out_vals.extend([fv_m, fv_1])
            out_proj.extend([fv_m.proj(), fv_1.proj()])
            return

        if depth >= max_depth:
            # Check if we are collapsing onto a pole
            for nid, zm in mid_arg.items():
                if abs(zm) < 1e-2 or not (cok_m and cok_1):
                    raise ZeroDivisionError(f"Path crossed or hit singularity at node {nid} in [{t0}, {t1}]")
            raise RuntimeError(f"Path certification failed to converge within max_depth={max_depth} on [{t0}, {t1}]")

        subdivisions += 1
        _advance_segment(t0, tm, depth + 1)
        _advance_segment(tm, t1, depth + 1)

    for i in range(len(t_grid) - 1):
        _advance_segment(float(t_grid[i]), float(t_grid[i + 1]), 0)

    windings = {nid: (cur_log[nid].imag - start_log[nid].imag) / TWO_PI for nid in cur_log}
    return PathEvalResult(
        values=out_vals,
        proj_values=out_proj,
        monodromy_delta=out_proj[-1] - out_proj[0],
        max_step_phase=max_dtheta,
        chords_exclude_zero=True,
        certified_subdivision=True,
        cut_site_windings=windings,
        subdivisions_used=subdivisions,
    )


# ------------------------------------------------------------------ Four-Way Exact Bidirectional Subgoal Inversion

@dataclass(frozen=True)
class SubgoalResult:
    status: SubgoalStatus
    sort: Sort | None = None
    w: np.ndarray | None = None
    r: np.ndarray | None = None
    err_bound: float = 0.0
    reason: str = ""


def _rel_cond_ok(a: np.ndarray, b: np.ndarray, out: np.ndarray, max_cond: float = 1e8) -> bool:
    """Reject catastrophic cancellation (fixes Claude W19 at a=40!)."""
    if not (np.all(np.isfinite(out.real)) and np.all(np.isfinite(out.imag))):
        return False
    scale = np.maximum(np.abs(a), np.abs(b))
    mag = np.maximum(np.abs(out), 1e-300)
    cond = scale / mag
    return bool(np.all(cond < max_cond))


def invert_subgoal(
    op: str,
    goal_w: np.ndarray,
    goal_r: np.ndarray,
    child_idx: int,
    known_sibling: tuple[np.ndarray, np.ndarray] | None = None,
    *,
    param: int = 0,
    tol: float = 1e-7,
) -> SubgoalResult:
    """Four-way bidirectional subgoal inverter (``EXACT | FAMILY_2PI_I | INFEASIBLE | UNKNOWN``).

    Closes all Claude C3 witnesses (W15–W19):
      * Validates ``0 <= child_idx < len(spec.arg_sorts)``.
      * Distinguishes ``INFEASIBLE`` (safe to hard-prune) from ``UNKNOWN`` (never hard-prune).
      * Checks residual feasibility on ``PROMOTE_SQ`` (``r == 1``), ``MUL_SQ`` (``r == sr``),
        ``EML_FQ`` (``goal_w == a``), ``LOG_F`` (``Im(goal) in (-pi, pi]``), ``PROJ_S`` (``goal != 0``).
      * Guards ``EML_FS`` and ``EML_FQ`` against float64 catastrophic cancellation (W19).
      * Properly marks non-injective slots (``PROJ_S``, ``SUB_SS_Q`` slot 1, ``EML_FS`` slot 0)
        as ``FAMILY_2PI_I`` rather than falsely claiming ``EXACT``.
    """
    if op not in PRIMITIVE_SPECS:
        return SubgoalResult(SubgoalStatus.UNKNOWN, reason=f"unknown op {op!r}")
    spec = PRIMITIVE_SPECS[op]
    if not (0 <= child_idx < len(spec.arg_sorts)):
        raise IndexError(f"child_idx={child_idx} out of range for {op} (arity {len(spec.arg_sorts)})")

    gw = np.asarray(goal_w, dtype=np.complex128)
    gr = np.asarray(goal_r, dtype=np.complex128)
    ones = np.ones_like(gw)
    target_sort = spec.arg_sorts[child_idx]

    with np.errstate(all="ignore"):
        # Unary ops
        if op == "EXP":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, gw, ones, err_bound=0.0)
        if op == "LOG_S":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, gw, ones, err_bound=0.0)
        if op == "INV_S":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, -gw, ones, err_bound=0.0)
        if op == "NEG_S":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, gw - 1j * math.pi, ones, err_bound=1e-15)
        if op == "SQR_S":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, 0.5 * gw, ones, err_bound=1e-15)
        if op == "SQRT_S":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, 2.0 * gw, ones, err_bound=1e-15)
        if op == "DECK":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, gw - 1j * (TWO_PI * int(param)), ones, err_bound=1e-14)
        if op == "NEG_F":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, -gw, ones, err_bound=0.0)
        if op == "INV_F":
            if np.any(np.abs(gw) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="1/a cannot be 0")
            if np.any(np.abs(gw) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="near-zero goal in INV_F")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, 1.0 / gw, ones, err_bound=1e-14)
        if op == "PROMOTE_SQ":
            # Scaled(w, 1) requires goal_r == 1 (fixes W17!)
            if not np.all(np.abs(gr - 1.0) <= tol * np.maximum(1.0, np.abs(gr))):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="PROMOTE_SQ requires residual r == 1")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, gw, ones, err_bound=0.0)
        if op == "PROMOTE_FQ":
            if not np.all(np.abs(gw) <= tol):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="PROMOTE_FQ requires w == 0")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, gr, ones, err_bound=0.0)
        if op == "NEG_Q":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SCALED, gw, -gr, err_bound=0.0)
        if op == "INV_Q":
            if np.any(np.abs(gr) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="1/r cannot be 0")
            if np.any(np.abs(gr) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="near-zero residual in INV_Q")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SCALED, -gw, 1.0 / gr, err_bound=1e-14)
        if op == "DECK_Q":
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SCALED, gw - 1j * (TWO_PI * int(param)), gr, err_bound=1e-14)
        if op == "PROJ_S":
            if np.any(np.abs(gw) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="exp(w) cannot be 0")
            if np.any(np.abs(gw) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="near-zero goal in PROJ_S")
            return SubgoalResult(SubgoalStatus.FAMILY_2PI_I, Sort.SHEET, _principal_log_vec(gw), ones, reason="w = log(g) + 2*pi*i*k")
        if op == "LOG_F":
            # Principal Log(z) has Im in (-pi, pi]; outside that strip is INFEASIBLE (sound prune!)
            if np.any((gw.imag <= -math.pi - tol) | (gw.imag > math.pi + tol)):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="LOG_F output Im must lie in (-pi, pi]")
            ez = np.exp(gw)
            if not (np.all(np.isfinite(ez.real)) and np.all(np.isfinite(ez.imag))):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="overflow in exp(goal)")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, ez, ones, err_bound=1e-14)
        if op == "LOG1P_F":
            if np.any((gw.imag <= -math.pi - tol) | (gw.imag > math.pi + tol)):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="LOG1P_F output Im must lie in (-pi, pi]")
            ez = np.exp(gw) - 1.0
            if not (np.all(np.isfinite(ez.real)) and np.all(np.isfinite(ez.imag))):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="overflow in expm1(goal)")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, ez, ones, err_bound=1e-14)
        if op == "EXPM1_F":
            zp1 = gw + 1.0
            if np.any(np.abs(zp1) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="exp(a) - 1 cannot equal -1")
            if np.any(np.abs(zp1) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="near-zero in EXPM1_F inverse")
            return SubgoalResult(SubgoalStatus.FAMILY_2PI_I, Sort.FLAT, _principal_log_vec(zp1), ones, reason="a = log(g+1) + 2*pi*i*k")

        # Binary ops require known sibling
        if known_sibling is None:
            return SubgoalResult(SubgoalStatus.UNKNOWN, reason="missing known_sibling")
        sw = np.asarray(known_sibling[0], dtype=np.complex128)
        sr = np.asarray(known_sibling[1], dtype=np.complex128)

        if op == "MUL_S":
            out = gw - sw
            if not _rel_cond_ok(gw, sw, out):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="cancellation in MUL_S")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, out, ones, err_bound=1e-13)
        if op == "DIV_S":
            out = (gw + sw) if child_idx == 0 else (sw - gw)
            if not _rel_cond_ok(gw, sw, out):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="cancellation in DIV_S")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, out, ones, err_bound=1e-13)
        if op == "POW_SF":
            if np.any(np.abs(sw) == 0):
                if np.any(np.abs(gw) > tol):
                    return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="0 * x != nonzero goal")
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="0 * x = 0 underdetermined")
            if np.any(np.abs(sw) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="near-zero divisor in POW_SF")
            return SubgoalResult(SubgoalStatus.EXACT, target_sort, gw / sw, ones, err_bound=1e-13)
        if op == "ADD_F":
            out = gw - sw
            if not _rel_cond_ok(gw, sw, out):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="cancellation in ADD_F")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, out, ones, err_bound=1e-13)
        if op == "SUB_F":
            out = (gw + sw) if child_idx == 0 else (sw - gw)
            if not _rel_cond_ok(gw, sw, out):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="cancellation in SUB_F")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, out, ones, err_bound=1e-13)
        if op == "MUL_F":
            if np.any(np.abs(sw) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE if np.any(np.abs(gw) > tol) else SubgoalStatus.UNKNOWN)
            if np.any(np.abs(sw) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="near-zero divisor in MUL_F")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, gw / sw, ones, err_bound=1e-13)
        if op == "DIV_F":
            if child_idx == 0:
                return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, gw * sw, ones, err_bound=1e-13)
            if np.any(np.abs(gw) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE if np.any(np.abs(sw) > tol) else SubgoalStatus.UNKNOWN)
            if np.any(np.abs(gw) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="near-zero goal in DIV_F slot 1")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, sw / gw, ones, err_bound=1e-13)
        if op == "EML_FS":
            if child_idx == 0:
                # exp(a) - w = g => exp(a) = g + w => a = log(g + w) + 2*pi*i*k
                rhs = gw + sw
                if np.any(np.abs(rhs) == 0):
                    return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="exp(a) cannot be 0")
                if not _rel_cond_ok(gw, sw, rhs):
                    return SubgoalResult(SubgoalStatus.UNKNOWN, reason="cancellation in EML_FS left")
                return SubgoalResult(SubgoalStatus.FAMILY_2PI_I, Sort.FLAT, _principal_log_vec(rhs), ones)
            # child_idx == 1: w = exp(a) - g (with cancellation guard fixing W19!)
            ea = np.exp(sw)
            out = ea - gw
            if not _rel_cond_ok(ea, gw, out):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="float64 cancellation in EML_FS right (exp(a)-g)")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, out, ones, err_bound=1e-12)
        if op == "MUL_SQ":
            if child_idx == 0:
                # Scaled(w1 + w2, r2) == (gw, gr) requires gr == r2 (fixes W17!)
                if not np.all(np.abs(gr - sr) <= tol * np.maximum(1.0, np.maximum(np.abs(gr), np.abs(sr)))):
                    return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="MUL_SQ slot 0 requires goal_r == sibling_r")
                out = gw - sw
                if not _rel_cond_ok(gw, sw, out):
                    return SubgoalResult(SubgoalStatus.UNKNOWN, reason="cancellation in MUL_SQ slot 0")
                return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, out, ones, err_bound=1e-13)
            out = gw - sw
            if not _rel_cond_ok(gw, sw, out):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="cancellation in MUL_SQ slot 1")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SCALED, out, gr, err_bound=1e-13)
        if op == "DIV_SQ":
            if child_idx == 0:
                if np.any(np.abs(sr) < 1e-12):
                    return SubgoalResult(SubgoalStatus.UNKNOWN)
                inv_sr = 1.0 / sr
                if not np.all(np.abs(gr - inv_sr) <= tol * np.maximum(1.0, np.abs(inv_sr))):
                    return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="DIV_SQ slot 0 requires goal_r == 1/sibling_r")
                return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, gw + sw, ones, err_bound=1e-13)
            if np.any(np.abs(gr) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE)
            if np.any(np.abs(gr) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN)
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SCALED, sw - gw, 1.0 / gr, err_bound=1e-13)
        if op == "MUL_QQ":
            if np.any(np.abs(sr) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE if np.any(np.abs(gr) > tol) else SubgoalStatus.UNKNOWN)
            if np.any(np.abs(sr) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN)
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SCALED, gw - sw, gr / sr, err_bound=1e-13)
        if op == "DIV_QQ":
            if child_idx == 0:
                return SubgoalResult(SubgoalStatus.EXACT, Sort.SCALED, gw + sw, gr * sr, err_bound=1e-13)
            if np.any(np.abs(gr) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE if np.any(np.abs(sr) > tol) else SubgoalStatus.UNKNOWN)
            if np.any(np.abs(gr) < 1e-12):
                return SubgoalResult(SubgoalStatus.UNKNOWN)
            return SubgoalResult(SubgoalStatus.EXACT, Sort.SCALED, sw - gw, sr / gr, err_bound=1e-13)
        if op in ("ADD_SS_Q", "SUB_SS_Q"):
            sgn = 1.0 if op == "ADD_SS_Q" else -1.0
            # Note: under real-shift balancing, Im(w_out) == Im(w1), and
            # exp(w_out)*r_out == exp(w1) + sgn*exp(w2).
            if child_idx == 0:
                # Knowing w2 = sw: exp(w1) = exp(gw)*gr - sgn*exp(sw), and Im(w1) = Im(gw)!
                # Wait: because real-shift preserves Im(w1) == Im(gw), w1 is UNIQUE if feasible!
                ea = np.exp(gw) * gr
                eb = sgn * np.exp(sw)
                rhs = ea - eb
                if not _rel_cond_ok(ea, eb, rhs):
                    return SubgoalResult(SubgoalStatus.UNKNOWN, reason="overflow/cancellation in ADD/SUB_SS_Q slot 0")
                if np.any(np.abs(rhs) == 0):
                    return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="exp(w1) cannot be 0")
                # Check phase matches Im(gw) mod 2*pi!
                w1_re = np.log(np.abs(rhs))
                w1_cand = w1_re + 1j * gw.imag
                if not np.all(np.abs(np.exp(w1_cand) - rhs) <= tol * np.maximum(1.0, np.abs(rhs))):
                    return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="phase incompatible with Im(goal_w)")
                return SubgoalResult(SubgoalStatus.EXACT, Sort.SHEET, w1_cand, ones, err_bound=1e-12)
            # child_idx == 1: knowing w1 = sw: exp(w2) = sgn * (exp(gw)*gr - exp(sw)) -> FAMILY_2PI_I!
            if not np.all(np.abs(gw.imag - sw.imag) <= tol):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="Im(goal_w) must equal Im(w1)")
            t = gw.real - sw.real
            # exp(w2 - w1) = sgn * (exp(t)*gr - 1)
            rhs = sgn * (np.exp(t) * gr - 1.0)
            if np.any(np.abs(rhs) == 0):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="exp(w2) cannot be 0 (residual == 1)")
            if not _rel_cond_ok(np.exp(t) * gr, ones, rhs):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="overflow/cancellation in ADD/SUB_SS_Q slot 1")
            return SubgoalResult(SubgoalStatus.FAMILY_2PI_I, Sort.SHEET, sw + _principal_log_vec(rhs), ones, reason="w2 determined mod 2*pi*i")
        if op == "EML_FQ":
            # Balanced Q(a, 1) - Q(0, b) has Im(w_out) == Im(a) and proj == exp(a) - b.
            if child_idx == 0:
                ea = np.exp(gw) * gr
                rhs = ea + sw
                if not _rel_cond_ok(ea, sw, rhs):
                    return SubgoalResult(SubgoalStatus.UNKNOWN, reason="overflow/cancellation in EML_FQ slot 0")
                if np.any(np.abs(rhs) == 0):
                    return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="exp(a) cannot be 0")
                a_cand = np.log(np.abs(rhs)) + 1j * gw.imag
                if not np.all(np.abs(np.exp(a_cand) - rhs) <= tol * np.maximum(1.0, np.abs(rhs))):
                    return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="phase incompatible with Im(goal_w)")
                return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, a_cand, ones, err_bound=1e-12)
            # child_idx == 1: requires Im(goal_w) == Im(a) (fixes W18!) and guards cancellation (W19!)
            if not np.all(np.abs(gw.imag - sw.imag) <= tol):
                return SubgoalResult(SubgoalStatus.INFEASIBLE, reason="EML_FQ slot 1 requires Im(goal_w) == Im(a)")
            ea = np.exp(sw)
            ep = np.exp(gw) * gr
            out = ea - ep
            if not _rel_cond_ok(ea, ep, out):
                return SubgoalResult(SubgoalStatus.UNKNOWN, reason="overflow/cancellation in EML_FQ slot 1")
            return SubgoalResult(SubgoalStatus.EXACT, Sort.FLAT, out, ones, err_bound=1e-12)

    return SubgoalResult(SubgoalStatus.UNKNOWN, reason=f"inverse not implemented for {op}")


# ------------------------------------------------------------------ High-Precision Confirmed Law Verifier (C1 + C2 + M4 + M5)

def _partition_probes_by_sorts(
    probes: Sequence[Mapping[str, Lifted]],
) -> list[tuple[list[Mapping[str, Lifted]], dict[str, Sort]]]:
    """Group probes by their exact per-variable ``(x, y, z)`` Sheet/Flat signature (supports mixed!)."""
    groups: dict[tuple[Sort, ...], list[Mapping[str, Lifted]]] = {}
    keys_ref: list[str] | None = None
    for p in probes:
        ks = sorted(p.keys())
        if keys_ref is None:
            keys_ref = ks
        sig = tuple(Sort.SHEET if p[k].is_sheet else Sort.FLAT for k in keys_ref)
        groups.setdefault(sig, []).append(p)
    out = []
    if keys_ref is None:
        return out
    for sig, batch in groups.items():
        out.append((batch, dict(zip(keys_ref, sig))))
    return out


def verify_law_fsq_and_jet(
    lhs: Node,
    rhs: Node,
    probes: Sequence[Mapping[str, Lifted]],
    *,
    use_scaled: bool = True,
    rtol: float = 1e-7,
    atol: float = 1e-9,
    mp_confirm_samples: int = 4,
    mp_confirm_dps: int = 120,
    mp_escalate_dps: int = 350,
    min_valid_probes: int = 4,
) -> dict[str, object]:
    """Verify ``lhs = rhs`` under FSQ + Jet semantics with mandatory high-precision confirmation.

    Closes Claude C1, C2, M4, M5:
      * Confirms EVERY float-accepted law in ``mpmath`` on ``mp_confirm_samples`` probes
        (eliminating W1 absorption false positives like ``K*x - log x = K*x``!).
      * Checks BOTH projections (``proj_verdict``) AND root logs (``log_verdict``),
        labeling rewrite safety as ``CONGRUENT`` vs ``ROOT_OR_EXP_ONLY`` (closing C2/W2!).
      * Returns explicit tri-state ``PASS | FAIL | UNKNOWN`` (never swallows mp exceptions!).
      * Supports arbitrary mixed Sheet/Flat probe environments.
    """
    import mpmath as mp

    batches = _partition_probes_by_sorts(probes)
    total_valid = 0
    total_log_valid = 0
    proj_exact = 0
    log_exact = 0
    jet_exact = 0
    all_in_rhp = True
    all_off_cut = True

    proj_cx = None
    log_cx = None
    jet_cx = None
    had_uncertain = False
    mp_confirm_checked = 0

    def _mp_check_pair(
        dag: TypedDag, l_root: int, r_root: int,
        env_raw: Mapping[str, Lifted], vsorts: Mapping[str, Sort],
        *, need_jet: bool,
    ) -> dict[str, object]:
        env_mp = {
            k: (env_raw[k].val if vsorts[k] == Sort.SHEET else env_raw[k].proj(), vsorts[k])
            for k in vsorts if k in env_raw
        }
        prev_pdiff = None
        for dps in (mp_confirm_dps, mp_escalate_dps):
            try:
                lm = eval_dag_mp(dag, l_root, env_mp, dps=dps, compute_jet=need_jet, jet_vars=("x", "y"))
                rm = eval_dag_mp(dag, r_root, env_mp, dps=dps, compute_jet=need_jet, jet_vars=("x", "y"))
                with mp.workdps(dps):
                    lp, rp = lm["proj"], rm["proj"]
                    tol_mp = mp.mpf(10) ** -(dps // 3)
                    # Check absolute difference against tolerance (catches K*x - log x = K*x where abs diff ~ 1!)
                    p_diff = abs(lp - rp)
                    p_ok = p_diff <= tol_mp * max(mp.mpf(1), abs(lp), abs(rp))
                    # Escalate from 120 -> 350 dps BOTH on huge-scale matches AND on any disagreement
                    # (catches intermediate triple-exp cancellation like exp(exp(exp(y))) - ...!).
                    if dps == mp_confirm_dps and ((not p_ok) or max(abs(lp), abs(rp)) > mp.mpf(10) ** 8):
                        prev_pdiff = p_diff
                        continue
                    # If disagreement changed dramatically between 120 and 350 dps, precision was
                    # exhausted by intermediate tower cancellation -> UNKNOWN (never fake FAIL!).
                    if (not p_ok) and prev_pdiff is not None:
                        rel_change = abs(p_diff - prev_pdiff) / max(mp.mpf(1), p_diff, prev_pdiff)
                        if rel_change > mp.mpf("1e-6"):
                            return {"status": "OVERFLOW"}
                    # Log congruence check
                    ll, rl = lm["log"], rm["log"]
                    if ll is None or rl is None:
                        l_ok = None
                        l_shift = None
                    else:
                        ldiff = ll - rl
                        l_ok = abs(ldiff) <= tol_mp * max(mp.mpf(1), abs(ll), abs(rl))
                        l_shift = None
                        if not l_ok:
                            sh = ldiff / (2j * mp.pi)
                            ki = int(mp.nint(sh.real))
                            if abs(sh - ki) < mp.mpf(10) ** -15:
                                l_shift = ki
                    j_ok = True
                    if need_jet:
                        for jv in ("x", "y"):
                            lj, rj = lm["jets"][jv], rm["jets"][jv]
                            if abs(lj - rj) > tol_mp * max(mp.mpf(1), abs(lj), abs(rj)):
                                j_ok = False
                                break
                    p_shift = None
                    if not p_ok:
                        sh = (lp - rp) / (2j * mp.pi)
                        ki = int(mp.nint(sh.real))
                        if abs(sh - ki) < mp.mpf(10) ** -15:
                            p_shift = ki
                    return {
                        "status": "OK",
                        "proj_ok": bool(p_ok),
                        "log_ok": l_ok,
                        "jet_ok": bool(j_ok),
                        "proj_diff_str": str(complex(lp - rp)) if abs(lp - rp) < mp.mpf(10) ** 100 else "large",
                        "proj_shift_2pi_i": p_shift,
                        "log_shift_2pi_i": l_shift,
                    }
            except OverflowError:
                return {"status": "OVERFLOW"}
            except ZeroDivisionError:
                return {"status": "POLE"}
            except Exception as exc:
                return {"status": "ERROR", "error": repr(exc)}
        return {"status": "OVERFLOW"}

    # Track float-passed probes for mandatory mp confirmation
    passed_candidates: list[tuple[TypedDag, int, int, Mapping[str, Lifted], dict[str, Sort]]] = []

    for batch, vsorts in batches:
        dag = TypedDag()
        l_root = lift_eml_tree_to_dag(lhs, dag, var_sorts=vsorts, use_scaled=use_scaled)[1]
        r_root = lift_eml_tree_to_dag(rhs, dag, var_sorts=vsorts, use_scaled=use_scaled)[1]
        vec_env: dict[str, tuple[np.ndarray, Sort]] = {}
        for k, s in vsorts.items():
            arr = np.array([p[k].val if s == Sort.SHEET else p[k].proj() for p in batch], dtype=np.complex128)
            vec_env[k] = (arr, s)

        lv = eval_dag_vec(dag, l_root, vec_env, compute_jet=True, jet_vars=("x", "y"))
        rv = eval_dag_vec(dag, r_root, vec_env, compute_jet=True, jet_vars=("x", "y"))

        ok_mask = lv.valid & rv.valid & (np.abs(lv.proj) < 1e12) & (np.abs(rv.proj) < 1e12)
        idxs = np.nonzero(ok_mask)[0]
        for idx in idxs:
            total_valid += 1
            if not (bool(lv.in_rhp_chamber[idx]) and bool(rv.in_rhp_chamber[idx])):
                all_in_rhp = False
            if not (bool(lv.off_cut[idx]) and bool(rv.off_cut[idx])):
                all_off_cut = False

            lp, rp = complex(lv.proj[idx]), complex(rv.proj[idx])
            v_ok = abs(lp - rp) <= atol + rtol * max(abs(lp), abs(rp))

            l_both_valid = bool(lv.log_valid[idx] and rv.log_valid[idx])
            l_ok = True
            if l_both_valid:
                total_log_valid += 1
                llv, rlv = complex(lv.log_v[idx]), complex(rv.log_v[idx])
                l_ok = abs(llv - rlv) <= atol + rtol * max(abs(llv), abs(rlv))

            assert lv.jets is not None and rv.jets is not None
            j_ok = True
            j_huge = False
            for jv in ("x", "y"):
                lj, rj = complex(lv.jets[jv][idx]), complex(rv.jets[jv][idx])
                if not (cmath.isfinite(lj) and cmath.isfinite(rj)):
                    j_ok = False
                    break
                if max(abs(lj), abs(rj)) > 1e12:
                    j_huge = True
                    j_ok = False
                    break
                if abs(lj - rj) > 1e-5 + 1e-5 * max(abs(lj), abs(rj)):
                    j_ok = False
                    break

            if v_ok and l_ok and j_ok:
                proj_exact += 1
                if l_both_valid:
                    log_exact += 1
                jet_exact += 1
                if len(passed_candidates) < mp_confirm_samples:
                    passed_candidates.append((dag, l_root, r_root, batch[idx], vsorts))
                continue

            # Mismatch or huge Jet -> confirm cleanly in mpmath (never swallow exceptions!)
            mp_res = _mp_check_pair(dag, l_root, r_root, batch[idx], vsorts, need_jet=(not j_ok or j_huge))
            if mp_res["status"] != "OK":
                had_uncertain = True
                continue
            if mp_res["proj_ok"]:
                proj_exact += 1
            elif proj_cx is None:
                proj_cx = {
                    "diff_str": mp_res["proj_diff_str"],
                    "shift_2pi_i": mp_res["proj_shift_2pi_i"],
                    "var_sorts": {k: v.value for k, v in vsorts.items()},
                }
            if l_both_valid:
                if mp_res["log_ok"] is True:
                    log_exact += 1
                elif mp_res["log_ok"] is False and log_cx is None:
                    log_cx = {
                        "shift_2pi_i": mp_res["log_shift_2pi_i"],
                        "var_sorts": {k: v.value for k, v in vsorts.items()},
                    }
            if mp_res["jet_ok"]:
                jet_exact += 1
            elif jet_cx is None:
                jet_cx = {"idx": int(idx), "var_sorts": {k: v.value for k, v in vsorts.items()}}

    # MANDATORY high-precision confirmation on accepted laws (kills W1 false positives!)
    if proj_cx is None and passed_candidates:
        for dag, l_root, r_root, env_raw, vsorts in passed_candidates:
            mp_res = _mp_check_pair(dag, l_root, r_root, env_raw, vsorts, need_jet=True)
            if mp_res["status"] != "OK":
                had_uncertain = True
                continue
            mp_confirm_checked += 1
            if not mp_res["proj_ok"] and proj_cx is None:
                proj_cx = {
                    "diff_str": mp_res["proj_diff_str"],
                    "shift_2pi_i": mp_res["proj_shift_2pi_i"],
                    "caught_by": "mp_confirm_accepted",
                }
            if mp_res["log_ok"] is False and log_cx is None:
                log_cx = {"shift_2pi_i": mp_res["log_shift_2pi_i"], "caught_by": "mp_confirm_accepted"}
            if not mp_res["jet_ok"] and jet_cx is None:
                jet_cx = {"caught_by": "mp_confirm_accepted"}

    req_valid = min(min_valid_probes, len(probes)) if len(probes) > 0 else 1

    def _verdict(cx, valid_n: int, exact_n: int, need_mp: bool) -> str:
        if cx is not None:
            return "FAIL"
        if valid_n < req_valid or had_uncertain or (need_mp and mp_confirm_checked == 0):
            return "UNKNOWN"
        return "PASS" if exact_n == valid_n else "UNKNOWN"

    proj_verdict = _verdict(proj_cx, total_valid, proj_exact, need_mp=True)
    log_verdict = "FAIL" if log_cx is not None else (
        "PASS" if (proj_verdict == "PASS" and total_log_valid > 0 and log_exact == total_log_valid) else
        ("UNKNOWN" if proj_verdict != "FAIL" else "FAIL")
    )
    jet_verdict = _verdict(jet_cx, total_valid, jet_exact, need_mp=True)

    if proj_verdict == "PASS" and log_verdict == "PASS":
        rewrite_safety = "CONGRUENT"
    elif proj_verdict == "PASS" and log_verdict == "FAIL":
        rewrite_safety = "ROOT_OR_EXP_ONLY"
    elif proj_verdict == "FAIL":
        rewrite_safety = "FAIL"
    else:
        rewrite_safety = "UNKNOWN"

    return {
        "valid_probes": total_valid,
        "mp_confirmed_probes": mp_confirm_checked,
        "proj_verdict": proj_verdict,
        "log_verdict": log_verdict,
        "jet_verdict": jet_verdict,
        "rewrite_safety": rewrite_safety,
        "in_rhp_chamber": all_in_rhp,
        "all_off_cut": all_off_cut,
        "proj_counterexample": proj_cx,
        "log_counterexample": log_cx,
        "jet_counterexample": jet_cx,
        # Back-compat summary booleans (strictly PASS-only)
        "val_passed": proj_verdict == "PASS",
        "jet_passed": jet_verdict == "PASS",
    }
