#!/usr/bin/env bash
# Rebuild the spike in BUILD (a directory outside the repository) and check it.
#   ./run.sh BUILD         tables, RTL, netlists, simulation, 8-bit proofs, controls
#   ./run.sh BUILD full    also Link16.lean (one large kernel check, needs several GB)
# Uses the Mathlib already built in lean/.lake and never writes there.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
build=${1:?usage: run.sh BUILD [full]}
YOSYS=${YOSYS:-$(ls -d /nix/store/*-yosys-with-plugins-0.69/bin/yosys | head -1)}
IVERILOG=${IVERILOG:-$(ls -d /nix/store/*-iverilog-13.0/bin/iverilog | head -1)}
LIB=${LIB:-/tmp/ihp-sg13g2-pdk/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib}
LEAN=$HOME/.elan/toolchains/leanprover--lean4---$(cut -d: -f2 "$root/lean/lean-toolchain")/bin/lean
mkdir -p "$build"; build=$(cd "$build" && pwd)
LEAN_PATH=$build
for p in "$root"/lean/.lake/packages/*/; do LEAN_PATH+=:${p}.lake/build/lib/lean; done
export LEAN_PATH

python3 "$here/gen.py" "$build"
cp "$here"/*.lean "$build"/
cd "$build"

aig() { # module, source, name: map to standard cells, then turn the *mapped* netlist into AIGER text
  "$YOSYS" -q -p "read_verilog $2; synth -flatten -top $1; abc -liberty $LIB; opt_clean;
    tee -q -o $3.stat stat -liberty $LIB; write_verilog -noattr $3.mapped.v"
  "$YOSYS" -q -p "read_liberty -ignore_miss_func $LIB; read_verilog -overwrite $3.mapped.v;
    hierarchy -check -top $1; flatten; opt_clean; aigmap; clean; write_aiger -ascii -symbols $3.aag" \
    > "$3.log" 2>&1 || { cat "$3.log"; exit 1; }
  head -1 "$3.aag"
}
sim() {
  "$IVERILOG" -g2012 -DDUT="$1" -DN="$2" -DM="$3" -o "$1.vvp" "$here/tb.v" "$1.v"
  "$(dirname "$IVERILOG")/vvp" -n "$1.vvp" > "$1.sim"
}
aig exp8 exp8.v exp8; aig exp16 exp16.v exp16
sim exp8 8 9; sim exp16 16 17
sed "s/8'd59: y = 9'd41;/8'd59: y = 9'd42;/" exp8.v > bad_rom.v
! cmp -s exp8.v bad_rom.v
aig exp8 bad_rom.v bad_rom
python3 "$here/mutate.py" "$build"

check() { local s=$SECONDS; "$LEAN" -o "$1.olean" "$build/$1.lean"; echo "ok $1 $((SECONDS - s))s"; }
for m in Aig Fast Circuit Tables ExpTable Exp8 Exp16 Softmax Neg Mutants; do check "$m"; done
if [[ ${2:-} == full ]]; then check Link16; fi
