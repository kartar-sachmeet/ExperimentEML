#!/usr/bin/env bash
# R3 Pillar 4: 8-Chip Direct-Connect ICI Torus Router Verification + Nangate45 Synthesis + OpenSTA
set -euo pipefail

WORK="${WORK:-/dev/shm/r3-tpu-ici}"

if [[ ! -v R3_ICI_CONTAINER ]]; then
    mkdir -p "$WORK"
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_ici/gen_vectors.py --out-dir "$WORK"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R3_ICI_CONTAINER=1 \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r3_tpu_ici/run_pillar4.sh
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_ici/report_pillar4.py --work-dir "$WORK"
    exit 0
fi

echo '8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  /p/cells.lib' | sha256sum -c -

# 1. Bit-exact 8-chip hardware ring/torus Icarus Verilog verification!
iverilog -g2012 -s tb_ici_8chip -o /work/sim_ici_8chip \
    /repo/hardware/r3_tpu_ici/ici_router.sv \
    /repo/hardware/r3_tpu_ici/tb_ici_8chip.sv
vvp /work/sim_ici_8chip | tee /work/sim_ici_8chip.log

printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads

# 2. Nangate45 synthesis + zero-multiplier assertion + OpenSTA for r3_ici_router (512-bit/cycle!)
mkdir -p /work/syn_ici
cd /work/syn_ici
cat > sta.tcl <<'EOF'
read_liberty /p/cells.lib
read_verilog mapped.v
link_design r3_ici_router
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
read_verilog -sv /repo/hardware/r3_tpu_ici/ici_router.sv
chparam -set LANES 16 r3_ici_router
hierarchy -check -top r3_ici_router
proc; opt; check -assert
select -assert-none t:\$mul t:\$macc
synth -noabc
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr /work/loads -D 1000
clean
rename -top r3_ici_router
stat -liberty /p/cells.lib
write_verilog -noattr mapped.v
" > map.log
sta -no_init -exit sta.tcl > sta.log
echo "Synthesized & timed r3_ici_router (512-bit/cycle, zero multipliers asserted!)"
