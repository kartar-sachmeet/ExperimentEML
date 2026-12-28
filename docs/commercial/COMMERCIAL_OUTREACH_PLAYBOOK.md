# Distribution Is Built By Hand · 30-Day Outreach Playbook

**Kartar AI Labs · 22 December 2026 · Owner: the founder. Nobody else runs the first 30 days.**

**Goal for day 30:** 30 qualified prospects contacted personally, 10 free teardowns delivered, 3 signed EML Certify SOWs (USD 4,000 each, proposed price), 1 silicon design-partner conversation under NDA. Starting point: **0 customers** and an unvalidated price. Every week's conversion counts are recorded, including zeros.

Product facts used below come from [OUTREACH_AND_SOW.md](../../EML-based%20Products/eml-certify/OUTREACH_AND_SOW.md), [PILOT.md](../../EML-based%20Products/eml-certify/PILOT.md), [the portfolio review](../../EML-based%20Products/COMMERCIAL_PORTFOLIO.md) and [TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md). Buyer-facing briefs: [Certify](../../EML-based%20Products/eml-certify/CUSTOMER_BRIEF.md) · [Safety Foundry](../../EML-based%20Products/eml-safety-foundry/CUSTOMER_BRIEF.md) · [Integrators](../../EML-based%20Products/eml-integrators/CUSTOMER_BRIEF.md).

---

## 1. What we sell and what we never say

| We sell | Evidence we can show | We never claim |
|---|---|---|
| A 5-business-day fixed-scope precision/ULP audit of one kernel change, with GO / NO-GO / UNRESOLVED, a minimal failing input and a CI gate | Arb-certified GELU bound [0.00047323, 0.00048027] on [−6, 6]. Hard sigmoid NO-GO at −1.95703125 (error > 0.0500394 against a 0.05 budget) | Bug-detection recall, false-positive rate, or "we would have caught historical Triton bug X". The Phase 0 study returned INSUFFICIENT_EVIDENCE before scoring |
| Exhaustive FP16/BF16 unary checks against an agreed rounded reference | Harness supports `fp16`, `bf16`, `fp32`, `fp64` and `--device cuda/rocm` and `--backend inductor` | A saved GPU benchmark. All saved pilot timings are **CPU-only** (i9-9980HK, PyTorch 2.15.0+cpu) |
| Log8 hardware design partnership | Physical AWS F2 run, 3/3 passes, 0 DSPs, 237.985 ms median. R2 modeled −41.75% to −45.98% energy/token against BF16 | Fabricated silicon, measured board joules/token, or equal quality at a 95% bound. None exist yet |

## 2. Ideal customer profiles

| ICP | Trigger event to look for | Buyer / champion | First offer |
|---|---|---|---|
| **A. AI inference infrastructure startups** (serving platforms, inference clouds) | A PR swapping an activation, softmax, RMSNorm or rotary kernel. A changelog entry saying "faster X with approximate Y" | CTO / staff kernel engineer | Certify audit on the swapped kernel |
| **B. Custom Triton/CUDA kernel teams** (in-house teams at model labs, open-source kernel libraries) | New fused kernel. `fast-math`, `ex2.approx`, `rcp.approx` or FMA-contraction flags. Reports of numerical drift | Kernel lead / release owner | Exhaustive FP16/BF16 ULP audit + CI gate |
| **C. Quantized-serving shops** (INT8/FP8/INT4 deployments) | A quantization recipe change, a new calibration path, a quality regression ticket | ML platform lead | Certify audit now. Log8 fidelity comparison (projection NLL vs INT8) as a second conversation |
| **D. Aerospace/automotive/medical embedded safety teams** | New control-law or dose-model kernel in C. A DO-178C / ISO 26262 / IEC 62304 evidence gap for numerical code | Software safety lead / V&V manager | Safety Foundry evidence package for one formula (see [brief](../../EML-based%20Products/eml-safety-foundry/CUSTOMER_BRIEF.md)) |
| **E. Quantum simulation and computational physics labs** | Long Trotter or Hamiltonian MD runs. Integrator tuning threads. HMC ESS complaints | PI / research software engineer | Integrator comparison on their Hamiltonian at their tolerance (see [brief](../../EML-based%20Products/eml-integrators/CUSTOMER_BRIEF.md)) |
| **F. Silicon design partners** (FPGA teams short on DSPs, inference ASIC startups) | DSP-bound designs. HBM bandwidth or power-envelope problems | VP hardware / chief architect | NDA review of the F2 run + R2 model, then a paid evaluation kit |

