// Items 13 & 14: Matched Narrowed-Accumulator Tiles (Log8, INT8-Booth, FP8-E4M3),
// Capture-Register Narrowing Check, and Small Adder Trees (K=2, K=4) Keeping 4-Context Weight Sharing.
// All tiles execute 16 MACs/clock at 200 MHz (Nangate45 45 nm) on one shared heavy-tail LLM stimulus.

`timescale 1ps/1ps

// ============================================================================
// Core Product + Accumulator PEs (Parameterized Accumulator Width AW)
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

module r2_pe_log8_w #(parameter int AW = 32) (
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

module pe_int8_booth_w #(parameter int AW = 32) (
    input  wire clk, rst, clear, acc_en,
    input  wire signed [7:0] x, w,
    output logic signed [AW-1:0] sum
);
    wire signed [15:0] p = x * w;
    wire signed [AW-1:0] term = {{(AW-16){p[15]}}, p};
    always_ff @(posedge clk) begin
        if (rst) sum <= '0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= '0;
    end
endmodule

// Exact r2_4way_tiles.sv FP8-E4M3 product (mag = sh[21:6], max finite = 50,176 -> 17b signed term).
// When Q14_ALIGN=1, mag = sh[21:8] (max finite = 12,544 -> 15b signed term, fits 29b at D=16,383).
module pe_fp8_e4m3_w #(parameter int AW = 32, parameter bit Q14_ALIGN = 1'b0) (
    input  wire clk, rst, clear, acc_en,
    input  wire [7:0] x, w,
    output logic signed [AW-1:0] sum
);
    wire hx = |x[6:3], hw = |w[6:3];
    wire [3:0] ex = x[6:3] | {3'b000, ~hx};
    wire [3:0] ew = w[6:3] | {3'b000, ~hw};
    wire [7:0] p  = {hx, x[2:0]} * {hw, w[2:0]};
    wire [4:0] k  = 5'd30 - {1'b0, ex} - {1'b0, ew};
    wire [21:0] sh = {p, 14'd0} >> k;
    wire [15:0] mag = Q14_ALIGN ? {2'b00, sh[21:8]} : sh[21:6];
    wire sgn = x[7] ^ w[7];
    wire signed [16:0] term17 = sgn ? -$signed({1'b0, mag}) : $signed({1'b0, mag});
    wire signed [AW-1:0] term = {{(AW-17){term17[16]}}, term17};
    always_ff @(posedge clk) begin
        if (rst) sum <= '0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= '0;
    end
endmodule

// ============================================================================
// Part A: 4x4 (16-PE, B=4 Weight-Sharing) Tiles for Item 13
// ============================================================================

module tile16_r2_log8_param #(parameter int AW = 32) (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [31:0] x_s, w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s <= 0; en_s <= 0; x_s <= 0; w_s <= 0; end
        else begin cl_s <= clear; en_s <= acc_en; x_s <= x_vec; w_s <= w_vec; end
    end
    wire signed [AW-1:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_w #(AW) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_s[r*8 +: 8]), .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            wire [31:0] s0 = {{(32-AW){sums[c][0][AW-1]}}, sums[c][0]};
            wire [31:0] s1 = {{(32-AW){sums[c][1][AW-1]}}, sums[c][1]};
            wire [31:0] s2 = {{(32-AW){sums[c][2][AW-1]}}, sums[c][2]};
            wire [31:0] s3 = {{(32-AW){sums[c][3][AW-1]}}, sums[c][3]};
            assign y_fold[c*32 +: 32] = s0 ^ s1 ^ s2 ^ s3;
        end
    endgenerate
endmodule

module tile16_int8_booth_param #(parameter int AW = 32) (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [31:0] x_s, w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s <= 0; en_s <= 0; x_s <= 0; w_s <= 0; end
        else begin cl_s <= clear; en_s <= acc_en; x_s <= x_vec; w_s <= w_vec; end
    end
    wire signed [AW-1:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_int8_booth_w #(AW) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(signed'(x_s[c*8 +: 8])), .w(signed'(w_s[r*8 +: 8])), .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            wire [31:0] s0 = {{(32-AW){sums[c][0][AW-1]}}, sums[c][0]};
            wire [31:0] s1 = {{(32-AW){sums[c][1][AW-1]}}, sums[c][1]};
            wire [31:0] s2 = {{(32-AW){sums[c][2][AW-1]}}, sums[c][2]};
            wire [31:0] s3 = {{(32-AW){sums[c][3][AW-1]}}, sums[c][3]};
            assign y_fold[c*32 +: 32] = s0 ^ s1 ^ s2 ^ s3;
        end
    endgenerate
endmodule

module tile16_fp8_e4m3_param #(parameter int AW = 32, parameter bit Q14_ALIGN = 1'b0) (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [31:0] x_s, w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s <= 0; en_s <= 0; x_s <= 0; w_s <= 0; end
        else begin cl_s <= clear; en_s <= acc_en; x_s <= x_vec; w_s <= w_vec; end
    end
    wire signed [AW-1:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_fp8_e4m3_w #(AW, Q14_ALIGN) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_s[r*8 +: 8]), .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            wire [31:0] s0 = {{(32-AW){sums[c][0][AW-1]}}, sums[c][0]};
            wire [31:0] s1 = {{(32-AW){sums[c][1][AW-1]}}, sums[c][1]};
            wire [31:0] s2 = {{(32-AW){sums[c][2][AW-1]}}, sums[c][2]};
            wire [31:0] s3 = {{(32-AW){sums[c][3][AW-1]}}, sums[c][3]};
            assign y_fold[c*32 +: 32] = s0 ^ s1 ^ s2 ^ s3;
        end
    endgenerate
endmodule

// ============================================================================
// Part A2: Capture-Register Narrowing Check (matches r2_row saved[0:3] in tile.sv)
// Captures each PE's accumulator on clear (every 32 cycles) into a per-PE AW-bit
// capture register, and folds the captured values (exact hardware/r2_tile/tile.sv model).
// ============================================================================

module tile16_r2_log8_cap_param #(parameter int AW = 32) (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [31:0] x_s, w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s <= 0; en_s <= 0; x_s <= 0; w_s <= 0; end
        else begin cl_s <= clear; en_s <= acc_en; x_s <= x_vec; w_s <= w_vec; end
    end
    wire signed [AW-1:0] sums [0:3][0:3];
    logic signed [AW-1:0] saved [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_w #(AW) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(x_s[c*8 +: 8]), .w(w_s[r*8 +: 8]), .sum(sums[c][r])
                );
                // Capture finished group sum on the next group's clear beat (or when acc_en drops)
                always_ff @(posedge clk) begin
                    if (rst) saved[c][r] <= '0;
                    else if (cl_s || !en_s) saved[c][r] <= sums[c][r];
                end
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            wire [31:0] s0 = {{(32-AW){saved[c][0][AW-1]}}, saved[c][0]};
            wire [31:0] s1 = {{(32-AW){saved[c][1][AW-1]}}, saved[c][1]};
            wire [31:0] s2 = {{(32-AW){saved[c][2][AW-1]}}, saved[c][2]};
            wire [31:0] s3 = {{(32-AW){saved[c][3][AW-1]}}, saved[c][3]};
            assign y_fold[c*32 +: 32] = s0 ^ s1 ^ s2 ^ s3;
        end
    endgenerate
endmodule

module tile16_int8_booth_cap_param #(parameter int AW = 32) (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [31:0] x_s, w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s <= 0; en_s <= 0; x_s <= 0; w_s <= 0; end
        else begin cl_s <= clear; en_s <= acc_en; x_s <= x_vec; w_s <= w_vec; end
    end
    wire signed [AW-1:0] sums [0:3][0:3];
    logic signed [AW-1:0] saved [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_int8_booth_w #(AW) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x(signed'(x_s[c*8 +: 8])), .w(signed'(w_s[r*8 +: 8])), .sum(sums[c][r])
                );
                always_ff @(posedge clk) begin
                    if (rst) saved[c][r] <= '0;
                    else if (cl_s || !en_s) saved[c][r] <= sums[c][r];
                end
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            wire [31:0] s0 = {{(32-AW){saved[c][0][AW-1]}}, saved[c][0]};
            wire [31:0] s1 = {{(32-AW){saved[c][1][AW-1]}}, saved[c][1]};
            wire [31:0] s2 = {{(32-AW){saved[c][2][AW-1]}}, saved[c][2]};
            wire [31:0] s3 = {{(32-AW){saved[c][3][AW-1]}}, saved[c][3]};
            assign y_fold[c*32 +: 32] = s0 ^ s1 ^ s2 ^ s3;
        end
    endgenerate
endmodule

// ============================================================================
// Part B: Small Adder Trees Keeping 4-Context Weight Sharing (Item 14)
// Equal 16 MACs/clock, C=4 contexts, K products/output/clock, R = 4/K rows:
//   K=2: R=2 rows x C=4 ctx x K=2 lanes ->  8 accumulators, w_vec=32b (4B), x_vec=64b (8B)
//   K=4: R=1 row  x C=4 ctx x K=4 lanes ->  4 accumulators, w_vec=32b (4B), x_vec=128b (16B)
// ============================================================================

module r2_tree2_pe #(parameter int AW = 32) (
    input  wire clk, rst, clear, acc_en,
    input  wire [7:0] x0, x1, w0, w1,
    output logic signed [AW-1:0] sum
);
    wire signed [15:0] t0, t1;
    r2_log8_prod u_p0 (.x(x0), .w(w0), .term(t0));
    r2_log8_prod u_p1 (.x(x1), .w(w1), .term(t1));
    // Max |t0 + t1| = 2 * 16,384 = 32,768 -> fits in signed 17 bits ([-65536, 65535])
    wire signed [16:0] pair_sum = {t0[15], t0} + {t1[15], t1};
    wire signed [AW-1:0] term = {{(AW-17){pair_sum[16]}}, pair_sum};
    always_ff @(posedge clk) begin
        if (rst) sum <= '0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= '0;
    end
endmodule

module r2_tree4_pe #(parameter int AW = 32) (
    input  wire clk, rst, clear, acc_en,
    input  wire [7:0] x0, x1, x2, x3, w0, w1, w2, w3,
    output logic signed [AW-1:0] sum
);
    wire signed [15:0] t0, t1, t2, t3;
    r2_log8_prod u_p0 (.x(x0), .w(w0), .term(t0));
    r2_log8_prod u_p1 (.x(x1), .w(w1), .term(t1));
    r2_log8_prod u_p2 (.x(x2), .w(w2), .term(t2));
    r2_log8_prod u_p3 (.x(x3), .w(w3), .term(t3));
    // Balanced 4-input adder tree: max |sum| = 4 * 16,384 = 65,536 -> fits in signed 18 bits
    wire signed [16:0] s01 = {t0[15], t0} + {t1[15], t1};
    wire signed [16:0] s23 = {t2[15], t2} + {t3[15], t3};
    wire signed [17:0] quad_sum = {s01[16], s01} + {s23[16], s23};
    wire signed [AW-1:0] term = {{(AW-18){quad_sum[17]}}, quad_sum};
    always_ff @(posedge clk) begin
        if (rst) sum <= '0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= '0;
    end
endmodule

// K=2: R=2 rows x C=4 contexts = 8 accumulators; 4 weights/clk (shared across 4 ctx), 8 activations/clk
module tile16_r2_log8_k2_param #(parameter int AW = 32) (
    input  wire        clk, rst, clear, acc_en,
    input  wire [63:0] x_vec,   // [c*2 + k] -> 4 contexts x 2 depth lanes
    input  wire [31:0] w_vec,   // [r*2 + k] -> 2 rows x 2 depth lanes
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [63:0] x_s;
    logic [31:0] w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s <= 0; en_s <= 0; x_s <= 0; w_s <= 0; end
        else begin cl_s <= clear; en_s <= acc_en; x_s <= x_vec; w_s <= w_vec; end
    end
    wire signed [AW-1:0] sums [0:3][0:1];
    genvar r, c;
    generate
        for (r = 0; r < 2; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_tree2_pe #(AW) u_pe (
                    .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                    .x0(x_s[(c*2 + 0)*8 +: 8]), .x1(x_s[(c*2 + 1)*8 +: 8]),
                    .w0(w_s[(r*2 + 0)*8 +: 8]), .w1(w_s[(r*2 + 1)*8 +: 8]),
                    .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            wire [31:0] s0 = {{(32-AW){sums[c][0][AW-1]}}, sums[c][0]};
            wire [31:0] s1 = {{(32-AW){sums[c][1][AW-1]}}, sums[c][1]};
            assign y_fold[c*32 +: 32] = s0 ^ s1;
        end
    endgenerate
endmodule

// K=4: R=1 row x C=4 contexts = 4 accumulators; 4 weights/clk (shared across 4 ctx), 16 activations/clk
module tile16_r2_log8_k4_param #(parameter int AW = 32) (
    input  wire         clk, rst, clear, acc_en,
    input  wire [127:0] x_vec,   // [c*4 + k] -> 4 contexts x 4 depth lanes
    input  wire [31:0]  w_vec,   // [k]       -> 1 row x 4 depth lanes
    output wire [127:0] y_fold
);
    logic cl_s, en_s;
    logic [127:0] x_s;
    logic [31:0]  w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s <= 0; en_s <= 0; x_s <= 0; w_s <= 0; end
        else begin cl_s <= clear; en_s <= acc_en; x_s <= x_vec; w_s <= w_vec; end
    end
    wire signed [AW-1:0] sums [0:3];
    genvar c;
    generate
        for (c = 0; c < 4; c = c + 1) begin : g_c
            r2_tree4_pe #(AW) u_pe (
                .clk(clk), .rst(rst), .clear(cl_s), .acc_en(en_s),
                .x0(x_s[(c*4 + 0)*8 +: 8]), .x1(x_s[(c*4 + 1)*8 +: 8]),
                .x2(x_s[(c*4 + 2)*8 +: 8]), .x3(x_s[(c*4 + 3)*8 +: 8]),
                .w0(w_s[0*8 +: 8]), .w1(w_s[1*8 +: 8]),
                .w2(w_s[2*8 +: 8]), .w3(w_s[3*8 +: 8]),
                .sum(sums[c])
            );
            assign y_fold[c*32 +: 32] = {{(32-AW){sums[c][AW-1]}}, sums[c]};
        end
    endgenerate
endmodule

// ============================================================================
// Concrete Top-Level Wrappers (15 Synthesis/P&R Targets)
// ============================================================================

// Item 13: Narrowed accumulators (apples-to-apples across Log8, INT8-Booth, FP8-E4M3)
module tile16_r2_log8_acc32      (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_r2_log8_param #(32) u(.*); endmodule
module tile16_r2_log8_acc29      (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_r2_log8_param #(29) u(.*); endmodule
module tile16_int8_booth_acc32   (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_int8_booth_param #(32) u(.*); endmodule
module tile16_int8_booth_acc29   (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_int8_booth_param #(29) u(.*); endmodule
module tile16_fp8_e4m3_acc32     (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_fp8_e4m3_param #(32, 1'b0) u(.*); endmodule
module tile16_fp8_e4m3_acc31     (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_fp8_e4m3_param #(31, 1'b0) u(.*); endmodule
module tile16_fp8_e4m3_q14_acc29 (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_fp8_e4m3_param #(29, 1'b1) u(.*); endmodule

// Item 13b: Capture-register narrowing check (r2_row saved[b] model)
module tile16_r2_log8_cap32      (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_r2_log8_cap_param #(32) u(.*); endmodule
module tile16_r2_log8_cap29      (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_r2_log8_cap_param #(29) u(.*); endmodule
module tile16_int8_booth_cap32   (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_int8_booth_cap_param #(32) u(.*); endmodule
module tile16_int8_booth_cap29   (input wire clk,rst,clear,acc_en, input wire [31:0] x_vec,w_vec, output wire [127:0] y_fold); tile16_int8_booth_cap_param #(29) u(.*); endmodule

// Item 14: Small adder trees keeping 4-context weight sharing
module tile16_r2_log8_k2_acc32   (input wire clk,rst,clear,acc_en, input wire [63:0]  x_vec, input wire [31:0] w_vec, output wire [127:0] y_fold); tile16_r2_log8_k2_param #(32) u(.*); endmodule
module tile16_r2_log8_k2_acc29   (input wire clk,rst,clear,acc_en, input wire [63:0]  x_vec, input wire [31:0] w_vec, output wire [127:0] y_fold); tile16_r2_log8_k2_param #(29) u(.*); endmodule
module tile16_r2_log8_k4_acc32   (input wire clk,rst,clear,acc_en, input wire [127:0] x_vec, input wire [31:0] w_vec, output wire [127:0] y_fold); tile16_r2_log8_k4_param #(32) u(.*); endmodule
module tile16_r2_log8_k4_acc29   (input wire clk,rst,clear,acc_en, input wire [127:0] x_vec, input wire [31:0] w_vec, output wire [127:0] y_fold); tile16_r2_log8_k4_param #(29) u(.*); endmodule
