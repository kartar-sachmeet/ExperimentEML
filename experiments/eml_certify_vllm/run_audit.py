"""Run all four families and write docs/research/EML_CERTIFY_VLLM_AUDIT.json.

    .venv/bin/python experiments/eml_certify_vllm/run_audit.py

A finding's `reproduced` flag is computed from the measurements; its class and severity are judgements.
"""
import json
import platform
import time

import flint
import torch

import common
import continuum
import family_a as fa
import family_b as fb
import family_c as fc
import family_d as fd
import pass_baselines
import upstream as up

OUT = common.HERE.parents[1] / "docs" / "research" / "EML_CERTIFY_VLLM_AUDIT.json"


def activation_verdict(r):
    """Frozen slices b in {1, -1, 0.5}; b = 16376 is reported but does not decide the verdict."""
    n = lambda who, k: sum(row[who][k] for d in r["dtypes"].values() for s, row in d["slices"].items() if s != "b=16376")
    out = {f"{w}_{k}": n(w, k) for w in ("native", "cuda", "cuda_fma") for k in ("B1", "B2", "B3")}
    rows = [row for d in r["dtypes"].values() for s, row in d["slices"].items()]
    core = [row for d in r["dtypes"].values() for s, row in d["slices"].items() if s != "b=16376"]
    out["B5_outside_tolerance"] = sum(row["native_vs_cuda"]["outside_tol"] + row["native_vs_cuda_fma"]["outside_tol"] for row in core)
    out["large_gate_b16376_B3"] = {w: sum(row[w]["B3"] for row in rows) - n(w, "B3") for w in ("native", "cuda")}
    out["float64_gives_same_classification"] = all(row[w]["f64_reference_agrees"] for row in rows for w in ("native", "cuda", "cuda_fma"))
    out["verdict"] = "PASS" if not any(v for k, v in out.items() if k[-2:] in ("B1", "B2", "B3") and "large" not in k) and not out["B5_outside_tolerance"] else "FAIL"
    return out


def finding(fid, cls, severity, title, where, reproduced, evidence, reach, random20, f64, repro):
    return {"id": fid, "class": cls, "severity": severity, "title": title, "where": where, "reproduced": bool(reproduced),
            "evidence": evidence, "reach": reach, "baseline1_random_20seed": random20, "baseline2_float64": f64,
            "arb_unique": False, "maintainer_confirmed": False, "novelty": "not checked", "repro": f"experiments/eml_certify_vllm/repros/{repro}"}


