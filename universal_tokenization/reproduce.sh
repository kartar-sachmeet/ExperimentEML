#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .work
export TMPDIR="$PWD/.work" XDG_CACHE_HOME="$PWD/.work/cache" TORCH_HOME="$PWD/.work/torch"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 RAYON_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
py=${PYTHON:-../.venv/bin/python}
"$py" benchmark.py
"$py" summarize.py
"$py" -m unittest -v
node test_viewer.cjs
if [[ ${1:-} == --full ]]; then
    "${LEAN:-$HOME/.elan/toolchains/leanprover--lean4---v4.19.0/bin/lean}" -j1 Alignment.lean
    "$py" integration.py
    bash rtl.sh
fi
