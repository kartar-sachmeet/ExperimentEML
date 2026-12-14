"""Comprehensive pytest suite for EML-FHE-ZK Accelerator.

Covers:
  1. Ring-LWE CKKS canonical encode/decode & encrypt->add/mul->decrypt fidelity.
  2. Individual algebraic & encrypted CKKS accuracy of all 4 fast bilinear kernels
     (`cmat2_21mult`, `cl30_21mult`, `sym3_matmul_18mult`, `mat333_23mult`).
  3. Scale-invariant BFV exact-integer homomorphic multiplication (0 error).
  4. 256-bit Arb Chebyshev degree-7 sigmoid certification & Paterson-Stockmeyer vs Horner
     depth/ct_mul reduction (depth 3 vs 6, 5 vs 6 ct_mul).
  5. End-to-end Encrypted Medical/Genomic AI Inference (Naive vs EML-Accelerated)
     accuracy (< 1e-4 vs 256-bit Arb), ct_mul count (156 -> 88), depth (8 -> 5), and
     modulus bit-budget reduction (log2 Q: 312 -> 222 bits).
  6. Exact BN254 prime-field R1CS witness verification (A*w o B*w = C*w mod p),
     exact F_p output equality, 43.31% constraint savings (incl. public-output binding), tamper detection.
  9. Round-2 cross-model adversarial audit (`TestCrossModelAdversarialAudit`).
  7. Standalone ANSI C99 `eml_fhe_kernels.h` compilation with `gcc -O2 -std=c99 -Wall -Wextra -Werror`
     and exact float64 agreement with 256-bit Arb ground truth.
  8. Report & hardware profile schema integrity (`fhe_zk_report.json`, `hardware_profile.json`).
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

import flint
import numpy as np
import pytest

from fhe_zk_accelerator import (
    BN254_PRIME,
    BFVContext,
    CKKSContext,
    PIPELINE_KERNELS,
    _float_to_bn254_fixed,
    certify_chebyshev_sigmoid_arb,
    cl30_21mult,
    cl30_21mult_ref,
    cmat2_21mult,
    cmat2_21mult_ref,
    compile_medical_classifier_r1cs,
    encrypt_medical_batch,
    infer_medical_encrypted,
    infer_medical_plaintext_arb,
    make_synthetic_medical_batch,
    mat333_23mult,
    mat333_23mult_ref,
    sym3_matmul_18mult,
    sym3_matmul_18mult_ref,
    write_c99_header,
)

HERE = Path(__file__).resolve().parent


def test_ckks_canonical_encode_decode_roundtrip() -> None:
    ctx = CKKSContext(ring_dim=256, max_depth=3, seed=42)
    rng = np.random.default_rng(42)
    vec = rng.uniform(-2.0, 2.0, size=ctx.slots)
    poly = ctx.encode(vec)
    decoded = ctx.decode(poly, ctx.default_scale)
    assert np.max(np.abs(decoded - vec)) < 1e-7


def test_ckks_ring_lwe_encrypt_mul_decrypt_simd() -> None:
    ctx = CKKSContext(ring_dim=256, max_depth=3, seed=7)
    a = np.linspace(-0.8, 0.8, ctx.slots)
    b = np.linspace(0.5, -0.5, ctx.slots)
    ct_a = ctx.encrypt(a)
    ct_b = ctx.encrypt(b)
    ct_prod = ct_a * ct_b
    assert ct_prod.level == ct_a.level - 1
    assert ct_prod.depth == 1
    assert ctx.stats.ct_mul == 1
    assert ctx.stats.rescales == 1
    dec = ctx.decrypt(ct_prod)
    assert np.max(np.abs(dec - a * b)) < 1e-5


def test_bfv_scale_invariant_exact_integer_mul() -> None:
    bfv = BFVContext(ring_dim=256, plaintext_modulus=65537, q_bits=100, seed=11)
    for x, y in [(13, 29), (-42, 19), (105, -31)]:
        ct_x = bfv.encrypt_int(x)
        ct_y = bfv.encrypt_int(y)
        ct_xy = bfv.mul(ct_x, ct_y)
        assert bfv.decrypt_int(ct_xy) == x * y


@pytest.mark.parametrize(
    "name,fast_fn,ref_fn,na,nb,expected_fast_muls",
    [
        ("cmat2_21mult", cmat2_21mult, cmat2_21mult_ref, 8, 8, 21),
        ("cl30_21mult", cl30_21mult, cl30_21mult_ref, 8, 8, 21),
        ("sym3_matmul_18mult", sym3_matmul_18mult, sym3_matmul_18mult_ref, 6, 6, 18),
        ("mat333_23mult", mat333_23mult, mat333_23mult_ref, 9, 9, 23),
    ],
)
def test_four_fast_bilinear_kernels_encrypted_ckks_accuracy(
    name: str, fast_fn, ref_fn, na: int, nb: int, expected_fast_muls: int
) -> None:
    ctx = CKKSContext(ring_dim=256, max_depth=2, seed=101)
    rng = np.random.default_rng(101)
    a_plain = [rng.uniform(-0.5, 0.5, size=8) for _ in range(na)]
    b_plain = [rng.uniform(-0.5, 0.5, size=8) for _ in range(nb)]

    ct_a = [ctx.encrypt(v) for v in a_plain]
    ct_b = [ctx.encrypt(v) for v in b_plain]

    ctx.reset_stats()
    ct_out = fast_fn(ct_a, ct_b)
    assert ctx.stats.ct_mul == expected_fast_muls
    assert ctx.stats.max_depth_used == 1

    ref_out = ref_fn(a_plain, b_plain)
    for ct_i, ref_i in zip(ct_out, ref_out, strict=True):
        dec_i = ctx.decrypt(ct_i)[:8]
        assert np.max(np.abs(dec_i - ref_i)) < 1e-5, f"Kernel {name} exceeded CKKS error bound"


def test_arb_256bit_chebyshev_sigmoid_certification() -> None:
    cert = certify_chebyshev_sigmoid_arb(domain=4.0, precision_bits=256, subintervals=512)
    assert cert.epistemic_grade == "CERTIFIED_ARB_256B"
    assert cert.arb_precision_bits == 256
    assert cert.arb_sup_error_ub < 0.01  # < 1% uniform sigmoid probability error on [-4, 4]

    # Probe points in 256-bit Arb must lie strictly inside certified bound
    flint.ctx.prec = 256
    for x_val in (-4.0, -2.5, -1.0, 0.0, 1.0, 2.5, 4.0):
        x = flint.arb(x_val)
        exact_sig = flint.arb(1) / (flint.arb(1) + (-x).exp())
        approx_sig = cert.eval_arb(x)
        assert float(abs(approx_sig - exact_sig).upper()) <= cert.arb_sup_error_ub


def test_paterson_stockmeyer_vs_horner_depth_and_accuracy() -> None:
    cert = certify_chebyshev_sigmoid_arb(domain=4.0, precision_bits=256, subintervals=256)
    xs = np.linspace(-3.5, 3.5, 16)
    expected = np.array([cert.eval_float_ps(float(x)) for x in xs])

    # Paterson-Stockmeyer needs only depth 3 and 5 ct_mul
    ctx_ps = CKKSContext(ring_dim=256, max_depth=3, seed=202)
    ct_x_ps = ctx_ps.encrypt(xs)
    ctx_ps.reset_stats()
    ct_y_ps = cert.eval_ckks_paterson_stockmeyer(ct_x_ps)
    assert ctx_ps.stats.ct_mul == 5
    assert ctx_ps.stats.max_depth_used == 3
    dec_ps = ctx_ps.decrypt(ct_y_ps)[:16]
    assert np.max(np.abs(dec_ps - expected)) < 1e-4

    # Naive Horner needs depth 6 and 6 ct_mul
    ctx_h = CKKSContext(ring_dim=256, max_depth=6, seed=202)
    ct_x_h = ctx_h.encrypt(xs)
    ctx_h.reset_stats()
    ct_y_h = cert.eval_ckks_naive_horner(ct_x_h)
    assert ctx_h.stats.ct_mul == 6
    assert ctx_h.stats.max_depth_used == 6
    dec_h = ctx_h.decrypt(ct_y_h)[:16]
    assert np.max(np.abs(dec_h - expected)) < 1e-4
    # EML saves 3 full modulus levels (90 bits of log2 Q) on activation alone!
    assert ctx_h.log2_Q - ctx_ps.log2_Q > 85.0


def test_end_to_end_encrypted_medical_inference_naive_vs_eml() -> None:
    cert = certify_chebyshev_sigmoid_arb(domain=4.0, precision_bits=256, subintervals=256)
    batch = make_synthetic_medical_batch(batch_size=12, seed=2026)
    arb_gt = infer_medical_plaintext_arb(batch, cert, precision_bits=256)
    poly_gt = np.asarray(arb_gt["poly_probs"])

    # Naive (depth 8, 156 ct_mul)
    ctx_naive = CKKSContext(ring_dim=256, max_depth=8, seed=2026)
    enc_naive = encrypt_medical_batch(ctx_naive, batch)
    ctx_naive.reset_stats()
    ct_naive = infer_medical_encrypted(enc_naive, cert, mode="naive")
    dec_naive = ctx_naive.decrypt(ct_naive)[:12]
    assert ctx_naive.stats.ct_mul == 156
    assert ctx_naive.stats.max_depth_used == 8
    assert np.max(np.abs(dec_naive - poly_gt)) < 1e-4

    # EML-Accelerated (depth 5, 88 ct_mul)
    ctx_eml = CKKSContext(ring_dim=256, max_depth=5, seed=2026)
    enc_eml = encrypt_medical_batch(ctx_eml, batch)
    ctx_eml.reset_stats()
    ct_eml = infer_medical_encrypted(enc_eml, cert, mode="eml")
    dec_eml = ctx_eml.decrypt(ct_eml)[:12]
    assert ctx_eml.stats.ct_mul == 88
    assert ctx_eml.stats.max_depth_used == 5
    assert np.max(np.abs(dec_eml - poly_gt)) < 1e-4
    assert ctx_eml.log2_Q < ctx_naive.log2_Q - 85.0


def test_bn254_r1cs_witness_exact_verification_and_savings() -> None:
    cert = certify_chebyshev_sigmoid_arb(domain=4.0, precision_bits=256, subintervals=128)
    batch = make_synthetic_medical_batch(batch_size=4, seed=99)

    for idx in range(4):
        inputs_fp = {
            "ecg_spec_a": [_float_to_bn254_fixed(float(v[idx])) for v in batch.ecg_spec_a],
            "ecg_filter_b": [_float_to_bn254_fixed(float(v[idx])) for v in batch.ecg_filter_b],
            "vcg_a": [_float_to_bn254_fixed(float(v[idx])) for v in batch.vcg_a],
            "vcg_b": [_float_to_bn254_fixed(float(v[idx])) for v in batch.vcg_b],
            "geno_cov_a": [_float_to_bn254_fixed(float(v[idx])) for v in batch.geno_cov_a],
            "geno_cov_b": [_float_to_bn254_fixed(float(v[idx])) for v in batch.geno_cov_b],
            "head_weights_b": [_float_to_bn254_fixed(float(v[idx])) for v in batch.head_weights_b],
        }
        r1cs_naive, out_naive = compile_medical_classifier_r1cs(inputs_fp, cert, mode="naive")
        r1cs_eml, out_eml = compile_medical_classifier_r1cs(inputs_fp, cert, mode="eml")

        ok_n, fail_n = r1cs_naive.verify()
        ok_e, fail_e = r1cs_eml.verify()
        assert ok_n and fail_n == 0
        assert ok_e and fail_e == 0
        # 156 / 88 multiplication gates + 1 public-output binding row each (Round-2 audit fix)
        assert r1cs_naive.num_mul_constraints == 156
        assert r1cs_eml.num_mul_constraints == 88
        assert r1cs_naive.num_constraints == 157
        assert r1cs_eml.num_constraints == 89
        # Exact algebraic equality in F_{BN254_PRIME}!
        assert out_naive.value() == out_eml.value()


def test_bn254_r1cs_rejects_tampered_witness() -> None:
    cert = certify_chebyshev_sigmoid_arb(domain=4.0, precision_bits=256, subintervals=64)
    batch = make_synthetic_medical_batch(batch_size=1, seed=7)
    inputs_fp = {
        "ecg_spec_a": [_float_to_bn254_fixed(float(v[0])) for v in batch.ecg_spec_a],
        "ecg_filter_b": [_float_to_bn254_fixed(float(v[0])) for v in batch.ecg_filter_b],
        "vcg_a": [_float_to_bn254_fixed(float(v[0])) for v in batch.vcg_a],
        "vcg_b": [_float_to_bn254_fixed(float(v[0])) for v in batch.vcg_b],
        "geno_cov_a": [_float_to_bn254_fixed(float(v[0])) for v in batch.geno_cov_a],
        "geno_cov_b": [_float_to_bn254_fixed(float(v[0])) for v in batch.geno_cov_b],
        "head_weights_b": [_float_to_bn254_fixed(float(v[0])) for v in batch.head_weights_b],
    }
    r1cs_eml, _ = compile_medical_classifier_r1cs(inputs_fp, cert, mode="eml")
    bad_witness = list(r1cs_eml.witness)
    bad_witness[-1] = (bad_witness[-1] + 1) % BN254_PRIME
    ok, failed = r1cs_eml.verify(bad_witness)
    assert not ok
    assert failed >= 1


def test_c99_header_compiles_with_gcc_werror_and_matches_arb() -> None:
    cert = certify_chebyshev_sigmoid_arb(domain=4.0, precision_bits=256, subintervals=256)
    batch = make_synthetic_medical_batch(batch_size=2, seed=2026)
    arb_gt = infer_medical_plaintext_arb(batch, cert, precision_bits=256)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        hdr = write_c99_header(tmp / "eml_fhe_kernels.h", cert)
        ecg_a = ", ".join(f"{float(v[0]):.17g}" for v in batch.ecg_spec_a)
        ecg_b = ", ".join(f"{float(v[0]):.17g}" for v in batch.ecg_filter_b)
        vcg_a = ", ".join(f"{float(v[0]):.17g}" for v in batch.vcg_a)
        vcg_b = ", ".join(f"{float(v[0]):.17g}" for v in batch.vcg_b)
        gen_a = ", ".join(f"{float(v[0]):.17g}" for v in batch.geno_cov_a)
        gen_b = ", ".join(f"{float(v[0]):.17g}" for v in batch.geno_cov_b)
        hd_b = ", ".join(f"{float(v[0]):.17g}" for v in batch.head_weights_b)

        src = tmp / "test_c99.c"
        exe = tmp / "test_c99"
        src.write_text(
            f"""
