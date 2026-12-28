#!/usr/bin/env bash
# Turnkey, fail-closed runner for the pre-registered held-out 7B/8B Log8 study.
# Protocol: docs/research/LOG8_7B_HELDOUT_PROTOCOL.md
#
#   run_7b_gpu.sh --dry-run [--model M]          checks only, prints the plan, launches nothing
#   run_7b_gpu.sh --smoke                         tiny synthetic model, CPU or GPU, no download
#   run_7b_gpu.sh --model qwen2.5-7b --budget-guard 40 [--usd-per-hour 6.88] [--qat kproj]
#
# Exit codes: 0 done, 2 integrity/preflight failure, 3 budget guard tripped (progress kept).
# This script never provisions cloud resources. Run it on a machine you already have.
set -euo pipefail

MANIFEST_SHA256="9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d"
# One H100 of a p5.48xlarge at $55.04/h (docs/executive/VENDOR_QUOTES_AND_ASK_BUDGET.md row 14).
H100_USD_PER_GPU_HOUR="6.88"
MIN_FREE_MIB=24000      # BF16 7B/8B weights with streaming, plus kernels and activations
RESIDENT_FREE_MIB=30000 # enough to keep every layer resident

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
PY="${PYTHON:-python3}"
MODEL="qwen2.5-7b"
DRY=0 SMOKE=0 BUDGET="" RATE="" OUT="" QAT="none" QAT_STEPS=200 ALLOW_DIRTY=0 COMPILE=1
OFFLOAD="auto" MODES=() DEVICE="" QAT_ARGS=()

die() { echo "FAIL-CLOSED: $*" >&2; exit 2; }
note() { echo "[run_7b_gpu] $*"; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --smoke) SMOKE=1 ;;
    --model) MODEL="$2"; shift ;;
    --budget-guard) BUDGET="$2"; shift ;;
    --usd-per-hour) RATE="$2"; shift ;;
    --out) OUT="$2"; shift ;;
    --python) PY="$2"; shift ;;
    --qat) QAT="$2"; shift ;;
    --qat-steps) QAT_STEPS="$2"; shift ;;
    --qat-args) IFS=' ' read -r -a QAT_ARGS <<< "$2"; shift ;;
    --offload) OFFLOAD="$2"; shift ;;
    --device) DEVICE="$2"; shift ;;
    --modes) IFS=' ' read -r -a MODES <<< "$2"; shift ;;
    --no-compile) COMPILE=0 ;;
    --allow-dirty) ALLOW_DIRTY=1 ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    *) die "unknown argument $1" ;;
  esac
  shift
done
case "$QAT" in none|smooth|kproj|lora|block) ;; *) die "--qat must be none, smooth, kproj, lora or block" ;; esac
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
TAG="${MODEL//\//_}"
[[ $SMOKE -eq 1 ]] && TAG="smoke"
OUT="${OUT:-$ROOT/runs/log8_7b_heldout/$TAG}"

# 1. Code identity: a pre-registered run executes committed code.
COMMIT="$(git rev-parse HEAD 2>/dev/null || echo unknown)"
if [[ $ALLOW_DIRTY -eq 0 && $SMOKE -eq 0 && $DRY -eq 0 ]]; then
  [[ -z "$(git status --porcelain -- experiments/log8_7b_heldout experiments/eml_lm_scaling hardware)" ]] \
    || die "uncommitted or untracked changes in the evaluated code (use --allow-dirty only for development)"
fi
note "commit $COMMIT"

# 2. Frozen corpus: manifest hash, then every file and document hash.
GOT="$(sha256sum "$HERE/corpus/manifest.json" | cut -d' ' -f1)"
[[ "$GOT" == "$MANIFEST_SHA256" ]] || die "corpus manifest sha256 $GOT != frozen $MANIFEST_SHA256"
"$PY" -m experiments.log8_7b_heldout.corpus verify >/dev/null || die "corpus verification failed"
note "corpus manifest $MANIFEST_SHA256 verified (96 held-out, 128 calibration documents)"

# 3. Dependencies.
"$PY" - <<'EOF' || die "missing Python dependencies (torch, transformers, numpy, huggingface_hub)"
import importlib, sys
for m in ("torch", "transformers", "numpy", "huggingface_hub"):
    importlib.import_module(m)
EOF
command -v g++ >/dev/null || die "g++ is required for the C++ reference self-test"

# 4. Device and VRAM.
GPU_NAME="" FREE_MIB=0
if command -v nvidia-smi >/dev/null && nvidia-smi >/dev/null 2>&1; then
  IFS=',' read -r GPU_NAME TOTAL_MIB FREE_MIB < <(nvidia-smi --query-gpu=name,memory.total,memory.free \
    --format=csv,noheader,nounits | head -1)
  GPU_NAME="$(echo "$GPU_NAME" | xargs)"; FREE_MIB="$(echo "$FREE_MIB" | xargs)"
  note "GPU $GPU_NAME, free ${FREE_MIB} MiB of $(echo "$TOTAL_MIB" | xargs) MiB"
  "$PY" -c "import torch,sys; sys.exit(0 if torch.cuda.is_available() else 1)" \
    || die "nvidia-smi sees a GPU but torch.cuda is unavailable"
  DEVICE="${DEVICE:-cuda}"
else
  note "no CUDA GPU visible"
  DEVICE="${DEVICE:-cpu}"
fi
if [[ "$OFFLOAD" == "auto" ]]; then
  if [[ "$DEVICE" == "cuda" && "$FREE_MIB" -lt "$RESIDENT_FREE_MIB" ]]; then OFFLOAD="stream"; else OFFLOAD="resident"; fi
