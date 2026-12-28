#!/usr/bin/env bash
# Pre-Registered Glitch-Honest 4-Bit Silicon Shootout (Nangate45 45 nm, 200 MHz, $0 local Docker).
# Runs inside ghcr.io/librelane/librelane:3.0.17 (--network none).
# Scratch directory: /dev/shm/r2-4bit-sdf-shootout (never /tmp).
# Never modifies hardware/r2_tile/r2_4way_pnr/ or other golden directories.
set -euo pipefail

WORK="${WORK:-/dev/shm/r2-4bit-sdf-shootout}"
PERIOD_NS="${PERIOD_NS:-5.0}"
MODE="${1:-full}"  # "rtl-only" or "full"

if [[ ! -v R2_4BIT_CONTAINER ]]; then
    mkdir -p "$WORK"
    python3 experiments/r2_4bit_sdf_shootout/model.py "$WORK/vec"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R2_4BIT_CONTAINER=1 \
        -e PERIOD_NS="$PERIOD_NS" \
        -e TMPDIR=/work \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/experiments/r2_4bit_sdf_shootout/run_shootout.sh "$MODE"
    exit 0
fi

cd /work
[ -f cells.v ] || yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /p/cells.lib; write_verilog -noattr /work/cells.v' >/dev/null
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads

# Build cells_specify.v with Verilog specify IOPATH blocks (identical to Shot 2 v2 / run_r2_sdf_power.sh)
if [[ ! -f /work/cells_specify.v ]]; then
python3 - <<'PY'
import re
from pathlib import Path

txt = Path("/work/cells.v").read_text()
mods = re.split(r"(?=^module\s+)", txt, flags=re.M)
out = ["`timescale 1ns/1ps\n"]
for m in mods:
    if not m.strip():
        continue
    hdr = re.search(r"^module\s+(\w+)\s*\(([^)]*)\);", m, flags=re.M)
    if not hdr:
        out.append(m)
        continue
    ins = re.findall(r"^\s*input\s+(?:\[[^\]]+\]\s+)?(\w+)\s*;", m, flags=re.M)
    outs = re.findall(r"^\s*output\s+(?:\[[^\]]+\]\s+)?(\w+)\s*;", m, flags=re.M)
    spec_lines = []
    if "CK" in ins:
        for o in outs:
            spec_lines.append(f"    (posedge CK => ({o} +: D)) = (0.0, 0.0);")
            if "RN" in ins:
                spec_lines.append(f"    (negedge RN => ({o} +: 1'b0)) = (0.0, 0.0);")
            if "SN" in ins:
                spec_lines.append(f"    (negedge SN => ({o} +: 1'b1)) = (0.0, 0.0);")
    else:
        for i in ins:
            for o in outs:
                spec_lines.append(f"    ({i} => {o}) = (0.0, 0.0);")
    if spec_lines:
        spec_blk = "  specify\n" + "\n".join(spec_lines) + "\n  endspecify\n"
        m = re.sub(r"\bendmodule\b", spec_blk + "endmodule", m, count=1)
    out.append(m)

Path("/work/cells_specify.v").write_text("".join(out))
print("Built /work/cells_specify.v")
PY
fi

# ============================================================================
# Testbenches (Suite A: raw 16-PE, Suite B: g=32 routed rescaler, ZD + SDF)
# ============================================================================

cat > /work/tb_suite_a_zd.sv <<'EOF'
`timescale 1ps/1ps
module tb_r3_pe;
    localparam int WW = `WW;
    reg clk = 0, rst = 1, clear = 0, acc_en = 0;
    reg [31:0]   x_vec = 32'd0;
    reg [WW-1:0] w_vec = '0;
    wire [127:0] y_fold;
    reg [31:0]   x_mem [0:511];
    reg [WW-1:0] w_mem [0:511];
