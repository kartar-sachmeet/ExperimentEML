#!/bin/bash
set -eu
cd "$(dirname "$0")"
export TMPDIR="$PWD/.work" UV_CACHE_DIR="$PWD/.work/cache" UV_PYTHON_DOWNLOADS=never
mkdir -p .work
sim="$PWD/.work/sim/verilator/bin/verilator"
if command -v verilator >/dev/null; then sim=verilator; elif ! test -x "$sim"; then
  uv pip install --python ../.venv/bin/python --target .work/sim verilator==5.54.0 --no-deps
fi
cd .work
"$sim" --binary -j 1 --top-module row_probe ../row_probe.sv > build.log
obj_dir/Vrow_probe > trace
grep -Fx "ROW $(cat expected)" trace > ../rtl_result.txt
