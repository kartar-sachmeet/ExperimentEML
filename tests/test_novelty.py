import unittest

from eml.novelty import classify_family_law, classify_relationship, normalize
from eml.tree import EML, Leaf
from eml.conjectures import _samples


ONE, X = Leaf(0), Leaf(1)


def exp(tree):
    return EML(tree, ONE)


def log(tree):
    return EML(ONE, EML(EML(ONE, tree), ONE))


class NoveltyTests(unittest.TestCase):
    def test_exp_log_requires_domain_justified_nonzero(self):
        relation = classify_relationship(exp(log(X)), X, "x_positive")
        self.assertEqual(relation["novelty"], "known_rewrite")
        self.assertEqual(relation["normal_form_lhs"], "x")
        relation = classify_relationship(exp(log(X)), X, "all_complex")
        self.assertEqual(relation["novelty"], "known_rewrite")
        self.assertNotEqual(relation["normal_form_lhs"], relation["normal_form_rhs"])
        self.assertIn("does not establish", relation["reason"])

    def test_log_exp_requires_real_or_principal_strip_domain(self):
        relation = classify_relationship(log(exp(X)), X, "x_real")
        self.assertEqual(relation["novelty"], "known_rewrite")
        relation = classify_relationship(log(exp(X)), X, "principal_strip")
        self.assertEqual(relation["novelty"], "known_rewrite")
        relation = classify_relationship(log(exp(X)), X, "all_complex")
        self.assertEqual(relation["novelty"], "known_rewrite")

    def test_normalization_repeats_child_first(self):
        lhs = exp(log(exp(X)))
        _, normal = normalize(lhs, "x_positive")
        self.assertEqual(normal, "exp(x)")
        self.assertEqual(classify_relationship(lhs, exp(X), "x_positive")["novelty"], "known_rewrite")

    def test_eml_exp_log_cancellation_and_log_one_are_recognized(self):
        lhs = EML(log(X), exp(X))
        rhs = log(ONE)
        relation = classify_relationship(lhs, rhs, "x_positive")
        self.assertEqual(relation["novelty"], "known_rewrite")
        self.assertEqual(relation["normal_form_lhs"], "0")
        self.assertEqual(relation["normal_form_rhs"], "0")

    def test_unconstrained_y_and_z_samples_cover_zero_negative_and_branch_range(self):
        points = list(_samples("x_positive", 24, 0xE771))
        self.assertEqual(points[0]["y"], 0j)
        self.assertEqual(points[0]["z"], 0j)
        self.assertEqual(points[1]["y"], -1 + 0j)
        self.assertTrue(any(abs(p["y"].imag) > 3.141592653589793 for p in points))
        self.assertTrue(any(abs(p["z"].imag) > 3.141592653589793 for p in points))

    def test_exp_zero_and_distributive_cancellation(self):
        # exp(exp(log(x)) - log(exp(x))) = exp(x - x) = exp(0) = 1
        lhs = exp(EML(log(X), exp(X)))
        _, norm = normalize(lhs, "x_positive")
        self.assertEqual(norm, "1")
        self.assertEqual(classify_relationship(lhs, ONE, "x_positive")["novelty"], "known_rewrite")

    def test_family_law_telescoping_and_gosper_classification(self):
        from eml import family_laws as FL
        tele = FL.Law("sum", ("div", ("c", 1), ("mul", ("k",), ("add", ("k",), ("mul", ("k",), ("c", 1))))),
                      ("div", ("n",), ("add", ("c", 1), ("n",))))
        # 1 / (k*(k+1)) = 1 / (k + k*k)
        tele2 = FL.Law("sum", ("div", ("c", 1), ("add", ("k",), ("mul", ("k",), ("k",)))),
                       ("div", ("n",), ("add", ("c", 1), ("n",))))
        c1 = classify_family_law(tele2)
        self.assertTrue(c1["telescoping"])
        self.assertTrue(c1["hypergeometric"])
        self.assertEqual(c1["classification"], "telescoping_hypergeometric")
        # Non-hypergeometric log sum: sum log(1 + 1/k) = log(1 + n)
        log_law = FL.Law("sum", ("log", ("add", ("c", 1), ("div", ("c", 1), ("k",)))),
                         ("log", ("add", ("c", 1), ("n",))))
        c2 = classify_family_law(log_law)
        self.assertTrue(c2["telescoping"])
        self.assertFalse(c2["hypergeometric"])
        self.assertEqual(c2["classification"], "telescoping")


if __name__ == "__main__":
    unittest.main()
