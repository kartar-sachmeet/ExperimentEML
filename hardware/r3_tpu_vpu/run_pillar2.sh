#!/usr/bin/env bash
# R3 Pillar 2: Fused 16x16 Log8 MXU + 16-Lane Streaming Zero-Multiplier VPU Epilogue
# Verification (Icarus) + Nangate45 Synthesis (Yosys + ABC, zero-$mul assertion) + OpenSTA!
set -euo pipefail

WORK="${WORK:-/dev/shm/r3-tpu-vpu}"

if [[ ! -v R3_VPU_CONTAINER ]]; then
    mkdir -p "$WORK"
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_vpu/gen_vectors.py --out-dir "$WORK"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R3_VPU_CONTAINER=1 \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r3_tpu_vpu/run_pillar2.sh
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_vpu/report_pillar2.py --work-dir "$WORK"
    exit 0
fi

echo '8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  /p/cells.lib' | sha256sum -c -
cp /repo/hardware/r2_tile/exp.hex /work/

# 1. Bit-exact Icarus Verilog simulation of fused MXU + 16-lane VPU (512 zero-bubble Q16 + Log8 outputs!)
iverilog -g2012 -s tb_mxu_vpu -o /work/sim_mxu_vpu \
    /repo/hardware/r3_tpu_mxu/mxu.sv \
    /repo/hardware/r3_tpu_vpu/vpu_epilogue.sv \
    /repo/hardware/r3_tpu_vpu/tb_mxu_vpu.sv
vvp /work/sim_mxu_vpu | tee /work/sim_mxu_vpu.log

printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads

# 2. Synthesize standalone 1-lane VPU + full fused MXU+16-lane VPU Core with STRICT zero-multiplier assertion!
for top in r3_vpu_lane r3_mxu_vpu_core; do
    mkdir -p "/work/syn_${top}"
    cd "/work/syn_${top}"
    cp /work/exp.hex .
    cat > sta.tcl <<EOF
read_liberty /p/cells.lib
read_verilog mapped.v
link_design ${top}
create_clock -name clk -period 10.0 [get_ports clk]
set_input_delay 0.0 -clock clk [all_inputs]
set_output_delay 0.0 -clock clk [all_outputs]
set_load 5.0 [all_outputs]
report_checks -path_delay max -fields {slew cap input_pins fanout} -digits 4
report_tns -digits 4
report_wns -digits 4
report_power -digits 6
exit
EOF
    yosys -p "
    read_liberty -lib /p/cells.lib
    read_verilog -sv /repo/hardware/r3_tpu_mxu/mxu.sv /repo/hardware/r3_tpu_vpu/vpu_epilogue.sv
    hierarchy -check -top ${top}
    proc; opt; check -assert
    select -assert-none t:\$mul t:\$macc
    synth -noabc
    dfflibmap -liberty /p/cells.lib
    abc -liberty /p/cells.lib -constr /work/loads -D 1000
    clean
    rename -top ${top}
    stat -liberty /p/cells.lib
    write_verilog -noattr mapped.v
    " > map.log
    sta -no_init -exit sta.tcl > sta.log
    echo "Synthesized & timed ${top} (zero multipliers asserted!)"
done
