"""Reproducible Verification Suite for Geometric Spinor Networks (Wave Direction 4).

Covers:
1. Exact Pauli <-> Cl(3,0)^+ isomorphism, witness (2/3, 0, 1/3, 2/3) -> (4/9, 8/9, -1/9),
   and exact 985-gate combined EML circuit in 256-bit Arb ball arithmetic.
2. Algebraic & physical invariants: sign/reverse/grade-involution laws, noncommuting
   3D Spin(3) rotations vs abelian SO(2) planar rotations, 2pi sign flip & 4pi return,
   observable 2pi-invariance, and global phase invariance vs relative-phase interference.
3. Relativistic Cl(1,3) Dirac spinor invariants (gamma^mu, gamma^5, P_L/P_R, parity,
   Lorentz boost invariance of bar{psi}psi vs non-invariance of psi^dagger psi, on-shell u(p)).
4. End-to-end learned QuaternionLinear & RotorSandwichLayer trace: PyTorch/NumPy/Arb/quat_8mult
   parity, multi-layer rotor fusion, Layer-3 compiler_pipeline wavefronts, and native
   LogMuP_QuatLinear Q8.24 clamp + bit-exact inference folding.
5. Quantization stress-tests (Log8, W4-Log4-Opt g32, INT8, INT4-g32, FP8-E4M3, R3 CLog8
   Cayley-Dickson) and strict hardware cost accounting (zero assumed compute speedup from tying).
"""
from __future__ import annotations

import math

import numpy as np
import pytest
import torch

from experiments.geometric_spinor_networks.benchmarks import (
    ComplexLinear,
    LowRankLinear,
    Spin3RotorComposeNet,
    StructuredByteLM,
    _count_model_resources,
    _sample_spin3_dataset,
)
from experiments.geometric_spinor_networks.quantization_and_chip import (
    cayley_dickson_to_quat,
    compute_chip_cost_accounting,
    quat_linear_r3_clog8,
    quat_to_cayley_dickson,
    quat_to_rotmat_np,
    run_quantization_benchmark,
)
from experiments.geometric_spinor_networks.rotor_layer import (
    QuaternionLinear,
    RotorSandwichLayer,
    bivector_to_unit_rotor_torch,
    hamilton_left_matrix_np,
    quat_mul_torch,
    rotor_to_rotmat_torch,
    trace_compiler_lowering_and_fusion,
    verify_logmup_quat_folding,
)
from experiments.geometric_spinor_networks.spinor_algebra import (
    cl30_even_mul_numeric,
    cl30_even_reverse_numeric,
    cl30_rotor_to_so3_matrix,
    cl30_sandwich_e3_numeric,
    spin3_rotor_numeric,
    verify_dirac_cl13_invariants,
    verify_operator_and_involution_identities,
    verify_pauli_cl30_witness,
    verify_spin3_physical_invariants,
)
from experiments.eml_lm_scaling.models import Shape


# ------------------------------------------------------------------ 1. Pauli <-> Cl(3,0)^+ & 985-gate witness

def test_pauli_cl30_witness_and_985_gate_circuit():
    res = verify_pauli_cl30_witness(prec=256)
    expected = [4.0 / 9.0, 8.0 / 9.0, -1.0 / 9.0]
    assert np.allclose(res["clifford_values_float"], expected, atol=1e-15)
    assert np.allclose(res["pauli_values_float"], expected, atol=1e-15)
    assert res["max_err_vs_exact_target_clifford"] < 1e-65
    assert res["max_err_vs_exact_target_pauli"] < 1e-65
    assert res["pseudoscalar_e123_ub"] < 1e-65
    assert res["max_diff_witness_ub"] < 1e-65
    assert res["max_diff_generic_ub"] < 1e-65
    # Exact verified gate count matching the 985-gate combined Pauli + Clifford EML benchmark
    assert res["gates_combined_6out"] == 985
    assert res["matches_985_gate_benchmark"] is True


def test_operator_isomorphism_and_involution_identities():
    res = verify_operator_and_involution_identities(prec=256)
    assert res["max_err"] < 1e-60
    assert res["checks"]["i_action_Psi_e12"] < 1e-65
    assert res["checks"]["sigma_x_action"] < 1e-65
    assert res["checks"]["sigma_y_action"] < 1e-65
    assert res["checks"]["sigma_z_action"] < 1e-65
    assert res["checks"]["reverse_antihom"] < 1e-65
    assert res["checks"]["even_grade_involution"] == 0.0
    assert res["checks"]["vector_grade_involution"] < 1e-65
    assert res["checks"]["norm_sq_identity"] < 1e-65
    assert res["algebra_layer_representative_certified"] == "3/3"


