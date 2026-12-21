# Start here · ExperimentEML

**Working on a commercial problem?** Follow the [commercial workflow](EML-based%20Products/START_HERE.md) from customer brief to benchmark and pilot decision. See the [portfolio review](EML-based%20Products/COMMERCIAL_PORTFOLIO.md) for evidence and priorities.

**New agent prompt** — “Read START_HERE.md and follow it. My task is …”

**Resuming hardware work?** Open the [20 December hardware handoff](docs/research/R1_HARDWARE_HANDOFF.md) for the verified SSB archives, restart commands and release criteria.

| Goal | Start with | Next check |
|---|---|---|
| Build the first test chip | [SKY130 paired design](docs/research/R1_CHIP.md) · `r1-chip` | Both 1×1 layouts passed local checks. Run the selected shuttle flow and multi-corner timing. |
| Compare energy | [Three-format array study](docs/research/R1_ARRAY_ACTIVITY.md) · `r1-array` | Keep the 256-row replay separate from the paired chip. The Log8 versus INT8 ranking reverses. |
| Resume FPGA inference | [Direct32](docs/research/R1_DIRECT32.md) | Resolve [masked FIFO paths](docs/research/r1_direct32/routed_fifo.md), reset, RAM and clock coverage before packaging. |

The repo asks three questions. What can we express and prove with one operation? How can we guess a formula without drawing every possible tree? Which parts of that machinery can help models and hardware?

## Before starting a task

1. Read [AGENTS.md](AGENTS.md) and any instructions for the directory you will change. Read the opening of [README](README.md), the **current** section and newer updates at the top of [HANDOFF](HANDOFF.md), and the [search guide](docs/TOOL_INVENTORY.md). Older handoffs and experiment-specific agent notes are historical context. Follow the dates and check the actual checkout.
2. Establish where you are and what someone else is editing. From the repository root run the following read-only commands. The index needs Git and Python 3.11+ and works without a model, GPU or project dependencies.

```bash
git status --short --branch
git log -1 --oneline
git worktree list
python3 scripts/tool_index.py --coverage
```

3. Search the task terms. Trace **one real path** from a caller through the implementation to a test and saved evidence. Read those files. The example below follows the compiler. Substitute the relevant terms, file and symbol for your task.

```bash
python3 scripts/tool_index.py wavefront FPGA
python3 scripts/tool_index.py --trace eml/compiler_pipeline.py
python3 scripts/tool_index.py --refs compile_and_mine_suite
python3 scripts/tool_index.py --calls
python3 scripts/tool_index.py --feedback compiler
```

4. Before adding a tool, establish what can be reused and what is missing. Check [reviewed routes](docs/TOOL_ROUTES.tsv), [feedback audit](docs/FEEDBACK_AUDIT.md), [corrections](ERRATA.md) and [evidence standards](TRUST_BOUNDARY.md). For compiler or hardware work, follow dispatch through Python, Rust, GPU and RTL as applicable. For feedback work, identify the later decision that actually changes.
5. If search comes up empty, try an alias, search source and reports with `git grep -n -i -e wavefront`, and inspect relevant worktrees separately. The [portable index](docs/TOOL_INDEX.tsv) can include local experiments absent from a fresh clone. Live coverage counts files and documented routes. It cannot tell you what ran. Preserve unrelated changes.

If the user only asks you to onboard, summarize the relevant branches, current evidence and open questions. Wait for a concrete task before editing or launching experiments.

## How the pieces fit

![Three branches from EML to proofs, formula search and models](docs/audit_2026_12_17/branches.svg)

One EML gate computes exp(a) − Log(b). A tree draws every step. A directed acyclic graph (DAG) lets two steps share the same answer. Independent gates at the same depth can run together if the backend supports it. [Architecture audit and model family tree](docs/audit_2026_12_17/README.md) · [Parallelism by backend](docs/audit_2026_12_17/parallel.md)

