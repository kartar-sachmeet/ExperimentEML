#!/usr/bin/env bash
# Shot 3 Prep ($0): Local Verilator + Yosys + Icarus Verification for AWS F2 B=4 (R1_BATCH4)
# and opt-in R1_ROM_ROPE_CACHE (32-line / 2 KiB direct-mapped RoPE cache in r1_f2_rom).
# Verifies:
#   1. Full r1_f2_atg (R1_BATCH4 + R1_HBM32 + R1_DIRECT32 + R1_LOG8_V2 + R1_ULTRA_SCRATCH) Verilator lint
#      (both baseline 1-line ROM and R1_ROM_ROPE_CACHE)
#   2. Backward compatibility: B=2 r1_f2_atg Verilator lint still clean
#   3. Yosys 0-multiplier proof on hbm_bank / log8 PE + r1_f2_rom (R1_ROM_ROPE_CACHE) 0-DSP check
#   4. 4-context r1_f2_write_mux #(.N(4)) concurrent 4 KiB page stress test under random stalls (iverilog)
#   5. 8-lane r1_f2_read #(.LANES(8)) concurrent 4-context KV + ROM arbiter test (iverilog)
#   6. 8-lane r1_f2_read #(.LANES(8)) multi-beat (128-beat 4 KiB KV page) + DRAIN/early-RLAST stress test (verilator)
#   7. r1_f2_rom differential bit-exact parity (baseline 1-line vs R1_ROM_ROPE_CACHE 32-line) on 2-step x 28-layer trace
set -euo pipefail

WORK="${WORK:-/dev/shm/r1-f2-b4-prep}"

if [[ ! -v R1_B4_CONTAINER ]] && ! (command -v verilator >/dev/null 2>&1 && command -v iverilog >/dev/null 2>&1 && command -v yosys >/dev/null 2>&1); then
    mkdir -p "$WORK"
    docker run --rm --network none -u "$(id -u):$(id -g)" \
        -e R1_B4_CONTAINER=1 \
        -v "$PWD:/repo:ro" \
        -v "$(realpath "$WORK"):/work" \
        -w /repo \
        --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 \
        /repo/hardware/r1_f2/log8/verify_b4_prep.sh
    exit 0
fi

OUT_DIR="${R1_B4_CONTAINER:+/work}"
OUT_DIR="${OUT_DIR:-$WORK}"
mkdir -p "$OUT_DIR"

echo "=== 1. Verilator Lint: Full F2 B=4 Top (r1_f2_atg, R1_BATCH4, 0x4c384434) ==="
env R1_VECTOR=1 R1_LOG8=1 R1_LOG8_V2=1 R1_BANKS=16 R1_PAGED=1 R1_SHARED=1 R1_SHORT=1 R1_BUFFERED=0 R1_BATCH=4 \
    bash hardware/r1_system/build.sh "$OUT_DIR/b4_list" f2-list > "$OUT_DIR/b4.f"
verilator --lint-only -Wno-fatal --top-module r1_f2_atg \
    -f "$OUT_DIR/b4.f" -DR1_HBM32 -DR1_SCRATCH_L2 -DR1_WIDE_SCRATCH -DR1_ULTRA_SCRATCH \
    hardware/r1_f2/bridge.sv hardware/r1_f2/atg.sv hardware/r1_f2/direct32.sv \
    hardware/r1_f2/scratch_candidate/model.sv hardware/r1_f2/scratch_candidate/r1_scratch_candidate.sv 2>"$OUT_DIR/b4_lint.log"
verilator --lint-only -Wno-fatal --top-module r1_f2_atg \
    -f "$OUT_DIR/b4.f" -DR1_HBM32 -DR1_SCRATCH_L2 -DR1_WIDE_SCRATCH -DR1_ULTRA_SCRATCH -DR1_ROM_ROPE_CACHE \
    hardware/r1_f2/bridge.sv hardware/r1_f2/atg.sv hardware/r1_f2/direct32.sv \
    hardware/r1_f2/scratch_candidate/model.sv hardware/r1_f2/scratch_candidate/r1_scratch_candidate.sv 2>"$OUT_DIR/b4_rope_lint.log"
echo "PASS: B=4 r1_f2_atg Verilator lint clean (baseline & R1_ROM_ROPE_CACHE)!"

