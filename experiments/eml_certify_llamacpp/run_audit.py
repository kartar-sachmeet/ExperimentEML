"""Run all four families and rewrite docs/research/EML_CERTIFY_LLAMACPP_AUDIT.json (about one minute).

Results that this script does not recompute (GitHub searches, the checkpoint scan) are recorded as constants and labelled so."""
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import flint
import numpy as np

import build
import continuum
import family_a
import family_b
import family_c
import family_d
from common import Lib, arb_ref, f64_ref

OUT = build.HERE.parents[1] / "docs" / "research" / "EML_CERTIFY_LLAMACPP_AUDIT.json"
QU, OPS, X86 = "ggml/src/ggml-quants.c", "ggml/src/ggml-cpu/ops.cpp", "ggml/src/ggml-cpu/arch/x86/quants.c"
SEARCHED = "gh search issues/prs on ggml-org/llama.cpp, 28 December 2026"

CHECKPOINT = {
    "recorded_not_recomputed": True, "tool": "experiments/eml_certify_llamacpp/scan_checkpoint.py",
    "Qwen3.5-9B shard 1 of 4": {"superblocks": 10305536, "max_abs_below_1.25e-4": 48, "matrix_rows": 3,
                                "row_ids": [107517, 178519, 233708],
                                "recoverable_superblocks": 32, "recoverable_row_ids": [107517, 233708],
                                "floor_superblocks_near_fp16_subnormal_min": 16, "floor_row_ids": [178519],
                                "tensor": "model.language_model.embed_tokens.weight",
                                "erased_by": {"q6_K": 48, "q4_K": 16, "q2_K": 16},
                                "row_107517_rel_rms": {"q6_K": 1.0, "q6_K_hand": 0.0237, "q5_K": 1.5697, "q4_K": 1.2301, "q2_K": 0.1063},
                                "row_233708_rel_rms": {"q6_K": 1.0, "q6_K_hand": 0.0179, "q5_K": 0.0185, "q4_K": 0.0631, "q2_K": 0.0718},
                                "max_abs_1.22e-4_to_1e-3": 164},
    "Qwen3.5-9B shards 2-4, Qwen2.5-0.5B, three other local checkpoints": 0}

META = [
    ("F1", "B2", "low", "CONFIRMED_PR_WORTHY_UNREPORTED",
     "Q6_K, Q5_K and Q4_K lose or corrupt whole super-blocks of small weights that the format can hold",
     [f"{QU}:1911-1914", f"{QU}:1904", f"{QU}:2018", f"{QU}:1513-1514", f"{QU}:1700-1701", f"{QU}:5603"],
     "Seen in one real checkpoint (Qwen3.5-9B shard 1, embed_tokens): 32 recoverable super-blocks in rows 107517 and 233708 (plus 16 in row 178519 near the fp16 subnormal floor 6.4e-8). Effect on model output not measured, expected to be small.",
     "appears unreported", "No matching issue or PR for Q6_K/Q5_K/Q4_K fp16 scale underflow, tiny weights, GROUP_MAX_EPS or make_qx_quants. Open PR #34255 tests tiny blocks for finiteness only.", "f1_q6_K_scale_underflow.py"),
    ("F2", "B1/B5", "medium", "CONFIRMED_ALREADY_TRACKED",
     "Q4_1 and Q5_1 mul_mat return inf or NaN when a block of 32 activations sums past 65520",
     [f"{X86}:452", f"{X86}:968", f"{X86}:1378", f"{QU}:330"],
     "Any Q4_1 or Q5_1 tensor on the CPU backend. PR #21652 reports NaN perplexity on a real model with ffn_down in Q4_1.",
     "already tracked", "Open PRs #21652 and #22571.", "f2_q8_1_sum_overflow.py"),
    ("F3", "B3", "low", "CONFIRMED_ALREADY_TRACKED",
     "CPU ggml_expm1 computes expf(x) - 1 and returns 0 for small nonzero x",
     ["ggml/src/ggml-cpu/unary-ops.cpp:76-78", "ggml/src/ggml-cpu/unary-ops.cpp:23-25"],
     "Absolute error stays near 1e-7 for small x. No affected model was looked for.",
     "already tracked", "Open PR #34819; earlier PR #23759 is closed.", "f3_expm1_cancellation.py"),
    ("F4", "not_a_bug", "not_a_bug", "DOWNGRADED_NOT_A_BUG",
     "ggml_norm of a constant row can return a nonzero constant (standard IEEE-754 fp32 sum/n rounding, not a ggml bug)",
     [f"{OPS}:4186-4188", f"{OPS}:4198-4202", "ggml/src/ggml-cpu/vec.h:1694-1700"],
     "Standard IEEE-754 fp32 rounding at the var=0 LayerNorm singularity (NumPy fp32 matches 0.0193 / 0.9999 and fails 4.5x more constants). Upstream closed the stricter CUDA NaN issue #30171 for lack of a real use case.",
     "not a bug (downgraded in R2)", "Downgraded in Round 2 adversarial audit: standard fp32 mean rounding at a discontinuous singularity. Related CUDA NaN issue #30171 was closed WONTFIX by maintainer JohannesGaessler for lack of a use case (though #30171 misstated that CPU always returns zeros).", "f4_layer_norm_constant_row.py"),
    ("F5", "B2/B5", "very low", "CONFIRMED_REAL_LOW_SEVERITY",
     "Q3_K (ref and imatrix) and Q6_K (ref) turn weights above about 1e18 into zeros that pass validation",
     [f"{QU}:675-677", f"{QU}:725-727", f"{QU}:1896-1905", f"{QU}:5603"],
     "Only a corrupt or diverged checkpoint has such weights. The harm is that NaN-swallowing defeats ggml_validate_row_data (unlike Q2_K, Q4_K, Q5_K, Q4_0, Q8_0 and Q6_K imatrix).",
     "appears unreported", "No matching issue or PR found.", "f5_huge_weights_become_zero.py"),
    ("F6", "B3", "low", "CONFIRMED_ALREADY_TRACKED",
     "CPU RoPE angles drift at long positions because the frequency is accumulated in fp32",
     [f"{OPS}:6398-6407", f"{OPS}:6562"],
     "Every CPU RoPE at long context. The plain fp32 formula also drifts, up to about 4 times less. Effect on model output not measured.",
     "already tracked", "Open issue #34497.", "f6_rope_angle_drift.py"),
]


