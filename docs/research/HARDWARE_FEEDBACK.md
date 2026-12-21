# How measured execution changes compilation

18 December 2026 · [Raw timings](rewrite_timings.json) · [Selector](../../eml/hardware_feedback.py) · [Reproduce](../../scripts/profile_rewrites.py)

For 1,024 additions on the local Radeon, the 26-gate plan reduced median native call time by **14.0%**. For the same batch across 15 programs, the smaller graph was faster in all twelve pairs but changed two discovery keys. The compiler kept the original graph for that batch.

```mermaid
flowchart TD
    A[Lower eligible programs together] --> B[Original graph]
    B --> C[Apply Lean-checked rules]
    C -->|No reduction| H[Use original]
    C -->|Reduced graph| D[Run both on the requested device]
    B --> D
    D --> E{Values, phases, flags and keys agree?}
    E -->|No| H
    E -->|Yes| F{Fast enough consistently?}
    F -->|No| H
    F -->|Yes| G[Use reduced graph]
    H --> I[Schedule selected graph and check probes]
    G --> I
    I --> J[Mine selected outputs for shared expressions]
```

## Reproduce

Use the repository environment with pytest, the pinned Lean project, mathlib and the release Rust library built in `eml-core-rs`. The full comparison explicitly requests CPU and Vulkan. It requires an available FP64 Vulkan device.

```bash
python -m scripts.profile_rewrites > /tmp/rewrite_timings.json
python -m pytest -q tests/test_hardware_feedback.py tests/test_verified_rewrites.py tests/test_compiler_pipeline.py tests/test_gpu_engine.py
```

To use the selector in a single compilation, supply the actual discovery probes. Here each result row is one key over seven points.

```python
import numpy as np
from eml.compiler_pipeline import ProfileBatch, compile_algebraic_program
from eml.math_ir import var

x = np.linspace(.2, .4, 7)
batch = ProfileBatch(x, x+.35, x+.94, backend="vulkan", bits=40)
r = compile_algebraic_program(var("x") + var("y"), verified_rewrites=True, profile=batch)
print(r.dag_size, r.rewrite_audit.measurement)
```

The same options work on `compile_and_mine_suite`. Inspect `result["rewrite_audit"]` for the joint decision. The audit keeps accepted steps and rejected steps separate. A plan with no structural improvement skips timing. Without a profile, the existing [structural optimization](VERIFIED_REWRITES.md) remains available. Both options default off.

## Measurements

Each row compares the same outputs and probes on one backend. Times are median microseconds per synchronous native batch call, including Python bridge overhead, native DAG construction, transfers and readback where applicable. They exclude Python tree serialization, proof replay, checking, mining and search. The device was AMD Radeon Graphics (RADV NAVI14). CPU measurements used the native x86-64 CPU path. The input grid matches the example above with the indicated point count. The joint workload is the [15-program regression suite](../../tests/test_compiler_pipeline.py).

| Backend | Points | Workload | Original µs | Candidate µs | Wins / 12 | Selected gates | Decision |
|---|---:|---|---:|---:|---:|---:|---|
| cpu_soa | 7 | joint | 656.0 | 621.6 | 12 | 214 | faster |
| cpu_soa | 7 | add | 255.8 | 250.3 | 9 | 30 | insufficient speedup |
| cpu_soa | 7 | nested | 228.5 | 220.7 | 10 | 5 | insufficient speedup |
| cpu_soa | 1024 | joint | 5089.2 | 4707.5 | 10 | 241 | discovery keys changed |
| cpu_soa | 1024 | add | 690.1 | 623.6 | 12 | 26 | faster |
| cpu_soa | 1024 | nested | 351.2 | 287.1 | 9 | 5 | discovery keys changed |
| vulkan | 7 | joint | 1714.8 | 1680.5 | 9 | 241 | insufficient speedup |
| vulkan | 7 | add | 777.7 | 682.2 | 12 | 26 | faster |
| vulkan | 7 | nested | 384.5 | 238.2 | 12 | 1 | faster |
| vulkan | 1024 | joint | 5963.2 | 5523.4 | 12 | 241 | discovery keys changed |
| vulkan | 1024 | add | 1332.2 | 1145.2 | 12 | 26 | faster |
| vulkan | 1024 | nested | 487.9 | 322.9 | 12 | 5 | discovery keys changed |

## Decision and limits

- The native engine rebuilds its own wavefronts from prefix bytes. Every call must report the expected backend ID (Vulkan 2 or CPU 3), gate count, depth and maximum width. A discrepancy or unstable repeated result raises an error. This checks aggregate statistics, without comparing individual wave assignments.
- Warm both plans once, then alternate which runs first. The candidate needs at least 5% lower median time and wins in at least 75% of pairs. These are conservative defaults for this experiment. Timing noise, other workloads and device state can change the outcome.
- Check finite outputs, reject bad-value flags, preserve all flags including ambiguous cuts, compare phase tags exactly and values within absolute and relative tolerances of 1e-12. Matching ambiguous flags carry no guarantee that the branch is resolved. The selector also compares [discovery keys](../../eml/keys.py) at the configured precision. Tiny differences near a rounding boundary can split a deduplication group. Different grids, precisions or grouping of points require a fresh comparison.
- This decision applies to the measured batch. The compiler returns the selected graph for downstream use and feeds it directly into suite mining. No global policy, training set, FPGA schedule or R1 execution path is changed. Profiling costs extra calls, so reuse selected outputs across repeated evaluations. The measurements do not establish end-to-end discovery speed, device memory savings or superiority over a different backend.
