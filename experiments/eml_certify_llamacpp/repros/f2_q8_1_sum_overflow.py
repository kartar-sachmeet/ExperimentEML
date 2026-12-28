"""F2: Q4_1 and Q5_1 mul_mat return inf/NaN when 32 activations sum past 65520 (fp16 block sum). Tracked: PRs #21652, #22571."""
from _lib import lib, np, verdict

W = np.full((1, 32), 0.25, np.float32)
W[0, 0] = -0.25
bad = True
for a in (2047.0, 2048.0):
    X = np.full((1, 32), a, np.float32)
    exact = float(X.astype(np.float64)[0] @ W.astype(np.float64)[0])
    got = {q: float(lib.mul_mat(q, W, X)[0, 0]) for q in ("q4_1", "q5_1", "q4_0", "q8_0")}
    print(f"activation {a}: exact {exact}  ggml_mul_mat {got}")
    fin = all(np.isfinite(got[q]) for q in ("q4_1", "q5_1"))
    bad &= (fin if a == 2047.0 else not fin) and np.isfinite(got["q4_0"]) and np.isfinite(got["q8_0"])
verdict(bad, "non-finite product from finite activations of 2048")
