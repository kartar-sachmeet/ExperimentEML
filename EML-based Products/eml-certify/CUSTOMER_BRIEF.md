# EML Certify · Can you ship this kernel change?

**For CTOs, staff kernel engineers and release owners shipping optimized math kernels (CUDA, Triton, C++, PyTorch) · Kartar AI Labs · December 2026**

You replaced a slow activation, reduction or normalization with a faster approximation. Sampling says it looks fine, but sampling misses narrow error spikes. In five business days we return a release decision you can replay: **GO**, **NO-GO** with the smallest failing input we can reproduce, or **UNRESOLVED** with the cheapest test that would settle it. Each verdict comes with matched timings and a CI gate.

## What you get · fixed scope, USD 4,000

| Deliverable | Contents |
|---|---|
| JSON certificate | Frozen contract, verdict, error enclosure or exhaustive ULP table, witnesses, tool and build hashes |
| Executive report | One page: decision, margin to budget, what is and is not covered |
| Matched timing table | Baseline and candidate on your device, warmed up, alternating order, raw rounds retained |
| Replay command | One command that reproduces the verdict from the bundle |
| CI gate | GitHub Actions workflow: exit 0 GO, 1 verified violation, 2 unresolved. Nonzero blocks the release |

**Terms (proposed pilot price, not yet validated by a sale).** USD 4,000 fixed: 50% at kickoff, 50% at acceptance. Due five business days after intake. You supply device access. One correction and one review call included. A documented NO-GO or UNRESOLVED counts as a delivery. Additional builds, ports, tuning and support are quoted separately. Full SOW: [OUTREACH_AND_SOW.md](OUTREACH_AND_SOW.md).

## What we freeze at intake

One kernel pair, one shape and build, and one target (device, compiler, flags). One domain, including limits and exceptional values. Precision: input, accumulator and output formats, rounding, FMA and denormal policy. Reference implementation and version. Maximum error, absolute or ULP. Latency criterion: median, batch, repetitions. We also agree the permitted data, access and deletion date. The CI gate uses a sanitized fixture.

## Choose one numerical check

1. **Modeled bound** for a C++, CUDA or Triton activation or fixed reduction. Approximation plus modeled rounding error over the stated inputs, computed in 256-bit Arb ball arithmetic. Reduction length, accumulation order and intermediate ranges are frozen. Any gap between the model and the emitted instructions is listed.
2. **Exhaustive FP16 or BF16** for a supported unary function. Every finite encoding in range, both zeros included where they apply. Reports the worst ULP distance to the agreed rounded reference and any unresolved cases.
3. **Proof-carrying C99** for an eligible [Safety Foundry](../eml-safety-foundry/CUSTOMER_BRIEF.md) template. A failed obligation blocks emission.

## Worked example · public CPU pilot, 19 December 2026

| Baseline → candidate | Certified max absolute error on [−6, 6] | Budget | Verdict | CPU median µs/batch |
|---|---|---|---|---|
| GELU → tanh GELU | [0.00047323, 0.00048027] | 0.0005 | **GO** on accuracy, **slower** | 117.7 → 384.5 |
| GELU → tanh GELU | same | 0.00045 | **NO-GO**: error > 0.00045156 at −2.87109375 | same |
| GELU → tanh GELU | same | 0.000475 | **UNRESOLVED**: bound straddles the budget | same |
| Sigmoid → hard sigmoid | [0.069179, 0.069249] | 0.05 | **NO-GO**: error > 0.0500394 at −1.95703125, **faster** | 85.7 → 26.1 |

Result: keep both baselines. The same tool separates a counterexample from an unresolved bound. Setup: Intel i9-9980HK, one thread, PyTorch 2.15.0+cpu, 65,537 float32 inputs per batch. Saved run: [pilot_report.json](pilot_report.json). Detail: [PILOT.md](PILOT.md).

## CLI workflow

```bash
# 1. Certify a real-expression approximation on a domain (exit 0 pass, 1 fail)
python eml_certify.py check --target 'gelu(x)' \
  --approx '0.5*x*(1 + tanh(sqrt(2/pi)*(x + 0.044715*x**3)))' --domain -6 6 --budget 5e-4

# 2. Target-device audit at your precision and rounding model
python pilot.py --case gelu --budget 5e-4 --device cuda --dtype bf16 --backend inductor \
  --rounding-model nearest --json audit.json --markdown audit.md

# 3. Bundle your own baseline and candidate (Python, C99 or Torch) into a certificate and CI gate
python audit_customer_kernel.py --brief brief.md --baseline base.py --candidate new.c \
  --domain -1 1 --budget 0 --out bundle
```

CI template: [examples/eml-certify-ci.yml](examples/eml-certify-ci.yml).

## Scope boundaries

- **Saved results are CPU only.** The harness supports `--device cuda`, `--device rocm` and `--backend inductor`. No GPU audit has been saved yet, and your engagement would be the first run on your device.
- **No instruction-level GPU bounds.** The rounding-model settings (`nearest`, `fast-math`, `--ulp-tolerance`) are agreed output allowances. They don't bound `ex2.approx` or `rcp.approx` at the instruction level. To find out what was actually dispatched, inspect the generated code separately.
- **Three different guarantees.** Lean proves stated identities under stated hypotheses. Arb bounds enclosures under a stated arithmetic model. Runtime tests cover the inputs tested. None of them implies another ([trust boundary](../../TRUST_BOUNDARY.md)).
- **No bug-detection claims.** Our frozen Phase 0 study returned INSUFFICIENT_EVIDENCE before scoring: 3 of 35 bug/fix pairs and 1 of 34 controls were admitted. We claim no historical recall, false-positive rate or comparison against other tools.
- **Your code runs with our permissions.** Supply deterministic, self-contained kernels. Confidential kernels stay out of public repositories.

**Next step.** Send a public or sanitized baseline, the proposed replacement and your error budget. We'll return a free 15-minute teardown under an assumed contract, and you decide whether to freeze the real one.