# ------------------------------------------------------------------ 2. Spin(3) Physical Invariants & Distinctions

def test_spin3_rotations_2pi_flip_4pi_return_and_phase_interference():
    res = verify_spin3_physical_invariants(prec=256)
    assert res["su2_spin3_left_action_err"] < 1e-65
    assert res["observable_equivariance_err"] < 1e-60
    # Noncommuting 3D rotations (Spin(3) is non-abelian) vs planar SO(2) (abelian)
    assert res["noncommutativity_Rx_Ry_norm"] > 0.5
    assert res["noncommutativity_Rx_Ry_numeric_norm"] > 0.5
    assert res["so2_planar_commutator_norm"] < 1e-15
    # 2pi sign flip on spinor state, 4pi return, observable invariant at 2pi
    assert res["spinor_2pi_sign_flip_err"] < 1e-65
    assert res["spinor_4pi_return_err"] < 1e-65
    assert res["observable_2pi_invariance_err"] < 1e-65
    # Global phase leaves observables invariant; 2pi relative phase flips constructive (4) -> destructive (0)
    assert res["global_phase_observable_invariance_err"] < 1e-65
    assert math.isclose(res["interference_constructive_norm_sq"], 4.0, rel_tol=1e-14)
    assert res["interference_destructive_2pi_norm_sq_ub"] < 1e-65


def test_spinor_state_vs_observable_and_double_cover_numeric():
    # Unit witness spinor Psi = (2/3, 0, 1/3, 2/3)
    psi = np.array([2.0 / 3.0, 0.0, 1.0 / 3.0, 2.0 / 3.0], dtype=np.float64)
    v0 = cl30_sandwich_e3_numeric(psi)
    assert np.allclose(v0, [4.0 / 9.0, 8.0 / 9.0, -1.0 / 9.0], atol=1e-15)

    # Rotate by 2pi around arbitrary axis (1, 2, 3): state flips sign, observable unchanged
    r_2pi = spin3_rotor_numeric((1.0, 2.0, 3.0), 2.0 * math.pi)
    r_4pi = spin3_rotor_numeric((1.0, 2.0, 3.0), 4.0 * math.pi)
    psi_2pi = cl30_even_mul_numeric(r_2pi, psi)
    psi_4pi = cl30_even_mul_numeric(r_4pi, psi)
    assert np.allclose(psi_2pi, -psi, atol=1e-15)
    assert np.allclose(psi_4pi, +psi, atol=1e-15)
    assert np.allclose(cl30_sandwich_e3_numeric(psi_2pi), v0, atol=1e-15)

    # One-sided state transform R*Psi induces two-sided SO(3) rotation M(R) @ v0 on observable
    r_arb = spin3_rotor_numeric((3.0, -1.0, 2.0), 1.23)
    psi_rot = cl30_even_mul_numeric(r_arb, psi)
    v_from_state = cl30_sandwich_e3_numeric(psi_rot)
    v_from_so3 = cl30_rotor_to_so3_matrix(r_arb) @ v0
    assert np.allclose(v_from_state, v_from_so3, atol=1e-14)
    # Reverse norm check: Psi * ~Psi = (1, 0, 0, 0)
    prod = cl30_even_mul_numeric(psi, cl30_even_reverse_numeric(psi))
    assert np.allclose(prod, [1.0, 0.0, 0.0, 0.0], atol=1e-15)


# ------------------------------------------------------------------ 3. Relativistic Cl(1,3) Dirac Spinors

def test_dirac_cl13_lorentz_boost_chirality_and_onshell():
    res = verify_dirac_cl13_invariants(prec=256)
    assert res["clifford_anticomm_err"] < 1e-65
    assert res["gamma5_sq_err"] < 1e-65
    assert res["gamma5_anticomm_err"] < 1e-65
    assert res["parity_chiral_swap_err"] < 1e-65
    assert res["cl13_boost_minkowski_invariance_err"] < 1e-60
    assert res["dirac_scalar_bilinear_boost_invariance_err"] < 1e-60
    # Euclidean norm^2 MUST change under a Lorentz boost (indefinite Cl(1,3) metric vs Euclidean Cl(3,0)!)
    assert res["euclidean_norm_boost_change_nonzero"] > 0.1
    assert res["dirac_onshell_eigenspinor_err"] < 1e-60
    assert res["sigma12_trace_is_zero"] is True


