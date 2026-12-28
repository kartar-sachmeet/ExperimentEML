"""B1/B5: fused_add_rms_norm adds x + residual in fp16, so a sum above 65504 makes the norm NaN.

CUDA:   csrc/layernorm_kernels.cu:138 (`temp += residual_v[id]`) and :194 (`z += residual[...]`)
Native: vllm/ir/ops/layernorm.py:54 (`x = x + x_residual.to(torch.float32)`), finite on the same input
"""
import ctypes

from _host import finish, kernels

N = 64
lib = kernels(["norm"], """
void vllm_norm(const float* x, const float* r, float* out, int n) {
  alignas(64) fp16 xh[64], rh[64], w[64];
  for (int i = 0; i < n; ++i) { xh[i] = x[i]; rh[i] = r[i]; w[i] = 1.0f; }
  fused_add_rms_norm_kernel<fp16, 8, true>(xh, n, rh, w, 1e-5f, 1, n, n);
  for (int i = 0; i < n; ++i) out[i] = xh[i]; }
""")
x, r = [1.0] * N, [0.5] * N
x[5] = r[5] = 40000.0
out = (ctypes.c_float * N)()
F = ctypes.c_float * N
lib.vllm_norm(F(*x), F(*r), out, N)
total = [a + b for a, b in zip(x, r)]
rms = (sum(t * t for t in total) / N + 1e-5) ** 0.5
finish(out[5] != out[5], f"x[5] = residual[5] = 40000 (fp16 finite)\n  CUDA kernel: {out[5]}\n  exact:       {total[5] / rms}")
