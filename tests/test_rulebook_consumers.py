"""Rulebook consumers see only live rules; the pipeline never exports a rule
its last soundness round refuted."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eml import laws, rulebook, symmetry               # noqa: E402
from eml.canonical import deserialize                  # noqa: E402
from eml.constants import log_template as L            # noqa: E402
from eml.tree import EML, one, var                     # noqa: E402

x, ONE = var("x"), one()
REFUTED = ("ffffff0001ffffff0001080000", "ffff0801ffffff0801ff080000")


def _book(d):
    live = dict(laws.judge(EML(L(x), ONE), x).record(), name="live_0")
    dead = dict(laws.judge(*(deserialize(bytes.fromhex(h)) for h in REFUTED)).record(),
                name="dead_0")
    stale = {k: v for k, v in live.items() if k != "verifier"}
    stale["name"] = "stale_0"
    probes = dict(laws.judge(EML(L(x), ONE), x, random_search=False).record(), name="probes_0")
    p = Path(d) / "rules.json"
    p.write_text(json.dumps([live, dead, stale, probes]))
    return p


class LiveLoaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = _book(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_rulebook_live(self):
        self.assertEqual([r["name"] for r in rulebook.live(self.path)], ["live_0"])
        self.assertEqual(len(rulebook.load(self.path)), 4)

    def test_symmetry_loader(self):
        self.assertEqual([r.name for r in symmetry.load_rules(self.path)], ["live_0"])

    def test_conj_action_does_not_count_empty_claims_as_sound(self):
        allr = symmetry.load_rules(self.path, live_only=False)
        dead = [r for r in allr if r.name == "dead_0"]
        res = symmetry.conj_action_xi(dead, n_random=1)
        self.assertEqual(res["sound_at_probes"], 0)
        self.assertEqual(res["invariant_under_i_to_minus_i"], 0)
        self.assertEqual([r["name"] for r in res["no_claimed_strata"]], ["dead_0"])
        res = symmetry.conj_action_xy(dead, n_random=1)
        self.assertEqual(res["hold_with_low_branch_on_all_claimed_strata"], 0)

    def test_crossref_basis(self):
        from experiments import exp8_crossref
        self.assertEqual([r.name for r in exp8_crossref.rules_from(self.path)], ["live_0"])

    def test_discovery_basis(self):
        from eml import discovery_pipeline
        self.assertEqual([r.name for r in discovery_pipeline.load_n6_basis(self.path)], ["live_0"])

    def test_sector_catalogue(self):
        from experiments import exp8_sector_catalogue
        self.assertEqual(exp8_sector_catalogue.process_rulebook(self.path)["total_rules"], 1)

    def test_exp9_identities_basis(self):
        try:
            from experiments import exp9_identities
        except ImportError as e:            # torch
            self.skipTest(str(e))
        self.assertEqual(len(exp9_identities.basis_pairs(self.path)), 1)


class SoundnessLoopTests(unittest.TestCase):
    """Three rounds of injected soundness failures (the last one on a rule of
    size >= 5, so the Wilkie pass sees it): the refuted rule is neither
    exported positive nor usable in memory."""

    @classmethod
    def setUpClass(cls):
        from eml import ruler
        from experiments import exp8_laws
        cls.injected, cls.wilkie_jobs = [], []

        def fake_soundness(identities, *a, **k):
            pool = [i for i in identities if i.alive and i not in cls.injected]
            if len(cls.injected) == 2:
                pool = [i for i in pool if i.size >= 5] or pool
            idn = pool[0]
            cls.injected.append(idn)
            probe = laws.Identity(idn.lhs, idn.rhs, dict(idn.status), dict(idn.reason))
            for s in probe.holds:
                probe.status[s], probe.reason[s] = "fails", "counterexample"
            return [(idn, probe)]

        real_all = ruler.derivable_all

        def spy(jobs, *a, **k):
            if jobs and jobs[0][3] == -1:              # the Wilkie pass
                cls.wilkie_jobs.extend(jobs)
            return real_all(jobs, *a, **k)

        orig = exp8_laws.soundness
        exp8_laws.soundness, ruler.derivable_all = fake_soundness, spy
        try:
            cls.res = exp8_laws.run(5, ("1", "x"), lean=False, wilkie=True, schemas=False,
                                    verbose=False, workers=4)
        finally:
            exp8_laws.soundness, ruler.derivable_all = orig, real_all

    def test_three_rounds_ran(self):
        self.assertEqual(len(self.injected), 3)
        self.assertGreaterEqual(self.injected[-1].size, 5)
        self.assertTrue(self.res["summary"]["soundness_unresolved"])

    def test_refuted_rules_are_not_exported_positive(self):
        bad = {(i.lhs, i.rhs) for i in self.injected}
        for rec in self.res["rules"]:
            key = (deserialize(bytes.fromhex(rec["lhs_hex"])), deserialize(bytes.fromhex(rec["rhs_hex"])))
            if key in bad:
                self.assertNotIn(rulebook.grade(rec), rulebook.POSITIVE, rec["name"])

    def test_in_memory_rules_are_demoted(self):
        from eml import ruler
        from eml.lawlib import STRATA
        last = self.injected[-1]
        rules = self.res["selection"].rules
        r = next(q for q in rules if q.lhs == last.lhs and q.rhs == last.rhs)
        self.assertEqual(r.profile, last.holds)
        self.assertEqual(r.profile, ())
        self.assertFalse(r.free and r.global_)
        # The injected refutation is fake (the identity is true), so other
        # rules may still derive it; the demoted rule itself must not.
        ok, _ = ruler.derivable(last.lhs, last.rhs, tuple(STRATA), [r], ruler.Budget())
        self.assertFalse(ok)

    def test_wilkie_sees_the_demoted_profile(self):
        last = self.injected[-1]
        jobs = [j for j in self.wilkie_jobs if j[0] == last.lhs and j[1] == last.rhs]
        self.assertTrue(all(j[2] == () for j in jobs), jobs)


class SymmetryConclusiveTests(unittest.TestCase):
    def test_all_unevaluable_probes_are_not_success(self):
        live = laws.judge(EML(L(x), ONE), x)
        rec = symmetry.RuleRec(live.lhs, live.rhs, live.holds, "r", False, live.label, {})
        orig = symmetry.law_status
        symmetry.law_status = lambda *a, **k: {"equal": 0, "differ": 0, "unknown": 0,
                                               "unevaluable": 9}
        try:
            xy = symmetry.conj_action_xy([rec], n_random=1)
            xi = symmetry.conj_action_xi([rec], n_random=1)
        finally:
            symmetry.law_status = orig
        self.assertEqual(xy["hold_with_low_branch_on_all_claimed_strata"], 0)
        self.assertEqual(xi["sound_at_probes"], 0)
        self.assertEqual(xi["invariant_under_i_to_minus_i"], 0)


class SoundnessLostHoldsTests(unittest.TestCase):
    """A fresh pass that leaves a held stratum unchecked demotes it too."""

    def test_holds_to_unchecked_is_reported(self):
        from eml.tree import EML, Leaf
        from experiments import exp8_laws
        idn = laws.judge(EML(Leaf(1), Leaf(0)), EML(Leaf(1), Leaf(0)))
        self.assertIn("neg_real", idn.holds)
        orig = laws._boundary_search

        def fake(probe, *a, **k):
            orig(probe, *a, **k)
            probe.status["neg_real"], probe.reason["neg_real"] = "unchecked", "boundary-unevaluable"
        laws._boundary_search = fake
        try:
            bad = exp8_laws.soundness([idn])
        finally:
            laws._boundary_search = orig
        self.assertEqual(len(bad), 1)
        self.assertNotIn("neg_real", bad[0][1].holds)
        rec = exp8_laws._unsound_record(*bad[0])
        self.assertEqual(rec["strata"], ["neg_real"])
        self.assertEqual(rec["filters"], {"neg_real": "unchecked: boundary-unevaluable"})

    def test_lawi_120_fresh_pass(self):
        # Real trees, default seeds: whatever the fresh pass does to a held
        # stratum, losing it (to fails or unchecked) must be reported.
        import json
        from eml.canonical import deserialize
        from experiments import exp8_laws
        r = next(q for q in json.load(open(ROOT / "laws" / "rules_n6_xi.json"))
                 if q["name"] == "lawi_120")
        idn = laws.judge(deserialize(bytes.fromhex(r["lhs_hex"])),
                         deserialize(bytes.fromhex(r["rhs_hex"])))
        (probe,) = exp8_laws.fresh_pass([idn])
        lost = set(idn.holds) - set(probe.holds)
        bad = exp8_laws.soundness([idn])
        self.assertEqual(bool(lost), bool(bad), (idn.holds, probe.holds, probe.reason))
        # the reviewer's case: judge holds neg_real, the fresh boundary pass
        # leaves it unchecked (boundary-unevaluable)
        self.assertIn("neg_real", lost)
        if bad:
            self.assertEqual(set(exp8_laws._unsound_record(*bad[0])["strata"]), lost)


class RejudgeFreshPassTests(unittest.TestCase):
    def test_rejudge_applies_the_fresh_pass(self):
        import json
        from experiments import exp8_rejudge_rulebook as RJ
        rec = next(q for q in json.load(open(ROOT / "laws" / "rules_n6_xi.json"))
                   if q["name"] == "lawi_120")
        (out,) = RJ._chunk([rec])
        self.assertNotIn("neg_real", out["holds"])
        self.assertEqual(out["unchecked"].get("neg_real"), "boundary-unevaluable")
        self.assertEqual(out["rejudge"]["fresh_pass_lost"], ["neg_real"])
        self.assertNotEqual(out["label"], "global")


class DeterministicSummaryTests(unittest.TestCase):
    def test_summary_records_mode_budget_stops_and_digest(self):
        from eml import ruler
        from experiments import exp8_laws
        b = ruler.Budget(seconds=float("inf"))
        r1 = exp8_laws.run(4, ("1", "x"), budget=b, lean=False, wilkie=False, schemas=False,
                           verbose=False, workers=2)
        r2 = exp8_laws.run(4, ("1", "x"), budget=b, lean=False, wilkie=False, schemas=False,
                           verbose=False, workers=2)
        s1, s2 = r1["summary"], r2["summary"]
        for k in ("derivability", "survivor_digest", "budget", "saturation_stops"):
            self.assertIn(k, s1)
        self.assertEqual(s1["derivability"], "empirical")          # probe-graded rules fire
        self.assertEqual(s1["tiers"]["sound"]["derivability"], "sound")
        self.assertEqual(s1["tiers"]["sound"]["rules_sha256"], s2["tiers"]["sound"]["rules_sha256"])
        self.assertEqual(s1["tiers"]["empirical"]["rules_sha256"], s1["rules_sha256"])
        self.assertEqual(s1["survivor_digest"], s2["survivor_digest"])
        self.assertEqual((s1["basis"], s1["derived"]), (s2["basis"], s2["derived"]))
        self.assertNotIn("seconds", s1["saturation_stops"])
        line = exp8_laws.headline(s1)
        self.assertIn("sound", json.dumps(line))


if __name__ == "__main__":
    unittest.main()
