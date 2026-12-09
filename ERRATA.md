# ERRATA & Honest Corrections Log

This file transparently records every mathematical bug, numerical looseness, or hypothesis gap caught during development—preserved publicly without stealth-editing prior results.

---

### E-001: QSVT Softmax Polynomial Rational Rounding Exceeded Unitary Bound `1.0` (`2026-12-03`)
- **Affected module:** `eml/quantum_attention.py` (`discover_qsvt_softmax_poly`)
- **What happened:** In the first RTX 4090 sweep (`exp19_gpu_all_bets_summary.json`), clamping continuous optimization at `<= 0.995` followed by `Fraction.limit_denominator(512)` pushed the rational polynomial's 256-bit Arb maximum on `[0, 1]` to `1.000624` (`qsvt_unitary_bounded_le_1 = false`), which violates the QSVT singular-value block-encoding bound $|P(x)| \le 1$.
- **Fix & Current Status:** Clamped optimization penalty strictly to `<= 0.985` before rational snapping. Verified in 256-bit Arb (`exp19_all_bets_summary.json`, `test_bet4_quantum_attention_and_n5_predicate`): `arb_256b_max_val = 0.986228 <= 1.0`, $L_\infty = 0.0138$, 4-token attention cosine similarity `0.999934`.

### E-002: Surface Code Mid-Cycle Hook Fault Propagation & Cycle $t+1$ Detection (`2026-12-03`)
- **Affected module:** `eml/willow_105.py` (`run_105q_willow_qec_verification`)
- **What happened:**
  1. Initial fault check injected a `Z` error on an X-ancilla inside a `CZ`-based circuit; in native `H(dq) CZ(anc, dq) H(dq)` gates, an **`X` fault** on the ancilla conjugates across `CZ` to `Z_dq` and `H_dq` to `X_dq` (the actual hook error).
  2. Data errors injected in rounds `2` and `3` occur *after* neighboring plaquettes have already interacted with that data qubit in Cycle $t$, so they trigger syndrome flips cleanly in **Cycle $t+1$**.
- **Fix & Current Status:** Updated fault injection to check both Cycle $t$ and Cycle $t+1$ syndromes on all `d=3, 5, 7 (105q)` surface code checks; `test_bet3_willow_105q_surface_code_and_gadgets` passes deterministically.

### E-003: `so(3)` Matrix Product Bilinear Rank (`9`) vs `so(3)` Lie Bracket Rank (`5`) (`2026-12-03`)
- **Affected module:** `eml/bilinear_tensor_gpu.py`
- **What happened:** Initially targeted bilinear rank `6` for the full $3\times 3$ matrix product $[a]_\times [b]_\times = b a^T - (a\cdot b)I$. Since $[a_i b_j]$ contains 9 linearly independent outputs, its true tensor rank over $\mathbb{R}$ is `9`, not `6`.
- **Fix & Current Status:** Refocused on the **3D Vector Cross Product / `so(3)` Lie Bracket** $[a]_\times [b]_\times - [b]_\times [a]_\times = a \times b$, where the RTX 4090 + CPU solver discovered a pure integer (`div=1`) rank-5 algorithm (`6 -> 5`, `-16.67%`, Arb `7.02e-72`).

### E-004: Point-Probe Arb Certification vs Universal Quantification (`Ongoing`)
- **Context:** As proved in `lean/EML/ForAll.lean`, floating/point-probe checks cannot prove universal identities containing periodic functions without structural arguments (e.g., Davis–Matiyasevich–Robinson or Khovanskii zero counts).
- **Mitigation:** `eml/khovanskii.py` upgrades polynomial and Pfaffian ODE/special-function claims with explicit Rolle/Khovanskii finite-zero multi-point bounds, while strictly flagging periodic trigonometric functions under the Infinite-Zeros Barrier.

### E-005: Total-Real `O.mul` Constant Overflow & Diagonal Surface-Code DEM Distance (`2026-12-04`)
- **Affected modules:** `eml/bilinear_tensor_gpu.py` (`certify_bilinear_scheme_arb`), `eml/willow_105.py` (`_build_z_dem_shortest_paths`)
- **What happened:**
  1. In total-real `EML` mode (`Ops.mul` expanding through `exp(exp(...))`), scaling terms by integer literals `|k| >= 12` (encountered in `Sym_3` and `Toom-3` certificates) triggered `OverflowError: exp argument out of range`.
  2. Initial 3D surface-code DEM distance estimates used grid Manhattan distance `|dr| + |dc| = 2` between diagonally adjacent rotated-surface-code Z-stabilizer plaquettes, even though single data `X` faults connect diagonally neighboring plaquettes at weight `1`.
- **Fix & Current Status:**
  1. Replaced integer-constant multiplications in `certify_bilinear_scheme_arb` with `_safe_int_mul` double-and-add trees; all `9/9` Bet-2 kernels pass 256-bit Arb (`<= 1.17e-67` / `<= 1.80e-65`).
  2. Built exact BFS shortest paths (`_build_z_dem_shortest_paths`) over the rotated Z-detector hyperedges for MWPM decoding; Monte Carlo immediately recovered clean threshold suppression (`Lambda(3->5) = 4.25x` staggered vs `1.06x` naive at `p = 0.002`).

### E-006: `EML-4S` "21.9% fewer forces than PEFRL" Was a Step-Grid Artifact (`2026-12-09`)
- **Affected claim:** `README.md` results table, Exp 22–24 row: "`EML-4S` saves **21.9% forces / 22.1% wall-clock** vs Omelyan PEFRL at `rel_rms_dE <= 1e-5`".
- **What happened:** The figure compared the cheapest passing runs on exp22's coarse `dt` grid (`exp22_liquid_argon_md_summary.json`): `EML-4S` 2,500 forces vs PEFRL 3,200. PEFRL's grid simply had no point between them. On exp23's finer grid (`exp23_argon_fg_respa_summary.json`), the two schemes need identical force counts at every target: 2,120 / 2,800 / 3,680 at `1e-4 / 1e-5 / 1e-6` (wall-clock 525.7 vs 528.3 ms at `1e-5`).
- **Fix & Current Status:** README row rewritten to report the exp23 numbers: `EML-4S` ties PEFRL; `EML-5S` is 17% / 5% cheaper at `1e-4 / 1e-5` and 9% dearer at `1e-6`. The FG-4A and r-RESPA savings (published methods) are unchanged, now stated with their extra force-gradient and short-range passes. Consistent with the Dec 7 kill-test (`EXPERIMENT_EML_KILLTEST_REPORT.md`), which had already dropped the "cheaper MD" pitch.
