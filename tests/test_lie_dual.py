"""Primal/dual passes over EML circuits (eml.dual) and Lie groups/algebras (eml.lie)."""
import random
import unittest

from flint import acb, acb_mat, arb, ctx

from eml import dual as DU, lie as Lg, transformer as T
from eml.circuit import Circuit
from eml.tree import EML, Leaf, var

PREC = 160


def ub(z):
    return float(abs(z).upper())


class DualTests(unittest.TestCase):
    def test_forward_and_reverse_on_one_gate(self):
        # g = eml(x, y) = exp(x) - log(y): dg/dx = exp(x), dg/dy = -1/y
        c = Circuit()
        r = c.from_tree(EML(var("x"), var("y")))
        old, ctx.prec = ctx.prec, PREC
        try:
            env = {1: acb(arb(0.5)), 2: acb(arb(3))}
            _, dx, _ = DU.forward(c, PREC, env, {1: 1})
            _, dy, _ = DU.forward(c, PREC, env, {2: 1})
            _, adj = DU.reverse(c, PREC, env, {r: 1})
            self.assertLess(ub(dx[r] - arb(0.5).exp()), 1e-40)
            self.assertLess(ub(dy[r] + 1 / arb(3)), 1e-40)
            self.assertLess(ub(adj[1] - dx[r]), 1e-40)
            self.assertLess(ub(adj[2] - dy[r]), 1e-40)
        finally:
            ctx.prec = old

    def test_derivative_tree_matches_forward(self):
        x = var("x")
        t = EML(EML(x, Leaf(0)), EML(Leaf(0), x))          # exp(exp x) - log(e - log x)
        d = DU.derivative_tree(t, x.id)
        c = Circuit()
        rt, rd = c.from_tree(t), c.from_tree(d)
        for xv in (0.3, 1.7):
            _, dv, _ = DU.forward(c, PREC, {1: xv}, {1: 1})
            vals, _ = c.evaluate_ball(PREC, env={1: xv})
            old, ctx.prec = ctx.prec, PREC
            try:
                self.assertLess(ub(vals[rd] - dv[rt]), 1e-30)
            finally:
                ctx.prec = old
        self.assertIsNone(DU.derivative_tree(EML(Leaf(0), Leaf(0)), x.id))

    def test_gadget_aware_higher_order_derivatives_match_forward(self):
        from eml import compact as C
        x = var("x")
        # Build x^3 + 1/x using compact gadgets (whose raw 2nd derivative collapses without gadget awareness).
        t = C.add_tree(C.cube_tree(x), C.reciprocal_tree(x))
        d1 = DU.derivative_tree(t, x.id, gadget_aware=True)
        d2 = DU.derivative_tree(d1, x.id, gadget_aware=True)
        d3 = DU.derivative_tree(d2, x.id, gadget_aware=True)
        c = Circuit()
        rt, rd1, rd2, rd3 = c.from_tree(t), c.from_tree(d1), c.from_tree(d2), c.from_tree(d3)
        for xv in (0.7, 1.5):
            # Compare against exact analytic derivatives: 3x^2 - x^-2, 6x + 2x^-3, 6 - 6x^-4
            vals, _ = c.evaluate_ball(PREC, env={1: xv})
            old, ctx.prec = ctx.prec, PREC
            try:
                ax = arb(xv)
                self.assertLess(ub(vals[rt] - (ax ** 3 + 1 / ax)), 1e-30)
                self.assertLess(ub(vals[rd1] - (3 * ax ** 2 - 1 / ax ** 2)), 1e-30)
                self.assertLess(ub(vals[rd2] - (6 * ax + 2 / ax ** 3)), 1e-30)
                self.assertLess(ub(vals[rd3] - (6 - 6 / ax ** 4)), 1e-30)
            finally:
                ctx.prec = old
        # Note: structural (non-gadget-aware) derivative_tree of d1 hits constant-piece zero collapse or is much larger.
        raw_d1 = DU.derivative_tree(t, x.id, gadget_aware=False)
        from eml.tree import internal_count
        self.assertLess(internal_count(d1), internal_count(raw_d1))

    def test_softmax_transposition_identity(self):
        xs = [T.inp(i) for i in range(3)]
        cp = T.Compiled(T.Ops().softmax(xs))
        known = cp.constants(PREC)
        rng = random.Random(4)
        old, ctx.prec = ctx.prec, PREC
        try:
            env = {T.INPUT_BASE + i: acb(arb(v)) for i, v in enumerate((0.2, -1.0, 0.7))}
        finally:
            ctx.prec = old
        w = [rng.uniform(-1, 1) for _ in range(3)]
        v = {k: rng.uniform(-1, 1) for k in env}
        _, dv, _ = DU.forward(cp.c, PREC, env, v, known=known, only=cp.dep_nodes)
        _, g = DU.reverse(cp.c, PREC, env, dict(zip(cp.roots, w)), known=known, only=cp.dep_nodes)
        old, ctx.prec = ctx.prec, PREC
        try:
            jv = sum((wi * dv[r] for wi, r in zip(w, cp.roots)), acb(0))
            jtw = sum((g[k] * v[k] for k in env), acb(0))
            self.assertLess(ub(jv - jtw), 1e-30)
        finally:
            ctx.prec = old