def findings(a, b, c, d):
    ca, cb, cc, cd = {k["kernel"]: k["cites"] for k in a["kernels"]}, b["cites"], c["cites"], d["cites"]
    new, fast = (next(k for k in a["kernels"] if k["kernel"] == n)["dtypes"]["bf16"] for n in ("gelu_new", "gelu_fast"))
    i2f = b["input_to_float8"]["fp16"]
    over = c["fused_add_rms_norm"]["fp16"]["sum_exceeds_65504"]
    dyn = b["dynamic_tensor"]["bf16"]
    zero = {k: v for k, v in b["static_zero_scale"].items() if k != "random_20seed"}
    const = b["int8_dynamic_azp"]["constant_row=3.5"]
    sticky, yarn = d["sticky_cache"]["after_one_bf16_query"], d["yarn_fp16_overflow_probe"]
    catches = "catches it (tie with Arb)"
    return [
        finding("F1", "B1", "medium-low", "input_to_float8 returns NaN and scale 0 for small or zero fp16 tensors",
                [cb["input_to_float8"], cb["scaled_quantize"]], i2f["rows_with_nan"] > 0 and i2f["float64_reference_nan_rows"] == 0,
                {"fp16": i2f, "scaled_quantize": b["scaled_quantize"]},
                "GitHub code search and the partial checkout show input_to_float8 called only from tests/kernels; scaled_quantize's in-tree model caller passes compute_dtype=float32.",
                i2f["random_20seed"], catches, "f1_input_to_float8_fp16_nan.py"),
        finding("F2", "B1/B5", "low", "fused_add_rms_norm adds in fp16; the norm is NaN when x + residual exceeds 65504",
                [cc["fused_add_vec"], cc["fused_add_generic"], cc["native_fused_add"]],
                over["cuda_vec8"]["B1"] and over["cuda_generic"]["B1"] and not over["native"]["B1"], over,
                "fp16 models with overflowing residual streams. The residual output is inf on both backends, so later layers fail either way; only the last norm differs usefully.",
                c["fused_add_rms_norm"]["fp16"]["random_20seed_cuda_vs_native"], catches, "f2_fused_add_rms_norm_fp16_overflow.py"),
        finding("F3", "B3", "low", "gelu_new and gelu_fast exceed the bf16 test tolerance because intermediates are rounded to bf16",
                [ca["gelu_new"]["cuda"], ca["gelu_fast"]["cuda"], ca["gelu_new"]["native"], ca["gelu_fast"]["native"]],
                new["slices"]["unary"]["cuda"]["B3"] > 0 and fast["slices"]["unary"]["cuda"]["B3"] > 0,
                {"gelu_new": new["slices"]["unary"]["cuda"], "gelu_fast": fast["slices"]["unary"]["cuda"],
                 "control_gelu_tanh_kernel_bf16_B3": next(k for k in a["kernels"] if k["kernel"] == "gelu_and_mul_tanh")["dtypes"]["bf16"]["slices"]["b=1"]["cuda"]["B3"]},
                "Borderline. vLLM applies this tolerance to CUDA against forward_native, which has the same rounding and passes; the violation is against the exact value.",
                {"cuda_vs_float64": new["random_20seed"]["cuda_vs_f64"], "cuda_vs_native_as_upstream_tests": new["random_20seed"]["cuda_vs_native"]},
                catches, "f3_gelu_new_fast_bf16_rounding.py"),
        finding("F4", "B1", "very low", "dynamic per-tensor FP8 has no scale floor; amax below 1.32e-36 maps zeros to NaN (sm_100) or 448",
                [cb["dynamic_tensor_scale_flat"], cb["dynamic_tensor_scale"], cb["dynamic_tensor_quant"], cb["fp8_reciprocal_scale"]],
                dyn["arch1000"]["tensors_with_nan"] and dyn["arch800"]["zero_input_not_zero"], dyn,
                "Needs a whole tensor below 1.32e-36 in bf16 or fp32. Affects both absmax_reduction_flat and segmented_max_reduction_strided; per-token and native paths floor the scale.",
                dyn["random_20seed"], catches, "f4_dynamic_fp8_subnormal_scale_nan.py"),
        finding("F5", "B5", "very low", "static FP8 scalar path divides by a zero scale that the vector path guards",
                [cb["unguarded_inverse_scale"], cb["fp8_reciprocal_scale"], cb["cpu_backend_unguarded"]],
                {tuple(v["zero_quantizes_to"]) for v in zero.values()} == {(0.0, 0.0), (448.0, 448.0)}, zero,
                "Needs a stored scale of exactly 0 and a width or group not divisible by 16 on CUDA (where dequantizing 448 * 0 hides it). On CPU (csrc/cpu/fp8_quant.cpp:135-139), std::min(std::max(NaN, -448), 448) propagates NaN, which dequantizing does not hide.",
                b["static_zero_scale"]["random_20seed"], catches, "f5_static_fp8_zero_scale_unguarded.py"),
        finding("F6", "B2", "very low", "dynamic asymmetric INT8 maps a constant nonzero row to zeros", [cb["int8_azp"]],
                const["dequantized"] == 0.0, b["int8_dynamic_azp"],
                "Needs every element of a token's hidden state to be equal and nonzero.",
                {k: b["int8_dynamic_azp"]["random_20seed"][k] for k in ("seeds_flagging", "of", "detected")},
                "catches it through the round trip; float64 run through the same formula divides by zero too", "f6_int8_azp_constant_row.py"),
        finding("F7", "B3", "low", "one low-precision query permanently rounds an fp32 RoPE table", [cd["match_dtype"], cd["sticky_assignment"], cd["cuda_device_mismatch"]],
                sticky["outside_fp32_tol"] > 0 and sticky["fp32_query_max_err_fresh"] < 1e-5, d["sticky_cache"],
                "Needs one RoPE module to serve two dtypes through forward_native, forward_cpu or forward_xpu, or forward_cuda when cos_sin_cache starts on another device (base.py:256-257 contradicts :253-254).",
                {"single_dtype": d["sticky_cache"]["random_20seed_single_dtype"], "mixed_dtype_sequence": sticky["random_20seed_mixed_dtype_sequence"]},
                catches, "f7_rope_cache_sticky_downcast.py"),
        finding("F8", "B1/B5", "very low", "native fp16 RoPE with a YaRN factor above 1 overflows where the rotation is finite",
                [cd["native_rotate"], cd["cuda_rotate"], cd["yarn_cache"]],
                yarn["native"][0] == float("inf") and abs(yarn["exact"][0]) < 65504 and yarn["cuda"][0] < 65504, yarn,
                "Needs fp16 query or key values above about 57,500 and the native fallback.",
                yarn["random_20seed"], catches, "f8_yarn_fp16_native_overflow.py"),
    ]


