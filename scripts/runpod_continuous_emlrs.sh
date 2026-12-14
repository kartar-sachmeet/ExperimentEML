#!/usr/bin/env bash
# Hardened RunPod CUDA bootstrap & role dispatcher for multiplication-free
# continuous EML stack (`eml-core-rs` + `experiments/`).
#
# Fixes CA-NEON-3:
#   - Uses persistent `/outputs/cargo-target` cache (`CARGO_TARGET_DIR`)
#   - Skips `rustup` + `cargo build` when prebuilt `libeml_core.so` & `continuous_bench`
#     are already cached or streamed from Phase-0 pod
#   - Verifies Python dependencies (`numpy`, `pytest`, `python-flint`) cleanly
#   - Supports `--role <build-cache|eml-lm-cuda|rtx-1080p|jepa-mpc-v2|gr-syzygy-a100-fp64|all>`

set -euo pipefail

ROLE="all"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --role)
      ROLE="${2:-all}"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${OUT_DIR:-/outputs}"
if [[ ! -w "$(dirname "${OUT_DIR}")" ]] && [[ ! -d "${OUT_DIR}" ]]; then
  OUT_DIR="${REPO_ROOT}/experiments"
fi
mkdir -p "${OUT_DIR}"

export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-${OUT_DIR}/cargo-target}"
export LD_LIBRARY_PATH="/usr/local/cuda/lib64:/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"

PYTHON_BIN="python3"
if [[ -x "${REPO_ROOT}/.venv/bin/python" ]]; then
  PYTHON_BIN="${REPO_ROOT}/.venv/bin/python"
fi

echo "=== [1/4] Verifying GPU & CUDA NVRTC Runtime (role=${ROLE}) ==="
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi --query-gpu=name,driver_version,memory.total,compute_cap --format=csv,noheader
else
  echo "WARNING: nvidia-smi not found; eml-core-rs will fall back to Vulkan or CPU SoA."
fi

echo "=== [2/4] Ensuring Python Dependencies (numpy, pytest, python-flint) ==="
"${PYTHON_BIN}" -c "import numpy, pytest, flint" 2>/dev/null || {
  echo "Installing missing Python packages (numpy, pytest, python-flint)..."
  "${PYTHON_BIN}" -m pip install -q --no-cache-dir numpy pytest python-flint
}

echo "=== [3/4] Checking Cached/Relayed eml-core-rs Release Binaries ==="
CACHED_SO="${CARGO_TARGET_DIR}/release/libeml_core.so"
CACHED_BENCH="${CARGO_TARGET_DIR}/release/continuous_bench"
LOCAL_TARGET="${REPO_ROOT}/eml-core-rs/target/release"

if [[ -f "${CACHED_SO}" && -f "${CACHED_BENCH}" && "${ROLE}" != "build-cache" ]]; then
  echo "Using cached/relayed release binaries from ${CARGO_TARGET_DIR}/release (0s compile burn!)"
  mkdir -p "${LOCAL_TARGET}"
  cp -f "${CACHED_SO}" "${CACHED_BENCH}" "${LOCAL_TARGET}/"
else
  if ! command -v cargo >/dev/null 2>&1; then
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal
    # shellcheck disable=SC1091
    source "${HOME}/.cargo/env"
  fi
  rustc --version
  cargo --version
  cd "${REPO_ROOT}/eml-core-rs"
  cargo build --release
  mkdir -p "${LOCAL_TARGET}"
  cp -f "${CACHED_SO}" "${CACHED_BENCH}" "${LOCAL_TARGET}/" 2>/dev/null || true
fi

if [[ "${ROLE}" == "build-cache" ]]; then
  echo "=== Phase-0 Build Cache Ready at ${CARGO_TARGET_DIR}/release ==="
  exit 0
fi

echo "=== [4/4] Dispatching Role Workload: ${ROLE} ==="
cd "${REPO_ROOT}"
case "${ROLE}" in
  eml-lm-cuda)
    "${PYTHON_BIN}" experiments/run_exp1_continuous_eml_lm.py
    "${PYTHON_BIN}" experiments/run_exp1_continuous_eml_lm_v2.py --device auto --scale runpod --out "${OUT_DIR}/exp1_continuous_eml_lm_v2_runpod.json"
    cp -f experiments/exp1_continuous_eml_lm_summary.json "${OUT_DIR}/" 2>/dev/null || true
    ;;
  rtx-1080p)
    EML_OUT_DIR="${OUT_DIR}" "${LOCAL_TARGET}/continuous_bench"
    EML_OUT_DIR="${OUT_DIR}" EML_RTX_1080P=1 "${PYTHON_BIN}" experiments/run_exp3_continuous_rtx_tiled.py
    ;;
  jepa-mpc-v2)
    "${PYTHON_BIN}" experiments/run_exp2_jepa_stochastic_mpc_v2.py
    "${PYTHON_BIN}" experiments/run_exp4_hardware_lns_stress.py
    "${PYTHON_BIN}" experiments/run_exp5_gate0_positive_cone_audit.py
    cp -f experiments/exp2_jepa_stochastic_mpc_v2_summary.json experiments/exp4_hardware_lns_stress_summary.json experiments/exp5_gate0_positive_cone_audit.json "${OUT_DIR}/" 2>/dev/null || true
    ;;
  gr-syzygy-a100-fp64)
    EML_OUT_DIR="${OUT_DIR}" "${LOCAL_TARGET}/continuous_bench"
    "${PYTHON_BIN}" experiments/run_exp6_gr_joint_diff_guard_v2.py
    cp -f experiments/exp6_gr_joint_diff_guard_v2_summary.json "${OUT_DIR}/" 2>/dev/null || true
    ;;
  all)
    EML_OUT_DIR="${OUT_DIR}" "${LOCAL_TARGET}/continuous_bench"
    "${PYTHON_BIN}" -m pytest tests/test_continuous_emlrs.py -v
    ;;
  *)
    echo "Unknown --role: ${ROLE}" >&2
    exit 2
    ;;
esac

echo "=== RunPod Role ${ROLE} Complete (artifacts in ${OUT_DIR}) ==="