Priority order for days 1–30: **B, A, C** (fastest path to a USD 4,000 SOW), then **F** (founder only, slow), then **D, E** (longer cycles, opportunistic).

## 3. Sourcing 30 prospects by hand

Build the list from public engineering evidence, never from purchased lists. Each row needs a public artifact proving a live numerical decision. Record the link, not personal data beyond the name and the professional channel that person published.

| # | Archetype (ICP) | Where the evidence is | Qualifying signal |
|---:|---|---|---|
| 1–4 | Maintainers of activation/norm kernels in open-source LLM serving engines (A/B) | Merged PRs in vLLM, SGLang, TensorRT-LLM, llama.cpp | Kernel changed in last 90 days |
| 5–7 | FlashInfer / FlashAttention-family contributors touching softmax or exp paths (B) | PR history, issue threads on accuracy | Discussion of approximation error |
| 8–10 | PyTorch Inductor / Triton contributors working on math lowering (B) | PRs touching `libdevice`, fast-math lowering | Accuracy-vs-speed trade debated in review |
| 11–13 | Inference cloud startups' staff engineers who blog about custom kernels (A) | Engineering blogs, conference talks | Published speedup with an approximation |
| 14–16 | Quantization library maintainers (C) | Changelogs for INT8/FP8/INT4 recipes | Reported quality regressions |
| 17–18 | Edge-AI runtime teams (mobile/embedded NPUs) (A/C) | Open runtimes, vendor forums | fp16 activation approximations |
| 19–20 | Math library maintainers (libm-style, SIMD math) (B) | Repos with ULP tables | Published ULP claims without proofs |
| 21–23 | Embedded control / avionics software leads (D) | Conference papers, open flight-software projects | Floating-point control laws in C |
| 24–25 | Medical physics software groups (D) | Open dose-calculation codes | BED/NTCP-type models in production code |
| 26–27 | Quantum simulation software groups (E) | Qiskit/PennyLane ecosystem, Trotter papers | Product-formula error at fixed depth |
| 28 | Molecular dynamics / ML potential groups (E) | ASE/MLIP repos | Integrator energy drift issues |
| 29–30 | FPGA inference or ASIC startup architects (F) | Hot Chips / ISSCC / FPGA conference talks | DSP-limited or HBM-limited designs |

**Qualification rule (all three or drop):** (1) a public numerical change in the last 6 months, (2) a person who can sign or champion a USD 4,000 spend, (3) a kernel we can run in our harness (scalar Python, C99 `double kernel(double)`, Torch CPU, or a GPU backend the customer provides access to).

## 4. The hook · free 15-minute public kernel teardown

**What it is.** We take one public kernel from the prospect's own repo, state the domain, precision and budget we assumed, and return: the certified error enclosure (or exhaustive FP16/BF16 ULP table), the worst input we found, the CPU timing comparison and the exact replay command. It's a 15-minute walkthrough.

**Rules.**
1. Send it **privately** to the maintainers first. Never post a claimed defect in someone else's code publicly before they have seen and replied, and never characterize it beyond what the replay shows.
2. State the assumed contract. A failure under our assumed budget is not a bug in their project, only a mismatch with that budget.
3. Mark the grade: Arb enclosure on a real expression, sampled runtime difference, or exhaustive finite check. CPU-only unless we ran on their device.
4. If the kernel passes, say so. A clean GO is still a useful teardown and builds trust.

**Run it** (from `EML-based Products/eml-certify/`, see [PILOT.md](../../EML-based%20Products/eml-certify/PILOT.md)):

