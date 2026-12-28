#!/usr/bin/env bash
# End-to-end Milestone R3-1 Nangate45 Physical P&R + SPEF + Post-Route VCD Power Runner.
#
# Runs inside ghcr.io/librelane/librelane:3.0.17 (--network none) against pinned
# Nangate45 platform assets in ${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}.
#
# Usage:
#   WORK=/dev/shm/r3-pe-pnr bash hardware/r3_complex_pe/run_pnr.sh

set -euo pipefail

WORK="${WORK:-/dev/shm/r3-pe-pnr}"
PERIOD_NS="${PERIOD_NS:-5.0}"
CLK_HALF_PS="${CLK_HALF_PS:-2500}"

if [[ ! -v R3_CONTAINER ]]; then
    mkdir -p "$WORK/vec_q10" "$WORK/pe_r3_unified" "$WORK/pe_int8_complex"
    uv run --no-project --with numpy python3 hardware/r3_complex_pe/gen_vectors.py \
        --out-dir "$WORK/vec_q10" --frac-bits 10

    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R3_CONTAINER=1 \
        -e PERIOD_NS="$PERIOD_NS" \
        -e CLK_HALF_PS="$CLK_HALF_PS" \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r3_complex_pe/run_pnr.sh "$@"

    python3 hardware/r3_complex_pe/collect_report.py \
        --work-dir "$WORK" \
        --period-ns "$PERIOD_NS" \
        --out "${OUT_JSON:-docs/research/R3_1_PE_PHYSICAL_PNR.json}"
    exit 0
fi

# Verify pinned Nangate45 Liberty SHA256 (matching R2_SRAM_PHYSICAL_PNR.json)
sha256sum -c <<'HASH'
8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  /p/cells.lib
834a79295054cd4209178d1bade67c353863c47bb4b3c22ee38b862b7cec37f2  /p/NangateOpenCellLibrary.tech.lef
a43aea339f12a57a63497783e508ba16f3da2dc056d3247dec7d99707c2dedef  /p/NangateOpenCellLibrary.macro.mod.lef
521df813bf4da9d7400df33e3f680c9a328cc720830dbfca1188083741503fa5  /p/setRC.tcl
2f65fafbe2c704b378563c53a680b93cef080c2799997019d43df7d1e5a563e9  /p/rcx_patterns.rules
HASH

hw=/repo/hardware/r3_complex_pe

# 1. Generate Nangate45 Behavioral Cell Models for Post-Route Gate-Level Replay
yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /p/cells.lib; write_verilog -noattr /work/cells.v' > /work/cells_gen.log

# 2. Behavioral RTL Bit-Exact Verification (before synthesis)
iverilog -g2012 -DFRAC_BITS=10 -DCLK_HALF_PS="$CLK_HALF_PS" -s tb_r3_pe \
    -o /work/pe_r3_unified/rtl_sim "$hw/pe_r3_unified.sv" "$hw/tb_r3_pe.sv"
{
    vvp /work/pe_r3_unified/rtl_sim +vec=/work/vec_q10/r3_verify.vec
    vvp /work/pe_r3_unified/rtl_sim +vec=/work/vec_q10/r3_mode1.vec
    vvp /work/pe_r3_unified/rtl_sim +vec=/work/vec_q10/r3_mode0.vec
} | tee /work/pe_r3_unified/rtl_verify.log

iverilog -g2012 -DDUT_INT8 -DFRAC_BITS=10 -DCLK_HALF_PS="$CLK_HALF_PS" -s tb_r3_pe \
    -o /work/pe_int8_complex/rtl_sim "$hw/pe_int8_complex.sv" "$hw/tb_r3_pe.sv"
{
    vvp /work/pe_int8_complex/rtl_sim +vec=/work/vec_q10/int8_verify.vec
    vvp /work/pe_int8_complex/rtl_sim +vec=/work/vec_q10/int8_mode1.vec
    vvp /work/pe_int8_complex/rtl_sim +vec=/work/vec_q10/int8_mode0.vec
} | tee /work/pe_int8_complex/rtl_verify.log

