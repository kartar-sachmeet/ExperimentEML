// Shot 2: Fair 7-Way Post-Route 45nm Nangate45 Real-Arithmetic 4x4 (16-PE, B=4 Weight-Sharing) Tiles.
// All 7 designs share identical 4-row x 4-context (B=4 weight-sharing) broadcast structure,
// registered stage-0 inputs, clear/acc_en gating, and signed 32-bit accumulators.
// Driven by ONE shared heavy-tail LLM physical stimulus stream pre-encoded per format (Codex §4C).
//
// Zero-multiplier R2 tiles (select -assert-none t:$mul t:$macc):
//   1. tile16_r2_log8           : 8b Log8 x 8b Log8 (exact hardware/r1_local/pe.sv)
//   2. tile16_r2_dual_log8_log4 : Dual-mode 8b Log8 OR 4b Log4-Opt x 8b Log8 (row-shared 12-gate expander)
//   3. tile16_r2_log4_opt       : Dedicated 4b Log4-Opt x 8b Log8 (half weight bus, 0 multipliers!)
//   4. tile16_r2_log4_step4     : Dedicated 4b Log4-step4 (w<<2) x 8b Log8 (half weight bus, 0 multipliers!)
//
// Steelmanned multiplier baselines (synthesized with Yosys -booth):
//   5. tile16_int8_booth        : 8b INT8 x 8b INT8 (16 8x8 Booth multipliers)
//   6. tile16_fp8_e4m3          : 8b FP8-E4M3 x 8b FP8-E4M3 (16 4x4 Booth multipliers + Q14 shift)
//   7. tile16_w4int4_a8int8     : 4b INT4 x 8b INT8 (16 4x8 Booth multipliers, equal-BW 4b incumbent)

