"""Unit tests for ``eml/nonelem_collapse.py``."""
from __future__ import annotations

import unittest

from eml.nonelem_collapse import (
    NONELEM_SPECS,
    benchmark_elementary_collapses,
    eval_zeta_euler_rhp_check,
    verify_differential_jet_collapses,
)


class TestNonElemCollapse(unittest.TestCase):
    def test_differential_jet_and_functional_collapses(self) -> None:
        res = verify_differential_jet_collapses(dps=80)
        self.assertGreaterEqual(len(NONELEM_SPECS), 6)
        for name, rec in res.items():
            self.assertTrue(rec["passed"], f"{name} failed: {rec}")

    def test_zeta_euler_product_rhp_chamber(self) -> None:
        res = eval_zeta_euler_rhp_check([1.6 + 0.5j, 2.0 + 3.1j, 2.5 - 1.4j, 3.0 + 14.13j], primes_limit=200)
        self.assertTrue(res["all_factors_in_rhp_cut_free"])
        self.assertGreater(res["min_re_euler_factor"], 0.0)
        self.assertLess(res["max_trunc_err_re_gt_1_5"], 1e-2)

    def test_elementary_fsq_to_eml_collapses(self) -> None:
        res = benchmark_elementary_collapses()
        for name, rec in res.items():
            self.assertTrue(rec["passed"], f"{name} failed: {rec}")


if __name__ == "__main__":
    unittest.main()
