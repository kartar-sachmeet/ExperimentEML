#!/usr/bin/env bash
# R3 Pillar 5: TPU-Style SparseCore MoE Router + Bin-Packer Verification & Nangate45 Synthesis
set -euo pipefail

WORK="${WORK:-/dev/shm/r3-tpu-sparsecore}"

if [[ ! -v R3_SC_CONTAINER ]]; then
    mkdir -p "$WORK"
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_sparsecore/gen_vectors.py --out-dir "$WORK"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R3_SC_CONTAINER=1 \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r3_tpu_sparsecore/run_pillar5.sh
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_sparsecore/report_pillar5.py --work-dir "$WORK"
    exit 0
fi

echo '8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  /p/cells.lib' | sha256sum -c -

# 1. Bit-exact Icarus Verilog simulation of 32 Zipf-skewed DeepSeek-V3 MoE tokens (256 experts, top-8)
iverilog -g2012 -s tb_sparsecore -o /work/sim_sparsecore \
    /repo/hardware/r3_tpu_sparsecore/sparsecore.sv \
    /repo/hardware/r3_tpu_sparsecore/tb_sparsecore.sv
vvp /work/sim_sparsecore | tee /work/sim_sparsecore.log

printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads

# 2. Nangate45 synthesis + strict zero-multiplier assertion + OpenSTA for r3_sparsecore
mkdir -p /work/syn_sc
cd /work/syn_sc
cat > sta.tcl <<'EOF'
read_liberty /p/cells.lib
read_verilog mapped.v
link_design r3_sparsecore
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
read_verilog -sv /repo/hardware/r3_tpu_sparsecore/sparsecore.sv
hierarchy -check -top r3_sparsecore
proc; opt; check -assert
select -assert-none t:\$mul t:\$macc
synth -noabc
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr /work/loads -D 1000
clean
rename -top r3_sparsecore
stat -liberty /p/cells.lib
write_verilog -noattr mapped.v
" > map.log
sta -no_init -exit sta.tcl > sta.log
echo "Synthesized & timed r3_sparsecore (zero multipliers asserted!)"
