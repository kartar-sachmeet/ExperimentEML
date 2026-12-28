"""Tests for the vLLM numerical audit (experiments/eml_certify_vllm). No GPU, no network, no /tmp checkout."""
import json
import math
import random
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("flint")

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "experiments" / "eml_certify_vllm"
REPORT = REPO / "docs" / "research" / "EML_CERTIFY_VLLM_AUDIT.json"
# The audit's modules have generic names ("common", "native"), so import them by a scoped path entry.
_before = set(sys.modules)
sys.path[:0] = [str(ROOT)]
try:
    import common
    import family_a
    import family_b
    import family_c
    import family_d
    import native
    import upstream
finally:
    for _p in (str(ROOT), str(ROOT / "cuda_host"), str(common.PRODUCT)):
        while _p in sys.path:
            sys.path.remove(_p)
    for _m in ("common", "native", "upstream", "build", "family_a", "family_b", "family_c", "family_d"):
        if _m not in _before:
            sys.modules.pop(_m, None)

REPROS = sorted((ROOT / "repros").glob("f*.py"))


@pytest.fixture(scope="module")
def libs():
    return family_a.libs()


@pytest.fixture(scope="module")
def report():
    return json.loads(REPORT.read_text())


def test_vendored_sources_are_the_pinned_blobs():
    assert upstream.SHA == "f07d2493da770a787c8caae8b927cd43bc2d03b6"
    for rel, blob in upstream.MANIFEST["blobs"].items():
        assert upstream.blob_hash(rel) == blob, rel


@pytest.mark.parametrize("dt", ["bf16", "fp16", "fp32"])
@pytest.mark.parametrize("scale", [None, 0.5, 16376.0])
def test_fast_oracle_equals_product_oracle(dt, scale):
    expr = "x*sigmoid(x)"
    xs = random.Random(1).sample(common.all_patterns(dt).double().tolist(), 150)
    fast, _ = common.arb_table(expr, xs, dt, scale)
    e = common.ka.parse_contract_expr(expr)
    for x, got in zip(xs, fast.tolist()):
        kind, val, _ = common.ka.arb_eval_single_rounded(
            e, Fraction(x), common.SPECS[dt], scale_factor=None if scale is None else Fraction(scale))
        assert got == (float(val) if kind == "FINITE" else math.copysign(math.inf, val)), x


def test_vectorised_classifier_equals_frozen_classifier():
    vals = [0.0, 1e-4, -1e-4, 0.5, 0.52, -0.5, 1.0, 30.0, -30.0, 10.0, math.inf, -math.inf, math.nan]
    code = {None: 0, "B1": 1, "B2": 2, "B3": 3}
    for x in (0.1, 19.0, 21.0):
        for o in vals:
            for r in vals:
                want, _ = common.ka._check_single_point(
                    x, common.ka._tensor_elem_to_state(o), common.ka._tensor_elem_to_state(r),
                    common.SPECS["bf16"], 1.6e-2, 1e-3, False, 20.0)
                t = lambda v: torch.tensor([v], dtype=torch.float64)
                assert int(common.classify(t(x), t(o), t(r), 1e-3, 1.6e-2)) == code[want], (x, o, r)


def test_cvt_model_and_ue8m0_paths(libs):
    cvt = family_b.check_cvt(libs[0])
    assert all(v == 0 for k, v in cvt.items() if not k.startswith("n_"))
    ue = family_b.check_ue8m0(libs[0])
    assert all(ue[dt][k] == 0 for dt in ("bf16", "fp16") for k in ("smem_vs_register", "register_vs_packed", "triton_reciprocal_vs_register"))


@pytest.mark.parametrize("name", ["silu_and_mul", "gelu_and_mul_tanh", "relu_squared", "swigluoai_and_mul"])
def test_passing_kernels_have_no_defect_in_bf16(libs, name):
    k = next(k for k in family_a.KERNELS if k.name == name)
    rows = family_a.audit_kernel(k, libs, ("bf16",))["dtypes"]["bf16"]["slices"]
    for label, row in rows.items():
        if label != "b=16376":
            assert not any(row[w][b] for w in ("native", "cuda", "cuda_fma") for b in ("B1", "B2", "B3")), label
            assert row["native_vs_cuda"]["outside_tol"] == 0


