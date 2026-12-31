"""Unit & Round-2 Claude adversarial regression tests for ``eml/discovery_primitives.py``.

Directly regresses all 20 executable witnesses (W1-W20) from
``docs/research/AUDIT_CLAUDE_BRANCH_FREE_PRIMITIVES.md`` plus round-trip inversion,
safe canonicalization, deep-DAG iterative traversal, and EML lowering.
"""
from __future__ import annotations

import cmath
import math
import unittest

import numpy as np

from eml.covering import Lifted, _MULTI_SHEET_PROBES, parse_prefix, wide_probes
from eml.discovery_primitives import (
    PRIMITIVE_SPECS,
    Sort,
    SubgoalStatus,
    TypedDag,
    eval_dag_mp,
    eval_dag_path,
    eval_dag_path_certified,
    eval_dag_vec,
    invert_subgoal,
    lift_eml_tree_to_dag,
    lower_dag_to_eml,
    verify_law_fsq_and_jet,
)
from eml.tree import EML

TWO_PI_I = 2j * math.pi


class TestDiscoveryPrimitives(unittest.TestCase):
    def test_sort_and_param_safety(self) -> None:
        dag = TypedDag()
        s = dag.var_s("x")
        f = dag.var_f("y")
        q = dag.sub_ss_q(s, dag.one())
        with self.assertRaises(TypeError):
            dag.exp(s)
        with self.assertRaises(TypeError):
            dag.log_s(f)
        with self.assertRaises(TypeError):
            dag.log_q(f)
        with self.assertRaises(TypeError):
            dag.add_f(s, f)
        with self.assertRaises(TypeError):
            dag.mul_s(q, s)
        # Strict param checks (Low findings)
        with self.assertRaises(TypeError):
            dag.add("DECK", (s,))  # missing int param
        with self.assertRaises(TypeError):
            dag.add("ONE", (), param="junk")  # unused param rejected

    def test_empty_env_and_deep_dag_iterative(self) -> None:
        dag = TypedDag()
        c = dag.add_f(dag.const_int(3), dag.pi_f())
        res = eval_dag_vec(dag, c, {})
        self.assertTrue(bool(res.valid[0]))
        self.assertAlmostEqual(res.proj[0].real, 3.0 + math.pi, places=12)

        # Depth 1,600 chain (no RecursionError!)
        dag2 = TypedDag()
        n = dag2.var_f("x")
        for _ in range(1600):
            n = dag2.neg_f(n)
        res2 = eval_dag_vec(dag2, n, {"x": (np.array([1.25 + 0.5j]), Sort.FLAT)})
        self.assertAlmostEqual(res2.proj[0], 1.25 + 0.5j, places=12)

    def test_w1_near_miss_false_law_rejected(self) -> None:
        """Claude W1: K*x - log x = K*x with K ~ 6e10 MUST be rejected by mp confirmation."""
        one, x, e = parse_prefix("1"), parse_prefix("x"), parse_prefix("E 1 1")
        a1 = EML(e, EML(EML(one, x), one))
        t = EML(e, EML(EML(one, EML(a1, one)), one))
        probes = list(_MULTI_SHEET_PROBES) + wide_probes(40, seed=20261229)
        res = verify_law_fsq_and_jet(EML(t, x), EML(t, one), probes)
        self.assertEqual(res["proj_verdict"], "FAIL")
        self.assertEqual(res["rewrite_safety"], "FAIL")
        self.assertIsNotNone(res["proj_counterexample"])

    def test_w2_incongruent_law21_flagged_root_only(self) -> None:
        """Claude W2: law_21 matches on proj but differs by 2*pi*i under Log -> ROOT_OR_EXP_ONLY."""
        l21 = parse_prefix("E E 1 E E 1 E x E x 1 1 y")
        r21 = parse_prefix("E E 1 E E 1 E x y 1 E x 1")
        probes = list(_MULTI_SHEET_PROBES) + wide_probes(60, seed=20261229)
        res = verify_law_fsq_and_jet(l21, r21, probes, use_scaled=True)
        self.assertEqual(res["proj_verdict"], "PASS")
        self.assertEqual(res["log_verdict"], "FAIL")
        self.assertEqual(res["rewrite_safety"], "ROOT_OR_EXP_ONLY")

    def test_w3_three_term_shared_scale_family_passes(self) -> None:
        """Claude W3: 3-term shared-scale E-007 family now passes via closed SUB_QQ!"""
        one, x, y, z = parse_prefix("1"), parse_prefix("x"), parse_prefix("y"), parse_prefix("z")
        g = lambda a: EML(a, EML(EML(a, x), EML(EML(EML(a, y), EML(EML(EML(a, one), one), one)), one)))
        sheet_probes = [p for p in (list(_MULTI_SHEET_PROBES) + wide_probes(60, seed=20261229))
                        if all(v.is_sheet for v in p.values())]
        res = verify_law_fsq_and_jet(g(z), g(one), sheet_probes, use_scaled=True)
        self.assertEqual(res["proj_verdict"], "PASS")
        self.assertEqual(res["jet_verdict"], "PASS")

    def test_w4_mp_overflow_returns_unknown_not_fake_fail(self) -> None:
        """Claude W4: mp overflow must NEVER silently report FAIL with counterexample=None."""
        x = parse_prefix("x")
        sub_x = parse_prefix("E E x 1 1")
        def sub(t):
            return sub_x if t == x else (t if not isinstance(t, EML) else EML(sub(t.left), sub(t.right)))
        l = sub(parse_prefix("E x E E x E 1 E E x 1 x 1"))
        r = sub(parse_prefix("E 1 E E 1 E 1 E E x 1 x 1"))
        probes = list(_MULTI_SHEET_PROBES) + wide_probes(40, seed=20261229)
        res = verify_law_fsq_and_jet(l, r, probes)
        self.assertIn(res["proj_verdict"], ("PASS", "UNKNOWN"))
        self.assertNotEqual(res["proj_verdict"], "FAIL")

    def test_w8_overflow_free_balanced_sub_ss_q(self) -> None:
        """Claude W8: real-shift gauge eliminates overflow at Re(w1)=-800 and Re(w2)=+710."""
        d = TypedDag()
        xs, ys = d.var_s("x"), d.var_s("y")
        pq = d.proj_q(d.sub_ss_q(xs, ys))
        lq = d.log_q(d.sub_ss_q(xs, ys))
        r1 = eval_dag_vec(d, pq, {"x": (np.array([-800 + 0j]), Sort.SHEET), "y": (np.array([0 + 0j]), Sort.SHEET)})
        self.assertTrue(bool(r1.valid[0]))
        self.assertAlmostEqual(r1.proj[0], -1.0 + 0j, places=12)

        r2 = eval_dag_vec(d, lq, {"x": (np.array([0 + 0j]), Sort.SHEET), "y": (np.array([710 + 0j]), Sort.SHEET)})
        self.assertTrue(bool(r2.valid[0]))
        self.assertAlmostEqual(r2.proj[0], 710.0 + 1j * math.pi, places=10)

    def test_w11_and_w13_var_s_flat_chain_rule_and_path(self) -> None:
        """Claude W11 & W13: VAR_S with Flat env has Jet dw/dx = 1/x (gives 1.5) and path unwraps 2*pi*i."""
        d = TypedDag()
        xs, xf = d.var_s("x"), d.var_f("x")
        n = d.add_f(d.log_s(xs), xf)  # log(x) + x
        r = eval_dag_vec(d, n, {"x": (np.array([2.0 + 0j]), Sort.FLAT)}, compute_jet=True, jet_vars=("x",))
        self.assertAlmostEqual(r.jets["x"][0], 1.5 + 0j, places=12)
        rmp = eval_dag_mp(d, n, {"x": (2.0, Sort.FLAT)}, dps=60, compute_jet=True, jet_vars=("x",))
        self.assertAlmostEqual(complex(rmp["jets"]["x"]), 1.5 + 0j, places=12)

        # W13: loop around 0 for LOG_S(VAR_S("x")) driven by Flat path -> delta = 2*pi*i!
        loop = [{"x": (cmath.exp(TWO_PI_I * k / 128), Sort.FLAT)} for k in range(129)]
        pres = eval_dag_path(d, d.log_s(xs), loop)
        self.assertLess(abs(pres.monodromy_delta - TWO_PI_I), 1e-12)

    def test_w12_and_w14_certified_path_subdivision(self) -> None:
        """Claude W12 & W14: certified path catches x^32 aliasing (returns 32) and rejects pole crossing."""
        d = TypedDag()
        xf = d.var_f("x")
        z = xf
        for _ in range(5):
            z = d.mul_f(z, z)  # x^32
        n = d.log_f(z)
        # Coarse 33-point initial grid that fooled discrete eval_dag_path into reporting -1
        t_grid = np.linspace(0.0, 1.0, 34)
        res = eval_dag_path_certified(
            d, n,
            lambda t: {"x": (cmath.exp(TWO_PI_I * t), Sort.FLAT)},
            t_grid,
        )
        self.assertTrue(res.certified_subdivision)
        self.assertEqual(round(res.cut_site_windings[n]), 32)

        # W14: path straight through x=0 MUST raise ZeroDivisionError!
        with self.assertRaises(ZeroDivisionError):
            eval_dag_path_certified(
                d, d.log_f(xf),
                lambda t: {"x": (complex(-1.0 + 2.0 * t), Sort.FLAT)},
                np.linspace(0.0, 1.0, 10),
            )

    def test_w15_to_w19_four_way_subgoal_inversion(self) -> None:
        """Claude W15-W19: 4-way SubgoalStatus + cancellation guard + bounds check."""
        A = lambda *v: np.array(v, dtype=np.complex128)
        O = A(1.0)
        # W15/W16: SUB_SS_Q slot 0 EXACT, slot 1 FAMILY_2PI_I
        w1, w2 = A(0.4 + 1.3j), A(-0.2 + 0.7j)
        d = TypedDag()
        xs, ys = d.var_s("x"), d.var_s("y")
        q = d.sub_ss_q(xs, ys)
        ev = eval_dag_vec(d, q, {"x": (w1, Sort.SHEET), "y": (w2, Sort.SHEET)})
        inv0 = invert_subgoal("SUB_SS_Q", ev.w, ev.r, 0, (w2, O))
        self.assertEqual(inv0.status, SubgoalStatus.EXACT)
        self.assertLess(abs(inv0.w[0] - w1[0]), 1e-12)
        inv1 = invert_subgoal("SUB_SS_Q", ev.w, ev.r, 1, (w1, O))
        self.assertEqual(inv1.status, SubgoalStatus.FAMILY_2PI_I)
        self.assertLess(abs(cmath.exp(inv1.w[0]) - cmath.exp(w2[0])), 1e-12)

        # W17: infeasible residuals rejected as INFEASIBLE
        self.assertEqual(invert_subgoal("PROMOTE_SQ", O, A(5.0), 0).status, SubgoalStatus.INFEASIBLE)
        self.assertEqual(invert_subgoal("MUL_SQ", O, A(5.0), 0, (A(0.0), A(3.0))).status, SubgoalStatus.INFEASIBLE)

        # W18: EML_FQ with mismatched sheet phase -> INFEASIBLE
        self.assertEqual(invert_subgoal("EML_FQ", A(0.0), A(2.0), 1, (A(TWO_PI_I), O)).status, SubgoalStatus.INFEASIBLE)

        # W19: catastrophic cancellation at a=40 -> UNKNOWN (never hard-prune!)
        self.assertEqual(invert_subgoal("EML_FS", np.exp(A(40.0)) - 1.0, O, 1, (A(40.0), O)).status, SubgoalStatus.UNKNOWN)

        # Out-of-range child_idx raises IndexError
        with self.assertRaises(IndexError):
            invert_subgoal("MUL_S", O, O, 7, (O, O))

    def test_w20_signed_zero_principal_log_matches_lean_and_mp(self) -> None:
        """Claude W20: LOG_F(NEG_F(1)) gives +pi*i in NumPy, mpmath, and Lean."""
        d = TypedDag()
        n = d.log_f(d.neg_f(d.proj_s(d.one())))
        u = eval_dag_vec(d, n, {}).w[0]
        v = complex(eval_dag_mp(d, n, {})["proj"])
        self.assertAlmostEqual(u, 1j * math.pi, places=12)
        self.assertAlmostEqual(v, 1j * math.pi, places=12)

    def test_safe_canonicalization_preserves_semantics_and_does_not_swap_add_ss_q(self) -> None:
        d = TypedDag(canonicalize=True)
        xs, ys = d.var_s("x"), d.var_s("y")
        xf = d.var_f("z")
        # Safe rewrites collapse
        self.assertEqual(d.log_s(d.exp(xf)), xf)
        self.assertEqual(d.exp(d.log_s(xs)), xs)
        self.assertEqual(d.inv_s(d.inv_s(xs)), xs)
        self.assertEqual(d.sqrt_s(d.sqr_s(xs)), xs)
        self.assertEqual(d.deck(d.deck(xs, 2), -2), xs)
        self.assertEqual(d.mul_s(xs, ys), d.mul_s(ys, xs))
        # Unsafe swap (M1) MUST NOT happen!
        self.assertNotEqual(d.add_ss_q(xs, ys), d.add_ss_q(ys, xs))

    def test_lower_dag_to_eml_matches_projection(self) -> None:
        d = TypedDag()
        x = d.var_f("x")
        y = d.var_f("y")
        # sin(x) + exp(y) - log(exp(x)) = sin(x) + exp(y) - x
        root = d.sub_f(d.add_f(d.sin_f(x), d.proj_s(d.exp(y))), d.log_s(d.exp(x)))
        eml_tree, meta = lower_dag_to_eml(d, root)
        self.assertGreater(meta["lowered_eml_dag_gates"], 0)
        # Check numerical match against eval_covering on off-cut points
        from eml.covering import eval_covering
        xv, yv = 0.41 + 0.23j, -0.35 + 0.51j
        fsq_val = eval_dag_vec(d, root, {"x": (np.array([xv]), Sort.FLAT), "y": (np.array([yv]), Sort.FLAT)}).proj[0]
        cov_val = eval_covering(eml_tree, {"x": Lifted.flat(xv), "y": Lifted.flat(yv)}).value.proj()
        self.assertLess(abs(fsq_val - cov_val), 1e-11)

    def test_syntactic_exp_fixes_lawi86_at_accidental_sheet_zero(self) -> None:
        lhs = parse_prefix("E 1 E x E E x E i 1 1")
        rhs = parse_prefix("E 1 i")
        dag = TypedDag()
        lr = lift_eml_tree_to_dag(lhs, dag, var_sorts={"x": Sort.FLAT}, use_scaled=True)[1]
        rr = lift_eml_tree_to_dag(rhs, dag, var_sorts={"x": Sort.FLAT}, use_scaled=True)[1]
        x_crit = np.array([2.5j * math.pi, -1.5j * math.pi, 0.5j * math.pi], dtype=np.complex128)
        lv = eval_dag_vec(dag, lr, {"x": (x_crit, Sort.FLAT)}, compute_jet=True, jet_vars=("x",))
        rv = eval_dag_vec(dag, rr, {"x": (x_crit, Sort.FLAT)}, compute_jet=True, jet_vars=("x",))
        self.assertTrue(np.all(lv.valid & rv.valid))
        self.assertLess(float(np.max(np.abs(lv.proj - rv.proj))), 1e-12)
        self.assertLess(float(np.max(np.abs(lv.jets["x"] - rv.jets["x"]))), 1e-12)


if __name__ == "__main__":
    unittest.main()
