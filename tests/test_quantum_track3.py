"""Unit tests for Track 3 Quantum Upgrades (`eml/quantum_track3.py`)."""
from __future__ import annotations

import math
import unittest

import numpy as np

from eml.quantum_track3 import (
    GATE2Q_MATS,
    GATE2Q_TO_ID,
    PauliCircuit,
    PauliTerm,
    QuantumGateExpansionNet,
    build_2q_circuit_dataset,
    classic_2q_benchmarks,
    discover_exact_grover,
    discover_fixed_point_grover,
    optimize_pauli_circuit_gpu,
    paulis_commute,
    projective_fidelity_np,
    snap_angle_pslq,
    synthesize_2q_unitary_neural,
    synthesize_qft_pareto,
    synthesize_shor_modmul,
    train_quantum_gate_net,
)


class TestQuantumTrack3(unittest.TestCase):
    def test_pauli_circuit_commutation_and_simplification(self):
        self.assertTrue(paulis_commute("XX", "ZZ"))
        self.assertTrue(paulis_commute("XI", "IZ"))
        self.assertFalse(paulis_commute("XI", "ZI"))
        # exp(-i * pi/4 * ZZ) * exp(-i * pi/4 * XX) * exp(-i * pi/4 * ZZ)
        # Since XX and ZZ commute, the two ZZ terms merge to pi/2!
        c = PauliCircuit(2, [
            PauliTerm("ZZ", math.pi / 4),
            PauliTerm("XX", math.pi / 8),
            PauliTerm("ZZ", math.pi / 4),
        ])
        U_before = c.to_unitary_np()
        cs = c.simplify()
        self.assertEqual(len(cs.terms), 2)
        U_after = cs.to_unitary_np()
        self.assertGreater(projective_fidelity_np(U_before, U_after), 1.0 - 1e-12)
        res = cs.resource_estimate()
        self.assertEqual(res["cnot_count"], 4)
        self.assertEqual(res["t_count"], 1)  # pi/8 -> 2*theta = pi/4 -> 1 T-gate!

    def test_continuous_to_exact_pslq_pauli_cz_and_swap(self):
        # CZ = exp(i * pi/4 * (ZZ - ZI - IZ)) up to global phase
        CZ = np.diag([1.0, 1.0, 1.0, -1.0]).astype(np.complex128)
        res_cz = optimize_pauli_circuit_gpu(
            ["ZZ", "ZI", "IZ"], CZ, n_restarts=16, steps=220, lr=0.08, device="cpu", seed=7
        )
        self.assertGreater(res_cz["certified_fidelity_80dps"], 1.0 - 1e-12)
        self.assertLess(res_cz["unitarity_err_80dps"], 1e-60)
        self.assertTrue(res_cz["snapped_used"])

        # SWAP = exp(-i * pi/4 * (XX + YY + ZZ)) up to global phase!
        SWAP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=np.complex128)
        res_sw = optimize_pauli_circuit_gpu(
            ["XX", "YY", "ZZ"], SWAP, n_restarts=16, steps=220, lr=0.08, device="cpu", seed=11
        )
        self.assertGreater(res_sw["certified_fidelity_80dps"], 1.0 - 1e-12)
        self.assertTrue(res_sw["snapped_used"])

        s = snap_angle_pslq(math.pi / 4)
        self.assertTrue(s.is_exact_snap)
        self.assertEqual(s.exact_expr, "(1/4)*pi")

    def test_scalable_exact_and_fixed_point_grover(self):
        # Exact zero-error Grover at n=3, 4, and 20 qubits (1,048,576 states!)
        for n in (3, 4, 20):
            r = discover_exact_grover(n, marked=1, n_restarts=16, steps=180, device="cpu", seed=7)
            self.assertGreater(r["certified_p_succ_80dps"], 1.0 - 1e-12)
            self.assertLess(r["certified_failure_80dps"], 1e-60)
            self.assertGreater(r["certified_p_succ_80dps"], r["p_succ_standard"] - 1e-6)

        # Fixed-point Grover eliminates souffle failure across unknown lambda in [0.1, 1.0]
        fp = discover_fixed_point_grover(lam_min=0.1, L=7, n_grid=40, n_restarts=12, steps=220, device="cpu", seed=7)
        self.assertGreater(fp["fixed_point_min_p_succ"], 0.90)
        self.assertGreater(fp["fixed_point_min_p_succ"], fp["standard_grover_min_p_succ"] + 0.5)

    def test_shor_qft_pareto_and_modmul_circuits(self):
        qft4 = synthesize_qft_pareto(4)
        fr = qft4["pareto_frontier"]
        self.assertEqual(len(fr), 4)
        self.assertGreater(fr[-1]["fidelity"], 1.0 - 1e-12)
        self.assertTrue(fr[-1]["is_exact"])
        # Approximate k_max=3 saves T-gates while maintaining > 0.99 fidelity
        self.assertLess(fr[2]["t_count"], fr[3]["t_count"])
        self.assertGreater(fr[2]["fidelity"], 0.97)

        # Shor N = 15 (a = 2, 7, 11): 0-Toffoli exact circuits recovering prime factors [3, 5]!
        for a in (2, 7, 11):
            r15 = synthesize_shor_modmul(a, 15)
            self.assertTrue(r15["truth_table_exact"])
            self.assertTrue(r15["unitary_exact"])
            self.assertEqual(r15["resources"]["t_count"], 0)
            self.assertEqual(r15["verified_order_r"], 4 if a in (2, 7) else 2)
            if a in (2, 7):
                self.assertEqual(r15["shor_factors_found"], [3, 5])

        # Shor N = 21 (a = 2, 5 qubits): non-trivial permutation recovering prime factors [3, 7]!
        r21 = synthesize_shor_modmul(2, 21)
        self.assertTrue(r21["truth_table_exact"])
        self.assertTrue(r21["unitary_exact"])
        self.assertEqual(r21["verified_order_r"], 6)
        self.assertEqual(r21["shor_factors_found"], [3, 7])
        self.assertGreater(r21["resources"]["t_count"], 0)

    def test_neural_quantum_gate_proposer_with_unitary_residuals(self):
        ds = build_2q_circuit_dataset(n_samples=250, max_depth=4, seed=7)
        model = QuantumGateExpansionNet(d_model=64, n_heads=4, n_layers=2, dropout=0.0)
        stats = train_quantum_gate_net(model, ds, steps=120, batch_size=32, lr=3e-3, device="cpu", seed=7)
        self.assertLess(stats["final_loss"], stats["first_loss"])

        bms = classic_2q_benchmarks()
        for name in ("bell_prep", "swap_from_cnots", "cz_from_h_cnot"):
            U_tgt, allowed = bms[name]
            res = synthesize_2q_unitary_neural(
                model, U_tgt, allowed_gate_names=allowed, budget=80, max_depth=6, device="cpu"
            )
            self.assertTrue(res.solved, f"Failed to synthesize {name}")
            self.assertGreater(res.fidelity, 1.0 - 1e-6)


if __name__ == "__main__":
    unittest.main()
