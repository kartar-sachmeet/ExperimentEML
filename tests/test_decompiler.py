"""Unit tests for the EML-to-Human-Math Semantic Decompiler (`eml/decompiler.py`)."""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

import numpy as np
import sympy as sp

from eml.canonical import deserialize
from eml.dag_macros import build_m_exp, build_m_gadg_eml, build_m_log1
from eml.decompiler import (
    check_heat_equation_pde,
    decompile_circuit,
    decompile_grover_schedule,
    decompile_law,
    decompile_quantum_unitary,
    decompile_quaternion_state,
    decompile_tree,
    decompile_trotter_formula,
    simplify_human_math,
)
from eml.physics_ml_targets import (
    cos_eml_tree,
    euler_exp_ix_tree,
    heat_kernel_1d_tree,
    hyperbolic_identity_lhs_tree,
    pythagorean_trig_lhs_tree,
    sin_eml_tree,
    transformer_block_eml_outputs,
)
from eml.quantum_track3 import GATE2Q_TO_ID, eval_2q_circuit, exact_qft_matrix_np
from eml.tree import EML, Leaf

REPO = Path(__file__).resolve().parent.parent


class TestDecompiler(unittest.TestCase):
    def test_decompile_primitives_and_gadgets(self):
        x, y = Leaf(1), Leaf(2)
        d_exp = decompile_tree(build_m_exp(x))
        self.assertEqual(d_exp.recognized_name, "exp(x)")
        self.assertEqual(d_exp.gadget_form, "exp(x)")

        d_ln = decompile_tree(build_m_log1(x))
        self.assertEqual(d_ln.recognized_name, "ln(x)")
        self.assertEqual(d_ln.gadget_form, "Log(x)")

        d_eml = decompile_tree(EML(x, y))
        self.assertEqual(d_eml.recognized_name, "exp(x) - ln(y)")

    def test_decompile_law_and_mechanism(self):
        rules = json.loads((REPO / "laws" / "rules_n6_xy.json").read_text())
        r0 = rules[0]  # law_0: real-line zero-winding
        dl0 = decompile_law(
            deserialize(bytes.fromhex(r0["lhs_hex"])),
            deserialize(bytes.fromhex(r0["rhs_hex"])),
            dom_tok="<real>",
        )
        self.assertEqual(dl0.mechanism, "zero_winding_real_line")
        self.assertIn("ln(x)", dl0.common_human_math)

        # Global conjugate base swap
        x, y = Leaf(1), Leaf(2)
        lhs = build_m_gadg_eml(build_m_exp(x), EML(x, y), y)
        rhs = build_m_gadg_eml(Leaf(0), EML(x, y), y)
        dlg = decompile_law(lhs, rhs, dom_tok="<global>")
        self.assertEqual(dlg.mechanism, "conjugate_base_normalization")

    def test_decompile_dual_autodiff_circuit(self):
        # (exp(x), d/dx exp(x) = exp(x)) recognized automatically via finite differences!
        x = Leaf(1)
        f = build_m_exp(x)
        dc = decompile_circuit([f, f], names=["val", "deriv"])
        self.assertEqual(dc.circuit_kind, "dual_number_autodiff")
        self.assertIn("autodiff", dc.summary.lower())

    def test_decompile_metadata_algebra_circuit(self):
        x, y = Leaf(1), Leaf(2)
        dc = decompile_circuit([EML(x, y), EML(y, x)], names=["q_z1", "q_z2"], metadata={"algebra": "quaternion"})
        self.assertEqual(dc.circuit_kind, "quaternion_circuit")

    def test_stage2_simplifier_and_heat_kernel_pde(self):
        # Stage-2 algebraic simplifier cleans -log(1/x) -> log(x)
        x = sp.Symbol("x")
        cleaned = simplify_human_math(-sp.log(1 / x))
        self.assertEqual(cleaned, sp.log(x))

        # 1D Heat Transfer Equation Fundamental Solution in pure EML!
        hk = heat_kernel_1d_tree()
        pde = check_heat_equation_pde(hk, tol=1e-3)
        self.assertIsNotNone(pde, "Heat kernel failed 1D Heat Transfer PDE residual check!")
        self.assertTrue(pde["satisfies_heat_equation"])
        self.assertAlmostEqual(float(pde["alpha"]), 1.0, places=3)

        dhk = decompile_tree(hk, run_simplify=False)
        self.assertEqual(dhk.recognized_name, "HeatKernel_1D(x, y)")

    def test_complex_i_trig_euler_and_transformer_circuit(self):
        # Euler U(1) rotation & trig pair (cos x, sin x) built from Lean-certified i_compact_tree
        de = decompile_tree(euler_exp_ix_tree(), run_simplify=False)
        self.assertEqual(de.recognized_name, "exp(i*x)")

        dc_rot = decompile_circuit([cos_eml_tree(), sin_eml_tree()], names=["cos_x", "sin_x"])
        self.assertEqual(dc_rot.circuit_kind, "so2_euler_rotation")

        # Pythagorean trig & hyperbolic identities evaluate identically to 1!
        dp = decompile_tree(pythagorean_trig_lhs_tree(), run_simplify=False)
        self.assertEqual(dp.recognized_name, "1")
        dh = decompile_tree(hyperbolic_identity_lhs_tree(), run_simplify=False)
        self.assertEqual(dh.recognized_name, "1")

        # Full Transformer block in pure EML!
        outs, names = transformer_block_eml_outputs()
        dc_tf = decompile_circuit(outs, names=names)
        self.assertEqual(dc_tf.circuit_kind, "transformer_circuit")
        self.assertIn("Softmax_1(x, y)", dc_tf.summary)
        self.assertIn("SiLU(x)", dc_tf.summary)

    def test_noncommuting_quantum_quaternion_trotter_decompilers(self):
        # Our neural proposer's compressed 7-gate 2-qubit Grover diffusion!
        g7 = ["X1", "X0", "H0", "H1", "CZ", "H1", "H0"]
        U_g7 = eval_2q_circuit([GATE2Q_TO_ID[g] for g in g7])
        dq = decompile_quantum_unitary(U_g7, gates=g7)
        self.assertIn("Grover Diffusion", dq.recognized_name)
        self.assertIn("saves 2 gates", dq.compression_note)

        # 3-qubit QFT_3
        dq3 = decompile_quantum_unitary(exact_qft_matrix_np(3))
        self.assertIn("QFT_3", dq3.recognized_name)

        # Fixed-Point Grover schedule explainer
        dg = decompile_grover_schedule([1.1, 2.3, 0.7], [0.9, 1.8, 2.1], lam_min=0.0005, certified_min_p=0.9502)
        self.assertEqual(dg["kind"], "fixed_point_souffle_free_grover")
        self.assertIn("95.02%", dg["plain_english"])

        # Quaternion 3D rotation rotor (90 deg around z-axis)
        dq_rot = decompile_quaternion_state([math.cos(math.pi / 4), 0.0, 0.0, math.sin(math.pi / 4)])
        self.assertEqual(dq_rot["kind"], "su2_so3_rotation_rotor")
        self.assertIn("90.00 deg", dq_rot["plain_english"])

        # 4th-order palindromic Yoshida symplectic / quantum Trotter integrator
        w1 = 1.0 / (2.0 - 2.0 ** (1.0 / 3.0))
        w0 = 1.0 - 2.0 * w1
        dt = decompile_trotter_formula([w1 / 2, (w1 + w0) / 2, (w1 + w0) / 2, w1 / 2], [w1, w0, w1])
        self.assertTrue(dt["consistent"])
        self.assertTrue(dt["palindromic"])
        self.assertTrue(dt["has_negative_steps"])
        self.assertEqual(dt["estimated_order"], 4)


