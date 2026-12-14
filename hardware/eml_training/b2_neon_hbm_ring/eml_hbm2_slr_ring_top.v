// =============================================================================
// eml_hbm2_slr_ring_top.v -- 3-SLR VU47P HBM2 AXI4 Broadcast Ring + Reverse
//                            Gradient All-Reduce + Shift-AdamW + Layer-Boundary
//                            Activation Checkpoint Streamer
//
// Physical VU47P Silicon Architecture:
//   - All HBM2 AXI4 ports sit at the bottom edge of SLR0.
//   - Channel 0 (m0_axi_*): Weight tile broadcast read (w), AdamW state read
//     (m, v), and reduced (w', m', v') writeback (3x traffic savings vs per-SLR).
//   - Channel 1 (m1_axi_*): Layer-boundary activation checkpoint write/read
//     (streams ONLY boundary activations x_l, rematerializing intra-tile EML
//     tape in on-chip URAM288 during backward).
//   - Upward Weight Broadcast Ring (SLR0 -> SLR1 -> SLR2):
//       2-stage registered Laguna SLL pipeline slices (* shreg_extract = "no" *)
//       feeding per-SLR Ping-Pong NO_CHANGE URAM288 weight banks (depth <= 4096,
//       width = 64 <= 72, reset-free). All 3 SLRs share 1 HBM2 read stream
//       (3x effective read bandwidth amplification).
//   - Reverse Gradient All-Reduce Ring (SLR2 -> SLR1 -> SLR0):
//       Partial gradients dW_2, dW_1, dW_0 reduce on the fly via 8-lane
//       pipelined multiplier-free 32-bit adders across 2-stage Laguna SLL
//       slices into SLR0 before a single multiplier-free Shift-AdamW update
//       writes (w', m', v') back to HBM2.
//   - SLL payloads include the compute budget, checksum clear, registered
//     checksum returns and SLR2 completion forwarded through SLR1.
//     The reverse bus uses 33 bits per lane for exact intermediate sums.
//
// Hard Invariant: 0 hardware multipliers (`*`), 0 DSP48E2 primitives.
// =============================================================================
`timescale 1ns/1ps

// 4096 x 64-bit NO_CHANGE UltraRAM bank (width 64 <= 72, depth 4096 <= 4096,
// reset-free output register for clean URAM288 inference in Yosys and Vivado).
module uram_64x4096_nochange (
    input  wire        clk,
    input  wire        we,
    input  wire [11:0] waddr,
    input  wire [63:0] wdata,
    input  wire [11:0] raddr,
    output reg  [63:0] rdata
);
    (* ram_style = "ultra", cascade_height = 1 *) reg [63:0] mem [0:4095];
    wire [11:0] addr = we ? waddr : raddr;
    always @(posedge clk) begin
        if (we) begin
            mem[addr] <= wdata;
        end else begin
            rdata <= mem[addr];
        end
    end
endmodule

// 256-bit wide Ping-Pong URAM288 tile bank (4 x 64-bit URAM288 slices)
module uram_256x4096_bank (
    input  wire         clk,
    input  wire         we,
    input  wire [11:0]  waddr,
    input  wire [255:0] wdata,
    input  wire [11:0]  raddr,
    output wire [255:0] rdata
);
    genvar s;
    generate
        for (s = 0; s < 4; s = s + 1) begin : slice
            uram_64x4096_nochange u_uram (
                .clk   (clk),
                .we    (we),
                .waddr (waddr),
                .wdata (wdata[(s<<6) +: 64]),
                .raddr (raddr),
                .rdata (rdata[(s<<6) +: 64])
            );
        end
    endgenerate
endmodule

// Per-SLR Compute + Ping-Pong Weight URAM + Local Gradient Accumulator +
// On-The-Fly Reverse Gradient All-Reduce Adder
module slr_tile_node #(
    parameter [1:0] SLR_ID = 2'd0
) (
    input  wire         clk,
    input  wire         rst,
    // Upward broadcast write into ping-pong weight bank
    input  wire         clear_checksum,
    input  wire         bcast_valid,
    input  wire         bcast_bank,
    input  wire [11:0]  bcast_addr,
    input  wire [255:0] bcast_data,
    // Compute trigger (ping-pong overlap: computes on comp_bank while DMA loads !comp_bank)
    input  wire         comp_start,
    input  wire         comp_bank,
    input  wire [11:0]  tile_beats,
    input  wire [15:0]  compute_cycles,
    output reg          comp_busy,
    output reg          comp_done,
    // Reverse gradient all-reduce stream (from upper SLR -> add local dW -> output to lower SLR)
    input  wire         red_start,      // used by top SLR (SLR2) to originate stream
    input  wire         red_in_valid,
    input  wire         red_in_last,
    input  wire [11:0]  red_in_addr,
    input  wire [263:0] red_in_data,
    output reg          red_out_valid,
    output reg          red_out_last,
    output reg  [11:0]  red_out_addr,
    output reg  [263:0] red_out_data,
    // Diagnostic checksum of last broadcasted weight tile (for bit-exact verification)
    output wire         weight_valid,
    output wire [11:0] weight_addr,
    output wire [255:0] weight_word,
    output reg  [31:0]  bcast_checksum
);
    // Ping-pong weight banks (bank 0 and bank 1)
    wire [255:0] w_rdata0, w_rdata1;
    reg  [11:0]  comp_raddr;

    uram_256x4096_bank u_wbank0 (
        .clk   (clk),
        .we    (bcast_valid && !bcast_bank),
        .waddr (bcast_addr),
        .wdata (bcast_data),
        .raddr (comp_raddr),
        .rdata (w_rdata0)
    );

    uram_256x4096_bank u_wbank1 (
        .clk   (clk),
        .we    (bcast_valid && bcast_bank),
        .waddr (bcast_addr),
        .wdata (bcast_data),
        .raddr (comp_raddr),
        .rdata (w_rdata1)
    );

    // Local partial gradient URAM288 (stores dW_slr[beat] computed from active weight bank)
    reg          grad_we;
    reg  [11:0]  grad_waddr;
    reg  [255:0] grad_wdata;
    wire [11:0]  grad_raddr;
    wire [255:0] grad_rdata;

    uram_256x4096_bank u_grad_bank (
        .clk   (clk),
        .we    (grad_we),
        .waddr (grad_waddr),
        .wdata (grad_wdata),
        .raddr (grad_raddr),
        .rdata (grad_rdata)
    );

    // Track broadcast checksum (XOR + sum over all 8 32-bit lanes) for verification
    always @(posedge clk) begin
        if (rst || clear_checksum) begin
            bcast_checksum <= 32'd0;
        end else if (bcast_valid) begin
            bcast_checksum <= bcast_checksum ^
                (bcast_data[31:0]    + bcast_data[63:32]   +
                 bcast_data[95:64]   + bcast_data[127:96]  +
                 bcast_data[159:128] + bcast_data[191:160] +
                 bcast_data[223:192] + bcast_data[255:224]);
        end
    end

    // Local compute engine:
    // Reads active weight bank and produces deterministic per-SLR partial gradient:
    //   dW_slr[beat][lane] = (w[beat][lane] >>> 2) + (SLR_ID + 1) * 8 (shift-add only, 0 `*`)
    // Runs for `compute_cycles` total cycles per tile (modeling intra-tile EML-LM
    // forward + rematerialized backward tape compute).
    reg        active_bank_r;
    reg [15:0] comp_cnt;
    reg [11:0] comp_beats_r;
    reg        comp_rd_v1, comp_rd_v2;
    reg [11:0] comp_rd_addr1, comp_rd_addr2;

    wire [255:0] active_wdata = active_bank_r ? w_rdata1 : w_rdata0;
    wire [31:0]  slr_bias     = {26'd0, ({1'b0, SLR_ID} + 3'd1), 3'd0}; // (SLR_ID+1)*8

    assign weight_valid=comp_rd_v2;
    assign weight_addr=comp_rd_addr2;
    assign weight_word=active_wdata;
    genvar ln;
    wire [255:0] partial_grad_comb;
    generate
        for (ln = 0; ln < 8; ln = ln + 1) begin : grad_lanes
            wire signed [31:0] w_ln = active_wdata[(ln<<5) +: 32];
            wire signed [31:0] g_ln = (w_ln >>> 2) + $signed(slr_bias);
            assign partial_grad_comb[(ln<<5) +: 32] = g_ln;
        end
    endgenerate

    always @(posedge clk) begin
        if (rst) begin
            comp_busy     <= 1'b0;
            comp_done     <= 1'b0;
            active_bank_r <= 1'b0;
            comp_cnt      <= 16'd0;
            comp_beats_r  <= 12'd0;
            comp_raddr    <= 12'd0;
            comp_rd_v1    <= 1'b0;
            comp_rd_v2    <= 1'b0;
            comp_rd_addr1 <= 12'd0;
            comp_rd_addr2 <= 12'd0;
            grad_we       <= 1'b0;
            grad_waddr    <= 12'd0;
            grad_wdata    <= 256'd0;
        end else begin
            comp_done  <= 1'b0;
            comp_rd_v1 <= 1'b0;
            comp_rd_v2 <= comp_rd_v1;
            comp_rd_addr2 <= comp_rd_addr1;
            grad_we    <= 1'b0;

            if (comp_start && !comp_busy) begin
                comp_busy     <= 1'b1;
                active_bank_r <= comp_bank;
                comp_cnt      <= 16'd0;
                comp_beats_r  <= tile_beats;
                comp_raddr    <= 12'd0;
            end else if (comp_busy) begin
                // First `comp_beats_r` cycles sweep weight URAM and populate grad_bank
                if (comp_cnt < {4'd0, comp_beats_r}) begin
                    comp_raddr    <= comp_cnt[11:0];
                    comp_rd_v1    <= 1'b1;
                    comp_rd_addr1 <= comp_cnt[11:0];
                end

                if (comp_cnt >= {4'd0,comp_beats_r}+16'd2 && comp_cnt + 16'd1 >= compute_cycles) begin
                    comp_busy <= 1'b0;
                    comp_done <= 1'b1;
                end else begin
                    comp_cnt <= comp_cnt + 16'd1;
                end
            end

            if (comp_rd_v2) begin
                grad_we    <= 1'b1;
                grad_waddr <= comp_rd_addr2;
                grad_wdata <= partial_grad_comb;
            end
        end
    end

    // Reverse Gradient All-Reduce Streamer:
    //   - If SLR_ID == 2 (top SLR): red_start sweeps 0..tile_beats-1 from grad_bank
    //   - If SLR_ID <  2: red_in_valid reads grad_bank[red_in_addr], adds 8 lanes
    //     to red_in_data (1-cycle aligned with URAM read latency), and forwards down.
    reg         orig_active;
    reg  [11:0] orig_addr;
    reg         orig_v1, orig_last1;
    reg  [11:0] orig_addr1;

    reg         pass_v1, pass_last1;
    reg  [11:0] pass_addr1;
    reg  [263:0] pass_data1;

    assign grad_raddr = (SLR_ID == 2'd2) ? orig_addr : red_in_addr;

    wire [263:0] reduced_lanes,origin_lanes;
    generate
        for (ln = 0; ln < 8; ln = ln + 1) begin : red_adders
            wire signed [32:0] incoming=pass_data1[(ln<<5)+ln +: 33];
            wire signed [31:0] local_g=grad_rdata[(ln<<5) +: 32];
            wire signed [33:0] sum=incoming+local_g;
            wire signed [31:0] bounded=sum>34'sd2147483647 ? 32'sh7fffffff :
                                       sum < -34'sd2147483648 ? 32'sh80000000 : sum[31:0];
            assign origin_lanes[(ln<<5)+ln +: 33]={local_g[31],local_g};
            assign reduced_lanes[(ln<<5)+ln +: 33]=SLR_ID==0 ? {bounded[31],bounded}:sum[32:0];
        end
    endgenerate

    always @(posedge clk) begin
        if (rst) begin
            orig_active   <= 1'b0;
            orig_addr     <= 12'd0;
            orig_v1       <= 1'b0;
            orig_last1    <= 1'b0;
            orig_addr1    <= 12'd0;
            pass_v1       <= 1'b0;
            pass_last1    <= 1'b0;
            pass_addr1    <= 12'd0;
            pass_data1    <= 256'd0;
            red_out_valid <= 1'b0;
            red_out_last  <= 1'b0;
            red_out_addr  <= 12'd0;
            red_out_data  <= 256'd0;
        end else begin
            orig_v1       <= 1'b0;
            orig_last1    <= 1'b0;
            pass_v1       <= red_in_valid;
            pass_last1    <= red_in_last;
            pass_addr1    <= red_in_addr;
            pass_data1    <= red_in_data;
            red_out_valid <= 1'b0;
            red_out_last  <= 1'b0;

            if (SLR_ID == 2'd2) begin
                if (red_start && !orig_active) begin
                    orig_active <= 1'b1;
                    orig_addr   <= 12'd0;
                end else if (orig_active) begin
                    orig_v1    <= 1'b1;
                    orig_addr1 <= orig_addr;
                    if (orig_addr + 12'd1 >= tile_beats) begin
                        orig_last1  <= 1'b1;
                        orig_active <= 1'b0;
                    end else begin
                        orig_addr <= orig_addr + 12'd1;
                    end
                end

                if (orig_v1) begin
                    red_out_valid <= 1'b1;
                    red_out_last  <= orig_last1;
                    red_out_addr  <= orig_addr1;
                    red_out_data  <= origin_lanes;
                end
            end else begin
                if (pass_v1) begin
                    red_out_valid <= 1'b1;
                    red_out_last  <= pass_last1;
                    red_out_addr  <= pass_addr1;
                    red_out_data  <= reduced_lanes;
                end
            end
        end
    end
endmodule

// =============================================================================
// Top-Level 3-SLR HBM2 Broadcast Ring + All-Reduce + Shift-AdamW + Checkpoint
// =============================================================================
module eml_hbm2_slr_ring_top #(
    parameter integer N_SLR           = 3,
    parameter integer MAX_BURST_BEATS = 16
) (
    input  wire         clk,
    input  wire         rst,

    // Host / Sequencer Control
    input  wire         start,
    input  wire [7:0]   num_tiles,        // >= 8 weight tiles
    input  wire [11:0]  tile_beats,       // 32-byte beats per weight tile (e.g. 64 = 2 KB)
    input  wire [15:0]  compute_cycles,   // cycles per tile on each SLR (e.g. 512)
    input  wire [33:0]  w_base_addr,      // HBM2 ch0 weight base address
    input  wire [33:0]  m_base_addr,      // HBM2 ch0 AdamW m base address
    input  wire [33:0]  v_base_addr,      // HBM2 ch0 AdamW v base address
    input  wire [33:0]  chkpt_base_addr,  // HBM2 ch1 layer-boundary checkpoint base
    input  wire [11:0]  chkpt_beats,      // 32-byte beats per layer checkpoint
    output reg          error,
    output reg          busy,
    output reg          done,
    output reg  [31:0]  total_cycles,
    output reg  [31:0]  compute_active_cycles,
    output reg  [31:0]  steady_state_cycles,
    output reg  [31:0]  steady_state_compute_cycles,
    output wire [31:0]  slr0_bcast_checksum,
    output wire [31:0]  slr1_bcast_checksum,
    output wire [31:0]  slr2_bcast_checksum,
    output reg  [31:0]  chkpt_readback_checksum,

    // HBM2 Channel 0 (SLR0): Weight Broadcast + AdamW (w, m, v) Read/Write
    output wire [33:0]  m0_axi_araddr,
    output wire [7:0]   m0_axi_arlen,
    output wire [2:0]   m0_axi_arsize,
    output wire [1:0]   m0_axi_arburst,
    output wire         m0_axi_arvalid,
    input  wire         m0_axi_arready,
    input  wire [255:0] m0_axi_rdata,
    input  wire [1:0]   m0_axi_rresp,
    input  wire         m0_axi_rlast,
    input  wire         m0_axi_rvalid,
    output wire         m0_axi_rready,
    output wire [33:0]  m0_axi_awaddr,
    output wire [7:0]   m0_axi_awlen,
    output wire [2:0]   m0_axi_awsize,
    output wire [1:0]   m0_axi_awburst,
    output wire         m0_axi_awvalid,
    input  wire         m0_axi_awready,
    output wire [255:0] m0_axi_wdata,
    output wire [31:0]  m0_axi_wstrb,
    output wire         m0_axi_wlast,
    output wire         m0_axi_wvalid,
    input  wire         m0_axi_wready,
    input  wire [1:0]   m0_axi_bresp,
    input  wire         m0_axi_bvalid,
    output wire         m0_axi_bready,

    // HBM2 Channel 1 (SLR0): Layer-Boundary Activation Checkpoint Write/Read
    output wire [33:0]  m1_axi_araddr,
    output wire [7:0]   m1_axi_arlen,
    output wire [2:0]   m1_axi_arsize,
    output wire [1:0]   m1_axi_arburst,
    output wire         m1_axi_arvalid,
    input  wire         m1_axi_arready,
    input  wire [255:0] m1_axi_rdata,
    input  wire [1:0]   m1_axi_rresp,
    input  wire         m1_axi_rlast,
    input  wire         m1_axi_rvalid,
    output wire         m1_axi_rready,
    output wire [33:0]  m1_axi_awaddr,
    output wire [7:0]   m1_axi_awlen,
    output wire [2:0]   m1_axi_awsize,
    output wire [1:0]   m1_axi_awburst,
    output wire         m1_axi_awvalid,
    input  wire         m1_axi_awready,
    output wire [255:0] m1_axi_wdata,
    output wire [31:0]  m1_axi_wstrb,
    output wire         m1_axi_wlast,
    output wire         m1_axi_wvalid,
    input  wire         m1_axi_wready,
    input  wire [1:0]   m1_axi_bresp,
    input  wire         m1_axi_bvalid,
    output wire         m1_axi_bready
);
    // Preflight the entire address span before any write is issued.
    function [24:0] job_bytes;
        input [7:0] tiles;
        input [11:0] beats;
        integer k;
        begin
            job_bytes=0;
            for(k=0;k<8;k=k+1) if(tiles[k]) job_bytes=job_bytes+({8'd0,beats,5'd0}<<k);
        end
    endfunction
    wire [24:0] span=job_bytes(num_tiles,tile_beats);
    wire [34:0] limit=35'd1<<34;
    wire invalid=num_tiles==0 || tile_beats==0 ||
        |{w_base_addr[4:0],m_base_addr[4:0],v_base_addr[4:0]} ||
        {1'b0,w_base_addr}+span>limit || {1'b0,m_base_addr}+span>limit ||
        {1'b0,v_base_addr}+span>limit ||
        (chkpt_beats!=0 && ((|chkpt_base_addr[4:0]) ||
         {1'b0,chkpt_base_addr}+{18'd0,chkpt_beats,5'd0}>limit));
    wire launch=start && !busy && !invalid;
    reg [7:0] cfg_num_tiles;
    reg [11:0] cfg_tile_beats;
    reg [15:0] cfg_compute_cycles;
    reg [33:0] cfg_w_base_addr;
    reg [33:0] cfg_m_base_addr;
    reg [33:0] cfg_v_base_addr;
    reg [33:0] cfg_chkpt_base_addr;
    reg [11:0] cfg_chkpt_beats;
    always @(posedge clk) if(launch) begin
        cfg_num_tiles<=num_tiles;
        cfg_tile_beats<=tile_beats;
        cfg_compute_cycles<=compute_cycles;
        cfg_w_base_addr<=w_base_addr;
        cfg_m_base_addr<=m_base_addr;
        cfg_v_base_addr<=v_base_addr;
        cfg_chkpt_base_addr<=chkpt_base_addr;
        cfg_chkpt_beats<=chkpt_beats;
    end

    // -------------------------------------------------------------------------
    // HBM2 Channel 0 DMA (SLR0): Weight Read + AdamW (w', m', v') Update
    // -------------------------------------------------------------------------
    reg          ch0_rd_cmd_valid;
    wire         ch0_rd_cmd_ready;
    reg  [33:0]  ch0_rd_cmd_addr;
    reg  [15:0]  ch0_rd_cmd_beats;
    wire         ch0_rd_done, ch0_rd_error;
    wire         ch0_rd_valid;
    wire         ch0_rd_ready;
    wire [255:0] ch0_rd_data;
    wire         ch0_rd_last;

    reg          ch0_wr_cmd_valid;
    wire         ch0_wr_cmd_ready;
    reg  [33:0]  ch0_wr_cmd_addr;
    reg  [15:0]  ch0_wr_cmd_beats;
    wire         ch0_wr_done, ch0_wr_error;
    reg          ch0_wr_valid;
    wire         ch0_wr_ready;
    reg  [255:0] ch0_wr_data;

    eml_hbm2_axi_dma #(.MAX_BURST_BEATS(MAX_BURST_BEATS)) u_hbm_ch0 (
        .clk             (clk),
        .rst             (rst),
        .rd_cmd_valid    (ch0_rd_cmd_valid),
        .rd_cmd_ready    (ch0_rd_cmd_ready),
        .rd_cmd_addr     (ch0_rd_cmd_addr),
        .rd_cmd_beats    (ch0_rd_cmd_beats),
        .rd_done         (ch0_rd_done),
        .rd_error        (ch0_rd_error),
        .rd_stream_valid (ch0_rd_valid),
        .rd_stream_ready (ch0_rd_ready),
        .rd_stream_data  (ch0_rd_data),
        .rd_stream_last  (ch0_rd_last),
        .wr_cmd_valid    (ch0_wr_cmd_valid),
        .wr_cmd_ready    (ch0_wr_cmd_ready),
        .wr_cmd_addr     (ch0_wr_cmd_addr),
        .wr_cmd_beats    (ch0_wr_cmd_beats),
        .wr_done         (ch0_wr_done),
        .wr_error        (ch0_wr_error),
        .wr_stream_valid (ch0_wr_valid),
        .wr_stream_ready (ch0_wr_ready),
        .wr_stream_data  (ch0_wr_data),
        .m_axi_araddr    (m0_axi_araddr),
        .m_axi_arlen     (m0_axi_arlen),
        .m_axi_arsize    (m0_axi_arsize),
        .m_axi_arburst   (m0_axi_arburst),
        .m_axi_arvalid   (m0_axi_arvalid),
        .m_axi_arready   (m0_axi_arready),
        .m_axi_rdata     (m0_axi_rdata),
        .m_axi_rresp     (m0_axi_rresp),
        .m_axi_rlast     (m0_axi_rlast),
        .m_axi_rvalid    (m0_axi_rvalid),
        .m_axi_rready    (m0_axi_rready),
        .m_axi_awaddr    (m0_axi_awaddr),
        .m_axi_awlen     (m0_axi_awlen),
        .m_axi_awsize    (m0_axi_awsize),
        .m_axi_awburst   (m0_axi_awburst),
        .m_axi_awvalid   (m0_axi_awvalid),
        .m_axi_awready   (m0_axi_awready),
        .m_axi_wdata     (m0_axi_wdata),
        .m_axi_wstrb     (m0_axi_wstrb),
        .m_axi_wlast     (m0_axi_wlast),
        .m_axi_wvalid    (m0_axi_wvalid),
        .m_axi_wready    (m0_axi_wready),
        .m_axi_bresp     (m0_axi_bresp),
        .m_axi_bvalid    (m0_axi_bvalid),
        .m_axi_bready    (m0_axi_bready)
    );

    // -------------------------------------------------------------------------
    // HBM2 Channel 1 DMA (SLR0): Layer-Boundary Activation Checkpoint Streamer
    // -------------------------------------------------------------------------
    reg          ch1_rd_cmd_valid;
    wire         ch1_rd_cmd_ready;
    reg  [33:0]  ch1_rd_cmd_addr;
    reg  [15:0]  ch1_rd_cmd_beats;
    wire         ch1_rd_done, ch1_rd_error;
    wire         ch1_rd_valid;
    wire         ch1_rd_ready = 1'b1;
    wire [255:0] ch1_rd_data;
    wire         ch1_rd_last;

    reg          ch1_wr_cmd_valid;
    wire         ch1_wr_cmd_ready;
    reg  [33:0]  ch1_wr_cmd_addr;
    reg  [15:0]  ch1_wr_cmd_beats;
    wire         ch1_wr_done, ch1_wr_error;
    reg          ch1_wr_valid;
    wire         ch1_wr_ready;
    reg  [255:0] ch1_wr_data;

    eml_hbm2_axi_dma #(.MAX_BURST_BEATS(MAX_BURST_BEATS)) u_hbm_ch1 (
        .clk             (clk),
        .rst             (rst),
        .rd_cmd_valid    (ch1_rd_cmd_valid),
        .rd_cmd_ready    (ch1_rd_cmd_ready),
        .rd_cmd_addr     (ch1_rd_cmd_addr),
        .rd_cmd_beats    (ch1_rd_cmd_beats),
        .rd_done         (ch1_rd_done),
        .rd_error        (ch1_rd_error),
        .rd_stream_valid (ch1_rd_valid),
        .rd_stream_ready (ch1_rd_ready),
        .rd_stream_data  (ch1_rd_data),
        .rd_stream_last  (ch1_rd_last),
        .wr_cmd_valid    (ch1_wr_cmd_valid),
        .wr_cmd_ready    (ch1_wr_cmd_ready),
        .wr_cmd_addr     (ch1_wr_cmd_addr),
        .wr_cmd_beats    (ch1_wr_cmd_beats),
        .wr_done         (ch1_wr_done),
        .wr_error        (ch1_wr_error),
        .wr_stream_valid (ch1_wr_valid),
        .wr_stream_ready (ch1_wr_ready),
        .wr_stream_data  (ch1_wr_data),
        .m_axi_araddr    (m1_axi_araddr),
        .m_axi_arlen     (m1_axi_arlen),
        .m_axi_arsize    (m1_axi_arsize),
        .m_axi_arburst   (m1_axi_arburst),
        .m_axi_arvalid   (m1_axi_arvalid),
        .m_axi_arready   (m1_axi_arready),
        .m_axi_rdata     (m1_axi_rdata),
        .m_axi_rresp     (m1_axi_rresp),
        .m_axi_rlast     (m1_axi_rlast),
        .m_axi_rvalid    (m1_axi_rvalid),
        .m_axi_rready    (m1_axi_rready),
        .m_axi_awaddr    (m1_axi_awaddr),
        .m_axi_awlen     (m1_axi_awlen),
        .m_axi_awsize    (m1_axi_awsize),
        .m_axi_awburst   (m1_axi_awburst),
        .m_axi_awvalid   (m1_axi_awvalid),
        .m_axi_awready   (m1_axi_awready),
        .m_axi_wdata     (m1_axi_wdata),
        .m_axi_wstrb     (m1_axi_wstrb),
        .m_axi_wlast     (m1_axi_wlast),
        .m_axi_wvalid    (m1_axi_wvalid),
        .m_axi_wready    (m1_axi_wready),
        .m_axi_bresp     (m1_axi_bresp),
        .m_axi_bvalid    (m1_axi_bvalid),
        .m_axi_bready    (m1_axi_bready)
    );

    // -------------------------------------------------------------------------
    // SLR0 Local URAM288 Buffers for Shift-AdamW (w_cur, m_cur, v_cur, g_sum)
    // -------------------------------------------------------------------------
    reg          adam_w_we, adam_m_we, adam_v_we, adam_g_we;
    reg  [11:0]  adam_w_waddr, adam_m_waddr, adam_v_waddr, adam_g_waddr;
    reg  [255:0] adam_w_wdata, adam_m_wdata, adam_v_wdata, adam_g_wdata;
    reg  [11:0]  adam_raddr;
    wire [255:0] adam_w_rdata, adam_m_rdata, adam_v_rdata, adam_g_rdata;

    uram_256x4096_bank u_adam_w (.clk(clk), .we(adam_w_we), .waddr(adam_w_waddr), .wdata(adam_w_wdata), .raddr(adam_raddr), .rdata(adam_w_rdata));
    uram_256x4096_bank u_adam_m (.clk(clk), .we(adam_m_we), .waddr(adam_m_waddr), .wdata(adam_m_wdata), .raddr(adam_raddr), .rdata(adam_m_rdata));
    uram_256x4096_bank u_adam_v (.clk(clk), .we(adam_v_we), .waddr(adam_v_waddr), .wdata(adam_v_wdata), .raddr(adam_raddr), .rdata(adam_v_rdata));
    uram_256x4096_bank u_adam_g (.clk(clk), .we(adam_g_we), .waddr(adam_g_waddr), .wdata(adam_g_wdata), .raddr(adam_raddr), .rdata(adam_g_rdata));

    localparam [4:0] S_FINISH=15;
    localparam [4:0] S_OPT_READ=16,S_OPT_START=17,S_OPT_WAIT=18,S_OPT_SETTLE=19;
    reg [4:0] state;
    reg [30:0] pow1,pow2;
    wire [30:0] one_q30=31'h40000000;
    wire [30:0] next_pow1=pow1-((pow1+7)>>3);
    wire [30:0] next_pow2=pow2-((pow2+63)>>6);
    always @(posedge clk) begin
        if(rst) begin pow1<=one_q30;pow2<=one_q30;error<=0;end
        else if(start && !busy && invalid) error<=1;
        else if(launch) begin
            error<=0;
        end else if(ch0_rd_error||ch0_wr_error||ch1_rd_error||ch1_wr_error) error<=1;
        if(!rst && state==S_FINISH && !error) begin pow1<=next_pow1;pow2<=next_pow2;end
    end
    wire [255:0] adam_w_next,adam_m_next,adam_v_next,gradient_word;
    wire [7:0] opt_done;
    genvar al;
    generate for(al=0;al<8;al=al+1) begin:shift_adamw_lanes
        assign gradient_word[(al<<5) +: 32]=slr0_red_d[(al<<5)+al +: 32];
        shift_adam_lane unit(clk,rst,state==S_OPT_START,
            adam_w_rdata[(al<<5) +: 32],adam_m_rdata[(al<<5) +: 32],
            adam_v_rdata[(al<<5) +: 32],adam_g_rdata[(al<<5) +: 32],
            one_q30-next_pow1,one_q30-next_pow2,opt_done[al],adam_w_next[(al<<5) +: 32],
            adam_m_next[(al<<5) +: 32],adam_v_next[(al<<5) +: 32]);
    end endgenerate
    wire [31:0] checksum1,checksum2;
    (* shreg_extract="no" *) reg [31:0] cs1_a,cs1_b,cs2_a,cs2_b,cs2_c,cs2_d;
    always @(posedge clk) begin
        cs1_a<=checksum1;cs1_b<=cs1_a;
        cs2_a<=checksum2;cs2_b<=cs2_a;cs2_c<=cs2_b;cs2_d<=cs2_c;
    end
    assign slr1_bcast_checksum=cs1_b;
    assign slr2_bcast_checksum=cs2_d;
    wire captured;wire [11:0] captured_addr;wire [255:0] captured_weight;
    (* shreg_extract="no" *) reg [3:0] launch_pipe,error_pipe;
    (* shreg_extract="no" *) reg [15:0] budget_1,budget_2,budget_3,budget_4;
    (* shreg_extract="no" *) reg done2_s1,done2_s0;
    always @(posedge clk) begin
        error_pipe<=rst?0:{error_pipe[2:0],error};
        launch_pipe<=rst?0:{launch_pipe[2:0],launch};
        budget_1<=cfg_compute_cycles;budget_2<=budget_1;
        budget_3<=budget_2;budget_4<=budget_3;
        done2_s1<=!rst && dn21_s2_cd;done2_s0<=!rst && done2_s1;
    end
    // 3-SLR Nodes + 2-Stage Registered Laguna SLL Slices (SLR0 <-> SLR1 <-> SLR2)
    // -------------------------------------------------------------------------
    reg          slr0_bcast_valid;
    reg          slr0_bcast_bank;
    reg  [11:0]  slr0_bcast_addr;
    reg  [255:0] slr0_bcast_data;
    reg          slr0_comp_start;
    reg          slr0_comp_bank;
    reg          slr0_red_start_req;

    // 2-stage Laguna SLL Upward Pipe: SLR0 -> SLR1
    (* shreg_extract = "no" *) reg         up01_s1_bv, up01_s2_bv;
    (* shreg_extract = "no" *) reg         up01_s1_bk, up01_s2_bk;
    (* shreg_extract = "no" *) reg [11:0]  up01_s1_ba, up01_s2_ba;
    (* shreg_extract = "no" *) reg [255:0] up01_s1_bd, up01_s2_bd;
    (* shreg_extract = "no" *) reg         up01_s1_cs, up01_s2_cs;
    (* shreg_extract = "no" *) reg         up01_s1_cb, up01_s2_cb;
    (* shreg_extract = "no" *) reg         up01_s1_rs, up01_s2_rs;
    (* shreg_extract = "no" *) reg [11:0]  up01_s1_tb, up01_s2_tb;

    // 2-stage Laguna SLL Upward Pipe: SLR1 -> SLR2
    (* shreg_extract = "no" *) reg         up12_s1_bv, up12_s2_bv;
    (* shreg_extract = "no" *) reg         up12_s1_bk, up12_s2_bk;
    (* shreg_extract = "no" *) reg [11:0]  up12_s1_ba, up12_s2_ba;
    (* shreg_extract = "no" *) reg [255:0] up12_s1_bd, up12_s2_bd;
    (* shreg_extract = "no" *) reg         up12_s1_cs, up12_s2_cs;
    (* shreg_extract = "no" *) reg         up12_s1_cb, up12_s2_cb;
    (* shreg_extract = "no" *) reg         up12_s1_rs, up12_s2_rs;
    (* shreg_extract = "no" *) reg [11:0]  up12_s1_tb, up12_s2_tb;

    // 2-stage Laguna SLL Downward Pipe: SLR2 -> SLR1
    (* shreg_extract = "no" *) reg         dn21_s1_rv, dn21_s2_rv;
    (* shreg_extract = "no" *) reg         dn21_s1_rl, dn21_s2_rl;
    (* shreg_extract = "no" *) reg [11:0]  dn21_s1_ra, dn21_s2_ra;
    (* shreg_extract = "no" *) reg [263:0] dn21_s1_rd, dn21_s2_rd;
    (* shreg_extract = "no" *) reg         dn21_s1_cd, dn21_s2_cd;

    // 2-stage Laguna SLL Downward Pipe: SLR1 -> SLR0
    (* shreg_extract = "no" *) reg         dn10_s1_rv, dn10_s2_rv;
    (* shreg_extract = "no" *) reg         dn10_s1_rl, dn10_s2_rl;
    (* shreg_extract = "no" *) reg [11:0]  dn10_s1_ra, dn10_s2_ra;
    (* shreg_extract = "no" *) reg [263:0] dn10_s1_rd, dn10_s2_rd;
    (* shreg_extract = "no" *) reg         dn10_s1_cd, dn10_s2_cd;

    wire         slr0_comp_busy, slr0_comp_done;
    wire         slr1_comp_busy, slr1_comp_done;
    wire         slr2_comp_busy, slr2_comp_done;

    wire         slr2_red_v, slr2_red_l;
    wire [11:0]  slr2_red_a;
    wire [263:0] slr2_red_d;

    wire         slr1_red_v, slr1_red_l;
    wire [11:0]  slr1_red_a;
    wire [263:0] slr1_red_d;

    wire         slr0_red_v, slr0_red_l;
    wire [11:0]  slr0_red_a;
    wire [263:0] slr0_red_d;

    always @(posedge clk) begin
        if (rst) begin
            up01_s1_bv <= 1'b0; up01_s2_bv <= 1'b0;
            up01_s1_cs <= 1'b0; up01_s2_cs <= 1'b0;
            up01_s1_rs <= 1'b0; up01_s2_rs <= 1'b0;
            up12_s1_bv <= 1'b0; up12_s2_bv <= 1'b0;
            up12_s1_cs <= 1'b0; up12_s2_cs <= 1'b0;
            up12_s1_rs <= 1'b0; up12_s2_rs <= 1'b0;
            dn21_s1_rv <= 1'b0; dn21_s2_rv <= 1'b0; dn21_s1_cd <= 1'b0; dn21_s2_cd <= 1'b0;
            dn10_s1_rv <= 1'b0; dn10_s2_rv <= 1'b0; dn10_s1_cd <= 1'b0; dn10_s2_cd <= 1'b0;
        end else begin
            // Upward SLR0 -> SLR1
            up01_s1_bv <= slr0_bcast_valid; up01_s2_bv <= up01_s1_bv;
            up01_s1_bk <= slr0_bcast_bank;  up01_s2_bk <= up01_s1_bk;
            up01_s1_ba <= slr0_bcast_addr;  up01_s2_ba <= up01_s1_ba;
            up01_s1_bd <= slr0_bcast_data;  up01_s2_bd <= up01_s1_bd;
            up01_s1_cs <= slr0_comp_start;  up01_s2_cs <= up01_s1_cs;
            up01_s1_cb <= slr0_comp_bank;   up01_s2_cb <= up01_s1_cb;
            up01_s1_rs <= slr0_red_start_req; up01_s2_rs <= up01_s1_rs;
            up01_s1_tb <= cfg_tile_beats;       up01_s2_tb <= up01_s1_tb;

            // Upward SLR1 -> SLR2
            up12_s1_bv <= up01_s2_bv; up12_s2_bv <= up12_s1_bv;
            up12_s1_bk <= up01_s2_bk; up12_s2_bk <= up12_s1_bk;
            up12_s1_ba <= up01_s2_ba; up12_s2_ba <= up12_s1_ba;
            up12_s1_bd <= up01_s2_bd; up12_s2_bd <= up12_s1_bd;
            up12_s1_cs <= up01_s2_cs; up12_s2_cs <= up12_s1_cs;
            up12_s1_cb <= up01_s2_cb; up12_s2_cb <= up12_s1_cb;
            up12_s1_rs <= up01_s2_rs; up12_s2_rs <= up12_s1_rs;
            up12_s1_tb <= up01_s2_tb; up12_s2_tb <= up12_s1_tb;

            // Downward SLR2 -> SLR1
            dn21_s1_rv <= slr2_red_v; dn21_s2_rv <= dn21_s1_rv;
            dn21_s1_rl <= slr2_red_l; dn21_s2_rl <= dn21_s1_rl;
            dn21_s1_ra <= slr2_red_a; dn21_s2_ra <= dn21_s1_ra;
            dn21_s1_rd <= slr2_red_d; dn21_s2_rd <= dn21_s1_rd;
            dn21_s1_cd <= slr2_comp_done; dn21_s2_cd <= dn21_s1_cd;

            // Downward SLR1 -> SLR0
            dn10_s1_rv <= slr1_red_v; dn10_s2_rv <= dn10_s1_rv;
            dn10_s1_rl <= slr1_red_l; dn10_s2_rl <= dn10_s1_rl;
            dn10_s1_ra <= slr1_red_a; dn10_s2_ra <= dn10_s1_ra;
            dn10_s1_rd <= slr1_red_d; dn10_s2_rd <= dn10_s1_rd;
            dn10_s1_cd <= slr1_comp_done; dn10_s2_cd <= dn10_s1_cd;
        end
    end

    slr_tile_node #(.SLR_ID(2'd0)) u_slr0 (
        .clk            (clk),
        .rst            (rst || error),
        .clear_checksum (launch),
        .bcast_valid    (slr0_bcast_valid),
        .bcast_bank     (slr0_bcast_bank),
        .bcast_addr     (slr0_bcast_addr),
        .bcast_data     (slr0_bcast_data),
        .weight_valid(captured), .weight_addr(captured_addr), .weight_word(captured_weight),
        .comp_start     (slr0_comp_start),
        .comp_bank      (slr0_comp_bank),
        .tile_beats     (cfg_tile_beats),
        .compute_cycles (cfg_compute_cycles),
        .comp_busy      (slr0_comp_busy),
        .comp_done      (slr0_comp_done),
        .red_start      (1'b0),
        .red_in_valid   (dn10_s2_rv),
        .red_in_last    (dn10_s2_rl),
        .red_in_addr    (dn10_s2_ra),
        .red_in_data    (dn10_s2_rd),
        .red_out_valid  (slr0_red_v),
        .red_out_last   (slr0_red_l),
        .red_out_addr   (slr0_red_a),
        .red_out_data   (slr0_red_d),
        .bcast_checksum (slr0_bcast_checksum)
    );

    slr_tile_node #(.SLR_ID(2'd1)) u_slr1 (
        .clk            (clk),
        .rst            (rst || error_pipe[1]),
        .clear_checksum (launch_pipe[1]),
        .bcast_valid    (up01_s2_bv),
        .bcast_bank     (up01_s2_bk),
        .bcast_addr     (up01_s2_ba),
        .bcast_data     (up01_s2_bd),
        .comp_start     (up01_s2_cs),
        .comp_bank      (up01_s2_cb),
        .tile_beats     (up01_s2_tb),
        .compute_cycles (budget_2),
        .comp_busy      (slr1_comp_busy),
        .comp_done      (slr1_comp_done),
        .red_start      (1'b0),
        .red_in_valid   (dn21_s2_rv),
        .red_in_last    (dn21_s2_rl),
        .red_in_addr    (dn21_s2_ra),
        .red_in_data    (dn21_s2_rd),
        .red_out_valid  (slr1_red_v),
        .red_out_last   (slr1_red_l),
        .red_out_addr   (slr1_red_a),
        .red_out_data   (slr1_red_d),
        .bcast_checksum (checksum1)
    );

    slr_tile_node #(.SLR_ID(2'd2)) u_slr2 (
        .clk            (clk),
        .rst            (rst || error_pipe[3]),
        .clear_checksum (launch_pipe[3]),
        .bcast_valid    (up12_s2_bv),
        .bcast_bank     (up12_s2_bk),
        .bcast_addr     (up12_s2_ba),
        .bcast_data     (up12_s2_bd),
        .comp_start     (up12_s2_cs),
        .comp_bank      (up12_s2_cb),
        .tile_beats     (up12_s2_tb),
        .compute_cycles (budget_4),
        .comp_busy      (slr2_comp_busy),
        .comp_done      (slr2_comp_done),
        .red_start      (up12_s2_rs),
        .red_in_valid   (1'b0),
        .red_in_last    (1'b0),
        .red_in_addr    (12'd0),
        .red_in_data    (264'd0),
        .red_out_valid  (slr2_red_v),
        .red_out_last   (slr2_red_l),
        .red_out_addr   (slr2_red_a),
        .red_out_data   (slr2_red_d),
        .bcast_checksum (checksum2)
    );

    // -------------------------------------------------------------------------
    // Main Ping-Pong Tile Controller + Overlapped Broadcast / Reduce / Shift-AdamW
    // -------------------------------------------------------------------------
    localparam [3:0] S_IDLE           = 4'd0;
    localparam [3:0] S_PREFETCH0_CMD  = 4'd1;
    localparam [3:0] S_PREFETCH0_WAIT = 4'd2;
    localparam [3:0] S_TILE_LAUNCH    = 4'd3;
    localparam [3:0] S_TILE_OVERLAP   = 4'd4;
    localparam [3:0] S_REDUCE_START   = 4'd5;
    localparam [3:0] S_REDUCE_WAIT    = 4'd6;
    localparam [3:0] S_ADAM_RD_M_CMD  = 4'd7;
    localparam [3:0] S_ADAM_RD_M_WAIT = 4'd8;
    localparam [3:0] S_ADAM_RD_V_CMD  = 4'd9;
    localparam [3:0] S_ADAM_RD_V_WAIT = 4'd10;
    localparam [3:0] S_ADAM_WR_CMD    = 4'd11;
    localparam [3:0] S_ADAM_WR_STREAM = 4'd12;
    localparam [3:0] S_CHKPT_WR_CMD   = 4'd13;
    localparam [3:0] S_CHKPT_RD_CMD   = 4'd14;



    reg [7:0]  cur_tile;
    reg        cur_bank;
    reg [31:0] cur_tile_byte_off;
    reg [31:0] next_tile_byte_off;
    reg [11:0] rd_beat_cnt;
    reg        prefetch_issued;
    reg        prefetch_done;
    reg        slr0_done_seen, slr1_done_seen, slr2_done_seen;
    reg        in_steady_state;
    reg [1:0]  adam_wr_phase; // 0 = w', 1 = m', 2 = v'
    reg [11:0] adam_wr_cnt;
    reg        adam_wr_pipe_v1, adam_wr_pipe_v2;
    reg        chkpt_wr_active;
    reg [11:0] chkpt_wr_cnt;

    wire [31:0] tile_bytes = {15'd0, cfg_tile_beats, 5'd0}; // cfg_tile_beats * 32

    assign ch0_rd_ready = 1'b1;

    always @(posedge clk) begin
        if (rst) begin
            state                       <= S_IDLE;
            busy                        <= 1'b0;
            done                        <= 1'b0;
            total_cycles                <= 32'd0;
            compute_active_cycles       <= 32'd0;
            steady_state_cycles         <= 32'd0;
            steady_state_compute_cycles <= 32'd0;
            chkpt_readback_checksum     <= 32'd0;
            cur_tile                    <= 8'd0;
            cur_bank                    <= 1'b0;
            cur_tile_byte_off           <= 32'd0;
            next_tile_byte_off          <= 32'd0;
            rd_beat_cnt                 <= 12'd0;
            prefetch_issued             <= 1'b0;
            prefetch_done               <= 1'b0;
            slr0_done_seen              <= 1'b0;
            slr1_done_seen              <= 1'b0;
            slr2_done_seen              <= 1'b0;
            in_steady_state             <= 1'b0;
            ch0_rd_cmd_valid            <= 1'b0;
            ch0_rd_cmd_addr             <= 32'd0;
            ch0_rd_cmd_beats            <= 16'd0;
            ch0_wr_cmd_valid            <= 1'b0;
            ch0_wr_cmd_addr             <= 32'd0;
            ch0_wr_cmd_beats            <= 16'd0;
            ch0_wr_valid                <= 1'b0;
            ch0_wr_data                 <= 256'd0;
            ch1_rd_cmd_valid            <= 1'b0;
            ch1_rd_cmd_addr             <= 32'd0;
            ch1_rd_cmd_beats            <= 16'd0;
            ch1_wr_cmd_valid            <= 1'b0;
            ch1_wr_cmd_addr             <= 32'd0;
            ch1_wr_cmd_beats            <= 16'd0;
            ch1_wr_valid                <= 1'b0;
            ch1_wr_data                 <= 256'd0;
            slr0_bcast_valid            <= 1'b0;
            slr0_bcast_bank             <= 1'b0;
            slr0_bcast_addr             <= 12'd0;
            slr0_bcast_data             <= 256'd0;
            slr0_comp_start             <= 1'b0;
            slr0_comp_bank              <= 1'b0;
            slr0_red_start_req          <= 1'b0;
            adam_w_we                   <= 1'b0;
            adam_m_we                   <= 1'b0;
            adam_v_we                   <= 1'b0;
            adam_g_we                   <= 1'b0;
            adam_raddr                  <= 12'd0;
            adam_wr_phase               <= 2'd0;
            adam_wr_cnt                 <= 12'd0;
            adam_wr_pipe_v1             <= 1'b0;
            adam_wr_pipe_v2             <= 1'b0;
            chkpt_wr_active             <= 1'b0;
            chkpt_wr_cnt                <= 12'd0;
        end else begin
            // Clear 1-cycle strobes
            ch0_rd_cmd_valid   <= 1'b0;
            ch0_wr_cmd_valid   <= 1'b0;
            ch1_rd_cmd_valid   <= 1'b0;
            ch1_wr_cmd_valid   <= 1'b0;
            slr0_bcast_valid   <= 1'b0;
            slr0_comp_start    <= 1'b0;
            slr0_red_start_req <= 1'b0;
            adam_w_we          <= 1'b0;
            adam_m_we          <= 1'b0;
            adam_v_we          <= 1'b0;
            adam_g_we          <= 1'b0;

            if(captured) begin adam_w_we<=1;adam_w_waddr<=captured_addr;adam_w_wdata<=captured_weight;end
            if (busy) begin
                total_cycles <= total_cycles + 32'd1;
                if (slr0_comp_busy) begin
                    compute_active_cycles <= compute_active_cycles + 32'd1;
                end
                if (in_steady_state) begin
                    steady_state_cycles <= steady_state_cycles + 32'd1;
                    if (slr0_comp_busy) begin
                        steady_state_compute_cycles <= steady_state_compute_cycles + 32'd1;
                    end
                end
            end

            // Track checkpoint readback checksum on Channel 1
            if (ch1_rd_valid) begin
                chkpt_readback_checksum <= chkpt_readback_checksum ^
                    (ch1_rd_data[31:0]    + ch1_rd_data[63:32]   +
                     ch1_rd_data[95:64]   + ch1_rd_data[127:96]  +
                     ch1_rd_data[159:128] + ch1_rd_data[191:160] +
                     ch1_rd_data[223:192] + ch1_rd_data[255:224]);
            end

            case (state)
                S_IDLE: begin
                    if(start && invalid) done<=1;
                    if (launch) begin
                        busy                        <= 1'b1;
                        done                        <= 1'b0;
                        total_cycles                <= 32'd0;
                        compute_active_cycles       <= 32'd0;
                        steady_state_cycles         <= 32'd0;
                        steady_state_compute_cycles <= 32'd0;
                        chkpt_readback_checksum     <= 32'd0;
                        cur_tile                    <= 8'd0;
                        cur_bank                    <= 1'b0;
                        cur_tile_byte_off           <= 32'd0;
                        next_tile_byte_off          <= {15'd0,tile_beats,5'd0};
                        in_steady_state             <= 1'b0;
                        state                       <= S_PREFETCH0_CMD;
                    end
                end

                // Prefetch Tile 0 weights into bank 0 across SLR0 -> SLR1 -> SLR2
                S_PREFETCH0_CMD: begin
                    if (ch0_rd_cmd_ready) begin
                        ch0_rd_cmd_valid <= 1'b1;
                        ch0_rd_cmd_addr  <= cfg_w_base_addr;
                        ch0_rd_cmd_beats <= {4'd0, cfg_tile_beats};
                        rd_beat_cnt      <= 12'd0;
                        state            <= S_PREFETCH0_WAIT;
                    end
                end

                S_PREFETCH0_WAIT: begin
                    if (ch0_rd_valid) begin
                        slr0_bcast_valid <= 1'b1;
                        slr0_bcast_bank  <= 1'b0;
                        slr0_bcast_addr  <= rd_beat_cnt;
                        slr0_bcast_data  <= ch0_rd_data;
                        rd_beat_cnt      <= rd_beat_cnt + 12'd1;
                    end
                    if (ch0_rd_done) begin
                        // Wait 4 cycles implicit via state transition for SLR2 SLL arrival
                        state <= S_TILE_LAUNCH;
                    end
                end

                // Launch compute on cur_bank across all 3 SLRs, and immediately overlap
                // HBM2 DMA prefetch of Tile (cur_tile + 1) into !cur_bank!
                S_TILE_LAUNCH: begin
                    slr0_comp_start <= 1'b1;
                    slr0_comp_bank  <= cur_bank;
                    slr0_done_seen  <= 1'b0;
                    slr1_done_seen  <= 1'b0;
                    slr2_done_seen  <= 1'b0;
                    prefetch_issued <= 1'b0;
                    prefetch_done   <= (cur_tile + 8'd1 >= cfg_num_tiles);
                    in_steady_state <= 1'b1;
                    state           <= S_TILE_OVERLAP;
                end

                S_TILE_OVERLAP: begin
                    // Track compute completion across all 3 SLRs
                    if (slr0_comp_done) slr0_done_seen <= 1'b1;
                    if (dn10_s2_cd)     slr1_done_seen <= 1'b1;
                    if (done2_s0)       slr2_done_seen <= 1'b1;

                    // Overlapped HBM2 prefetch of next tile into !cur_bank
                    if (!prefetch_done && !prefetch_issued && ch0_rd_cmd_ready) begin
                        ch0_rd_cmd_valid <= 1'b1;
                        ch0_rd_cmd_addr  <= cfg_w_base_addr + next_tile_byte_off;
                        ch0_rd_cmd_beats <= {4'd0, cfg_tile_beats};
                        rd_beat_cnt      <= 12'd0;
                        prefetch_issued  <= 1'b1;
                    end

                    if (prefetch_issued && !prefetch_done) begin
                        if (ch0_rd_valid) begin
                            slr0_bcast_valid <= 1'b1;
                            slr0_bcast_bank  <= ~cur_bank;
                            slr0_bcast_addr  <= rd_beat_cnt;
                            slr0_bcast_data  <= ch0_rd_data;
                            rd_beat_cnt <= rd_beat_cnt + 12'd1;
                        end
                        if (ch0_rd_done) begin
                            prefetch_done <= 1'b1;
                        end
                    end

                    if (slr0_done_seen && slr1_done_seen && slr2_done_seen && prefetch_done) begin
                        state<=S_REDUCE_START;
                    end
                end

                S_REDUCE_START: begin
                    slr0_red_start_req<=1;
                    state<=S_REDUCE_WAIT;
                end

                S_REDUCE_WAIT: begin
                    if (slr0_red_v) begin
                        adam_g_we    <= 1'b1;
                        adam_g_waddr <= slr0_red_a;
                        adam_g_wdata <= gradient_word;
                        if (slr0_red_l) begin
                            state <= S_ADAM_RD_M_CMD;
                        end
                    end
                end

                // Read AdamW m state for the reduced tile from HBM2 ch0
                S_ADAM_RD_M_CMD: begin
                    if (ch0_rd_cmd_ready) begin
                        ch0_rd_cmd_valid <= 1'b1;
                        ch0_rd_cmd_addr  <= cfg_m_base_addr + cur_tile_byte_off;
                        ch0_rd_cmd_beats <= {4'd0, cfg_tile_beats};
                        rd_beat_cnt      <= 12'd0;
                        state            <= S_ADAM_RD_M_WAIT;
                    end
                end

                S_ADAM_RD_M_WAIT: begin
                    if (ch0_rd_valid) begin
                        adam_m_we    <= 1'b1;
                        adam_m_waddr <= rd_beat_cnt;
                        adam_m_wdata <= ch0_rd_data;
                        rd_beat_cnt  <= rd_beat_cnt + 12'd1;
                    end
                    if (ch0_rd_done) begin
                        state <= S_ADAM_RD_V_CMD;
                    end
                end

                // Read AdamW v state for the reduced tile from HBM2 ch0
                S_ADAM_RD_V_CMD: begin
                    if (ch0_rd_cmd_ready) begin
                        ch0_rd_cmd_valid <= 1'b1;
                        ch0_rd_cmd_addr  <= cfg_v_base_addr + cur_tile_byte_off;
                        ch0_rd_cmd_beats <= {4'd0, cfg_tile_beats};
                        rd_beat_cnt      <= 12'd0;
                        state            <= S_ADAM_RD_V_WAIT;
                    end
                end

                S_ADAM_RD_V_WAIT: begin
                    if (ch0_rd_valid) begin
                        adam_v_we    <= 1'b1;
                        adam_v_waddr <= rd_beat_cnt;
                        adam_v_wdata <= ch0_rd_data;
                        rd_beat_cnt  <= rd_beat_cnt + 12'd1;
                    end
                    if (ch0_rd_done) begin
                        adam_wr_phase<=0;adam_raddr<=0;state<=S_OPT_READ;
                    end
                end
                S_OPT_READ: state<=S_OPT_SETTLE;
                S_OPT_SETTLE: state<=S_OPT_START;
                S_OPT_START: state<=S_OPT_WAIT;
                S_OPT_WAIT: if(opt_done[0]) begin
                    adam_w_we<=1;adam_m_we<=1;adam_v_we<=1;
                    adam_w_waddr<=adam_raddr;adam_m_waddr<=adam_raddr;adam_v_waddr<=adam_raddr;
                    adam_w_wdata<=adam_w_next;adam_m_wdata<=adam_m_next;adam_v_wdata<=adam_v_next;
                    if(adam_raddr+1==cfg_tile_beats) state<=S_ADAM_WR_CMD;
                    else begin adam_raddr<=adam_raddr+1'b1;state<=S_OPT_READ;end
                end
                // Write updated (w', m', v') back to HBM2 ch0 (3x less traffic than per-SLR)
                S_ADAM_WR_CMD: begin
                    if (ch0_wr_cmd_ready) begin
                        ch0_wr_cmd_valid <= 1'b1;
                        ch0_wr_cmd_addr  <= (adam_wr_phase == 2'd0) ? (cfg_w_base_addr + cur_tile_byte_off) :
                                            (adam_wr_phase == 2'd1) ? (cfg_m_base_addr + cur_tile_byte_off) :
                                                                      (cfg_v_base_addr + cur_tile_byte_off);
                        ch0_wr_cmd_beats <= {4'd0, cfg_tile_beats};
                        adam_raddr       <= 12'd0;
                        adam_wr_cnt      <= 12'd0;
                        adam_wr_pipe_v1  <= 1'b0;
                        adam_wr_pipe_v2  <= 1'b0;
                        ch0_wr_valid     <= 1'b0;
                        state            <= S_ADAM_WR_STREAM;
                    end
                end

                S_ADAM_WR_STREAM: begin
                    if (!ch0_wr_valid && !adam_wr_pipe_v1 && !adam_wr_pipe_v2 && (adam_wr_cnt < cfg_tile_beats)) begin
                        adam_raddr      <= adam_wr_cnt;
                        adam_wr_pipe_v1 <= 1'b1;
                    end else if (adam_wr_pipe_v1) begin
                        adam_wr_pipe_v1 <= 1'b0;
                        adam_wr_pipe_v2 <= 1'b1;
                    end else if (adam_wr_pipe_v2) begin
                        adam_wr_pipe_v2 <= 1'b0;
                        ch0_wr_valid    <= 1'b1;
                        ch0_wr_data     <= (adam_wr_phase == 2'd0) ? adam_w_rdata :
                                           (adam_wr_phase == 2'd1) ? adam_m_rdata :
                                                                     adam_v_rdata;
                    end else if (ch0_wr_valid && ch0_wr_ready) begin
                        ch0_wr_valid <= 1'b0;
                        adam_wr_cnt  <= adam_wr_cnt + 12'd1;
                    end

                    if (ch0_wr_done) begin
                        if (adam_wr_phase == 2'd2) begin
                            if(cur_tile+1<cfg_num_tiles) begin
                                cur_tile<=cur_tile+1'b1;cur_bank<=~cur_bank;
                                cur_tile_byte_off<=next_tile_byte_off;
                                next_tile_byte_off<=next_tile_byte_off+tile_bytes;
                                state<=S_TILE_LAUNCH;
                            end else begin
                            in_steady_state<=0;
                            state <= (cfg_chkpt_beats != 12'd0) ? S_CHKPT_WR_CMD : S_FINISH;
                            end
                        end else begin
                            adam_wr_phase <= adam_wr_phase + 2'd1;
                            state         <= S_ADAM_WR_CMD;
                        end
                    end
                end

                // Channel 1: Stream layer-boundary activation checkpoint x_l to HBM2, then read back
                S_CHKPT_WR_CMD: begin
                    if (!chkpt_wr_active && ch1_wr_cmd_ready) begin
                        ch1_wr_cmd_valid <= 1'b1;
                        ch1_wr_cmd_addr  <= cfg_chkpt_base_addr;
                        ch1_wr_cmd_beats <= {4'd0, cfg_chkpt_beats};
                        chkpt_wr_active  <= 1'b1;
                        chkpt_wr_cnt     <= 12'd0;
                        ch1_wr_valid     <= 1'b0;
                    end else if (chkpt_wr_active) begin
                        if (!ch1_wr_valid && (chkpt_wr_cnt < cfg_chkpt_beats)) begin
                            ch1_wr_valid <= 1'b1;
                            // Deterministic 256-bit layer-boundary activation pattern
                            ch1_wr_data  <= {
                                32'hA500_0007 + {20'd0, chkpt_wr_cnt},
                                32'hA500_0006 + {20'd0, chkpt_wr_cnt},
                                32'hA500_0005 + {20'd0, chkpt_wr_cnt},
                                32'hA500_0004 + {20'd0, chkpt_wr_cnt},
                                32'hA500_0003 + {20'd0, chkpt_wr_cnt},
                                32'hA500_0002 + {20'd0, chkpt_wr_cnt},
                                32'hA500_0001 + {20'd0, chkpt_wr_cnt},
                                32'hA500_0000 + {20'd0, chkpt_wr_cnt}
                            };
                        end else if (ch1_wr_valid && ch1_wr_ready) begin
                            ch1_wr_valid <= 1'b0;
                            chkpt_wr_cnt <= chkpt_wr_cnt + 12'd1;
                        end
                        if (ch1_wr_done) begin
                            chkpt_wr_active <= 1'b0;
                            state           <= S_CHKPT_RD_CMD;
                        end
                    end
                end

                S_CHKPT_RD_CMD: begin
                    if (!chkpt_wr_active && ch1_rd_cmd_ready) begin
                        ch1_rd_cmd_valid <= 1'b1;
                        ch1_rd_cmd_addr  <= cfg_chkpt_base_addr;
                        ch1_rd_cmd_beats <= {4'd0, cfg_chkpt_beats};
                        chkpt_wr_active  <= 1'b1;
                    end else if (chkpt_wr_active && ch1_rd_done) begin
                        chkpt_wr_active <= 1'b0;
                        state           <= S_FINISH;
                    end
                end

                S_FINISH: begin
                    busy  <= 1'b0;
                    done  <= 1'b1;
                    state <= S_IDLE;
                end

                default: state <= S_IDLE;
            endcase
            // Drain the outstanding AXI command, then suppress subsequent writes.
            if (busy && ((ch0_rd_done && (error || ch0_rd_error)) ||
                         (ch1_rd_done && (error || ch1_rd_error)) ||
                         (ch0_wr_done && (error || ch0_wr_error)) ||
                         (ch1_wr_done && (error || ch1_wr_error)))) state<=S_FINISH;
        end
    end
endmodule