`ifdef HAS_W4MODE
    reg w4_mode = 1'b1;
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .w4_mode(w4_mode), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
`else
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
`endif
    reg [127:0] running_hash = 128'd0;
    always #2500 clk = ~clk;
    integer cyc;
    initial begin
        $readmemh(`X_HEX, x_mem);
        $readmemh(`W_HEX, w_mem);
        $dumpfile("mode1_complex.vcd");
        $dumpvars(0, dut);
        repeat (4) @(negedge clk);
        rst = 0;
        for (cyc = 0; cyc < 512; cyc = cyc + 1) begin
            @(negedge clk);
            acc_en = 1;
            clear = ((cyc & 31) == 0);
            x_vec = x_mem[cyc];
            w_vec = w_mem[cyc];
            if ((cyc & 31) == 31) begin
                @(posedge clk);
                #1;
                running_hash = {running_hash[126:0], running_hash[127]} ^ y_fold;
            end
        end
        @(negedge clk);
        acc_en = 0;
        clear = 0;
        repeat (4) @(negedge clk);
        running_hash = running_hash ^ y_fold;
        $display("SIM_TIME_PS %0t", $time);
        $display("FINAL_HASH %h", running_hash);
        $finish;
    end
endmodule
EOF

cat > /work/tb_suite_a_sdf.sv <<'EOF'
`timescale 1ns/1ps
module tb_r3_pe;
    localparam int WW = `WW;
    reg clk = 0, rst = 1, clear = 0, acc_en = 0;
    reg [31:0]   x_vec = 32'd0;
    reg [WW-1:0] w_vec = '0;
    wire [127:0] y_fold;
    reg [31:0]   x_mem [0:511];
    reg [WW-1:0] w_mem [0:511];
`ifdef HAS_W4MODE
    reg w4_mode = 1'b1;
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .w4_mode(w4_mode), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
`else
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
`endif
    reg [127:0] running_hash = 128'd0;
    always #2.5 clk = ~clk;
    integer cyc;
    initial begin
        $sdf_annotate("route.sdf", dut, , "sdf_annot.log", "TYPICAL");
        $readmemh(`X_HEX, x_mem);
        $readmemh(`W_HEX, w_mem);
        $dumpfile("mode1_sdf.vcd");
        $dumpvars(0, dut);
        repeat (4) @(negedge clk);
        rst = 0;
        for (cyc = 0; cyc < 512; cyc = cyc + 1) begin
            @(negedge clk);
            acc_en = 1;
            clear = ((cyc & 31) == 0);
            x_vec = x_mem[cyc];
            w_vec = w_mem[cyc];
            if ((cyc & 31) == 31) begin
                @(posedge clk);
                #2.0;
                running_hash = {running_hash[126:0], running_hash[127]} ^ y_fold;
            end
        end
        @(negedge clk);
        acc_en = 0;
        clear = 0;
        repeat (4) @(negedge clk);
        running_hash = running_hash ^ y_fold;
        $display("SIM_TIME_NS %0.3f", $realtime);
        $display("FINAL_HASH %h", running_hash);
        $finish;
    end
endmodule
EOF

cat > /work/tb_suite_b_zd.sv <<'EOF'
`timescale 1ps/1ps
module tb_r3_pe;
    localparam int WW = `WW;
    localparam int SW = `SW;
    reg clk = 0, rst = 1, clear = 0, acc_en = 0, group_done = 0;
    reg [31:0]   x_vec = 32'd0;
    reg [WW-1:0] w_vec = '0;
    reg [SW-1:0] scale_vec = '0;
    wire [127:0] y_fold;
    reg [31:0]   x_mem [0:511];
    reg [WW-1:0] w_mem [0:511];
    reg [SW-1:0] s_mem [0:15];
`ifdef HAS_W4MODE
    reg w4_mode = 1'b1;
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .group_done(group_done), .w4_mode(w4_mode), .x_vec(x_vec), .w_vec(w_vec), .scale_vec(scale_vec), .y_fold(y_fold));
`else
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .group_done(group_done), .x_vec(x_vec), .w_vec(w_vec), .scale_vec(scale_vec), .y_fold(y_fold));
`endif
    reg [127:0] running_hash = 128'd0;
    always #2500 clk = ~clk;
    integer cyc;
    initial begin
        $readmemh(`X_HEX, x_mem);
        $readmemh(`W_HEX, w_mem);
        $readmemh(`S_HEX, s_mem);
        $dumpfile("mode1_complex.vcd");
        $dumpvars(0, dut);
        repeat (4) @(negedge clk);
        rst = 0;
        for (cyc = 0; cyc < 512; cyc = cyc + 1) begin
            @(negedge clk);
            acc_en = 1;
            clear = ((cyc & 31) == 0);
            group_done = ((cyc & 31) == 31);
            x_vec = x_mem[cyc];
            w_vec = w_mem[cyc];
            scale_vec = s_mem[cyc >> 5];
            if (cyc >= 32 && ((cyc & 31) == 10)) begin
                @(posedge clk);
                #1;
                running_hash = {running_hash[126:0], running_hash[127]} ^ y_fold;
            end
        end
        @(negedge clk);
        acc_en = 0;
        clear = 0;
        group_done = 0;
        repeat (10) @(negedge clk);
        running_hash = running_hash ^ y_fold;
        $display("SIM_TIME_PS %0t", $time);
        $display("FINAL_HASH %h", running_hash);
        $finish;
    end
endmodule
EOF

cat > /work/tb_suite_b_sdf.sv <<'EOF'
`timescale 1ns/1ps
module tb_r3_pe;
    localparam int WW = `WW;
    localparam int SW = `SW;
    reg clk = 0, rst = 1, clear = 0, acc_en = 0, group_done = 0;
    reg [31:0]   x_vec = 32'd0;
    reg [WW-1:0] w_vec = '0;
    reg [SW-1:0] scale_vec = '0;
    wire [127:0] y_fold;
    reg [31:0]   x_mem [0:511];
    reg [WW-1:0] w_mem [0:511];
    reg [SW-1:0] s_mem [0:15];
`ifdef HAS_W4MODE
    reg w4_mode = 1'b1;
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .group_done(group_done), .w4_mode(w4_mode), .x_vec(x_vec), .w_vec(w_vec), .scale_vec(scale_vec), .y_fold(y_fold));
`else
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .group_done(group_done), .x_vec(x_vec), .w_vec(w_vec), .scale_vec(scale_vec), .y_fold(y_fold));
`endif
    reg [127:0] running_hash = 128'd0;
    always #2.5 clk = ~clk;
    integer cyc;
    initial begin
        $sdf_annotate("route.sdf", dut, , "sdf_annot.log", "TYPICAL");
        $readmemh(`X_HEX, x_mem);
        $readmemh(`W_HEX, w_mem);
        $readmemh(`S_HEX, s_mem);
        $dumpfile("mode1_sdf.vcd");
        $dumpvars(0, dut);
        repeat (4) @(negedge clk);
        rst = 0;
        for (cyc = 0; cyc < 512; cyc = cyc + 1) begin
            @(negedge clk);
            acc_en = 1;
            clear = ((cyc & 31) == 0);
            group_done = ((cyc & 31) == 31);
            x_vec = x_mem[cyc];
            w_vec = w_mem[cyc];
            scale_vec = s_mem[cyc >> 5];
            if (cyc >= 32 && ((cyc & 31) == 10)) begin
                @(posedge clk);
                #2.0;
                running_hash = {running_hash[126:0], running_hash[127]} ^ y_fold;
            end
        end
        @(negedge clk);
        acc_en = 0;
        clear = 0;
        group_done = 0;
        repeat (10) @(negedge clk);
        running_hash = running_hash ^ y_fold;
        $display("SIM_TIME_NS %0.3f", $realtime);
        $display("FINAL_HASH %h", running_hash);
        $finish;
    end
