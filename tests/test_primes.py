"""The prime-detector family: Python trees, their values, and the Lean binding."""
import re
import unittest
from pathlib import Path

import mpmath as mp

from eml import family, primes
from eml.lean_verify import lean_tree

LEAN = Path(__file__).resolve().parent.parent / "lean" / "EML" / "Primes.lean"


class PrimeDetectorTests(unittest.TestCase):
    def test_value_is_the_number_of_proper_divisors(self):
        for n in (2, 3, 4, 7, 9, 12, 13, 25):
            want = sum(1 for d in range(2, n) if n % d == 0)
            got = mp.mpc(family.eml_value(primes.prime_t(n), dps=15))
            self.assertLess(abs(got - want), 1e-12, n)

    def test_python_trees_are_the_rfl_bound_lean_trees(self):
        src = LEAN.read_text()
        for lean_name, tree in (("dvdT 4 2", primes.dvd_t(4, 2)), ("primeT 3", primes.prime_t(3))):
            m = re.search(rf"example : {re.escape(lean_name)} = (.*) := rfl", src)
            self.assertIsNotNone(m, lean_name)
            self.assertEqual(m.group(1), lean_tree(tree))


if __name__ == "__main__":
    unittest.main()
