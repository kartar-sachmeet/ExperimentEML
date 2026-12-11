"""Compile endpoint queries for repeated 1D velocity Verlet updates.

Force expressions use left, center, right, site (zero-based), time, numeric
literals, and +, -, *. Fixed boundaries have zero displacement outside the grid.
"""
import ast
from dataclasses import dataclass
from fractions import Fraction
import math
import operator

import numpy as np


@dataclass
class VerletPlan:
    sites: int
    dt: float
    steps: int
    periodic: bool
    force_code: object
    reason: str
    angles: np.ndarray | None = None
    frequency: np.ndarray | None = None

    def run(self, q, v):
        q, v = (np.array(x, dtype=np.float64, copy=True) for x in (q, v))
        if q.shape != (self.sites,) or v.shape != q.shape:
            raise ValueError("Expected one position and velocity per site")
        if not self.steps:
            return q, v
        if self.angles is not None:
            phase = self.steps * self.angles
            return self.apply_phase(q, v, np.cos(phase), np.sin(phase))

        site = np.arange(self.sites)
        def force(time):
            left, right = np.roll(q, 1), np.roll(q, -1)
            if not self.periodic:
                left[0] = right[-1] = 0.
            return eval(self.force_code, {"__builtins__": {}},
                        dict(left=left, center=q, right=right, site=site, time=time))

        acceleration = force(0.)
        for i in range(self.steps):
            v += (.5*self.dt)*acceleration
            q += self.dt*v
            acceleration = force((i+1)*self.dt)
            v += (.5*self.dt)*acceleration
        return q, v

    def compile_eml_phase(self, api, target):
        """Lower the recognized rotation to the companion chip's batched phase kernel.

        Each input is i times a one-step modal angle. Host FFTs and endpoint
        reconstruction surround this kernel.
        """
        if self.angles is None:
            raise ValueError(self.reason)
        builder = api.compiler.ExprCompiler(assume_bounded_real=False)
        rotation = builder.exp(builder.mul(self.steps, builder.var(1)))
        program = builder.compile([rotation], lanes=target.lanes, latency=target.latency,
                                  batch=target.warp_threads)
        return api.CompiledKernel("recognized_phase", program, target, 1)

    def apply_phase(self, q, v, cosine, sine):
        """Reconstruct the endpoint using host or EML phase factors."""
        if self.frequency is None:
            raise ValueError("This update has no compiled Fourier modes")
        drift = np.full_like(self.frequency, self.steps*self.dt)
        np.divide(sine, self.frequency, where=self.frequency != 0, out=drift)
        Q, V = np.fft.rfft(q), np.fft.rfft(v)
        return (np.fft.irfft(cosine*Q + drift*V, n=self.sites),
                np.fft.irfft(-self.frequency*sine*Q + cosine*V, n=self.sites))


def _linear_form(node):
    """Validate the grammar and extract exact (bias, left, center, right) coefficients."""
    if isinstance(node, ast.Constant) and type(node.value) in (float, int):
        return (Fraction(node.value), 0, 0, 0)
    if isinstance(node, ast.Name) and node.id in ("site", "time"):
        return None
    names = ("left", "center", "right")
    if isinstance(node, ast.Name) and node.id in names:
        return (0, *(int(node.id == name) for name in names))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        form = _linear_form(node.operand)
        return tuple(-x for x in form) if form is not None and isinstance(node.op, ast.USub) else form
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
        a, b = _linear_form(node.left), _linear_form(node.right)
        if a is None or b is None:
            return None
        if isinstance(node.op, ast.Mult):
            if any(a[1:]):
                a, b = b, a
            return None if any(a[1:]) else tuple(a[0]*x for x in b)
        op = operator.add if isinstance(node.op, ast.Add) else operator.sub
        return tuple(map(op, a, b))
    raise ValueError("Unsupported force expression")


def compile_verlet(force, sites, dt, steps, *, periodic=True):
    sites, steps = operator.index(sites), operator.index(steps)
    if sites < 1 or steps < 0 or not math.isfinite(dt):
        raise ValueError("Expected positive site count, nonnegative steps, and finite dt")
    expr = ast.parse(force, mode="eval")
    form = _linear_form(expr.body)
    plan = VerletPlan(sites, dt, steps, periodic, compile(expr, "<force>", "eval"),
                      "ordinary Verlet: requires a periodic, homogeneous linear force")
    if not periodic or form is None:
        return plan
    bias, left, center, right = form
    pinning = -(left + center + right)
    if bias or left != right or left < 0 or pinning < 0:
        return plan
    omega = np.sqrt(float(pinning) + 4*float(left)*np.sin(np.pi*np.fft.rfftfreq(sites))**2)
    half = .5*dt*omega
    if np.any(np.abs(half) >= 1):
        plan.reason = "ordinary Verlet: outside the oscillatory stability interval"
        return plan
    plan.angles = 2*np.arcsin(half)
    plan.frequency = omega*np.sqrt(1-half**2)
    plan.reason = "Fourier endpoint: symmetric periodic linear force with constant coefficients"
    return plan
