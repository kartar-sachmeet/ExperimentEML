"""Benchmark & Hardware Profile Generator for EML-FHE-ZK Accelerator.

Runs:
  1. 256-bit Arb certification of degree-7 Chebyshev EML-Sigmoid on [-4, 4].
  2. Real Ring-LWE CKKS Encrypted Medical/Genomic AI Inference (Naive vs EML-Accelerated)
     at N=256 and N=512, measuring exact ct_mul count, multiplicative depth, required
     modulus bit-budget log2(Q), decrypted accuracy vs 256-bit Arb ground truth,
     ciphertext noise estimate, and wall-clock speedup.
  3. Scale-invariant BFV exact integer homomorphic check.
  4. Exact BN254 prime-field R1CS witness compilation & algebraic verification
     (A*w o B*w = C*w mod p) comparing Naive (156) vs EML (88) constraints.
  5. Standalone ANSI C99 header emission (`eml_fhe_kernels.h`) & verification via
     `gcc -O2 -std=c99 -Wall -Wextra -Werror`.
  6. Emits `fhe_zk_report.json` and `hardware_profile.json`.
"""
from __future__ import annotations

import json
import math
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np

from fhe_zk_accelerator import (
    BN254_PRIME,
    BFVContext,
    CKKSContext,
    PIPELINE_KERNELS,
    __version__,
    certify_chebyshev_sigmoid_arb,
    compile_medical_classifier_r1cs,
    encrypt_medical_batch,
    infer_medical_encrypted,
    infer_medical_plaintext_arb,
    make_synthetic_medical_batch,
    write_c99_header,
    _float_to_bn254_fixed,
    MEDICAL_INPUT_FIELDS,
    certify_batch_logit_domain,
    logit_interval_bound,
    _logit_from_inputs,
)

HERE = Path(__file__).resolve().parent


