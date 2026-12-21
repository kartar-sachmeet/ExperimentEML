// =============================================================================
// eml_lane_array.v -- N parallel eml_fused_signed4_lane instances (mode 2) that
// compute a signed-log matrix-vector product y = W x one row tile at a time.
//
// Every term is   sign(x_i) sign(W_oi) exp(log|x_i| + log|W_oi| - cfg_ref),
// produced by the unmodified lane in mode 2 (ln_abs_g = 0, op_neg = 0) and
// returned as a Q8.24 value. A zero flag on either operand forces the term to 0.
// The operand word is 34 bits: {zero, sign, log|v| as Q10.22}.
//
// Dataflow (output stationary):
//   * Activations are preloaded into a synchronous buffer (ACT_DEPTH x 34) and
//     one entry per cycle is broadcast to every lane.
//   * Weights stream in beats of N_LANES x 34 bits. Lane l of row tile t
//     receives W[t*N_LANES + l][i] at activation index i.
//   * A token-bucket link model admits at most cfg_link_bits per cycle on
//     average (0 = unlimited). Beats enter a bounded FIFO; a full FIFO
//     deasserts src_ready (backpressure to the source).
//   * Each lane owns an ACC_W-bit accumulator. On the last term of a row the
//     N sums move into a result shift register that drains one result per
//     cycle through a valid/ready port. If that register is still busy when the
//     next tile finishes, every lane and the tag pipeline stall.
//
// Wide accumulation: |term| <= 2^31 LSB and in_dim <= ACT_DEPTH = 2^13, so a
// 48-bit sum cannot wrap (2^44 < 2^47).
//
// No '*' operators. Row indices use running adders.
// =============================================================================
`timescale 1ns/1ps

module eml_lane_array #(
    parameter integer N_LANES    = 4,
    parameter integer FIFO_DEPTH = 8,     // power of two
    parameter integer FIFO_AW    = 3,
    parameter integer ACT_DEPTH  = 8192,
    parameter integer ACT_AW     = 13,
    parameter integer ACC_W      = 48,
    parameter integer CNT_W      = 40
) (
    input  wire clk,
    input  wire rst,

    // Job configuration, held stable from start until done.
    input  wire [ACT_AW:0]     cfg_in_dim,     // terms per row, 1..ACT_DEPTH
    input  wire [31:0]         cfg_out_rows,   // real rows; extra lanes are padding
    input  wire [31:0]         cfg_tiles,      // ceil(cfg_out_rows / N_LANES)
    input  wire [15:0]         cfg_link_bits,  // average link bits per cycle, 0 = unlimited
    input  wire signed [33:0]  cfg_ref,        // broadcast ref_lse (Q12.22), e.g. s*ln2
    input  wire                start,          // one-cycle pulse

    // Activation preload (before start).
    input  wire                act_we,
    input  wire [ACT_AW-1:0]   act_waddr,
    input  wire [33:0]         act_wdata,

    // Weight stream.
    input  wire                     src_valid,
    output wire                     src_ready,
    input  wire [N_LANES*34-1:0]    src_data,

    // Results, one per cycle.
    output wire                     res_valid,
    input  wire                     res_ready,
    output wire [31:0]              res_row,
    output wire signed [ACC_W-1:0]  res_value,

    output reg                      running,
    output reg                      done,

    // Measured counters (reset by start, frozen at done).
    output reg [CNT_W-1:0] cnt_cycles,        // start .. done
    output reg [CNT_W-1:0] cnt_beats_in,      // beats accepted from the link
    output reg [CNT_W-1:0] cnt_link_wait,     // source valid, FIFO has room, credit short
    output reg [CNT_W-1:0] cnt_link_full,     // source valid, credit ok, FIFO full
    output reg [CNT_W-1:0] cnt_issued,        // beats issued to the lanes
    output reg [CNT_W-1:0] cnt_starve,        // issue slot empty because FIFO empty (beats remain)
    output reg [CNT_W-1:0] cnt_drain,         // cycles after the last beat was issued
    output reg [CNT_W-1:0] cnt_out_stall,     // array stalled on the result register
    output reg [CNT_W-1:0] cnt_useful_terms,  // issued terms on real (non-padding) rows
    output reg [CNT_W-1:0] cnt_zero_terms,    // issued terms with a zero flag, all lanes
    output reg [CNT_W-1:0] cnt_rail_terms,    // outputs at +/-2^31 (saturation rail)
    output reg [CNT_W-1:0] cnt_flush_terms,   // nonzero operands whose term rounded to 0
    output reg [CNT_W-1:0] cnt_results,       // results accepted on the output port
    output reg [CNT_W-1:0] cnt_fifo_occ_sum,  // sum of FIFO occupancy over cycles
    output reg [FIFO_AW:0] fifo_max_occ,
    output reg             err_tag_mismatch   // sticky: tag pipeline disagrees with lane 0
);
    localparam integer BEAT_BITS = N_LANES * 34;
    localparam integer CREDIT_W  = 18;
    localparam [CREDIT_W-1:0] BEAT_C = BEAT_BITS;
    localparam [CREDIT_W-1:0] CAP_C  = 2 * BEAT_BITS;
    localparam integer LAT = 5;   // lane in_valid -> out_valid
    localparam integer LANE_BITS = N_LANES > 1 ? $clog2(N_LANES) : 1;

    // -------------------------------------------------------------------------
    // Activation buffer (synchronous read, BRAM style)
    // -------------------------------------------------------------------------
    reg [33:0] act_mem [0:ACT_DEPTH-1];
    always @(posedge clk)
        if (act_we) act_mem[act_waddr] <= act_wdata;

    // -------------------------------------------------------------------------
    // Link model and bounded weight FIFO
    // -------------------------------------------------------------------------
    reg [CREDIT_W-1:0] credit;
    reg [BEAT_BITS-1:0] fifo_mem [0:FIFO_DEPTH-1];
    reg [FIFO_AW-1:0]   wptr, rptr;
    reg [FIFO_AW:0]     count;

    wire unlimited = cfg_link_bits == 16'd0;
    wire credit_ok = unlimited || (credit >= BEAT_C);
    wire fifo_full = count == FIFO_DEPTH[FIFO_AW:0];
    assign src_ready = running && credit_ok && !fifo_full;
    wire push = src_valid && src_ready;

    wire [CREDIT_W:0] credit_add = {1'b0, credit} + {3'd0, cfg_link_bits};
    wire [CREDIT_W:0] credit_sub = push ? credit_add - {1'b0, BEAT_C} : credit_add;
    wire [CREDIT_W-1:0] credit_next = credit_sub > {1'b0, CAP_C} ? CAP_C : credit_sub[CREDIT_W-1:0];

    // -------------------------------------------------------------------------
    // Issue stage: pop one beat, read the activation, broadcast to the lanes
    // -------------------------------------------------------------------------
    wire stall_all;
    wire advance = !stall_all;
    reg  [31:0] tiles_issued;
    wire beats_remain = running && (tiles_issued != cfg_tiles);
    wire pop = advance && beats_remain && (count != 0);

    reg  [ACT_AW-1:0]    act_addr;
    wire                 row_last = {1'b0, act_addr} == cfg_in_dim - 1'b1;
    reg                  iss_valid, iss_last;
    reg  [BEAT_BITS-1:0] iss_w;
    reg  [33:0]          iss_x;
    reg  [LANE_BITS:0]   iss_useful;    // real rows in the issued tile
    reg  [31:0]          issue_row_base;
    wire [31:0]          issue_rows_left = cfg_out_rows - issue_row_base;
    wire [LANE_BITS:0]   tile_useful = issue_rows_left >= N_LANES ? N_LANES[LANE_BITS:0]
                                                                   : issue_rows_left[LANE_BITS:0];

    always @(posedge clk) begin
        if (rst) begin
            iss_valid <= 1'b0;
            iss_last  <= 1'b0;
        end else if (advance) begin
            iss_valid <= pop;
            if (pop) begin
                iss_w      <= fifo_mem[rptr];
                iss_x      <= act_mem[act_addr];
                iss_last   <= row_last;
                iss_useful <= tile_useful;
            end
        end
    end

    // -------------------------------------------------------------------------
    // Lanes
    // -------------------------------------------------------------------------
    wire [N_LANES-1:0] lane_out_valid;
    wire [N_LANES*32-1:0] lane_term;
    wire [N_LANES-1:0] iss_zero;

    genvar l;
    generate
        for (l = 0; l < N_LANES; l = l + 1) begin : lane
            wire [33:0] wv = iss_w[l*34 +: 34];
            assign iss_zero[l] = iss_x[33] | wv[33];
            wire [31:0] term;
            wire ov;
            eml_fused_signed4_lane u_lane (
                .clk(clk), .rst(rst),
                .in_valid(iss_valid), .mode(2'd2), .op_neg(1'b0),
                .g_sign(iss_x[32] ^ wv[32]), .g_zero(iss_zero[l]),
                .clear_acc(1'b0),
                .x_in(iss_x[31:0]), .w_in(wv[31:0]),
                .ref_lse(cfg_ref), .ln_abs_g(32'sd0),
                .out_valid(ov), .out_mode(), .out_op_neg(), .term_grad(term),
                .max_u(), .sum_acc(),
                .ln_start(1'b0), .ln_acc_in(36'd0), .ln_max_in(34'sd0),
                .ln_valid(), .lse_out(),
                .stall(stall_all), .ln_domain_error()
            );
            assign lane_out_valid[l] = ov;
            assign lane_term[l*32 +: 32] = term;
        end
    endgenerate

    // Tag pipeline matching the lane latency: valid, last, per-lane zero flags.
    reg [LAT-1:0]             tag_valid, tag_last;
    reg [N_LANES*LAT-1:0]     tag_zero;     // stage s occupies bits [s*N_LANES +: N_LANES]
    always @(posedge clk) begin
        if (rst) begin
            tag_valid <= 0;
            tag_last  <= 0;
        end else if (advance) begin
            tag_valid <= {tag_valid[LAT-2:0], iss_valid};
            tag_last  <= {tag_last[LAT-2:0],  iss_valid & iss_last};
            tag_zero  <= {tag_zero[N_LANES*(LAT-1)-1:0], iss_zero};
        end
    end
    wire [N_LANES-1:0] out_zero = tag_zero[N_LANES*(LAT-1) +: N_LANES];
    wire out_v    = tag_valid[LAT-1];
    wire out_last = tag_last[LAT-1];

    // -------------------------------------------------------------------------
    // Accumulators and result shift register
    // -------------------------------------------------------------------------
    reg                     bank_busy;
    reg  [LANE_BITS:0]      bank_left;      // real rows still to emit
    reg  [31:0]             out_row;
    reg  [31:0]             load_row_base;
    wire [31:0]             load_rows_left = cfg_out_rows - load_row_base;

    assign stall_all = out_v && out_last && bank_busy;
    wire load     = advance && out_v && out_last;   // advance implies !bank_busy here
    wire res_fire = res_valid && res_ready;

    wire [N_LANES*ACC_W-1:0] bank_flat;
    generate
        for (l = 0; l < N_LANES; l = l + 1) begin : accum
            reg  signed [ACC_W-1:0] acc_r, bank_r;
            wire [31:0] t = lane_term[l*32 +: 32];
            wire signed [ACC_W-1:0] sum = acc_r + {{(ACC_W-32){t[31]}}, t};
            wire signed [ACC_W-1:0] next_bank;
            if (l + 1 < N_LANES) begin : shift
                assign next_bank = bank_flat[(l+1)*ACC_W +: ACC_W];
            end else begin : tail
                assign next_bank = {ACC_W{1'b0}};
            end
            always @(posedge clk) begin
                if (rst || start)          acc_r <= 0;
                else if (advance && out_v) acc_r <= out_last ? {ACC_W{1'b0}} : sum;
                if (load)          bank_r <= sum;
                else if (res_fire) bank_r <= next_bank;
            end
            assign bank_flat[l*ACC_W +: ACC_W] = bank_r;
        end
    endgenerate

    assign res_valid = bank_busy;
    assign res_row   = out_row;
    assign res_value = bank_flat[ACC_W-1:0];

    always @(posedge clk) begin
        if (rst || start) begin
            bank_busy     <= 1'b0;
            bank_left     <= 0;
            out_row       <= 0;
            load_row_base <= 0;
        end else if (load) begin
            bank_busy     <= 1'b1;
            bank_left     <= load_rows_left >= N_LANES ? N_LANES[LANE_BITS:0]
                                                       : load_rows_left[LANE_BITS:0];
            out_row       <= load_row_base;
            load_row_base <= load_row_base + N_LANES;
        end else if (res_fire) begin
            out_row   <= out_row + 1;
            bank_left <= bank_left - 1'b1;
            if (bank_left == 1) bank_busy <= 1'b0;
        end
    end

    // -------------------------------------------------------------------------
    // Control: FIFO, credit, addresses, done
    // -------------------------------------------------------------------------
    always @(posedge clk) begin
        if (rst) begin
            running <= 1'b0;
            done    <= 1'b0;
            credit  <= 0;
            wptr <= 0; rptr <= 0; count <= 0;
            act_addr <= 0; tiles_issued <= 0; issue_row_base <= 0;
        end else if (start) begin
            running <= 1'b1;
            done    <= 1'b0;
            credit  <= 0;
            wptr <= 0; rptr <= 0; count <= 0;
            act_addr <= 0; tiles_issued <= 0; issue_row_base <= 0;
        end else begin
            if (running) credit <= credit_next;
            if (push) begin
                fifo_mem[wptr] <= src_data;
                wptr <= wptr + 1'b1;
            end
            if (pop) begin
                rptr     <= rptr + 1'b1;
                act_addr <= row_last ? {ACT_AW{1'b0}} : act_addr + 1'b1;
                if (row_last) begin
                    tiles_issued   <= tiles_issued + 1;
                    issue_row_base <= issue_row_base + N_LANES;
                end
            end
            count <= count + (push ? 1'b1 : 1'b0) - (pop ? 1'b1 : 1'b0);
            if (running && cnt_results == cfg_out_rows) begin
                running <= 1'b0;
                done    <= 1'b1;
            end
        end
    end

    // -------------------------------------------------------------------------
    // Counters
    // -------------------------------------------------------------------------
    function [LANE_BITS+1:0] popcount;
        input [N_LANES-1:0] v;
        integer j;
        begin
            popcount = 0;
            for (j = 0; j < N_LANES; j = j + 1) popcount = popcount + v[j];
        end
    endfunction

    wire [N_LANES-1:0] rail_v, flush_v;
    generate
        for (l = 0; l < N_LANES; l = l + 1) begin : stat
            wire [31:0] t = lane_term[l*32 +: 32];
            assign rail_v[l]  = (t == 32'h7fffffff) || (t == 32'h80000000);
            assign flush_v[l] = (t == 32'd0) && !out_zero[l];
        end
    endgenerate

    always @(posedge clk) begin
        if (rst || start) begin
            cnt_cycles <= 0; cnt_beats_in <= 0; cnt_link_wait <= 0; cnt_link_full <= 0;
            cnt_issued <= 0; cnt_starve <= 0; cnt_drain <= 0; cnt_out_stall <= 0;
            cnt_useful_terms <= 0; cnt_zero_terms <= 0; cnt_rail_terms <= 0;
            cnt_flush_terms <= 0; cnt_results <= 0; cnt_fifo_occ_sum <= 0;
            fifo_max_occ <= 0;
            if (rst) err_tag_mismatch <= 1'b0;
        end else if (running) begin
            cnt_cycles       <= cnt_cycles + 1;
            cnt_fifo_occ_sum <= cnt_fifo_occ_sum + count;
            if (count > fifo_max_occ) fifo_max_occ <= count;
            if (push) cnt_beats_in <= cnt_beats_in + 1;
            if (src_valid && !credit_ok && !fifo_full) cnt_link_wait <= cnt_link_wait + 1;
            if (src_valid && credit_ok && fifo_full)   cnt_link_full <= cnt_link_full + 1;
            if (pop) cnt_issued <= cnt_issued + 1;
            if (advance && beats_remain && count == 0) cnt_starve <= cnt_starve + 1;
            if (!beats_remain) cnt_drain <= cnt_drain + 1;
            if (stall_all) cnt_out_stall <= cnt_out_stall + 1;
            if (advance && iss_valid) begin
                cnt_useful_terms <= cnt_useful_terms + iss_useful;
                cnt_zero_terms   <= cnt_zero_terms + popcount(iss_zero);
            end
            if (advance && out_v) begin
                cnt_rail_terms  <= cnt_rail_terms  + popcount(rail_v);
                cnt_flush_terms <= cnt_flush_terms + popcount(flush_v);
            end
            if (res_fire) cnt_results <= cnt_results + 1;
            if (out_v != lane_out_valid[0]) err_tag_mismatch <= 1'b1;
        end
    end
endmodule
