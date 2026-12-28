"""B5: with scale 0, the static FP8 kernel returns 0 on its vector path and 448 on its scalar path.

csrc/quantization/w8a8/fp8/common.cu:111 uses 1.0f / scale, while :104 uses fp8_reciprocal_scale, whose
comment (common.cuh:43-45) says a zero scale must quantize to zero. The scalar path is taken when
hidden_size or group_n is not a multiple of 16. Dequantizing multiplies by 0, so the value is lost only
if the byte is used without its scale.
"""
import ctypes

from _host import finish, kernels

lib = kernels(["fp8"], """
int run(int n) { alignas(64) bf16 b[64]; alignas(16) uint8_t q[64]; float s = 0; for (int i = 0; i < n; ++i) b[i] = 0.0f;
  sm80::scaled_fp8_quant_kernel_strided_group_shape<bf16, e4m3, true, true>((e4m3*)q, b, &s, n, n, n, 1, n, 0, 0); return q[0]; }
""")
v, s = lib.run(32), lib.run(24)
finish((v, s) == (0, 0x7e), f"all-zero row, scale 0\n  hidden_size 32 (vector path): byte 0x{v:02x} = 0\n  hidden_size 24 (scalar path): byte 0x{s:02x} = 448")
