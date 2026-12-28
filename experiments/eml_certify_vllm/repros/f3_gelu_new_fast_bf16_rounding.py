"""B3: gelu_new and gelu_fast round every intermediate to bf16 and miss vLLM's own bf16 tolerance.

CUDA:   csrc/activation_kernels.cu:1372-1376 and :1379-1384 (intermediates in T)
Native: vllm/model_executor/layers/activation.py:568-571 and :601-603 (same, in x.dtype)
Control: gelu_tanh_kernel (:204-215) computes the same function in fp32 and is within tolerance.
Tolerance: tests/kernels/allclose_default.py, bf16 atol 1e-3 rtol 1.6e-2.
"""
import ctypes
import math

from _host import finish, kernels

lib = kernels(["act"], """
void run(const float* x, float* a, float* b, float* c, int n) { for (int i = 0; i < n; ++i) { bf16 v = x[i];
  a[i] = gelu_new_kernel<bf16>(v); b[i] = gelu_fast_kernel<bf16>(v); c[i] = gelu_tanh_kernel<bf16>(v, 1.0f); } }
void to_bf16(const float* x, float* o, int n) { for (int i = 0; i < n; ++i) o[i] = (float)(bf16)x[i]; }
""")
xs = [-(1 + m / 128) * 2.0**e for e in range(-3, 4) for m in range(128)]  # bf16 values in (-16, -1/8]
F = ctypes.c_float * len(xs)
new, fast, tanh = F(), F(), F()
lib.run(F(*xs), new, fast, tanh, len(xs))
exact = [0.5 * x * (1 + math.tanh(math.sqrt(2 / math.pi) * (x + 0.044715 * x**3))) for x in xs]
exact_bf16 = F()
lib.to_bf16(F(*exact), exact_bf16, len(xs))
ratio = lambda out, ref: [abs(o - e) / (1e-3 + 1.6e-2 * abs(e)) for o, e in zip(out, ref)]
bad = {}
text = []
for label, out in (("gelu_new", new), ("gelu_fast", fast), ("gelu_tanh (fp32 control)", tanh)):
    r_rnd = ratio(out, exact_bf16)
    r_ex = ratio(out, exact)
    i = max(range(len(xs)), key=r_rnd.__getitem__)
    bad[label] = sum(v > 1 for v in r_rnd)
    text.append(f"{label:25} violations {bad[label]:3} (vs single-rounded bf16; {sum(v > 1 for v in r_ex)} vs unrounded)  "
                f"worst x = {xs[i]:.6g}: got {out[i]:.6g}, ref {exact_bf16[i]:.6g}, {r_rnd[i]:.2f}x tolerance")
finish(bad["gelu_new"] > 0 and bad["gelu_fast"] > 0 and bad["gelu_tanh (fp32 control)"] == 0, "\n".join(text))
