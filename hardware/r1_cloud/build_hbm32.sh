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
options=()
case "$variant" in
    hbm32) reads=3 ;;
    direct32|direct32_log8|direct32_log8_v2|direct32_log8_v2_b2|direct32_log8_v2_b4)
        reads=4
        export R1_VECTOR=1
        options=(--guarded)
        if [[ $variant == direct32_log8* ]]; then R1_WIDE_SCRATCH=1; fi
        case ${R1_WIDE_SCRATCH:-1} in
            1) options+=(--wide-scratch) ;;
            0) ;;
            *) echo "expected R1_WIDE_SCRATCH=0 or 1" >&2; exit 2 ;;
        esac
        case ${R1_ROM_ROPE_CACHE:-0} in
            1) options+=(--rope-cache) ;;
            0) ;;
            *) echo "expected R1_ROM_ROPE_CACHE=0 or 1" >&2; exit 2 ;;
        esac ;;
    *) echo "expected hbm32, direct32, direct32_log8, direct32_log8_v2, direct32_log8_v2_b2 or direct32_log8_v2_b4" >&2; exit 2 ;;
esac
mkdir "$out"
python3 -m hardware.r1_cloud.prepare "$hdk" "$variant" "${options[@]}" | tee "$out/prepare.log"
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
if [[ $variant == direct32 || $variant == direct32_log8* ]]; then
    grep -F 'R1_BANKS=16' synth_cl_mem_perf.tcl | grep -F 'R1_DIRECT32' | grep -F R1_VECTOR | grep -F R1_GUARDED
fi
if [[ $variant == direct32_log8* ]]; then
    grep -F R1_LOG8 synth_cl_mem_perf.tcl
    test -f "$CL_DIR/design/r1/r1_scratch_candidate_r1_scratch_candidate.sv"
fi
if [[ $variant == direct32_log8_v2* ]]; then
    grep -Fw R1_LOG8_K2 synth_cl_mem_perf.tcl | grep -Fw R1_LOG8_V2 | grep -Fw R1_WIDE_SCRATCH | grep -Fw R1_SCRATCH_L2
    test -f "$CL_DIR/design/r1/r1_log8_vector.sv"
fi
if [[ $variant == direct32_log8_v2_b4 ]]; then
    grep -Fw R1_BATCH4 synth_cl_mem_perf.tcl | grep -Fw R1_LOG8_BATCH | grep -Fw R1_ULTRA_SCRATCH
    test -f "$CL_DIR/design/r1/r1_r1_system_quad.sv"
elif [[ $variant == direct32_log8_v2_b2 ]]; then
    grep -Fw R1_BATCH2 synth_cl_mem_perf.tcl | grep -Fw R1_LOG8_BATCH | grep -Fw R1_ULTRA_SCRATCH
    test -f "$CL_DIR/design/r1/r1_r1_system_dual.sv"
elif grep -Ew 'R1_BATCH2|R1_BATCH4' synth_cl_mem_perf.tcl; then
    echo "unexpected B=2/B=4 define in a B=1 build" >&2; exit 1
fi
if [[ ${R1_ROM_ROPE_CACHE:-0} == 1 ]]; then
    grep -Fw R1_ROM_ROPE_CACHE synth_cl_mem_perf.tcl
elif grep -Fw R1_ROM_ROPE_CACHE synth_cl_mem_perf.tcl; then
    echo "unexpected R1_ROM_ROPE_CACHE define" >&2; exit 1
fi
sha256sum "$CL_DIR"/design/r1/*.sv "$CL_DIR"/design/cl_mem_{perf,hbm_axi4}.sv >"$out/inputs.sha256"
tag=$(date -u +%Y_%m_%d-%H%M%S)
impl_opts=()
if [[ -n "${R1_PLACE_DIRECT:-}" ]]; then impl_opts+=(--place "$R1_PLACE_DIRECT"); fi
if [[ -n "${R1_PHY_OPT_DIRECT:-}" ]]; then impl_opts+=(--phy_opt "$R1_PHY_OPT_DIRECT"); fi
if [[ -n "${R1_ROUTE_DIRECT:-}" ]]; then impl_opts+=(--route "$R1_ROUTE_DIRECT"); fi
for flow in SynthCL ImplCL; do
    ./aws_build_dcp_from_cl.py --cl=cl_mem_perf --mode=xdma_shell --aws_clk_gen \
        --flow="$flow" --tag="$tag" --clock_recipe_hbm=H0 "${impl_opts[@]}" >"$out/$flow.log" 2>&1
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
if [[ $variant == direct32 || $variant == direct32_log8* ]]; then
    exec python3 "$repo/hardware/r1_cloud/direct32_signoff.py" "$dcp" "$out/signoff" --variant "$variant"
fi
vivado -mode batch -source "$repo/hardware/r1_cloud/audit.tcl" -tclargs "$dcp" "$out" hbm32
echo 'Review routing, constraints, CDC, unconstrained paths, pulse width and DRC before packaging.'
