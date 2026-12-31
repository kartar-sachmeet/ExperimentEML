"""Track B, including a shared left/right subtree that exposes C2 leakage."""
import json
import subprocess
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from experiments.fsq_discovery_experiment.track_b_egraph.run import (
    CRATE, OUT, HERE, corpus, ej, run, staircase,
)
from experiments.fsq_discovery_experiment.track_b_egraph.parity import reference


class TrackB(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run(["cargo", "build", "--release", "--offline"], cwd=CRATE, check=True)
        cls.book = json.loads(OUT.read_text())["corpora"]
        cls.records, cls.rules = corpus(6)
        cls.tmp = TemporaryDirectory(dir=CRATE / "target")
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.path = Path(cls.tmp.name) / "jobs"

    def test_parity(self):
        actual = {}
        for mode in ("flat", "congruent", "both"):
            if mode == "flat":
                ej.write_jobs(self.records, self.rules, self.path)
            else:
                staircase(6, mode, self.rules, self.path)
            for slack in (1, 2):
                jobs = run(self.path, slack)["jobs"]
                actual[slack, mode] = [j["derived"] for j in jobs]
                self.assertTrue(all(j["stop"] == "saturated" and j["unsound_merges"] == 0 for j in jobs))
                self.assertEqual(sorted(j["name"] for j in jobs if j["derived"]),
                                 self.book["6"]["runs"][f"{mode}_{slack}"]["derived_names"])
        checks = list(reference())
        self.assertEqual(len(checks), 102)
        for slack, mode, i, ok in checks:
            self.assertEqual(actual[slack, mode][i], ok, (slack, mode, i))

    def test_slots(self):
        # One admitted source. Force the same node to be live in both slots.
        for index, restricted in ((6, True), (0, False), (12, True)):
            rule = self.rules[index]
            staircase(6, "both", [rule], self.path)
            a, b = ej.prefix(rule.lhs), ej.prefix(rule.rhs)
            cases = [(a, b), ("E"+a+"0", "E"+b+"0"), ("E0"+a, "E0"+b),
                     ("E"+a+a, "E"+b+b), ("E"+a+a, "E"+b+a)]
            with self.path.open("a") as f:
                for i, (x, y) in enumerate(cases):
                    f.write(f"rule\tt{i}\t10\t{x}\t{y}\t63\t63\tf\t\t-\n")
            jobs = run(self.path, 1, only="1,2,3,4,5")["jobs"]
            self.assertEqual([j["derived"] for j in jobs],
                             [True, True, not restricted, not restricted, True], rule.name)
            self.assertEqual(jobs[0]["full"], not restricted)

    def test_denied_rules(self):
        _, rules = corpus(7)
        labels = json.loads((HERE / "labels7.json").read_text())
        staircase(7, "both", rules, self.path)
        rows = [s.split("\t") for s in self.path.read_text().splitlines() if s.startswith("rule")]
        denied = [r for r in rows if labels[r[1]] in ("FAIL", "UNKNOWN")]
        self.assertEqual(len(denied), 38)
        self.assertTrue(all(not r[8] for r in denied))

    def test_report(self):
        for n, count in (("6", 116), ("7", 1475)):
            b = self.book[n]
            self.assertEqual(sum(b["classification"].values()), count)
            self.assertEqual(len(b["runs"]), 6)
            for mode, row in b["runs"].items():
                self.assertEqual(row["saturated"], count)
                self.assertEqual(row["unsound_merges"], 0)
                self.assertEqual(len(set(row["derived_names"])), row["derived"])
                if n == "7":
                    self.assertEqual(row["wilkie_derived"] + len(row["wilkie_survivors"]), 373)
                    self.assertFalse(set(row["wilkie_survivors"]) & set(row["derived_names"]))

    def test_w2_flat_guard_and_scaled_log(self):
        from eml.tree import EML, Leaf
        from experiments.fsq_discovery_experiment.track_b_egraph.classify import classify
        rule = self.rules[21]
        self.assertEqual(classify((rule.lhs, rule.rhs)), "ROOT_OR_EXP_ONLY")
        self.assertEqual(classify((EML(Leaf(0), rule.lhs), EML(Leaf(0), rule.rhs))), "FAIL")
        staircase(6, "both", [rule], self.path)
        # This n=6 law also has an unmatched flat site ruler cannot discharge.
        self.assertEqual(self.path.read_text().splitlines()[-1].split("\t")[8], "")
