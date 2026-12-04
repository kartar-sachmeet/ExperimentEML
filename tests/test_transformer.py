"""Transformer arithmetic as EML circuits (eml.transformer)."""
import math
import unittest

import mpmath as mp

from eml import transformer as T


class TransformerCircuitTests(unittest.TestCase):
    def test_total_arithmetic_at_zero_and_old_excluded_points(self):
        x, y = T.inp(0), T.inp(1)
        ops = T.Ops()
        roots = [ops.mul(x, y), ops.div(x, y), ops.sqrt(y)]
        with mp.workdps(60):
            for a, b in [(0, 1), (2, 3), (-2, 1), (1, mp.exp(mp.e)),
                         (mp.exp(mp.e), 2), (mp.e, mp.e)]:
                a, b = mp.mpf(a), mp.mpf(b)
                got = T.evaluate(roots, {"v0": a, "v1": b})
                want = [a * b, a / b, mp.sqrt(b)]
                for actual, expected in zip(got, want):
                    self.assertLess(abs(actual - expected), mp.mpf("1e-35"))

    def test_gelu_zero_and_constant_layernorm(self):
        xs = [T.inp(i) for i in range(3)]
        ops = T.Ops()
        with mp.workdps(60):
            (gelu,) = T.evaluate([ops.gelu(xs[0])], {"v0": 0})
            self.assertLess(abs(gelu), mp.mpf("1e-35"))
            out = ops.layernorm(xs, [T.const(1)] * 3, [T.const(0)] * 3)
            vals = T.evaluate(out, dict.fromkeys(["v0", "v1", "v2"], 2))
            self.assertTrue(all(abs(v) < mp.mpf("1e-35") for v in vals))
            small = [mp.mpf(0), mp.mpf("0.0001"), mp.mpf("-0.0001")]
            vals = T.evaluate(out, dict(zip(["v0", "v1", "v2"], small)))
            ref = T.ref_layernorm([float(v) for v in small], [1] * 3, [0] * 3)
            self.assertTrue(all(abs(v - r) < mp.mpf("1e-16") for v, r in zip(vals, ref)))

    def test_compact_gelu_retains_original_gate_count(self):
        self.assertEqual(T.gates([T.Ops(add="real", arithmetic="compact").gelu(T.inp(0))]), 272)

    def test_gelu_tanh_form(self):
        x = T.inp(0)
        g = T.Ops().gelu(x)
        for v in (-2.5, -0.3, 0.7, 3.1):
            with mp.workdps(40):
                (got,) = T.evaluate([g], {"v0": mp.mpf(v)})
            self.assertAlmostEqual(complex(got).real, T.ref_gelu(v), places=12)
            self.assertAlmostEqual(complex(got).imag, 0.0, places=12)

    def test_softmax_sums_to_one(self):
        xs = [T.inp(i) for i in range(3)]
        out = T.Ops().softmax(xs)
        env = {"v0": mp.mpf("0.2"), "v1": mp.mpf("-1.3"), "v2": mp.mpf("2.0")}
        with mp.workdps(40):
            vals = T.evaluate(out, env)
        ref = T.ref_softmax([0.2, -1.3, 2.0])
        for g, w in zip(vals, ref):
            self.assertAlmostEqual(complex(g).real, w, places=12)
        self.assertAlmostEqual(sum(complex(g).real for g in vals), 1.0, places=12)

    def test_shared_circuit_counts_each_gate_once(self):
        x = T.inp(0)
        a = T.Ops().exp(x)
        self.assertEqual(T.gates([a, a]), 1)


if __name__ == "__main__":
    unittest.main()
