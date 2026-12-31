#!/usr/bin/env bash
# R3 Pillar 1: Verification + Nangate45 Yosys/ABC Synthesis + OpenSTA Timing & Fanout Audit
# Runs inside ghcr.io/librelane/librelane:3.0.17 (--network none) against pinned Nangate45 cells.lib.
set -euo pipefail

WORK="${WORK:-/dev/shm/r3-tpu-mxu}"

if [[ ! -v R3_MXU_CONTAINER ]]; then
    mkdir -p "$WORK"
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_mxu/gen_vectors.py --out-dir "$WORK"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R3_MXU_CONTAINER=1 \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r3_tpu_mxu/run_pillar1.sh
    PYTHONPATH=. .venv/bin/python hardware/r3_tpu_mxu/report_pillar1.py --work-dir "$WORK"
    exit 0
fi

echo '8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  /p/cells.lib' | sha256sum -c -

# 1. Bit-exact Icarus Verilog simulation for all 3 formats (0-bubble Tile 0 -> Tile 1 swap!)
for fmt in 0 1 2 3; do
    iverilog -g2012 -s tb_mxu -Ptb_mxu.FORMAT=$fmt -o "/work/sim_f${fmt}" \
        /repo/hardware/r3_tpu_mxu/mxu.sv /repo/hardware/r3_tpu_mxu/tb_mxu.sv
    vvp "/work/sim_f${fmt}" | tee "/work/sim_f${fmt}.log"
done

# 2. Nangate45 synthesis (Yosys + ABC) + zero-multiplier assertion on Log8 + OpenSTA timing/fanout
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads

cat > /work/sta_check.tcl <<'EOF'
read_liberty /p/cells.lib
read_verilog mapped.v
link_design r3_mxu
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

for fmt in 0 1 2 3; do
    mkdir -p "/work/syn_f${fmt}"
    cd "/work/syn_f${fmt}"
    guard=""
    if [[ $fmt -eq 0 ]]; then
        guard="select -assert-none t:\$mul t:\$macc;"
    fi
    # Synthesize hierarchical PE first (exact TPU-style regular array) and also flat MXU stats:
    yosys -p "
    read_liberty -lib /p/cells.lib
    read_verilog -sv /repo/hardware/r3_tpu_mxu/mxu.sv
    chparam -set FORMAT $fmt -set ROWS 16 -set COLS 16 r3_mxu
    hierarchy -check -top r3_mxu
    proc; opt; check -assert
    $guard
    synth -noabc
    dfflibmap -liberty /p/cells.lib
    abc -liberty /p/cells.lib -constr /work/loads -D 1000
    clean
    rename -top r3_mxu
    stat -liberty /p/cells.lib
    write_verilog -noattr mapped.v
    " > map.log
    sta -no_init -exit /work/sta_check.tcl > sta.log
    echo "Synthesized & timed format $fmt"
done
