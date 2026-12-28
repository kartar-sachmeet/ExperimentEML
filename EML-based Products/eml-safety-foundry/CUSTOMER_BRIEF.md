# EML Safety Foundry · Proof-carrying C99 for numerical kernels

**For software safety leads, V&V managers and embedded engineers in aerospace, automotive, energy and medical devices · Kartar AI Labs · December 2026**

Your control law or dose model is a formula. Your evidence for its C implementation is usually a test campaign. Safety Foundry compiles a formula and its operating box into a C99 header that ships with its own evidence. The checks cover the whole box rather than samples. If any check fails, no header is emitted.

## What one header carries

| Layer | What is established | Grade |
|---|---|---|
| **Domain safety** | Every logarithm argument, divisor and square-root argument stays above 2⁻¹⁰⁰ on every sub-box of the closed input box, by exact dyadic subdivision. If the split budget runs out, the header is not emitted | `CERTIFIED_ARB_256B` |
| **Numerical error** | Absolute error bound of the emitted binary64 code against the real formula at the same inputs. It accounts for each operation's rounding (`2⁻⁵³·|result| + 2⁻¹⁰⁷⁴`) and polynomial truncation for exp and log | Certificate under stated arithmetic assumptions |
| **Model properties** | For the demo kernels, Lean 4 theorems: positivity, bounds, monotonicity, restoring feedback, a Lyapunov-style energy decrease, delta-v caps. Each one is audited to `{propext, Classical.choice, Quot.sound}` | `PROVED_LEAN4` (18 theorems) |
| **Differential testing** | GCC binary64 against independent NumPy: 50,000 random points plus every corner per kernel. Maximum difference ≤ 2.22 × 10⁻¹⁶ | `BOUNDED_FINITE_CHECK` |
| **Header identity** | SHA-256 of the emitted header recorded in the report | Reproducible artifact |

## Fail-closed by default · `SF_STRICT_BOX`

Every call returns a status, and you must check it.

| Status | Meaning | Outputs |
|---:|---|---|
| `0` | Finite input inside the box | Written |
| `−1` | Null pointer, nonfinite input or rounding-mode violation | **Untouched** |
| `1` | Finite input outside the box | **Untouched** (strict box is the default) |

Only a legacy build with `-DSF_STRICT_BOX=0` writes a clamped result on status 1.

**DAZ / subnormal guard.** Box checks compare IEEE binary64 bit patterns as native-endian `uint64` values, with ±0 treated as equal. This keeps the sign and magnitude of subnormal inputs correct even when denormals-are-zero is active. A regression test confirms that the smallest positive subnormal descent velocity returns status 1 with outputs untouched, while the matching negative input and signed zero stay in the box. The arithmetic certificate itself still assumes gradual underflow.

## Evidence from the shipped demo

Three normalized engineering models: an oncology depth-dose / BED / NTCP chain, a tokamak vertical-displacement controller, and a powered-descent step.

- **The adversarial trap is rejected.** A rational function with a hidden pole passed 10,000 seeded float probes (maximum difference 2.87 × 10⁻⁹). Exact subdivision found its denominator is zero at x = 3/8, and the emitter refused the kernel (`REJECTED_UNSAFE_POLE`).
- **The certificate holds under hostile builds.** C outputs were compared against independent 256-bit Arb at endpoints, inward neighbours, ±0, ± subnormals and random interior points. The builds tested were strict `-Wpedantic`, FMA-contracted `-O3 -march=native -ffp-contract=fast`, and FTZ/DAZ enabled at run time. Every result stayed within the emitted certificate, with a worst observed ratio of about 0.46. The non-default builds are sampled evidence only.
- **Pole-line scanner.** Diagonal and off-dyadic pole lines, log and sqrt cuts and a 2⁻⁹⁰ slab were tried under every depth and box budget up to (24, 32768). All were rejected and none certified.
- **The Lean model is bound to the code.** A test checks the Lean definitions against the Python formulas at 16 rational points per kernel, to 10⁻⁴⁵. A one-character mutation of the Lean model is caught.

Reference build flags: `-O2 -std=c99 -Wall -Wextra -Werror -Wpedantic -ffp-contract=off -fno-fast-math -frounding-math`.

## Bring your own formula

```json
{"name":"gain","box":[[0,1]],"outputs":{"gain":"1/(1+sqr(x))","input":"x"}}
```

```sh
python safety_foundry.py --spec gain.json --output gain.h > gain-report.json
```

What the spec accepts: one to three inputs with binary64 bounds, integer constants up to 2⁵³, and the operations `+ − * /`, `sqr`, `sqrt`, `exp` and `log`. The parser builds the internal representation directly and never executes your code. The same domain, roundoff and circuit checks apply to your formula. If a spec is rejected, any previous header stays in place. Check the exit status before using a header.

## Engagement

One eligible formula is one of the three checks in the [EML Certify fixed-scope SOW](../eml-certify/OUTREACH_AND_SOW.md) (USD 4,000, five business days, proposed price). You get the header, the JSON report with its SHA-256, the Arb certificate, the differential results and a replay command. Lean theorems for your own model properties (monotonicity, invariants, bounds) are quoted separately after we have seen the formula.

## Scope boundaries

- **No qualification or certification claim.** Safety Foundry produces evidence you can feed into DO-178C, ISO 26262 or IEC 62304 work. It doesn't qualify a tool or certify a system, and it doesn't verify arbitrary source code.
- **The demo models are illustrative.** The oncology coefficients and NTCP curve have not been fitted to patient or beam data. The tokamak result is a continuous-time property of a modeled unit plant. None of these is a clinical, plant or flight validation.
- **The demo theorems don't transfer.** The Lean theorems about the demo kernels say nothing about your formula. Your properties need their own proofs.
- **Arithmetic assumptions are explicit.** The certificate assumes binary64 intermediates, gradual underflow, round-to-nearest and the recorded flags that disable reassociation and contraction.
- **The hardware profile is a target.** The lockstep core, sub-100 ns worst-case jitter and ECC/TMR coverage in `hardware_profile.json` are design targets. None has been implemented or fault-injected.
- **Trusted base.** The template identities and the Python certificate checker are part of the trusted implementation, alongside the Lean kernel and Arb.

Source and reproduction: [README.md](README.md) · Report: [safety_foundry_report.json](safety_foundry_report.json) · Proofs: [SafetyCertificates.lean](SafetyCertificates.lean) · [Trust boundary](../../TRUST_BOUNDARY.md)
