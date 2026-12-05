# EML Quant 1.0.0

This suite ships a C99 European option pricer, a Heston characteristic-function and stochastic-volatility HMC benchmark, and a walk-forward microstructure search backed by the sibling Rust crate. The recorded run used an Intel Core i9-9980HK, eight Rust workers, GCC 16.2.1 and Rust 1.98.1. Raw nanosecond timings, sample sizes, per-regime errors, and selection outcomes are in [the benchmark record](quant_benchmark_results.json).

## Reproduce

From the ExperimentEML root, with the repository Python environment and Cargo on PATH, run the following commands. The Python modules use the sibling eml-certify and eml-integrators source trees.

```bash
export PYTHONDONTWRITEBYTECODE=1
(cd eml-core-rs && cargo test --release && cargo build --release)
.venv/bin/python eml-core-rs/eml_core_rs.py
eml-core-rs/target/release/bench
OPENBLAS_NUM_THREADS=1 .venv/bin/python 'EML-based Products/eml-quant/benchmark.py'
.venv/bin/pytest -q 'EML-based Products/eml-quant/test_eml_quant.py'
```

The benchmark regenerates the header and JSON. Each throughput measurement uses elapsed wall time after warmup. Rust measurements include the Python bridge, worker launches, and output allocation. The standalone Rust CLI uses separate workloads.

## Rust engines

| Eight-worker workload | Median rate | Verification |
|---|---:|---|
| Join 512 × 512 subtree frontier entries | 14,716,899.93 candidate trees/s | 231,361 identical sorted keys in Python and Rust, 48.65459× speedup |
| Symmetric 3×3 matrix product | 2,732,043.95 accepted flips/s | 41,600 accepted of 2,000,000 proposals, best rank 24 with 46 additions |
| General 3×3 matrix product | 3,015,253.58 accepted flips/s | 49,791 accepted of 2,000,000 proposals, best rank 27 with 18 additions |
| 2,048 RPN formulas × 4,096 bars | 335,163,641.14 formula-bars/s | Net Sharpe and IC checked against NumPy, 27.44796× speedup |

`eml_core_rs.join` combines every ordered pair of half trees with exp(left) − principal Log(right). The negative real axis has argument +π. Singular or nonfinite results are discarded. Component keys clear 16 low mantissa bits for relative numerical deduplication. Equal keys are a search heuristic. `enumerate_trees(leaves, max_nodes)` combines all frontier sizes summing to one less than the target size and recurses using full-precision representatives. The benchmark measures one frontier join, including sorting and deduplication.

`flip(symmetric, proposals)` starts from the 27-term schoolbook decomposition. An accepted flip preserves the integer tensor by redistributing two terms with a common factor. Each worker keeps its lexicographically best (rank, additions) witness. Additions count sparse linear-form sums without common-subexpression reuse, treating scalar coefficients as given. The benchmark reconstructs all 729 tensor entries from the returned witness. The measured ranks are search incumbents.

`batch(codes, features, returns, costs, exit_cost=...)` accepts 15-byte padded RPN rows, seven feature-major rows, and execution-aligned labels. Tokens 0–6 load the features in `alpha_discovery.FEATURES` order. Tokens 7–10 mean add, subtract, multiply, and negate. The terminator/padding byte is 255. Programs allow seven operators and five levels above a leaf. The VM evaluates eight adjacent bars at a time, clips positions to [−1, 1], and returns per-bar net Sharpe and gross position/forward-return Pearson IC. Initial and terminal positions are flat. The bridge declares the C signatures and checks buffer layout.

## Pricing evidence

Include [certified_bs_pricing.h](certified_bs_pricing.h) and call `eml_bs_fp64(S,K,T,r,vol,out)` or `eml_bs_fp32`. The six outputs are call, put, call delta, put delta, gamma, and vega per unit volatility. Use positive finite inputs for spot, strike, maturity and volatility, a computed spot/strike ratio in [0.25, 4], and a rate-time product in [0, 64]. Inputs and intermediate arithmetic must stay representable. Compile with IEEE round-to-nearest, gradual underflow, and contraction disabled as in the supplied harness.

