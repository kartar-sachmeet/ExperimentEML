import unittest

from algebra import (
    LL,
    UNDEFINED,
    UNKNOWN,
    ZERO,
    I,
    L,
    Lift,
    family,
    logarithm,
    s,
    spectrum,
    t,
    tail,
)
from benchmark import cases, forms, solve
from discovery import EML, Term, discover, environment, evaluate, leaf, node
from operations import (
    branch,
    charge,
    clock,
    combine,
    derivative,
    jet,
    log_derivative,
    log_sum,
    primitive,
    probe,
    product,
    reciprocal,
    spectroscopy,
    valuation,
    value,
)


class Research(unittest.TestCase):
    def test_power_guard(self):
        from benchmark import classify, phase_small

        self.assertIs(solve(6, s.exp(1 / t + I * t), t), UNKNOWN)
        self.assertFalse(phase_small(I / (t * s.sin(t))))
        self.assertTrue(phase_small(I * s.sin(t) / t))
        self.assertEqual(classify(t, -t), "rotating pole")
        self.assertIs(classify(t, s.pi / 3), UNKNOWN)
        y = Term(-1, -I * s.pi)
        self.assertEqual(node(Term(1), y).expr, s.E + I * s.pi)
        self.assertEqual(s.exp(1) - s.log(-1), s.E - I * s.pi)

    def test_scales(self):
        x = 3 * t**2 + 7 * t + 2 * L + 5 + 1 / t
        self.assertEqual(spectrum(x), [(t**2, 3), (t, 7), (L, 2), (1, 5), (1 / t, 1)])
        self.assertEqual(tail(LL - s.sqrt(t)), -s.oo)
        self.assertEqual(tail(s.exp(s.exp(t)) - s.exp(t)), s.oo)
        with self.assertRaises(ValueError):
            Lift(s.sin(t))
        with self.assertRaises(ValueError):
            Lift(1.5 * t)

    def test_lifts(self):
        z = family(1, 0, 1, -1, 1, 0)
        self.assertEqual(z.limit(), s.exp(2))
        self.assertEqual(clock(z, 2), Lift(2, t**-2))
        self.assertEqual(clock(Lift(L), 2), Lift(2 * L))
        self.assertEqual(clock(Lift(LL), 2), UNKNOWN)
        self.assertEqual(z.conjugate().G, -1 / t)
        self.assertEqual(Lift(0, 4, 1).principal(), I * (4 - 2 * s.pi))
        self.assertEqual(valuation(Lift(-t), Lift(2 * t)), -s.S.Half)
        self.assertEqual(valuation(Lift(t), Lift(L)), s.oo)
        self.assertIs(valuation(z, Lift()), UNKNOWN)

    def test_jets(self):
        z = Lift(t + 1 / t, 2 / t**2)
        self.assertEqual(jet(z, 1), Lift(t + 1 / t))
        self.assertEqual(jet(z, 0), Lift(t))
        self.assertEqual(jet(z * z.inverse(), 2), Lift())
        self.assertNotEqual(jet(z, 2), jet(z, 1))

    def test_sum(self):
        z = Lift(t, t)
        self.assertIs(combine(z, z, -1), ZERO)
        self.assertIs(log_sum(z, z, -1), UNDEFINED)
        self.assertIs(log_sum(Lift(), Lift(0, t)), UNKNOWN)
        self.assertEqual(
            s.simplify(s.exp(log_sum(z, Lift(), -1)) - combine(z, Lift(), -1)), 0
        )
        self.assertIs(combine(UNKNOWN, UNDEFINED), UNDEFINED)
        self.assertIs(logarithm(ZERO), UNDEFINED)

    def test_identical_zero(self):
        # Keep a zero germ distinct from a nonzero unit with limit zero.
        self.assertIs(product(ZERO, reciprocal(Lift(-t))), ZERO)
        self.assertIs(product(ZERO, Lift(t)), ZERO)
        self.assertIs(combine(Lift(t), Lift(t), -1), ZERO)
        u = product(Lift(-2 * t), reciprocal(Lift(-t)))
        self.assertEqual(u.limit(), "zero")
        self.assertIsNot(u, ZERO)

    def test_charge(self):
        f, g = Lift(t + 2, t), Lift(-t, 1 / t)
        self.assertEqual(charge(f * g), charge(f) + charge(g))
        self.assertEqual(charge(f.inverse()), -charge(f))
        self.assertEqual(charge(f * g), 2)
        self.assertEqual(log_derivative(f), 1 + I)
        self.assertIs(charge(ZERO), UNDEFINED)

    def test_calculus(self):
        for z in [Lift(1), Lift(2 * t, t)]:
            self.assertEqual(s.simplify(primitive(z).diff(t) - value(z)), 0)
            self.assertEqual(derivative(z), value(z).diff(t))
        self.assertIs(primitive(Lift(t**2)), UNKNOWN)

    def test_trees(self):
        x, y = leaf("x"), leaf("y")
        tree = EML(x, y)
        self.assertEqual(
            evaluate(tree, environment(1, 2, 3, 1)).expr,
            -2 * I * t**2 - 3 - 2 * I * s.pi,
        )
        self.assertIs(evaluate(EML(x, tree), environment(1, 0, 0)), UNDEFINED)
        self.assertIs(evaluate(EML(x, tree), environment()), UNKNOWN)
        self.assertEqual(
            evaluate(EML(x, EML(y, leaf("1"))), environment()).expr, t - s.exp(t + 2)
        )
        self.assertEqual(len(discover()["rows"]), 148)

    def test_suite(self):
        rows = list(cases())
        self.assertEqual(len({str(row[3]) for row in rows}), 112)
        for form, x, y, e, f, g, want in rows:
            self.assertEqual(solve(forms.index(form), x, y), want)
            if form.endswith("^0") or form == "1^inf":
                exponent = x.args[0]
                self.assertEqual(s.expand(exponent * y - f - I * g), 0)
                small = exponent if form == "1^inf" else y
                # Bound each sine by one, then test the absolute envelope.
                for part in s.Add.make_args(s.expand(small)):
                    envelope = abs(part.subs(s.sin(t), 1))
                    self.assertEqual(s.limit(envelope, t, s.oo), 0)

    def test_probes(self):
        for f, b, want in [
            (Lift(1 / t), 1, 1),
            (Lift(0, 1 / t), 1, I),
            (Lift(1 / t, t), 2, "pole"),
            (Lift(1 / t, t), 1, "no limit"),
            (Lift(0, t), 0, "no limit"),
            (Lift(-t), 0, -1),
            (Lift(0, 2), 1, "pole"),
            (Lift(1 / t**2), 1, 0),
        ]:
            self.assertEqual(probe(f, Lift(), b), want)
        self.assertEqual(probe(Lift(t, 0, 4), Lift(t), 3), 0)

    def test_states(self):
        self.assertIs(product(ZERO, UNKNOWN), UNKNOWN)
        self.assertIs(reciprocal(ZERO), UNDEFINED)
        self.assertEqual(branch(Lift(t, 0, 1), -1), t)
        self.assertIs(branch(ZERO, "principal"), UNDEFINED)
        self.assertEqual(spectroscopy(t + s.sin(t)), ([(t, 1)], s.sin(t)))

    def test_blocks(self):
        from blocks import Verdict, finite_limit

        self.assertIs(finite_limit([(1, t), (-1, t)]), ZERO)
        self.assertEqual(finite_limit([(1, -t + I * t**2)]), 0)
        self.assertEqual(finite_limit([(2, 1), (I, -(t**2)), (1, t), (-1, t)]), 2 * s.E)
        for terms in [
            [(1, t), (1, t + I * t)],
            [(1, I * t), (1, -I * t)],
            [(1, t), (-1, t + 1)],
        ]:
            self.assertIs(finite_limit(terms), Verdict.NO_FINITE_LIMIT)
        for p in [t**-1, s.pi * t, s.sin(t), 1.2]:
            with self.assertRaises(ValueError):
                finite_limit([(1, p)])
