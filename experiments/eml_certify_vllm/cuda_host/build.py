"""Assemble the literal vLLM CUDA kernels into a host shared library with g++.

This is upstream source text on a CPU, not a GPU run: glibc expf/tanhf/erf replace libdevice, and
reductions are sequential. Two builds bracket nvcc's default multiply-add contraction (-fmad=true):
fma=False (none) and fma=True (g++ contracts wherever it can).
"""
import ctypes
import hashlib
import importlib.metadata
import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import upstream as up  # noqa: E402

ACT = "csrc/activation_kernels.cu"
VEC = "csrc/cuda_vec_utils.cuh"
NORM = "csrc/layernorm_kernels.cu"
ROPE = "csrc/pos_encoding_kernels.cu"
TYPES = "csrc/type_convert.cuh"
FP8 = "csrc/quantization/w8a8/fp8/common.cu"
FP8H = "csrc/quantization/w8a8/fp8/common.cuh"
GROUP = "csrc/quantization/w8a8/fp8/per_token_group_quant.cu"
INT8 = "csrc/quantization/w8a8/int8/scaled_quant.cu"

_T = "template <typename T>\n__device__ __forceinline__ T "
_P = "template <typename packed_t>\n__device__ __forceinline__ "


def _headers(rel):
    """A whole header, minus its #include and #pragma once lines."""
    keep = [("" if l.lstrip().startswith(("#include", "#pragma once")) else l)
            for l in up.text(rel).splitlines()]
    return f'#line 1 "{rel}"\n' + "\n".join(keep) + "\n"