```bash
# Real-expression certificate on a stated domain and budget
../../.venv/bin/python eml_certify.py check --target 'gelu(x)' \
  --approx '0.5*x*(1 + tanh(sqrt(2/pi)*(x + 0.044715*x**3)))' --domain -6 6 --budget 5e-4
# Baseline vs candidate bundle with certificate.json, report.md and CI exit code
python audit_customer_kernel.py --brief brief.md --baseline base.py \
  --candidate new.c --domain -1 1 --budget 0 --out bundle
```

## 5. Conversion path

```
Public evidence → personal note → free teardown (15 min) → discovery call (30 min)
  → USD 4,000 fixed-scope SOW (5 business days) → CI regression gate license
  → (ICP C/F) Log8 fidelity comparison → NDA hardware evaluation → design partnership
```

| Stage | Exit criterion | Target by day 30 |
|---|---|---:|
| Contacted | Personal message referencing their artifact | 30 |
| Replied | Any substantive reply | 12 |
| Teardown delivered | Walkthrough completed | 10 |
| Discovery call | Kernel, budget, device and release owner named | 6 |
| SOW signed | 50% kickoff payment received | 3 |
| Repeat / CI license discussion | Second kernel or recurring gate requested | 1 |
| Silicon partner NDA | Model, quality budget and power envelope shared | 1 |

These targets are our planning guesses, not benchmarks. Replace them with measured rates after week 2.

## 6. Templates

### 6.1 Cold email (ICP A/B/C)

> **Subject:** Error bound for `<kernel>` in `<repo>` PR #`<n>`
>
> Hi `<name>`,
>
> I read your change replacing `<baseline>` with `<candidate>` in `<repo>`. I ran it through our verifier assuming domain `<[a, b]>`, `<precision>` and a budget of `<budget>`. Result: `<GO: certified max error ≤ x | NO-GO: error > y at input z | UNRESOLVED>`. The replay command is attached. CPU only, as I have no access to your target device.
>
> If that contract is wrong, tell me the right one and I'll rerun it. Happy to walk through it in 15 minutes.
>
> `<founder name>`, Kartar AI Labs. We build interval-arithmetic and Lean-checked numerical tooling. Trust boundary: `<link>`

### 6.2 LinkedIn / X DM (≤ 300 characters)

> Saw your `<kernel>` change in `<repo>`. I ran a certified error bound on it under an assumed `<budget>` on `<domain>`: `<result>`. Replay attached. Want the 15-minute walkthrough? No pitch unless you ask.

### 6.3 Teardown delivery note

> **Teardown · `<kernel>` · `<date>`**
> Contract assumed: domain `<…>`, precision `<…>`, reference `<…>`, budget `<…>`, rounding model `<…>`.
> Result: `<verdict>`, enclosure `<[lo, hi]>`, worst input found `<x>`, CPU median µs/batch baseline → candidate `<…>`.
> Grade: Arb enclosure on the real expression. Sampled runtime comparison on CPU. **No GPU instruction-level bound.**
> Replay: `<command>`. Not covered: your compiled device code, your exact flags, other shapes.
> If you want this as a release gate on your device with your contract, that is our 5-day fixed-scope audit.

### 6.4 Silicon design-partner opener (ICP F, founder only)

> We ran DeepSeek-R1-Distill-Qwen-1.5B decode bit-exactly on a physical AWS F2 VU47P with **zero DSPs** (3/3 runs, 237.985 ms median for a two-decision fixture, 11 W on the Vccint rail). Our pre-layout system model puts one-byte Log8 at 41.75–45.98% less energy per token than BF16-input Q14 at batch 4. The open question is equal quality at your budget on your model. That's what a design partnership would answer. Could we compare notes under NDA?

## 7. Discovery call script (30 minutes)