**CERTIFIED_ARB_256B** applies to the elementary kernel certificates. Each dyadic cell has a degree-seven Taylor polynomial. The generator encloses every coefficient in 256-bit Arb, compares it to the exact C hex literal, propagates Horner rounding and subnormal errors using eml-certify's format model, and adds an eighth-derivative remainder. The normal CDF and negative exponential have explicit clamped-tail bounds. All coefficient enclosure radii are below 1e−55. The larger fp32 and fp64 evaluation bounds include rounding and approximation error.

| Format | Certified absolute Φ error bound | Certified absolute exp error bound | Certified absolute log error bound |
|---|---:|---:|---:|
| fp64 | ≤ 8.840e−14 | ≤ 1.479e−12 | ≤ 2.911e−11 |
| fp32 | ≤ 8.920e−8 | ≤ 9.237e−8 | ≤ 1.423e−7 |

The full Black–Scholes prices and Greeks have empirical comparisons against a double-precision erfc reference evaluated at the same representable inputs. The 65,536-option grid includes deep ITM, deep OTM, and near-expiry options with T = 0.0001. Each timing includes all six outputs. Maximum absolute price error across calls and puts was 1.0059011401608586e−9 at 5,939,896.43 options/s in fp64, and 0.00010261616603202128 at 6,268,946.57 options/s in fp32.

## Heston evolution and HMC calibration

The Heston benchmark Fourier-transforms log price and solves the affine Riccati system for four frequencies over one year. Exact subflows evolve the affine-linear and quadratic parts. A high-accuracy DOP853 solve supplies the reference. At 16 equal time steps the largest characteristic-function error was 4.955644297741956e−8 for EML-5S and 0.0003468914540666268 for Strang-2. EML-5S uses five kick stages per step and Strang uses one.

The HMC benchmark samples 12 latent AR(1) log-variance offsets conditional on synthetic Gaussian returns and a known switching mean. It uses a common seed, random trajectory lengths, and equal gradient budgets. Each chain discards 150 warmup trajectories and retains 800 draws. The ESS statistic measures the mean latent offset using positive monotone paired autocorrelations. Each method used 17,484 measured gradient evaluations, including endpoint calls. EML-RKN-4S achieved 6.324013596277218 ESS per 1,000 gradients and Verlet achieved 6.180960920792378. These single-chain estimates are empirical.

## Alpha selection and controls

**SYNTHETIC_MARKET_BENCHMARK.** The simulator includes persistent, self-exciting trade counts, stochastic trade signs, mean-reverting book imbalance, switching volatility, variable spreads, fees, and flow-dependent slippage. The null keeps those mechanics and removes the conditional return premium. The second planted control explicitly rewards a lagged imbalance/return interaction and exercises the gate's acceptance path.

Decisions use features available at close t, execute at close t+1, and earn the return ending at t+2. Four expanding training windows each remove the two-bar label horizon and a further 16 bars before the next test block. Selection maximizes training net Sharpe. Costs apply to absolute position changes and final liquidation. The gate requires positive pooled OOS net P&L, positive P&L at doubled costs, and DSR ≥ 0.95.

Each market uses the same 2,048 distinct token sequences, four complete searches, and 6,666 OOS bars. The Bailey–López de Prado calculation uses 8,192 formula/fold evaluations as the trial count, the largest training-fold cross-trial Sharpe dispersion, and pooled OOS skewness and Pearson kurtosis. This is a conservative trial-count convention for correlated formulas and repeated folds. DSR is a model-based diagnostic with a per-bar sampling assumption. The null check covers the recorded seed.

| Market | Per-bar OOS Sharpe | DSR | Net return sum | Return sum at 2× costs | Decision |
|---|---:|---:|---:|---:|---|
| Imbalance premium | 0.340932 | 2.049856e−265 | 1.205280 | 1.098570 | Reject |
| Random walk | −0.008502 | 2.037494e−33 | −0.036145 | −0.049032 | Reject |
| Planted interaction control | 1.650276 | 1.0 | 13.145085 | 12.535163 | Accept |

Return sums are arithmetic sums of unit-notional bar P&L across the four held-out blocks. The synthetic controls establish behavior of the selection procedure. Live trading performance remains unmeasured.

For an external dataset, call `discover(load_ohlcv_csv(path))` from `alpha_discovery`. The CSV requires a strictly increasing sortable ISO timestamp or date and open, high, low, close, volume columns. OHLCV-derived imbalance, flow and spread are proxies. Actual quotes, fills, and queue positions would require book or execution data.