def clean(o):
    """Strict JSON: non-finite floats become strings."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, float) and (o != o or o in (float("inf"), float("-inf"))):
        return str(o)
    return o


def main():
    start = time.time()
    libs = fa.libs()
    a = {"kernels": []}
    for kernel in fa.KERNELS:
        k = fa.audit_kernel(kernel, libs)
        k["summary"] = activation_verdict(k)
        a["kernels"].append(k)
        print(round(time.time() - start), k["kernel"], k["summary"], flush=True)
    a |= {"xielu_native_only": fa.audit_xielu(), "continuum": continuum.audit()}
    print(round(time.time() - start), "continuum done", flush=True)
    b = fb.audit(libs[0])
    b_fma = fb.audit(libs[1])
    c, d = fc.audit(libs), fd.audit(libs)
    f = findings(a, b, c, d)
    fma_same = [x["reproduced"] for x in findings(a, b_fma, c, d)] == [x["reproduced"] for x in f]
    report = {
        "upstream": {k: up.MANIFEST[k] for k in ("repo", "sha", "license")},
        "environment": {"torch": torch.__version__, "python": platform.python_version(), "python_flint": flint.__version__, "gpu": None},
        "limits": ["No GPU: CUDA kernels are the literal upstream text compiled for the CPU with g++ and glibc math.",
                   "forward_native ran on CPU PyTorch, not CUDA PyTorch.",
                   "fp32 inputs are sampled, bf16 and fp16 inputs are exhaustive for |x| <= 65504.",
                   "Findings are not confirmed by vLLM maintainers and were not checked against existing issues."],
        "totals": {"findings": len(f), "reproduced": sum(x["reproduced"] for x in f), "arb_unique_findings": sum(x["arb_unique"] for x in f),
                   "same_with_fma_build": fma_same, "undecided_ties_kept_half_even": len(common.UNDECIDED_TIES),
                   "activation_pass": sum(k["summary"]["verdict"] == "PASS" for k in a["kernels"]), "activation_total": len(a["kernels"])},
        "findings": f, "family_a_activations": a, "family_b_quantization": b, "family_c_norms": c, "family_d_rope": d,
        "pass_row_baselines_b_to_d": pass_baselines.audit(libs[0]),
        "seconds": round(time.time() - start, 1)}
    OUT.write_text(json.dumps(clean(report), indent=1, allow_nan=False) + "\n")
    print(json.dumps(report["totals"], indent=1), [(x["id"], x["reproduced"]) for x in f], report["seconds"])


if __name__ == "__main__":
    main()
