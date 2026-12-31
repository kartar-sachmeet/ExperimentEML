import json
import unittest
from collections import Counter
from unittest.mock import patch

import numpy as np

from experiments.fsq_discovery_experiment.track_a_hunter import run_track_a as a


class TrackATest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with np.errstate(all="ignore"):
            cls.targets = a.dataset()
        cls.test = [t for t in cls.targets if t.split != "train"]

    def test_split(self):
        self.assertEqual(set(range(1, 17)), {t.size for t in self.test})
        self.assertLessEqual(max(t.size for t in self.targets if t.split == "train"), 12)
        for name in a.SPLITS:
            group = [t for t in self.test if t.split == name]
            self.assertTrue(any(t.multi for t in group))
            self.assertTrue(any(t.additive for t in group))
        bank = np.stack([t.value.proj for t in self.targets])
        for i, z in enumerate(bank):
            delta = abs(bank[:i] - z)
            scale = np.maximum(1, np.maximum(abs(bank[:i]), abs(z)))
            self.assertFalse(np.any(np.all(delta <= 1e-5 * scale, axis=1)))

    def test_sheet_subgoal(self):
        t = next(t for t in self.test if t.multi)
        seq = (a.EXP, a.HOLE)
        flat = a.parse(seq, t, False, Counter())
        typed = a.parse(seq, t, True, Counter())
        self.assertEqual(flat.sub_dir[1], 3)
        self.assertEqual(typed.sub_dir[1], 2)
        self.assertFalse(typed.dead)
        self.assertFalse(
            np.allclose(a.memory(t, True), a.features(t.value.proj, np.log(t.value.proj)))
        )
        impossible = a.parse((a.E, a.HOLE, a.X), t, True, Counter())
        self.assertTrue(impossible.dead)

    def test_nonunique_and_cancellation(self):
        t = self.test[0]
        p = a.parse((a.E, a.HOLE, a.X), t, False, Counter())
        self.assertEqual(p.sub_dir[1], 3)
        tally = Counter()
        with patch.object(t.value, "proj", np.exp(a.h.HUNTER_PROBES_X)):
            p = a.parse((a.E, a.X, a.HOLE), t, True, tally)
            self.assertFalse(p.dead)
            self.assertEqual(tally["UNKNOWN"], 1)
        with patch.object(t.value, "log_v", np.zeros(8, complex)):
            p = a.parse((a.EXP, a.EXP, a.HOLE), t, True, tally)
            self.assertFalse(p.dead)
            self.assertEqual(tally["UNKNOWN"], 2)

    def test_all_held_out_prefixes(self):
        with np.errstate(all="ignore"):
            for typed in (False, True):
                audit = a.audit(self.test, typed)
                self.assertEqual(audit["false_prunes"], 0)
                self.assertEqual(audit["prefixes"], sum(len(t.seq) for t in self.test))

    def test_verification(self):
        for t in (next(t for t in self.test if t.multi), next(t for t in self.test if t.additive)):
            self.assertTrue(a.verify(t.seq, t.seq))
            self.assertFalse(a.verify((a.X,), t.seq))

    def test_censoring(self):
        rows = [
            {"tried": k, "found": hit, "pops": k, "dead": 0}
            for k, hit in [(3, (a.X,)), (18, None), (100, None)]
        ]
        s = a.summarize(rows)
        self.assertEqual(s["solved"], 1)
        self.assertEqual(s["median_tried"], 18)
        self.assertIsNone(s["median_candidates"])

    def test_saved_run(self):
        data = json.loads(a.OUT.with_suffix(".json").read_text())
        self.assertEqual([list(t.seq) for t in self.test], [r["seq"] for r in data["targets"]])
        self.assertEqual(len({arm["training"]["params"] for arm in data["arms"].values()}), 1)
        for arm in data["arms"].values():
            self.assertEqual(arm["audit"]["false_prunes"], 0)
            for mode in ("pure", "learned"):
                rows = arm[mode]["rows"]
                self.assertEqual(len(rows), len(self.test))
                self.assertEqual(a.summarize(rows), arm[mode]["summary"]["all"])
                for r, t in zip(rows, self.test):
                    self.assertLessEqual(r["tried"], a.BUDGET)
                    self.assertLessEqual(r["pops"], a.POP_LIMIT)
                    if r["found"]:
                        self.assertTrue(a.verify(tuple(r["found"]), t.seq))


if __name__ == "__main__":
    unittest.main()
