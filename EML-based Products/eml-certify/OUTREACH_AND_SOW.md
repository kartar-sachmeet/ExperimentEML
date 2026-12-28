# Can we ship this kernel change?

**To compiler and runtime leads working on vLLM, TensorRT-LLM, TorchInductor, FlashInfer or edge AI**

Which activation or reduction last delayed a release? Send a shareable baseline, proposed replacement and the error you can tolerate. We’ll return a decision for the agreed check, the worst input we can reproduce, matched timings and a CI gate your team can rerun.

In our [public CPU pilot](PILOT.md), hard sigmoid ran faster but missed a 0.05 absolute budget. Tanh GELU cleared a 0.0005 real-expression budget but ran slower. We kept both baselines. What would change your release decision?

## Fixed-scope statement of work

**Parties** [customer and release owner] and [provider] · **Change** [PR, baseline and candidate commits] · **Due** [date, five business days after intake] · **Approvals** [names and dates].

**Freeze at intake.** One kernel pair, one shape and build, one target [device, compiler, flags], one domain [limits, exceptional values], precision [input, accumulator, output, rounding, FMA and denormals], reference [version], maximum error [absolute or ULP] and latency criterion [median, batch, repetitions]. Agree permitted data, access and deletion date. Use a sanitized fixture for CI.

**Choose one numerical check before signing.**

- For a C++, CUDA or Triton activation or fixed reduction, agree a supported mathematical model. Bound approximation and modeled rounding error over the stated inputs. Freeze reduction length, accumulation order and intermediate ranges. Record gaps between the model and emitted instructions.
- For a supported unary FP16 or BF16 model, enumerate every finite encoding in range, including both zeros where applicable. Report worst ULP distance to the agreed rounded reference and any unresolved cases.
- For an eligible [Safety Foundry](../eml-safety-foundry/README.md) template, deliver proof-carrying C99 with header digest, Lean properties, Arb box checks, binary64 assumptions and differential results. Failed obligations block emission. Qualification and arbitrary source verification are excluded.

**Delivery and acceptance.** Supply a JSON certificate, executive report, matched baseline and candidate timing table with raw rounds, replay command and GitHub Actions gate. GO requires the agreed evidence and thresholds. NO-GO records a violation. UNRESOLVED identifies missing evidence and the next test. Both block release. The customer has five business days to replay and flag missing deliverables. One correction and one review call included. A documented negative or inconclusive finding satisfies delivery. A broken harness requires correction.

**Proposed pilot price** USD 4,000 fixed, 50% at kickoff and 50% at acceptance. Customer supplies device access. Additional builds, ports, tuning and ongoing support require a separate quote. Pricing remains unvalidated.

[Trust boundary](../../TRUST_BOUNDARY.md) · Lean covers stated theorems, Arb covers specified enclosures, and runtime checks cover tested inputs. [Phase 0 Rule 2](PHASE0_RULE2_VERDICT.json) returned **INSUFFICIENT_EVIDENCE** before scoring. No historical recall, false-positive rate or comparative bug-detection claim follows.