endmodule
EOF

cat > /work/run_sdf_export.tcl <<'EOF'
read_lef /p/NangateOpenCellLibrary.tech.lef
read_lef /p/NangateOpenCellLibrary.macro.mod.lef
read_liberty /p/cells.lib
read_db route.odb
read_spef route.spef
create_clock -name clk -period $::env(PERIOD_NS) [get_ports clk]
set_propagated_clock [all_clocks]
write_sdf -divider / -include_typ route.sdf
EOF

cat > /work/run_sdf_power.tcl <<'EOF'
read_lef /p/NangateOpenCellLibrary.tech.lef
read_lef /p/NangateOpenCellLibrary.macro.mod.lef
read_liberty /p/cells.lib
read_db route.odb
read_spef route.spef
create_clock -name clk -period $::env(PERIOD_NS) [get_ports clk]
set_propagated_clock [all_clocks]
read_vcd -scope tb_r3_pe/dut mode1_sdf.vcd
report_activity_annotation -report_unannotated
report_power -digits 6
EOF

run_one() {
    local suite="$1" name="$2" ww="$3" sw="$4" opt="$5" pre_guard="$6" post_guard="$7" x_hex="$8" w_hex="$9" s_hex="${10}" extra_def="${11}"
    local d="/work/rt_${name}"
    mkdir -p "$d"
    cd "$d"

    local tb_zd="/work/tb_suite_a_zd.sv"
    local tb_sdf="/work/tb_suite_a_sdf.sv"
    local scale_defs=""
    if [[ "$suite" != "A" ]]; then
        tb_zd="/work/tb_suite_b_zd.sv"
        tb_sdf="/work/tb_suite_b_sdf.sv"
        scale_defs="-DSW=$sw -DS_HEX=\"$s_hex\""
    fi

    # 1. RTL parity check against independent Python golden model
    iverilog -g2012 -DDUT="$name" -DWW="$ww" -DX_HEX="\"$x_hex\"" -DW_HEX="\"$w_hex\"" $scale_defs $extra_def \
        -o rtl_sim /repo/experiments/r2_4bit_sdf_shootout/tiles_4bit.sv "$tb_zd" 2>rtl_iverilog.err
    local rtl_out rtl_hash exp_hash
    rtl_out=$(vvp rtl_sim)
    rtl_hash=$(printf '%s\n' "$rtl_out" | grep '^FINAL_HASH' | tail -1)
    exp_hash=$(cat "/work/vec/${name}.hash")
    if [[ "$rtl_hash" != "$exp_hash" ]]; then
        echo "FAIL_MODEL_PARITY $name rtl='$rtl_hash' exp='$exp_hash'" >&2
        return 1
    fi

    if [[ "$MODE" == "rtl-only" ]]; then
        # Also run fast Yosys pre-synth multiplier assertion check
        yosys -p "
read_liberty -lib /p/cells.lib
read_verilog -sv /repo/experiments/r2_4bit_sdf_shootout/tiles_4bit.sv
hierarchy -check -top $name
proc; opt; check -assert
$pre_guard
flatten; opt; check -assert
$post_guard
stat
" > rtl_check_yosys.log 2>&1
        local mul_cnt
        mul_cnt=$(python3 -c "import re; s=open('rtl_check_yosys.log').read(); m=re.findall(r'^\s+(\d+)\s+\$mul\b', s, re.M); print(m[-1] if m else '0')")
        printf "RTL_OK %-26s | suite=%-5s | hash=%s | pre_mul=%s\n" "$name" "$suite" "${rtl_hash#FINAL_HASH }" "$mul_cnt"
        return 0
    fi

    # 2. Yosys synthesis + ABC mapping (identical flow to Shot 2 v2, with multiplier assertions)
    if [[ ! -f mapped.v ]]; then
        yosys -p "
read_liberty -lib /p/cells.lib
read_verilog -sv /repo/experiments/r2_4bit_sdf_shootout/tiles_4bit.sv
hierarchy -check -top $name
proc; opt; check -assert
$pre_guard
flatten; opt; check -assert
$post_guard
stat
synth -top $name -noabc $opt
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr /work/loads -D 5000
clean; flatten; clean
select -assert-none t:\$mul t:\$macc
hilomap -hicell LOGIC1_X1 Z -locell LOGIC0_X1 Z
stat -liberty /p/cells.lib
write_verilog -noattr mapped.v
" > map.log 2>&1
    fi

    local map_area die_um
    map_area=$(grep 'Chip area for' map.log | tail -1 | grep -o '[0-9.]*$')
    die_um=$(python3 -c "import math; print(int(math.ceil((float('$map_area')/0.44)**0.5/4)*4 + 12))")
    python3 -c 'import re;print(re.sub(r"^  (wire|output|input) signed ",r"  \1 ",open("mapped.v").read(),flags=re.M))' > structural.v

    # 3. OpenROAD full physical P&R + OpenRCX SPEF extraction
    if [[ ! -f route.odb || ! -f route.spef || ! -f gates.v ]]; then
        STAGE=pnr TOP="$name" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
            openroad -no_init -threads 3 -exit /repo/hardware/r3_complex_pe/pnr.tcl > pnr.log 2>&1
    fi

    # 4. Zero-delay post-route gate sim + OpenROAD report_power
    iverilog -g2012 -DDUT="$name" -DWW="$ww" -DX_HEX="\"$x_hex\"" -DW_HEX="\"$w_hex\"" $scale_defs $extra_def \
        -o gl_sim /work/cells.v gates.v "$tb_zd" 2>gl_iverilog.err
    local gl_out gl_hash sim_time_ps
    gl_out=$(vvp gl_sim)
    gl_hash=$(printf '%s\n' "$gl_out" | grep '^FINAL_HASH' | tail -1)
    sim_time_ps=$(printf '%s\n' "$gl_out" | grep '^SIM_TIME_PS' | tail -1)
    sim_time_ps="${sim_time_ps#SIM_TIME_PS }"
    STAGE=power_mode1 TOP="$name" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
        openroad -no_init -threads 2 -exit /repo/hardware/r3_complex_pe/pnr.tcl > power.log 2>&1

    # 5. Extracted-parasitic SDF export + SDF gate sim + SDF glitch power
    openroad -no_init -threads 2 -exit /work/run_sdf_export.tcl > sdf_export.log 2>&1
    iverilog -g2012 -gspecify -ginterconnect -Ttyp -DDUT="$name" -DWW="$ww" -DX_HEX="\"$x_hex\"" -DW_HEX="\"$w_hex\"" $scale_defs $extra_def \
        -o gl_sdf_sim /work/cells_specify.v gates.v "$tb_sdf" 2>sdf_iverilog.err
    local sdf_out sdf_hash sim_time_ns
    sdf_out=$(vvp gl_sdf_sim)
    sdf_hash=$(printf '%s\n' "$sdf_out" | grep '^FINAL_HASH' | tail -1)
    sim_time_ns=$(printf '%s\n' "$sdf_out" | grep '^SIM_TIME_NS' | tail -1)
    sim_time_ns="${sim_time_ns#SIM_TIME_NS }"
    openroad -no_init -threads 2 -exit /work/run_sdf_power.tcl > power_sdf.log 2>&1

    # 6. Collect structured per-tile metrics JSON
    python3 - "$suite" "$name" "$opt" "$rtl_hash" "$gl_hash" "$sdf_hash" "$exp_hash" "$map_area" "$die_um" "$PERIOD_NS" "$sim_time_ps" "$sim_time_ns" <<'PY'
import hashlib, json, re, sys
from pathlib import Path

suite, name, yosys_opt, rtl_h, gl_h, sdf_h, exp_h, map_area, die_um, period_ns, sim_ps, sim_ns = sys.argv[1:13]
period_ns = float(period_ns)
sim_time_ns = float(sim_ns)
pnr = Path("pnr.log").read_text()
pwr_zd = Path("power.log").read_text()
pwr_sdf = Path("power_sdf.log").read_text()
map_txt = Path("map.log").read_text()
drc_txt = Path("drc.rpt").read_text() if Path("drc.rpt").exists() else ""
ant_txt = Path("antenna.rpt").read_text() if Path("antenna.rpt").exists() else ""
sdf_log = Path("sdf_annot.log").read_text() if Path("sdf_annot.log").exists() else ""

# Extract pre-synth $mul count from first stat block (before synth -top)
pre_synth_part = map_txt.split("Executing SYNTH pass")[0]
mul_matches = re.findall(r"^\s+(\d+)\s+\$mul\b", pre_synth_part, re.M)
macc_matches = re.findall(r"^\s+(\d+)\s+\$macc\b", pre_synth_part, re.M)
pre_mul_count = int(mul_matches[-1]) if mul_matches else 0
pre_macc_count = int(macc_matches[-1]) if macc_matches else 0

area = float(re.findall(r"Design area ([0-9.]+)", pnr)[-1])
fmax_matches = re.findall(r"fmax = ([0-9.]+)", pnr)
fmax_reg = float(fmax_matches[0]) if len(fmax_matches) >= 1 else 0.0
fmax_ports = float(fmax_matches[-1]) if fmax_matches else 0.0
drc = len(re.findall(r"^violation", drc_txt, re.M))
ant = len(re.findall(r"^\[ERROR|^violation", ant_txt, re.M | re.I))

def parse_pwr(txt: str):
    total_w = float(re.findall(r"^Total\s+\S+\s+\S+\s+\S+\s+(\S+)", txt, re.M)[-1])
    groups = {}
    for g in ("Sequential", "Combinational", "Clock", "Total"):
        m = re.findall(r"^" + g + r"\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)", txt, re.M)
        if m:
            groups[g] = [float(x) * 1e3 for x in m[-1]]  # mW: [int, sw, leak, tot]
    ann_m = re.findall(r"Annotated (\d+) pin activities", txt)
    unann_m = re.findall(r"(\d+) unannotated", txt, re.I)
    pj_steady = total_w * 1e12 / (16.0 * (1e9 / period_ns))
    # Exact total energy over full simulation divided by exact 512*16 = 8192 MACs
    pj_exact_mac = (total_w * sim_time_ns * 1e-9 * 1e12) / (512.0 * 16.0)
    return {
        "total_mw": round(total_w * 1e3, 6),
        "pj_per_mac": round(pj_steady, 6),
        "exact_active_pj_per_mac": round(pj_exact_mac, 6),
        "groups_mw": groups,
        "annotated_pins": int(ann_m[-1]) if ann_m else 0,
        "unannotated_pins": int(unann_m[-1]) if unann_m else 0,
    }

zd = parse_pwr(pwr_zd)
sdf = parse_pwr(pwr_sdf)

gates_txt = Path("gates.v").read_text()
dff_routed = len(re.findall(r"^\s*DFF\w*\s+", gates_txt, re.M))
sdf_warns = len(re.findall(r"warning|error", sdf_log, re.I))

rec = {
    "suite": suite,
    "name": name,
    "yosys_opt": yosys_opt,
    "pre_synth_mul_cells": pre_mul_count,
    "pre_synth_macc_cells": pre_macc_count,
    "mapped_area_um2": float(map_area),
    "die_um": int(die_um),
    "area_um2": area,
    "area_per_pe_um2": round(area / 16.0, 2),
    "dff_routed": dff_routed,
    "fmax_reg_mhz": fmax_reg,
    "fmax_ports_mhz": fmax_ports,
    "drc": drc,
    "antenna_violations": ant,
    "sim_time_ns": sim_time_ns,
    "parity_model_rtl": "EXACT" if rtl_h == exp_h else "MISMATCH",
    "parity_rtl_gl_zd": "EXACT" if rtl_h == gl_h else "MISMATCH",
    "parity_rtl_gl_sdf": "EXACT" if rtl_h == sdf_h else "MISMATCH",
    "hash": rtl_h.split()[-1],
    "zd": zd,
    "sdf": sdf,
    "sdf_glitch_multiplier": round(sdf["pj_per_mac"] / zd["pj_per_mac"], 4),
    "sdf_annot_warnings": sdf_warns,
    "route_odb_sha256_16": hashlib.sha256(Path("route.odb").read_bytes()).hexdigest()[:16],
    "gates_v_sha256_16": hashlib.sha256(gates_txt.encode()).hexdigest()[:16],
}
Path(f"/work/metrics_{name}.json").write_text(json.dumps(rec, indent=2) + "\n")
print(
    f"[{suite:4s}] {name:25s} | mul={pre_mul_count:2d} | area={area:7.0f} um2 | ff={dff_routed:4d} | "
    f"fmax={fmax_ports:6.2f} MHz | ZD={zd['pj_per_mac']:.4f} | SDF={sdf['pj_per_mac']:.4f} ({rec['sdf_glitch_multiplier']:.2f}x) | "
    f"drc={drc} | ant={ant} | {rec['parity_rtl_gl_zd']}/{rec['parity_rtl_gl_sdf']} | unann={zd['unannotated_pins']}/{sdf['unannotated_pins']}"
)
PY
}