def verify_c99_header_with_gcc(header_path: Path, activation: Any, batch: Any, arb_gt: dict[str, list[float]]) -> dict[str, Any]:
    """Compile and execute a C99 verification harness with `gcc -O2 -std=c99 -Wall -Wextra -Werror`."""
    idx = 0
    ecg_a = ", ".join(f"{float(v[idx]):.17g}" for v in batch.ecg_spec_a)
    ecg_b = ", ".join(f"{float(v[idx]):.17g}" for v in batch.ecg_filter_b)
    vcg_a = ", ".join(f"{float(v[idx]):.17g}" for v in batch.vcg_a)
    vcg_b = ", ".join(f"{float(v[idx]):.17g}" for v in batch.vcg_b)
    gen_a = ", ".join(f"{float(v[idx]):.17g}" for v in batch.geno_cov_a)
    gen_b = ", ".join(f"{float(v[idx]):.17g}" for v in batch.geno_cov_b)
    hd_b = ", ".join(f"{float(v[idx]):.17g}" for v in batch.head_weights_b)

    driver_c = f"""
#include <stdio.h>
#include <math.h>
#include "{header_path.name}"

int main(void) {{
    const double ecg_a[8] = {{{ecg_a}}};
    const double ecg_b[8] = {{{ecg_b}}};
    const double vcg_a[8] = {{{vcg_a}}};
    const double vcg_b[8] = {{{vcg_b}}};
    const double gen_a[6] = {{{gen_a}}};
    const double gen_b[6] = {{{gen_b}}};
    const double hd_b[9]  = {{{hd_b}}};
    const double prob = eml_medical_risk_infer(ecg_a, ecg_b, vcg_a, vcg_b, gen_a, gen_b, hd_b);
    printf("%.17g\\n", prob);
    return 0;
}}
"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        src = tmp / "verify_eml_fhe.c"
        exe = tmp / "verify_eml_fhe"
        src.write_text(driver_c, encoding="utf-8")
        cmd = [
            "gcc",
            "-O2",
            "-std=c99",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-Wpedantic",
            f"-I{header_path.parent}",
            str(src),
            "-lm",
            "-o",
            str(exe),
        ]
        comp = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if comp.returncode != 0:
            raise RuntimeError(f"gcc -Werror failed:\n{comp.stderr}")
        run = subprocess.run([str(exe)], capture_output=True, text=True, check=True)
        c99_prob = float(run.stdout.strip())

    arb_poly = arb_gt["poly_probs"][idx]
    err_vs_arb_poly = abs(c99_prob - arb_poly)
    return {
        "header_file": header_path.name,
        "compiler_flags": "gcc -O2 -std=c99 -Wall -Wextra -Werror -Wpedantic",
        "compiled_clean": True,
        "c99_output_patient0": c99_prob,
        "arb_256b_poly_patient0": arb_poly,
        "abs_error_vs_arb_256b_poly": err_vs_arb_poly,
        "exact_float64_match": err_vs_arb_poly < 1e-14,
    }


def run_ckks_benchmark(ring_dim: int, batch_size: int = 16, seed: int = 2026) -> dict[str, Any]:
    """Run real Ring-LWE CKKS Naive vs EML-Accelerated medical inference at ring_dim N."""
    activation = certify_chebyshev_sigmoid_arb(domain=4.0, precision_bits=256, subintervals=512)
    batch = make_synthetic_medical_batch(batch_size=batch_size, seed=seed)
    arb_gt = infer_medical_plaintext_arb(batch, activation, precision_bits=256)
    poly_gt = np.asarray(arb_gt["poly_probs"], dtype=np.float64)
    exact_gt = np.asarray(arb_gt["exact_sigmoid_probs"], dtype=np.float64)

    # 1. Naive requires multiplicative depth 8 (2 bilinear + 6 Horner)
    ctx_naive = CKKSContext(ring_dim=ring_dim, max_depth=8, seed=seed)
    enc_naive = encrypt_medical_batch(ctx_naive, batch)
    ctx_naive.reset_stats()
    t0 = time.perf_counter()
    ct_out_naive = infer_medical_encrypted(enc_naive, activation, mode="naive")
    t_naive_ms = (time.perf_counter() - t0) * 1000.0
    dec_naive = ctx_naive.decrypt(ct_out_naive)[:batch_size]
    naive_stats = ctx_naive.stats.to_dict()

    # 2. EML-Accelerated only requires multiplicative depth 5 (2 bilinear + 3 Paterson-Stockmeyer)
    ctx_eml = CKKSContext(ring_dim=ring_dim, max_depth=5, seed=seed)
    enc_eml = encrypt_medical_batch(ctx_eml, batch)
    ctx_eml.reset_stats()
    t0 = time.perf_counter()
    ct_out_eml = infer_medical_encrypted(enc_eml, activation, mode="eml")
    t_eml_ms = (time.perf_counter() - t0) * 1000.0
    dec_eml = ctx_eml.decrypt(ct_out_eml)[:batch_size]
    eml_stats = ctx_eml.stats.to_dict()

    # 2b. Round-2 audit: competent monomial baseline (power-of-two products, depth 5 total)
    ctx_pow2 = CKKSContext(ring_dim=ring_dim, max_depth=5, seed=seed)
    enc_pow2 = encrypt_medical_batch(ctx_pow2, batch)
    ctx_pow2.reset_stats()
    t0 = time.perf_counter()
    ct_out_pow2 = infer_medical_encrypted(enc_pow2, activation, mode="naive_pow2")
    t_pow2_ms = (time.perf_counter() - t0) * 1000.0
    dec_pow2 = ctx_pow2.decrypt(ct_out_pow2)[:batch_size]
    pow2_stats = ctx_pow2.stats.to_dict()

    # 3. Also measure EML on the same depth-8 context to isolate pure ct_mul reduction
    ctx_naive.reset_stats()
    t0 = time.perf_counter()
    ct_out_eml_d8 = infer_medical_encrypted(enc_naive, activation, mode="eml")
    t_eml_same_ctx_ms = (time.perf_counter() - t0) * 1000.0
    dec_eml_d8 = ctx_naive.decrypt(ct_out_eml_d8)[:batch_size]

    naive_max_err_poly = float(np.max(np.abs(dec_naive - poly_gt)))
    eml_max_err_poly = float(np.max(np.abs(dec_eml - poly_gt)))
    eml_d8_max_err_poly = float(np.max(np.abs(dec_eml_d8 - poly_gt)))
    eml_max_err_exact_sigmoid = float(np.max(np.abs(dec_eml - exact_gt)))

    ct_mul_saving_pct = 100.0 * (naive_stats["ct_mul"] - eml_stats["ct_mul"]) / naive_stats["ct_mul"]
    depth_saving_pct = (
        100.0
        * (naive_stats["max_depth_used"] - eml_stats["max_depth_used"])
        / naive_stats["max_depth_used"]
    )
    log2_q_saving_bits = ctx_naive.log2_Q - ctx_eml.log2_Q
    log2_q_saving_pct = 100.0 * log2_q_saving_bits / ctx_naive.log2_Q

    def log2_pq(c: CKKSContext) -> float:
        return round(math.log2(c.P) + c.log2_Q, 2)

    return {
        "ring_dim_N": ring_dim,
        "simd_slots": ring_dim // 2,
        "patients_in_batch": batch_size,
        "naive_pow2_competent_baseline": {
            "note": "Round-2 audit: same naive bilinear kernels, but P_7 by power-of-two monomials "
                    "(u2,u3=u2*u,u4=u2*u2,u5=u4*u,u7=u4*u3): depth 3, 5 ct_mul.",
            "required_depth": pow2_stats["max_depth_used"],
            "log2_Q_bits": round(ctx_pow2.log2_Q, 2),
            "log2_PQ_keyswitch_bits": log2_pq(ctx_pow2),
            "ops": pow2_stats,
            "inference_time_ms": round(t_pow2_ms, 3),
            "max_abs_err_vs_arb_poly": float(np.max(np.abs(dec_pow2 - poly_gt))),
        },
        "naive": {
            "required_depth": 8,
            "log2_Q_bits": round(ctx_naive.log2_Q, 2),
            "log2_PQ_keyswitch_bits": log2_pq(ctx_naive),
            "ops": naive_stats,
            "inference_time_ms": round(t_naive_ms, 3),
            "final_level": ct_out_naive.level,
            "max_abs_err_vs_arb_poly": naive_max_err_poly,
        },
        "eml_accelerated": {
            "required_depth": 5,
            "log2_Q_bits": round(ctx_eml.log2_Q, 2),
            "log2_PQ_keyswitch_bits": log2_pq(ctx_eml),
            "ops": eml_stats,
            "inference_time_ms": round(t_eml_ms, 3),
            "inference_time_same_depth8_ctx_ms": round(t_eml_same_ctx_ms, 3),
            "final_level": ct_out_eml.level,
            "max_abs_err_vs_arb_poly": eml_max_err_poly,
            "max_abs_err_same_depth8_vs_arb_poly": eml_d8_max_err_poly,
            "max_abs_err_vs_arb_exact_sigmoid": eml_max_err_exact_sigmoid,
        },
        "gains": {
            "ct_mul_reduction": f"{naive_stats['ct_mul']} -> {eml_stats['ct_mul']}",
            "ct_mul_saving_pct": round(ct_mul_saving_pct, 2),
            "depth_reduction": f"{naive_stats['max_depth_used']} -> {eml_stats['max_depth_used']}",
            "depth_saving_pct": round(depth_saving_pct, 2),
            "log2_Q_bits_saved": round(log2_q_saving_bits, 2),
            "log2_Q_saving_pct": round(log2_q_saving_pct, 2),
            "wall_clock_speedup_depth_matched": round(t_naive_ms / t_eml_ms, 3),
            "wall_clock_speedup_same_modulus": round(t_naive_ms / t_eml_same_ctx_ms, 3),
        },
        "gains_vs_competent_baseline": {
            "ct_mul_reduction": f"{pow2_stats['ct_mul']} -> {eml_stats['ct_mul']}",
            "ct_mul_saving_pct": round(100.0 * (pow2_stats["ct_mul"] - eml_stats["ct_mul"]) / pow2_stats["ct_mul"], 2),
            "depth_reduction": f"{pow2_stats['max_depth_used']} -> {eml_stats['max_depth_used']}",
            "depth_saving_pct": round(100.0 * (pow2_stats["max_depth_used"] - eml_stats["max_depth_used"]) / pow2_stats["max_depth_used"], 2),
            "log2_Q_bits_saved": round(ctx_pow2.log2_Q - ctx_eml.log2_Q, 2),
            "wall_clock_speedup_same_depth": round(t_pow2_ms / t_eml_ms, 3),
            "attribution": "The 8 -> 5 depth / log2(Q) saving is entirely the activation schedule "
                           "(sequential Horner vs any depth-3 schedule); the EML bilinear kernels "
                           "are depth 1 like the naive ones and contribute only the ct_mul saving.",
        },
    }


def r1cs_inputs(batch: Any, idx: int) -> dict[str, list[int]]:
    return {f: [_float_to_bn254_fixed(float(v[idx])) for v in getattr(batch, f)] for f, _ in MEDICAL_INPUT_FIELDS}


def r1cs_output_forgery_attack(batch: Any, activation: Any) -> dict[str, Any]:
    """Round-2 attack: reuse an honest witness for patient 2 to "prove" patient 1's circuit.

    The constraint matrices do not depend on the input values, so the honest verifier accepts the
    foreign witness. What decides soundness is whether the claimed output is bound to a public wire.
    """
    b1, out1 = compile_medical_classifier_r1cs(r1cs_inputs(batch, 1), activation, mode="eml")
    b2, out2 = compile_medical_classifier_r1cs(r1cs_inputs(batch, 2), activation, mode="eml")
    same_matrices = b1.A == b2.A and b1.B == b2.B and b1.C == b2.C
    claimed = out1.value()
    # Pre-fix verifier semantics: constraints only, no statement.
    constraints_only_ok = b1.verify(b2.witness, public_values=[b2.witness[i] for i in b1.public_indices])[0]
    # Post-fix: verifier fixes the claimed output as the public statement.
    bound_ok = b1.verify(b2.witness, public_values=[claimed])[0]
    return {
        "constraint_matrices_input_independent": same_matrices,
        "outputs_differ": out1.value() != out2.value(),
        "foreign_witness_accepted_without_public_binding": constraints_only_ok,
        "foreign_witness_accepted_with_public_output": bound_ok,
        "public_wires": len(b1.public_indices),
    }


def run_bn254_r1cs_benchmark(batch: Any, activation: Any) -> dict[str, Any]:
    """Compile and algebraically verify exact BN254 R1CS witnesses for Naive vs EML."""
    inputs_fp = r1cs_inputs(batch, 0)
    r1cs_pow2, out_pow2 = compile_medical_classifier_r1cs(inputs_fp, activation, mode="naive_pow2")

    r1cs_naive, out_naive = compile_medical_classifier_r1cs(inputs_fp, activation, mode="naive")
    r1cs_eml, out_eml = compile_medical_classifier_r1cs(inputs_fp, activation, mode="eml")

    ok_naive, fail_naive = r1cs_naive.verify()
    ok_eml, fail_eml = r1cs_eml.verify()
    exact_fp_equal = out_naive.value() == out_eml.value()

    saving_pct = (
        100.0
        * (r1cs_naive.num_constraints - r1cs_eml.num_constraints)
        / r1cs_naive.num_constraints
    )

    def ntt_domain(n: int) -> int:
        return 1 << max(0, (n - 1).bit_length())

    return {
        "public_output_bound": bool(r1cs_eml.public_indices),
        "naive_mul_constraints": r1cs_naive.num_mul_constraints,
        "eml_mul_constraints": r1cs_eml.num_mul_constraints,
        "naive_pow2_constraints": r1cs_pow2.num_constraints,
        "r1cs_saving_vs_pow2_pct": round(
            100.0 * (r1cs_pow2.num_constraints - r1cs_eml.num_constraints) / r1cs_pow2.num_constraints, 2
        ),
        "pow2_exact_fp_output_equality": out_pow2.value() == out_eml.value(),
        "witness_wires_naive": len(r1cs_naive.witness),
        "witness_wires_eml": len(r1cs_eml.witness),
        "witness_wire_saving_pct": round(
            100.0 * (len(r1cs_naive.witness) - len(r1cs_eml.witness)) / len(r1cs_naive.witness), 2
        ),
        "ntt_domain_naive": ntt_domain(r1cs_naive.num_constraints),
        "ntt_domain_eml": ntt_domain(r1cs_eml.num_constraints),
        "output_forgery_attack": r1cs_output_forgery_attack(batch, activation),
        "epistemic_grade": "EXACT_BN254_R1CS_WITNESS_CHECK",
        "bn254_scalar_prime": str(BN254_PRIME),
        "naive_constraints": r1cs_naive.num_constraints,
        "eml_constraints": r1cs_eml.num_constraints,
        "constraints_saved": r1cs_naive.num_constraints - r1cs_eml.num_constraints,
        "r1cs_saving_pct": round(saving_pct, 2),
        "naive_witness_valid": ok_naive,
        "naive_failed_constraints": fail_naive,
        "eml_witness_valid": ok_eml,
        "eml_failed_constraints": fail_eml,
        "exact_fp_output_equality": exact_fp_equal,
        "output_fp_hex": hex(out_eml.value()),
    }


def run_bfv_exact_integer_check(seed: int = 2026) -> dict[str, Any]:
    """Verify exact zero-error integer homomorphic multiplication in scale-invariant BFV."""
    bfv = BFVContext(ring_dim=256, plaintext_modulus=65537, q_bits=100, seed=seed)
    a_val, b_val = 17, -23
    ct_a = bfv.encrypt_int(a_val)
    ct_b = bfv.encrypt_int(b_val)
    ct_prod = bfv.mul(ct_a, ct_b)
    dec_prod = bfv.decrypt_int(ct_prod)
    return {
        "ring_dim_N": bfv.N,
        "plaintext_modulus_t": bfv.t,
        "ciphertext_modulus_bits": bfv.q.bit_length(),
        "inputs": [a_val, b_val],
        "expected": a_val * b_val,
        "decrypted": dec_prod,
        "exact_match": dec_prod == a_val * b_val,
    }


INPUT_RADII = {"ecg_spec_a": 0.35, "ecg_filter_b": 0.35, "vcg_a": 0.30, "vcg_b": 0.30,
               "geno_cov_a": 0.35, "geno_cov_b": 0.35, "head_weights_b": 0.40}


def adversarial_logit_corner(restarts: int = 60, seed: int = 0) -> tuple[float, dict[str, list[float]]]:
    """Coordinate ascent over the generator's input box corners maximising |logit|."""
    rng = np.random.default_rng(seed)
    best: tuple[float, dict[str, list[float]]] = (0.0, {})
    for _ in range(restarts):
        v = {f: [float(x) for x in rng.choice([-INPUT_RADII[f], INPUT_RADII[f]], n)] for f, n in MEDICAL_INPUT_FIELDS}
        for _sweep in range(3):
            for f, n in MEDICAL_INPUT_FIELDS:
                for i in range(n):
                    cand = []
                    for sgn in (-1.0, 1.0):
                        v[f][i] = sgn * INPUT_RADII[f]
                        cand.append((abs(_logit_from_inputs(v)), sgn * INPUT_RADII[f]))
                    v[f][i] = max(cand)[1]
        val = float(_logit_from_inputs(v))
        if abs(val) > abs(best[0]):
            best = (val, {f: list(x) for f, x in v.items()})
    return best


