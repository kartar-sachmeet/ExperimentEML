// R3 Pillar 5: TPU-Style Lightweight SparseCore for DeepSeek-V3 MoE Routing
// (Top-8 Streaming Expert Router + Deterministic Histogram / Dense Bin-Packer + Scatter DMA)
//
// Keeps Pillar 1's dense Log8 MXU completely un-stalled during Mixture-of-Experts layers
// (e.g., DeepSeek-V3: 256 routed experts, top-8 active per token, 16-chip Expert Parallelism):
//   1. `r3_moe_topk8`: Streaming 8-slot hardware priority insertion sorter (16-bit signed
//      scores, 8-bit expert IDs, deterministic lowest-ID tie-break, ZERO multipliers!).
//   2. `r3_sparsecore`: Integrates `r3_moe_topk8` with a 16-rank EP-chip load histogram,
//      capacity-guard skew detector, and dense scatter-slot address generator so irregular
//      token dispatch packs directly into contiguous MXU-friendly VMEM buffers.

module r3_moe_topk8 (
    input  wire                clk,
    input  wire                rst,
    input  wire                tok_start,     // Clear top-8 slots for a new token
    input  wire                score_valid,   // Stream 1 (expert_id, score) per clock
    input  wire [7:0]          expert_id_in,
    input  wire signed [15:0]  score_in,
    output wire [8*8-1:0]      top_ids_flat,
    output wire [8*16-1:0]     top_scores_flat
);
    reg [7:0]         ids    [0:7];
    reg signed [15:0] scores [0:7];

    // Strict deterministic comparison: strictly greater score, OR equal score with smaller expert_id
    wire [7:0] beats;
    genvar k;
    generate
        for (k = 0; k < 8; k = k + 1) begin : gen_cmp
            assign beats[k] = (score_in > scores[k]) ||
                              ((score_in == scores[k]) && (expert_id_in < ids[k]));
            assign top_ids_flat[k*8 +: 8]       = ids[k];
            assign top_scores_flat[k*16 +: 16]  = scores[k];
        end
    endgenerate

    integer i;
    always @(posedge clk) begin
        if (rst || tok_start) begin
            for (i = 0; i < 8; i = i + 1) begin
                ids[i]    <= 8'hFF;
                scores[i] <= -16'sd32768;
            end
        end else if (score_valid) begin
            // Parallel insertion into sorted descending 8-slot array in 1 clock!
            for (i = 0; i < 8; i = i + 1) begin
                if (i == 0) begin
                    if (beats[0]) begin
                        ids[0]    <= expert_id_in;
                        scores[0] <= score_in;
                    end
                end else begin
                    if (beats[i] && !beats[i-1]) begin
                        // Insert new element right here
                        ids[i]    <= expert_id_in;
                        scores[i] <= score_in;
                    end else if (beats[i] && beats[i-1]) begin
                        // Shift down element from slot i-1
                        ids[i]    <= ids[i-1];
                        scores[i] <= scores[i-1];
                    end
                end
            end
        end
    end
endmodule

// Lightweight R3 SparseCore: Top-8 MoE Router + 16-Chip EP Histogram + Dense Bin-Packer
// + Capacity-Guard Skew Detector (zero multipliers, 1-cycle emit per selected expert!).
module r3_sparsecore (
    input  wire                clk,
    input  wire                rst,
    input  wire                batch_clear,   // Reset per-chip histograms & max-load tracker
    input  wire [7:0]          chip_capacity, // Max routed tokens per EP chip before overflow flag
    // Streaming router score intake
    input  wire                tok_start,
    input  wire                score_valid,
    input  wire [7:0]          expert_id_in,
    input  wire signed [15:0]  score_in,
    // Commit pulse after all 256 scores for token `tok_id_in` have streamed:
    // Sequentially emits 8 scatter-DMA descriptors (1/clock over 8 cycles, overlapping next token!)
    input  wire                commit_tok,
    input  wire [7:0]          tok_id_in,
    // Emitted dense scatter-gather DMA descriptor stream (feeds Pillar 4 ICI all-to-all!)
    output reg                 desc_valid,
    output reg  [7:0]          desc_tok_id,
    output reg  [7:0]          desc_expert_id,
    output reg  [3:0]          desc_dst_chip,   // expert_id[7:4] for 16-chip EP (16 experts/chip)
    output reg  [7:0]          desc_dense_slot, // Contiguous VMEM slot index on destination chip
    output reg                 desc_dropped,    // Capacity-guard skew drop flag
    output reg  [7:0]          max_chip_load,   // Live hardware skew telemetry
    output wire [16*8-1:0]     chip_hist_flat   // 16 EP-chip load counters for scheduler/telemetry
);
    wire [8*8-1:0]  top_ids_w;
    wire [8*16-1:0] top_scores_w;

    r3_moe_topk8 u_topk8 (
        .clk             (clk),
        .rst             (rst),
        .tok_start       (tok_start),
        .score_valid     (score_valid),
        .expert_id_in    (expert_id_in),
        .score_in        (score_in),
        .top_ids_flat    (top_ids_w),
        .top_scores_flat (top_scores_w)
    );

    // Latch snapshot on commit_tok so topk8 can immediately start sorting the NEXT token!
    reg [7:0]  snap_ids [0:7];
    reg [7:0]  snap_tok;
    reg [3:0]  emit_idx; // 0..7 active, 8 = idle
    reg [7:0]  chip_cnt [0:15];

    genvar c;
    generate
        for (c = 0; c < 16; c = c + 1) begin : gen_hist_out
            assign chip_hist_flat[c*8 +: 8] = chip_cnt[c];
        end
    endgenerate

    wire       emitting  = (emit_idx < 4'd8);
    wire [7:0] cur_exp   = snap_ids[emit_idx[2:0]];
    wire [3:0] cur_chip  = cur_exp[7:4];
    wire [7:0] cur_load  = chip_cnt[cur_chip];
    wire       over_cap  = (cur_load >= chip_capacity);
    wire [7:0] next_load = cur_load + 8'd1;

    integer i;
    always @(posedge clk) begin
        if (rst || batch_clear) begin
            emit_idx        <= 4'd8;
            snap_tok        <= 8'd0;
            desc_valid      <= 1'b0;
            desc_tok_id     <= 8'd0;
            desc_expert_id  <= 8'd0;
            desc_dst_chip   <= 4'd0;
            desc_dense_slot <= 8'd0;
            desc_dropped    <= 1'b0;
            max_chip_load   <= 8'd0;
            for (i = 0; i < 8; i = i + 1) snap_ids[i] <= 8'd0;
            for (i = 0; i < 16; i = i + 1) chip_cnt[i] <= 8'd0;
        end else begin
            if (commit_tok) begin
                for (i = 0; i < 8; i = i + 1)
                    snap_ids[i] <= top_ids_w[i*8 +: 8];
                snap_tok <= tok_id_in;
                emit_idx <= 4'd0;
            end else if (emitting) begin
                emit_idx <= emit_idx + 4'd1;
            end

            desc_valid <= emitting;
            if (emitting) begin
                desc_tok_id    <= snap_tok;
                desc_expert_id <= cur_exp;
                desc_dst_chip  <= cur_chip;
                desc_dropped   <= over_cap;
                if (!over_cap) begin
                    desc_dense_slot    <= cur_load;
                    chip_cnt[cur_chip] <= next_load;
                    if (next_load > max_chip_load)
                        max_chip_load <= next_load;
                end else begin
                    desc_dense_slot <= 8'hFF;
                end
            end
        end
    end
endmodule
