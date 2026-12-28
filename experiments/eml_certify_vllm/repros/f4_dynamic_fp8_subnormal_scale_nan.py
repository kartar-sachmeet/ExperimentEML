"""B1: dynamic per-tensor FP8 has no scale floor; amax below 1.32e-36 makes 1/scale infinite.

csrc/quantization/w8a8/fp8/common.cu:199 (scale = max / 448, no floor), :214-215 (reciprocal),
csrc/quantization/w8a8/fp8/common.cuh:46-47 (guards only scale == 0). Zero inputs then give 0 * inf:
NaN with the saturating cvt (sm_100 and later), 448 with the clamp (earlier).
The per-token kernel floors the scale (common.cu:249-250) and is not affected.
"""
import ctypes

from _host import finish, kernels

lib = kernels(["fp8"], """
float run(const float* x, uint8_t* o, int n, int arch) { alignas(64) bf16 b[16]; alignas(16) uint8_t q[16]; float s = 0;
  for (int i = 0; i < n; ++i) b[i] = x[i];
  sm80::segmented_max_reduction_strided<bf16, e4m3>(&s, b, n, n, 1);
  if (arch >= 1000) sm100::scaled_fp8_quant_kernel_strided_dynamic<bf16, e4m3>((e4m3*)q, b, &s, n, n, n);
  else sm80::scaled_fp8_quant_kernel_strided_dynamic<bf16, e4m3>((e4m3*)q, b, &s, n, n, n);
  std::memcpy(o, q, 16); return s; }
""")
lib.run.restype = ctypes.c_float
x = (ctypes.c_float * 16)(0.0, 1e-36, *[0.0] * 14)
text, first = [], {}
for arch in (800, 1000):
    q = (ctypes.c_uint8 * 16)()
    s = lib.run(x, q, 16, arch)
    first[arch] = q[0]
    text.append(f"sm_{arch // 10}: input 0.0 -> byte 0x{q[0]:02x} ({'NaN' if q[0] & 0x7f == 0x7f else 448 if q[0] == 0x7e else q[0]}), scale {s:.3g}")
finish(first[800] == 0x7e and first[1000] & 0x7f == 0x7f, "bf16 tensor [0, 1e-36, 0, ...]\n" + "\n".join(text))
