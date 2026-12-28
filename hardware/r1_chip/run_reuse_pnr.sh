#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
# Reuse the original ORFS platform read-only. Each run gets its own directory.
root=/tmp/r1-reuse-pnr
mkdir -p "$root"
work=$(mktemp -d "$root/run.XXXXXXXX")
echo "Results in $work"
corners=${CORNERS:-$root/lib}
mkdir -p "$work/lib"
for corner in ss_100C_1v60 ff_n40C_1v95; do
  name=sky130_fd_sc_hd__${corner}.lib
  if [[ -f $corners/$name ]]; then
    cp "$corners/$name" "$work/lib/"
  else
    curl -fsSL --retry 3 "https://raw.githubusercontent.com/efabless/skywater-pdk-libs-sky130_fd_sc_hd/master/timing/$name" -o "$work/lib/$name"
  fi
done
(cd "$work/lib" && sha256sum -c - <<'HASHES'
9b24f0db3967ac67b4cae1f74bb480fd47922d18d0ed577e3c121739b412c361  sky130_fd_sc_hd__ss_100C_1v60.lib
fb61d91c55a7f85b1989e8149d040b13ba5e7f5478f5bf0c3c16c5da30720139  sky130_fd_sc_hd__ff_n40C_1v95.lib
HASHES
)
controls=()
if [[ -n ${CONTROLS:-} ]]; then
  controls=(-v "$CONTROLS/r1-final-0-1x1/rc:/log:ro" -v "$CONTROLS/r1-final-1-1x1/rc:/paired:ro")
fi
image=ghcr.io/librelane/librelane:3.0.17
docker image inspect "$image" --format '{{.Id}}' >"$work/image.id"
docker run --rm --pull=never --network none -u "$(id -u):$(id -g)" \
  -v "$PWD/hardware:/repo/hardware:ro" -v "${SKY:-/tmp/r1-sky-proto}:/sky:ro" \
  "${controls[@]}" -v "$work/lib:/corners:ro" -v "$work:/work" -w /work -e HOME=/work -e PYTHONPATH=/repo -e SKY=/sky \
  -e LIB=/sky/lib/sky130_fd_sc_hd__tt_025C_1v80.lib \
  -i --entrypoint bash "$image" -eu -o pipefail <<'DOCKER'
echo "ec0e1067a35c8bf20b11e58d1e8ac53326067e4dac84a125cc1b917a3518d0d9  $LIB" | sha256sum -c -
for sedbin in /nix/store/*-gnused-*/bin; do export PATH=$sedbin:$PATH; done
src=/repo/hardware/r1_chip
mkdir flow
for f in sky.tcl fit.py inspect.sh finish.tcl preview.py postfill.tcl; do
  sed s/tt_um_r1_dot/tt_um_r1_log8_reuse/g "$src/$f" >flow/$f
done
sed -i "s/-hold_margin 0.10/-hold_margin 0.40/" flow/sky.tcl
sed -i "s/^repair_design$/repair_design -slew_margin 60 -cap_margin 60/; /^repair_timing /a repair_design -slew_margin 60 -cap_margin 60" flow/sky.tcl
sed -i "s/density 0.76/density 0.66/" flow/fit.py
sed -i "/^global_route /i set_global_routing_layer_adjustment met1-met2 0.35" flow/sky.tcl
yosys -p "
 read_verilog -sv $src/../r1_local/pe.sv $src/tt_um_r1_log8_reuse.sv
 synth -top tt_um_r1_log8_reuse -flatten
 dfflibmap -liberty $LIB
 abc -liberty $LIB -dont_use sky130_fd_sc_hd__lpflow* -dont_use sky130_fd_sc_hd__probe*
 hilomap -hicell sky130_fd_sc_hd__conb_1 HI -locell sky130_fd_sc_hd__conb_1 LO
 splitnets
 clean
 stat -liberty $LIB
 write_verilog -noattr -noexpr -nodec mapped.v
" >synth.log
python3 flow/fit.py /sky /sky/1x1.def mapped.v route
bash flow/inspect.sh /sky route "$(command -v python3)" final &
inspection=$!
# Start independent checks as soon as the well-tied database is available.
until [[ -s final/chip.cdl ]]; do
  kill -0 "$inspection" || { wait "$inspection"; exit 1; }
  sleep 2
done
export ORIGINAL=/work/final
for corner in tt_025C_1v80 ss_100C_1v60 ff_n40C_1v95; do
  mkdir "$corner"
  (
    cd "$corner"
    if [[ $corner != tt* ]]; then export LIB=/corners/sky130_fd_sc_hd__${corner}.lib; fi
    openroad -no_init -threads 2 -exit /work/flow/postfill.tcl >physical.log 2>&1
    tail -8 physical.log
  )
done
yosys -Q -p "read_liberty -ignore_miss_func -ignore_miss_dir $LIB; write_verilog -noattr cells.v" > models.log
# Physical well taps have no signal ports in the OpenROAD netlist.
echo "module sky130_fd_sc_hd__tapvpwrvgnd_1(); endmodule" >>cells.v
variants=(reuse)
if [[ -d /log && -d /paired ]]; then variants+=(log paired_log paired_int); fi
for variant in "${variants[@]}"; do
  export ORIGINAL=/${variant%%_*}
  if [[ $variant == reuse ]]; then export ORIGINAL=/work/tt_025C_1v80; fi
  mkdir "$variant"
  (cd "$variant"
   cp ../cells.v .
   python3 -m hardware.r1_chip.reuse_trace "$variant" "$ORIGINAL/routed.v" cells.v
   openroad -no_init -threads 2 -exit "$src/power.tcl" >power.log
   head coverage.rpt; tail -4 power.log)
done
wait "$inspection"
bash "$src/flat.sh" /sky "$(command -v python3)" final
python3 -m hardware.r1_chip.reuse_results >results.json
cat results.json
DOCKER