def test_f1_fp16_only(libs):
    assert family_b.check_input_to_float8("fp16")["rows_with_nan"] == 7937
    assert family_b.check_input_to_float8("bf16")["rows_with_nan"] == 0


def test_f2_only_the_fp16_sum_overflows(libs):
    r = family_c.check_fused(libs)
    assert r["fp16"]["sum_exceeds_65504"]["cuda_vec8"]["B1"] == 1
    assert r["fp16"]["sum_exceeds_65504"]["native"]["B1"] == 0
    for dt, label in (("fp16", "ordinary"), ("fp16", "cancellation"), ("bf16", "sum_exceeds_65504")):
        assert r[dt][label]["cuda_vec8"]["B1"] == r[dt][label]["cuda_vec8"]["outside_tol"] == 0


def test_rms_norm_does_not_overflow_in_fp16(libs):
    r = family_c.check_rms(libs)["fp16"]
    assert r["native"]["B1"] == r["cuda"]["B1"] == r["native"]["outside_tol"] == r["cuda"]["outside_tol"] == 0
    assert r["hypothetical_storage_dtype_variance"]["outside_tol"] > 0  # the cases do exercise the overflow


def test_rope_parity_and_f8(libs):
    r = family_d.check_rotation(libs)
    assert r["bf16_neox_equals_permuted_gptj"] and r["fp16_neox_equals_permuted_gptj"]
    assert all(v["native_vs_cuda_outside_tol"] == 0 for v in r.values() if isinstance(v, dict))
    y = family_d.check_yarn_fp16_overflow(libs[0])
    assert math.isinf(y["native"][0]) and abs(y["cuda"][0] - y["exact"][0]) < 32


@pytest.mark.parametrize("script", REPROS, ids=lambda p: p.stem)
def test_repro(script):
    p = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=300)
    assert p.returncode == 0 and "\nREPRODUCED" in p.stdout, p.stdout + p.stderr


def test_report_matches_repros_and_citations(report):
    assert report["upstream"]["sha"] == upstream.SHA
    assert len(report["findings"]) == len(REPROS) == 8
    for f in report["findings"]:
        assert f["reproduced"] and not f["arb_unique"] and not f["maintainer_confirmed"]
        assert (REPO / f["repro"]).exists()
        for where in f["where"]:
            path, lines = where.rsplit(":", 1)
            assert int(lines.split("-")[-1]) <= len(upstream.text(path).splitlines())
    md = (REPO / "docs" / "research" / "EML_CERTIFY_VLLM_AUDIT.md").read_text()
    assert upstream.SHA in md and all(f["id"] in md for f in report["findings"])


def test_r2_f1_exact_vs_cpu_reciprocal_threshold():
    """F1 overflows even under exact fp16 div for amax <= 0.0068359375; 0.00683975 overflows via CPU rdiv."""
    f = native.fp8_utils["input_to_float8"]
    x_exact_ovf = torch.tensor([0.0, 0.0068359375], dtype=torch.float16)
    assert math.isinf(float(torch.tensor(448.0, dtype=torch.float16) / x_exact_ovf[1]))
    q, s = f(x_exact_ovf, torch.float8_e4m3fn)
    assert bool(q[0].isnan()) and float(s) == 0.0
    x_safe = torch.tensor([0.0, 0.00684356689453125], dtype=torch.float16)
    q_ok, s_ok = f(x_safe, torch.float8_e4m3fn)
    assert not bool(q_ok.isnan().any()) and float(s_ok) > 0.0


def test_r2_f3_cuda_matches_native_hf_parity(libs):
    """F3 is intended HF-parity native-dtype rounding: 0 CUDA-vs-native violations in bf16."""
    for name in ("gelu_new", "gelu_fast"):
        k = next(k for k in family_a.KERNELS if k.name == name)
        row = family_a.audit_kernel(k, libs, ("bf16",))["dtypes"]["bf16"]["slices"]["unary"]
        assert row["native_vs_cuda"]["outside_tol"] == 0
        assert row["native"]["B3"] == row["cuda"]["B3"] > 0