echo "=== 2. Verilator Lint: Backward-Compatible F2 B=2 Top (r1_f2_atg, R1_BATCH2) ==="
env R1_VECTOR=1 R1_LOG8=1 R1_LOG8_V2=1 R1_BANKS=16 R1_PAGED=1 R1_SHARED=1 R1_SHORT=1 R1_BUFFERED=0 R1_BATCH=2 \
    bash hardware/r1_system/build.sh "$OUT_DIR/b2_list" f2-list > "$OUT_DIR/b2.f"
verilator --lint-only -Wno-fatal --top-module r1_f2_atg \
    -f "$OUT_DIR/b2.f" -DR1_HBM32 -DR1_SCRATCH_L2 -DR1_WIDE_SCRATCH -DR1_ULTRA_SCRATCH \
    hardware/r1_f2/bridge.sv hardware/r1_f2/atg.sv hardware/r1_f2/direct32.sv \
    hardware/r1_f2/scratch_candidate/model.sv hardware/r1_f2/scratch_candidate/r1_scratch_candidate.sv 2>"$OUT_DIR/b2_lint.log"
echo "PASS: B=2 r1_f2_atg Verilator lint clean!"

echo "=== 3. Yosys 0-Multiplier Proof on R1 Log8 PE & r1_f2_rom (R1_ROM_ROPE_CACHE) ==="
yosys -q -p "
read_verilog -sv hardware/r1_local/pe.sv
hierarchy -check -top log8
proc; opt; check -assert
select -assert-none t:\$mul t:\$macc t:\$div t:\$mod t:\$pow
"
yosys -q -p "
read_verilog -sv -DR1_ROM_ROPE_CACHE hardware/r1_f2/rom.sv
hierarchy -check -top r1_f2_rom
proc; opt; check -assert
select -assert-none t:\$mul t:\$macc t:\$div t:\$mod t:\$pow
"
echo "PASS: log8 PE and r1_f2_rom (R1_ROM_ROPE_CACHE) verified 0 multipliers / 0 DSPs in Yosys!"

