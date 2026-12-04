"""Gate 0 (Exp 8): branch-exact evaluation on the negative real axis."""
import random
import unittest

import mpmath as mp
import numpy as np

from eml import compact
from eml.constants import log_template
from eml.exact_eval import UNK, Ambiguous, eml_exact, evaluate, evaluate_branches
from eml.tree import EML, one, var


def random_tree(rng, n, leaves):
    if n == 0:
        return rng.choice(leaves)()
    k = rng.randrange(n)
    return EML(random_tree(rng, k, leaves), random_tree(rng, n - 1 - k, leaves))


def vec_eval(tree, x=None):
    """The numpy kernel applied node by node (what the libraries do)."""
    if isinstance(tree, EML):
        a, ka, amb_a = vec_eval(tree.left, x)
        b, kb, amb_b = vec_eval(tree.right, x)
        v, kv, amb, _ = eml_exact(np.array([a]), np.array([ka], np.int8),
                                  np.array([b]), np.array([kb], np.int8))
        return complex(v[0]), int(kv[0]), amb_a or amb_b or bool(amb[0])
    if tree == one():
        return 1 + 0j, 0, False
    return complex(x), (0 if complex(x).imag == 0 else UNK), False


class ExactCutTests(unittest.TestCase):
    def test_log_template_of_minus_one_is_minus_pi_i(self):
        # cmath and plain numpy give +pi*i here: exp(e - i*pi) rounds to
        # -e^e - 4e-15i, and Log then lands below the cut.
        with mp.workdps(50):
            got = evaluate(compact.neg_pi_i_tree())
            self.assertLess(abs(got - mp.mpc(0, -1) * mp.pi), mp.mpf("1e-45"))
        v, k, amb = vec_eval(compact.neg_pi_i_tree())
        self.assertFalse(amb)
        self.assertEqual(k, -1)
        self.assertAlmostEqual(v, -1j * np.pi, places=12)

    def test_lean_constants(self):
        cases = [(compact.neg_i_tree(), mp.mpc(0, -1)), (compact.i_compact_tree(), mp.mpc(0, 1)),
                 (compact.pi_compact_tree(), mp.pi)]
        for tree, want in cases:
            with mp.workdps(50):
                self.assertLess(abs(evaluate(tree) - want), mp.mpf("1e-40"))
            v, _, amb = vec_eval(tree)
            self.assertFalse(amb)
            self.assertAlmostEqual(v, complex(want), places=10)

    def test_log_template_of_negative_real_constant(self):
        # c = e - e^e < 0 in four internals; L(c) = log|c| - i*pi exactly.
        c = EML(one(), EML(EML(EML(one(), one()), one()), one()))
        with mp.workdps(50):
            want = mp.log(mp.exp(mp.e) - mp.e) - mp.pi * 1j
            self.assertLess(abs(evaluate(log_template(c)) - want), mp.mpf("1e-45"))

    def test_product_gadget_phase_is_exact(self):
        # -1 * 2 through the product gadget is exactly -2.  The scalar forms
        # see it (exp(Log w) = w, Log(exp u) = u - 2 pi i K(u), cancellation),
        # so L(-2) = log 2 - i*pi exactly; the cheaper vector kernel only
        # tracks phases, so it keeps both branches (sound, not exact).
        prod = compact.mul_tree(compact.neg_one_tree(), compact.two_nine_tree())
        tree = log_template(prod)
        with mp.workdps(50):
            self.assertLess(abs(evaluate(tree) - (mp.log(2) - mp.pi * 1j)), mp.mpf("1e-45"))
        self.assertTrue(vec_eval(tree)[2])

    def test_untracked_value_on_the_axis_is_ambiguous(self):
        # i * i = -1, but as a product of two generic logs no exact rule
        # applies: Log of it must come back with both branches.
        prod = compact.mul_tree(compact.i_compact_tree(), compact.i_compact_tree())
        tree = log_template(prod)
        with mp.workdps(50):
            with self.assertRaises(Ambiguous):
                evaluate(tree)
            branches = evaluate_branches(tree)
            self.assertGreaterEqual(len(branches), 2)
            self.assertTrue(any(abs(b + mp.pi * 1j) < mp.mpf("1e-30") for b in branches))

    def test_random_trees_match_mpmath_off_the_cut(self):
        """Away from exact-cut sites the tracker changes nothing."""
        rng = random.Random(0)
        x = mp.mpc("0.37", "0.81")
        leaves = [one, lambda: var("x")]
        checked = 0
        for _ in range(400):
            tree = random_tree(rng, rng.randrange(1, 8), leaves)
            with mp.workdps(50):
                try:
                    got, cut_sites = evaluate(tree, {"x": x}, return_cut_sites=True)
                    ref = _plain(tree, x)
                except (Ambiguous, ZeroDivisionError, ValueError, OverflowError):
                    continue
                if not (mp.isfinite(ref.real) and mp.isfinite(ref.imag)) or abs(ref) > 1e10:
                    continue
                if cut_sites == 0:
                    self.assertLess(abs(got - ref), mp.mpf("1e-35") * (1 + abs(ref)), str(tree))
                    checked += 1
        self.assertGreater(checked, 100)

    def test_vector_kernel_matches_scalar(self):
        rng = random.Random(1)
        leaves = [one, lambda: var("x")]
        x = 0.37 + 0.81j
        checked = 0
        for _ in range(400):
            tree = random_tree(rng, rng.randrange(1, 8), leaves)
            try:
                with mp.workdps(50):
                    want = complex(evaluate(tree, {"x": mp.mpc(x)}))
            except (Ambiguous, ZeroDivisionError, ValueError, OverflowError):
                continue
            with np.errstate(all="ignore"):
                got, _, amb = vec_eval(tree, x)
            if amb or not np.isfinite(got) or abs(want) > 1e8:
                continue
            self.assertLess(abs(got - want), 1e-8 * (1 + abs(want)), str(tree))
            checked += 1
        self.assertGreater(checked, 100)


class LibraryBranchTests(unittest.TestCase):
    def test_constant_library_has_minus_pi_i_not_plus(self):
        from eml.constlib import ConstLibrary
        lib = ConstLibrary.build(12)
        self.assertEqual(lib.min_internals(lambda: -1j * mp.pi)[0], 11)
        # Plain float Log labels L(-1) as +pi*i; no exact entry may sit there.
        close = np.abs(lib.vals - 1j * np.pi) < 1e-9
        self.assertFalse((close & ~lib.amb).any())

    def test_function_library_stores_exact_log_of_negative_constant(self):
        from eml.funclib import FuncLibrary
        lib = FuncLibrary.build(7)
        c = EML(one(), EML(EML(EML(one(), one()), one()), one()))     # e - e^e
        right = complex(mp.log(mp.exp(mp.e) - mp.e) - mp.pi * 1j)      # L(c), exact
        wrong = right + 2j * np.pi                                      # plain float
        rows = lib.vals[~lib.amb]
        self.assertTrue((np.abs(rows - right).max(1) < 1e-9).any())
        self.assertFalse((np.abs(rows - wrong).max(1) < 1e-9).any())


def _plain(tree, x):
    if isinstance(tree, EML):
        a = _plain(tree.left, x)
        if abs(a.real) > 1e4:
            raise OverflowError
        return mp.exp(a) - mp.log(_plain(tree.right, x))
    return mp.mpc(1) if tree == one() else x


if __name__ == "__main__":
    unittest.main()
