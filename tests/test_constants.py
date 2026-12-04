import unittest

from eml.constants import integer_tree, minus_one
from eml.numeric import eval_tree
from eml.tree import Leaf


class ConstantTests(unittest.TestCase):
    def test_integers_are_finite_eml_constructions(self):
        def only_one(tree):
            return tree.id == 0 if isinstance(tree, Leaf) else only_one(tree.left) and only_one(tree.right)
        for n in (0, 1, 2, 7, 37):
            tree = integer_tree(n)
            self.assertTrue(only_one(tree))
            self.assertLess(abs(eval_tree(tree, {}) - n), 1e-8)
        self.assertLess(abs(eval_tree(minus_one(), {}) + 1), 1e-8)

    def test_invalid_numbers_are_rejected(self):
        for n in (-1, 0.5, True):
            with self.assertRaises(ValueError):
                integer_tree(n)
