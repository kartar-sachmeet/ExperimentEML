# Handoff

Start with [paper](RESEARCH_PAPER.md), [all results](BENCHMARK_RESULTS.md), [experiment protocol](EXPERIMENT_LOG.md), [hypotheses](CONJECTURES.md) and [viewer](index.html). The [complete directive](DIRECTIVE.md) and [scope](RESEARCH_CHARTER.md) are preserved. This folder is isolated. No active hardware, parent files, cloud resources or published artifacts changed by this study.

## Reproduce from the repository root

```bash
bash universal_tokenization/reproduce.sh
bash universal_tokenization/reproduce.sh --full
```

Use the first command for the NumPy experiments, generated results and data.js, eight unittest cases and Node viewer logic. The second repeats them and adds Lean, checkpoint tests and the standalone RTL probe. Tested with the repository Python 3.13 venv, NumPy 2.5.3, CPU Torch, Node, Lean 4.19.0 and Verilator 5.054. PYTHON and LEAN may override the default executable paths. BLAS and OpenMP threads are limited to one. Timings vary. Exact tied ranks or nearly degenerate PCA directions can vary by numerical library. Read results.json for per-seed outputs and integration.json for the checkpoint probe. Open index.html with data.js and viewer.js beside it. No service or network is needed by the viewer. Node checks the event logic against a recording canvas. The local Herdr view rendered successfully and the wrong-match control was exercised without console errors. Audible playback was not independently checked.

Full mode needs the existing experiments/jepa_2_0/results/{eml_360_jepa_c_student.pt,vjepa_ema.pt}, /tmp/eml-r1/{model.safetensors,tokenizer.json}, tokenizers and safetensors (also searched under /tmp/eml-qwen/lib). Temporary dependencies are not guaranteed on another machine. No model download is attempted. rtl.sh uses system Verilator or installs the pinned simulator with uv inside ignored .work. C++ and make are required. The test outputs a Python-matched digest in rtl_result.txt. It never builds the campaign. Regeneration replaces module-local outputs. The optional checkpoint probe uses only one seed.

## Review order and roadmap

1. Inspect [Lean](Alignment.lean), [foundations](MATHEMATICAL_FOUNDATIONS.md), [alignment](ALIGNMENT_THEORY.md), [counterexamples](COUNTEREXAMPLES.md) and [evidence index](THEOREMS.md). Recheck raw equivalence classes and no-ID controls before judging retrieval. The 50% result is a ceiling for identical still pairs, not a universal performance target.
2. Freeze a new, independently varied renderer with grayscale, occlusion, jitter, different shape families and paraphrased programs. Keep matched 8/32/64/192-pair prefixes and charge preprocessing. Decide using shared-factor error and exact retrieval together. The current descriptor was designed after seeing failures.
3. Compare the trained small JEPA encoder, full frozen V-JEPA features and local measurements over those folds. Test pooled versus ordered language targets, masked cross-view prediction, layer drift and mismatched teachers. Require evidence beyond a single block before scaling. Add genuinely synchronized motion and sound with action-conditioned future prediction.
4. Only after a robust result, follow the [private fixture plan](HARDWARE_COMPATIBILITY.md). Preserve the active design. Measure integer layer parity, load overhead, KV pressure and scheduling. Avoid interpreting the address probe as an executor test.

For the review context see [repository audit](REPOSITORY_AUDIT.md), [token design](TOKEN_SPECIFICATION.md), [EML mapping](EML_INTEGRATION.md), [literature](LITERATURE_REVIEW.md) and [novelty assessment](NOVELTY_ASSESSMENT.md). Independent review remains with the requester.