# ------------------------------------------------------------------ 4. Learned Rotor/Quaternion Layer & Compiler Trace

def test_quaternion_linear_exact_parity_and_param_ratio():
    torch.manual_seed(123)
    ql = QuaternionLinear(16, 12, bias=True).double()
    # Exact 0.25x linear weights compared to dense 12x16=192
    assert ql.q_weight.numel() == (16 * 12) // 4 == 48
    x = torch.randn(5, 16, dtype=torch.float64)
    y_dense = ql(x)
    y_8mult = ql.forward_quat_8mult(x)
    assert torch.allclose(y_dense, y_8mult, atol=1e-13)

    # Check RotorSandwichLayer exact multi-layer fusion on single 3D vector
    r1 = bivector_to_unit_rotor_torch(torch.tensor([0.5, -0.3, 0.7], dtype=torch.float64))
    r2 = bivector_to_unit_rotor_torch(torch.tensor([-0.4, 0.8, 0.2], dtype=torch.float64))
    r_fused = quat_mul_torch(r2, r1)
    v = torch.tensor([0.3, -0.7, 0.6], dtype=torch.float64)
    v_seq = rotor_to_rotmat_torch(r2) @ (rotor_to_rotmat_torch(r1) @ v)
    v_fus = rotor_to_rotmat_torch(r_fused) @ v
    assert torch.allclose(v_seq, v_fus, atol=1e-14)
    assert abs(torch.linalg.norm(v_fus).item() - torch.linalg.norm(v).item()) < 1e-14


def test_compiler_lowering_fusion_and_logmup_folding():
    tr = trace_compiler_lowering_and_fusion(prec=256)
    s4 = tr["single_block_4x4"]
    assert s4["naive_hamilton"]["pytorch_vs_arb_max_err"] < 1e-14
    assert s4["quat_8mult"]["pytorch_vs_arb_max_err"] < 1e-14
    assert s4["quat_8mult"]["arb_exact_diff_vs_naive_ub"] < 1e-65
    assert s4["quat_spinor_cayley_dickson"]["arb_exact_diff_vs_naive_ub"] < 1e-65
    # Verify key compiler finding: quat_8mult uses MORE total-real EML gates than naive Hamilton
    assert s4["quat_8mult"]["unique_dag_gates"] > s4["naive_hamilton"]["unique_dag_gates"]
    # Verify cross-output CSE sharing saves gates on 2x2 block
    assert tr["block_2x2_8x8_real"]["cross_output_cse_saving_ratio"] > 1.5
    assert tr["block_2x2_8x8_real"]["pytorch_vs_arb_max_err"] < 1e-14
    # Verify L=4 rotor fusion gives >4x gate reduction with <1e-13 Arb parity (float64 pre-composed rotor)
    f4 = tr["rotor_sandwich_fusion"]["L=4"]
    assert f4["gate_reduction_factor"] > 4.0
    assert f4["arb_parity_err"] < 1e-13
    # Verify Layer-3 compiler_pipeline receipts verified
    assert tr["compiler_pipeline_layer3"]["spinor_quat_endo"]["verified"] is True
    assert tr["compiler_pipeline_layer3"]["cl30_bivector_rotor"]["verified"] is True

    # Native LogMuP_QuatLinear folding parity
    fold = verify_logmup_quat_folding(d_in=16, d_out=16, seed=42)
    assert fold["packed_bit_exact"] is True
    assert fold["dense_bit_exact"] is True
    assert fold["clamped_w_max"] <= 3.3 + 1e-7
    assert fold["folding_ratio_packed"] > 1.7


# ------------------------------------------------------------------ 5. Quantization & Strict Chip Cost Accounting

