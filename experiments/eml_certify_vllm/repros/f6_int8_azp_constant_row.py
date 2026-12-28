"""B2: dynamic asymmetric INT8 turns a constant nonzero row into zeros.

csrc/quantization/w8a8/int8/scaled_quant.cu:243-252: scale = (max - min) / 255 = 0 and
azp = nearbyint(-128 - min / 0). Any zero point times scale 0 dequantizes to 0, not to the constant.
The symmetric kernel guards its zero case (:171).
"""
import ctypes

from _host import finish, kernels

lib = kernels(["int8"], """
void run(float c, int n, int* q, int* z, float* s) { alignas(64) float x[64]; alignas(16) int8_t o[64]; azp32 a;
  for (int i = 0; i < n; ++i) x[i] = c;
  dynamic_scaled_int8_azp_quant_kernel<float, float, azp32>(x, o, s, &a, n); *q = o[0]; *z = a.v; }
""")
q, z, s = ctypes.c_int(), ctypes.c_int(), ctypes.c_float()
lib.run(ctypes.c_float(3.5), 32, ctypes.byref(q), ctypes.byref(z), ctypes.byref(s))
back = (q.value - z.value) * s.value
finish(back == 0.0, f"row of 3.5: q = {q.value}, zero point = {z.value}, scale = {s.value}\n  dequantized: {back}\n  expected:    3.5")
