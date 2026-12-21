#!/usr/bin/env bash
# Build the CXXRTL runner from qf_pe.v + exp.hex/log.hex. Prints the binary path.
# Builds are cached in /tmp by content hash, so nothing large lands in the repo.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
key=$(cat "$here"/qf_pe.v "$here"/runner.cc "$here"/exp.hex "$here"/log.hex | sha256sum | cut -c1-16)
out=${TMPDIR:-/tmp}/qwen_fixed_build-$key
if [ ! -x "$out/runner" ]; then
    work=$(mktemp -d "${TMPDIR:-/tmp}/qwen_fixed_work.XXXXXX")
    trap 'rm -rf "$work"' EXIT
    cp "$here"/qf_pe.v "$here"/exp.hex "$here"/log.hex "$here"/runner.cc "$work/"
    (cd "$work" && "$root/.venv/bin/yowasp-yosys" -q -p "read_verilog qf_pe.v; hierarchy -check -top qf_pe; proc; flatten; opt_clean; write_cxxrtl qf_pe_cxxrtl.cc")
    inc=("$root"/.venv/lib/python*/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime)
    g++ -std=c++17 -O2 -I "$work" -I "${inc[0]}" "$work/runner.cc" -o "$work/runner"
    mkdir -p "$out"
    mv "$work/runner" "$out/runner"
fi
echo "$out/runner"
