// Host stand-ins for the CUDA names used by the extracted vLLM kernels.
// One "thread" per block: threadIdx.x == 0, blockDim.x == 1, so reductions are sequential.
// Everything between "BEGIN UPSTREAM" and "END UPSTREAM" in the generated file is literal vLLM text.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>
#include <type_traits>
#include <utility>
#include <torch/headeronly/util/BFloat16.h>
#include <torch/headeronly/util/Float8_e4m3fn.h>
#include <torch/headeronly/util/Float8_e4m3fnuz.h>
#include <torch/headeronly/util/Half.h>

#define __device__
#define __host__
#define __global__ inline
#define __shared__ static thread_local
#define __forceinline__ inline
#define __align__(n) __attribute__((aligned(n)))
#define __launch_bounds__(n)
#define C10_DEVICE_SHIM
using std::min;

struct int3_ { int64_t x = 0, y = 0, z = 0; };
inline thread_local int3_ blockIdx, threadIdx;
inline thread_local int3_ blockDim{1, 1, 1}, gridDim{1, 1, 1};

struct float2 { float x, y; };
struct float4 { float x, y, z, w; };
struct int4 { int x, y, z, w; };
inline float2 make_float2(float x, float y) { return {x, y}; }

inline void __syncthreads() {}
template <typename T> inline T __ldg(const T* p) { return *p; }
template <typename T> inline T __shfl_xor_sync(uint32_t, T v, int, int = 32) { return v; }
inline float rsqrtf(float x) { return (float)(1.0 / std::sqrt((double)x)); }
inline uint32_t __float_as_uint(float f) { uint32_t u; std::memcpy(&u, &f, 4); return u; }
inline float __uint_as_float(uint32_t u) { float f; std::memcpy(&f, &u, 4); return f; }
inline int __float_as_int(float f) { return (int)__float_as_uint(f); }
inline float __int_as_float(int i) { return __uint_as_float((uint32_t)i); }
inline int atomicMax(int* p, int v) { int o = *p; *p = std::max(o, v); return o; }
inline unsigned atomicMin(unsigned* p, unsigned v) { unsigned o = *p; *p = std::min(o, v); return o; }

struct CubAddOp {};
struct CubMaxOp {};
namespace cub {
template <typename T, int N> struct BlockReduce {
  struct TempStorage {};
  explicit BlockReduce(TempStorage&) {}
  template <typename Op> T Reduce(T v, Op, int) { return v; }
};
}  // namespace cub

// CUDA half / bf16 scalars and pairs: one IEEE operation in fp32, then round to nearest even.
template <typename C10> struct low_ {
  C10 v;
  low_& operator+=(const low_& o) { v = C10((float)v + (float)o.v); return *this; }
  low_& operator*=(const low_& o) { v = C10((float)v * (float)o.v); return *this; }
};
template <typename C10> struct low2_ {
  low_<C10> x, y;
  low2_& operator+=(const low2_& o) { x += o.x; y += o.y; return *this; }
  low2_& operator*=(const low2_& o) { x *= o.x; y *= o.y; return *this; }
};
using __half = low_<c10::Half>;
using half = __half;
using __half2 = low2_<c10::Half>;
using half2 = __half2;
using __nv_bfloat16 = low_<c10::BFloat16>;
using __nv_bfloat162 = low2_<c10::BFloat16>;
inline float __half2float(__half a) { return (float)a.v; }
inline float2 __half22float2(__half2 a) { return {(float)a.x.v, (float)a.y.v}; }
inline __half __float2half_rn(float a) { return {c10::Half(a)}; }
inline __half2 __float22half2_rn(float2 a) { return {{c10::Half(a.x)}, {c10::Half(a.y)}}; }
inline float __bfloat162float(__nv_bfloat16 a) { return (float)a.v; }
inline float2 __bfloat1622float2(__nv_bfloat162 a) { return {(float)a.x.v, (float)a.y.v}; }
inline __nv_bfloat16 __float2bfloat16(float a) { return {c10::BFloat16(a)}; }
inline __nv_bfloat162 __float22bfloat162_rn(float2 a) { return {{c10::BFloat16(a.x)}, {c10::BFloat16(a.y)}}; }
template <typename T> inline low2_<T> __hmul2(low2_<T> a, low2_<T> b) { a *= b; return a; }

// cvt.rn.satfinite.e4m3.f32: nearest-even, finite overflow saturates to 448, NaN stays NaN.
typedef uint8_t __nv_fp8_storage_t;
typedef uint16_t __nv_fp8x2_storage_t;
enum __nv_saturation_t { __NV_SATFINITE };
enum __nv_fp8_interpretation_t { __NV_E4M3 };
inline uint8_t __nv_cvt_float_to_fp8(float x, __nv_saturation_t, __nv_fp8_interpretation_t) {
  const uint8_t sign = std::signbit(x) ? 0x80 : 0;
  if (std::isnan(x)) return sign | 0x7f;
  const double a = std::min(std::fabs((double)x), 448.0);
  if (a < 0x1p-6) return sign | (uint8_t)std::nearbyint(a * 0x1p9);  // carries into 0x08
  int e;
  const double m = std::frexp(a, &e);                               // a = m 2^e, m in [.5, 1)
  int q = (int)std::nearbyint(m * 16.0);                            // 8..16
  if (q == 16) { q = 8; ++e; }
  const int code = ((e - 1 + 7) << 3) | (q - 8);
  return sign | (uint8_t)std::min(code, 0x7e);
}
inline uint16_t __nv_cvt_float2_to_fp8x2(float2 v, __nv_saturation_t s, __nv_fp8_interpretation_t t) {
  return (uint16_t)(__nv_cvt_float_to_fp8(v.x, s, t) | (__nv_cvt_float_to_fp8(v.y, s, t) << 8));
}
