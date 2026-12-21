# CPU activation release pilot · 19 December 2026

Which activation substitution last delayed a release, how did the team check it and what did that cost? The inference engineer and release owner are hypothetical. We have no buyer workload, measured incident cost or willingness to pay. This is a public formula demo following the [portfolio decision](../COMMERCIAL_PORTFOLIO.md#2-the-verifier-and-compiler). The [frozen study](PHASE0_CURATOR_INSUFFICIENT_EVIDENCE_REPORT.md) stopped before scoring. These handpicked comparisons provide no independent bug detection or false positive evidence.

## Plan before measurement

Compare PyTorch 2.15.0+cpu default GELU with its tanh mode, and sigmoid with hard sigmoid as a proposed substitution. Use the installed torch/_refs/nn/functional/__init__.py lines 298–302 and 1113–1135. The latter's square root and pi factors are idealized per torch/nn/modules/activation.py line 787. Treat 0.044715 as exact decimal. Split the clamp at both knees. Require maximum absolute real error on [−6, 6] at most 0.0005 for GELU, with 0.00045 and 0.000475 as sensitivity checks from the [worked example](../START_HERE.md). Use 0.05 for sigmoid, a hypothetical five percentage point cap. These illustrate release policies, not upstream promises. Compare with the current CPU operations on identical resident float32 batches. Advance only a passing expression with lower median call time to further device testing. Block unresolved cases.

## Reproduce from this directory

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
ulimit -v 950000
py=../../.venv/bin/python
$py pilot.py                         # full demo, expected exit 1
$py pilot.py --numeric-only --case gelu --budget 0.0005
$py pilot.py --numeric-only --case gelu --budget 0.000475
$py pilot.py --numeric-only --case hardsigmoid --budget 0.05
TMPDIR="$PWD" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 $py -m pytest -q -p no:cacheprovider test_pilot.py test_eml_certify.py
```

Redirect stdout to save JSON. The [saved run](pilot_report.json) used the first demo command with the working tree based on 47cd46a. Full mode checks the installed reference file hash and build version. Numeric-only uses the transcribed formulas without importing PyTorch. The existing verifier uses 256-bit Arb with 256 initial boxes per piece and default refinement. Bounds are outward binary64 endpoints. Each check compares against a decimal budget. The point search tries 1,025 evenly spaced dyadic inputs per piece, stopping on the first strict violation. It does not claim a maximizer. The replay test checks those witnesses at 512 bits.

For valid JSON results the CI gate returns 0 for all passing, 1 for any verified violation, otherwise 2 for unresolved. Block missing or malformed reports too. Use a single case and budget for a release check. Only real expression evidence determines this exit code.

## Decision from the local run

On the reported Intel Core i9-9980HK CPU, one thread, eager inference, default PyTorch rounding and dispatch, each batch contained 65,537 resident float32 inputs. Wall time includes Python dispatch and output allocation. Input creation, imports, comparisons, transfers and certification are outside timing. We used no custom build flags. The report records the build, alternating rounds and raw batch averages. Ranges below are across rounds.

| Baseline → candidate | Real maximum absolute error enclosure (rounded outward) | Sampled float32 output difference, max | Median μs/batch [range], baseline → candidate |
|---|---|---|---|
| GELU → tanh GELU | [0.00047323, 0.00048027] | 0.00047350 | 117.7 [116.8–119.6] → 384.5 [381.5–392.0] |
| Sigmoid → hard sigmoid | [0.069179, 0.069249] | 0.06918216 | 85.7 [85.1–87.0] → 26.1 [25.7–27.0] |

Keep both baselines. GELU passes 0.0005 but loses on time. At −2.87109375 the error exceeds 0.00045156, ruling out 0.00045. For 0.000475 the bound straddles the threshold. Tighten refinement before deciding. Hard sigmoid is quicker but at −1.95703125 the error exceeds 0.0500394. These are substitution failures under illustrative policies. Finite grid comparisons between runtime operators give no continuum guarantee for compiled code.

Reopen with a customer's kernel, target device, agreed budget and representative batch. Measure end-to-end latency and verify the actual rounding model before release. Offer a fixed-scope evaluation only if that need is confirmed. Integration effort, support costs and price remain unknown.