1. **The last incident (5 min).** "Which activation, reduction or quantization change last delayed a release? How did you check it? What did that check cost in engineer-days?"
2. **The contract (8 min).** Domain and exceptional values. Input, accumulator and output precision. Rounding, FMA and denormal policy. Reference implementation and version. Error budget (absolute or ULP). Latency criterion.
3. **The device (5 min).** Target GPU/CPU/NPU, compiler and flags, who can grant access.
4. **The decision (5 min).** "Who approves the release? What would GO, NO-GO or UNRESOLVED change?"
5. **The offer (5 min).** USD 4,000 fixed, 50/50, 5 business days after intake. Customer supplies device access. One correction and one review call included.
6. **Close (2 min).** "Can we freeze the contract this week?" Send the SOW the same day.

## 8. Objection handling

| Objection | Honest answer |
|---|---|
| "Your pilot is CPU-only. We ship on GPUs." | Correct. Every saved timing is CPU (i9-9980HK, PyTorch 2.15.0+cpu). The harness has GPU, ROCm and Inductor modes, but we haven't benchmarked a GPU run yet. The SOW runs on **your** device with your access, and the report states exactly which instructions were and were not covered. We don't claim instruction-level bounds for `ex2.approx` or `rcp.approx`. |
| "Can you prove you'd have caught bug X?" | No. Our frozen bug-finding study stopped with insufficient evidence (3 of 35 bug/fix pairs admitted, 10 required). We offer a contract-specific GO/NO-GO with a reproducible witness, not a detection-rate claim. |
| "We already test with random sampling." | Sampling can miss narrow spikes. Our Safety Foundry adversarial trap passed 10,000 float probes and was still rejected for a pole at exactly 3/8. Interval subdivision covers the whole stated domain, not samples. |
| "Lean proofs don't cover our compiled code." | Right. Lean covers stated identities and domains, Arb covers enclosures under a stated model, and runtime tests cover tested inputs. The report keeps the three separate. |
| "USD 4,000 for one kernel?" | Compare it with the engineer-days of your last precision incident. A documented NO-GO or UNRESOLVED counts as a delivery. Price is a pilot price and we'll tell you if it changes. |
| "Log8 sounds like INT8 with extra steps." | On three models Log8-Q14 projections had lower loss than INT8-Q14 (−0.02374 to −0.05370 nats/token). INT8 ran over 2× faster on CPU. Full-block equal quality at a 95% bound is **not** established. |
| "Your FPGA is slower than a 4090." | Yes, 4.55× slower on the same fixture. The point of the run is zero-DSP bit-exactness on real hardware. Energy per token at equal quality is the open measurement. |

## 9. Weekly KPI tracker

Copy this table into the private CRM. Report the counts every Friday, zeros included. Keep confidential customer data out of this repository.

| Week | Contacted | Replied | Teardowns | Discovery calls | SOWs sent | SOWs signed | Cash collected (USD) | Repeat / CI asks | Silicon NDAs | Lost: reason |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 (days 1–7) | | | | | | | | | | |
| 2 (days 8–14) | | | | | | | | | | |
| 3 (days 15–21) | | | | | | | | | | |
| 4 (days 22–30) | | | | | | | | | | |

**Leading indicator:** reply rate on teardown-first messages compared with plain messages. **Lagging indicator:** cash collected. **Kill signal:** fewer than 2 discovery calls from 20 teardown-first contacts by day 21. If that happens, revisit the ICP and the hook before sending more messages.

## 10. Day-by-day plan

| Days | Work |
|---|---|
| 1–3 | Build the 30-row list (section 3). Prepare 5 teardowns on public kernels from ICP B and A. Dry-run every replay command |
| 4–7 | Send 10 teardown-first messages. Book calls the same day as replies |
| 8–14 | Send 10 more. Deliver teardowns. Run discovery calls. Send SOWs within 24 hours of a call |
| 15–21 | Send the final 10, including ICP D/E/F. Deliver the first SOW. Ask for a CI gate and a second kernel at acceptance |
| 22–30 | Close remaining SOWs. Hold one NDA silicon conversation. Write a one-page retrospective: measured rates, price signal, objections heard, ICP changes |