def run_round2_domain_audit(activation: Any, ring_dim: int = 256) -> dict[str, Any]:
    """Round-2 attack (a): logits from in-box inputs escaping the certified Chebyshev domain."""
    box_bound = logit_interval_bound(INPUT_RADII)
    corner_logit, corner = adversarial_logit_corner()
    batch = make_synthetic_medical_batch(batch_size=16, seed=2026)
    for f, _ in MEDICAL_INPUT_FIELDS:
        for i, x in enumerate(corner[f]):
            getattr(batch, f)[i][0] = x
    ctx = CKKSContext(ring_dim=ring_dim, max_depth=5, seed=2026)
    dec = float(ctx.decrypt(infer_medical_encrypted(encrypt_medical_batch(ctx, batch), activation, mode="eml"))[0])
    try:
        encrypt_medical_batch(ctx, batch, activation=activation)
        admission_rejects = False
    except ValueError:
        admission_rejects = True
    # Largest uniform shrink s of the input box with a certified |logit| <= domain (logit is cubic).
    s = (activation.domain / box_bound) ** (1.0 / 3.0) * (1 - 1e-9)
    shrunk = logit_interval_bound({f: r * s for f, r in INPUT_RADII.items()})
    honest = certify_batch_logit_domain(make_synthetic_medical_batch(16, 2026), activation)
    return {
        "input_box_radii": INPUT_RADII,
        "arb_logit_bound_over_box": box_bound,
        "adversarial_in_box_logit": corner_logit,
        "p7_at_adversarial_logit": activation.eval_float_ps(corner_logit),
        "exact_sigmoid_at_adversarial_logit": 1.0 / (1.0 + math.exp(-corner_logit)),
        "ckks_decrypted_at_adversarial_logit": dec,
        "client_admission_check_rejects": admission_rejects,
        "certified_box_shrink_factor": s,
        "arb_logit_bound_shrunk_box": shrunk,
        "shrunk_box_certified": shrunk <= activation.domain,
        "benchmark_batch_in_domain": honest["ok"],
        "benchmark_batch_max_abs_logit": honest["max_abs_logit_upper"],
    }