def sections():
    """Upstream text by topic. `base` is needed by every other section."""
    b, ln = up.c_block, up.c_lines
    vec_types = "\n".join([
        "namespace vllm {",
        b(VEC, _P + "float2 cast_to_float2("), b(VEC, _P + "packed_t cast_to_packed("),
        b(VEC, _P + "packed_t packed_mul("), "}"])
    act = "\n".join(
        ["namespace vllm {",
         b(ACT, "template <typename scalar_t, scalar_t (*ACT_FN)(const scalar_t&, const float),\n"
                "          bool act_first, bool HAS_CLAMP>"),
         b(ACT, "template <typename packed_t,\n          packed_t (*PACKED_ACT_FN)(const packed_t&, const float),\n"
                "          bool act_first, bool HAS_CLAMP>")]
        + [b(ACT, _T + n) for n in ("silu_kernel(", "gelu_kernel(", "gelu_tanh_kernel(", "fatrelu_kernel(",
                                    "swigluoai_and_mul(", "gelu_new_kernel(", "gelu_fast_kernel(",
                                    "gelu_quick_kernel(", "relu_squared_kernel(")]
        + [b(ACT, _P + "packed_t packed_silu_kernel("), b(ACT, _P + "packed_t packed_gelu_kernel("),
           b(ACT, "__device__ __forceinline__ packed_t\npacked_gelu_tanh_kernel(")
           .replace("\n", "\ntemplate <typename packed_t>\n", 1),
           b(ACT, "__device__ __forceinline__ float situ_tanh("),
           b(ACT, "__device__ __forceinline__ float situ_activation("), "}"])
    norm = "\n".join([
        "namespace vllm {",
        b(NORM, "template <typename scalar_t, int VEC_SIZE, int NUM_DIMS, bool HasWeight>"),
        b(NORM, "template <typename scalar_t, int width, bool HasWeight>\n__global__ std::enable_if_t<(width > 0)"),
        b(NORM, "template <typename scalar_t, int width, bool HasWeight>\n__global__ std::enable_if_t<(width == 0)"),
        "}"])
    rope = "namespace vllm {\n" + b(
        ROPE, "template <typename scalar_t, typename cache_t, bool IS_NEOX>\n"
              "inline __device__ void apply_token_rotary_embedding(") + "}\n"
    # nvidia/quant_utils.cuh: vec_conversion<Float8_e4m3fn, float> is the saturating cvt.
    fp8 = "\n".join([
        "namespace vllm { namespace fp8 {",
        "template <typename Tout, typename Tin> inline Tout vec_conversion(const Tin& a) {"
        " return Tout(__nv_cvt_float_to_fp8(a, __NV_SATFINITE, __NV_E4M3), Tout::from_bits()); }",
        "}}", "namespace vllm {",
        b(FP8H, "__device__ __forceinline__ float atomicMaxFloat("),
        b(FP8H, "__device__ __forceinline__ float fp8_reciprocal_scale("),
        b(FP8H, "template <bool is_scale_inverted, typename fp8_type>\n__device__"),
        # The arch >= 1000 branch and the clamp branch are both kept, as two functions.
        "#define VLLM_FP8_CVT_X2 1\nnamespace sm100 {",
        b(FP8H, "template <bool is_scale_inverted, typename fp8_type, int N>"),
        "}\n#undef VLLM_FP8_CVT_X2\n#define VLLM_FP8_CVT_X2 0\nnamespace sm80 {",
        b(FP8H, "template <bool is_scale_inverted, typename fp8_type, int N>"), "}\n}"])
    kernels = "\n".join([
        ln(FP8, "constexpr int kFp8QuantVecSize = 16;", "constexpr int kFp8QuantBlockSize = 256;"),
        ln(FP8, "template <typename T>\nusing fp8_quant_vec_t", "using fp8_quant_vec_t"),
        b(FP8, "__device__ __forceinline__ float warp_reduce_max("),
        b(FP8, "__device__ __forceinline__ float block_reduce_max("),
        b(FP8, "template <typename scalar_t, typename fp8_type, bool is_scale_inverted>\nstruct", semicolon=True),
        b(FP8, "template <typename scalar_t, typename fp8_type, bool STRIDE_I_ZERO,"),
        b(FP8, "template <typename scalar_t, typename fp8_type>\n__global__ void __launch_bounds__(kFp8QuantBlockSize)\n"
               "    absmax_reduction_flat("),
        b(FP8, "template <typename scalar_t, typename fp8_type>\n__global__ void __launch_bounds__(kFp8QuantBlockSize)\n"
               "    segmented_max_reduction_strided("),
        b(FP8, "template <typename scalar_t, typename fp8_type>\n__global__ void scaled_fp8_quant_kernel_strided_dynamic("),
        b(FP8, "template <typename scalar_t, typename fp8_type>\n__global__ void dynamic_per_token_scaled_fp8_quant_kernel_strided("),
    ])
    for arch in ("sm80", "sm100"):
        fp8 += f"\nnamespace vllm {{ namespace {arch} {{\n{kernels}\n}}}}\n"
    group = "\n".join([
        b(GROUP, "__device__ __forceinline__ float GroupReduceMax("),
        b(GROUP, "template <typename T, bool SCALE_UE8M0>\n__device__"),
        b(GROUP, "template <typename T, typename DST_DTYPE>\n__device__ __forceinline__ void QuantizeGroup("),
        "inline float ue8m0_register(float y_s) {",
        ln(GROUP, "y_s = fmaxf(fabsf(y_s), 1e-10f);", "y_s = __uint_as_float((exp_bits + (mant_bits"),
        "return y_s; }", "inline uint8_t ue8m0_packed(float y_s) {",
        ln(GROUP, "  y_s = fmaxf(y_s, 1e-10f);", "static_cast<uint8_t>(exp_bits + (mant_bits"),
        "return exp_byte; }"])
    int8 = "\n".join([
        # cvt.rni.sat.{s8,s32}.f32 and cvt.sat.s8.s32 are inline PTX upstream; NaN converts to 0.
        "inline int8_t float_to_int8_rn(float x) { return std::isnan(x) ? 0 :"
        " (int8_t)std::min(127.f, std::max(-128.f, std::nearbyintf(x))); }",
        "inline int32_t float_to_int32_rn(float x) { if (std::isnan(x)) return 0; x = std::nearbyintf(x);"
        " return x >= 2147483648.f ? INT32_MAX : x <= -2147483648.f ? INT32_MIN : (int32_t)x; }",
        "inline int8_t int32_to_int8(int32_t x) { return (int8_t)std::min(127, std::max(-128, x)); }",
        # azp_t(zp) is a C cast; nvcc emits a saturating cvt, x86 does not.
        "struct azp32 { int32_t v; azp32() = default; explicit azp32(float x) : v(float_to_int32_rn(x)) {}"
        " operator int32_t() const { return v; } };",
        "inline int32_t operator+(int32_t a, azp32 b) { return (int32_t)((uint32_t)a + (uint32_t)b.v); }",
        "namespace vllm {",
        b(INT8, "template <typename scalar_t, typename scale_t>\n__global__ void dynamic_scaled_int8_quant_kernel("),
        b(INT8, "struct MinMax {", semicolon=True),
        b(INT8, "__host__ __device__ inline MinMax operator+("), b(INT8, "__host__ __device__ inline MinMax operator&("),
        b(INT8, "template <typename scalar_t, typename scale_t, typename azp_t>\n__global__ void dynamic_scaled_int8_azp_quant_kernel("),
        "}"])
    base = "\n".join([
        "#define CUDA_VERSION 12080\n#define __CUDA_ARCH__ 800", _headers(TYPES),
        ln("csrc/core/cuda_compat.h", "#define WARP_SIZE 32", "#define WARP_SIZE 32"),
        "#define VLLM_LDG(arg) __ldg(arg)\n#define VLLM_SHFL_XOR_SYNC(var, m) __shfl_xor_sync(uint32_t(-1), var, m)",
        "#define C10_DEVICE\n" + _headers("csrc/quantization/utils.cuh"),
        _headers("csrc/quantization/vectorization.cuh"), _headers("csrc/quantization/vectorization_utils.cuh")])
    return {"base": base, "act": vec_types + act, "norm": norm, "rope": rope, "fp8": fp8, "group": group, "int8": int8}


