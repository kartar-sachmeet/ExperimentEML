"""F4: ggml_norm of a constant row is not 0 for some constants and widths. The rounded mean differs from the constant."""
from _lib import lib, np, verdict

x = np.full((1, 768), 1000.1, np.float32)
y5, y12 = lib.norm(x, 1e-5, "norm"), lib.norm(x, 1e-12, "norm")
mean = np.float32(np.float32(x.astype(np.float64).sum()) / np.float32(768))
print(f"row = 768 x {x[0, 0]!r}; mean as ggml rounds it = {mean!r}; exact output = 0")
print(f"ggml_norm: eps 1e-5 -> {y5[0, 0]:.6f}   eps 1e-12 -> {y12[0, 0]:.6f}   width 1024, eps 1e-12 -> {lib.norm(np.full((1, 1024), 1000.1, np.float32), 1e-12, 'norm')[0, 0]:.6f}")
verdict(abs(y5[0, 0]) > 0.01 and abs(y12[0, 0]) > 0.99, "constant row normalized to a nonzero constant")
