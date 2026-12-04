"""Apply as a program operator (eml.apply): iterated step maps vs flat circuits."""
import math
import sys
import unittest
from pathlib import Path

import mpmath as mp
from flint import arb, ctx

from eml import rh, transformer as T
from eml.apply import Program, apply_nodes
from eml.circuit import Circuit
from eml.tree import Leaf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import apply_compression as A      # noqa: E402

ONE = Leaf(0)


class ApplyNodeTests(unittest.TestCase):
    def test_binary_composition_count(self):
        self.assertEqual(apply_nodes(1), 1)
        self.assertEqual(apply_nodes(2), 2)                   # F@F, applied
        self.assertEqual(apply_nodes(29), 4 + 3 + 1)          # 29 = 11101b
        self.assertLess(apply_nodes(10 ** 6), 40)


class ProgramTests(unittest.TestCase):
    def test_counter_program_matches_expansion(self):
        ops = T.Ops()
        s, k = T.inp(0), T.inp(1)
        p = Program({s.id: ops.add(s, ops.div(ONE, k)), k.id: ops.add(k, ONE)},
                    {s.id: T.const(0), k.id: ONE}, s, 6)          # H_6
        val, _ = p.run({}, 256)
        flat = T.Compiled([p.expand()])
        (fv,), _ = flat.evaluate({}, 256)
        self.assertLess(float(abs(val - fv).upper()), 1e-40)
        self.assertLess(abs(complex(val.mid()).real - float(mp.harmonic(6))), 1e-12)
        self.assertLess(p.description_size(), p.flat_gates())

    def test_ramanujan_two_terms_digits(self):
        p = A.ramanujan(2)
        val, _ = p.run({}, 300)
        old, ctx.prec = ctx.prec, 300
        try:
            d = -math.log10(float(abs(val - arb.pi()).upper()))
        finally:
            ctx.prec = old
        self.assertGreater(d, 15)

    def test_lagarias_matches_reference(self):
        for n in (2, 6, 12):
            p = A.lagarias(n)
            val, _ = p.run({A.N_PARAM.id: n}, 512)
            self.assertLess(abs(complex(val.mid()) - complex(rh.lagarias_value(n, 40))), 1e-30, n)


if __name__ == "__main__":
    unittest.main()
