# Start here for commercial work

**Start with the decision a customer needs to make.** Use this guide after the [repository setup checks](../START_HERE.md#before-starting-a-task). The [portfolio review](COMMERCIAL_PORTFOLIO.md) explains the evidence and proposed priorities across the 12 packages, graphics, inference and silicon. The [package catalog](README.md) points to implementations.

**Prompt for a new session**

> Read the root START_HERE.md and EML-based Products/START_HERE.md. The customer problem is […]. Find the latest decision for this problem, identify the current alternative, trace the strongest relevant evidence and propose the smallest fair comparison. Run the authorized checks. Record what changed, what remains unknown and which decision follows.

## 1. Find the last decision

Search by the customer's task, metric and package name. Check the [handoff](../HANDOFF.md), existing project notes and [reviewed routes](../docs/TOOL_ROUTES.tsv). Reuse the latest experiment if the inputs, baseline and acceptance criteria still match. Keep dated results even when a later run reverses the conclusion.

From the repository root, substitute the relevant search terms.

```bash
python3 scripts/tool_index.py commercial
python3 scripts/tool_index.py --trace "EML-based Products/eml-certify/eml_certify.py"
```

## 2. Write the customer brief

Copy this into the project's working notes. For a new opportunity, a dated Markdown file alongside the relevant project is enough. Keep confidential customer data outside the repository. Mark guesses as hypotheses and leave unconfirmed facts open.

```text
Date and prior decision link
User, buyer and purchase or release decision
Current workflow, cost of the problem and source of that estimate
Workload, constraints and data we may use
Current alternative and its measured baseline
Success threshold, quality floor and reason they matter
Smallest experiment and what would disprove the idea
```

If the buyer or problem is hypothetical, start with a discovery question. Ask for a recent example, what it cost, and what the team did instead. If the workload is known but a customer sample is unavailable, label a public fixture as a demonstration.

## 3. Choose a route by the bottleneck

| Customer question | Start with | What to compare | First useful deliverable |
|---|---|---|---|
| Can we ship a faster math approximation safely within our error budget? | [Certify](eml-certify/README.md) and [verified rewrites](../docs/research/VERIFIED_REWRITES.md) | Current and proposed kernels over the same domain, precision, rounding and compiler settings | Error bound or failing example, runtime measurements and CI test |
| Can we reach the required simulation accuracy sooner? | [Integrators](eml-integrators/README.md) | Time to the same error over the same horizon, including setup and derivative costs | Reproducible solver comparison on one workload |
| Can we render a preview faster without objectionable artifacts? | [Graphics benchmarks](../docs/EML_BENCHMARKS.md) and [tiled renderer benchmark](../experiments/benchmark_exp3_rtx_tiled.py) | Customer renderer on the same scenes, hardware and resolution. Track p95 frame time, memory, image error and flicker | Side-by-side frames and a speed versus quality curve |
| Can we fit inference on the existing FPGA? | [Resource comparison](../docs/research/QWEN_REUSE.md) and [Direct32](../docs/research/R1_DIRECT32.md) | Matched workload and accuracy. Check DSP, LUT, RAM, timing and physical throughput together | Resource and timing report for the buyer's device |
| Can a custom chip reduce cost or energy? | [Tile](../docs/research/R1_TILE.md) and [array](../docs/research/R1_ARRAY.md) | Same model quality, memory, process, clock and workload activity across formats | Area and energy per useful result, with the measurement method |
| Does another package fit better? | [All 12 packages](COMMERCIAL_PORTFOLIO.md#4-the-complete-12-package-portfolio) | Identify a real alternative and a constraint that changes adoption | One test a potential buyer would accept |

When choosing an opportunity from scratch, try a numerical audit first. A customer can evaluate the report against a release decision before buying a license. A concrete partner workload can change that priority.

## 4. Run the smallest fair comparison

1. Trace the caller, implementation, test and saved result. Check [corrections](../ERRATA.md) and [evidence standards](../TRUST_BOUNDARY.md).
2. Record the workload, version, metric and decision threshold before the run. Include the cost of conversion, preparation and transfer when the customer pays it.
3. Run the baseline and candidate under matched conditions. Preserve the command, input identifiers, failures and raw results. When measuring time, warm up both paths, vary order and report the spread.
4. Separate mathematical guarantees, simulated behavior, physical measurements and buyer feedback. Each answers a different question.

### Worked example · Can an optimized GELU pass a release check?

Suppose an inference team accepts absolute approximation error up to 0.0005 on [−6, 6]. With the [Certify dependencies](eml-certify/pyproject.toml) installed, run from the repository root.

```bash
.venv/bin/python "EML-based Products/eml-certify/eml_certify.py" check \
  --target 'gelu(x)' \
  --approx '0.5*x*(1 + tanh(sqrt(2/pi)*(x + 0.044715*x**3)))' \
  --domain -6 6 --budget 5e-4
```

The [saved certificate](eml-certify/certification_report.json) bounds the maximum error between 0.00047323 and 0.00048027. The upper bound clears 0.0005. If the customer requires 0.00045, the lower bound already exceeds it. For 0.000475, these bounds alone leave the decision open.

**Next step for this example.** Check the compiled kernel at the target precision and measure latency on the customer's device. The expression result alone cannot approve deployment. The separate [blinded study](eml-certify/PHASE0_CURATOR_INSUFFICIENT_EVIDENCE_REPORT.md) stopped before scoring, so it gives no estimate of bug-detection performance.

## 5. Make the decision and leave a handoff

| Outcome | Next action |
|---|---|
| Meets the threshold and the buyer can use it | Propose a scoped pilot with acceptance criteria, delivery cost and a price to test |
| Technically promising, demand unknown | Show the result to a prospective user and seek a real workload or a paid evaluation |
| Inconclusive | Record the missing evidence and the cheapest test that would resolve it |
| Loses to the baseline or breaks a constraint | Preserve the negative result and stop or narrow the use case. State what would justify reopening it |

Append the following to the same brief. Link the latest non-confidential decision from [HANDOFF.md](../HANDOFF.md) when the project direction changes. Update the portfolio when new evidence changes a recommendation.

```text
Run date, command, version and evidence links
Baseline → candidate, units, uncertainty and quality checks
What the evidence supports and what remains untested
Customer signal and proposed economics, including integration and support effort
Decision, rationale and the next test or reopening condition
```

A successful commercial session ends with a decision someone can act on. A documented reason to stop is a useful result.
