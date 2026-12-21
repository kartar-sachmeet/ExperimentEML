#!/usr/bin/env bash
# Zero-CPU-Waste 3-Track RunPod Pipeline (Rust Prep -> Parallel Pure-GPU RunPod -> Local Collate).
#
# Full lifecycle:
#   1. scripts/runpod_all_tracks.sh prep                          # Local Rust engine builds Track 2+3 .npz datasets (seconds!)
#   2. scripts/runpod_all_tracks.sh push <ssh-target> [port]      # Push code + 358 Lean laws + prebuilt Rust datasets
#   3. scripts/runpod_all_tracks.sh run  <ssh-target> [port] [all|1|2|3]
#                                                                 # Parallel PURE-GPU Track 1+2+3 (zero CPU waits, strict guardrails!)
#   4. scripts/runpod_all_tracks.sh tail <ssh-target> [port]      # Monitor live GPU progress across all 3 tracks
#   5. scripts/runpod_all_tracks.sh pull <ssh-target> [port]      # Pull checkpoints + raw GPU candidates/angles home
#   6. scripts/runpod_all_tracks.sh collate <pulled-runpod_out>   # Free local CPU/Rust/80-digit-cert/Lean collation!
#
# Direct on-pod mode:
#   scripts/runpod_all_tracks.sh local [all|1|2|3]
set -euo pipefail

cmd=${1:?prep|push|run|tail|pull|collate|local}
KEY=${RUNPOD_SSH_KEY:-~/.ssh/id_ed25519_runpod}
REMOTE_DIR=${RUNPOD_REMOTE_DIR:-/workspace/ExperimentEML}
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_DIR"

LOCAL_PY="${LOCAL_PYTHON_BIN:-$REPO_DIR/.venv/bin/python}"
if [ ! -x "$LOCAL_PY" ]; then
  LOCAL_PY="python3"
fi

build_gpu_script() {
  local track="${1:-all}"
  cat <<'EOF_HEAD'
#!/usr/bin/env bash
set -euxo pipefail
export PYTHONPATH="$(pwd):${PYTHONPATH:-}"
# Guardrails for 3 parallel GPU processes (prevent CPU thread thrashing & VRAM fragmentation)
export OMP_NUM_THREADS=2
export MKL_NUM_THREADS=2
export OPENBLAS_NUM_THREADS=2
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"
PY="${PYTHON_BIN:-python3}"
mkdir -p runpod_logs runpod_out/checkpoints

echo "=== GPU & Rust Core Check (Pure-GPU Mode + 130x Rust DAG+Macro Collate) ==="
"$PY" -c "import torch; print('PyTorch:', torch.__version__, 'CUDA:', torch.cuda.is_available(), 'HIP:', getattr(torch.version, 'hip', None), 'Device:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
if ! "$PY" -c "import sys; sys.path.insert(0, 'eml-core-rs'); import eml_core_rs as rs; assert hasattr(rs, 'dag_macro_subgoals_batch'); print('Rust libeml_core.so: LOADED')" 2>/dev/null; then
  if command -v cargo >/dev/null 2>&1; then
    echo "Rebuilding libeml_core.so on pod..."
    (cd eml-core-rs && cargo build --release) || true
  fi
fi
EOF_HEAD

  if [[ "$track" == "all" || "$track" == "1" ]]; then
    cat <<'EOF_T1'

echo "=== [Track 1 GPU-ONLY] 2-Hour Scaled DagMacroExpansionDiffusion + DagMacroLawProposer -> raw JSONL ==="
"$PY" experiments/runpod_gpu_track1.py \
  --out-dir runpod_out \
  --d-model 384 --n-layers 8 --n-heads 8 \
  --diff-epochs 35 --ar-epochs 35 --batch-size 128 --samples-per-round 2048 \
  --max-minutes 105 \
  > runpod_logs/track1_gpu.log 2>&1 &
PID_T1=$!
EOF_T1
  fi

  if [[ "$track" == "all" || "$track" == "2" ]]; then
    cat <<'EOF_T2'

echo "=== [Track 2 GPU-ONLY] 2-Hour Scaled Bidirectional-Subgoal DagMacroFormulaHunter (d=384 + XL d=512) ==="
"$PY" experiments/runpod_gpu_track2.py \
  --bundle-dir experiments/runpod_bundle \
  --out-dir runpod_out \
  --steps-384 25000 --steps-512 25000 --chunk-steps 5000 --batch-size 128 \
  --max-minutes 105 \
  > runpod_logs/track2_gpu.log 2>&1 &
PID_T2=$!
EOF_T2
  fi

  if [[ "$track" == "all" || "$track" == "3" ]]; then
    cat <<'EOF_T3'

echo "=== [Track 3 GPU-ONLY] 2-Hour 2q+3q Pauli (Toffoli/CCZ/Fredkin/QFT_3) + Ultra-Deep Fixed-Point Grover + GateNet ==="
"$PY" experiments/runpod_gpu_track3.py \
  --bundle-dir experiments/runpod_bundle \
  --out-dir runpod_out \
  --gate-steps 15000 --batch-size 128 \
  --max-minutes 105 \
  > runpod_logs/track3_gpu.log 2>&1 &
PID_T3=$!
EOF_T3
  fi

  cat <<'EOF_TAIL'

echo "=== Waiting for all parallel pure-GPU tracks ==="
wait
echo "=== ALL_GPU_TRACKS_DONE ==="
ls -lh runpod_out/ runpod_out/checkpoints/
EOF_TAIL
}