`timescale 1ps/1ps

module r2_pe_log8_core (
    input  wire        clk, rst, clear, acc_en,
    input  wire [7:0]  x, w,
    output logic signed [31:0] sum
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
    wire nz = (x[6:0] != 7'd0) && (w[6:0] != 7'd0);
    wire [31:0] mag = (nz && (k[7:3] < 5'd16)) ? ({17'd0, coeff} >> k[7:3]) : 32'd0;
    wire signed [31:0] term = (x[7] ^ w[7]) ? -$signed(mag) : $signed(mag);
    always_ff @(posedge clk) begin
        if (rst) sum <= 32'sd0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= 32'sd0;
    end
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

module pe_int8_booth_core (
    input  wire        clk, rst, clear, acc_en,
    input  wire signed [7:0] x, w,
    output logic signed [31:0] sum
);
    wire signed [15:0] p = x * w;
    wire signed [31:0] term = {{16{p[15]}}, p};
    always_ff @(posedge clk) begin
        if (rst) sum <= 32'sd0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= 32'sd0;
    end
endmodule

module pe_w4int4_a8int8_core (
    input  wire        clk, rst, clear, acc_en,
    input  wire signed [7:0] x,
    input  wire signed [3:0] w4,
    output logic signed [31:0] sum
);
    wire signed [11:0] p = x * w4;
    wire signed [31:0] term = {{20{p[11]}}, p};
    always_ff @(posedge clk) begin
        if (rst) sum <= 32'sd0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= 32'sd0;
    end
endmodule

module pe_fp8_e4m3_core (
    input  wire        clk, rst, clear, acc_en,
    input  wire [7:0]  x, w,
    output logic signed [31:0] sum
);
    wire hx = |x[6:3], hw = |w[6:3];
    wire [3:0] ex = x[6:3] | {3'b000, ~hx};
    wire [3:0] ew = w[6:3] | {3'b000, ~hw};
    wire [7:0] p  = {hx, x[2:0]} * {hw, w[2:0]};
    wire [4:0] k  = 5'd30 - {1'b0, ex} - {1'b0, ew};
    wire [21:0] sh = {p, 14'd0} >> k;
    wire [15:0] mag = sh[21:6];
    wire sgn = x[7] ^ w[7];
    wire signed [31:0] term = sgn ? -$signed({16'd0, mag}) : $signed({16'd0, mag});
    always_ff @(posedge clk) begin
        if (rst) sum <= 32'sd0;
        else if (acc_en) sum <= clear ? term : (sum + term);
        else if (clear) sum <= 32'sd0;
    end
endmodule

module tile16_r2_log8 (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s; logic [31:0] x_s, w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; x_s<=0; w_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; x_s<=x_vec; w_s<=w_vec; end
    end
    wire signed [31:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                r2_pe_log8_core u_pe (.clk(clk),.rst(rst),.clear(cl_s),.acc_en(en_s),
                    .x(x_s[c*8 +: 8]),.w(w_s[r*8 +: 8]),.sum(sums[c][r]));
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module tile16_r2_dual_log8_log4 (
    input  wire        clk, rst, clear, acc_en, w4_mode,
    input  wire [31:0] x_vec,
    input  wire [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s, m4_s; logic [31:0] x_s, w_s;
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
                r2_pe_log8_core u_pe (.clk(clk),.rst(rst),.clear(cl_s),.acc_en(en_s),
                    .x(x_s[c*8 +: 8]),.w(w_eff),.sum(sums[c][r]));
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module tile16_r2_log4_opt (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [15:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s; logic [31:0] x_s; logic [15:0] w_s;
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
                r2_pe_log8_core u_pe (.clk(clk),.rst(rst),.clear(cl_s),.acc_en(en_s),
                    .x(x_s[c*8 +: 8]),.w(w_exp),.sum(sums[c][r]));
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module tile16_r2_log4_step4 (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [15:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s; logic [31:0] x_s; logic [15:0] w_s;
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
                r2_pe_log8_core u_pe (.clk(clk),.rst(rst),.clear(cl_s),.acc_en(en_s),
                    .x(x_s[c*8 +: 8]),.w(w_exp),.sum(sums[c][r]));
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module tile16_int8_booth (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s; logic [31:0] x_s, w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; x_s<=0; w_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; x_s<=x_vec; w_s<=w_vec; end
    end
    wire signed [31:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_int8_booth_core u_pe (.clk(clk),.rst(rst),.clear(cl_s),.acc_en(en_s),
                    .x(signed'(x_s[c*8 +: 8])),.w(signed'(w_s[r*8 +: 8])),.sum(sums[c][r]));
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module tile16_fp8_e4m3 (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [31:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s; logic [31:0] x_s, w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; x_s<=0; w_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; x_s<=x_vec; w_s<=w_vec; end
    end
    wire signed [31:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_fp8_e4m3_core u_pe (.clk(clk),.rst(rst),.clear(cl_s),.acc_en(en_s),
                    .x(x_s[c*8 +: 8]),.w(w_s[r*8 +: 8]),.sum(sums[c][r]));
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule

module tile16_w4int4_a8int8_booth (
    input  wire        clk, rst, clear, acc_en,
    input  wire [31:0] x_vec,
    input  wire [15:0] w_vec,
    output wire [127:0] y_fold
);
    logic cl_s, en_s; logic [31:0] x_s; logic [15:0] w_s;
    always_ff @(posedge clk) begin
        if (rst) begin cl_s<=0; en_s<=0; x_s<=0; w_s<=0; end
        else begin cl_s<=clear; en_s<=acc_en; x_s<=x_vec; w_s<=w_vec; end
    end
    wire signed [31:0] sums [0:3][0:3];
    genvar r, c;
    generate
        for (r = 0; r < 4; r = r + 1) begin : g_r
            for (c = 0; c < 4; c = c + 1) begin : g_c
                pe_w4int4_a8int8_core u_pe (.clk(clk),.rst(rst),.clear(cl_s),.acc_en(en_s),
                    .x(signed'(x_s[c*8 +: 8])),.w4(signed'(w_s[r*4 +: 4])),.sum(sums[c][r]));
            end
        end
        for (c = 0; c < 4; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] = sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3];
        end
    endgenerate
endmodule
