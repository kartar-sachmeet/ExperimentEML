#!/usr/bin/env bash
# Run on an already provisioned Vivado builder after sourcing hdk_setup.sh.
# Stops at post-route reports. No AFI creation, uploads or instance management.
set -eo pipefail
cd "$(dirname "$0")/../.."
repo=$PWD
hdk=$(realpath "${1:?fresh pinned HDK directory}")
out=$(realpath -m "${2:?new evidence directory}")
[[ $(git -C "$hdk" rev-parse HEAD) == c0671419010779e0ebcc136987ba2c8fd167b063 ]]
[[ $(realpath "${HDK_DIR:?source hdk_setup.sh}") == "$hdk" ]]
vivado -version | grep -F 'v2025.2'
variant=${3:-hbm32}
case "$variant" in
    hbm32) reads=3 ;;
    direct32) reads=4 ;;
    *) echo "expected hbm32 or direct32" >&2; exit 2 ;;
esac
mkdir "$out"
python3 -m hardware.r1_cloud.prepare "$hdk" "$variant" | tee "$out/prepare.log"
bash hardware/r1_f2/check_native.sh "$hdk" "$out/native" xsim
export CL_DIR="$hdk/cl/examples/cl_r1_64"
cd "$CL_DIR/verif/scripts"
make TEST=test_r1_control AXI_MEMORY_MODEL=1 >"$out/control.log" 2>&1
grep -F "R1 OCL accepted writes=1 reads=$reads" "$out/control.log"
grep -F "R1 HBM converter released" "$out/control.log"
grep -F 'R1 CONTROL PASS' "$out/control.log"
if grep -E '^(Fatal|ERROR|Error):' "$out/control.log"; then exit 1; fi
export CL_DIR="$hdk/cl/r1stage/cl_mem_perf"
cd "$CL_DIR/build/scripts"
grep -F 'R1_HBM32' synth_cl_mem_perf.tcl | grep -F 'R1_SHORT'
if [[ $variant == direct32 ]]; then
    grep -F 'R1_BANKS=16' synth_cl_mem_perf.tcl | grep -F 'R1_DIRECT32'
fi
sha256sum "$CL_DIR"/design/r1/*.sv "$CL_DIR"/design/cl_mem_{perf,hbm_axi4}.sv >"$out/inputs.sha256"
tag=$(date -u +%Y_%m_%d-%H%M%S)
for flow in SynthCL ImplCL; do
    ./aws_build_dcp_from_cl.py --cl=cl_mem_perf --mode=xdma_shell --aws_clk_gen \
        --flow="$flow" --tag="$tag" --clock_recipe_hbm=H0 >"$out/$flow.log" 2>&1
done
shopt -s nullglob
checkpoints=(../checkpoints/*"$tag".post_route*.dcp)
if (( ${#checkpoints[@]} != 1 )); then
    echo "Expected one post-route checkpoint, found ${#checkpoints[@]}" >&2
    exit 1
fi
dcp=$(realpath "${checkpoints[0]}")
sha256sum "$dcp" >"$out/checkpoint.sha256"
cd "$out"
vivado -mode batch -source "$repo/hardware/r1_cloud/audit.tcl" -tclargs "$dcp" "$out" hbm32
echo 'Review routing, constraints, CDC, unconstrained paths, pulse width and DRC before packaging.'