echo "=== 4-Bit Silicon Shootout ($MODE) @ 200 MHz (Nangate45 45 nm) ==="

# Batch 1: Suite A (R2 4-bit tiles + Booth anchor)
run_one A t16_r2_dual_m4     32 0 ""       "select -assert-none r2_log8_prod/t:\$mul r2_log8_prod/t:\$macc" "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8.hex /work/vec/w_log4_in8.hex   "" "-DHAS_W4MODE" &
run_one A t16_r2_log4_opt    16 0 ""       "select -assert-none r2_log8_prod/t:\$mul r2_log8_prod/t:\$macc" "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8.hex /work/vec/w_log4_opt.hex   "" "" &
run_one A t16_r2_log4_step4  16 0 ""       "select -assert-none r2_log8_prod/t:\$mul r2_log8_prod/t:\$macc" "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8.hex /work/vec/w_log4_step4.hex "" "" &
run_one A t16_w4int4_booth   16 0 "-booth" ""                                                               "select -assert-count 16 t:\$mul"      /work/vec/x_int8.hex /work/vec/w_int4.hex       "" "" &
wait

# Batch 2: Suite A (fair non-Booth INT4 & FP4) + Suite B (first 2 R2 g32)
run_one A t16_w4int4_nobooth      16 0  "" ""                                                               "select -assert-count 16 t:\$mul"      /work/vec/x_int8.hex /work/vec/w_int4.hex       ""                   "" &
run_one A t16_w4fp4_a8fp8         16 0  "" ""                                                               "select -assert-count 16 t:\$mul"      /work/vec/x_fp8.hex  /work/vec/w_fp4.hex        ""                   "" &
run_one B t16_r2_dual_m4_g32      32 64 "" "select -assert-none r2_log8_prod/t:\$mul r2_log8_prod/t:\$macc" "select -assert-count 4 t:\$mul; select -assert-none t:\$macc" /work/vec/x_log8.hex /work/vec/w_log4_in8.hex /work/vec/scale_g32.hex "-DHAS_W4MODE" &
run_one B t16_r2_log4_opt_g32     16 64 "" "select -assert-none r2_log8_prod/t:\$mul r2_log8_prod/t:\$macc" "select -assert-count 4 t:\$mul; select -assert-none t:\$macc" /work/vec/x_log8.hex /work/vec/w_log4_opt.hex /work/vec/scale_g32.hex "" &
wait

