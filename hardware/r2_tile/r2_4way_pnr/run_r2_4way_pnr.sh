#!/usr/bin/env bash
# Shot 2: Fair 7-Way Post-Route 45nm Nangate45 R2 Real-Arithmetic 4x4 (16-PE, B=4) Tile P&R.
# Runs 100% locally ($0) inside ghcr.io/librelane/librelane:3.0.17 (--network none).
set -euo pipefail

WORK="${WORK:-/dev/shm/r2-4way-pnr}"
PERIOD_NS="${PERIOD_NS:-5.0}"

if [[ ! -v R2_4WAY_CONTAINER ]]; then
    mkdir -p "$WORK"
    [ -f "$WORK/vec/x_log8.hex" ] || python3 hardware/r2_tile/r2_4way_pnr/gen_matched_vectors.py "$WORK/vec"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R2_4WAY_CONTAINER=1 \
        -e PERIOD_NS="$PERIOD_NS" \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r2_tile/r2_4way_pnr/run_r2_4way_pnr.sh "$@"
    exit 0
fi

cd /work
[ -f cells.v ] || yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /p/cells.lib; write_verilog -noattr /work/cells.v' >/dev/null
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads

cat > /work/tb_tile16.sv <<'EOF'
`timescale 1ps/1ps
module tb_r3_pe;
    localparam int WW = `WW;
    reg clk = 0, rst = 1, clear = 0, acc_en = 0;
    reg [31:0] x_vec = 32'd0;
    reg [WW-1:0] w_vec = '0;
    wire [127:0] y_fold;
    reg [31:0] x_mem [0:511];
    reg [127:0] w_mem_full [0:511];
`ifdef HAS_W4MODE
    reg w4_mode = `W4MODE_VAL;
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .w4_mode(w4_mode), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
`else
    `DUT dut (.clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en), .x_vec(x_vec), .w_vec(w_vec), .y_fold(y_fold));
