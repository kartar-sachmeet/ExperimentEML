"""Unit tests for the EML Wilkie frontier: V_AbBij, STS(9), ZMod 4, and Lean parity."""
from __future__ import annotations

import cmath
import json
import random
import unittest
from pathlib import Path

from experiments.wilkie_frontier import run_wilkie_frontier as wf

ROOT = Path(__file__).resolve().parents[1]


def eval_complex(node, env):
    if node == "1":
        return 1.0 + 0j
    if isinstance(node, str):
        return env[node]
    return cmath.exp(eval_complex(node[1], env)) - cmath.log(eval_complex(node[2], env))


class TestWilkieFrontier(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.r6 = json.loads((ROOT / "laws/rules_n6_xy.json").read_text())
        cls.r7 = json.loads((ROOT / "laws/rules_n7_xy.json").read_text())
        cls.r6_map = {r["name"]: r for r in cls.r6}
        cls.r7_map = {r["name"]: r for r in cls.r7}
        cls.wfc = json.loads((ROOT / "docs/research/WILKIE_FINITE_COUNTERMODELS.json").read_text())
        cls.tb = json.loads((ROOT / "docs/research/FSQ_TRACK_B_EGRAPH.json").read_text())
        cls.surv123 = cls.tb["corpora"]["7"]["runs"]["both_2"]["wilkie_survivors"]
        cls.report = json.loads((ROOT / "docs/research/EML_WILKIE_FINITE_BASIS.json").read_text())

    def test_v_abbij_exact_classification(self) -> None:
        n6_dist = [r["name"] for r in self.r6 if not wf.is_abbij_identity(r["lhs"], r["rhs"])]
        self.assertEqual(n6_dist, ["law_63", "law_114", "law_115"])
        self.assertEqual(len(self.r6) - len(n6_dist), 113)

        # All 29 historical n=6 Wilkie candidates lie in V_AbBij
        for item in self.wfc["results"]:
            r = self.r6_map[item["rule"]]
            self.assertTrue(wf.is_abbij_identity(r["lhs"], r["rhs"]), item["rule"])

        # n=7: 1385 in V_AbBij, 90 distributive (all real-line), 123/123 Wilkie survivors in V_AbBij
        n7_dist = [r for r in self.r7 if not wf.is_abbij_identity(r["lhs"], r["rhs"])]
        self.assertEqual(len(n7_dist), 90)
        self.assertTrue(all(r["label"] == "real-line" for r in n7_dist))
        for name in self.surv123:
            r = self.r7_map[name]
            self.assertTrue(wf.is_abbij_identity(r["lhs"], r["rhs"]), name)

    def test_law10z_flat_complex_soundness(self) -> None:
        lhs = wf.parse_term(wf.LAW10Z_LHS)
        rhs = wf.parse_term(wf.LAW10Z_RHS)
        self.assertTrue(wf.is_abbij_identity(wf.LAW10Z_LHS, wf.LAW10Z_RHS))
        rng = random.Random(2026)
        for _ in range(100):
            env = {v: complex(rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5)) for v in ("x", "y", "z")}
            self.assertLess(abs(eval_complex(lhs, env) - eval_complex(rhs, env)), 1e-11)

    def test_sts9_countermodel_separates_all_10_undecided_w6_and_law10z(self) -> None:
        op = wf.build_sts9_magma()
        # Holds all 17 size<=5 laws unconditionally
        for i in range(17):
            r = self.r6_map[f"law_{i}"]
            ok, wit = wf.holds_2var(wf.parse_term(r["lhs"]), wf.parse_term(r["rhs"]), op)
            self.assertTrue(ok, f"law_{i} failed at {wit}")

        # Falsifies law_10_z
        ok10z, wit10z = wf.holds_3var(wf.parse_term(wf.LAW10Z_LHS), wf.parse_term(wf.LAW10Z_RHS), op)
        self.assertFalse(ok10z)
        self.assertEqual(wit10z, (1, 2, 4))

        # Falsifies all 10 undecided size-6 Wilkie candidates
        for name in wf.UNDECIDED_W6:
            r = self.r6_map[name]
            ok, wit = wf.holds_2var(wf.parse_term(r["lhs"]), wf.parse_term(r["rhs"]), op)
            self.assertFalse(ok, f"{name} unexpectedly held in STS(9)")
            self.assertIsNotNone(wit)

        # Falsifies 91/123 n=7 Wilkie survivors (93/123 with 3-swap involution)
        fail_w7 = sum(
            1
            for n in self.surv123
            if not wf.holds_2var(wf.parse_term(self.r7_map[n]["lhs"]), wf.parse_term(self.r7_map[n]["rhs"]), op)[0]
        )
        self.assertEqual(fail_w7, 91)

    def test_z4_swap_countermodel_separates_all_93_distributive_laws(self) -> None:
        op = wf.build_z4_swap_magma()
        # Holds all 4 V_AbBij axioms
        for name in ("law_0", "law_1", "law_6"):
            r = self.r6_map[name]
            self.assertTrue(wf.holds_2var(wf.parse_term(r["lhs"]), wf.parse_term(r["rhs"]), op)[0])
        self.assertTrue(wf.holds_3var(wf.parse_term(wf.LAW10Z_LHS), wf.parse_term(wf.LAW10Z_RHS), op)[0])

        # Holds all 113 V_AbBij laws of n=6 and falsifies all 3 distributive laws
        for r in self.r6:
            expected = r["name"] not in wf.DISTRIBUTIVE_N6
            ok, _ = wf.holds_2var(wf.parse_term(r["lhs"]), wf.parse_term(r["rhs"]), op)
            self.assertEqual(ok, expected, r["name"])

        # Holds all 1385 V_AbBij laws of n=7 and falsifies all 90 distributive laws
        dist_fails = 0
        for r in self.r7:
            in_v = wf.is_abbij_identity(r["lhs"], r["rhs"])
            ok, _ = wf.holds_2var(wf.parse_term(r["lhs"]), wf.parse_term(r["rhs"]), op)
            if in_v:
                self.assertTrue(ok, r["name"])
            else:
                self.assertFalse(ok, r["name"])
                dist_fails += 1
        self.assertEqual(dist_fails, 90)

    def test_distributive_frontier_hom_collapse_and_underflow_phantoms(self) -> None:
        import mpmath as mp

        # All 89 true non-V_AbBij laws (3 at n=6, 86 at n=7) are proved by V_AbBij + Hom(h);
        # the ONLY 4 escaping laws are the mathematically false neg_real underflow phantoms.
        all_dist = [r for r in self.r6 if not wf.is_abbij_identity(r["lhs"], r["rhs"])] + [
            r for r in self.r7 if not wf.is_abbij_identity(r["lhs"], r["rhs"])
        ]
        escaped = [r["name"] for r in all_dist if not wf.is_abbij_hom_identity(r["lhs"], r["rhs"])]
        self.assertEqual(escaped, wf.UNDERFLOW_PHANTOMS_N7)
        self.assertEqual(len(all_dist) - len(escaped), 89)

        # Verify at 500-digit precision that all 4 underflow phantoms are genuinely FALSE on neg_real
        mp.mp.dps = 500

        def eval_mp(node, x, y):
            if node == "1":
                return mp.mpf(1)
            if node == "x":
                return x
            if node == "y":
                return y
            return mp.exp(eval_mp(node[1], x, y)) - mp.log(eval_mp(node[2], x, y))

        for name in wf.UNDERFLOW_PHANTOMS_N7:
            r = self.r7_map[name]
            lv = eval_mp(wf.parse_term(r["lhs"]), mp.mpf("-0.5"), mp.mpf("-0.7"))
            rv = eval_mp(wf.parse_term(r["rhs"]), mp.mpf("-0.5"), mp.mpf("-0.7"))
            self.assertGreater(abs(lv - rv), mp.mpf("1e-300"), name)

        # Verify Z2Id (order-2 affine magma) holds all 17 Schema A laws and falsifies all 72 Schema B laws
        op_z2 = wf.build_z2_id_magma()
        for name in wf.AFF_DIST_N7:
            r = self.r7_map[name]
            self.assertTrue(wf.holds_2var(wf.parse_term(r["lhs"]), wf.parse_term(r["rhs"]), op_z2)[0], name)
        schema_b = [
            r for r in all_dist
            if r["name"] not in set(wf.AFF_DIST_N7) and r["name"] not in set(wf.UNDERFLOW_PHANTOMS_N7)
        ]
        self.assertEqual(len(schema_b), 72)
        for r in schema_b:
            self.assertFalse(wf.holds_2var(wf.parse_term(r["lhs"]), wf.parse_term(r["rhs"]), op_z2)[0], r["name"])

    def test_lean_law_parity_and_json_report(self) -> None:
        parity = wf.verify_lean_law_parity(self.r6_map)
        self.assertEqual(parity["checked"], 31)
        self.assertEqual(parity["mismatches"], [])
        dist_parity = wf.verify_lean_distributive_parity(self.r7_map)
        self.assertEqual(dist_parity["checked"], 4)
        self.assertEqual(dist_parity["mismatches"], [])
        self.assertEqual(self.report["variety_V_AbBij"]["n6_in_V_AbBij"], 113)
        self.assertEqual(self.report["variety_V_AbBij"]["n7_in_V_AbBij"], 1385)
        self.assertEqual(self.report["countermodel_STS9"]["undecided_w6_falsified_count"], 10)
        self.assertEqual(self.report["countermodel_Z4Swap"]["n7_distributive_falsified_count"], 90)
        self.assertEqual(self.report["distributive_frontier"]["true_distributive_proved_by_V_AbBij_plus_Hom"], 89)
        self.assertEqual(self.report["distributive_frontier"]["z2_id_falsifies_schema_B"], 72)
        self.assertEqual(self.report["fsq_egraph_runs"]["n7_wilkie123_plus_l10z_s3"]["unsound_merges"], 0)
        self.assertEqual(self.report["fsq_egraph_runs"]["n7_wilkie123_plus_l10z_s3"]["wilkie_remaining_of_123"], 69)

    def test_track_a_n8_and_track_b_size8_23_post_hom_discoveries(self) -> None:
        import mpmath as mp

        ta = json.loads((ROOT / "experiments/wilkie_frontier/track_a_n8_audit.json").read_text())
        tb = json.loads((ROOT / "experiments/wilkie_frontier/track_b_size8_23.json").read_text())

        # Track A: exhaustive n=7 confirms 0 escaping; exhaustive n=8 discovers 7 exact (8,7) laws
        self.assertEqual(ta["n7"]["true_new_500dps"], 0)
        self.assertEqual(ta["n8"]["true_new_500dps"], 7)
        self.assertEqual(len(ta["n8"]["samples"]), 7)
        for item in ta["n8"]["samples"]:
            self.assertEqual((item["s1"], item["s2"]), (8, 7))
            self.assertFalse(wf.is_abbij_hom_identity(item["lhs"], item["rhs"]))

        # Track B: all 5 polynomial-factorization laws verified at 200 dps and escape monomial Hom(h)
        by_name = {x["name"]: x for x in tb["identities"]}
        self.assertEqual(len(by_name), 5)
        for name, item in by_name.items():
            self.assertTrue(item["verified_200dps"], name)
            self.assertTrue(item["escapes_5_axioms"], name)
        self.assertEqual((by_name["diff_of_squares_exp_x"]["lhs_size"], by_name["diff_of_squares_exp_x"]["rhs_size"]), (12, 17))
        self.assertEqual((by_name["bilinear_factor_ex_ey_pure_minus"]["lhs_size"], by_name["bilinear_factor_ex_ey_pure_minus"]["rhs_size"]), (20, 9))

        # Independent 200-dps spot-check of the n=8 1-var fraction-clearing law at x = 0.37
        mp.mp.dps = 200
        def eval_mp(node, x, y):
            if node == "1": return mp.mpf(1)
            if node == "x": return x
            if node == "y": return y
            return mp.exp(eval_mp(node[1], x, y)) - mp.log(eval_mp(node[2], x, y))

        fc1 = ta["n8"]["samples"][3]
        lv = eval_mp(wf.parse_term(fc1["lhs"]), mp.mpf("0.37"), mp.mpf("0.61"))
        rv = eval_mp(wf.parse_term(fc1["rhs"]), mp.mpf("0.37"), mp.mpf("0.61"))
        self.assertLess(abs(lv - rv), mp.mpf("1e-190"))


if __name__ == "__main__":
    unittest.main()