# 3. Full Yosys Synthesis + OpenROAD P&R + SPEF + Gate-Level VCD Replay + OpenSTA Power
run_one_pe() {
    local top="$1"
    local die_um="$2"
    local dut_flag="$3"
    local vec_prefix="$4"
    local mul_guard="$5"
    local dir="/work/$top"

    cd "$dir"
    printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > loads

    echo "[$top] Running Yosys synthesis..."
    yosys -p "
read_liberty -lib /p/cells.lib
read_verilog -sv $hw/${top}.sv
hierarchy -check -top $top
proc; opt; check -assert
$mul_guard
synth -top $top -noabc
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr loads -D 5000
clean
flatten
clean
$mul_guard
hilomap -hicell LOGIC1_X1 Z -locell LOGIC0_X1 Z
stat -liberty /p/cells.lib
write_verilog -noattr mapped.v
" > map.log

    python3 -c 'import re;print(re.sub(r"^  (wire|output|input) signed ",r"  \1 ",open("mapped.v").read(),flags=re.M))' > structural.v

    echo "[$top] Running OpenROAD P&R + OpenRCX SPEF extraction (die=${die_um}x${die_um} um, period=${PERIOD_NS} ns)..."
    STAGE=pnr TOP="$top" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
        openroad -no_init -threads 8 -exit "$hw/pnr.tcl" > pnr.log 2>&1

    echo "[$top] Running Post-Route Gate-Level Icarus Verification & 512-cycle VCD generation..."
    iverilog -g2012 -DGATE_LEVEL $dut_flag -DFRAC_BITS=10 -DCLK_HALF_PS="$CLK_HALF_PS" \
        -s tb_r3_pe -o gl_sim /work/cells.v gates.v "$hw/tb_r3_pe.sv"
    {
        vvp gl_sim +vec="/work/vec_q10/${vec_prefix}_verify.vec"
        vvp gl_sim +vec="/work/vec_q10/${vec_prefix}_mode1.vec" +vcd=mode1_complex.vcd
        vvp gl_sim +vec="/work/vec_q10/${vec_prefix}_mode0.vec" +vcd=mode0_real.vcd
    } | tee gl_verify.log

    echo "[$top] Running OpenSTA Post-Route SPEF + VCD Power (Mode 1 Complex & Mode 0 Dual-Real)..."
    STAGE=power_mode1 TOP="$top" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
        openroad -no_init -threads 4 -exit "$hw/pnr.tcl" > power_mode1.log 2>&1
    STAGE=power_mode0 TOP="$top" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
        openroad -no_init -threads 4 -exit "$hw/pnr.tcl" > power_mode0.log 2>&1
}

# Matched ~40% target core utilization for both PEs (core margin = 4 um/side):
#   pe_r3_unified:  ~2,064 um^2 pre-place -> 72x72 = 5,184 um^2 core (39.8% util) -> 80x80 um die
#   pe_int8_complex: ~3,080 um^2 pre-place -> 88x88 = 7,744 um^2 core (39.8% util) -> 96x96 um die
run_one_pe "pe_r3_unified"   "80" ""           "r3"   'select -assert-none t:$mul t:$macc'
run_one_pe "pe_int8_complex" "96" "-DDUT_INT8" "int8" ""

# 4. Leaf-PE (REG_INPUTS=0) & Q14 Synthesis Ablation for Exact Area Attribution
echo "Running leaf-PE (REG_INPUTS=0) and Q14 synthesis ablation..."
cd /work
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads
yosys -p "
read_liberty -lib /p/cells.lib
read_verilog -sv $hw/pe_r3_unified.sv
chparam -set REG_INPUTS 0 pe_r3_unified
hierarchy -check -top pe_r3_unified
proc; opt; check -assert
select -assert-none t:\$mul t:\$macc
synth -top pe_r3_unified -noabc
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr /work/loads -D 5000
clean; flatten; clean
stat -liberty /p/cells.lib
" > /work/ablation_r3_leaf_q10.log

yosys -p "
read_liberty -lib /p/cells.lib
read_verilog -sv $hw/pe_r3_unified.sv
chparam -set FRAC_BITS 14 -set ACC_WIDTH 32 -set REG_INPUTS 1 pe_r3_unified
hierarchy -check -top pe_r3_unified
proc; opt; check -assert
select -assert-none t:\$mul t:\$macc
synth -top pe_r3_unified -noabc
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr /work/loads -D 5000
clean; flatten; clean
stat -liberty /p/cells.lib
" > /work/ablation_r3_reg_q14.log

yosys -p "
read_liberty -lib /p/cells.lib
read_verilog -sv $hw/pe_int8_complex.sv
chparam -set REG_INPUTS 0 pe_int8_complex
hierarchy -check -top pe_int8_complex
proc; opt; check -assert
synth -top pe_int8_complex -noabc
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr /work/loads -D 5000
clean; flatten; clean
stat -liberty /p/cells.lib
" > /work/ablation_int8_leaf_24b.log

echo "ALL P&R, GATE-LEVEL REPLAY, AND SPEF+VCD POWER STAGES COMPLETED."
