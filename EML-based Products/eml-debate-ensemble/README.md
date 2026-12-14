# `eml-debate-ensemble` — Multi-Agent Adversarial Counterargument & Rung-5 Falsification-Weighted Ensemble Engine

Executable engine for AI-vs-AI adversarial counterargumentation, Rung-5 falsification-weighted adjudication, 256-bit `flint.arb` oracle verification, regime-gated residual-corrected function ensembles, and multi-hardware chip architecture Pareto routing.

Strictly follows [`../../TRUST_BOUNDARY.md`](../../TRUST_BOUNDARY.md) (**evidence first, claims second**): unverified prose consensus never outranks a single reproducible mathematical, physical, or interval-arithmetic counterexample.

---

## 1. Mathematical Core: Why Rung-5 Beats Naive Majority Voting

Naive consensus / majority voting fails under **correlated hallucination** (e.g., $K-1$ unverified models sharing a hidden Padé pole or branch-cut bug outvoting $1$ verified model).

The adjudicator uses a caller-supplied `verify_witness(proposal, claim)` to obtain the current defect, applicable tolerance, and evidence grade. The numerical ensemble replays the target on the submitted input and compares it with the configured oracle. An Arb witness must have a *lower* error bound above tolerance to falsify a claim. Repair credit requires a replay of the repaired implementation. Submitted flags, grades and defect values confer no voting weight by themselves.

Within each challenger family, the strongest verified penalty counts once. Within each proposing family, proposals share one vote budget. The naive baseline still counts individual agents. Diversity accounting assumes the caller supplies reliable family identities.

The CLI archives submitted counterarguments and independently replays matching built-in hardware workload predicates. Unmatched or prose-only records remain unconfirmed. Missing performance metrics exclude a profile from routing. The CLI lists malformed files in `skipped_files`.

Prediction selects one expert at a time. The primary, residual correction and fallback must pass runtime checks. At the switch and its immediate floating-point neighbors an additional oracle check bounds discontinuity. Exhausting all admissible experts raises `FloatingPointError`. Calibration envelopes are empirical, and modeled prediction costs exclude runtime verification overhead.

---

## 2. Package Contents

| File | Purpose |
| :--- | :--- |
| [`debate_engine.py`](debate_engine.py) | `AgentProposal`, `CounterArgument`, `DebateLedger`, `adjudicate_debate`, 256-bit `flint.arb` oracle utilities, `FalsificationEnsembleModel`, `HardwareParetoRouter`, and CLI JSON ingestion |
| [`benchmark_debate_ensemble.py`](benchmark_debate_ensemble.py) | 3 out-of-the-box adversarial multi-agent ensemble benchmarks emitting [`debate_ensemble_report.json`](debate_ensemble_report.json) |
| [`hardware_profile.json`](hardware_profile.json) | **Proposal E**: *Event-Driven Log-Time Neuromorphic Spike + Digital Arb-Microcode Hybrid* hardware profile |
| [`debates/`](debates/) | Drop-in JSON directory for live Round-2 (`round2_audit_*.json`) and Round-3 (`round3_chip_debate_*.json`) multi-agent debate artifacts (pre-seeded with working examples) |
| [`test_debate_ensemble.py`](test_debate_ensemble.py) | Regression tests verifying Rung-5 vetoes, 256-bit Arb checks, regime-gated ensembles, Pareto routing, and CLI ingestion |

---

## 3. Verified Benchmark Results (`debate_ensemble_report.json`)

The benchmark compares numerical predictions against 256-bit Arb on finite grids and evaluates hardware routing using analytical profiles.

| Benchmark | Epistemic Grade | Baseline / Standalone | `eml-debate-ensemble` Result |
| :--- | :--- | :--- | :--- |
| **1. Correlated-Hallucination Pole Trap** (`softplus` on `[-4, 4]`, 4 pole-trapped Padé vs 2 guarded EML/Arb) | `CERTIFIED_ARB_256B` | Naive Mean $L_\infty = 8.50 \times 10^{5}$; Naive Majority Median $L_\infty = 8.00 \times 10^{5}$ | **`FalsificationEnsembleModel` $L_\infty = 2.22 \times 10^{-16}$** (hard-vetoes all 4 correlated pole-trapped models) |
| **2. Stiff 8-Decade Physical Law** ($x \in [10^{-4}, 10^{4}]$, Boltzmann + Hill + Log saturation) | `CERTIFIED_ARB_256B` | Best Standalone $L_\infty = 1.23 \times 10^{-6}$ (cost `14.0`, Pareto area `680.24`) | **`FalsificationEnsembleModel` $L_\infty = 6.94 \times 10^{-9}$** (**177× lower error** than every constituent, lower mean cost `10.88`, strictly higher Pareto area) |
| **3. Multi-Substrate Hardware Pareto Router** (Proposals A–D + Proposal E `hardware_profile.json`) | `ANALYTICAL_HARDWARE_MODEL` | Standalone feasibility coverage `0%–80%` (`Proposal E = 80%`) | **`HETEROGENEOUS_ENSEMBLE_ROUTER`: `100.0%` feasibility coverage**, `0` violations, mean EDP `683.50 pJ·ns`, on Pareto frontier |

---

## 4. Usage

### Run Benchmarks
```bash
../../.venv/bin/python benchmark_debate_ensemble.py
```

### Run CLI on Live Multi-Agent `debates/` Directory (Round 2 & Round 3)
Drop any `round2_audit_*.json`, `round3_chip_debate_*.json`, or `hardware_profile*.json` files into `debates/` and run:
```bash
../../.venv/bin/python debate_engine.py --debates-dir debates/ --out ensemble_verdict.json
```

### Run Pytest Suite
```bash
../../.venv/bin/pytest -v test_debate_ensemble.py
```
