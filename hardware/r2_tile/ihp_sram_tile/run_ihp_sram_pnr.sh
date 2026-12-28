#!/usr/bin/env bash
# Shot 4: Real Foundry IHP SG13G2 130nm SRAM-Backed R2 Tile Physical P&R + Gate Parity + Multi-Corner STA/Power.
# Runs 100% locally ($0) inside ghcr.io/librelane/librelane:3.0.17 (--network none).
set -euo pipefail

WORK="${WORK:-/dev/shm/r2-ihp-sram-pnr}"
PDK="${PDK:-/tmp/ihp-sg13g2-pdk/ihp-sg13g2/libs.ref}"
PERIOD_NS="${PERIOD_NS:-10.0}"   # 100 MHz target on 130nm IHP SG13G2 real foundry CMOS + SRAM

if [[ ! -v IHP_SRAM_CONTAINER ]]; then
    mkdir -p "$WORK"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e IHP_SRAM_CONTAINER=1 \
        -e PERIOD_NS="$PERIOD_NS" \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -v "$(realpath "$PDK"):/pdk:ro" \
        -w /work \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r2_tile/ihp_sram_tile/run_ihp_sram_pnr.sh "$@"
    exit 0
fi

cd /work
printf 'set_driving_cell sg13g2_buf_4\nset_load 0.05\n' > loads

