import random
import unittest

import mpmath as mp
import numpy as np
import torch

from eml.covering import parse_prefix
from eml.discovery_primitives import TypedDag, eval_dag_mp
from experiments.fsq_discovery_experiment.track_c_mitm_diff import (
    typed_law_diffusion as l,
)
from experiments.fsq_discovery_experiment.track_c_mitm_diff import typed_mitm as m


class MitmTests(unittest.TestCase):
    def setUp(self):
        d = self.d = TypedDag()
        self.x, self.y, self.s, self.t = leaves = [
            d.var_f("x"),
            d.var_f("y"),
            d.var_s("s"),
            d.var_s("t"),
        ]
        self.dec = m.TypedMitmDecoder(d, leaves, m.probes(1, 3), m.probes(2, 4))

    def test_floor_alias_rejected(self):
        d, dec = self.d, self.dec
        u = d.deck(self.s, 1)
        self.assertNotEqual(dec.key(dec.value(u)), dec.key(dec.value(self.s)))
        with mp.workdps(120):
            refs = [eval_dag_mp(d, u, p, dps=120) for p in dec.points]
            self.assertFalse(dec.confirmed(self.s, refs))
        self.assertEqual(dec.decode(u), u)

    def test_q_residual_and_jet(self):
        v = self.dec.value(self.d.sub_ss_q(self.s, self.t))
        key = self.dec.key(v)
        self.assertIn(key, self.dec.banks[m.Q])
        v.jets["s"] += 1
        self.assertNotEqual(key, self.dec.key(v))
        v.jets["s"] -= 1
        v.r += 1
        self.assertNotEqual(key, self.dec.key(v))

    def test_unseen_samples(self):
        d = TypedDag()
        x, y = d.var_f("x"), d.var_f("y")
        z = np.array([0.4 + 0.3j])
        dec = m.TypedMitmDecoder(
            d, [x], {"x": (z, m.F), "y": (z, m.F)}, {"x": (z, m.F), "y": (z + 1, m.F)}
        )
        self.assertIsNone(dec.decode(y))
        self.assertGreater(dec.stats["rejected"], 0)

    def test_suite(self):
        flat, typed = m.benchmark().values()
        self.assertEqual(typed["solved"], typed["total"])
        self.assertEqual(typed["floor_recovered"], 4)
        self.assertEqual(typed["collision_pct"], 0)
        self.assertGreater(flat["collision_pct"], 0)
        self.assertEqual(flat["floor_recovered"], 0)
        self.assertTrue(all(flat["hits"]["strip"].values()))
        self.assertGreater(typed["stats"]["INFEASIBLE"], 0)


class LawTests(unittest.TestCase):
    def test_every_hole(self):
        h = l.HOLE
        for eq in ("=FF", "=FS", "=QQ", "=FQ", "=SS"):
            seq = (l.TYPED.index(eq), h, h)
            for i in (1, 2):
                allowed = l.allowed(seq, i, True)
                self.assertTrue(allowed)
                self.assertEqual({l.SIG[l.TYPED[j]][0] for j in allowed}, {eq[i]})
        with self.assertRaises(ValueError):
            l.parse((l.TYPED.index("=FF"), l.TYPED.index("x"), h), True)

    def test_codec(self):
        a, b = map(parse_prefix, ("E x E E x y 1", "E 1 E E 1 y 1"))
        self.assertEqual(l.typed_tree(a), ["LOG_S", "y"])
        self.assertEqual(l.normalize(a), b)
        self.assertEqual(l.canonical(a, b), l.canonical(b, a))
        self.assertFalse(set(l.TYPED) & set(l.FLAT[:4] + ("M_GADG", "M_GADG_EML")))
        d, roots = l.decode_typed(l.encode_typed(a, b))
        self.assertEqual(roots[0], roots[1])
        self.assertEqual(len(d), 2)

    def test_both_models(self):
        torch.set_num_threads(1)
        counts = []
        for typed in (False, True):
            model = l.TypedLawDiffusion(typed)
            counts.append(sum(p.numel() for p in model.parameters()))
            a, b = map(parse_prefix, ("E i 1", "E x 1"))
            row = (
                l.encode_typed(a, b)
                if typed
                else l.encode_flat(
                    {
                        "lhs": "E i 1",
                        "rhs": "E x 1",
                        "leaves": "1,x,i",
                        "holds": ["generic"],
                    }
                )
            )
            if not typed:
                self.assertEqual(l.decode_flat(row), (a, b))
            self.assertTrue(np.isfinite(model.fit([row], 2, 10)))
            for seed in range(10):
                s, labels = l.corrupt(row, typed, random.Random(seed))
                for i, t in labels.items():
                    self.assertIn(t, l.allowed(s, i, typed))
            samples = list(model.generate([0] * 5, 11))
            self.assertEqual(len(samples), 5)
            for s in samples:
                self.assertLessEqual(len(s), l.LIMIT)
                l.lower(s, typed)
        self.assertEqual(*counts)

    def test_scoring(self):
        pair = tuple(map(parse_prefix, ("E 1 E E 1 x 1", "E y E E y x 1")))
        seq = l.encode_flat(
            {
                "lhs": "E 1 E E 1 x 1",
                "rhs": "E y E E y x 1",
                "leaves": "1,x,y",
                "holds": ["generic"],
            }
        )
        false = l.encode_typed(parse_prefix("x"), parse_prefix("y"))
        r = l.score([seq], False, {l.canonical(*pair)}, l.law_probes(7))
        self.assertEqual(r["pass"], 1)
        self.assertEqual(r["novel"], 0)
        self.assertEqual(l.score([false], True, set(), l.law_probes(7))["pass"], 0)
