# From a proved law to fewer gates

[Hardware feedback](HARDWARE_FEEDBACK.md) · Pass a representative probe batch to compare both DAGs on CPU or Vulkan before mining.

18 December 2026 · [Compiler](../../eml/compiler_pipeline.py) · [Pass](../../eml/verified_rewrites.py) · [Tests](../../tests/test_verified_rewrites.py)

A law can tell us that two recipes give the same answer. Lean checks that both recipes also work on exactly the same inputs. The compiler then counts how much work the whole kitchen saves, including ingredients already prepared for another dish.

```mermaid
flowchart TD
  A[Seed and learned law books] --> C[Build statements from exact tree bytes]
  B[Selected Lean proofs] --> D[Replay proofs and check both domains under substitution]
  C --> D
  D -->|Failure or unexpected axiom| F[Stop opt-in compilation]
  D -->|Pass| G[Match rules on shared gates]
  H[Lower all eligible output ports] --> G
  G --> I{Fewer distinct gates and no extra levels?}
  I -->|Best improvement| J[Record theorem and costs, update shared graph]
  J -->|Budget remains| G
  J -->|Budget exhausted| K[Schedule and run enabled probes]
  I -->|No improvement| K
  K --> L[Return receipts and mine suite outputs]
```

## Run locally

Use the project Python environment, the pinned Lean toolchain and Lake with mathlib available. Suite mining also needs the native miner. The default path never launches Lean. From the repository root run

```python
from eml import math_ir as ir
from eml.compiler_pipeline import compile_algebraic_program

x, y = ir.var("x"), ir.var("y")
receipt = compile_algebraic_program(x + y, verified_rewrites=True)
print(receipt.rewrite_audit.steps, receipt.schedule)
```

For multiple programs use `compile_and_mine_suite(programs, verified_rewrites=True)`. Read `result["rewrite_audit"]` for the joint trace. Individual suite receipts describe the final ports and have no independent rewrite trace. A program may cost more in isolation when it shares work with another. Existing candidate-law audits remain independent and cannot install a rule.

## Reproduce the comparison

```bash
python -m pytest -qs tests/test_verified_rewrites.py tests/test_compiler_pipeline.py::test_verified_joint_workload
```

Check for skips if Lean is unavailable. The [workload](../../tests/test_compiler_pipeline.py) combines the seven existing compiler examples with eight scalar cases. Rows above the joint result measure each program separately. All default probes ran without exclusions on this workload.

| Program | Gates before → after | Levels before → after |
|---|---:|---:|
| Phase | 33 → 33 | 26 → 26 |
| Boost | 33 → 33 | 22 → 22 |
| Dual jet | 46 → 42 | 30 → 26 |
| Spinor | 36 → 36 | 25 → 25 |
| Quaternion pair | 56 → 56 | 25 → 25 |
| Rotor | 38 → 38 | 22 → 22 |
| Tropical max | 51 → 43 | 32 → 24 |
| Addition | 30 → 26 | 18 → 14 |
| Subtraction | 38 → 34 | 30 → 26 |
| Multiplication | 8 → 8 | 8 → 8 |
| Division | 8 → 8 | 6 → 6 |
| Square root | 32 → 28 | 19 → 15 |
| Sine | 60 → 60 | 40 → 40 |
| Cosine | 57 → 57 | 36 → 36 |
| Nested exp and log inside EML | 5 → 1 | 5 → 1 |
| **All outputs shared** | **241 → 214** | **40 → 40** |

All seven accepted joint steps used `EML.Laws.law_9`. The other three rules helped only in dedicated fixtures. Peak width stayed at 10. Mean gates per level fell from 6.025 to 5.35. The joint graph does 11.2% fewer distinct gate evaluations. No device dispatch, wall time, memory improvement or speedup is established. Measure both schedules on the same backend and input batches before enabling by default.

## What is trusted

- The allowlist selects four rules. The pass replays their generated declarations from the repository against `EML.Laws.Basic` and `EML.Substitution`. It checks equality on the defined domain and equivalence of definedness for arbitrary tree substitutions and environments. Only standard axioms from `eml.lean_verify.ALLOWED_AXIOMS` are permitted. A missing proof, invalid template, timeout or ambiguous axiom report stops the pass. Keep the local Lean project and its dependencies trusted.
- Receipts include SHA-256 fingerprints of the generated Lean file and local Lean sources plus build configuration. Successful checks are cached in memory by source and dependency fingerprint. The proof covers the rules. Python matching, graph replacement, existing lowering, numerical limits and hardware still require separate checks. `receipt.verified` retains its numerical probe meaning.
- The optimizer considers at most 128 matching trials, skips trivial patterns and accepts only strict joint savings without raising maximum depth. This is a bounded search. The accepted graph feeds subsequent matches. Adding a theorem requires review of the allowlist, proof replay and tests. The law books remain unchanged.
- Dedicated fixtures exercise `law_9`, the stale conjecture entry `CrackedLaws.law_17` (11 → 6 shared gates), and the learned `proposed_law_23` and `proposed_law_43` in reverse (8 → 7 and 8 → 6). The two learned fixtures exceed numerical limits at the usual probes, so their separate tests compare at x = y = 2 with 100 decimal digits. The negative control `CrackedLaws.law_10` fails the stronger domain obligation.
