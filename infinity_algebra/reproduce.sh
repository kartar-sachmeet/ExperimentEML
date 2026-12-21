#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python_bin=${PYTHON_BIN:-../.venv/bin/python}
"$python_bin" -m unittest -v
"$python_bin" discovery.py
"$python_bin" enclosures.py
bash check_lean.sh
node check_ui.cjs
if [[ ${1:-} == --refresh ]]; then
  "$python_bin" benchmark.py
  "$python_bin" controls.py
fi
"$python_bin" summarize.py
