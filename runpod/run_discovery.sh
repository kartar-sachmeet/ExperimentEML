#!/usr/bin/env bash
set -euo pipefail

# RunPod GPU bootstrap + 4-stage New-Math Discovery (Exp 11).
# Override via env: SCALE (frontier|standard), DEVICE (auto|cuda|cpu), OUT_DIR, MAX_LEAN_TREE_SIZE, LEAN_TIMEOUT.
SCALE="${SCALE:-frontier}"
DEVICE="${DEVICE:-auto}"
OUT_DIR="${OUT_DIR:-/outputs}"
MAX_LEAN_TREE_SIZE="${MAX_LEAN_TREE_SIZE:-22}"
LEAN_TIMEOUT="${LEAN_TIMEOUT:-45}"
INSTALL_LEAN="${INSTALL_LEAN:-1}"

mkdir -p "$OUT_DIR"

python3 -m pip install --quiet -e . mpmath "python-flint>=0.9"

if ! command -v lake >/dev/null 2>&1; then
  if [ -x /opt/elan/bin/lake ]; then
    export ELAN_HOME=/opt/elan
    export PATH="/opt/elan/bin:$PATH"
  elif [ -x /tmp/eml-elan/bin/lake ]; then
    export ELAN_HOME=/tmp/eml-elan
    export PATH="/tmp/eml-elan/bin:$PATH"
  elif [ -x "$HOME/.elan/bin/lake" ]; then
    export ELAN_HOME="$HOME/.elan"
    export PATH="$HOME/.elan/bin:$PATH"
  elif [ "$INSTALL_LEAN" = "1" ]; then
    echo "=== Installing elan + Lean v4.19.0 ==="
    curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh \
      | sh -s -- -y --no-modify-path --default-toolchain leanprover/lean4:v4.19.0
    export PATH="$HOME/.elan/bin:$PATH"
  fi
fi

LAKE_BIN="$(command -v lake || true)"
if [ -n "$LAKE_BIN" ]; then
  if [ ! -d lean/.lake/build ]; then
    echo "=== Building Lean EML verifier (with Mathlib cache) ==="
    (cd lean && ("$LAKE_BIN" exe cache get || true) && "$LAKE_BIN" build)
  fi
  export EML_LAKE="$LAKE_BIN"
fi

python3 -c "import torch; print('torch=', torch.__version__, 'cuda=', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu')"

python3 -u -m experiments.exp11_discover_math \
  --device "$DEVICE" \
  --scale "$SCALE" \
  --out-dir "$OUT_DIR" \
  --max-lean-tree-size "$MAX_LEAN_TREE_SIZE" \
  --lean-timeout "$LEAN_TIMEOUT" \
  ${LAKE_BIN:+--lake "$LAKE_BIN"} \
  2>&1 | tee "$OUT_DIR/exp11_runpod.log"