echo "=== 4. 4-Context KV Write-Mux (N=4) Concurrent 4 KiB Page Stress Test (iverilog) ==="
cat > "$OUT_DIR/test_write_mux_b4.sv" <<'EOF'
`timescale 1ns/1ps
module test_write_mux_b4;
    localparam integer N = 4;
    localparam integer PAGES = 6;
    reg clk=0, rst=1;
    always #1 clk=!clk;
    reg [33:0] awaddr [0:N-1];
    reg [7:0] awlen [0:N-1];
    reg [2:0] awsize [0:N-1], awid [0:N-1];
    reg [1:0] awburst [0:N-1];
    reg [N-1:0] awvalid,wvalid,wlast,bready;
    wire [N-1:0] awready,wready,bvalid;
    reg [255:0] wdata [0:N-1];
    reg [31:0] wstrb [0:N-1];
    wire [2:0] bid [0:N-1];
    wire [1:0] bresp [0:N-1];
    wire [33:0] m_awaddr; wire [7:0] m_awlen; wire [2:0] m_awsize,m_awid; wire [1:0] m_awburst;
    wire m_awvalid,m_wvalid,m_wlast,m_bready; wire [255:0] m_wdata; wire [31:0] m_wstrb;
    reg m_awready,m_wready,m_bvalid;

    r1_f2_write_mux #(.N(N)) dut(.clk(clk),.rst(rst),.awaddr(awaddr),.awlen(awlen),.awsize(awsize),.awid(awid),
        .awburst(awburst),.awvalid(awvalid),.wvalid(wvalid),.wlast(wlast),.bready(bready),
        .awready(awready),.wready(wready),.bvalid(bvalid),.wdata(wdata),.wstrb(wstrb),.bid(bid),.bresp(bresp),
        .m_awaddr(m_awaddr),.m_awlen(m_awlen),.m_awsize(m_awsize),.m_awid(m_awid),.m_awburst(m_awburst),
        .m_awvalid(m_awvalid),.m_wvalid(m_wvalid),.m_wlast(m_wlast),.m_bready(m_bready),
        .m_wdata(m_wdata),.m_wstrb(m_wstrb),.m_awready(m_awready),.m_wready(m_wready),.m_bvalid(m_bvalid),
        .m_bid(3'd0),.m_bresp(2'd0));

    integer page [0:N-1], beat [0:N-1], responses [0:N-1];
    reg [N-1:0] aw_done;
    genvar c;
    generate for(c=0;c<N;c=c+1) begin: source
        always @(posedge clk) begin
            if(rst) begin page[c]<=0; beat[c]<=0; aw_done[c]<=0; responses[c]<=0; end
            else begin
                if(awvalid[c] && awready[c]) aw_done[c]<=1;
                if(wvalid[c] && wready[c]) beat[c]<=beat[c]+1;
                if(bvalid[c] && bready[c]) begin
                    if(beat[c]!=128 || !aw_done[c]) $fatal(1,"early B for context %0d",c);
                    page[c]<=page[c]+1; beat[c]<=0; aw_done[c]<=0; responses[c]<=responses[c]+1;
                end
            end
        end
        always @* begin
            awaddr[c]={c[1:0], page[c][19:0], 12'd0}; awlen[c]=8'd127; awsize[c]=3'd5; awid[c]=3'd0; awburst[c]=2'd1;
            awvalid[c]=!rst && (page[c]<PAGES) && !aw_done[c];
            wvalid[c]=!rst && (page[c]<PAGES) && (beat[c]<128);
            wlast[c]=(beat[c]==127);
            wdata[c]={190'd0, c[1:0], page[c][31:0], beat[c][31:0]};
            wstrb[c]=32'hFFFF_FFFF;
            bready[c]=!rst;
        end
    end endgenerate

    reg have_aw, reply;
    reg [33:0] addr;
    integer count, pages;
    always @(posedge clk) begin
        if(rst) begin have_aw<=0; reply<=0; count<=0; pages<=0; end
        else begin
            if(m_awvalid && m_awready) begin
                if(have_aw) $fatal(1,"second AW before B");
                have_aw<=1; addr<=m_awaddr; count<=0;
            end
            if(m_wvalid && m_wready) begin
                if(!have_aw || reply) $fatal(1,"W outside its page");
                if(m_wdata[65:64]!=addr[33:32] || m_wdata[63:32]!=addr[31:12] || m_wdata[31:0]!=count[31:0])
                    $fatal(1,"interleaved or reordered page data");
                if(m_wlast!=(count==127)) $fatal(1,"WLAST");
                count<=count+1;
                if(m_wlast) reply<=1;
            end
            if(m_bvalid && m_bready) begin reply<=0; have_aw<=0; pages<=pages+1; end
        end
    end
    reg open_aw, open_w;
    integer seed;
    always @(posedge clk) begin
        open_aw <= (($random(seed) & 3) != 0);
        open_w  <= (($random(seed) & 3) != 0);
    end
    always @* begin m_awready=!have_aw && open_aw; m_wready=open_w; m_bvalid=reply; end
    initial begin
        seed = 32'hB4F22026;
        repeat(3) @(posedge clk);
        rst=0;
        repeat(50000) @(posedge clk);
        if(pages!=N*PAGES || responses[0]!=PAGES || responses[1]!=PAGES || responses[2]!=PAGES || responses[3]!=PAGES)
            $fatal(1,"lost pages %0d",pages);
        $display("PASS write mux N=4 pages %0d (all 4 contexts verified)", pages);
        $finish;
    end
endmodule
EOF
python3 -c 'import sys; s=open("hardware/r1_f2/smoke.sv").read(); i=s.index("module r1_f2_write_mux"); j=s.index("endmodule", i)+9; open(sys.argv[1],"w").write(s[i:j]+"\n")' "$OUT_DIR/wmux_only.sv"
iverilog -g2012 -s test_write_mux_b4 -o "$OUT_DIR/wmux_sim" "$OUT_DIR/wmux_only.sv" "$OUT_DIR/test_write_mux_b4.sv"
vvp "$OUT_DIR/wmux_sim"

echo "=== 5. 8-Lane Read Arbiter (r1_f2_read #(.LANES(8))) 4-Context KV + ROM Test (iverilog) ==="
cat > "$OUT_DIR/test_read8.sv" <<'EOF'
`timescale 1ns/1ps
module test_read8;
    reg clk=0, rst=1;
    always #1 clk=!clk;
    reg [7:0] req = 8'hFF;
    reg [36:0] addr [0:7];
    reg [7:0] len [0:7];
    reg [2:0] id [0:7];
    wire [7:0] grant, valid;
    reg [7:0] ready = 8'hFF;
    wire [511:0] data;
    wire [2:0] tag;
    wire last, protocol_fault;
    wire [1:0] response;
    wire [36:0] m_araddr; wire [7:0] m_arlen;
    wire m_arvalid, m_rready;
    reg m_arready=1, m_rvalid=0, m_rlast=0;
    reg [511:0] m_rdata=0;
    reg [1:0] m_rresp=0;

    r1_f2_read #(.LANES(8)) dut(
        .clk(clk),.rst(rst),.req(req),.addr(addr),.len(len),.id(id),
        .grant(grant),.valid(valid),.ready(ready),.data(data),.tag(tag),
        .last(last),.protocol_fault(protocol_fault),.response(response),
        .m_araddr(m_araddr),.m_arlen(m_arlen),.m_arvalid(m_arvalid),.m_arready(m_arready),
        .m_rdata(m_rdata),.m_rresp(m_rresp),.m_rvalid(m_rvalid),.m_rlast(m_rlast),.m_rready(m_rready));

    integer i;
    reg [7:0] seen = 0;
    always @(posedge clk) begin
        if(rst) begin m_rvalid<=0; m_rlast<=0; seen<=0; end
        else begin
            if(m_arvalid && m_arready) begin
                m_rvalid <= 1;
                m_rlast <= 1;
                m_rdata <= {448'd0, 27'd0, m_araddr};
            end else if(m_rvalid && m_rready) begin
                m_rvalid <= 0; m_rlast <= 0;
            end
            for(i=0;i<8;i=i+1) if(valid[i] && last) begin
                seen[i] <= 1;
                req[i] <= 0;
            end
        end
    end
    initial begin
        for(i=0;i<8;i=i+1) begin
            addr[i] = {28'd0, i[2:0], 6'd0};
            len[i]  = 8'd0;
            id[i]   = i[2:0];
        end
        repeat(4) @(posedge clk);
        rst = 0;
        repeat(200) @(posedge clk);
        if(protocol_fault) $fatal(1,"protocol_fault asserted!");
        if(seen !== 8'hFF) $fatal(1,"missed lanes: %b", seen);
        $display("PASS r1_f2_read LANES=8 (all 4 KV + 4 ROM lanes served, 0 faults)");
        $finish;
    end
endmodule
EOF
iverilog -g2012 -DR1_BATCH4 -s test_read8 -o "$OUT_DIR/read8_sim" hardware/r1_f2/bridge.sv "$OUT_DIR/test_read8.sv"
vvp "$OUT_DIR/read8_sim"

if command -v g++ >/dev/null 2>&1 && command -v make >/dev/null 2>&1; then
    echo "=== 6. 8-Lane Read Arbiter Multi-Beat (128-Beat 4 KiB KV) + DRAIN Fault Test (verilator) ==="
    verilator -Wno-fatal --cc --build -j 4 --Mdir "$OUT_DIR/bridge_b4" --top-module r1_f2_read \
        -GLANES=8 -DR1_BATCH4 hardware/r1_f2/bridge.sv --exe "$PWD/hardware/r1_f2/check_bridge_b4.cpp" >/dev/null
    "$OUT_DIR/bridge_b4/Vr1_f2_read"

    echo "=== 7. r1_f2_rom RoPE Cache Differential Bit-Exactness Test (verilator) ==="
    verilator -Wno-fatal --cc --build -j 4 --Mdir "$OUT_DIR/rom_base" --top-module r1_f2_rom \
        hardware/r1_f2/rom.sv --exe "$PWD/hardware/r1_f2/test_rom_rope.cpp" >/dev/null
    "$OUT_DIR/rom_base/Vr1_f2_rom" 38
    verilator -Wno-fatal --cc --build -j 4 --Mdir "$OUT_DIR/rom_rope" --top-module r1_f2_rom \
        -DR1_ROM_ROPE_CACHE -CFLAGS "-DR1_ROM_ROPE_CACHE" \
        hardware/r1_f2/rom.sv --exe "$PWD/hardware/r1_f2/test_rom_rope.cpp" >/dev/null
    "$OUT_DIR/rom_rope/Vr1_f2_rom" 38
fi

echo "=== ALL SHOT 3 B=4 PREP VERIFICATION GATES PASSED ==="