def run_round2_scale_audit(ring_dim: int = 256) -> dict[str, Any]:
    """Round-2 attack (a'): CKKS add with a non-integer scale ratio."""
    ctx = CKKSContext(ring_dim=ring_dim, max_depth=2, seed=2026)
    v = np.linspace(-1.0, 1.0, ctx.slots)
    a = ctx.encrypt(v)
    res: dict[str, Any] = {}
    for f in (0.3, 0.7):
        try:
            out = ctx.decrypt(a * f + a)[: ctx.slots]
            res[f"ct*{f}+ct"] = {"raised": False, "max_abs_err": float(np.max(np.abs(out - (1 + f) * v)))}
        except ValueError:
            res[f"ct*{f}+ct"] = {"raised": True, "max_abs_err": None}
        combo = ctx.decrypt(ctx.linear_combo_plain([(f, a), (1.0, a)]))[: ctx.slots]
        res[f"linear_combo({f},1)_max_abs_err"] = float(np.max(np.abs(combo - (1 + f) * v)))
    return res


C_WRAP = r'''
#include "eml_fhe_kernels.h"
double w_sig(double x){return eml_cheb7_sigmoid_ps(x);}
double w_sig_chk(double x, int *st){return eml_cheb7_sigmoid_checked(x, st);}
double w_inf(const double*a,const double*b,const double*c,const double*d,const double*e,const double*f,const double*g){return eml_medical_risk_infer(a,b,c,d,e,f,g);}
'''
C_BUILDS = {
    "strict_O2_pedantic": ["-O2"],
    "O3_native_fp_contract_fast": ["-O3", "-march=native", "-ffp-contract=fast"],
}


