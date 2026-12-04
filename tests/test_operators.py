"""Operators on EML states (eml.operators): apply, d/dx, the Weyl algebra, qubits."""
import unittest

from flint import acb, arb, ctx

from eml import operators as O, transformer as T
from eml.circuit import Circuit
from eml.dual import derivative_tree
from eml.tree import EML, Leaf, var


def ub(z):
    return float(abs(z).upper())


class ExprTests(unittest.TestCase):
    def test_hash_consing_and_exact_zeros(self):
        x = O.X_VAR
        self.assertIs(x * x + 1, x * x + 1)
        self.assertIs(O.D(O.const(5)), O.ZERO)
        self.assertIs(O.sub(x, x), O.ZERO)
        self.assertIs(O.mul(O.SQRT2, O.SQRT2), O.const(2))
        self.assertIs(O.derivative(O.div(x, O.SQRT2)), O.div(O.ONE, O.SQRT2))

    def test_substitution_composes_and_does_not_commute(self):
        x = O.X_VAR
        f, g = O.exp(x), x * x
        fg = O.substitute(f, {"x": g})
        gf = O.substitute(g, {"x": f})
        (a, b), _, _ = O.evaluate([fg, gf], {"x": 0.7})
        self.assertGreater(ub(a - b), 0.1)                     # exp(x^2) != exp(x)^2


class WeylAlgebraTests(unittest.TestCase):
    def test_ccr_at_zero_and_away(self):
        x = O.X_VAR
        f = O.exp(x) / (1 + x * x)
        ccr = O.add(O.sub(O.X(O.D(f)), O.D(O.X(f))), f)
        for xv in (0.0, -0.8, 1.4):
            (r,), _, _ = O.evaluate([ccr], {"x": xv})
            self.assertLess(ub(r), 1e-40)

    def test_oscillator_low_states(self):
        psi = O.oscillator_states(3)
        for n, p in enumerate(psi):
            res = O.sub(O.hamiltonian(p), O.mul(O.const(n) + O.const(1) / 2, p))
            for xv in (0.0, 0.6, -1.1):
                (r,), _, _ = O.evaluate([res], {"x": xv}, max_prec=4096)
                self.assertLess(ub(r), 1e-35)

    def test_ground_state_is_annihilated(self):
        (r,), _, _ = O.evaluate([O.lower(O.GROUND)], {"x": 0.0})
        self.assertLess(ub(r), 1e-40)


class QubitTests(unittest.TestCase):
    def test_pauli_anticommute_by_substitution(self):
        Xg, Zg = O.Linear.matrix(O.X1), O.Linear.matrix(O.Z1)
        xz = [c for row in (Xg @ Zg).coefficients() for c in row]
        zx = [c for row in (Zg @ Xg).coefficients() for c in row]
        vals, _, _ = O.evaluate(xz + zx, {})
        for a, b in zip(vals[:4], vals[4:]):
            self.assertLess(ub(a + b), 1e-40)
        self.assertGreater(max(ub(a - b) for a, b in zip(vals[:4], vals[4:])), 1.9)

    def test_chsh_reaches_tsirelson(self):
        prep = O.Linear.matrix(O.CNOT) @ O.Linear.matrix(O.kron(O.H1, O.I1))
        bell = prep([O.ONE, O.ZERO, O.ZERO, O.ZERO])
        r = O.SQRT2 / 2
        S = O.chsh(bell, O.Z1, O.X1, [[r, r], [r, -r]], [[r, -r], [-r, -r]])
        (s,), _, _ = O.evaluate([S], {})
        old, ctx.prec = ctx.prec, 256
        try:
            self.assertLess(ub(s - 2 * arb(2).sqrt()), 1e-40)
        finally:
            ctx.prec = old


class ApplyTests(unittest.TestCase):
    def test_compile_is_a_homomorphism_for_apply(self):
        x, y = O.X_VAR, O.var("y")
        f = O.exp(x * x / 2) * x + O.log(x * x + 1)
        g = y * y + 3 * y + 1
        comp = O.Compiler()
        fused = comp(O.substitute(f, {"x": g}))
        composed = O.substitute_tree(comp(f), {comp.leaves["x"].id: comp(g)})
        c = Circuit()
        self.assertEqual(c.from_tree(fused), c.from_tree(composed))

    def test_raw_tree_states(self):
        t = EML(var("x"), EML(var("x"), Leaf(0)))            # exp(x) - log(exp x) = exp(x) - x near the reals
        e = O.from_tree(t)
        d = O.D(e)
        (v, dv), _, _ = O.evaluate([e, d], {"x": 0.5})
        old, ctx.prec = ctx.prec, 256
        try:
            self.assertLess(ub(dv - (arb(0.5).exp() - 1)), 1e-40)
        finally:
            ctx.prec = old


class DerivativeTreeTests(unittest.TestCase):
    def test_deep_tree_no_recursion_limit(self):
        t = var("x")
        for _ in range(3000):
            t = EML(t, Leaf(0))                              # exp tower, depth 3000
        self.assertIsNotNone(derivative_tree(t, var("x").id))


if __name__ == "__main__":
    unittest.main()