def reference_verdicts(lib):
    """Does each reference flag each finding on its own adversarial input? Computed separately for float64 and Arb."""
    out = {}
    x = (family_b.unit_block() * 1e-4).astype(np.float32)
    y = lib.roundtrip("q6_K", x)
    out["F1"] = family_b.relrms(y, x) > 0.5, family_b.arb_relrms(y, x) > 0.5
    w, a = np.full(32, 0.25, np.float32), np.full(32, 2048, np.float32)
    w[0] = -0.25
    bad = not np.isfinite(lib.mul_mat("q4_1", w, a)[0, 0])
    exact = sum((flint.arb(float(p)) * flint.arb(float(q)) for p, q in zip(w, a)), flint.arb(0))
    out["F2"] = bad and bool(np.isfinite(w.astype(float) @ a.astype(float))), bad and exact.is_finite()
    x = np.float32([2.0 ** -26])
    y = float(lib.unary("expm1", x)[0])
    out["F3"] = tuple(abs(y - float(r("expm1", x.astype(np.float64))[0])) > 0.5 * float(x[0]) for r in (f64_ref, arb_ref))
    x = np.full((1, 768), 1000.1, np.float32)
    y = lib.norm(x, 1e-5, "norm")
    out["F4"] = tuple(bool(np.abs(y - family_c.ref_norm(x, 1e-5, True, k)).max() > 1e-3) for k in ("f64", "arb"))
    x = (family_b.unit_block() * 1e20).astype(np.float32)
    b = lib.quantize("q6_K", x)
    y = lib.dequantize("q6_K", b)
    out["F5"] = tuple(lib.valid("q6_K", b) and r(y, x) > 0.5 for r in (family_b.relrms, family_b.arb_relrms))
    y = family_d.ggml_cache(lib, [131071], 128, 1e4)
    out["F6"] = tuple(family_d.err(y, r([131071], 128, 1e4)) > 5e-3 for r in (family_d.f64_cache, family_d.arb_cache))
    return {k: (bool(p), bool(q)) for k, (p, q) in out.items()}


def run_repro(name):
    p = subprocess.run([sys.executable, "-W", "ignore", str(build.HERE / "repros" / name)], capture_output=True, text=True)
    return p.returncode == 0 and "REPRODUCED" in p.stdout.splitlines()[-1].split(":")[0].split()


