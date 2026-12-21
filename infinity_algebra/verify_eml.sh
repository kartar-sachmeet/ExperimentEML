#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
base=$(realpath ../lean)
export LEAN_PATH=$(printf '%s:' "$base"/.lake/packages/*/.lake/build/lib/lean)
for proof in Separation ExpLimits BoundedEML; do
  lean +leanprover/lean4:v4.19.0 "$proof.lean"
done
"${PYTHON_BIN:-../.venv/bin/python}" -B -m unittest -v
node check_ui.cjs
"${PYTHON_BIN:-../.venv/bin/python}" -B summarize.py
