"""Exact basis-state checks of reversible arithmetic, separate from accuracy."""
import math
import random
import unittest

from quantum.eml_reversible import (Rev, bennett, build_eml, decode, encode, encode_inputs, from_columns, run,
                                    run_sliced, to_columns)


def pack(reg, value):
    return sum(((value >> i) & 1) << q for i, q in enumerate(reg))


def unpack(reg, state):
    return sum(((state >> q) & 1) << i for i, q in enumerate(reg))


class ReversibleArithmeticTests(unittest.TestCase):
    def test_add_and_sub_exhaustively_preserve_source_and_carry(self):
        for n in range(2, 5):
            for subtract in (False, True):
                r = Rev(n)
                a, b = r.reg(), r.reg()
                (r.sub if subtract else r.add)(a, b)
                for av in range(1 << n):
                    for bv in range(1 << n):
                        state = run(r.c.gates, pack(a, av) | pack(b, bv))
                        expected = (bv - av if subtract else bv + av) % (1 << n)
                        self.assertEqual(unpack(a, state), av)
                        self.assertEqual(unpack(b, state), expected)
                        self.assertEqual(state >> r.anc & 1, 0)

    def test_signed_comparison_including_subtraction_overflow(self):
        for n in range(2, 5):
            for bound in range(-(1 << (n - 1)), 1 << (n - 1)):
                r = Rev(n)
                z = r.reg()
                out = r.ge_const(z, bound)
                for value in range(-(1 << (n - 1)), 1 << (n - 1)):
                    state = run(r.c.gates, pack(z, value))
                    self.assertEqual(state >> out & 1, int(value >= bound), (n, value, bound))
                    self.assertEqual(unpack(z, state), value % (1 << n))

    def test_controlled_addition_clears_its_temporary(self):
        r = Rev(3)
        control = r.c.alloc(1)[0]
        a, b = r.reg(), r.reg()
        r.cadd(control, a, b)
        retained = sum(1 << q for q in [control] + a + b)
        for cv in (0, 1):
            for av in range(8):
                for bv in range(8):
                    state = run(r.c.gates, (cv << control) | pack(a, av) | pack(b, bv))
                    self.assertEqual(unpack(b, state), (bv + cv * av) % 8)
                    self.assertEqual(unpack(a, state), av)
                    self.assertEqual(state & ~retained, 0)


class QuantumEmlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r, cls.a, cls.b, cls.out, cls.fmt = build_eml(10, 5, 4)
        cls.oracle, cls.result = bennett(cls.r, cls.out)

    def test_bennett_xor_output_and_clean_workspace(self):
        _, F, G, n = self.fmt
        rng = random.Random(17)
        samples = [(-16, 1), (-15, 1), (0, 1), (2.75, 0.03125), (0.3, 15.96875)]
        samples += [(rng.uniform(-16, 2.7), rng.uniform(0.04, 15.9)) for _ in range(8)]
        for av, bv in samples:
            ai, bi = encode_inputs(av, bv, 10, F, G)
            initial = pack(self.a, ai) | pack(self.b, bi)
            forward = run(self.r.c.gates, initial)
            expected = unpack(self.out, forward)
            mask = sum(1 << q for q in self.a + self.b + self.result)
            for output_bits in (0, (1 << n) - 1):
                state = run(self.oracle, initial | pack(self.result, output_bits))
                self.assertEqual(unpack(self.a, state), ai)
                self.assertEqual(unpack(self.b, state), bi)
                self.assertEqual(unpack(self.result, state), expected ^ output_bits)
                self.assertEqual(state & ~mask, 0)
                if output_bits:
                    self.assertEqual(run(self.oracle, state), initial | pack(self.result, output_bits))

    def test_all_logical_gates_have_distinct_valid_wires(self):
        for gate in self.oracle:
            self.assertIn(len(gate), (1, 2, 3))
            self.assertEqual(len(set(gate)), len(gate))
            self.assertTrue(all(0 <= q < self.r.c.nq for q in gate))

    def test_more_guard_bits_reduce_large_exponential_error(self):
        errors = []
        for G in (4, 8):
            r, a, b, out, (_, F, _, n) = build_eml(10, 5, G)
            ai, bi = encode_inputs(2.75, 1, 10, F, G)
            state = run(r.c.gates, pack(a, ai) | pack(b, bi))
            got = decode(unpack(out, state), F, G, n)
            errors.append(abs(got - math.exp(2.75)) * (1 << F))
        self.assertLess(errors[1], 0.2)
        self.assertLess(errors[1], errors[0])

    def test_accuracy_on_quantized_boundary_and_random_inputs(self):
        _, F, G, n = self.fmt
        rng = random.Random(42)
        samples = [(-16, 1), (-15, 1), (0, 1), (2.75, 1), (0.3, 0.03125), (0, 15.96875)]
        samples += [(rng.uniform(-16, 2.7), rng.uniform(0.04, 15.9)) for _ in range(30)]
        for av, bv in samples:
            ai, bi = encode_inputs(av, bv, 10, F, G)
            state = run(self.r.c.gates, pack(self.a, ai) | pack(self.b, bi))
            got = decode(unpack(self.out, state), F, G, n)
            aq, bq = decode(ai, F, G, n), decode(bi, F, G, n)
            error_ulp = abs(got - (math.exp(aq) - math.log(bq))) * (1 << F)
            self.assertLess(error_ulp, 2.5, (aq, bq, error_ulp))

    def test_sliced_simulation_matches_scalar_and_cleans_workspace(self):
        rng = random.Random(3)
        pairs = [encode_inputs(rng.uniform(-16, 2.7), rng.uniform(0.04, 15.9), 10, 5, 4) for _ in range(40)]
        cols, cnt = to_columns(self.r.c.nq, [(self.a, [p[0] for p in pairs]), (self.b, [p[1] for p in pairs])])
        run_sliced(self.oracle, cols)
        got = from_columns(cols, self.result, cnt)
        for (ai, bi), g in zip(pairs, got):
            state = run(self.oracle, pack(self.a, ai) | pack(self.b, bi))
            self.assertEqual(unpack(self.result, state), g)
        keep, mask = set(self.a + self.b + self.result), (1 << cnt) - 1
        self.assertTrue(all(cols[q] & mask == 0 for q in range(self.r.c.nq) if q not in keep))

    def test_workspace_levels_give_identical_outputs_on_fewer_qubits(self):
        rng = random.Random(9)
        pairs = [encode_inputs(rng.uniform(-16, 2.7), rng.uniform(0.04, 15.9), 10, 5, 4) for _ in range(40)]
        outs, qubits, toffolis = [], [], []
        for level in (0, 1, 2):
            r, a, b, out, _ = build_eml(10, 5, 4, level)
            oracle, res = bennett(r, out)
            cols, cnt = to_columns(r.c.nq, [(a, [p[0] for p in pairs]), (b, [p[1] for p in pairs])])
            run_sliced(oracle, cols)
            keep, mask = set(a + b + res), (1 << cnt) - 1
            self.assertTrue(all(cols[q] & mask == 0 for q in range(r.c.nq) if q not in keep), level)
            outs.append(from_columns(cols, res, cnt))
            qubits.append(r.c.nq)
            toffolis.append(sum(len(g) == 3 for g in oracle))
        self.assertEqual(outs[0], outs[1])
        self.assertEqual(outs[0], outs[2])
        self.assertLess(qubits[1], qubits[0])
        self.assertLess(qubits[2], qubits[1])
        self.assertEqual(toffolis[0], toffolis[1])

    def test_input_domain_rejects_rounding_to_zero_and_overflow(self):
        for av, bv in [(0, 0), (0, 0.001), (0, -1), (0, 16), (-16.1, 1), (3, 1), (math.inf, 1), (1e308, 1)]:
            with self.assertRaises(ValueError):
                encode_inputs(av, bv, 10, 5, 4)
        with self.assertRaises(ValueError):
            encode(256, 5, 4, 17)
        for fmt in [(5, 4, 2), (10, 0, 2), (10, 5, -1)]:
            with self.assertRaises(ValueError):
                build_eml(*fmt)


if __name__ == "__main__":
    unittest.main()
