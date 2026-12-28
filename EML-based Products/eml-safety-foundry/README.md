# EML Safety Foundry

This prototype compiles three normalized engineering models into a checked C99 header. Each emitted kernel carries evidence for a particular formula, input box, numeric implementation, and set of arithmetic assumptions. Clinical calibration, plant identification, flight dynamics validation, and hardware qualification are outside that evidence.

| Kernel and input order | Closed operating box | Outputs and assumptions |
|---|---|---|
| Oncology, depth, amplitude, fraction count | [1/8,1/4] × [1/2,1] × [1,2] | Depth dose, linear-quadratic BED, illustrative NTCP sigmoid. Buildup coefficient 1, attenuation coefficient 1/4, α/β = 2 in model units. The proof covers real-valued fraction counts, including the integer endpoints. |
| Tokamak, vertical displacement and velocity | [−1/4,1/4]² | Normalized restoring voltage command for a unit double-integrator plant. Each feedback term uses saturation x/(1+x²). |
| Descent, height, velocity, initial mass | [1/2,1] × [−1/4,0] × [1,5/4] | Remaining mass, rocket impulse, updated velocity, updated height. Flow and step are each 1/4, exhaust speed is 1, gravity is 1/8 and dry mass is 7/8. The kick precedes the position update. |

The oncology model uses the conventional fractionated BED formula. The NTCP curve is an illustrative model with a fixed midpoint and slope. Neither its coefficients nor the fixed beam profile have been fitted to patient or beam data. [Linear-quadratic BED model and assumptions](https://pmc.ncbi.nlm.nih.gov/articles/PMC6435088/)

## Reproduction

From this directory, with the repository Python environment and existing Lean dependencies available, run

```sh
PYTHONDONTWRITEBYTECODE=1 ../../.venv/bin/python benchmark_safety_foundry.py
PYTHONDONTWRITEBYTECODE=1 ../../.venv/bin/python -m pytest -p no:cacheprovider test_safety_foundry.py -v
```

The benchmark generates the header and JSON report after the continuum checks, live Lean audit, adversarial rejection, and GCC differential run succeed. The JSON includes the emitted header's SHA-256 digest.

## Evidence

**PROVED_LEAN4.** Lean checks positivity and bounds for depth dose, its positive buildup slope on the chosen interval, strict BED increase with dose, the sigmoid range and its strict monotonicity in BED. It also proves that each saturated tokamak feedback term is restoring, and that one burn step adds at most 1/15 normalized delta-v. For the modeled tokamak plant, the energy is `log(1+z²)/2 + v²/2`. Its time derivative is `−v²/(1+v²)`, strictly negative at nonzero velocity and zero at rest. This is a continuous-time result for the specified plant. The descent proof establishes the dry-mass margin, positive impulse and velocity-first position update. Each theorem has a live axiom audit.

**CERTIFIED_ARB_256B.** The compiler retains unreduced division, square-root, logarithm and EML operations in MathIR. A preliminary pass checks the source domain. The second pass visits each shared EML gate on each accepted sub-box and bounds both the exponential and its subtraction result. Every EML logarithm argument, source divisor and source log/square-root argument must exceed 2⁻¹⁰⁰. Splitting uses exact dyadic midpoints and covers both closed children. An exhausted budget rejects emission. The selected real arithmetic templates permit signed controls through shifted products. At a checked macro output, its gate enclosure intersects the equivalent source-operation enclosure. The template identities and the Python certificate checker are part of the trusted implementation. Native DagArenaN verifies the wavefront gate counts and Anti-Circle Rule 2 enforces the per-output complexity budget.

**C99 binary64.** The backend emits the shared source operations, with fixed-degree polynomial implementations for the production exp and log calls. The checker propagates absolute input errors through each operation, adds conservative round-to-nearest slack `2⁻⁵³ |result| + 2⁻¹⁰⁷⁴`, and includes truncation and internal rounding for each polynomial. The exponential remainder is bounded by `exp(r) r²¹/21!`. The log remainder about 1 is bounded by `r³³/(33(1−r))`. The report gives an absolute error against the real formula at the same binary64 inputs. It assumes gradual underflow, binary64 intermediates, and the recorded GCC flags that disable reassociation and contraction. The independent NumPy comparison uses 50,000 points per kernel plus every corner; its differences include reference rounding.

The C calls take input and output arrays sized according to the table. Check every return value.
Status 0 means in-box success. Status −1 means a null pointer, nonfinite input
or rounding-mode violation. Status 1 means a finite input outside its box.
**Both error statuses leave outputs untouched by default.** Only legacy builds
with `-DSF_STRICT_BOX=0` write a clamped result on status 1. Box checks order
IEEE binary64 bit patterns as native-endian uint64 values, treating ±0 equally.
This preserves the sign and magnitude of subnormals even when DAZ is active.
The arithmetic certificate still requires gradual underflow.

## Compile a customer formula

Save this example as `gain.json` and run from this directory.

```json
{"name":"gain","box":[[0,1]],"outputs":{"gain":"1/(1+sqr(x))","input":"x"}}
```

```sh
../../.venv/bin/python safety_foundry.py --spec gain.json --output gain.h > gain-report.json
```

Omit `--spec` for all three demos. Use one to three ordered pairs of binary64
bounds for x, y and z. Provide a lowercase C identifier starting with a letter.
The JSON output fields define the output array order, repeated in the report.
Call `sf_gain(in, out)` for this example. Expressions support integer constants
up to 2⁵³, parentheses, unary minus, +, -, *, /, sqr, sqrt, exp and log.
Write fractions as divisions. The parser builds MathIR directly without
executing customer code. The same domain, roundoff and circuit checks apply.
Check the exit status before consuming a header. A rejected specification
leaves any previous file in place. Demo-specific Lean theorems and model
assumptions do not extend to customer formulas.

## Round-2 cross-model audit (claude-2 on codex-1)

The audit is `TestCrossModelAdversarialAudit`, and its record is `certificate_audit` in the JSON report.
- **Scanner:** codimension-1 hazards (diagonal and off-dyadic pole lines, log and sqrt cuts, a 2⁻⁹⁰ slab) were tried under depth/box budgets from (0, ·) to (24, 32768). Every one is rejected, and none is certified.
- **fp64 certificate:** C outputs are compared with an independent 256-bit Arb evaluation at the same binary64 inputs. The inputs are endpoints, inward neighbours, ±0, ± subnormals and random interior points. The builds are `-Wpedantic`, FMA-contracted `-O3 -march=native -ffp-contract=fast`, `-DSF_STRICT_BOX`, and FTZ/DAZ set at run time. All stay within the emitted certificate; the worst ratio is about 0.46.
- The extra builds supply sampled evidence only. The DAZ regression checks that the smallest positive descent velocity returns 1 with outputs untouched, while the corresponding negative input and signed zero remain in box.
- **Lean binding:** a test parses the Lean `def`s and checks them against the Python MathIR formulas at 16 rational points per kernel, to 1e-45. A one-character mutation of the Lean model is caught. Round-2 theorems: strict NTCP monotonicity in BED, restoring sign of each saturated feedback term, and a per-burn delta-v cap `impulse ≤ 1/15`.

## Adversarial rejection and hardware timing

The trap adds a tiny rational term to the [0/1] Padé approximation of exp(−x). Ten thousand seeded comparisons against the unperturbed rational function pass the float threshold. Exact subdivision finds its denominator equals zero at 3/8, and the emitter refuses the kernel. This example measures the danger of approximating a reference away from a pole.

The VDE timing report records per-call batch means from the host monotonic clock. The lockstep core, sub-100 ns worst-case jitter, and ECC/TMR fault coverage in `hardware_profile.json` are design targets. Their verification requires a hardware implementation, worst-case timing analysis and fault-injection evidence.