`endif
    reg [127:0] running_hash = 128'd0;
    always #2500 clk = ~clk;
    integer cyc;
    initial begin
        $readmemh(`X_HEX, x_mem);
        $readmemh(`W_HEX, w_mem_full);
        $dumpfile("mode1_complex.vcd");
        $dumpvars(0, dut);
        repeat (4) @(negedge clk);
        rst = 0;
        for (cyc = 0; cyc < 512; cyc = cyc + 1) begin
            @(negedge clk);
            acc_en = 1;
            clear = ((cyc & 31) == 0);
            x_vec = x_mem[cyc];
            w_vec = w_mem_full[cyc][WW-1:0];
            if ((cyc & 31) == 31) begin
                @(posedge clk);
                #1;
                running_hash = {running_hash[126:0], running_hash[127]} ^ y_fold;
            end
        end
        @(negedge clk);
        acc_en = 0;
        repeat (4) @(negedge clk);
        running_hash = running_hash ^ y_fold;
        $display("FINAL_HASH %h", running_hash);
        $finish;
    end
endmodule
EOF

route_tile() {
    local name="$1" top="$2" ww="$3" opt="$4" mul_guard="$5" x_hex="$6" w_hex="$7" extra_def="$8"
    local d="/work/rt_${name}"
    mkdir -p "$d"
    cd "$d"

    iverilog -g2012 -DDUT="$top" -DWW="$ww" -DX_HEX="\"$x_hex\"" -DW_HEX="\"$w_hex\"" $extra_def \
        -o rtl_sim /repo/hardware/r2_tile/r2_4way_pnr/r2_4way_tiles.sv /work/tb_tile16.sv 2>rtl_iverilog.err
    local rtl_hash
    rtl_hash=$(vvp rtl_sim | grep '^FINAL_HASH' | tail -1)

    yosys -p "
read_liberty -lib /p/cells.lib
read_verilog -sv /repo/hardware/r2_tile/r2_4way_pnr/r2_4way_tiles.sv
hierarchy -check -top $top
proc; flatten; opt; check -assert
$mul_guard
synth -top $top -noabc $opt
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr /work/loads -D 5000
clean; flatten; clean
$mul_guard
hilomap -hicell LOGIC1_X1 Z -locell LOGIC0_X1 Z
stat -liberty /p/cells.lib
write_verilog -noattr mapped.v
" > map.log 2>&1

    local map_area die_um
    map_area=$(grep 'Chip area for' map.log | tail -1 | grep -o '[0-9.]*$')
    die_um=$(python3 -c "import math; print(int(math.ceil((float('$map_area')/0.44)**0.5/4)*4 + 12))")
    python3 -c 'import re;print(re.sub(r"^  (wire|output|input) signed ",r"  \1 ",open("mapped.v").read(),flags=re.M))' > structural.v

    if [[ ! -f route.odb ]]; then
        STAGE=pnr TOP="$top" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
            openroad -no_init -threads 3 -exit /repo/hardware/r3_complex_pe/pnr.tcl > pnr.log 2>&1
    fi

    if [[ ! -f mode1_complex.vcd || ! -f gl_sim ]]; then
        iverilog -g2012 -DDUT="$top" -DWW="$ww" -DX_HEX="\"$x_hex\"" -DW_HEX="\"$w_hex\"" $extra_def \
            -o gl_sim /work/cells.v gates.v /work/tb_tile16.sv 2>gl_iverilog.err
    fi
    local gl_hash
    gl_hash=$(vvp gl_sim | grep '^FINAL_HASH' | tail -1)

    STAGE=power_mode1 TOP="$top" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
        openroad -no_init -threads 2 -exit /repo/hardware/r3_complex_pe/pnr.tcl > power.log 2>&1

    local parity="MISMATCH"
    [[ "$rtl_hash" == "$gl_hash" ]] && parity="EXACT"
    local drc area fmax pwr pj_mac unann
    drc=$(grep -c '^violation' drc.rpt 2>/dev/null || true)
    area=$(python3 -c "import re; s=open('pnr.log').read(); m=re.findall(r'Design area ([0-9.]+)', s); print(m[-1] if m else '0')")
    fmax=$(python3 -c "import re; s=open('pnr.log').read(); m=re.findall(r'fmax = ([0-9.]+)', s); print(m[-1] if m else '0')")
    pwr=$(python3 -c "import re; s=open('power.log').read(); m=re.findall(r'^Total\s+\S+\s+\S+\s+\S+\s+(\S+)', s, re.M); print(m[-1] if m else '0')")
    # 16 MACs/cycle @ 200 MHz -> 3.2 GMAC/s -> pJ/MAC = (pwr_W * 1e12) / (16 * 200e6)
    pj_mac=$(python3 -c "print(f'{float(\"$pwr\")*1e12/(16.0*(1e9/float(\"$PERIOD_NS\"))):.4f}')")
    unann=$(grep -o 'Annotated [0-9]* pin activities' power.log | tail -1 || echo "ANNOTATION_MISSING")

    printf "%-24s | area=%7s um2 (%6.1f/PE) | fmax=%6s MHz | pwr=%6.3f mW | %6s pJ/MAC | drc=%s | %s | %s\n" \
        "$name" "$area" "$(python3 -c "print(float('$area')/16.0)")" "$fmax" \
        "$(python3 -c "print(float('$pwr')*1000.0)")" "$pj_mac" "$drc" "$parity" "$unann" \
        | tee /work/summary_"$name".txt
}

echo "=== Shot 2: Fair 8-Run Post-Route 45nm Nangate45 4x4 (16-PE, B=4) R2 Real Tiles @ 200 MHz ==="
route_tile tile16_r2_log8         tile16_r2_log8           32 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8.hex /work/vec/w_log8.hex     "" &
route_tile tile16_r2_dual_m8      tile16_r2_dual_log8_log4 32 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8.hex /work/vec/w_log8.hex     "-DHAS_W4MODE -DW4MODE_VAL=1'b0" &
route_tile tile16_r2_dual_m4      tile16_r2_dual_log8_log4 32 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8.hex /work/vec/w_log4_in8.hex "-DHAS_W4MODE -DW4MODE_VAL=1'b1" &
wait
route_tile tile16_r2_log4_opt     tile16_r2_log4_opt       16 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8.hex /work/vec/w_log4_4b.hex        "" &
route_tile tile16_r2_log4_step4   tile16_r2_log4_step4     16 ""       "select -assert-none t:\$mul t:\$macc" /work/vec/x_log8.hex /work/vec/w_log4_step4_4b.hex  "" &
route_tile tile16_int8_booth      tile16_int8_booth        32 "-booth" ""                                     /work/vec/x_int8.hex /work/vec/w_int8.hex           "" &
wait
# Fixes Claude Audit F4: do NOT pass -booth on FP8's small 4x4 multiplier
route_tile tile16_fp8_e4m3        tile16_fp8_e4m3          32 ""       ""                                     /work/vec/x_fp8.hex  /work/vec/w_fp8.hex            "" &
route_tile tile16_w4int4_a8int8   tile16_w4int4_a8int8_booth 16 "-booth" ""                                   /work/vec/x_int8.hex /work/vec/w_int4_4b.hex        "" &
wait
echo "=== ALL 8 SHOT 2 TILES COMPLETE ==="
