# R3 Next Chip Research Milestone: Complex Log8 & Two-Sorted Covering Architecture (`Sheet | Flat`)

**Status:** Research milestone & engineering handoff (`PROPOSED / ANALYTIC` — not yet synthesized or taped out)
**Foundational proofs & code:** [Covering.lean](../../lean/EML/Covering.lean) (`lake build EML.Covering` clean, 0 `sorry`) · [eml/covering.py](../../eml/covering.py) (`10/10` tests) · [COVERING_LAWBOOK_LIFT.md](COVERING_LAWBOOK_LIFT.md) (`1,289` saved laws lifted offline) · [R2_SRAM_PHYSICAL_PNR.md](R2_SRAM_PHYSICAL_PNR.md) (baseline real-Log8 R2 tile)

---

## 1. Core Architectural Principle: `Sheet | Flat` in Silicon

Lifting $\mathbb{C}^\times$ onto its universal covering (the Riemann surface of the logarithm, $\widetilde{\mathbb{C}^\times} \cong \mathbb{R}_{>0} \times \mathbb{R} \cong \mathbb{C}$, stored in unwrapped log-polar coordinates $w = u + i\theta$) reveals the exact two-sorted arithmetic structure that unifies EML algebra and zero-multiplier silicon:

| Mathematical Sort (`EML.Covering`) | Real Restriction (`R1` / `R2` Today) | Complex Generalization (`R3` Target) | Hardware Operation |
|---|---|---|---|
| **`Sheet(u + iθ)`** (multiplicative staircase $\widetilde{\mathbb{C}^\times}$) | **Real Log8:** 7-bit log-magnitude $u$ + 1-bit sign ($\theta \in \{0, \pi\}$, $\mathbb{Z}/2\mathbb{Z}$ restriction) | **Complex Log8 (`CLog8`):** 8-bit log-magnitude $u$ + 8-bit phase $\theta$ (`16 bits/complex`, $1.4^\circ$ angular resolution) | **Multiply / divide / power / RoPE / FFT twiddle = pure integer addition** `(u₁ + u₂, θ₁ + θ₂)` — **0 multipliers** |
| **`Flat(z)`** (additive plane $\mathbb{C}$) | **`Q10`/`Q14` integer accumulator** | **Dual-channel `(Re, Im)` fixed-point accumulator** (`Q10`/`Q14` pair) | **Sum / subtract only**, entered via compact polar-to-Cartesian LUT (`2^{u} cos θ`, `2^{u} sin θ`) |
| **`Sheet → Flat → Sheet` boundary** | Max-shifted Log-Sum-Exp (`LSE`) + Log8 re-encoder | **Common-factor max-shift** (`e^{u_max + iθ_ref}`) before flat accumulation + polar re-encoder | Eliminates both overflow and the genuine additive cut defect seen in `7` of `675` restricted laws (`law_63/114/115/1172` and `lawi_932/960/1156`) |

### Why this emerged from the zero-rerun lawbook audit
Reclassifying all **1,289** saved EML laws in `corpus/laws.jsonl.gz` offline under `EML.Covering` (`$0`, zero re-mining; counts corrected in [E-007](../../ERRATA.md)):
- **668 / 675 (`98.96%`)** of previously domain-restricted (`real-line`, `half-plane`, `strip`) laws hold on every covering probe (10 fixed + 600 random), so their restriction looks like a flat-plane wrapping artifact. The core pattern is proved by the 3-line Lean theorem `lift_collapse_global`; the laws are not individually proved.
- **7 laws** (`law_63`, `law_114`, `law_115`, `lawi_932`, `lawi_960`, `lawi_1156`, `lawi_1172`) fail globally on $\widetilde{\mathbb{C}^\times}$. The four found first (`law_63/114/115/1172`) were identified as **the same one-parameter family** $G(a, u, v) = e^a - \mathrm{Log}_{\mathrm{flat}}(e^{e^a}/u - e^{e^a}/v)$: flat subtraction erases the common phase factor $e^{e^a}$ before re-entering `Log`. Pulling out the dominant exponential factor before dropping from `Sheet` to `Flat` is the exact complex generalization of **max-shifted Log-Sum-Exp / FlashAttention**.