def run_round2_c99_differential(header_path: Path, activation: Any, cases: int = 600) -> dict[str, Any]:
    """Round-2 attack (c): bit-level C vs Python on random, negative, subnormal and huge inputs."""
    import ctypes
    import struct

    bits = lambda x: struct.pack("<d", x)  # noqa: E731
    rng = np.random.default_rng(7)
    edge = [0.0, -0.0, 5e-324, -5e-324, 2.2250738585072014e-308, -1.0, 1.0, -0.35, 0.35, 1e154, -1e154, 1e300, -1e300]
    sig_x = [float(x) for x in rng.uniform(-4, 4, cases)] + [float(x) for x in rng.uniform(-1e3, 1e3, cases // 4)] + edge + [math.inf, -math.inf, math.nan]
    inf_cases = [[[float(x) for x in rng.uniform(-0.35, 0.35, n)] for _, n in MEDICAL_INPUT_FIELDS] for _ in range(cases // 2)]
    inf_cases += [[[float(x) for x in rng.choice(edge, n) * rng.choice([-1, 1], n)] for _, n in MEDICAL_INPUT_FIELDS] for _ in range(cases // 4)]
    from fhe_zk_accelerator import cmat2_21mult, cl30_21mult, sym3_matmul_18mult, mat333_23mult, _fuse_stage_outputs, _reduce_logit

    def py_inf(v: list[list[float]]) -> float:
        y = mat333_23mult(_fuse_stage_outputs(cmat2_21mult(v[0], v[1]), cl30_21mult(v[2], v[3]), sym3_matmul_18mult(v[4], v[5])), v[6])
        return activation.eval_float_ps(_reduce_logit(y))

    out: dict[str, Any] = {}
    D = ctypes.c_double
    with tempfile.TemporaryDirectory() as tmpdir:
        src = Path(tmpdir) / "wrap.c"
        src.write_text(C_WRAP, encoding="utf-8")
        for name, flags in C_BUILDS.items():
            so = Path(tmpdir) / f"{name}.so"
            subprocess.run(["gcc", *flags, "-std=c99", "-Wall", "-Wextra", "-Werror", "-Wpedantic", "-shared", "-fPIC",
                            f"-I{header_path.parent}", str(src), "-o", str(so), "-lm"], check=True, capture_output=True)
            lib = ctypes.CDLL(str(so))
            lib.w_sig.restype, lib.w_sig.argtypes = D, [D]
            lib.w_sig_chk.restype, lib.w_sig_chk.argtypes = D, [D, ctypes.POINTER(ctypes.c_int)]
            lib.w_inf.restype = D
            mism, maxrel, n = 0, 0.0, 0
            with np.errstate(all="ignore"):
                pairs = [(lib.w_sig(x), activation.eval_float_ps(x)) for x in sig_x]
                pairs += [(lib.w_inf(*[(D * len(a))(*a) for a in v]), py_inf(v)) for v in inf_cases]
            for c, p in pairs:
                n += 1
                if bits(c) != bits(p) and not (math.isnan(c) and math.isnan(p)):
                    mism += 1
                    maxrel = max(maxrel, abs(c - p) / max(abs(p), 1e-300))
            st = ctypes.c_int(-1)
            chk_neg = lib.w_sig_chk(-10.0, ctypes.byref(st))
            st_neg = st.value
            chk_nan = lib.w_sig_chk(math.nan, ctypes.byref(st))
            out[name] = {
                "cases": n,
                "bit_mismatches": mism,
                "max_rel_diff": maxrel,
                "unchecked_p7_at_minus10": lib.w_sig(-10.0),
                "checked_p7_at_minus10": chk_neg,
                "checked_status_minus10": st_neg,
                "checked_status_nan": st.value,
                "checked_nan_passthrough": math.isnan(chk_nan),
            }
        fast = subprocess.run(["gcc", "-O2", "-ffast-math", "-std=c99", "-Wall", "-Wextra", "-Werror", "-Wpedantic",
                               "-fsyntax-only", f"-I{header_path.parent}", str(src)], capture_output=True, text=True)
        out["fast_math_rejected_at_compile_time"] = fast.returncode != 0
    return out


def build_hardware_profile(fhe_report: dict[str, Any]) -> dict[str, Any]:
    """Hardware profile with per-number provenance (Round-2 audit rewrite).

    Every number is MEASURED (from fhe_zk_report.json), DERIVED (closed-form from measured
    numbers + a stated assumption), or an UNCITED_ESTIMATE kept from Round 1 and labelled as such.
    TRUST_BOUNDARY.md has no grade for silicon projections, so none of them carries one.
    """
    n256 = fhe_report["ckks_benchmarks"]["N256"]
    r1cs = fhe_report["bn254_r1cs"]
    horner, pow2, eml = n256["naive"], n256["naive_pow2_competent_baseline"], n256["eml_accelerated"]
    depth = {"naive_horner": horner["required_depth"], "naive_pow2": pow2["required_depth"], "eml": eml["required_depth"]}
    keyswitches = {"naive_horner": horner["ops"]["ct_mul"], "naive_pow2": pow2["ops"]["ct_mul"], "eml": eml["ops"]["ct_mul"]}

    # HE Standard (homomorphicencryption.org, 2018), 128-bit classical, ternary secret:
    # max log2(PQ) per ring dimension. Key-switching makes P*Q the modulus that must fit.
    he_std_max_log_pq = {1024: 27, 2048: 54, 4096: 109, 8192: 218, 16384: 438, 32768: 881}

    def min_ring_dim(log_pq: float) -> int | None:
        return next((n for n, lim in he_std_max_log_pq.items() if log_pq <= lim), None)

    leveled = {
        name: {
            "log2_Q_bits": rep["log2_Q_bits"],
            "log2_PQ_keyswitch_bits": rep["log2_PQ_keyswitch_bits"],
            "min_ring_dim_128bit_he_standard": min_ring_dim(rep["log2_PQ_keyswitch_bits"]),
        }
        for name, rep in (("naive_horner", horner), ("naive_pow2", pow2), ("eml", eml))
    }

    # Bootstrapped production CKKS: limbs = 1 base + application depth + bootstrapping depth.
    # The bootstrapping depth is an ASSUMPTION (typical CoeffToSlot+EvalMod+SlotToCoeff budgets
    # are 10-15 levels); it does not shrink with application depth.
    boot_depth_assumed = 14
    n_prod, limb_bytes, dnum = 65536, 8, 4
    limbs = {k: 1 + d + boot_depth_assumed for k, d in depth.items()}

    def evk_mb(l: int) -> float:
        return 2 * dnum * (l + -(-l // dnum)) * n_prod * limb_bytes / 2**20

    prod = {
        k: {
            "rns_limbs": l,
            "ciphertext_mb": round(2 * n_prod * l * limb_bytes / 2**20, 2),
            "relin_key_mb": round(evk_mb(l), 1),
            "raw_bootstrap_keyset_mb_relin_plus_32_rot": round(evk_mb(l) * 33, 0),
            "relin_key_bytes_streamed_mb_per_inference": round(evk_mb(l) * keyswitches[k], 0),
        }
        for k, l in limbs.items()
    }

    def pct(a: float, b: float) -> float:
        return round(100.0 * (a - b) / a, 2)

    return {
        "product": "eml-fhe-zk-accelerator",
        "version": __version__,
        "epistemic_note": (
            "Round-2 audit (eml-claude-1) rewrite. MEASURED = live toy Ring-LWE CKKS / BN254 R1CS runs "
            "(fhe_zk_report.json, N=256/512). DERIVED = closed-form from MEASURED numbers plus the "
            "assumption named next to it. UNCITED_ESTIMATE = Round-1 device-physics figures with no "
            "source in this repo. No number here is a silicon measurement."
        ),
        "measured_algorithmic_leverage": {
            "grade": "MEASURED",
            "ct_mul_keyswitches": keyswitches,
            "ct_mul_saving_pct_vs_horner": pct(keyswitches["naive_horner"], keyswitches["eml"]),
            "ct_mul_saving_pct_vs_competent_pow2": pct(keyswitches["naive_pow2"], keyswitches["eml"]),
            "multiplicative_depth": depth,
            "depth_saving_pct_vs_horner": pct(depth["naive_horner"], depth["eml"]),
            "depth_saving_pct_vs_competent_pow2": pct(depth["naive_pow2"], depth["eml"]),
            "log2_Q_saving_pct_vs_horner": n256["gains"]["log2_Q_saving_pct"],
            "r1cs_constraints": {
                "naive_horner": r1cs["naive_constraints"],
                "naive_pow2": r1cs["naive_pow2_constraints"],
                "eml": r1cs["eml_constraints"],
                "includes_public_output_binding_row": r1cs["public_output_bound"],
            },
            "r1cs_constraint_saving_pct": r1cs["r1cs_saving_pct"],
            "r1cs_saving_pct_vs_competent_pow2": r1cs["r1cs_saving_vs_pow2_pct"],
            "attribution": n256["gains_vs_competent_baseline"]["attribution"],
        },
        "leveled_ckks_security_sizing": {
            "grade": "DERIVED (measured log2 P*Q + HE Standard 128-bit table)",
            "he_standard_max_log2_pq": he_std_max_log_pq,
            "schedules": leveled,
            "finding": (
                "Security must be sized on P*Q (the hybrid key-switching modulus, P > 2^12 Q_L), not "
                "on Q alone as Round 1 reported. On the toy modulus chain all three schedules land "
                "in the same HE-Standard ring dimension class unless the depth difference crosses a "
                "table boundary; see min_ring_dim_128bit_he_standard."
            ),
        },
        "cryptographic_hardware_bottlenecks": {
            "production_bootstrapped_params": {
                "grade": "DERIVED",
                "assumptions": {
                    "ring_dim_N": n_prod,
                    "word_size_bits": 64,
                    "bootstrapping_depth_levels": boot_depth_assumed,
                    "dnum": dnum,
                    "rotation_keys_for_bootstrap": 32,
                },
                "per_schedule": prod,
                "rns_limb_saving_pct_vs_horner": pct(limbs["naive_horner"], limbs["eml"]),
                "rns_limb_saving_pct_vs_competent_pow2": pct(limbs["naive_pow2"], limbs["eml"]),
                "round1_claim_withdrawn": (
                    "Round 1 scaled 24 limbs by the 37.5% depth saving to 15 limbs (-38% SRAM and evk "
                    "bandwidth). Bootstrapping depth does not shrink with application depth, and the "
                    "depth saving is from the Horner baseline, so the derived saving is "
                    f"{pct(limbs['naive_horner'], limbs['eml'])}% vs Horner and "
                    f"{pct(limbs['naive_pow2'], limbs['eml'])}% vs a competent baseline. Round 1 also "
                    "divided the bootstrap keyset by an unexplained factor 8; the raw keyset is shown."
                ),
                "what_eml_actually_cuts": (
                    "Key-switch count (one relinearization per ct_mul): relin-key bytes streamed per "
                    "inference fall by the ct_mul ratio at a fixed keyset size."
                ),
            },
            "ntt_memory_bandwidth_wall": {
                "grade": "UNCITED_ESTIMATE",
                "hbm3e_bandwidth_gb_s": 3350.0,
                "key_switching_arithmetic_intensity_ops_per_byte": 0.25,
                "on_chip_ntt_arithmetic_intensity_ops_per_byte": 3.0,
                "bottleneck_diagnosis": (
                    "Streaming evaluation keys from HBM during key-switching keeps arithmetic intensity "
                    "low (Round-1 estimate ~0.25 OP/byte; not derived in this repo). EML lowers the "
                    "number of key-switches per inference (MEASURED ct_mul ratio), not the per-switch "
                    "intensity or the keyset size."
                ),
            },
            "zk_prover_sizing": {
                "grade": "MEASURED",
                "ntt_domain_naive": r1cs["ntt_domain_naive"],
                "ntt_domain_eml": r1cs["ntt_domain_eml"],
                "witness_wires_naive": r1cs["witness_wires_naive"],
                "witness_wires_eml": r1cs["witness_wires_eml"],
                "msm_size_saving_pct": r1cs["witness_wire_saving_pct"],
                "finding": (
                    "The NTT domain halves only because of power-of-two rounding at this size. MSM work "
                    "scales with witness wires (53 private inputs are fixed), so the saving is "
                    f"{r1cs['witness_wire_saving_pct']}%, not 'nearly 2x' as Round 1 claimed."
                ),
            },
        },
        "round1_chip_architecture_thesis": {
            "proposal_id": "Proposal D",
            "title": "Electro-Optic / Photonic + NTT Wide-Word Modular Arithmetic Hybrid",
            "grade": "UNCITED_ESTIMATE (architecture hypothesis; no device measurement)",
            "core_partitioning": {
                "digital_rns_ntt_tiles": (
                    "Exact 64-bit RNS Montgomery/Barrett modular multiplier arrays and 256-bit "
                    "BN254 MSM/NTT engines in CMOS with banked SRAM for key-switching."
                ),
                "electro_optic_photonic_fabric": (
                    "WDM silicon-photonic broadcast of bootstrapping/rotation keys across NTT tiles. "
                    "Round-2 note: the Round-1 idea of running EML U/V/W linear maps optically on CRT "
                    "residues is dropped; residues mod a 30-60 bit prime need exact integer "
                    "arithmetic that 8-12 ENOB analog links cannot provide."
                ),
            },
            "honest_tradeoff_analysis": {
                "where_eoe_conversion_hurts": [
                    "Exact 64-bit modular reduction (mod q_i) and 256-bit BN254 carries cannot be done in "
                    "analog photonics: DAC/ADC ENOB of ~8-12 bits at >20 GHz cannot hold an exact residue.",
                    "Per-butterfly E-O-E conversion inside an NTT stage would cost ~5-15 pJ/op of "
                    "TIA/ADC/DAC power against ~0.3 pJ/op for CMOS butterflies (UNCITED_ESTIMATE).",
                    "Proposal D therefore rejects photonic modular multipliers."
                ],
                "where_photonics_might_win": [
                    "Optical key broadcast (co-packaged optics, ~0.5-1.0 pJ/bit, UNCITED_ESTIMATE) "
                    "attacks evaluation-key bandwidth. This is independent of EML.",
                    "EML's measured contribution is fewer key-switches per inference "
                    f"({keyswitches['naive_pow2']} -> {keyswitches['eml']} vs a competent baseline) and "
                    f"fewer R1CS constraints ({r1cs['r1cs_saving_vs_pow2_pct']}% vs competent baseline). "
                    "It does not shrink the keyset, the limb count or the ring dimension.",
                ],
            },
        },
    }


def main() -> None:
    print(f"=== EML-FHE-ZK Accelerator v{__version__} Benchmark ===")

    # 1. Arb-certified Chebyshev sigmoid
    activation = certify_chebyshev_sigmoid_arb(domain=4.0, precision_bits=256, subintervals=512)
    print(
        f"[Arb-256b] Degree-7 Chebyshev Sigmoid on [-4, 4]: "
        f"sup_err <= {activation.arb_sup_error_ub:.6e} ({activation.subintervals_certified} intervals)"
    )

    # 2. Generate and verify standalone ANSI C99 header
    header_path = write_c99_header(HERE / "eml_fhe_kernels.h", activation)
    batch16 = make_synthetic_medical_batch(batch_size=16, seed=2026)
    arb_gt16 = infer_medical_plaintext_arb(batch16, activation, precision_bits=256)
    c99_check = verify_c99_header_with_gcc(header_path, activation, batch16, arb_gt16)
    print(
        f"[C99 gcc -Werror] {c99_check['header_file']} compiled cleanly; "
        f"err vs Arb-256b = {c99_check['abs_error_vs_arb_256b_poly']:.3e}"
    )

    # 3. Real Ring-LWE CKKS Encrypted Medical AI benchmarks (N=256 and N=512)
    ckks_256 = run_ckks_benchmark(ring_dim=256, batch_size=16, seed=2026)
    print(
        f"[CKKS N=256] Naive: {ckks_256['naive']['ops']['ct_mul']} ct_mul, depth {ckks_256['naive']['required_depth']}, "
        f"log2(Q)={ckks_256['naive']['log2_Q_bits']}, {ckks_256['naive']['inference_time_ms']} ms | "
        f"EML: {ckks_256['eml_accelerated']['ops']['ct_mul']} ct_mul, depth {ckks_256['eml_accelerated']['required_depth']}, "
        f"log2(Q)={ckks_256['eml_accelerated']['log2_Q_bits']}, {ckks_256['eml_accelerated']['inference_time_ms']} ms "
        f"(speedup {ckks_256['gains']['wall_clock_speedup_depth_matched']}x, "
        f"max err vs Arb poly = {ckks_256['eml_accelerated']['max_abs_err_vs_arb_poly']:.3e})"
    )

    ckks_512 = run_ckks_benchmark(ring_dim=512, batch_size=16, seed=2026)
    print(
        f"[CKKS N=512] Naive: {ckks_512['naive']['inference_time_ms']} ms | "
        f"EML: {ckks_512['eml_accelerated']['inference_time_ms']} ms "
        f"(speedup {ckks_512['gains']['wall_clock_speedup_depth_matched']}x, "
        f"max err vs Arb poly = {ckks_512['eml_accelerated']['max_abs_err_vs_arb_poly']:.3e})"
    )

    # 4. Exact BFV integer check
    bfv_check = run_bfv_exact_integer_check(seed=2026)
    print(f"[BFV Exact Int] {bfv_check['inputs'][0]} * {bfv_check['inputs'][1]} = {bfv_check['decrypted']} (exact={bfv_check['exact_match']})")

    # 5. Exact BN254 R1CS witness check
    r1cs_res = run_bn254_r1cs_benchmark(batch16, activation)
    print(
        f"[BN254 R1CS] Naive: {r1cs_res['naive_constraints']} -> EML: {r1cs_res['eml_constraints']} "
        f"(-{r1cs_res['r1cs_saving_pct']}%), witness_valid={r1cs_res['eml_witness_valid']}, "
        f"exact_fp_equal={r1cs_res['exact_fp_output_equality']}"
    )

    # 5b. Round-2 cross-model adversarial audit evidence
    round2 = {
        "auditor": "eml-claude-1 (claude)",
        "domain_escape": run_round2_domain_audit(activation),
        "ckks_scale_alignment": run_round2_scale_audit(),
        "c99_differential": run_round2_c99_differential(header_path, activation),
        "r1cs_output_forgery": r1cs_res["output_forgery_attack"],
    }
    de = round2["domain_escape"]
    print(
        f"[Round-2] in-box logit {de['adversarial_in_box_logit']:.3f} (Arb box bound {de['arb_logit_bound_over_box']:.3f}) "
        f"-> P7 {de['p7_at_adversarial_logit']:.2f}; admission rejects={de['client_admission_check_rejects']}; "
        f"R1CS forgery accepted with public output={round2['r1cs_output_forgery']['foreign_witness_accepted_with_public_output']}; "
        f"C strict mismatches={round2['c99_differential']['strict_O2_pedantic']['bit_mismatches']}"
    )

    # 6. Write fhe_zk_report.json
    report = {
        "product": "eml-fhe-zk-accelerator",
        "version": __version__,
        "trust_boundary_grades": {
            "bilinear_identities_cl30_sym3_mat333": "PROVED_LEAN4",
            "bilinear_identity_cmat2": "EXACT_BN254_R1CS_WITNESS_CHECK",
            "chebyshev_sigmoid_enclosure": "CERTIFIED_ARB_256B",
            "bn254_r1cs_witness_verifier": "EXACT_BN254_R1CS_WITNESS_CHECK",
            "ring_lwe_ckks_bfv_engine": "RING_LWE_CKKS_SIMULATION",
            "security_note": (
                "Toy ring dimensions N=256 and N=512 are used for fast self-contained local "
                "benchmarks and unit tests. Round-2 audit: this modulus chain has log2(P*Q) = "
                "456-636 bits (key-switching modulus), which needs N >= 32768 for 128-bit security "
                "under the HE Standard table, not N >= 8192 as Round 1 stated."
            ),
        },
        "kernels": {
            name: {
                "fast_muls": info["fast_muls"],
                "naive_muls": info["naive_muls"],
                "saving_pct": round(100.0 * (info["naive_muls"] - info["fast_muls"]) / info["naive_muls"], 2),
                "div": info["div"],
                "epistemic_grade": info["epistemic_grade"],
                "lean_theorem": info.get("lean_theorem"),
                "role": info["role"],
            }
            for name, info in PIPELINE_KERNELS.items()
        },
        "certified_activation": {
            "epistemic_grade": activation.epistemic_grade,
            "domain": [-activation.domain, activation.domain],
            "degree": 7,
            "cheb_coeffs": activation.cheb_coeffs,
            "arb_precision_bits": activation.arb_precision_bits,
            "subintervals_certified": activation.subintervals_certified,
            "arb_sup_error_ub": activation.arb_sup_error_ub,
            "paterson_stockmeyer_depth": 3,
            "paterson_stockmeyer_ct_mul": 5,
            "monomial_pow2_depth": 3,
            "monomial_pow2_ct_mul": 5,
            "naive_horner_depth": 6,
            "naive_horner_ct_mul": 6,
        },
        "ckks_benchmarks": {
            "N256": ckks_256,
            "N512": ckks_512,
        },
        "bfv_exact_check": bfv_check,
        "bn254_r1cs": r1cs_res,
        "c99_verification": c99_check,
        "round2_adversarial_audit": round2,
    }

    report_path = HERE / "fhe_zk_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {report_path}")

    # 7. Write hardware_profile.json
    hw_profile = build_hardware_profile(report)
    hw_path = HERE / "hardware_profile.json"
    hw_path.write_text(json.dumps(hw_profile, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {hw_path}")


if __name__ == "__main__":
    main()
