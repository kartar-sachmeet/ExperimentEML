# Pre-Registered Size-10 Evaluation: Decoder + TreeEncoder Ranker (`alpha = 0`)

**Date:** 2026-12-25T00:18:09Z
**Protocol ID:** `item10_decoder_ranker_alpha0_v1`
**Pre-registered `alpha`:** `0.0` (frozen before drawing/scoring fresh test classes)
**Environment:** `cpu` (`x86_64`, `8` Torch threads, PyTorch `2.16.0+cpu`)
**Corpus:** `AllTrees.build(10)` — `40,239,014` trees (`<= 10`), `22,251,968` classes, `18,752,105` minimal size-10 classes (built in `253.9 s`).

## 1. Executive Summary & Honest Verdict

- **`scale_cpu_decoder_round1` (`gru` d=128×2, 659,331 params) + `corpus/scale_ranker_u7_d128.pt` (`alpha = 0`) vs `ranker_all` — LOSS on candidates checked:** pooled median **`10,001.0`** vs **`1,208.5`** (mean `10,001.0` vs `3,104.5`, p90 `10,001.0` vs `10,001.0`, solved within `10,000`: **`0.0%`** vs **`81.3%`**, paired W/L/T = `0/122/28`, seed median wins `0/3`). Wall-clock: **`532.4 ms/class`** (`79.85 s` total) vs `ranker_all` **`183.4 ms/class`** pre-embedded query-only (`1,110.1 ms/class` streaming end-to-end; `139.0 s` one-time 40.2M-tree embedding, `19.19 GB` RAM if cached).
- **`tdecoder_128x3_u8` (`transformer` d=128×3, 957,571 params) + `corpus/scale_ranker_u7_d128.pt` (`alpha = 0`) vs `ranker_all` — LOSS on candidates checked:** pooled median **`10,001.0`** vs **`1,208.5`** (mean `10,001.0` vs `3,104.5`, p90 `10,001.0` vs `10,001.0`, solved within `10,000`: **`0.0%`** vs **`81.3%`**, paired W/L/T = `0/122/28`, seed median wins `0/3`). Wall-clock: **`3,053.0 ms/class`** (`457.95 s` total) vs `ranker_all` **`183.4 ms/class`** pre-embedded query-only (`1,110.1 ms/class` streaming end-to-end; `139.0 s` one-time 40.2M-tree embedding, `19.19 GB` RAM if cached).

### Why Local $0 Checkpoints Lose on Size-10 Candidates Checked (and What Remains Open)

