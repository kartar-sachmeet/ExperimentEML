#!/usr/bin/env bash
# R3 Pillar 6: Unified 5-Pillar Zero-Multiplier TPU-Style R3 Chip + Deterministic VLIW Compiler
# End-to-end Icarus Verilog Verification + Nangate45 Synthesis (STRICT zero-$mul across ENTIRE chip!) + OpenSTA!
set -euo pipefail

WORK="${WORK:-/dev/shm/r3-tpu-vliw}"

if [[ ! -v R3_VLIW_CONTAINER ]]; then
    mkdir -p "$WORK"
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_vliw/vliw_compiler.py --out-dir "$WORK"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R3_VLIW_CONTAINER=1 \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r3_tpu_vliw/run_pillar6.sh
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_vliw/report_pillar6.py --work-dir "$WORK"
    exit 0
fi

echo '8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  /p/cells.lib' | sha256sum -c -
cp /repo/hardware/r2_tile/exp.hex /work/

RTL_SRCS=(
    /repo/hardware/r3_tpu_mxu/mxu.sv
    /repo/hardware/r3_tpu_vpu/vpu_epilogue.sv
    /repo/hardware/r3_tpu_dma/dma_vmem.sv
    /repo/hardware/r3_tpu_ici/ici_router.sv
    /repo/hardware/r3_tpu_sparsecore/sparsecore.sv
    /repo/hardware/r3_tpu_vliw/r3_chip_top.sv
)

# 1. Bit-exact end-to-end Icarus Verilog simulation of ALL 5 pillars under compiled VLIW schedule!
iverilog -g2012 -s tb_r3_chip -o /work/sim_r3_chip \
    "${RTL_SRCS[@]}" \
    /repo/hardware/r3_tpu_vliw/tb_r3_chip.sv
vvp /work/sim_r3_chip | tee /work/sim_r3_chip.log

printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads

# 2. Synthesize & time the ENTIRE unified 5-pillar `r3_chip_top` on Nangate45 with STRICT zero-$mul assertion!
top="r3_chip_top"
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
read_verilog -sv ${RTL_SRCS[*]}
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
echo "Synthesized & timed UNIFIED 5-pillar ${top} (ZERO multipliers across ENTIRE R3 chip asserted!)"