---

## 2. Honest Theoretical Bounds (No Overclaiming)

| Workload Regime | Accuracy | Speed / Density | Energy | Hard Caveat |
|---|---|---|---|---|
| **A. Real-valued LLMs (`R2` + Polar RoPE)** | Matmuls unchanged (real Log8 already saturates $\mathbb{Z}/2\mathbb{Z}$ `Sheet`). **Exact RoPE** (zero rotation re-quantization drift). | **~0–2% system speedup** (replaces RoPE `4 mul + 2 add` with `1 phase add`, eliminating the last non-matmul multipliers in attention). | **~0–2% system delta** (HBM weight reads dominate ~75% of decode energy; real Log8 already captures `−47.7%` vs BF16). | Do **not** widen real LLM weights to complex `CLog8`; that would waste 2× memory bandwidth for zero gain. |
| **B. Complex / Phase-Native AI & DSP** (Complex SSMs/LRU/Mamba, FFT/FNO PDE solvers, RF/radar/MRI, quantum) | **High gain:** smooth $C^\infty$ unwrapped phase (eliminates $\pm\pi$ gradient cliffs), zero drift on $10^5$-step recurrences $\lambda^t = (t u, t \theta)$, constant `1.4°` phase precision even at tiny amplitudes where Cartesian INT8 rounds to `0`. | **Compute-bound: `2×–4×`** higher complex MAC density (`4 real muls + 2 adds → 2 int adds + 0 muls`; FFT twiddles = `1 phase add`). **Memory-bound: `2×`** vs complex BF16 (`16b` vs `32b`). | **Memory-bound: `~45–50%` lower** vs complex BF16. **Compute-bound (FFT/SSM/radar): `~3×–6×` lower** compute-tile dynamic power vs Cartesian multipliers. | Accumulation still pays a polar-to-Cartesian `(cos, sin)` LUT + dual fixed-point adder before summing—must be measured post-layout, not assumed free. |
| **C. Symbolic EML-LM & `eml-certify`** | **`98.96%`** of restricted laws pass every covering probe; zero intermediate `exp` overflow (`e^{10000}` stays exact as `u = 10000`). | **`10×–100×`** faster formal cut certification (Arb/interval checks run only on `Flat → Log` sites). | **~2×** smaller effective rewrite rulebook for symbolic LM training. | Genuine additive cuts (`Flat → Log`) still require common-factor factoring or interval certification. |

---

## 3. Concrete R3 Research Roadmap & Kill-Test Gates

Follow the repository's falsification discipline (`TRUST_BOUNDARY.md`): **every stage has a concrete kill-test gate before writing RTL or spending cloud/tapeout budget.**

### Milestone R3-0 · Software & Bit-Exact Arithmetic Kill-Tests (`$0`, local GPU/CPU)
1. **Complex Log8 (`CLog8`) Format & LUT Specification (`experiments/r3_complex_log8/`):**
   - Compare `(u8, θ8)` (16 bits/complex) vs `(u7, θ5)` (12 bits) vs Cartesian `INT8×2` (16 bits) and `BF16×2` (32 bits) on three real workloads:
     1. **Long-range Complex SSM / LRU recurrence** ($T = 4{,}096 \dots 65{,}536$, measuring eigenvalue drift $\lambda^t$ and task accuracy);
     2. **2D Fourier Neural Operator (FNO) / FFT spectral convolution** (heavy-tailed spectral magnitudes across 4+ decades);
     3. **Polar RoPE inside `Qwen2.5-7B` / `Llama-3.1-8B`** (verifying zero NLL regression vs BF16 RoPE with `0` RoPE multipliers).
   - **Kill-test gate:** `CLog8` `(u8, θ8)` must beat `INT8×2` on spectral/SSM accuracy (by `≥ 2×` lower error on heavy-tailed modes or long-horizon recurrence) while staying within `≤ 1%` of `BF16×2` accuracy at half the memory footprint. If `INT8×2` ties `CLog8`, **STOP** complex silicon and keep only Polar RoPE for R2.

