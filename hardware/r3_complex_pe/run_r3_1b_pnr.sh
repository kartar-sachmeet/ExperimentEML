#!/usr/bin/env bash
# Milestone R3-1b: Fair 4-Way Routed 8x1 Broadcast Rows + Priced Flat->Sheet Re-Encoder.
# Runs 100% locally ($0) inside ghcr.io/librelane/librelane:3.0.17 (--network none).
set -euo pipefail

WORK="${WORK:-/dev/shm/r3-1b-pnr}"
PERIOD_NS="${PERIOD_NS:-5.0}"

if [[ ! -v R3_1B_CONTAINER ]]; then
    mkdir -p "$WORK"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R3_1B_CONTAINER=1 \
        -e PERIOD_NS="$PERIOD_NS" \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /work \
        -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r3_complex_pe/run_r3_1b_pnr.sh "$@"
    exit 0
fi

cd /work
[ -f cells.v ] || yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /p/cells.lib; write_verilog -noattr /work/cells.v' >/dev/null
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads

# Generate 512-cycle matched Mode 1 complex VCD stimuli testbench (exact tb_r3_pe/dut scope)
cat > /work/tb_row8.sv <<'EOF'
`timescale 1ps/1ps
module tb_r3_pe;
    localparam int CW = `CW;
    localparam int AW = `AW;
    reg clk = 0, rst = 1, clear = 0, acc_en = 0;
    reg [1:0] mode = 2'd1, op_sel = 2'd0;
    reg [CW-1:0] a_bcast = '0;
    reg [8*CW-1:0] b_vec = '0;
    wire [8*AW-1:0] acc_re_vec, acc_im_vec;
`ifdef HAS_M2
    wire [15:0] mode2_out;
    wire mode2_div_zero;
    `DUT dut (
        .clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en),
        .mode(mode), .op_sel(op_sel), .a_bcast(a_bcast), .b_vec(b_vec),
        .acc_re_vec(acc_re_vec), .acc_im_vec(acc_im_vec),
        .mode2_out(mode2_out), .mode2_div_zero(mode2_div_zero)
    );
`else
    `DUT dut (
        .clk(clk), .rst(rst), .clear(clear), .acc_en(acc_en),
        .mode(mode), .op_sel(op_sel), .a_bcast(a_bcast), .b_vec(b_vec),
        .acc_re_vec(acc_re_vec), .acc_im_vec(acc_im_vec)
    );
`endif
    always #2500 clk = ~clk;
    integer cyc, seed, lane;
    function automatic [CW-1:0] fmt_word(input [31:0] r);
        reg [7:0] u_code, th_code, b1, b2;
        reg [3:0] e1, e2;
        begin
`ifdef FMT_R3
            // Active 4-octave range [2^-4, 1.0]: u in 1..64, theta uniform 0..255
            u_code = (r[13:8] == 6'd0) ? 8'd1 : {2'b00, r[13:8]};
            th_code = r[7:0];
            fmt_word = {u_code, th_code};
`elsif FMT_FP8
            // Active 4-octave range [2^-4, 1.0] scaled to max=448 -> exp in 11..14
            e1 = 4'd11 + {2'b00, r[13:12]};
            e2 = 4'd11 + {2'b00, r[5:4]};
            fmt_word = {r[15], e1, r[11:9], r[7], e2, r[3:1]};
`elsif FMT_BF16
            // Active 4-octave range [2^-4, 1.0] -> exp in 124..127
            b1 = 8'd124 + {6'd0, r[30:29]};
            b2 = 8'd124 + {6'd0, r[14:13]};
            fmt_word = {r[31], b1, r[27:21], r[15], b2, r[11:5]};
`else
            // INT8x2: uniform signed 8b x 2
            fmt_word = r[15:0];
`endif
        end
    endfunction

    initial begin
        $dumpfile("mode1_complex.vcd");
        $dumpvars(0, dut);
        seed = 32'h13572468;
        repeat (4) @(negedge clk);
        rst = 0;
        for (cyc = 0; cyc < 512; cyc = cyc + 1) begin
            @(negedge clk);
            acc_en = 1;
            clear = ((cyc & 31) == 0);
            mode = 2'd1;
            op_sel = cyc[1:0] & 2'd1;
            a_bcast = fmt_word($random(seed));
            for (lane = 0; lane < 8; lane = lane + 1) begin
                b_vec[lane*CW +: CW] = fmt_word($random(seed));
            end
        end
        @(negedge clk);
        acc_en = 0;
        repeat (4) @(negedge clk);
        $display("FINAL_HASH %h %h", acc_re_vec, acc_im_vec);
        $finish;
    end
endmodule
EOF

cat > /work/tb_reenc.sv <<'EOF'
`timescale 1ps/1ps
module tb_r3_pe;
    reg clk = 0, rst = 1;
    reg signed [23:0] re_in = 0, im_in = 0;
    reg [7:0] ref_exp16 = 8'd200;
    wire [15:0] clog8_out;
    flat_to_sheet_reenc dut (.clk(clk), .rst(rst), .re_in(re_in), .im_in(im_in), .ref_exp16(ref_exp16), .clog8_out(clog8_out));
    always #2500 clk = ~clk;
    integer cyc, seed;
    initial begin
        $dumpfile("mode1_complex.vcd");
        $dumpvars(0, dut);
        seed = 32'hCAFEBABE;
        repeat (4) @(negedge clk);
        rst = 0;
        for (cyc = 0; cyc < 512; cyc = cyc + 1) begin
            @(negedge clk);
            re_in = $random(seed);
            im_in = $random(seed);
            ref_exp16 = 8'd220;
        end
        repeat (4) @(negedge clk);
        $display("FINAL_REENC %h", clog8_out);
        $finish;
    end
