---
name: multi-agent-debate-ensemble
description: >-
  Orchestrate structured multi-model adversarial debates, cross-model code audits,
  counterexample/kill-test falsification, and falsification-weighted ensemble
  synthesis across heterogeneous coding agents (Claude, Codex, Gemini Neon) via hc.
  Use whenever asked to make AI agents debate, counter-argue, cross-verify across
  models, synthesize an ensemble prototype, or adjudicate hardware/architecture designs.
---

# Multi-Agent Adversarial Debate & Falsification-Weighted Ensemble Skill

## Core Principle: Why Naive Majority Voting Fails (Rung-4 vs. Rung-5)

Naive LLM "consensus" or majority voting suffers from correlated hallucination (Eigen's Epistemic Error Catastrophe: $\mu_{\text{crit}} = \frac{\ln \sigma}{L}$). Five unverified prose arguments NEVER outrank **one reproducible mathematical, physical, or executable counterexample**.

This skill enforces **Falsification-Weighted Adversarial Ensemble Synthesis**:
1. **Heterogeneous Model Diversity**: Pair distinct model families (e.g., 2 Claude + 2 Codex + 2 Gemini Neon) in persistent `hc` YOLO terminals so architectural blind spots do not correlate.
2. **Executable Claims Only**: Every proposal (algorithm, circuit, physical model, or chip architecture) must ship with an **executable quantitative model** (Python/C99/SPICE-MNA/Arb/Lean) producing measurable metrics, never prose alone.
3. **Cross-Family Adversarial Counterarguments**: Every model audits a *different* model family's artifact and must attempt to **falsify** it using:
   - Boundary / pole / branch-cut probes (Gate-0 `ln(0)`, overflow, dynamic-range collapse),
   - Physical conservation & non-ideality laws (thermal noise $k_B T$, mismatch $\sigma$, ADC/DAC conversion wall, energy-delay product, memory bandwidth),
   - High-precision interval/reference checks (`flint.arb`, 110-digit `mpmath`, or `gcc -O2 -Werror` differential tests).
4. **Ensemble Synthesis Over Winner-Take-All**: After falsification prunes invalid regimes, combine surviving models into a **regime-gated or residual-correcting ensemble prototype** (e.g., fast low-power analog/heuristic proposer + high-precision digital/interval verifier) and prove on held-out workloads that the ensemble Pareto-dominates or strictly improves worst-case error over individual members.

---

## Standard 4-Round Orchestration Protocol (`hc`)

### Round 0 — Launch Heterogeneous YOLO Panel
From coordinator terminal `$HC_TERMINAL_ID`:
```bash
# 2 Claude YOLO workers
hc run --bg --name claude-1 --cwd "$PWD" claude --dangerously-skip-permissions
hc run --bg --name claude-2 --cwd "$PWD" claude --dangerously-skip-permissions

# 2 Codex YOLO workers (reuse live idle workers or launch fresh)
hc run --bg --name codex-1 --cwd "$PWD" codex --no-daemon --dangerously-bypass-approvals-and-sandbox
hc run --bg --name codex-2 --cwd "$PWD" codex --no-daemon --dangerously-bypass-approvals-and-sandbox

# 2 Gemini Neon YOLO workers
hc run --bg --name neon-1 --cwd "$PWD" agy --model gemini-4-neon-medium --dangerously-skip-permissions
hc run --bg --name neon-2 --cwd "$PWD" agy --model gemini-4-neon-medium --dangerously-skip-permissions
```
- **Rule**: Write long prompts to scratch `.txt` files (avoid shell backtick expansion!) and pass disjoint file ownership to each worker so parallel builds never collide. Each worker notifies `$HC_TERMINAL_ID` via `hc send <parent> '<task> DONE'`.

### Round 1 — Parallel Constructive Build / Position Papers
Each agent builds its assigned executable module/prototype + quantitative JSON report + `pytest` suite. Every claim must carry an explicit epistemic grade (`PROVED_LEAN4`, `CERTIFIED_ARB_256B`, `BOUNDED_FINITE_CHECK`, `EMPIRICAL_BENCHMARK`, or `ANALYTICAL_HARDWARE_MODEL`).

### Round 2 — Cross-Model Adversarial Audit & Fix (`Family A -> Family B`)
Rotate assignments so **no model family reviews itself**:
- `Claude -> Gemini Neon & Codex`
- `Codex -> Gemini Neon & Claude`
- `Gemini Neon -> Claude & Codex`

Each reviewer must:
1. Read the target code, equations, and tests cold.
2. Construct at least **one adversarial counterexample or stress test** (thermal drift, ill-conditioned input, noise floor, ADC quantization wall, hidden pole, or overclaimed grade).
3. Fix any real bug or silent failure in the target code, add a regression test, and emit a structured JSON critique record:
```json
{
  "round": 2,
  "auditor_agent": "codex-2",
  "auditor_model_family": "codex",
  "target_product": "eml-translinear-analog",
  "target_author_family": "claude",
  "counterarguments": [
    {
      "id": "CA-1",
      "claim_attacked": "...",
      "executable_witness": "...",
      "measured_defect_before": 0.142,
      "measured_defect_after_fix": 0.00031,
      "verdict": "FALSIFIED_AND_FIXED | SURVIVED_STRESS_TEST | SCOPE_NARROWED"
    }
  ]
}
```

### Round 3 — Multi-Turn Counterargument & Rebuttal Debate (Architecture / Design Decisions)
When debating an open engineering question (e.g., **optimal chip architecture**):
1. **Opening Theses**: All 6 agents write quantitative position JSONs scoring candidate architectures across identical workloads (Energy/op `pJ`, Latency `ns/us`, Effective Precision `ENOB`, Dynamic Range `dB`, Area/BOM, Verification Guarantee).
2. **Adversarial Rebuttals**: Every agent reads all 6 theses and submits quantitative counterarguments attacking hidden walls (ADC/DAC power wall, $V_T = k_B T/q$ cascade drift, dynamic-range saturation of nested `exp(exp(x))`, optical E-O-E conversion loss, LUT SRAM bandwidth).
3. **Ensemble Adjudication (`eml-debate-ensemble`)**: Feed all theses + executable counterargument witnesses into `EML-based Products/eml-debate-ensemble/debate_engine.py` to compute:
   - Falsification-penalized credibility scores,
   - Workload-to-hardware routing table (which physical substrate wins at which `(ENOB, power, latency)` corner),
   - Working heterogeneous **Ensemble Architecture Prototype** combining the surviving components.