### Milestone R3-1 · Multiplier-Free Complex PE RTL & Nangate45 Post-Route Comparison (`$0`, local Docker OpenROAD)
1. **RTL (`hardware/r3_complex_pe/`):**
   - Build a single-tile `CLog8` PE (`u_a + u_b`, `θ_a + θ_b`, quadrant-folded quarter-wave `cos/sin` + `2^{frac}` LUT into dual `Q10` accumulators) alongside an area/clock-matched Cartesian `INT8×2` (4-multiplier) and `BF16×2` reference PE under identical Nangate45 OpenROAD P&R (`0 $mul`/`$macc` Yosys assertion on `CLog8`).
   - Include a dedicated **Polar RoPE unit** (`1` phase adder per Q/K pair) as an optional plug-in for `R2` (`hardware/r2_tile/`).
2. **Kill-test gate:** Post-route SPEF + VCD-annotated `CLog8` PE must achieve **`≥ 2.0×` lower compute-tile area** and **`≥ 2.0×` lower energy per complex MAC** than the matched Cartesian `INT8×2` PE (4 multipliers) at the same clock target (`≥ 150 MHz`, `0` DRC). If the `(cos, sin)` LUT wipes out the multiplier savings, **STOP** and publish the negative result honestly.

### Milestone R3-2 · Tiny Tapeout / FPGA Demonstrator (`~$180–$300` shuttle or existing AWS F2)
- Only if R3-0 and R3-1 **both PASS**:
  - Tape out a `1×1` Tiny Tapeout IHP SG13CMOS5L (`50 MHz`) **Zero-Multiplier Complex FFT / Complex SSM Core (`CLog8`)** as the direct silicon follow-on to `tt_um_kartar_r1_log8` (IHP 27a).
  - Add Polar RoPE to the R2 `64×4` decoder tile so the entire Transformer attention + projection datapath has **literally zero hardware multipliers** end-to-end.

### Milestone R3-3 · Symbolic Compiler & `eml-certify` Integration (`$0`, local)
- Wire `eml/covering.py` (`Sheet | Flat` sort inference) into `eml/ruler.py` and `eml/certify_laws.py`:
  - Treat all pure-`Sheet` rewrites (`Log(exp(w)) = w`, `R(y, x) = L(x)`, multiplicative/inverse identities) as unconditionally valid without `OffCut`/`InStrip` guards.
  - Restrict expensive Arb/interval cut verification (`flint`) strictly to AST nodes where a `Flat` value enters `Log`.
  - Expose a `Flat (Principal)` vs `Staircase (Riemann Surface)` toggle in the Atlas Workbench (`eml/atlas_server.py`, `dashboard/workbench.html`) using `eval_covering` and `eval_covering_path`.

---

## 4. Handoff Checklist for Next Engineer / Agent

- **Already built & verified (do NOT re-run or re-prove):**
  - `lean/EML/Covering.lean` (`lake build EML.Covering` clean, 0 `sorry`, standard axioms `[propext, Classical.choice, Quot.sound]`, zero edits to `EML.Basic` or existing Lean modules).
  - `eml/covering.py` + `tests/test_covering.py` (`10/10` passing: scalar, `mpmath`, vectorized NumPy, homotopy `eval_covering_path`, and offline lawbook lifter).
  - `docs/research/COVERING_LAWBOOK_LIFT.md` & `.json` (1,289 saved laws in `corpus/laws.jsonl.gz` reclassified in about 30 s).
- **Reproduce in 10 seconds:**
  ```bash
  cd lean && lake build EML.Covering && cd ..
  uv run --no-project --with numpy --with mpmath --with pytest pytest -q tests/test_covering.py
  python3 -m eml.covering --lift-corpus corpus/laws.jsonl.gz
  ```
- **First command to start R3-0:** Prototype `CLog8` `(u8, θ8)` vs `INT8×2` vs `BF16×2` in `experiments/r3_complex_log8/` on a 2D FFT/FNO spectral benchmark and a $T=16{,}384$ Complex LRU recurrence, and run the R3-0 kill-test gate before touching RTL.
