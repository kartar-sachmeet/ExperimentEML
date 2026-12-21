import gzip
import json
import unittest
from math import comb

from branch_eml import (
    EML, ZERO, Kind, Mode, Result, add, environment, evaluate, exp, leaf,
    node, phase, trees, unit,
)
from check_eml_balls import checks, HERE
from search_eml import FILE, search

L, P = Mode.LIFT, Mode.PRINCIPAL
one, x, y, z = map(leaf, "1xyz")


def recover(a, b):
    return EML(a, EML(EML(a, b), one))


class BranchTests(unittest.TestCase):
    def test_boundary_and_sheet(self):
        for k in range(-6, 7):
            self.assertEqual(unit(phase(k), L).log, phase(k))
            self.assertEqual(unit(phase(k), P).log, phase(k % 2))
        self.assertRaises(TypeError, phase, 0.5)
        self.assertRaises(ValueError, Result, L, Kind.EXACT, "bad", ZERO, ZERO)
        for m in (P, L):
            a = evaluate(EML(x, y), "positive", m)
            b = evaluate(EML(x, y), "shifted", m)
            self.assertEqual(b.value, add(a.value, phase(4 if m == L else 0)))
            self.assertEqual(exp(a.value), exp(b.value))

    def test_mixed_modes(self):
        self.assertRaises(ValueError, node, unit(ZERO, L), unit(phase(2), P), L)

    def test_domain(self):
        zero = recover(x, one)
        self.assertEqual(evaluate(zero, "free", L).value, ZERO)
        bad = EML(one, zero)
        self.assertEqual(evaluate(bad, "free", L).kind, Kind.INVALID)
        self.assertEqual(evaluate(bad, "free", P).kind, Kind.UNKNOWN)
        self.assertEqual(evaluate(bad, "positive", P).kind, Kind.INVALID)
        unknown = EML(y, EML(x, z))
        self.assertEqual(evaluate(unknown, "free", L).rule, "missing-log")
        for tree in (EML(bad, unknown), EML(unknown, zero), EML(unknown, bad)):
            self.assertEqual(evaluate(tree, "free", L).kind, Kind.INVALID)
        self.assertEqual(evaluate(leaf("[EQ]"), "free", P).kind, Kind.UNKNOWN)

    def test_recovery(self):
        for m in (P, L):
            env = environment("free", m)
            u = evaluate(recover(x, y), "free", m)
            self.assertEqual(u.value == env[2].log, m == L)
            self.assertEqual(exp(u.value), env[2].value)
            self.assertEqual(evaluate(EML(recover(x, y), z), "free", m).value,
                             add(env[2].value, tuple((a, -n) for a, n in env[3].log)))
        # Same value, observably different induced log after re-exponentiation.
        for m in (P, L):
            b = unit(phase(2), m)
            a = unit(ZERO, m)
            self.assertEqual(a.value, b.value)
            self.assertEqual(node(a, a, m).value == node(a, b, m).value, m == P)

    def test_grammar(self):
        for n in range(5):
            ts = list(trees(n))
            self.assertEqual(len(set(ts)), comb(2*n, n)//(n+1)*4**(n+1))
            self.assertEqual(len(ts), len(set(ts)))

    def test_identity_schemas(self):
        # Independent of symbolic arithmetic. Account for every shared group.
        saved = json.loads(gzip.decompress(FILE.read_bytes()))
        ids = {t: i for i, t in enumerate(t for n in range(5) for t in trees(n))}
        for mode in ("lifted", "principal"):
            expected = []
            for b in (one, x, y, z):
                rs = [recover(a, b) for a in (one, x, y, z)]
                copies = [b] + [EML(r, one) for r in rs]
                if mode == "lifted":
                    expected.append(rs)
                    copies.extend(recover(a, EML(b, one)) for a in (one, x, y, z))
                elif b == one:
                    copies.append(recover(one, EML(one, one)))
                expected.append(copies)
                for c in (x, y, z):
                    expected.append([EML(r, c) for r in rs])
            self.assertEqual({frozenset(ids[t] for t in g) for g in expected},
                             set(map(frozenset, saved["shared"][mode])))

    def test_certificates(self):
        saved = json.loads(gzip.decompress(FILE.read_bytes()))
        data, ts = search()
        self.assertEqual(data, saved)
        self.assertEqual(len(ts), 15764)
        for mode, expected in (("lifted", 20), ("principal", 16)):
            self.assertEqual(len(data["shared"][mode]), expected)
            for case in data["runs"][mode].values():
                self.assertEqual(case["counts"]["exact"], 3236)
                for g in case["groups"]:
                    self.assertTrue(all(case["rows"][i][0] == "exact" for i in g))
        self.assertEqual(checks(saved), json.loads((HERE / "eml_balls.json").read_text()))
