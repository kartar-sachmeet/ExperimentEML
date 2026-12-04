# Exp 5 GPU Frontier Search — RunPod A100

## Why A100
Matching is at 12 significant digits and the inversion runs through exp(exp(a)),
so the search uses complex128 (fp64). Consumer cards cripple fp64 — use an
**A100 80 GB** Pod. High host RAM matters: the frontier sigs live on GPU but the
memo / back-pointers / dedup live in host RAM (the real capacity lever).

## Launch
1. RunPod -> Deploy a Pod -> GPU: A100 80GB; container disk >= 30 GB; attach a
   Network Volume mounted at `/outputs`.
2. Build/push this image (or use a PyTorch template and `pip install -e . mpmath`,
   then `git clone` the repo with its committed `registry.db`).
3. Run (defaults search x_plus_1 to depth 8, 2h wall clock, 200 GB host cap):
   ```
   docker run --gpus all -v /outputs:/outputs <image>
   # or override:
   TARGET=x_plus_1 MAX_DEPTH=9 WALL_CLOCK_S=14400 bash runpod/run.sh
   ```
4. Retrieve from `/outputs`: `exp5_gpu_summary.json`, `exp5_gpu_ceiling.json`,
   `exp5_gpu_discovery_log.json`, `exp5_gpu_rejections.json`.

## Reading results
- `found/verified/depth` in summary = the headline (true tree depth if found).
- `ceiling` = deepest budget reached + per-level frontier sizes when not found.
- `rejections` = candidates the inversion determined but verification rejected
  (non-finite / off-target) — the branch-cut/phantom characterization.

## Sanity before a long run
`MAX_DEPTH=4 TARGET=x_minus_1 bash runpod/run.sh` must report depth 4 verified
(Gate 1) — confirms the engine is sound on the GPU before spending on deep runs.

---

# Exp 11 Four-Stage Discovery Pipeline (`runpod/run_discovery.sh`)

Runs Stage 1 (`ResidualTreeDecoder` self-improvement + open targets), Stage 2
(`ResidualTreeDecoder` + `TreeDiffusion` + macro + bivariate neural proposers),
Stage 3 (`laws.judge` -> `novelty` mod `2pi*i` -> `ruler.derivable` -> `sectors`),
and Stage 4 (`100-digit Arb` + `Lean 4.19.0` kernel proofs) on a CUDA GPU Pod.

## Recommended Pod
- **GPU:** RTX 4090 (24 GB), L40S (48 GB), or A100 (40/80 GB)
- **Disk / RAM:** >= 40 GB disk (for Mathlib cache + container) and >= 24 GB RAM for `--scale frontier` (`n_max=9`, `5.84M` trees)
- **Template:** Any `PyTorch 2.4+ CUDA 12.x` RunPod template (or build `runpod/Dockerfile.discovery`)

## One-line Run on any PyTorch RunPod Pod
Sync/clone the repo to `/workspace/ExperimentEML`, then run:
```bash
SCALE=frontier OUT_DIR=/outputs bash runpod/run_discovery.sh
```
For a quick GPU smoke check matching local sizes (`n_max=8`, `train<=6`):
```bash
SCALE=standard OUT_DIR=/outputs bash runpod/run_discovery.sh
```
Outputs written to `$OUT_DIR` (or `/workspace/eml/outputs`):
- `exp11_discover_math_summary.json`
- `exp11_runpod.log`
