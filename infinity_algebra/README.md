# Infinity algebra

Start with [the research paper](RESEARCH_PAPER.md), [proofs](THEOREMS.md), [geometry](GEOMETRY.md) or the self-contained [pole atlas](sphere.html). The viewer has no network dependencies. Drag the sphere, vary the clock and phase speed, or inspect the two poles. Use **Same pole · different rates** to compare two paths whose leading logarithmic coefficients differ fourfold. The sliders control F = a t^p + c and G = b t^q + d. Turns are measured from the initial phase d.

## Branch-aware EML search

The [second study](EML_CONTEXTS.md) tests 15,764 trees through four EML nodes with independent inputs. It includes a separation theorem with pair-specific parameters, a logarithm recovery rule and counterexamples for principal branches. Run `bash infinity_algebra/verify_eml.sh` from the repository root to check all three Lean files and the expanded regression suite.

## Local reproduction

From the repository root run

    bash infinity_algebra/reproduce.sh

This runs the Python tests, regenerates discovery.json and balls.json, checks both Lean files, exercises the visualization code with a mock canvas and summarizes the saved timings. To replace results.json and controls.json with fresh reference calls use

    bash infinity_algebra/reproduce.sh --refresh

The saved run used Linux, Python 3.13.15, SymPy 1.14.0, python-flint 0.9.0, Node 26.13.1, Lean 4.19.0 and the repo's already-built mathlib under lean/.lake. No download step is part of the scripts. Use PYTHON_BIN to override ../.venv/bin/python. The benchmarks require POSIX timers. The repository tree import also uses the repo's Python dependencies. For Python tests alone run the following from this directory.

    ../.venv/bin/python -B -m unittest -v

## A separating experiment

Run in a Python shell from this directory with the repo environment.

    from algebra import Lift, t
    from operations import jet, probe
    f, g = Lift(t + 1/t), Lift(t)
    assert jet(f, 0) == jet(g, 0)
    assert probe(f, g, 0) == 0
    assert probe(f, g, 1) == 1

The first probe takes the limit of f/g−1 and the second multiplies by t before taking the limit. In this notation Lift(t) represents exp(t).

## Files and scope

- [Charter](RESEARCH_CHARTER.md), [definitions](DEFINITIONS.md) and [foundations](MATHEMATICAL_FOUNDATIONS.md) specify the domain, clocks, branch and scale conventions.
- algebra.py is the pre-existing prototype. operations.py adds probes, arithmetic and calculus. blocks.py treats finite polynomial exponential sums. discovery.py imports eml.tree for a restricted synchronized search.
- [Benchmark report](BENCHMARK_RESULTS.md) explains the oracle, costs, references and controls. [Experiment log](EXPERIMENT_LOG.md) records failures and limitations.
- [Hypotheses](CONJECTURES.md), [counterexamples](COUNTEREXAMPLES.md), [literature](LITERATURE_REVIEW.md) and [novelty assessment](NOVELTY_ASSESSMENT.md) distinguish what was proved from open questions.