| Question | Start in the code | Index routes |
|---|---|---|
| How are expressions identified and proved? | [Trees](eml/tree.py), [Gödel IDs](eml/godel.py), [Lean checker](eml/lean_verify.py), [Lean imports](lean/EML.lean) | `foundation`, `proof`, `strategy`, `rulebooks` |
| How can a target be recovered from samples? | [Rank existing trees](eml/rankers.py), [join partial formulas](eml/ir_mitm_decoder.py), [generate candidates](eml/dag_formula_hunter.py) | `ranking`, `mitm`, `generation`, `decoder`, `proposer` |
| Where do models use EML? | [Byte language models](experiments/eml_lm_scaling/models.py), [adaptive memory](experiments/eml_lm_scaling/adaptive_lm.py), [vision](experiments/jepa_2_0/train_ray_alignment.py) | `byte-lm`, `memory`, `vision`, `continuous`, `imported` |
| What executes simultaneously? | [Compiler](eml/compiler_pipeline.py), [native engine](eml-core-rs/src/gpu.rs), [R1 controller](hardware/r1_control/control.sv) | `compiler`, `native`, `treen`, `neon`, `champion`, `r1` |
| Where do applications live? | [Product directory](EML-based%20Products/README.md), [prior comparisons](EXPERIMENT_EML_KILLTEST_REPORT.md) | `quantum`, `bilinear`, `product-certify` |

Use `python3 scripts/tool_index.py --feedback mining-feedback` with a route name from the table or the studies below to see what is produced, who consumes it and what remains open.

## What feeds back today

```mermaid
flowchart TD
    L[Selected Lean proofs] --> R[Check substitutions and domains]
    P[Source programs] --> D[Shared DAG]
    D --> C[Compare original and rewritten graphs]
    R --> C
    C -->|Optional profile| T[CPU or Vulkan timing and key checks]
    T --> S[Select graph]
    C -->|Structural cost only| S
    S --> M[Mine shared pieces]
    M -->|Optional frozen inputs| F[Search for formulas]
    F --> V[Check samples and lower candidate]
    V -. Future proof review .-> L
```

**Research snapshot · 18 December 2026.** These are reproducible studies. Check the latest handoff and live routes before assuming a job is running or a feature is enabled.

- [Verified rewrites](docs/research/VERIFIED_REWRITES.md) · `verified-rewrites` reduced a joint workload from 241 to 214 gates. Depth stayed at 40. Check the exact statement, hypotheses, definedness and axioms before expanding the four-rule allowlist.
- [Device selection](docs/research/HARDWARE_FEEDBACK.md) · `hardware-feedback` rejected a faster Radeon plan when two discovery keys changed. Compare like-for-like batches and verify `backend_used`. [R1 local qualification](docs/research/R1_LOCAL.md) and [board measurements](docs/research/R1_CLOUD.md) cover a specialized workload. Keep simulated cycles, routed timing and physical runs separate.
- [Mining into search](docs/research/MINING_FEEDBACK.md) · `mining-feedback` improved small-budget recovery from 14 to 18 of 32 with synthetic arithmetic. Existing compiler examples added no solves. An open experiment is whether pieces retained across rounds help independent families. Freeze source ancestry and evaluation splits before selection.
- [Infinity algebra](infinity_algebra/README.md) and [universal tokenization](universal_tokenization/HANDOFF.md) have their own records. Check their integration points before assuming the main pipeline consumes them.

## History and mistakes worth remembering

| Period | What changed | Where to look |
|---|---|---|
| Experiments 1–8 | Trees and indexing led to enumeration, inverse search, lower bounds and laws. | [Experiment summaries](README.md#the-experiments-at-a-glance) |
| Experiment 9 onward | Learned ranking, generation and discovery expanded the search. | [Later studies](README.md#what-the-later-studies-added) and [research notes](RESEARCH_AND_DISCOVERY_NOTES.md) |
| December 2026 | Product comparisons, native wavefronts, model scaling and silicon experiments led to the feedback studies above. | [Dated handoffs](HANDOFF.md) and [audit](docs/audit_2026_12_17/README.md) |

Before repeating a failed approach, state what has changed. [Errata E-001 and E-003](ERRATA.md) explain how rounding broke a bound and why a Lie bracket rank cannot stand in for full matrix multiplication. The [corrected comparison](EXPERIMENT_EML_KILLTEST_REPORT.md) found ties after fair quantum gate counting. A sampled match can suggest a formula. A universal theorem needs its own proof, and finding a short formula does not establish minimality.

## Before handing back work

- Run the relevant route's tests and check outputs. Use [project setup](README.md#run-the-project) for dependencies. Report skips, missing artifacts and unmeasured claims. Never infer a device run from a symbol or an enabled flag.
- After source changes, update affected [routes](docs/TOOL_ROUTES.tsv), run `python3 scripts/tool_index.py --write` and inspect the diff for local-only entries. Keep the handoff current when a research decision changes.
- Verify the index and onboarding links with the offline checks below. Summarize what changed, the evidence and the remaining uncertainty.

```bash
python3 scripts/tool_index.py --check
python3 -m unittest discover -s tests -p test_tool_index.py
git diff --check
```
