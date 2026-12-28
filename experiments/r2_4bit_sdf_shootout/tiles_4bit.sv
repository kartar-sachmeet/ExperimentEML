// Pre-Registered Glitch-Honest 4-Bit Silicon Shootout (Nangate45 45 nm, 200 MHz, 4x4 = 16-PE, B=4 Weight-Sharing)
//
// Suite A (Raw 16-PE tiles, 32-bit accumulators, matched to Shot 2 v2):
//   1. t16_r2_dual_m4      : Dual Log8/Log4-Opt (w4_mode live port, run in w4_mode=1), 0 $mul
//   2. t16_r2_log4_opt     : Dedicated 4b Log4-Opt x 8b Log8, 0 $mul
//   3. t16_r2_log4_step4   : Dedicated 4b Log4-step4 x 8b Log8, 0 $mul
//   4. t16_w4int4_booth    : 4b INT4 x 8b INT8 (synthesized WITH -booth, Shot 2 v2 anchor)
//   5. t16_w4int4_nobooth  : 4b INT4 x 8b INT8 (synthesized WITHOUT -booth, fair 4x8 mul)
//   6. t16_w4fp4_a8fp8     : OCP 4b FP4-E2M1 x 8b FP8-E4M3 (WITHOUT -booth, 4b x 2b unsigned mul + Q14 shift)
//
// Suite B (With real g=32 16-bit fixed-point Group-Scaling Hardware physically routed in every tile — PRIMARY GATE):
//   7. t16_r2_dual_m4_g32
//   8. t16_r2_log4_opt_g32
//   9. t16_r2_log4_step4_g32
//  10. t16_w4int4_nobooth_g32
//  11. t16_w4fp4_a8fp8_g32
//   All 5 instantiate the EXACT same 4-row shared g32_row_rescaler (1 shared 24b x 16b pipelined mul per row,
//   4-cycle context-multiplexed drain after group_done -> 16 running 32-bit cross-group outer_acc registers).
//
// Suite B-E8M0 (Secondary sensitivity — OCP MX E8M0 power-of-2 shift-scale, 0 outer multipliers):
//  12. t16_r2_dual_m4_e8m0     (0 total $mul across the entire tile!)
//  13. t16_w4int4_nobooth_e8m0 (16 inner, 0 outer $mul)
//  14. t16_w4fp4_a8fp8_e8m0    (16 inner, 0 outer $mul)

