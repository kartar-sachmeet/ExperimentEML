// R3 Pillar 6: Unified Zero-Multiplier TPU-Style R3 Chip Top-Level with Deterministic
// 5-Slot VLIW Execution Engine (Zero Runtime Dynamic Scheduler, Zero Multipliers!).
//
// Integrates ALL FIVE verified zero-multiplier R3 hardware pillars into a single
// cycle-deterministic VLIW tile controlled by one wide instruction bundle per cycle:
//   Slot 0 (DMA):        r3_dma_unpack16  (Pillar 3: Async HBM MX-Log4 / RAW-Log8 unpacker)
//   Slot 1 (MXU):        r3_mxu (Log8)    (Pillar 1: 16x16 ping-pong weight-stationary systolic)
//   Slot 2 (ICI):        r3_ici_router    (Pillar 4: 512b/clk in-link bit-exact AllReduce / PeakMax)
//   Slot 3 (VPU):        16x r3_vpu_lane  (Pillar 2: 7-stage Q14->Q16 + epilogue + Log8 encoder)
//   Slot 4 (SparseCore): r3_sparsecore    (Pillar 5: MoE top-8 priority sorter + 16-chip histogram)
//
// A 1-cycle pipeline balance register (`mxu_south_d1`) aligns the local MXU->VPU bypass path
// with the 1-cycle registered ICI in-link AllReduce path so mixed AllReduce + local tiles
// stream back-to-back into all 16 VPU lanes with ZERO structural hazards and ZERO bubbles.
// Synthesized with strict Yosys `select -assert-none t:$mul t:$macc` across the ENTIRE chip!