# Testbench exercising double-buffered real foundry SRAM load + W4-Log4 active streaming + W8-Log8 streaming
cat > tb_ihp.sv <<'EOF'
`timescale 1ns/10ps
module tb_ihp;
    reg clk = 0, rst = 1;
    reg wr_en = 0, wr_bank = 0, rd_en = 0, rd_bank = 0, w4_mode = 1, w4_hi = 0, clear = 0;
    reg [8:0] wr_addr = 0, rd_addr = 0;
    reg [63:0] wr_data = 0;
    reg [15:0] x_vec = 0;
    wire [63:0] y_fold;

    r2_ihp_sram_tile dut (
        .clk(clk), .rst(rst),
        .wr_en(wr_en), .wr_bank(wr_bank), .wr_addr(wr_addr), .wr_data(wr_data),
        .rd_en(rd_en), .rd_bank(rd_bank), .rd_addr(rd_addr),
        .w4_mode(w4_mode), .w4_hi(w4_hi), .clear(clear), .x_vec(x_vec), .y_fold(y_fold)
    );

    always #7 clk = ~clk;  // 71.4 MHz (14 ns)
    integer i, seed;
    reg [31:0] r1, r2;
    initial begin
        $dumpfile("active_sram.vcd");
        $dumpvars(0, dut);
        seed = 32'h20261224;
        repeat (4) @(negedge clk);
        rst = 0;
        for (i = 0; i < 64; i = i + 1) begin
            @(negedge clk);
            wr_en = 1; wr_bank = 0; wr_addr = i[8:0];
            r1 = $random(seed); r2 = $random(seed);
            wr_data = {r1, r2};
            rd_en = 0;
        end
        for (i = 0; i < 128; i = i + 1) begin
            @(negedge clk);
            rd_en = 1; rd_bank = 0; rd_addr = i[6:1]; w4_mode = 1; w4_hi = i[0];
            clear = ((i & 31) == 0);
            x_vec = $random(seed);
            wr_en = (i < 64); wr_bank = 1; wr_addr = i[8:0];
            r1 = $random(seed); r2 = $random(seed);
            wr_data = {r1, r2};
        end
        for (i = 0; i < 128; i = i + 1) begin
            @(negedge clk);
            wr_en = 0;
            rd_en = 1; rd_bank = 1; rd_addr = i[5:0]; w4_mode = 0; w4_hi = 0;
            clear = ((i & 31) == 0);
            x_vec = $random(seed);
        end
        @(negedge clk);
        rd_en = 0; wr_en = 0;
        repeat (4) @(negedge clk);
        $display("FINAL_IHP_HASH %h", y_fold);
        $finish;
    end
endmodule
EOF

# 1. RTL sim with official IHP foundry SRAM behavioral model
iverilog -g2012 -DFUNCTIONAL -o rtl_sim \
    /pdk/sg13g2_sram/verilog/RM_IHPSG13_1P_core_behavioral_bm_bist.v \
    /pdk/sg13g2_sram/verilog/RM_IHPSG13_1P_512x64_c2_bm_bist.v \
    /repo/hardware/r2_tile/ihp_sram_tile/r2_ihp_sram_tile.sv tb_ihp.sv
rtl_hash=$(vvp rtl_sim | grep '^FINAL_IHP_HASH' | tail -1)
echo "RTL hash: $rtl_hash"

# 2. Yosys synthesis onto real foundry sg13g2_stdcell + RM_IHPSG13_1P_512x64_c2_bm_bist
yosys -p "
read_liberty -lib /pdk/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib
read_liberty -lib /pdk/sg13g2_sram/lib/RM_IHPSG13_1P_512x64_c2_bm_bist_typ_1p20V_25C.lib
read_verilog -sv /repo/hardware/r2_tile/ihp_sram_tile/r2_ihp_sram_tile.sv
hierarchy -check -top r2_ihp_sram_tile
proc; opt; check -assert
select -assert-none t:\$mul t:\$macc
synth -top r2_ihp_sram_tile -noabc
dfflibmap -liberty /pdk/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib
abc -liberty /pdk/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib -constr loads -D 10000
clean; flatten; clean
select -assert-none t:\$mul t:\$macc
select -assert-count 2 t:RM_IHPSG13_1P_512x64_c2_bm_bist
hilomap -hicell sg13g2_tiehi L_HI -locell sg13g2_tielo L_LO
stat -liberty /pdk/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib -liberty /pdk/sg13g2_sram/lib/RM_IHPSG13_1P_512x64_c2_bm_bist_typ_1p20V_25C.lib
write_verilog -noattr mapped.v
" > map.log 2>&1
python3 -c 'import re;print(re.sub(r"^  (wire|output|input) signed ",r"  \1 ",open("mapped.v").read(),flags=re.M))' > structural.v

# 3. OpenROAD P&R on real IHP SG13G2 130nm PDK
STAGE=pnr TOP=r2_ihp_sram_tile PERIOD_NS="$PERIOD_NS" \
    openroad -no_init -threads 8 -exit /repo/hardware/r2_tile/ihp_sram_tile/pnr_ihp_sram.tcl > pnr.log 2>&1

# 4. Post-route gate-level sim & VCD against real foundry stdcell + SRAM models
yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /pdk/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib; write_verilog -noattr stdcells_sim.v' >/dev/null
iverilog -g2012 -DFUNCTIONAL -o gl_sim \
    stdcells_sim.v \
    /pdk/sg13g2_sram/verilog/RM_IHPSG13_1P_core_behavioral_bm_bist.v \
    /pdk/sg13g2_sram/verilog/RM_IHPSG13_1P_512x64_c2_bm_bist.v \
    gates.v tb_ihp.sv
gl_hash=$(vvp gl_sim | grep '^FINAL_IHP_HASH' | tail -1)
echo "GL  hash: $gl_hash"

# 5. Multi-corner STA + real foundry VCD power (typ 1.20V 25C + slow 1.08V 125C)
STAGE=power_typ  TOP=r2_ihp_sram_tile PERIOD_NS="$PERIOD_NS" openroad -no_init -threads 4 -exit /repo/hardware/r2_tile/ihp_sram_tile/pnr_ihp_sram.tcl > power_typ.log 2>&1
STAGE=power_slow TOP=r2_ihp_sram_tile PERIOD_NS="$PERIOD_NS" openroad -no_init -threads 4 -exit /repo/hardware/r2_tile/ihp_sram_tile/pnr_ihp_sram.tcl > power_slow.log 2>&1

drc=$(grep -c '^violation' drc.rpt 2>/dev/null || true)
echo "=== IHP SG13G2 Real Foundry SRAM Tile Summary ==="
echo "Parity: $([[ "$rtl_hash" == "$gl_hash" ]] && echo EXACT || echo MISMATCH) | DRC: $drc"
grep 'Design area' pnr.log | tail -1
echo "--- Typical (1.20V 25C) ---"
grep -E 'slack \(|Unannotated|^Macro|^Sequential|^Combinational|^Clock|^Total ' power_typ.log
echo "--- Slow (1.08V 125C) ---"
grep -E 'slack \(|^Macro|^Total ' power_slow.log