case "$cmd" in
  prep)
    shift
    echo "[Prep] Running local Rust+CPU dataset prep..."
    "$LOCAL_PY" experiments/runpod_prep_local.py "$@"
    ;;
  local)
    track="${2:-all}"
    tmp_run="$(mktemp)"
    build_gpu_script "$track" > "$tmp_run"
    chmod +x "$tmp_run"
    bash "$tmp_run"
    rm -f "$tmp_run"
    ;;
  push)
    target=${2:?ssh target (e.g. root@1.2.3.4)}
    port=${3:-22}
    if [ ! -f experiments/runpod_bundle/track2_rust_dataset.npz ]; then
      echo "[Push] Prebuilt Rust bundle missing -> running local Rust prep first..."
      "$LOCAL_PY" experiments/runpod_prep_local.py
    fi
    SSH=(ssh -i "$KEY" -p "$port" -o StrictHostKeyChecking=accept-new "$target")
    echo "[RunPod] Pushing code + 358 Lean laws + prebuilt Rust datasets -> $target:$REMOTE_DIR ..."
    tar czf - \
      --exclude=__pycache__ \
      --exclude='*.pyc' \
      eml \
      eml-core-rs/Cargo.toml \
      eml-core-rs/src \
      eml-core-rs/eml_core_rs.py \
      eml-core-rs/target/release/libeml_core.so \
      laws/rules_n6_xy.json \
      laws/rules_proposed_lean.json \
      laws/rules_overnight_lean.json \
      experiments/runpod_gpu_track1.py \
      experiments/runpod_gpu_track2.py \
      experiments/runpod_gpu_track3.py \
      experiments/runpod_bundle \
      experiments/overnight_rocm/checkpoints \
      pyproject.toml \
      | "${SSH[@]}" "mkdir -p '$REMOTE_DIR' && tar xzf - --no-same-owner -C '$REMOTE_DIR' && nvidia-smi -L"
    echo "[RunPod] Push complete."
    ;;
  run)
    target=${2:?ssh target}
    port=${3:-22}
    track=${4:-all}
    SSH=(ssh -i "$KEY" -p "$port" -o StrictHostKeyChecking=accept-new "$target")
    STOP='. /etc/rp_environment 2>/dev/null || true; [ -n "${RUNPOD_POD_ID:-}" ] && runpodctl stop pod "$RUNPOD_POD_ID" || true'
    build_gpu_script "$track" | "${SSH[@]}" "cd '$REMOTE_DIR' && cat > run_gpu_tracks.sh && chmod +x run_gpu_tracks.sh && \
      (nohup bash -c 'bash run_gpu_tracks.sh; echo RUNPOD_BUNDLE_DONE; sleep 600; $STOP' > run_gpu_tracks.log 2>&1 &) && \
      (nohup bash -c 'sleep 8100; $STOP' > /dev/null 2>&1 &) && sleep 3 && tail -n 12 run_gpu_tracks.log"
    ;;
  tail)
    target=${2:?ssh target}
    port=${3:-22}
    SSH=(ssh -i "$KEY" -p "$port" -o StrictHostKeyChecking=accept-new "$target")
    "${SSH[@]}" "cd '$REMOTE_DIR' && tail -n 15 run_gpu_tracks.log runpod_logs/*.log 2>/dev/null || true"
    ;;
  pull)
    target=${2:?ssh target}
    port=${3:-22}
    SSH=(ssh -i "$KEY" -p "$port" -o StrictHostKeyChecking=accept-new "$target")
    out_dir="$REPO_DIR/experiments/runpod_results_$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$out_dir"
    "${SSH[@]}" "cd '$REMOTE_DIR' && tar czf - run_gpu_tracks.log runpod_logs runpod_out 2>/dev/null || true" \
      | tar xzf - -C "$out_dir"
    echo "[RunPod] Pulled pure-GPU outputs to $out_dir"
    echo "Next step (free local CPU/Rust/Lean collation):"
    echo "  scripts/runpod_all_tracks.sh collate $out_dir/runpod_out"
    ;;
  collate)
    out_dir=${2:?path to pulled runpod_out directory}
    shift 2
    echo "[Collate] Running free local CPU/Rust/80-digit-cert collation on $out_dir ..."
    "$LOCAL_PY" experiments/runpod_collate_local.py --runpod-out "$out_dir" "$@"
    ;;
  *)
    echo "Usage: $0 {prep|push|run|tail|pull|collate|local} ..." >&2
    exit 1
    ;;
esac