GLUE = r"""
using bf16 = c10::BFloat16; using fp16 = c10::Half; using fp32 = float; using e4m3 = c10::Float8_e4m3fn;
using namespace vllm;
#define LOOP for (int64_t i = 0; i < n; ++i)
template <typename T, T (*F)(const T&, const float), bool FIRST, bool CLAMP>
void gated(const T* a, const T* b, T* o, int64_t n, float lim, float alpha, float beta) {
  LOOP o[i] = FIRST ? compute<T, F, true, CLAMP>(a[i], b[i], lim, alpha, beta)
                    : compute<T, F, false, CLAMP>(b[i], a[i], lim, alpha, beta); }
template <typename T> struct pk; template <> struct pk<bf16> { using t = __nv_bfloat162; };
template <> struct pk<fp16> { using t = __half2; };
template <typename T, typename pk<T>::t (*F)(const typename pk<T>::t&, const float), bool FIRST, bool CLAMP>
void gated2(const T* a, const T* b, T* o, int64_t n, float lim, float alpha, float beta) {
  using P = typename pk<T>::t;
  for (int64_t i = 0; i + 1 < n; i += 2) {
    P x{{a[i]}, {a[i + 1]}}, y{{b[i]}, {b[i + 1]}};
    P r = FIRST ? packed_compute<P, F, true, CLAMP>(x, y, lim, alpha, beta)
                : packed_compute<P, F, false, CLAMP>(y, x, lim, alpha, beta);
    o[i] = r.x.v; o[i + 1] = r.y.v; } }
extern "C" {
#define ACTS(T) \
void silu_and_mul_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated<T, silu_kernel<T>, true, false>(a, b, o, n, l, al, be); } \
void mul_and_silu_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated<T, silu_kernel<T>, false, false>(a, b, o, n, l, al, be); } \
void silu_and_mul_with_clamp_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated<T, silu_kernel<T>, true, true>(a, b, o, n, l, al, be); } \
void gelu_and_mul_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated<T, gelu_kernel<T>, true, false>(a, b, o, n, l, al, be); } \
void gelu_tanh_and_mul_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated<T, gelu_tanh_kernel<T>, true, false>(a, b, o, n, l, al, be); } \
void fatrelu_and_mul_##T(const T* a, const T* b, T* o, int64_t n, float th, float, float) { LOOP o[i] = fatrelu_kernel<T>(a[i], th) * b[i]; } \
void swigluoai_and_mul_##T(const T* a, const T* b, T* o, int64_t n, float lim, float al, float) { LOOP o[i] = swigluoai_and_mul<T>(a[i], b[i], al, lim); } \
void situ_and_mul_##T(const T* a, const T* b, T* o, int64_t n, float beta, float lb, float) { const bool c = lb > 0.0f; \
  LOOP o[i] = (T)situ_activation((float)a[i], (float)b[i], beta, lb, c, 1.0f / beta, c ? 1.0f / lb : 0.0f); } \
void gelu_new_##T(const T* a, const T*, T* o, int64_t n, float, float, float) { LOOP o[i] = gelu_new_kernel<T>(a[i]); } \
void gelu_fast_##T(const T* a, const T*, T* o, int64_t n, float, float, float) { LOOP o[i] = gelu_fast_kernel<T>(a[i]); } \
void gelu_quick_##T(const T* a, const T*, T* o, int64_t n, float, float, float) { LOOP o[i] = gelu_quick_kernel<T>(a[i]); } \
void relu_squared_##T(const T* a, const T*, T* o, int64_t n, float, float, float) { LOOP o[i] = relu_squared_kernel<T>(a[i]); } \
void rms_norm_##T(const T* x, const T* w, T* o, int rows, int d, float eps) { \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; \
    if (w) rms_norm_kernel<T, 8, 2, true>(o, x, d, 0, 0, 0, 0, w, 0, eps, rows, d); \
    else rms_norm_kernel<T, 8, 2, false>(o, x, d, 0, 0, 0, 0, w, 0, eps, rows, d); } blockIdx.x = 0; } \
void fused_add_rms_norm_generic_##T(T* x, T* res, const T* w, int rows, int d, float eps) { \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; fused_add_rms_norm_kernel<T, 0, true>(x, d, res, w, eps, rows, d, d); } blockIdx.x = 0; } \
void fused_add_rms_norm_vec8_##T(T* x, T* res, const T* w, int rows, int d, float eps) { \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; fused_add_rms_norm_kernel<T, 8, true>(x, d, res, w, eps, rows, d, d); } blockIdx.x = 0; } \
void fp8_static_##T(uint8_t* o, const T* x, const float* s, int rows, int d, int gn, int arch, int per_col) { \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; e4m3* q = reinterpret_cast<e4m3*>(o); \
    if (arch >= 1000) { if (per_col) sm100::scaled_fp8_quant_kernel_strided_group_shape<T, e4m3, true, false>(q, x, s, d, d, d, rows, gn, 0, 1); \
                        else sm100::scaled_fp8_quant_kernel_strided_group_shape<T, e4m3, true, true>(q, x, s, d, d, d, rows, gn, 0, 0); } \
    else { if (per_col) sm80::scaled_fp8_quant_kernel_strided_group_shape<T, e4m3, true, false>(q, x, s, d, d, d, rows, gn, 0, 1); \
           else sm80::scaled_fp8_quant_kernel_strided_group_shape<T, e4m3, true, true>(q, x, s, d, d, d, rows, gn, 0, 0); } } blockIdx.x = 0; } \
void fp8_dynamic_tensor_##T(uint8_t* o, const T* x, float* s, int rows, int d, int arch) { *s = 0.0f; \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; sm80::segmented_max_reduction_strided<T, e4m3>(s, x, d, d, rows); } \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; e4m3* q = reinterpret_cast<e4m3*>(o); \
    if (arch >= 1000) sm100::scaled_fp8_quant_kernel_strided_dynamic<T, e4m3>(q, x, s, d, d, d); \
    else sm80::scaled_fp8_quant_kernel_strided_dynamic<T, e4m3>(q, x, s, d, d, d); } blockIdx.x = 0; } \
void fp8_dynamic_tensor_flat_##T(uint8_t* o, const T* x, float* s, int rows, int d, int arch) { *s = 0.0f; \
  blockIdx.x = 0; sm80::absmax_reduction_flat<T, e4m3>(s, x, (int64_t)rows * d / 16); \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; e4m3* q = reinterpret_cast<e4m3*>(o); \
    if (arch >= 1000) sm100::scaled_fp8_quant_kernel_strided_dynamic<T, e4m3>(q, x, s, d, d, d); \
    else sm80::scaled_fp8_quant_kernel_strided_dynamic<T, e4m3>(q, x, s, d, d, d); } blockIdx.x = 0; } \
void fp8_dynamic_token_##T(uint8_t* o, const T* x, float* s, int rows, int d, int arch) { \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; e4m3* q = reinterpret_cast<e4m3*>(o); \
    if (arch >= 1000) sm100::dynamic_per_token_scaled_fp8_quant_kernel_strided<T, e4m3>(q, s, x, nullptr, d, d, d); \
    else sm80::dynamic_per_token_scaled_fp8_quant_kernel_strided<T, e4m3>(q, s, x, nullptr, d, d, d); } blockIdx.x = 0; } \
void fp8_group_##T(uint8_t* o, const T* x, float* s, int groups, int gs, float eps, int ue8m0) { \
  std::vector<T> smem(gs + 16); T* sm = reinterpret_cast<T*>((reinterpret_cast<uintptr_t>(smem.data()) + 15) & ~uintptr_t(15)); \
  for (int g = 0; g < groups; ++g) { \
    s[g] = ue8m0 ? ComputeGroupScale<T, true>(x + g * gs, sm, gs, 0, 1, eps, 448.0f) : ComputeGroupScale<T, false>(x + g * gs, sm, gs, 0, 1, eps, 448.0f); \
    struct Q { uint8_t b; Q() = default; explicit Q(float f) : b(__nv_cvt_float_to_fp8(f, __NV_SATFINITE, __NV_E4M3)) {} }; \
    QuantizeGroup<T, Q>(sm, reinterpret_cast<Q*>(o) + g * gs, gs, 0, 1, s[g], -448.0f, 448.0f); } } \
void int8_dynamic_##T(int8_t* o, const T* x, float* s, int rows, int d) { \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; dynamic_scaled_int8_quant_kernel<T, float>(x, o, s, d); } blockIdx.x = 0; } \
void int8_dynamic_azp_##T(int8_t* o, const T* x, float* s, int32_t* z, int rows, int d) { \
  for (int r = 0; r < rows; ++r) { blockIdx.x = r; dynamic_scaled_int8_azp_quant_kernel<T, float, azp32>(x, o, s, reinterpret_cast<azp32*>(z), d); } blockIdx.x = 0; }
ACTS(bf16) ACTS(fp16) ACTS(fp32)
#define PACKED(T) \
void packed_silu_and_mul_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated2<T, packed_silu_kernel<pk<T>::t>, true, false>(a, b, o, n, l, al, be); } \
void packed_mul_and_silu_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated2<T, packed_silu_kernel<pk<T>::t>, false, false>(a, b, o, n, l, al, be); } \
void packed_silu_and_mul_with_clamp_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated2<T, packed_silu_kernel<pk<T>::t>, true, true>(a, b, o, n, l, al, be); } \
void packed_gelu_and_mul_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated2<T, packed_gelu_kernel<pk<T>::t>, true, false>(a, b, o, n, l, al, be); } \
void packed_gelu_tanh_and_mul_##T(const T* a, const T* b, T* o, int64_t n, float l, float al, float be) { gated2<T, packed_gelu_tanh_kernel<pk<T>::t>, true, false>(a, b, o, n, l, al, be); }
PACKED(bf16) PACKED(fp16)
#define ROT(T, C) void rope_##T##_##C(T* x, const C* c, const C* s, int rows, int d, int neox) { \
  for (int r = 0; r < rows; ++r) for (int k = 0; k < d / 2; ++k) { T* p = x + (int64_t)r * d; const C* cc = c + (int64_t)r * (d / 2); const C* ss = s + (int64_t)r * (d / 2); \
    if (neox) apply_token_rotary_embedding<T, C, true>(p, cc, ss, k, d / 2, false); else apply_token_rotary_embedding<T, C, false>(p, cc, ss, k, d / 2, false); } }
ROT(bf16, bf16) ROT(bf16, fp32) ROT(fp16, fp16) ROT(fp16, fp32) ROT(fp32, fp32) ROT(fp32, bf16)
void ue8m0_all(const float* absmax, float* smem, float* reg, uint8_t* packed, int64_t n) {
  LOOP { float y = absmax[i] / 448.0f; smem[i] = exp2f(ceilf(log2f(fmaxf(fabsf(y), 1e-10f)))); reg[i] = ue8m0_register(y); packed[i] = ue8m0_packed(y); } }
void cvt_fp8(const float* x, uint8_t* o, int64_t n) { LOOP o[i] = __nv_cvt_float_to_fp8(x[i], __NV_SATFINITE, __NV_E4M3); }
}
"""