endmodule
EOF

route_one() {
    local top="$1" cw="$2" aw="$3" opt="$4" mul_guard="$5" extra_def="$6" tb_file="$7"
    local d="/work/rt_${top}"
    mkdir -p "$d"
    cd "$d"

    # 1. RTL simulation hash
    iverilog -g2012 -DDUT="$top" -DCW="$cw" -DAW="$aw" $extra_def -o rtl_sim /repo/hardware/r3_complex_pe/r3_1b_rows.sv "$tb_file"
    local rtl_hash
    rtl_hash=$(vvp rtl_sim | grep '^FINAL_' | tail -1)

    # 2. Yosys synthesis
    yosys -p "
read_liberty -lib /p/cells.lib
read_verilog -sv /repo/hardware/r3_complex_pe/r3_1b_rows.sv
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
    # Target ~42% core utilization (margin 4 um per side)
    die_um=$(python3 -c "import math; print(int(math.ceil((float('$map_area')/0.42)**0.5/4)*4 + 12))")
    python3 -c 'import re;print(re.sub(r"^  (wire|output|input) signed ",r"  \1 ",open("mapped.v").read(),flags=re.M))' > structural.v

    # 3. OpenROAD P&R + OpenRCX SPEF
    STAGE=pnr TOP="$top" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
        openroad -no_init -threads 4 -exit /repo/hardware/r3_complex_pe/pnr.tcl > pnr.log 2>&1

    # 4. Post-route gate-level sim & VCD
    iverilog -g2012 -DDUT="$top" -DCW="$cw" -DAW="$aw" $extra_def -o gl_sim /work/cells.v gates.v "$tb_file"
    local gl_hash
    gl_hash=$(vvp gl_sim | grep '^FINAL_' | tail -1)

    # 5. OpenSTA post-route SPEF + VCD power
    STAGE=power_mode1 TOP="$top" DIE_UM="$die_um" PERIOD_NS="$PERIOD_NS" \
        openroad -no_init -threads 2 -exit /repo/hardware/r3_complex_pe/pnr.tcl > power.log 2>&1

    local match="DIFF"
    [[ "$rtl_hash" == "$gl_hash" ]] && match="EXACT"
    local drc_cnt area_line fmax_line pwr_line unann
    drc_cnt=$(wc -l < drc.rpt)
    area_line=$(grep -i 'Design area' pnr.log | tail -1)
    fmax_line=$(grep -A3 'REGISTER_PATHS' pnr.log | grep -i 'fmax' | tail -1)
    pwr_line=$(grep '^Total' power.log | tail -1)
    unann=$(grep -i 'unannotated' power.log | tail -1 || true)
    echo "RESULT|$top|map=$map_area|die=${die_um}|drc=$drc_cnt|gl=$match|$area_line|$fmax_line|$pwr_line|$unann"
}

route_one "flat_to_sheet_reenc" 16 24 "" 'select -assert-none t:$mul t:$macc' "" /work/tb_reenc.sv &
route_one "row8_r3_q10_20b"     16 20 "" 'select -assert-none t:$mul t:$macc' "-DHAS_M2 -DFMT_R3" /work/tb_row8.sv &
route_one "row8_r3_q10_24b"     16 24 "" 'select -assert-none t:$mul t:$macc' "-DHAS_M2 -DFMT_R3" /work/tb_row8.sv &
wait
route_one "row8_int8_booth"     16 24 "-booth" "" "-DFMT_INT8" /work/tb_row8.sv &
route_one "row8_fp8_q10"        16 24 "" "" "-DFMT_FP8" /work/tb_row8.sv &
route_one "row8_r3_q14_32b"     16 32 "" 'select -assert-none t:$mul t:$macc' "-DHAS_M2 -DFMT_R3" /work/tb_row8.sv &
wait
route_one "row8_fp8_q14"        16 32 "" "" "-DFMT_FP8" /work/tb_row8.sv &
route_one "row8_bf16_q14"       32 32 "" "" "-DFMT_BF16" /work/tb_row8.sv &
wait
echo "ALL_R3_1B_DONE"