def test_quantization_benchmark_and_r3_cayley_dickson_parity():
    # Exact algebraic check of Cayley-Dickson R3Tile execution against Hamilton product
    rng = np.random.default_rng(99)
    Q = rng.normal(size=(4, 4, 4)) * 0.25
    X = rng.normal(size=(6, 16))
    W = hamilton_left_matrix_np(Q).transpose(0, 2, 1, 3).reshape(16, 16)
    Y_ref = X @ W.T
    Y_r3 = quat_linear_r3_clog8(Q, X, acc_frac_bits=14)
    rel_err = np.linalg.norm(Y_r3 - Y_ref) / np.linalg.norm(Y_ref)
    assert rel_err < 0.03  # CLog8 Q14 1/16-oct mag + 1.4-deg phase accurately reproduces Hamilton product

    qres = run_quantization_benchmark(seed=2026)
    # 8-bit formats keep single-rotor norm drift small; 4-bit formats show significantly higher norm drift
    assert qres["single_rotor_metrics"]["R2_Log8"]["norm_drift_mean"] < 0.03
    assert qres["single_rotor_metrics"]["INT8_row"]["norm_drift_mean"] < 0.01
    assert qres["single_rotor_metrics"]["INT4_g32"]["norm_drift_mean"] > qres["single_rotor_metrics"]["INT8_row"]["norm_drift_mean"]
    # Renormalization reduces single-step vector L2 error on 4-bit rotors
    assert (
        qres["single_rotor_metrics"]["R2_W4_Log4_Opt_g32"]["single_step_vec_rel_l2_renorm"]
        < qres["single_rotor_metrics"]["R2_W4_Log4_Opt_g32"]["single_step_vec_rel_l2_unnorm"]
    )
    # Fusing 128 rotations into 1 rotor beats unfused unnormalized L=128 drift dramatically
    assert (
        qres["chained_rotation_drift"]["R2_Log8"]["fused_single_rotor_l2"]["L=128"]
        < qres["chained_rotation_drift"]["R2_Log8"]["unfused_unnorm_l2"]["L=128"] * 0.25
    )


def test_chip_cost_accounting_no_assumed_compute_speedup():
    chip = compute_chip_cost_accounting(d_in=256, d_out=256)
    by_name = {m["mapping"]: m for m in chip["mappings"]}

    dense = by_name["Dense Real on R2 Log8 (29b acc) [Baseline]"]
    q_exp = by_name["Quat-Expanded (Host-Expanded 4x4) on UNCHANGED R1/R2 Log8"]
    q_pack = by_name["Quat-Packed (8b Log8) on R2 + Proposed Sign/Permute Fetch Unit"]
    q_r3 = by_name["Quat-CayleyDickson on R3 CLog8 Q14/32b (with flat_to_sheet_reenc)"]

    # Unchanged R1/R2 expanded Hamilton has 0.25x train params, 1.0x deployed bytes, 1.0x MACs
    assert q_exp["independent_train_params"] == dense["independent_train_params"] // 4
    assert q_exp["deployed_weight_bytes"] == dense["deployed_weight_bytes"]
    assert q_exp["scalar_muls_or_log_adds"] == dense["scalar_muls_or_log_adds"]

    # Packed R2 with proposed sign/permute fetch saves 4x weight bytes, STILL 1.0x MACs & cycles!
    assert q_pack["deployed_weight_bytes"] == dense["deployed_weight_bytes"] // 4
    assert q_pack["scalar_muls_or_log_adds"] == dense["scalar_muls_or_log_adds"]
    assert q_pack["cycles_on_16pe_tile"] == dense["cycles_on_16pe_tile"]

    # R3 Cayley-Dickson explicitly charges flat_to_sheet_reenc conversions
    assert q_r3["sheet_flat_reenc_conversions"] == 128
    assert q_r3["reenc_energy_nj"] > 0.0


# ------------------------------------------------------------------ 6. Structured LM & Spin(3) Model Sanity

def test_structured_lm_shapes_and_spin3_equivariant_net():
    anchor = Shape(width=60, hidden=164, layers=2, heads=4)
    m_q = StructuredByteLM(anchor, "quat")
    m_c = StructuredByteLM(anchor, "complex")
    m_lr = StructuredByteLM(anchor, "lowrank", lowrank_frac=0.25)
    r_q = _count_model_resources(m_q)
    r_c = _count_model_resources(m_c)
    r_lr = _count_model_resources(m_lr)
    # Quaternion block linear params < Complex block linear params
    assert r_q["train_params_block_linear"] < r_c["train_params_block_linear"]
    # Low-rank control matches quaternion block linear params closely (within 15%)
    assert abs(r_lr["train_params_block_linear"] - r_q["train_params_block_linear"]) / r_q["train_params_block_linear"] < 0.15

    toks = torch.randint(0, 256, (2, 16))
    assert m_q(toks).shape == (2, 16, 256)

    # Spin3RotorComposeNet exact identity when pre_biv=post_biv=0, gain=1 on OOD hemisphere
    net = Spin3RotorComposeNet()
    with torch.no_grad():
        net.pre_biv.zero_()
        net.post_biv.zero_()
        net.gain.fill_(1.0)
    feats, R_steps, v_in, v_out = _sample_spin3_dataset(16, seed=7, ood_global_rot=True)
    assert torch.allclose(net(feats, R_steps, v_in), v_out, atol=1e-6)