def main():
    t0 = time.time()
    for v in build.VARIANTS:
        build.build(v)
    libs = {"native": Lib(), "scalar": Lib("scalar")}
    a, b, c, d = (f.run(libs) for f in (family_a, family_b, family_c, family_d))
    ev = {"F1": {**b.pop("F1"), "imatrix_path": b["imatrix_q6_K"], "checkpoint_scan": CHECKPOINT}, "F2": b.pop("F2"), "F3": a.pop("F3"),
          "F4": c.pop("F4"), "F5": b.pop("F5"), "F6": d.pop("F6")}
    rnd = {**b["random"], **{k: ev[k].pop("random") for k in ("F3", "F4", "F6")}}
    # F3 is judged by the NMSE limit of upstream's own test-backend-ops; the allclose count is kept beside it.
    rnd["F3"]["seeds_flagging"] = rnd["F3"]["seeds_flagging_nmse_1e-7"]
    refs, findings = reference_verdicts(libs["native"]), []
    for fid, cls, sev, r2_cls, title, where, reach, nov, detail, repro in META:
        findings.append({"id": fid, "class": cls, "severity": sev, "r2_classification": r2_cls, "title": title, "where": where, "reproduced": run_repro(repro), "evidence": ev[fid],
                         "reach": reach, "random_caught": rnd[fid]["seeds_flagging"], "baseline1_random_20seed": rnd[fid], "float64_catches": refs[fid][0],
                         "arb_catches": refs[fid][1], "arb_unique": refs[fid][1] and not refs[fid][0], "maintainer_confirmed": False,
                         "novelty": {"status": nov, "detail": detail, "how": SEARCHED}, "repro": f"experiments/eml_certify_llamacpp/repros/{repro}"})
    unary = [r[dt] for r in a["unary"].values() for dt in r]
    out = {
        "upstream": {"repo": "https://github.com/ggml-org/llama.cpp", "sha": build.SHA, "license": "MIT", "library": "ggml + ggml-cpu, unmodified"},
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "python_flint": flint.__version__, "gpu": None,
                        "compiler": subprocess.run(["g++", "--version"], capture_output=True, text=True).stdout.splitlines()[0], "libc": " ".join(platform.libc_ver()),
                        "builds": {"native": "Release, -march=native (AVX2, FMA, F16C)", "scalar": "Release, baseline x86-64", "debug": "Debug, asserts on"}},
        "limits": ["x86 CPU backend only: no CUDA, Metal, Vulkan, ARM or AVX-512 code was run.",
                   "fp16 and bf16 inputs are exhaustive; fp32 unary inputs are the 120,056 values of those two grids.",
                   "Quantizers were probed with chosen blocks, not exhaustively. No whole model was run.",
                   "No finding is confirmed by llama.cpp maintainers. 'Appears unreported' means our searches found nothing.",
                   "ggml has no dequantizer for q8_1, so the harness supplies one; it is used only for the vec_dot comparison."],
        "totals": {"findings": len(findings),
                   "confirmed_defects": sum(f["r2_classification"] != "DOWNGRADED_NOT_A_BUG" for f in findings),
                   "confirmed_pr_worthy_unreported": sum(f["r2_classification"] == "CONFIRMED_PR_WORTHY_UNREPORTED" for f in findings),
                   "confirmed_already_tracked": sum(f["r2_classification"] == "CONFIRMED_ALREADY_TRACKED" for f in findings),
                   "confirmed_real_low_severity": sum(f["r2_classification"] == "CONFIRMED_REAL_LOW_SEVERITY" for f in findings),
                   "downgraded_not_a_bug": sum(f["r2_classification"] == "DOWNGRADED_NOT_A_BUG" for f in findings),
                   "reproduced": sum(f["reproduced"] for f in findings),
                   "appear_unreported": sum(f["novelty"]["status"] == "appears unreported" for f in findings),
                   "already_tracked": sum(f["novelty"]["status"] == "already tracked" for f in findings),
                   "float64_catches": sum(f["float64_catches"] for f in findings), "arb_catches": sum(f["arb_catches"] for f in findings),
                   "confirmed_float64_catches": sum(f["float64_catches"] for f in findings if f["r2_classification"] != "DOWNGRADED_NOT_A_BUG"),
                   "confirmed_arb_catches": sum(f["arb_catches"] for f in findings if f["r2_classification"] != "DOWNGRADED_NOT_A_BUG"),
                   "arb_unique_findings": sum(f["arb_unique"] for f in findings),
                   "f64_vs_arb_last_bit_differences_unary": sum(r["f64_vs_arb_rounding_differences"] for r in unary)},
        "findings": findings, "family_a_unary_glu_conversions": a, "family_b_quantization": b, "family_c_norm_softmax": c, "family_d_rope": d,
        "arb_continuum": continuum.expf_polynomial_bound(), "seconds": round(time.time() - t0, 1)}
    clean = lambda o: {str(k): clean(v) for k, v in o.items()} if isinstance(o, dict) else [clean(v) for v in o] if isinstance(o, (list, tuple)) else \
        o if isinstance(o, (str, bool, int, type(None))) else (float(o) if np.isfinite(o) else str(float(o)))
    OUT.write_text(json.dumps(clean(out), indent=1, allow_nan=False) + "\n")
    print(json.dumps(out["totals"]), out["seconds"], "s")


if __name__ == "__main__":
    main()