module r3_chip_top #(
    parameter ROWS = 16,
    parameter COLS = 16
)(
    input  wire                   clk,
    input  wire                   rst,

    // --- VLIW Slot 0: Async HBM DMA Weight Unpacker (Pillar 3) ---
    input  wire                   vliw_dma_valid,
    input  wire                   vliw_dma_mode,      // 0=RAW_LOG8 (128b), 1=MX_LOG4 (64b)
    input  wire                   vliw_dma_bank,      // 0->w_bank0, 1->w_bank1
    input  wire [127:0]           hbm_beat,
    input  wire [6:0]             dma_group_bias,
    input  wire [1:0]             dma_step_sel,

    // --- VLIW Slot 1: 16x16 Ping-Pong Systolic Log8 MXU (Pillar 1) ---
    input  wire                   vliw_mxu_active,    // Static VLIW schedule active hint (telemetry)
    input  wire [ROWS-1:0]        mxu_w_sel_west,
    input  wire [ROWS*8-1:0]      mxu_a_in_west,
    input  wire [COLS*32-1:0]     mxu_psum_in_north,

    // --- VLIW Slot 2: 512-bit/cycle Torus ICI In-Link Collective Router (Pillar 4) ---
    input  wire                   vliw_ici_valid,
    input  wire [1:0]             vliw_ici_op,        // 0=BYPASS, 1=REDUCE_ADD, 2=PEAK_MAX, 3=GATHER_FWD
    input  wire [COLS*32-1:0]     ici_link_in,
    input  wire [COLS-1:0]        vliw_vpu_src_ici,   // Per-col static mux: 1=ici_link_out, 0=mxu_south_d1

    // --- VLIW Slot 3: 16-Lane Streaming Zero-Multiplier VPU Epilogue (Pillar 2) ---
    input  wire [COLS-1:0]        vliw_vpu_valid_col,
    input  wire [COLS*2-1:0]      vliw_vpu_op_col,
    input  wire [COLS*16-1:0]     vpu_scale_col,
    input  wire [COLS*32-1:0]     vpu_aux_col,

    // --- VLIW Slot 4: Lightweight MoE SparseCore (Pillar 5) ---
    input  wire                   vliw_sc_batch_clear,
    input  wire [7:0]             sc_chip_capacity,
    input  wire                   vliw_sc_tok_start,
    input  wire                   vliw_sc_score_valid,
    input  wire [7:0]             sc_expert_id,
    input  wire signed [15:0]     sc_score,
    input  wire                   vliw_sc_commit,
    input  wire [7:0]             sc_tok_id,

    // --- Unified Streaming Outputs ---
    output wire [COLS-1:0]        vpu_out_valid_col,
    output wire [COLS*32-1:0]     vpu_out_q16_col,
    output wire [COLS*8-1:0]      vpu_out_log8_col,
    output wire [COLS-1:0]        vpu_out_ovf_col,

    output wire                   ici_out_valid,
    output wire [COLS*32-1:0]     ici_link_out,
    output wire                   ici_local_valid,
    output wire [COLS*32-1:0]     ici_local_out,
    output wire                   ici_ovf_out,

    output wire                   sc_desc_valid,
    output wire [7:0]             sc_desc_tok_id,
    output wire [7:0]             sc_desc_expert_id,
    output wire [3:0]             sc_desc_dst_chip,
    output wire [7:0]             sc_desc_dense_slot,
    output wire                   sc_desc_dropped,
    output wire [7:0]             sc_max_chip_load,
    output wire [16*8-1:0]        sc_chip_hist_flat,

    // --- Hardware VLIW Utilization & HBM Traffic Telemetry ---
    output wire [15:0]            dma_bytes_fetched,
    output reg  [15:0]            cyc_total,
    output reg  [15:0]            cyc_dma_active,
    output reg  [15:0]            cyc_mxu_active,
    output reg  [15:0]            cyc_ici_active,
    output reg  [15:0]            cyc_vpu_active,
    output reg  [15:0]            cyc_sc_active,
    output reg  [15:0]            cyc_multi_issue     // Cycles with >= 3 VLIW slots active simultaneously
);
    // ------------------------------------------------------------------
    // Pillar 3: Async HBM DMA MX-Log4 / RAW-Log8 Unpacker -> MXU North
    // ------------------------------------------------------------------
    wire         mxu_w_shift0;
    wire         mxu_w_shift1;
    wire [127:0] mxu_w_north;

    r3_dma_unpack16 u_dma (
        .clk           (clk),
        .rst           (rst),
        .dma_valid     (vliw_dma_valid),
        .dma_mode      (vliw_dma_mode),
        .target_bank   (vliw_dma_bank),
        .hbm_beat      (hbm_beat),
        .group_bias    (dma_group_bias),
        .step_sel      (dma_step_sel),
        .mxu_w_shift0  (mxu_w_shift0),
        .mxu_w_shift1  (mxu_w_shift1),
        .mxu_w_north   (mxu_w_north),
        .bytes_fetched (dma_bytes_fetched)
    );

    // ------------------------------------------------------------------
    // Pillar 1: 16x16 Ping-Pong Weight-Stationary Zero-Mul Log8 MXU
    // ------------------------------------------------------------------
    wire [COLS*32-1:0] mxu_south;

    r3_mxu #(
        .FORMAT(0),
        .ROWS(ROWS),
        .COLS(COLS)
    ) u_mxu (
        .clk            (clk),
        .rst            (rst),
        .w_shift0       (mxu_w_shift0),
        .w_shift1       (mxu_w_shift1),
        .w_in_north     (mxu_w_north),
        .w_sel_west     (mxu_w_sel_west),
        .a_in_west      (mxu_a_in_west),
        .psum_in_north  (mxu_psum_in_north),
        .psum_out_south (mxu_south)
    );

    // 1-cycle pipeline-balance register so local MXU->VPU bypass aligns
    // cycle-for-cycle with registered 1-cycle ICI in-link AllReduce!
    reg [COLS*32-1:0] mxu_south_d1;
    always @(posedge clk) begin
        if (rst) mxu_south_d1 <= {(COLS*32){1'b0}};
        else     mxu_south_d1 <= mxu_south;
    end

    // ------------------------------------------------------------------
    // Pillar 4: Direct-Connect 512-bit/cycle In-Link Torus ICI Router
    // ------------------------------------------------------------------
    r3_ici_router #(.LANES(COLS)) u_ici (
        .clk          (clk),
        .rst          (rst),
        .valid_in     (vliw_ici_valid),
        .op_in        (vliw_ici_op),
        .link_in      (ici_link_in),
        .local_in     (mxu_south),
        .valid_out    (ici_out_valid),
        .link_out     (ici_link_out),
        .local_valid  (ici_local_valid),
        .local_out    (ici_local_out),
        .overflow_out (ici_ovf_out)
    );

    // ------------------------------------------------------------------
    // Pillar 2: 16-Lane Streaming Zero-Multiplier VPU Epilogue
    // ------------------------------------------------------------------
    genvar c;
    generate
        for (c = 0; c < COLS; c = c + 1) begin : gen_vpu_lane
            wire signed [31:0] lane_dot = vliw_vpu_src_ici[c]
                ? $signed(ici_link_out[c*32 +: 32])
                : $signed(mxu_south_d1[c*32 +: 32]);

            r3_vpu_lane u_lane (
                .clk          (clk),
                .rst          (rst),
                .valid_in     (vliw_vpu_valid_col[c]),
                .ep_op_in     (vliw_vpu_op_col[c*2 +: 2]),
                .dot_in       (lane_dot),
                .scale_in     ($signed(vpu_scale_col[c*16 +: 16])),
                .aux_in       ($signed(vpu_aux_col[c*32 +: 32])),
                .valid_out    (vpu_out_valid_col[c]),
                .y_q16_out    (vpu_out_q16_col[c*32 +: 32]),
                .y_log8_out   (vpu_out_log8_col[c*8 +: 8]),
                .overflow_out (vpu_out_ovf_col[c])
            );
        end
    endgenerate

    // ------------------------------------------------------------------
    // Pillar 5: Lightweight MoE SparseCore (Runs Concurrently!)
    // ------------------------------------------------------------------
    r3_sparsecore u_sparsecore (
        .clk             (clk),
        .rst             (rst),
        .batch_clear     (vliw_sc_batch_clear),
        .chip_capacity   (sc_chip_capacity),
        .tok_start       (vliw_sc_tok_start),
        .score_valid     (vliw_sc_score_valid),
        .expert_id_in    (sc_expert_id),
        .score_in        (sc_score),
        .commit_tok      (vliw_sc_commit),
        .tok_id_in       (sc_tok_id),
        .desc_valid      (sc_desc_valid),
        .desc_tok_id     (sc_desc_tok_id),
        .desc_expert_id  (sc_desc_expert_id),
        .desc_dst_chip   (sc_desc_dst_chip),
        .desc_dense_slot (sc_desc_dense_slot),
        .desc_dropped    (sc_desc_dropped),
        .max_chip_load   (sc_max_chip_load),
        .chip_hist_flat  (sc_chip_hist_flat)
    );

    // ------------------------------------------------------------------
    // Hardware VLIW Slot Overlap & Utilization Telemetry
    // ------------------------------------------------------------------
    wire vpu_any_active = |vliw_vpu_valid_col;
    wire sc_any_active  = vliw_sc_score_valid || sc_desc_valid;
    wire [2:0] active_slots =
        {2'd0, vliw_dma_valid} +
        {2'd0, vliw_mxu_active} +
        {2'd0, vliw_ici_valid} +
        {2'd0, vpu_any_active} +
        {2'd0, sc_any_active};

    always @(posedge clk) begin
        if (rst) begin
            cyc_total       <= 16'd0;
            cyc_dma_active  <= 16'd0;
            cyc_mxu_active  <= 16'd0;
            cyc_ici_active  <= 16'd0;
            cyc_vpu_active  <= 16'd0;
            cyc_sc_active   <= 16'd0;
            cyc_multi_issue <= 16'd0;
        end else begin
            cyc_total <= cyc_total + 16'd1;
            if (vliw_dma_valid)       cyc_dma_active  <= cyc_dma_active  + 16'd1;
            if (vliw_mxu_active)      cyc_mxu_active  <= cyc_mxu_active  + 16'd1;
            if (vliw_ici_valid)       cyc_ici_active  <= cyc_ici_active  + 16'd1;
            if (vpu_any_active)       cyc_vpu_active  <= cyc_vpu_active  + 16'd1;
            if (sc_any_active)        cyc_sc_active   <= cyc_sc_active   + 16'd1;
            if (active_slots >= 3'd3) cyc_multi_issue <= cyc_multi_issue + 16'd1;
        end
    end
endmodule