`timescale 1ps/1ps

// ============================================================================
// Core Product & Expander Building Blocks
// ============================================================================

module r2_log8_prod (
    input  wire [7:0] x, w,
    output wire signed [15:0] term
);
    wire [7:0] k = {1'b0, x[6:0]} + {1'b0, w[6:0]} - 8'd2;
    logic [14:0] coeff;
    always_comb case (k[2:0])
        3'd0: coeff = 15'd16384;
        3'd1: coeff = 15'd15024;
        3'd2: coeff = 15'd13777;
        3'd3: coeff = 15'd12634;
        3'd4: coeff = 15'd11585;
        3'd5: coeff = 15'd10624;
        3'd6: coeff = 15'd9742;
        3'd7: coeff = 15'd8933;
    endcase
    wire nz = (x[6:0] != 7'd0) && (w[6:0] != 7'd0) && (k[7:3] < 5'd16);
    wire [14:0] mag = nz ? (coeff >> k[7:3]) : 15'd0;
    assign term = (x[7] ^ w[7]) ? -$signed({1'b0, mag}) : $signed({1'b0, mag});
endmodule

module log4_opt_expand (
    input  wire [3:0] w4,
    output logic [7:0] w8
);
    logic [6:0] mag8;
    always_comb case (w4[2:0])
        3'd0: mag8 = 7'd0;
        3'd1: mag8 = 7'd1;
        3'd2: mag8 = 7'd5;
        3'd3: mag8 = 7'd8;
        3'd4: mag8 = 7'd11;
        3'd5: mag8 = 7'd15;
        3'd6: mag8 = 7'd20;
        3'd7: mag8 = 7'd27;
    endcase
    assign w8 = {w4[3], mag8};
endmodule

module log4_step4_expand (
    input  wire [3:0] w4,
    output wire [7:0] w8
);
    wire [2:0] m1 = w4[2:0] - 3'd1;
    wire [6:0] mag8 = (w4[2:0] == 3'd0) ? 7'd0 : ({2'b00, m1, 2'b00} + 7'd1);
    assign w8 = {w4[3], mag8};
endmodule

// OCP W4-FP4-E2M1 x A8-FP8-E4M3 product:
//   x  = {s(1), e(4, bias=7), m(3)} -> |x| = {hx, x[2:0]} * 2^(ex - 10), ex in 1..15
//   w4 = {s(1), e(2, bias=1), m(1)} -> |w| = {hw, w4[0]}  * 2^(ew - 2),  ew in 1..3
//   p  = {hx, x[2:0]} * {hw, w4[0]} (4b x 2b unsigned mul -> 6b, max finite 14*3=42, all-codes 15*3=45)
//   k  = 18 - (ex + ew) in 0..16
//   mag = {p, 9'd0} >> k (15b unsigned, Q14-aligned: max finite 42<<9 = 21,504; max all-codes 23,040 < 32,768)
module pe_w4fp4_a8fp8_prod (
    input  wire [7:0] x,
    input  wire [3:0] w4,
    output wire signed [15:0] term
);
    wire hx = |x[6:3];
    wire hw = |w4[2:1];
    wire [3:0] ex = x[6:3] | {3'b000, ~hx};
    wire [1:0] ew = w4[2:1] | {1'b0, ~hw};
    wire [5:0] p  = {hx, x[2:0]} * {hw, w4[0]};
    wire [4:0] k  = 5'd18 - {1'b0, ex} - {3'b000, ew};
    wire [14:0] mag = (k < 5'd15) ? ({p, 9'd0} >> k) : 15'd0;
    wire sgn = x[7] ^ w4[3];
    assign term = sgn ? -$signed({1'b0, mag}) : $signed({1'b0, mag});
endmodule

// ============================================================================
// Parameterized Inner-Loop PEs (AW=32 for Suite A, AW=24 for Suite B g=32)
// ============================================================================

module r2_pe_log8_aw #(parameter int AW = 32) (
    input  wire clk, rst, clear, acc_en,
    input  wire [7:0] x, w,
    output logic signed [AW-1:0] sum
);
    wire signed [15:0] term16;
    r2_log8_prod u_prod (.x(x), .w(w), .term(term16));
    wire signed [AW-1:0] term = {{(AW-16){term16[15]}}, term16};
    always_ff @(posedge clk) begin
        if (rst) sum <= '0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= '0;
    end
endmodule

module pe_w4int4_aw #(parameter int AW = 32) (
    input  wire clk, rst, clear, acc_en,
    input  wire signed [7:0] x,
    input  wire signed [3:0] w4,
    output logic signed [AW-1:0] sum
);
    wire signed [11:0] p = x * w4;
    wire signed [AW-1:0] term = {{(AW-12){p[11]}}, p};
    always_ff @(posedge clk) begin
        if (rst) sum <= '0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= '0;
    end
endmodule

module pe_w4fp4_a8fp8_aw #(parameter int AW = 32) (
    input  wire clk, rst, clear, acc_en,
    input  wire [7:0] x,
    input  wire [3:0] w4,
    output logic signed [AW-1:0] sum
);
    wire signed [15:0] term16;
    pe_w4fp4_a8fp8_prod u_prod (.x(x), .w4(w4), .term(term16));
    wire signed [AW-1:0] term = {{(AW-16){term16[15]}}, term16};
    always_ff @(posedge clk) begin
        if (rst) sum <= '0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= '0;
    end
endmodule

// ============================================================================
// Suite B Shared g=32 Row Rescale-Accumulate Blocks
// ============================================================================

// Shared 1-per-row fixed-point rescale-accumulator (4-cycle multiplexed across 4 contexts,
// 2-stage pipelined 24b signed x 16b unsigned -> Q12 shift -> 32b outer_acc[0:3]).
// Identically instantiated across ALL 5 Suite B tiles.
module g32_row_rescaler (
    input  wire               clk, rst, capture,
    input  wire        [15:0] scale_in,
    input  wire signed [23:0] g_sum0, g_sum1, g_sum2, g_sum3,
    output logic signed [31:0] outer0, outer1, outer2, outer3
);
    logic signed [23:0] saved [0:3];
    logic        [15:0] sc_hold;
    logic               drain_active;
    logic        [1:0]  drain_ctx;

    // Stage 1 -> Stage 2 pipeline register (keeps Fmax >> 200 MHz cleanly)
    logic               pipe_valid;
    logic        [1:0]  pipe_ctx;
    logic signed [28:0] pipe_term;

    wire signed [23:0] saved_mux = saved[drain_ctx];
    wire signed [16:0] sc_pos    = {1'b0, sc_hold};
    wire signed [40:0] prod      = saved_mux * sc_pos;

    always_ff @(posedge clk) begin
        if (rst) begin
            saved[0] <= 24'sd0; saved[1] <= 24'sd0;
            saved[2] <= 24'sd0; saved[3] <= 24'sd0;
            sc_hold <= 16'd0;
            drain_active <= 1'b0;
            drain_ctx <= 2'd0;
            pipe_valid <= 1'b0;
            pipe_ctx <= 2'd0;
            pipe_term <= 29'sd0;
            outer0 <= 32'sd0; outer1 <= 32'sd0;
            outer2 <= 32'sd0; outer3 <= 32'sd0;
        end else begin
            // Stage 0: Capture finished g=32 sums and trigger 4-cycle context drain
            if (capture) begin
                saved[0] <= g_sum0;
                saved[1] <= g_sum1;
                saved[2] <= g_sum2;
                saved[3] <= g_sum3;
                sc_hold <= scale_in;
                drain_active <= 1'b1;
                drain_ctx <= 2'd0;
            end else if (drain_active) begin
                if (drain_ctx == 2'd3) begin
                    drain_active <= 1'b0;
                end else begin
                    drain_ctx <= drain_ctx + 2'd1;
                end
            end

            // Stage 1: Register scaled product (prod >>> 12)
            pipe_valid <= drain_active;
            pipe_ctx <= drain_ctx;
            if (drain_active) begin
                pipe_term <= prod[40:12];
            end

            // Stage 2: Accumulate into running 32-bit outer accumulator
            if (pipe_valid) begin
                case (pipe_ctx)
                    2'd0: outer0 <= outer0 + {{3{pipe_term[28]}}, pipe_term};
                    2'd1: outer1 <= outer1 + {{3{pipe_term[28]}}, pipe_term};
                    2'd2: outer2 <= outer2 + {{3{pipe_term[28]}}, pipe_term};
                    2'd3: outer3 <= outer3 + {{3{pipe_term[28]}}, pipe_term};
                endcase
            end
        end
    end
endmodule

// Secondary sensitivity: OCP MX E8M0 power-of-2 shift-scale rescaler (0 multipliers!)
module g32_row_rescaler_e8m0 (
    input  wire               clk, rst, capture,
    input  wire        [7:0]  e8m0_in,
    input  wire signed [23:0] g_sum0, g_sum1, g_sum2, g_sum3,
    output logic signed [31:0] outer0, outer1, outer2, outer3
);
    logic signed [23:0] saved [0:3];
    logic        [7:0]  e8m0_hold;
    logic               drain_active;
    logic        [1:0]  drain_ctx;

    logic               pipe_valid;
    logic        [1:0]  pipe_ctx;
    logic signed [23:0] pipe_term;

    wire signed [23:0] saved_mux = saved[drain_ctx];
    wire signed [23:0] shifted   = (e8m0_hold[7:4] != 4'd0) ? 24'sd0 : (saved_mux >>> e8m0_hold[3:0]);

    always_ff @(posedge clk) begin
        if (rst) begin
            saved[0] <= 24'sd0; saved[1] <= 24'sd0;
            saved[2] <= 24'sd0; saved[3] <= 24'sd0;
            e8m0_hold <= 8'd0;
            drain_active <= 1'b0;
            drain_ctx <= 2'd0;
            pipe_valid <= 1'b0;
            pipe_ctx <= 2'd0;
            pipe_term <= 24'sd0;
            outer0 <= 32'sd0; outer1 <= 32'sd0;
            outer2 <= 32'sd0; outer3 <= 32'sd0;
        end else begin
            if (capture) begin
                saved[0] <= g_sum0;
                saved[1] <= g_sum1;
                saved[2] <= g_sum2;
                saved[3] <= g_sum3;
                e8m0_hold <= e8m0_in;
                drain_active <= 1'b1;
                drain_ctx <= 2'd0;
            end else if (drain_active) begin
                if (drain_ctx == 2'd3) begin
                    drain_active <= 1'b0;
                end else begin
                    drain_ctx <= drain_ctx + 2'd1;
                end
            end

            pipe_valid <= drain_active;
            pipe_ctx <= drain_ctx;
            if (drain_active) begin
                pipe_term <= shifted;
            end

            if (pipe_valid) begin
                case (pipe_ctx)
                    2'd0: outer0 <= outer0 + {{8{pipe_term[23]}}, pipe_term};
                    2'd1: outer1 <= outer1 + {{8{pipe_term[23]}}, pipe_term};
                    2'd2: outer2 <= outer2 + {{8{pipe_term[23]}}, pipe_term};
                    2'd3: outer3 <= outer3 + {{8{pipe_term[23]}}, pipe_term};
                endcase
            end
        end
    end
endmodule

// ============================================================================
// Suite A: Raw 16-PE Tiles (32-bit accumulators, matched to Shot 2 v2)
// ============================================================================

module t16_r2_dual_m4 (
    input  wire         clk, rst, clear, acc_en, w4_mode,
    input  wire  [31:0] x_vec,
    input  wire  [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, m4_s;
    logic [31:0] x_s, w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; m4_s<=0; x_s<=0; w_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; m4_s<=w4_mode; x_s<=x_vec; w_s<=w_vec; end
    end
    wire signed [31:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            wire [7:0] w_exp;
            log4_opt_expand u_exp (.w4(w_s[r*8 +: 4]), .w8(w_exp));
            wire [7:0] w_eff = m4_s ? w_exp : w_s[r*8 +: 8];
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_aw #(32) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_eff), .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module t16_r2_log4_opt (
    input  wire         clk, rst, clear, acc_en,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [31:0] x_s;
    logic [15:0] w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; x_s<=0; w_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; x_s<=x_vec; w_s<=w_vec; end
    end
    wire signed [31:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            wire [7:0] w_exp;
            log4_opt_expand u_exp (.w4(w_s[r*4 +: 4]), .w8(w_exp));
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_aw #(32) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_exp), .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module t16_r2_log4_step4 (
    input  wire         clk, rst, clear, acc_en,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [31:0] x_s;
    logic [15:0] w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; x_s<=0; w_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; x_s<=x_vec; w_s<=w_vec; end
    end
    wire signed [31:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            wire [7:0] w_exp;
            log4_step4_expand u_exp (.w4(w_s[r*4 +: 4]), .w8(w_exp));
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_aw #(32) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_exp), .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module t16_w4int4_raw_impl (
    input  wire         clk, rst, clear, acc_en,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [31:0] x_s;
    logic [15:0] w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; x_s<=0; w_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; x_s<=x_vec; w_s<=w_vec; end
    end
    wire signed [31:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_w4int4_aw #(32) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(signed'(x_s[c*8 +: 8])), .w4(signed'(w_s[r*4 +: 4])), .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module t16_w4int4_booth   (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec, input wire [15:0] w_vec, output wire [127:0] y_fold); t16_w4int4_raw_impl u(.*); endmodule
module t16_w4int4_nobooth (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec, input wire [15:0] w_vec, output wire [127:0] y_fold); t16_w4int4_raw_impl u(.*); endmodule

module t16_w4fp4_a8fp8 (
    input  wire         clk, rst, clear, acc_en,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [31:0] x_s;
    logic [15:0] w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; x_s<=0; w_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; x_s<=x_vec; w_s<=w_vec; end
    end
    wire signed [31:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_w4fp4_a8fp8_aw #(32) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w4(w_s[r*4 +: 4]), .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

// ============================================================================
// Suite B: Physically Routed g=32 Fixed-Point Group-Scaling Tiles (PRIMARY GATE)
// ============================================================================

module t16_r2_dual_m4_g32 (
    input  wire         clk, rst, clear, acc_en, group_done, w4_mode,
    input  wire  [31:0] x_vec,
    input  wire  [31:0] w_vec,
    input  wire  [63:0] scale_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, m4_s, gd_s, gd_d1;
    logic [31:0] x_s, w_s;
    logic [63:0] sc_s, sc_lat;
    always_ff @(posedge clk) begin
        if (rst) begin
            cl_s<=0; en_s<=0; m4_s<=0; gd_s<=0; gd_d1<=0;
            x_s<=0; w_s<=0; sc_s<=0; sc_lat<=0;
        end else begin
            cl_s<=clear; en_s<=acc_en; m4_s<=w4_mode; gd_s<=group_done; gd_d1<=gd_s;
            x_s<=x_vec; w_s<=w_vec;
            if (group_done) sc_s <= scale_vec;
            if (gd_s) sc_lat <= sc_s;
        end
    end
    wire signed [23:0] g_sums [0:3][0:3];
    wire signed [31:0] outers [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            wire [7:0] w_exp;
            log4_opt_expand u_exp (.w4(w_s[r*8 +: 4]), .w8(w_exp));
            wire [7:0] w_eff = m4_s ? w_exp : w_s[r*8 +: 8];
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_aw #(24) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_eff), .sum(g_sums[c][r])
                );
            end
            g32_row_rescaler u_sc (
                .clk(clk), .rst(rst), .capture(gd_d1),
                .scale_in(sc_lat[r*16 +: 16]),
                .g_sum0(g_sums[0][r]), .g_sum1(g_sums[1][r]),
                .g_sum2(g_sums[2][r]), .g_sum3(g_sums[3][r]),
                .outer0(outers[0][r]), .outer1(outers[1][r]),
                .outer2(outers[2][r]), .outer3(outers[3][r])
            );
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = outers[c][0] ^ outers[c][1] ^ outers[c][2] ^ outers[c][3];
        end
    endgenerate
endmodule

module t16_r2_log4_opt_g32 (
    input  wire         clk, rst, clear, acc_en, group_done,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    input  wire  [63:0] scale_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, gd_s, gd_d1;
    logic [31:0] x_s;
    logic [15:0] w_s;
    logic [63:0] sc_s, sc_lat;
    always_ff @(posedge clk) begin
        if (rst) begin
            cl_s<=0; en_s<=0; gd_s<=0; gd_d1<=0;
            x_s<=0; w_s<=0; sc_s<=0; sc_lat<=0;
        end else begin
            cl_s<=clear; en_s<=acc_en; gd_s<=group_done; gd_d1<=gd_s;
            x_s<=x_vec; w_s<=w_vec;
            if (group_done) sc_s <= scale_vec;
            if (gd_s) sc_lat <= sc_s;
        end
    end
    wire signed [23:0] g_sums [0:3][0:3];
    wire signed [31:0] outers [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            wire [7:0] w_exp;
            log4_opt_expand u_exp (.w4(w_s[r*4 +: 4]), .w8(w_exp));
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_aw #(24) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_exp), .sum(g_sums[c][r])
                );
            end
            g32_row_rescaler u_sc (
                .clk(clk), .rst(rst), .capture(gd_d1),
                .scale_in(sc_lat[r*16 +: 16]),
                .g_sum0(g_sums[0][r]), .g_sum1(g_sums[1][r]),
                .g_sum2(g_sums[2][r]), .g_sum3(g_sums[3][r]),
                .outer0(outers[0][r]), .outer1(outers[1][r]),
                .outer2(outers[2][r]), .outer3(outers[3][r])
            );
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = outers[c][0] ^ outers[c][1] ^ outers[c][2] ^ outers[c][3];
        end
    endgenerate
endmodule

module t16_r2_log4_step4_g32 (
    input  wire         clk, rst, clear, acc_en, group_done,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    input  wire  [63:0] scale_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, gd_s, gd_d1;
    logic [31:0] x_s;
    logic [15:0] w_s;
    logic [63:0] sc_s, sc_lat;
    always_ff @(posedge clk) begin
        if (rst) begin
            cl_s<=0; en_s<=0; gd_s<=0; gd_d1<=0;
            x_s<=0; w_s<=0; sc_s<=0; sc_lat<=0;
        end else begin
            cl_s<=clear; en_s<=acc_en; gd_s<=group_done; gd_d1<=gd_s;
            x_s<=x_vec; w_s<=w_vec;
            if (group_done) sc_s <= scale_vec;
            if (gd_s) sc_lat <= sc_s;
        end
    end
    wire signed [23:0] g_sums [0:3][0:3];
    wire signed [31:0] outers [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            wire [7:0] w_exp;
            log4_step4_expand u_exp (.w4(w_s[r*4 +: 4]), .w8(w_exp));
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_aw #(24) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_exp), .sum(g_sums[c][r])
                );
            end
            g32_row_rescaler u_sc (
                .clk(clk), .rst(rst), .capture(gd_d1),
                .scale_in(sc_lat[r*16 +: 16]),
                .g_sum0(g_sums[0][r]), .g_sum1(g_sums[1][r]),
                .g_sum2(g_sums[2][r]), .g_sum3(g_sums[3][r]),
                .outer0(outers[0][r]), .outer1(outers[1][r]),
                .outer2(outers[2][r]), .outer3(outers[3][r])
            );
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = outers[c][0] ^ outers[c][1] ^ outers[c][2] ^ outers[c][3];
        end
    endgenerate
endmodule

module t16_w4int4_nobooth_g32 (
    input  wire         clk, rst, clear, acc_en, group_done,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    input  wire  [63:0] scale_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, gd_s, gd_d1;
    logic [31:0] x_s;
    logic [15:0] w_s;
    logic [63:0] sc_s, sc_lat;
    always_ff @(posedge clk) begin
        if (rst) begin
            cl_s<=0; en_s<=0; gd_s<=0; gd_d1<=0;
            x_s<=0; w_s<=0; sc_s<=0; sc_lat<=0;
        end else begin
            cl_s<=clear; en_s<=acc_en; gd_s<=group_done; gd_d1<=gd_s;
            x_s<=x_vec; w_s<=w_vec;
            if (group_done) sc_s <= scale_vec;
            if (gd_s) sc_lat <= sc_s;
        end
    end
    wire signed [23:0] g_sums [0:3][0:3];
    wire signed [31:0] outers [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_w4int4_aw #(24) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(signed'(x_s[c*8 +: 8])), .w4(signed'(w_s[r*4 +: 4])), .sum(g_sums[c][r])
                );
            end
            g32_row_rescaler u_sc (
                .clk(clk), .rst(rst), .capture(gd_d1),
                .scale_in(sc_lat[r*16 +: 16]),
                .g_sum0(g_sums[0][r]), .g_sum1(g_sums[1][r]),
                .g_sum2(g_sums[2][r]), .g_sum3(g_sums[3][r]),
                .outer0(outers[0][r]), .outer1(outers[1][r]),
                .outer2(outers[2][r]), .outer3(outers[3][r])
            );
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = outers[c][0] ^ outers[c][1] ^ outers[c][2] ^ outers[c][3];
        end
    endgenerate
endmodule

module t16_w4fp4_a8fp8_g32 (
    input  wire         clk, rst, clear, acc_en, group_done,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    input  wire  [63:0] scale_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, gd_s, gd_d1;
    logic [31:0] x_s;
    logic [15:0] w_s;
    logic [63:0] sc_s, sc_lat;
    always_ff @(posedge clk) begin
        if (rst) begin
            cl_s<=0; en_s<=0; gd_s<=0; gd_d1<=0;
            x_s<=0; w_s<=0; sc_s<=0; sc_lat<=0;
        end else begin
            cl_s<=clear; en_s<=acc_en; gd_s<=group_done; gd_d1<=gd_s;
            x_s<=x_vec; w_s<=w_vec;
            if (group_done) sc_s <= scale_vec;
            if (gd_s) sc_lat <= sc_s;
        end
    end
    wire signed [23:0] g_sums [0:3][0:3];
    wire signed [31:0] outers [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_w4fp4_a8fp8_aw #(24) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w4(w_s[r*4 +: 4]), .sum(g_sums[c][r])
                );
            end
            g32_row_rescaler u_sc (
                .clk(clk), .rst(rst), .capture(gd_d1),
                .scale_in(sc_lat[r*16 +: 16]),
                .g_sum0(g_sums[0][r]), .g_sum1(g_sums[1][r]),
                .g_sum2(g_sums[2][r]), .g_sum3(g_sums[3][r]),
                .outer0(outers[0][r]), .outer1(outers[1][r]),
                .outer2(outers[2][r]), .outer3(outers[3][r])
            );
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = outers[c][0] ^ outers[c][1] ^ outers[c][2] ^ outers[c][3];
        end
    endgenerate
endmodule

// ============================================================================
// Suite B-E8M0: Secondary Sensitivity (OCP MX E8M0 Shift Scaling, 0 Outer Mul)
// ============================================================================

module t16_r2_dual_m4_e8m0 (
    input  wire         clk, rst, clear, acc_en, group_done, w4_mode,
    input  wire  [31:0] x_vec,
    input  wire  [31:0] w_vec,
    input  wire  [31:0] scale_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, m4_s, gd_s, gd_d1;
    logic [31:0] x_s, w_s, sc_s, sc_lat;
    always_ff @(posedge clk) begin
        if (rst) begin
            cl_s<=0; en_s<=0; m4_s<=0; gd_s<=0; gd_d1<=0;
            x_s<=0; w_s<=0; sc_s<=0; sc_lat<=0;
        end else begin
            cl_s<=clear; en_s<=acc_en; m4_s<=w4_mode; gd_s<=group_done; gd_d1<=gd_s;
            x_s<=x_vec; w_s<=w_vec;
            if (group_done) sc_s <= scale_vec;
            if (gd_s) sc_lat <= sc_s;
        end
    end
    wire signed [23:0] g_sums [0:3][0:3];
    wire signed [31:0] outers [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            wire [7:0] w_exp;
            log4_opt_expand u_exp (.w4(w_s[r*8 +: 4]), .w8(w_exp));
            wire [7:0] w_eff = m4_s ? w_exp : w_s[r*8 +: 8];
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_aw #(24) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_eff), .sum(g_sums[c][r])
                );
            end
            g32_row_rescaler_e8m0 u_sc (
                .clk(clk), .rst(rst), .capture(gd_d1),
                .e8m0_in(sc_lat[r*8 +: 8]),
                .g_sum0(g_sums[0][r]), .g_sum1(g_sums[1][r]),
                .g_sum2(g_sums[2][r]), .g_sum3(g_sums[3][r]),
                .outer0(outers[0][r]), .outer1(outers[1][r]),
                .outer2(outers[2][r]), .outer3(outers[3][r])
            );
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = outers[c][0] ^ outers[c][1] ^ outers[c][2] ^ outers[c][3];
        end
    endgenerate
endmodule

module t16_w4int4_nobooth_e8m0 (
    input  wire         clk, rst, clear, acc_en, group_done,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    input  wire  [31:0] scale_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, gd_s, gd_d1;
    logic [31:0] x_s, sc_s, sc_lat;
    logic [15:0] w_s;
    always_ff @(posedge clk) begin
        if (rst) begin
            cl_s<=0; en_s<=0; gd_s<=0; gd_d1<=0;
            x_s<=0; w_s<=0; sc_s<=0; sc_lat<=0;
        end else begin
            cl_s<=clear; en_s<=acc_en; gd_s<=group_done; gd_d1<=gd_s;
            x_s<=x_vec; w_s<=w_vec;
            if (group_done) sc_s <= scale_vec;
            if (gd_s) sc_lat <= sc_s;
        end
    end
    wire signed [23:0] g_sums [0:3][0:3];
    wire signed [31:0] outers [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_w4int4_aw #(24) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(signed'(x_s[c*8 +: 8])), .w4(signed'(w_s[r*4 +: 4])), .sum(g_sums[c][r])
                );
            end
            g32_row_rescaler_e8m0 u_sc (
                .clk(clk), .rst(rst), .capture(gd_d1),
                .e8m0_in(sc_lat[r*8 +: 8]),
                .g_sum0(g_sums[0][r]), .g_sum1(g_sums[1][r]),
                .g_sum2(g_sums[2][r]), .g_sum3(g_sums[3][r]),
                .outer0(outers[0][r]), .outer1(outers[1][r]),
                .outer2(outers[2][r]), .outer3(outers[3][r])
            );
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = outers[c][0] ^ outers[c][1] ^ outers[c][2] ^ outers[c][3];
        end
    endgenerate
endmodule

module t16_w4fp4_a8fp8_e8m0 (
    input  wire         clk, rst, clear, acc_en, group_done,
    input  wire  [31:0] x_vec,
    input  wire  [15:0] w_vec,
    input  wire  [31:0] scale_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, gd_s, gd_d1;
    logic [31:0] x_s, sc_s, sc_lat;
    logic [15:0] w_s;
    always_ff @(posedge clk) begin
        if (rst) begin
            cl_s<=0; en_s<=0; gd_s<=0; gd_d1<=0;
            x_s<=0; w_s<=0; sc_s<=0; sc_lat<=0;
        end else begin
            cl_s<=clear; en_s<=acc_en; gd_s<=group_done; gd_d1<=gd_s;
            x_s<=x_vec; w_s<=w_vec;
            if (group_done) sc_s <= scale_vec;
            if (gd_s) sc_lat <= sc_s;
        end
    end
    wire signed [23:0] g_sums [0:3][0:3];
    wire signed [31:0] outers [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_w4fp4_a8fp8_aw #(24) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w4(w_s[r*4 +: 4]), .sum(g_sums[c][r])
                );
            end
            g32_row_rescaler_e8m0 u_sc (
                .clk(clk), .rst(rst), .capture(gd_d1),
                .e8m0_in(sc_lat[r*8 +: 8]),
                .g_sum0(g_sums[0][r]), .g_sum1(g_sums[1][r]),
                .g_sum2(g_sums[2][r]), .g_sum3(g_sums[3][r]),
                .outer0(outers[0][r]), .outer1(outers[1][r]),
                .outer2(outers[2][r]), .outer3(outers[3][r])
            );
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = outers[c][0] ^ outers[c][1] ^ outers[c][2] ^ outers[c][3];
        end
    endgenerate
endmodule
