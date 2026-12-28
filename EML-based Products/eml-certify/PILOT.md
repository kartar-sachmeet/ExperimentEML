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

## Target-device audit · 21 December 2026

The December 19 results above remain the historical baseline. For a fresh comparison,
start in this directory with the target PyTorch environment and enough address space
for the runtime (omit the earlier CPU memory limit).

```bash
../../.venv/bin/python pilot.py --case gelu --budget 5e-4 --device cpu --dtype fp32 \
  --size 65537 --warmup 2 --rounds 10 --calls 50 --rounding-model nearest \
  --json audit.json --markdown audit.md
```

Choose `fp16`, `bf16`, `fp32` or `fp64`. Use `--device gpu` for the installed CUDA
or ROCm backend, or require `cuda` or `rocm` explicitly. An unavailable device
fails the run. Optional `--backend inductor` compiles both GPU operators through
PyTorch Inductor with Triton installed. Inspect generated code separately to
identify the instructions actually dispatched. The harness checks the pinned
reference file hash across builds. Use `--allow-source-mismatch` to investigate
another source version. Review the recorded digest and build before relying on it.

Both operators use the same resident input cast from a CPU float64 grid. Low
precision can repeat inputs. The alternating wall-clock measurements exclude
initial compilation, input transfer and accuracy checks. GPU synchronization
brackets each group of calls. JSON retains raw per-batch averages.

The sampled comparison uses each operator's eager CPU float64 output at those
rounded inputs as a proxy. **Nearest** requires zero representable steps from
that proxy cast to target precision. **Fast-math** (`--rounding-model fast-math`)
allows four steps as an illustrative policy. Override either with
`--ulp-tolerance N` to model an agreed output allowance. These settings neither
change compiler flags nor establish instruction-level bounds for `ex2.approx`
or `rcp.approx`. Near zero inspect the absolute error alongside ULP distance.
FP64 on CPU compares against the same implementation and provides no independent
rounding evidence.

Check the candidate against the float64 **baseline** separately from its own
rounding tolerance. Keep the baseline if the real gate fails, sampled error
exceeds budget, a rounding check fails or median latency increases. A favorable
sample warrants testing the customer's compiled workload. Only the real
formula verdict determines the CI exit code. JSON also goes to stdout.

## Customer audit bundle

[Outreach and fixed-scope SOW](OUTREACH_AND_SOW.md) · The standalone harness implements a finite CPU regression gate. Use separate model certificates and target measurements for any additional SOW criteria.

From this directory, try a public fixture with Python 3.10+ and a C compiler on Linux.

```bash
mkdir -p demo
printf '%s\n' 'Check the identity on [-1,1] with zero tolerance.' > demo/brief.md
printf '%s\n' 'def kernel(x): return x' > demo/base.py
printf '%s\n' 'double kernel(double x) { return x; }' > demo/new.c
python audit_customer_kernel.py --brief demo/brief.md --baseline demo/base.py \
  --candidate demo/new.c --domain -1 1 --budget 0 --out demo/bundle
```

Use trusted, deterministic, self-contained files only. Code runs with your permissions.
Supply a nonempty UTF-8 brief. The certificate hashes it for identification. CLI arguments define the contract.
Python takes a scalar float and C99 exports `double kernel(double)`. For Torch install torch
and pass `--baseline-kind torch` or `--candidate-kind torch` for a Python file defining
`kernel(x)` on a CPU float64 vector with the same output shape and dtype. Use pure functions.
Compare timings within the same adapter for kernel performance. Mixed adapters include different wrapper costs.

The maximum absolute difference on the inclusive grid (`--points 4097`) determines
GO (0) or NO-GO (1). Invalid evidence gives UNRESOLVED (2). Block any nonzero exit,
missing bundle or crash. Timings (`--rounds 10`) are advisory. Inspect `certificate.json`
and `report.md`. For CI, run inside the checkout, keep the script and sanitized inputs
in the repository and copy `kernel-audit.yml` to `.github/workflows/`. External files
must be staged at `audit-inputs/<brief|baseline|candidate>/<filename>` in the checkout. Review artifact access
before enabling uploads. Keep confidential briefs and kernels out of public repositories.
