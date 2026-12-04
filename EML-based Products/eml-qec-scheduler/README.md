# `eml-qec-scheduler` — Dropout-Aware Surface Code Verifier & Stim/PyMatching Compiler

**Epistemic Grades (`TRUST_BOUNDARY.md`):**
- Hook-error & stabilizer verification: `VERIFIED_EXACT_CLIFFORD`
- Multi-round full `X+Z` circuit-level depolarizing noise benchmark: `STIM_PYMATCHING_CIRCUIT_NOISE` (`stim==1.16.0`, `pymatching==2.4.0`, 10,000 shots/distance)

## Verified Stim + PyMatching Benchmark (`qec_benchmark_results.json`)
Full multi-round (`rounds = d`) circuit-level depolarizing noise (`DEPOLARIZE2(p)`, `DEPOLARIZE1(0.1p)`, `X_ERROR(0.5p)` reset/readout) comparing **Naive** vs **Orthogonal Staggered** (`X: [NW, SW, NE, SE]`, `Z: [NW, NE, SW, SE]`) CZ schedules:

| Physical Noise $p$ | Distance $d$ (Qubits, Rounds) | Staggered $p_L$ | Naive $p_L$ | Improvement |
| :---: | :---: | :---: | :---: | :---: |
| `0.001` | `d=3` (17q, 3r) | `0.0005` | `0.0077` | **15.4×** |
| `0.001` | `d=5` (49q, 5r) | `0.0001` | `0.0009` | **9.0×** |
| `0.001` | `d=7` (97q/105q, 7r) | `0.0000` | `0.0000` | — |
| `0.002` | `d=3` (17q, 3r) | `0.0014` | `0.0171` | **12.2×** |
| `0.002` | `d=5` (49q, 5r) | `0.0001` | `0.0034` | **34.0×** (`Λ=14.0×`) |
| `0.002` | `d=7` (97q/105q, 7r) | **`0.0000`** | `0.0010` | **0 / 10k errors** |
| `0.003` | `d=3` (17q, 3r) | `0.0029` | `0.0261` | **9.0×** |
| `0.003` | `d=5` (49q, 5r) | `0.0013` | `0.0065` | **5.0×** |
| `0.003` | `d=7` (97q/105q, 7r) | **`0.0003`** | `0.0026` | **8.7×** (`Λ(5→7)=4.33×`) |
| `0.002` | `d=7` **with dead `q24` dropout** | `0.0067` | — | Verified DEM + MWPM |

## Included Artifacts
- `qec_scheduler.py` — Dropout-aware surface code auditor, Stim circuit generator & PyMatching benchmark.
- `surface_code_d3_staggered.stim` & `surface_code_d7_105q_staggered.stim` — Ready-to-run Stim circuits.
- `qec_benchmark_results.json` — Full structured results.

## Quick Start
```bash
python qec_scheduler.py
```