def source(names=("base", "act", "norm", "rope", "fp8", "group", "int8"), glue=GLUE):
    sec = sections()
    return ('#include "shim.h"\n#include <vector>\n// ==== BEGIN UPSTREAM (literal vLLM text) ====\n'
            + "\n".join(sec[n] for n in names) + '\n// ==== END UPSTREAM ====\n#line 1 "glue"\n' + glue)


def compile_library(src, *flags):
    """g++ `src` into a shared library cached by content. Does not import torch, only finds its headers."""
    flags = ["-std=c++17", "-shared", "-fPIC", "-w", *flags]
    tag = hashlib.sha256((src + (HERE / "shim.h").read_text() + " ".join(flags) + importlib.metadata.version("torch"))
                         .encode()).hexdigest()[:16]
    out = Path(tempfile.gettempdir()) / f"eml_vllm_host_{tag}.so"
    if not out.exists():
        inc = Path(importlib.util.find_spec("torch").origin).parent / "include"
        with tempfile.TemporaryDirectory() as tmp:
            cpp, so = Path(tmp) / "host.cpp", Path(tmp) / "host.so"
            cpp.write_text(src)
            subprocess.run(["g++", *flags, f"-I{HERE}", f"-I{inc}", str(cpp), "-o", str(so)], check=True)
            partial = out.with_suffix(f".{os.getpid()}")
            partial.write_bytes(so.read_bytes())
            partial.replace(out)
    return ctypes.CDLL(str(out))


def load(fma=False):
    contract = ["-mfma", "-ffp-contract=fast"] if fma else ["-ffp-contract=off"]
    return compile_library(source(), "-O2", "-frounding-math", "-fno-strict-aliasing", "-mf16c", *contract)


if __name__ == "__main__":
    load(False), load(True)
    print("ok")