# Batch 3: Suite B (remaining 3 g32 tiles) + Suite B-E8M0 (first tile)
run_one B    t16_r2_log4_step4_g32  16 64 "" "select -assert-none r2_log8_prod/t:\$mul r2_log8_prod/t:\$macc" "select -assert-count 4 t:\$mul; select -assert-none t:\$macc" /work/vec/x_log8.hex /work/vec/w_log4_step4.hex /work/vec/scale_g32.hex "" &
run_one B    t16_w4int4_nobooth_g32 16 64 "" ""                                                               "select -assert-count 20 t:\$mul"                              /work/vec/x_int8.hex /work/vec/w_int4.hex       /work/vec/scale_g32.hex "" &
run_one B    t16_w4fp4_a8fp8_g32    16 64 "" ""                                                               "select -assert-count 20 t:\$mul"                              /work/vec/x_fp8.hex  /work/vec/w_fp4.hex        /work/vec/scale_g32.hex "" &
run_one E8M0 t16_r2_dual_m4_e8m0    32 32 "" "select -assert-none r2_log8_prod/t:\$mul r2_log8_prod/t:\$macc" "select -assert-none t:\$mul t:\$macc"                         /work/vec/x_log8.hex /work/vec/w_log4_in8.hex   /work/vec/scale_e8m0.hex "-DHAS_W4MODE" &
wait

# Batch 4: Suite B-E8M0 (remaining 2 sensitivity tiles)
run_one E8M0 t16_w4int4_nobooth_e8m0 16 32 "" "" "select -assert-count 16 t:\$mul" /work/vec/x_int8.hex /work/vec/w_int4.hex /work/vec/scale_e8m0.hex "" &
run_one E8M0 t16_w4fp4_a8fp8_e8m0    16 32 "" "" "select -assert-count 16 t:\$mul" /work/vec/x_fp8.hex  /work/vec/w_fp4.hex  /work/vec/scale_e8m0.hex "" &
wait

echo "=== ALL 14 SHOOTOUT TILES ($MODE) COMPLETE ==="
