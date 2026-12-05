# `eml-certify` v1.1.0 — 256-Bit Arb Continuum Verifier & Synthesizer for Math, ML & QSVT Kernels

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
pytest -q test_eml_certify.py
```

## Floating-point audits

```bash
eml-certify check --target '1 + x' --approx 'x*1 + 1' --domain 1 2 \
  --dtype fp32 --fma --budget 1e-6 --ulp-budget 4 --json
eml-certify fp-audit --target 'x*x' --approx 'x*x' --domain 1 2 --dtype bf16 --json
```

`check` defaults to exact-expression certification. With `fp64`, `fp32`, `bf16`, or
`fp16`, it encloses input conversion, literal quantization, approximation
error, and arithmetic rounding over the real domain. The model assumes
round-to-nearest, ties-to-even, and gradual underflow. Each operation uses
`v (1 ± u) ± eta`, where `eta` is half the minimum subnormal. With `--fma`,
a multiply on the left of an addition or subtraction is fused. Integer powers
use repeated multiplication. Elementary calls assume correctly rounded
implementations of the named primitive. ULP is the binade spacing at the
exact target magnitude, floored at the subnormal spacing. Wide interval
enclosures can make the ULP bound conservative, especially near zeros.

`fp-audit` runs the continuum check for fp32 or fp64. For bf16 and fp16 it
visits every finite encoding within the domain, including both zero
encodings. It simulates arithmetic with exact rational operations and
ties-to-even rounding. The Python API accepts ascending Horner coefficients,
arithmetic expressions, or callables that operate on the supplied simulation
values. The result includes the sample count, the inputs with the largest
enclosed errors, and 256-bit Arb enclosures of the maxima. The dyadic
endpoint pairs encode exact bounds as `mantissa * 2**exponent`. For
transcendental targets, the upper endpoint is a bound on the maximum and
overlapping enclosures can leave its maximizing input unresolved.

## Kernel generation and C99 verification

```bash
eml-certify synth-piecewise --name exp_piecewise --target 'exp(x)' \
  --domain -2 2 --num-segments 4 --degree 4 --dtype fp32
eml-certify synth-exp --domain -20 20 --degree 5 --dtype fp32
```

Both commands return JSON with C99, a CUDA Triton kernel, and certificate
data. Piecewise synthesis fits each segment separately and certifies both
sides of every shared boundary. The exact mode's certificate covers the real
polynomial. Floating-point certificates cover operations on typed inputs
inside the reported domain. The exp generator fits its core on the ideal
half-ln(2) interval and certifies an expanded interval that covers quotient
rounding and split subtraction. It reports absolute and relative bounds and
requires normal, finite reconstructed output.

Pass the generated C99, function name, target, domain, and
`max_abs_err_bound` to `verify_c99_kernel`. It compiles with GCC and checks
the result against Arb at endpoints, on a uniform grid, and at seeded
random points. The result carries `BOUNDED_FINITE_CHECK`. The [CI workflow
example](examples/eml-certify-ci.yml) runs the tests and gates a kernel on
both absolute error and ULP budgets.