fi

# 5. Budget guard (real runs only).
if [[ $SMOKE -eq 0 ]]; then
  if [[ -z "$RATE" && "$GPU_NAME" == *H100* ]]; then RATE="$H100_USD_PER_GPU_HOUR"; fi
fi
COMPILE_FLAG=()
[[ $COMPILE -eq 1 && "$DEVICE" == "cuda" ]] && COMPILE_FLAG=(--compile)
EVAL=("$PY" -m experiments.log8_7b_heldout.eval_7b --device "$DEVICE" --offload "$OFFLOAD"
      "${COMPILE_FLAG[@]}")
[[ ${#MODES[@]} -gt 0 ]] && EVAL+=(--modes "${MODES[@]}")

if [[ $DRY -eq 1 ]]; then
  note "DRY RUN. Nothing was downloaded or launched. Plan:"
  echo "  model=$MODEL device=$DEVICE offload=$OFFLOAD budget=${BUDGET:-unset} usd/h=${RATE:-unset} qat=$QAT out=$OUT"
  echo "  1) ${EVAL[*]} --selftest --output /dev/null"
  [[ "$QAT" != none ]] && echo "  2) $PY -m experiments.log8_7b_heldout.qat_log8 --model $MODEL --mode $QAT --steps $QAT_STEPS --device $DEVICE --output $OUT/qat_$QAT.pt"
  QAT_ARG=""
  [[ "$QAT" != none ]] && QAT_ARG=" --qat-checkpoint $OUT/qat_$QAT.pt"
  echo "  3) ${EVAL[*]} --model $MODEL --output $OUT/heldout.json --report $OUT/heldout.md --budget-usd ${BUDGET:-?} --usd-per-hour ${RATE:-?}$QAT_ARG"
  echo "  4) $PY -m experiments.log8_7b_heldout.gate <both models' heldout.json> --json gate.json --markdown gate.md"
  [[ $SMOKE -eq 0 && "$DEVICE" != "cuda" ]] && echo "  NOTE: a real run would FAIL here: no CUDA GPU."
  [[ $SMOKE -eq 0 && -z "$BUDGET" ]] && echo "  NOTE: a real run would FAIL here: --budget-guard is required."
  exit 0
fi

mkdir -p "$OUT"
if [[ $SMOKE -eq 1 ]]; then
  "${EVAL[@]}" --selftest --output /dev/null || die "device self-test failed"
  "${EVAL[@]}" --smoke --output "$OUT/smoke_qwen2.json" --report "$OUT/smoke_qwen2.md"
  "${EVAL[@]}" --smoke --smoke-family llama --output "$OUT/smoke_llama.json" --report "$OUT/smoke_llama.md"
  "$PY" -m experiments.log8_7b_heldout.qat_log8 --smoke --mode kproj --steps 2 --device "$DEVICE" \
    --output "$OUT/smoke_qat_kproj.pt"
  note "smoke reports in $OUT (SMOKE_SYNTHETIC: not evidence about any real model)"
  exit 0
fi

[[ "$DEVICE" == "cuda" ]] || die "real 7B/8B runs require a CUDA GPU (use --smoke locally)"
[[ "$FREE_MIB" -ge "$MIN_FREE_MIB" ]] || die "only ${FREE_MIB} MiB free; need >= ${MIN_FREE_MIB} MiB"
[[ -n "$BUDGET" ]] || die "--budget-guard USD is required for real runs"
[[ -n "$RATE" ]] || die "unknown price for '$GPU_NAME': pass --usd-per-hour"
if [[ "$MODEL" == llama* || "$MODEL" == meta-llama/* ]]; then
  [[ -n "${HF_TOKEN:-}" || -d "${HF_HOME:-$HOME/.cache/huggingface}/hub/models--meta-llama--Llama-3.1-8B" ]] \
    || die "Llama 3.1 is gated: export HF_TOKEN after accepting the license"
fi

"${EVAL[@]}" --selftest --output /dev/null || die "device backend is not bit-exact to the C++ reference"
EVAL_BUDGET="$BUDGET"
EVAL+=(--model "$MODEL" --output "$OUT/heldout.json" --report "$OUT/heldout.md")
if [[ "$QAT" != none ]]; then
  # Split the guard: half for training, half for evaluation.
  EVAL_BUDGET="$("$PY" -c "print(float('$BUDGET') / 2)")"
  "$PY" -m experiments.log8_7b_heldout.qat_log8 --model "$MODEL" --mode "$QAT" --steps "$QAT_STEPS" \
    --device "$DEVICE" --output "$OUT/qat_$QAT.pt" --budget-usd "$EVAL_BUDGET" --usd-per-hour "$RATE" \
    "${QAT_ARGS[@]}" \
    || { CODE=$?; [[ $CODE -eq 3 ]] && exit 3; die "QAT failed ($CODE)"; }
  EVAL+=(--qat-checkpoint "$OUT/qat_$QAT.pt")
fi
EVAL+=(--budget-usd "$EVAL_BUDGET" --usd-per-hour "$RATE")
set +e
"${EVAL[@]}"
CODE=$?
set -e
[[ $CODE -eq 3 ]] && { echo "BUDGET GUARD tripped; progress kept in $OUT" >&2; exit 3; }
[[ $CODE -eq 0 ]] || exit $CODE
note "done: $OUT/heldout.json and $OUT/heldout.md (commit $COMMIT)"
note "after both primary models: $PY -m experiments.log8_7b_heldout.gate <qwen>/heldout.json <llama>/heldout.json --json gate.json --markdown gate.md"