#include <stdio.h>
#include "eml_fhe_kernels.h"
int main(void) {{
    const double ecg_a[8] = {{{ecg_a}}};
    const double ecg_b[8] = {{{ecg_b}}};
    const double vcg_a[8] = {{{vcg_a}}};
    const double vcg_b[8] = {{{vcg_b}}};
    const double gen_a[6] = {{{gen_a}}};
    const double gen_b[6] = {{{gen_b}}};
    const double hd_b[9]  = {{{hd_b}}};
    printf("%.17g\\n", eml_medical_risk_infer(ecg_a, ecg_b, vcg_a, vcg_b, gen_a, gen_b, hd_b));
    return 0;
}}
""",
            encoding="utf-8",
        )
        comp = subprocess.run(
            ["gcc", "-O2", "-std=c99", "-Wall", "-Wextra", "-Werror", "-Wpedantic", f"-I{hdr.parent}", str(src), "-lm", "-o", str(exe)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert comp.returncode == 0, comp.stderr
        out = subprocess.run([str(exe)], capture_output=True, text=True, check=True).stdout.strip()
        assert abs(float(out) - arb_gt["poly_probs"][0]) < 1e-14


def test_persisted_reports_and_hardware_profile_schema() -> None:
    report_path = HERE / "fhe_zk_report.json"
    hw_path = HERE / "hardware_profile.json"
    assert report_path.exists(), "Run benchmark_fhe_zk.py to generate fhe_zk_report.json"
    assert hw_path.exists(), "Run benchmark_fhe_zk.py to generate hardware_profile.json"

    report = json.loads(report_path.read_text(encoding="utf-8"))
    hw = json.loads(hw_path.read_text(encoding="utf-8"))

    assert report["bn254_r1cs"]["eml_witness_valid"] is True
    assert report["bn254_r1cs"]["exact_fp_output_equality"] is True
    assert report["bn254_r1cs"]["r1cs_saving_pct"] > 40.0
    assert report["ckks_benchmarks"]["N256"]["eml_accelerated"]["max_abs_err_vs_arb_poly"] < 1e-4
    assert report["c99_verification"]["compiled_clean"] is True
    assert hw["round1_chip_architecture_thesis"]["proposal_id"] == "Proposal D"
    assert len(hw["round1_chip_architecture_thesis"]["honest_tradeoff_analysis"]["where_eoe_conversion_hurts"]) >= 2


# =============================================================================
# Round-2 cross-model adversarial audit (auditor: eml-claude-1, claude family)
# =============================================================================


@pytest.fixture(scope="module")
def cert():
    return certify_chebyshev_sigmoid_arb(domain=4.0, precision_bits=256, subintervals=64)


class TestCrossModelAdversarialAudit:
    """Executable witnesses for every Round-2 counterargument (see round2_audit_fhe.json)."""

    def test_ca1_in_box_inputs_escape_certified_domain_and_are_refused(self, cert) -> None:
        import benchmark_fhe_zk as bench
        from fhe_zk_accelerator import logit_interval_bound

        bound = logit_interval_bound(bench.INPUT_RADII)
        assert bound > 15.0  # Arb: the generator box does not imply |logit| <= 4
        logit, corner = bench.adversarial_logit_corner(restarts=20)
        assert abs(logit) > cert.domain
        assert cert.eval_float_ps(logit) > 50.0  # P_7 "probability" far outside [0, 1]
        batch = make_synthetic_medical_batch(batch_size=4, seed=2026)
        for f, vals in corner.items():
            for i, x in enumerate(vals):
                getattr(batch, f)[i][0] = x
        ctx = CKKSContext(ring_dim=64, max_depth=5, seed=1)
        with pytest.raises(ValueError, match="certified domain"):
            encrypt_medical_batch(ctx, batch, activation=cert)
        # Certified shrink of the input box: Arb bound <= domain.
        s = (cert.domain / bound) ** (1.0 / 3.0) * (1 - 1e-9)
        assert logit_interval_bound({f: r * s for f, r in bench.INPUT_RADII.items()}) <= cert.domain
        # Honest benchmark batch is admitted.
        encrypt_medical_batch(ctx, make_synthetic_medical_batch(4, 2026), activation=cert)

    def test_ca2_ckks_add_refuses_non_integer_scale_ratio(self) -> None:
        ctx = CKKSContext(ring_dim=64, max_depth=2, seed=3)
        v = np.linspace(-1.0, 1.0, ctx.slots)
        a = ctx.encrypt(v)
        with pytest.raises(ValueError, match="not integral"):
            _ = a * 0.3 + a  # was: silently decrypted to 1.0*v (abs err 0.1)
        ok = ctx.decrypt(a * 0.5 + a)[: ctx.slots]  # integral ratio 2 stays exact
        assert np.max(np.abs(ok - 1.5 * v)) < 1e-4
        combo = ctx.decrypt(ctx.linear_combo_plain([(0.3, a), (1.0, a)]))[: ctx.slots]
        assert np.max(np.abs(combo - 1.3 * v)) < 1e-4

    def test_ca3_r1cs_foreign_witness_cannot_prove_claimed_output(self, cert) -> None:
        import benchmark_fhe_zk as bench

        batch = make_synthetic_medical_batch(batch_size=3, seed=11)
        atk = bench.r1cs_output_forgery_attack(batch, cert)
        assert atk["constraint_matrices_input_independent"] and atk["outputs_differ"]
        assert atk["foreign_witness_accepted_without_public_binding"] is True  # the pre-fix hole
        assert atk["foreign_witness_accepted_with_public_output"] is False
        b, out = compile_medical_classifier_r1cs(bench.r1cs_inputs(batch, 0), cert, mode="eml")
        assert b.verify(public_values=[out.value()])[0]
        assert not b.verify(public_values=[(out.value() + 1) % BN254_PRIME])[0]
        assert not b.verify(b.witness[:-1])[0]  # truncated witness rejected, no IndexError

    def test_ca3b_every_aux_wire_is_constrained_exactly_once(self, cert) -> None:
        batch = make_synthetic_medical_batch(batch_size=1, seed=5)
        import benchmark_fhe_zk as bench

        b, _ = compile_medical_classifier_r1cs(bench.r1cs_inputs(batch, 0), cert, mode="eml")
        n_inputs = 1 + sum(n for _, n in bench.MEDICAL_INPUT_FIELDS)
        defined = [next(iter(c)) for c in b.C]
        assert all(len(c) == 1 and list(c.values()) == [1] for c in b.C)
        assert sorted(defined) == list(range(n_inputs, len(b.witness)))
        for row_idx, (a_row, b_row) in enumerate(zip(b.A, b.B, strict=True)):
            assert all(i < defined[row_idx] for i in (*a_row, *b_row))  # no forward references
        for row_idx in range(b.num_constraints):  # perturbing any aux wire breaks its row
            w = list(b.witness)
            w[defined[row_idx]] = (w[defined[row_idx]] + 1) % BN254_PRIME
            assert not b.verify(w, public_values=[w[i] for i in b.public_indices])[0]

    def test_ca4_c99_bit_exact_strict_and_checked_entry_points(self, cert) -> None:
        import benchmark_fhe_zk as bench

        with tempfile.TemporaryDirectory() as tmpdir:
            hdr = write_c99_header(Path(tmpdir) / "eml_fhe_kernels.h", cert)
            res = bench.run_round2_c99_differential(hdr, cert, cases=200)
        strict = res["strict_O2_pedantic"]
        assert strict["bit_mismatches"] == 0
        assert strict["unchecked_p7_at_minus10"] > 100.0
        assert strict["checked_status_minus10"] == 1 and 0.0 < strict["checked_p7_at_minus10"] < 0.05
        assert strict["checked_status_nan"] == 2 and strict["checked_nan_passthrough"]
        assert res["fast_math_rejected_at_compile_time"] is True

    def test_ca5_depth_saving_is_baseline_artifact(self, cert) -> None:
        batch = make_synthetic_medical_batch(batch_size=4, seed=2026)
        stats = {}
        for mode, depth in (("naive_pow2", 5), ("eml", 5)):
            ctx = CKKSContext(ring_dim=64, max_depth=depth, seed=2026)
            enc = encrypt_medical_batch(ctx, batch)
            ctx.reset_stats()
            infer_medical_encrypted(enc, cert, mode=mode)
            stats[mode] = ctx.stats.to_dict()
        assert stats["naive_pow2"]["max_depth_used"] == stats["eml"]["max_depth_used"] == 5
        assert (stats["naive_pow2"]["ct_mul"], stats["eml"]["ct_mul"]) == (155, 88)

    def test_ca6_hardware_profile_provenance_and_withdrawn_claims(self) -> None:
        hw = json.loads((HERE / "hardware_profile.json").read_text(encoding="utf-8"))
        rep = json.loads((HERE / "fhe_zk_report.json").read_text(encoding="utf-8"))
        lev = hw["measured_algorithmic_leverage"]
        assert lev["depth_saving_pct_vs_competent_pow2"] == 0.0
        prod = hw["cryptographic_hardware_bottlenecks"]["production_bootstrapped_params"]
        assert prod["rns_limb_saving_pct_vs_competent_pow2"] == 0.0
        assert prod["rns_limb_saving_pct_vs_horner"] < 20.0  # not the Round-1 38%
        sizing = hw["leveled_ckks_security_sizing"]["schedules"]
        assert all(s["log2_PQ_keyswitch_bits"] > s["log2_Q_bits"] for s in sizing.values())
        assert hw["cryptographic_hardware_bottlenecks"]["zk_prover_sizing"]["msm_size_saving_pct"] < 40.0
        for sec in ("measured_algorithmic_leverage", "leveled_ckks_security_sizing"):
            assert "grade" in hw[sec]
        assert hw["cryptographic_hardware_bottlenecks"]["ntt_memory_bandwidth_wall"]["grade"] == "UNCITED_ESTIMATE"
        r2 = rep["round2_adversarial_audit"]
        assert r2["domain_escape"]["client_admission_check_rejects"] is True
        assert r2["r1cs_output_forgery"]["foreign_witness_accepted_with_public_output"] is False
        assert "N >= 32768" in rep["trust_boundary_grades"]["security_note"]