class TestDagDecompiler(unittest.TestCase):
    def test_catalog_recognition_and_three_variable_formulas(self):
        from eml import decompiler as d
        from eml.commonalities import default_catalog

        x, y, z = sp.symbols("x y z")
        expected = {
            "const_planck_length": sp.sqrt(x * y / z**3),
            "const_planck_mass": sp.sqrt(x * z / y),
            "const_schwarzschild_radius": 2 * x * y / z**2,
            "const_fine_structure": x**2 / (y * z),
            "const_hawking_temp": x * z**3 / (8 * sp.pi * y),
            "gr_hawking_thermal": 1 / (sp.exp(8 * sp.pi * x * y) - 1),
            "gr_schwarzschild_redshift": sp.sqrt(1 - x / y),
            "qm_weyl_commutator_phase": sp.exp(sp.I * x * y),
            "quat_norm_sq": 1 + x**2 + y**2 + z**2,
        }
        for model in default_catalog():
            with self.subTest(model=model.name):
                for node in model.trees:
                    record = decompile_tree(node)
                    self.assertIsNotNone(record.recognized_name)
                    self.assertTrue(record.latex)
                    if model.name in expected:
                        self.assertEqual(d.tree_to_sympy(node), expected[model.name])
                        self.assertEqual(record.latex, sp.latex(expected[model.name]))
                if model.name == "quat_su2_rotor":
                    self.assertEqual(
                        decompile_circuit(model.trees).circuit_kind,
                        "su2_half_angle_rotor",
                    )

    def test_cut_exact_gate_values_and_constants(self):
        from eml import compact as C, decompiler as d

        for t, val in [
            (C.neg_pi_i_tree(), -1j * math.pi),
            (C.neg_i_tree(), -1j),
            (C.i_compact_tree(), 1j),
            (C.pi_compact_tree(), math.pi),
            (Leaf(8), 1j),
        ]:
            for probes in (
                (d._P_X_POS, d._P_Y_POS, d._P_Z_POS),
                (d._P_X_CMP, d._P_Y_CMP, d._P_Z_CMP),
            ):
                values, _, bad, amb = d.dag_eval(t, *probes)
                self.assertFalse((bad | amb).any())
                np.testing.assert_allclose(values, val, atol=1e-12)
            self.assertAlmostEqual(complex(d.tree_to_sympy(t)), val)
        self.assertEqual(
            decompile_tree(C.mul_tree(Leaf(2), Leaf(3))).recognized_name, "y * z"
        )

    def test_deep_shared_dag_and_one_vectorized_step_per_gate(self):
        from unittest.mock import patch
        from eml import decompiler as d
        from eml.godel import dag_godel_encode

        root = Leaf(3)
        for _ in range(1100):
            root = EML(root, root)
        with patch.object(d.lawlib, "step", wraps=d.lawlib.step) as step:
            result = decompile_tree(root)
            self.assertEqual(step.call_count, 1100)
            self.assertEqual(step.call_args.args[0].shape, (16,))
        self.assertEqual(result.dag_size, 1100)
        self.assertEqual(result.size, 2**1100 - 1)
        self.assertEqual(result.dag_godel_id, dag_godel_encode(root))
        self.assertTrue(math.isinf(result.compression_ratio))
        self.assertLess(len(result.eml_pretty), 50000)
        self.assertLess(len(result.gadget_form), 100000)
        self.assertIsInstance(d.tree_to_sympy(root), sp.Expr)

    def test_interoperable_token_counts_and_shared_cards(self):
        from eml import compact as C
        from eml.dag_macros import tree_to_dag_macro_tokens
        from eml.godel import dag_size_of_tree, dag_godel_encode

        node = C.mul_tree(Leaf(8), Leaf(1))
        expanded = C.mul_tree(C.i_compact_tree(), Leaf(1))
        pair = decompile_circuit([node, expanded])
        self.assertEqual(pair.shared_dag_size, dag_size_of_tree(expanded))
        self.assertEqual(decompile_tree(node).dag_godel_id, dag_godel_encode(expanded))
        d = decompile_tree(expanded)
        self.assertEqual(d.dag_tokens, len(tree_to_dag_macro_tokens(expanded)))
        self.assertAlmostEqual(d.compression_ratio, d.size / d.dag_size)

    def test_hamilton_pairs_without_hints_and_false_positive_controls(self):
        from eml import decompiler as d
        from eml.quat_tree import (
            pure_id_pair,
            pure_i_pair,
            pure_j_mirror,
            pure_k_pair,
            pure_neg_k_pair,
        )

        for builder, q in [
            (pure_id_pair, (1, 0, 0, 0)),
            (pure_i_pair, (0, 1, 0, 0)),
            (pure_j_mirror, (0, 0, 1, 0)),
            (pure_k_pair, (0, 0, 0, 1)),
            (pure_neg_k_pair, (0, 0, 0, -1)),
        ]:
            p = builder()
            outs = [p.left, p.right]
            record = decompile_circuit(outs)
            self.assertEqual(record.circuit_kind, "quaternion_spinor_pair")
            self.assertEqual(record.extracted_quaternion, q)
            self.assertEqual(
                decompile_circuit(outs, metadata={"algebra": "lie"}).circuit_kind,
                "lie_circuit",
            )
            lifted = d.decompile_pair_to_quat_layer3(*outs)
            u, v = 0.41 + 0.29j, -0.23 + 0.67j
            a, b = complex(*q[:2]), complex(*q[2:])
            np.testing.assert_allclose(
                lifted.evaluate(u, v),
                (a * u + b * v, -b.conjugate() * u + a.conjugate() * v),
            )
        # Swap lacks the required sign in its second row.
        self.assertIsNone(d.decompile_pair_to_quat_layer3(Leaf(2), Leaf(1)))
        self.assertIsNone(
            d.decompile_pair_to_quat_layer3(build_m_exp(Leaf(1)), Leaf(2))
        )

    def test_round_trip_all_compiler_gadgets_and_repeated_output_ports(self):
        import mpmath as mp
        from eml import decompiler as d, math_ir as ir

        x, y, z = map(ir.var, "xyz")
        exprs = [
            ir.i(),
            ir.pi(),
            ir.const_int(-1),
            ir.const_int(4),
            x.exp(),
            x.log_l(),
            -x,
            x.inv(),
            x + y,
            x - y,
            x * y,
            x / y,
            x.sqr(),
            x.sqrt(),
            x.cosh(),
            x.sinh(),
            x.cos(),
            x.sin(),
            x.lse(y, z),
            x.eml(y),
            x.sqr(),
        ]
        original = ir.PortGraphIR(*exprs).lower()
        graph, ids = d.decompile_to_port_graph(original.outputs)
        self.assertEqual(tuple(graph.nodes[i] for i in ids), graph.outputs)
        self.assertEqual(ids[-1], ids[12])
        self.assertEqual([v.op for v in graph.outputs], [v.op for v in exprs])
        with mp.workdps(80):
            env = dict(x=0.4 + 0.2j, y=0.6 - 0.1j, z=0.8)
            expected = list(map(complex, original.evaluate(env)))
            np.testing.assert_allclose(graph.evaluate(env), expected, atol=1e-11)
            np.testing.assert_allclose(
                list(map(complex, graph.lower().evaluate(env))), expected, atol=1e-11
            )
        # A probe identity on the principal strip cannot erase a winding defect.
        wrapped = x.exp().log_l().to_ir().lower().outputs[0]
        scalar = d.decompile_to_layer3(wrapped)
        self.assertAlmostEqual(scalar.evaluate({"x": 4j}), 1j * (4 - 2 * math.pi))

    def test_governance_substitution_and_noncommutative_defect(self):
        from eml import compact as C, constants

        x, y = Leaf(1), Leaf(2)
        exp = build_m_exp
        sub = EML(constants.log_template(y), x)
        law = decompile_law(exp(constants.log_template(sub)), sub)
        self.assertTrue(law.is_substitution_or_whiskered)
        self.assertIn("substitution", law.governance_reason)
        self.assertTrue(law.holds_in_matrix_2x2)
        failing = decompile_law(
            exp(C.add_global_tree(x, y)), exp(C.add_tree(x, y)), basis=[]
        )
        self.assertFalse(failing.holds_in_matrix_2x2)

    def test_catalog_law_41_is_a_whiskered_conjugate_base_identity(self):
        rows = json.loads((REPO / "laws" / "rules_big_dag_lean.json").read_text())
        row = next(r for r in rows if r["name"] == "big_dag_law_41")
        law = decompile_law(
            *(deserialize(bytes.fromhex(row[k])) for k in ("lhs_hex", "rhs_hex"))
        )
        self.assertEqual(law.common_human_math, "y - ln(x) - ln(y - ln(x))")
        self.assertTrue(law.is_substitution_or_whiskered)
        self.assertIn("common outer context", law.governance_reason)
        self.assertIn("derivable", law.governance_reason)


if __name__ == "__main__":
    unittest.main()