def test_r2_f4_flat_absmax_reduction_also_reproduces(libs):
    """F4 affects both absmax_reduction_flat (common.cu:172) and segmented_max_reduction_strided (:199)."""
    import ctypes
    x = family_b.aligned(1, 16, torch.bfloat16)
    x[0, 1] = 1e-36
    out80, s80 = family_b.aligned(1, 16, torch.uint8), torch.zeros(1)
    out100, s100 = family_b.aligned(1, 16, torch.uint8), torch.zeros(1)
    libs[0].fp8_dynamic_tensor_flat_bf16(family_b.ptr(out80), family_b.ptr(x), family_b.ptr(s80), 1, 16, 800)
    libs[0].fp8_dynamic_tensor_flat_bf16(family_b.ptr(out100), family_b.ptr(x), family_b.ptr(s100), 1, 16, 1000)
    assert float(s80) == float(s100) > 0.0
    assert int(out80[0, 0]) == 0x7E  # 448 on sm_80
    assert (int(out100[0, 0]) & 0x7F) == 0x7F  # NaN on sm_100


def test_r2_f5_cpu_backend_propagates_nan_on_zero_scale():
    """On CPU (csrc/cpu/fp8_quant.cpp:17-21,135-139), std::min(std::max(NaN,-448),448) produces NaN."""
    import ctypes
    sys.path.insert(0, str(ROOT / "cuda_host"))
    try:
        import build
        src = """
        #include <algorithm>
        #include <cstdint>
        #include <torch/headeronly/util/Float8_e4m3fn.h>
        extern "C" uint8_t cpu_to_fp8_zero_scale() {
          float inv_s = 1.0f / 0.0f;
          float x = 0.0f * inv_s;
          float c = std::min(std::max(x, -448.0f), 448.0f);
          return static_cast<c10::Float8_e4m3fn>(c).x;
        }
        """
        lib = build.compile_library(src, "-O2")
        lib.cpu_to_fp8_zero_scale.restype = ctypes.c_uint8
        byte = int(lib.cpu_to_fp8_zero_scale())
        assert (byte & 0x7F) == 0x7F  # NaN, not 448; NaN * 0 stays NaN on dequant
    finally:
        if str(ROOT / "cuda_host") in sys.path:
            sys.path.remove(str(ROOT / "cuda_host"))
        sys.modules.pop("build", None)


def test_r2_f7_and_f8_exact_upstream_citations(report):
    """F7 cites forward_cuda device-mismatch call (base.py:256-257); F8 cites _compute_cos_sin_cache (:76-85)."""
    by_id = {f["id"]: f for f in report["findings"]}
    assert "vllm/model_executor/layers/rotary_embedding/base.py:256-257" in by_id["F7"]["where"]
    assert "vllm/model_executor/layers/rotary_embedding/yarn_scaling_rope.py:76-85" in by_id["F8"]["where"]
    assert "csrc/quantization/w8a8/fp8/common.cu:172" in by_id["F4"]["where"]


def test_r2_arb_resolves_float64_subnormal_tie():
    """256-bit Arb resolves genuine 1-ULP double-rounding ties where float64 gets the wrong bit."""
    x = [2.0**-133]  # smallest positive bf16 subnormal
    arb_ref, _ = common.arb_table("x*sigmoid(x)", x, "bf16")
    f64_ref = common.f64_table("x*sigmoid(x)", x, "bf16")
    # Exact silu(2^-133) = 2^-134 + 2^-268 - ... > 2^-134 (strictly above midpoint) -> rounds UP to 2^-133.
    # In float64, exp(-2^-133) == 1.0, so f64 hits exact tie 2^-134 and rounds to even (0.0).
    assert float(arb_ref[0]) == 2.0**-133
    assert float(f64_ref[0]) == 0.0