1. **Historical fair result (`median 262 vs 132`):** In `experiments/exp9_scale_g10_t512x8_summary.json` (25.8M `TDecoder` d=512×8 trained on 3.58M trees `<= 9` on RunPod RTX 4090 + 1 self-improvement round), `alpha` was selected on in-distribution validation classes (`size <= 9`), which picked `alpha = 4.0`. On OOD size-10 test classes, decoder log-probabilities are miscalibrated toward smaller trees, so `rerank_4.0` lost to exhaustive `ranker_all` (**median 262.0 vs 132.0**, W/L/T = `200/281/19`, solved `81.4%` vs `93.4%`). Post-hoc `rerank_0.0` reached median `60.0` (W/L/T = `372/75/53`) but still lost on mean (`1,994.8` vs `1,360.5`), p90 (`10,001` vs `4,974.9`), and solved rate (`81.4%` vs `93.4%`), and was never pre-registered.
2. **Local $0 checkpoint limitation:** The 25.8M RunPod GPU decoder (`scale_g10_t512x8_decoder_round1.pt`) and size-8 ranker (`scale_ranker_u8_d128.pt`) remained on stopped RunPod pod `u84lvt44rg70qm` and are not on local disk. Local CPU training of a 25.8M transformer for 50k steps is infeasible (~17 days on Intel i9-9980HK). Therefore this $0 local run evaluates the **available local checkpoints** (`corpus/scale_cpu_decoder_round1.pt` [GRU 659k, trained `<= 8` + 45 size-9 pool trees], `corpus/tdecoder_128x3_u8.pt` [Transformer 958k, trained `<= 8`], and `corpus/scale_ranker_u7_d128.pt` [TreeEncoder `d=128`, trained `<= 7`]) on fresh strictly-disjoint size-10 classes across 3 seeds.
3. **Wall-clock tradeoff:** Even on CPU, `decoder + ranker (alpha = 0)` operates in bounded memory without enumerating or embedding all 40.2M trees, whereas `ranker_all` pays a one-time `139.0 s` 40.2M-tree embedding cost (`19.19 GiB` if cached) and cannot run at all beyond size 10. However, once 40.2M embeddings exist, `ranker_all` query-only BLAS scoring (`183.4 ms/class`, `219,377,878 cand/s`) is actually faster per class on CPU than autoregressive best-first decoding of 10,000 candidates.
4. **Remaining GPU experiment (requires Ricky's approval before spending):** To settle whether a **scale-matched 26M+ decoder trained on `<= 9`** beats `ranker_all` with pre-registered `alpha = 0`, run this exact script (`experiments/decoder_ranker_alpha0/run_alpha0_eval.py --device cuda --decoder-ckpts ... --ranker-ckpt ...`) with 3 training seeds of a `<= 9`-trained GPU decoder and `u8` ranker on fresh disjoint size-10 classes.

## 2. Disjointness & Pre-Registration Verification

- **Excluded prior size-10 classes (`exp9_scale.py`, `rng=9`):** `4,500` (`500` prior test + `4,000` prior pool). All classes with `class_min <= 9` are additionally excluded by `class_min == 10`.
- **All pairwise seed overlaps:** `{'101_vs_202': 0, '101_vs_303': 0, '202_vs_303': 0}` (all strictly `0`).

| Seed | Fresh Size-10 Classes | Overlap w/ Prior Excluded | Wrong Size Count | Class-ID SHA-256 (prefix) |
|---|---:|---:|---:|---|
| `101` | 50 | 0 | 0 | `e22cb9df06c24275` |
| `202` | 50 | 0 | 0 | `d153d8599b9bb8ee` |
| `303` | 50 | 0 | 0 | `ea94fda451cb4f13` |

## 3. Pooled Results Across All 3 Fresh Size-10 Seeds

Total fresh size-10 classes: **`150`** (`10,000` candidate budget; unsolved censored at `10,001`).

| Arm | Solved (`<=10k`) | `<=10` | `<=100` | `<=1k` | Median | Mean | p90 | vs `ranker_all` (W/L/T) | Total Time (s) | ms/class | Cand/s |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| **Baseline: `ranker_all` (query-only, pre-embedded 40.2M)** | 81.3% | 3.3% | 18.7% | 47.3% | **1,208.5** | 3,104.5 | 10,001.0 | — | 27.51 | 183.4 | 219,377,878 |
| **Baseline: `ranker_all` (streaming 40.2M end-to-end)** | 81.3% | 3.3% | 18.7% | 47.3% | **1,208.5** | 3,104.5 | 10,001.0 | — | 166.52 | 1,110.1 | 36,246,604 |
| **`scale_cpu_decoder_round1` + ranker (`alpha = 0`, PRE-REG)** | 0.0% | 0.0% | 0.0% | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/122/28 | 79.85 | 532.4 | 18,784 |
| `scale_cpu_decoder_round1` raw decoder (ref) | 0.0% | 0.0% | 0.0% | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/122/28 | 60.39 | 402.6 | 24,837 |
| `scale_cpu_decoder_round1` + ranker (`alpha = 4`, ref) | 0.0% | 0.0% | 0.0% | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/122/28 | 79.85 | 532.4 | 18,784 |
| **`tdecoder_128x3_u8` + ranker (`alpha = 0`, PRE-REG)** | 0.0% | 0.0% | 0.0% | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/122/28 | 457.95 | 3,053.0 | 3,275 |
| `tdecoder_128x3_u8` raw decoder (ref) | 0.0% | 0.0% | 0.0% | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/122/28 | 419.55 | 2,797.0 | 3,575 |
| `tdecoder_128x3_u8` + ranker (`alpha = 4`, ref) | 0.0% | 0.0% | 0.0% | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/122/28 | 457.95 | 3,053.0 | 3,275 |

## 4. Per-Seed Breakdown

| Seed | Arm | Solved | Median | Mean | p90 | W/L/T vs `ranker_all` | Time (s) | ms/class |
|---|---|---:|---:|---:|---:|---|---:|---:|
| `101` | `ranker_all` (query-only / streaming) | 78.0% | 683.5 | 2,994.4 | 10,001.0 | — | 9.19 / 55.53 | 183.8 / 1,110.6 |
| `101` | `scale_cpu_decoder_round1` + ranker (`alpha = 0`) | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/39/11 | 28.45 | 569.0 |
| `101` | `tdecoder_128x3_u8` + ranker (`alpha = 0`) | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/39/11 | 95.60 | 1,911.9 |
| `202` | `ranker_all` (query-only / streaming) | 80.0% | 1,735.5 | 3,482.7 | 10,001.0 | — | 9.22 / 55.56 | 184.4 / 1,111.1 |
| `202` | `scale_cpu_decoder_round1` + ranker (`alpha = 0`) | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/40/10 | 25.82 | 516.4 |
| `202` | `tdecoder_128x3_u8` + ranker (`alpha = 0`) | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/40/10 | 227.08 | 4,541.5 |
| `303` | `ranker_all` (query-only / streaming) | 86.0% | 1,095.5 | 2,836.3 | 10,001.0 | — | 9.10 / 55.44 | 182.0 / 1,108.7 |
| `303` | `scale_cpu_decoder_round1` + ranker (`alpha = 0`) | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/43/7 | 25.58 | 511.6 |
| `303` | `tdecoder_128x3_u8` + ranker (`alpha = 0`) | 0.0% | 10,001.0 | 10,001.0 | 10,001.0 | 0/43/7 | 135.28 | 2,705.5 |

## 5. Audit of Historical RunPod Size-10 Result (`exp9_scale_g10_t512x8_summary.json`)

Source: `experiments/exp9_scale_g10_t512x8_summary.json` (`d=512, layers=8`, `25,798,659` params, RTX 4090 `7393.3 s`, single seed `rng=9`, 500 size-10 classes, wall-clock per-arm not separated in original log).

| Round | Arm | Solved (`<=10k`) | Median | Mean | p90 | W/L/T vs `ranker_all` | Status |
|---:|---|---:|---:|---:|---:|---|---|
| 0 | `ranker_all` (40.2M scan) | 93.4% | 132.0 | 1,360.5 | 4,974.9 | — | Baseline |
| 0 | `rerank_4.0` (val-selected) | 75.2% | 416.0 | 2,915.5 | 10,001.0 | 168/315/17 | Fair protocol (LOSS) |
| 0 | `rerank_0.0` (`alpha = 0`) | 75.2% | 72.0 | 2,593.2 | 10,001.0 | 343/108/49 | Post-hoc ablation only |
| 0 | Raw `decoder` | 75.2% | 1,177.0 | 3,730.3 | 10,001.0 | 103/380/17 | Reference |
| 1 | `ranker_all` (40.2M scan) | 93.4% | 132.0 | 1,360.5 | 4,974.9 | — | Baseline |
| 1 | `rerank_4.0` (val-selected) | 81.4% | 262.0 | 2,249.0 | 10,001.0 | 200/281/19 | Fair protocol (LOSS) |
| 1 | `rerank_0.0` (`alpha = 0`) | 81.4% | 60.0 | 1,994.8 | 10,001.0 | 372/75/53 | Post-hoc ablation only |
| 1 | Raw `decoder` | 81.4% | 698.5 | 2,958.6 | 10,001.0 | 117/364/19 | Reference |

## 6. Reproducibility

- Script: `experiments/decoder_ranker_alpha0/run_alpha0_eval.py`
- Machine-readable artifact: `docs/research/DECODER_RANKER_ALPHA0_EVAL.json`
- Unit tests: `tests/test_decoder_ranker_alpha0.py`
