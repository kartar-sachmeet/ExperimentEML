# `eml-certify` v1.0.0 — 256-Bit Arb Continuum Verifier & Synthesizer for Math, ML & QSVT Kernels

**Epistemic Grade (`TRUST_BOUNDARY.md`):** `CERTIFIED_ARB_256B` (contiguous 256-bit Arb interval balls + first-order forward-mode `DualArb` mean-value centered form + branch-and-bound).

## Why This Exists
Point-sampling tests on float64 grids miss narrow error spikes, hidden poles, and unitary bound breaches (such as `ERRATA.md` `E-001`). `eml-certify` covers the **entire real continuum $[a, b]$** with zero gaps, mathematically enclosing $\sup_{x \in [a, b]} |f(x) - \hat{f}(x)|$ and $[\inf \hat{f}, \sup \hat{f}]$, and works as a drop-in **CI gate** (`exit 0` on pass, `exit 1` on fail) + **minimax polynomial synthesizer** emitting C99 and Triton GPU kernels.

## Install & CLI Usage
```bash
pip install -e .

# 1. Certify all 8 built-in ML / DSP / QSVT kernels & emit C99 header
eml-certify builtin

# 2. CI Gate: certify any custom approximation (exits 0 on pass, 1 on fail)
eml-certify check \
  --target "gelu(x)" \
  --approx "0.5*x*(1 + tanh(sqrt(2/pi)*(x + 0.044715*x**3)))" \
  --domain -6 6 --budget 5e-4

# 3. Synthesize & certify a bounded minimax polynomial (emits C99 + Triton GPU kernel)
eml-certify synth --target "exp(2.5*(x - 1))" --domain 0 1 --degree 6 --max-bound 1.0

# 4. Audit a Lean 4 proof directory for sorry & custom axioms
eml-certify audit-lean ../../lean/EML
```

## Certified Built-In Kernels (`certification_report.json`)

| Kernel | Domain | Certified $L_\infty$ Enclosure (`[lb, ub]`) | Certified Range `[min, max]` | Status |
| :--- | :---: | :---: | :---: | :---: |
| `tanh_gelu` (GPT-2 / PyTorch) vs exact `erf`-GELU | $[-6, 6]$ | `[4.732e-4, 4.803e-4]` | `[-0.1702, 6.0000]` | **`CERTIFIED_ARB_256B`** |
| `quick_gelu` (CLIP) vs exact `erf`-GELU | $[-6, 6]$ | `[2.033e-2, 2.059e-2]` | `[-0.1646, 5.9998]` | **`CERTIFIED_ARB_256B`** |
| `pade33_tanh` vs exact `tanh` | $[-2, 2]$ | `[1.025e-2, 1.036e-2]` | `[-0.9744, 0.9744]` | **`CERTIFIED_ARB_256B`** |
| `eml_qsvt_softmax_p6` vs $e^{2.5(x-1)}$ | $[0, 1]$ | `[1.359e-2, 1.379e-2]` | **`[0.0788, 0.9862] <= 1.0`** | **`CERTIFIED_ARB_256B`** |
| `fast_rational_sigmoid` vs exact `sigmoid` | $[-4, 4]$ | `[5.123e-3, 5.181e-3]` | `[0.0128, 0.9872]` | **`CERTIFIED_ARB_256B`** |
| `fast_rational_silu` vs exact `silu` | $[-4, 4]$ | `[2.045e-2, 2.075e-2]` | `[-0.2787, 3.9488]` | **`CERTIFIED_ARB_256B`** |
| `pade33_exp` vs exact `exp` | $[-1, 1]$ | `[2.800e-5, 2.837e-5]` | `[0.3679, 2.7183]` | **`CERTIFIED_ARB_256B`** |
| `poly_sin` (deg-7) vs exact `sin` | $[-\frac{\pi}{2}, \frac{\pi}{2}]$ | `[1.566e-4, 1.588e-4]` | `[-0.9998, 0.9998]` | **`CERTIFIED_ARB_256B`** |

## Tests (Includes Adversarial Bug-Catching Suite)
```bash
pytest -q test_eml_certify.py   # 8 passed in ~1.3s (catches E-001, hidden poles, over-budget, Lean sorry)
```