class LieTests(unittest.TestCase):
    def test_su2_generators_and_brackets_from_circuits(self):
        gens = Lg.gell_mann(2)
        for g in gens:
            mc = Lg.MatrixCircuit(Lg.one_parameter(2, g))
            X, U, _ = Lg.generator(mc, 0.7, PREC)
            lam = Lg.gell_mann_matrix(2, g, PREC)
            old, ctx.prec = ctx.prec, PREC
            try:
                self.assertLess(Lg.max_abs(X - acb(0, 1) * lam), 1e-40)
                self.assertTrue(U.overlaps((acb(0, 1) * acb(arb(0.7)) * lam).exp()))
            finally:
                ctx.prec = old
        fc, fm, worst = Lg.structure_constants(2, 0.7, PREC)
        self.assertLess(worst, 1e-40)
        self.assertLess(ub(fc[("S12", "A12", "D1")] - 1), 1e-40)     # f_123 = 1

    def test_su3_structure_constant_root3_over_2(self):
        fc, _, worst = Lg.structure_constants(3, 0.7, PREC, pairs=[(5, 7)])   # A23 x? -> check worst only
        self.assertLess(worst, 1e-40)
        fc, _, _ = Lg.structure_constants(3, 0.7, PREC)
        old, ctx.prec = ctx.prec, PREC
        try:
            self.assertLess(ub(fc[("S23", "A23", "D2")] - arb(3).sqrt() / 2), 1e-40)
        finally:
            ctx.prec = old

    def test_diagonal_generator_with_unit_coefficient(self):
        mc = Lg.MatrixCircuit(Lg.one_parameter(2, ("D1", "D", 1)))
        U, _ = mc.at(0.9, PREC)
        old, ctx.prec = ctx.prec, PREC
        try:
            want = acb_mat([[acb(0, arb(0.9)).exp(), 0], [0, acb(0, -arb(0.9)).exp()]])
            self.assertTrue(U.overlaps(want))
        finally:
            ctx.prec = old


if __name__ == "__main__":
    unittest.main()


class CompiledGroupTests(unittest.TestCase):
    def _check(self, n, opt):
        from eml.lie_compile import GroupCompiler
        gc = GroupCompiler(n, opt)
        roots, where = gc.compile()
        cp = T.Compiled(roots)
        rng = random.Random(1)
        theta = [rng.uniform(0.2, 1.3) * rng.choice((-1, 1)) for _ in gc.gens]
        balls, _ = cp.evaluate({f"v{k}": th for k, th in enumerate(theta)}, 256, target=1e-30)
        old, ctx.prec = ctx.prec, cp.last_prec
        try:
            R = acb_mat([[1 if i == j else 0 for j in range(n)] for i in range(n)])
            for g, th in zip(gc.gens, theta):
                R = R * (acb(0, 1) * acb(arb(th)) * Lg.gell_mann_matrix(n, g, cp.last_prec)).exp()
            got = [[acb(0)] * n for _ in range(n)]
            for (i, j, part), z in zip(where, balls):
                got[i][j] += z if part == 0 else acb(0, 1) * z
            self.assertLess(max(ub(got[i][j] - R[i, j]) for i in range(n) for j in range(n)), 1e-25)
        finally:
            ctx.prec = old
        return cp.gates

    def test_su2_all_reduction_levels_match_arb(self):
        from eml.lie_compile import Options
        gates = [self._check(2, o) for o in (Options(), Options(signs=True, merge_diag=True, pos_mul=True, gauss=True))]
        self.assertLess(gates[1], gates[0])

    def test_su3_merged_diagonal_matches_arb_and_is_smaller(self):
        from eml.lie_compile import Options
        a = self._check(3, Options(signs=True))
        b = self._check(3, Options(signs=True, merge_diag=True))
        self.assertLess(b, a)

    def test_symbolic_signs_make_negation_free(self):
        from eml.lie_compile import Options, RealArith
        R = RealArith(Options(signs=True))
        x = (1, var("x"))
        self.assertEqual(R.neg(R.neg(x)), x)
        self.assertEqual(R.add(x, R.neg(x))[0], 1)        # x - x: one subtraction, no negation gates
