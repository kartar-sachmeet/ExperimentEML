// Radiation-Hard 16-Lane MAC Tiles (g=32 Resident Weight Bank + FP16 Scale Hamming(22,16) SEC-DED ECC)
// Synthesizable Verilog-2005 for Icarus Verilog 13.0, Yosys 0.69, OpenSTA, and OpenROAD (IHP SG13G2 130nm).
//
// Comparable 16-lane tile architecture across all variants:
//   - Resident g=32 weight storage: 2 banks x 16 lanes (256 FFs for 8b, 128 FFs for 4b)
//   - Registered stage-0 activation & control pipeline (128 FFs + 3 control FFs)
//   - 16 parallel MAC lanes -> balanced 16-to-1 signed adder tree -> signed 32-bit acc_reg
//   - FP16 block scale register protected by Hamming(22,16) SEC-DED ECC (22 FFs + enc/dec)
//     (and an identical un-ECC'd 16-bit scale negative control for area/power delta & crash reproduction)
//
// Reset loads each format's ZERO code. For z127/z7 that is 0x7F/0x7: all-zero bits would mean +1.0
// (full-scale) weights and activations. The un-ECC'd control resets the same way.
//
// Tiles included:
//   1. tile_r2_log8_z127       : Zero-multiplier R2 Log8 (zero = 0x7F/0xFF) + Hamming(22,16) scale ECC
//   2. tile_r2_log4_z7         : Zero-multiplier R2 Log4 (zero = 4'b*111)   + Hamming(22,16) scale ECC
//   3. tile_int8_sm_ecc        : Fair Sign-Magnitude INT8 (7x7 unsig mul)   + Hamming(22,16) scale ECC
//   4. tile_fp8_sat_ecc        : Fair FP8-E4M3 saturating (4x4 mul, no NaN) + Hamming(22,16) scale ECC
//   5. tile_r2_log8_z127_noecc : Negative control: tile_r2_log8_z127 WITHOUT scale ECC (raw 16b scale_reg)
//   6. tile_r2_log8_z0_ecc     : Legacy R2 Log8 (zero = 0x00) + scale ECC (sparse-weight control)
`timescale 1ns/1ps

// ============================================================================
// Common balanced 16-to-1 signed adder tree (17-bit lane terms -> 21-bit sum)
// ============================================================================
module adder_tree_16x17 (
    input  wire signed [16:0] t0,  t1,  t2,  t3,  t4,  t5,  t6,  t7,
    input  wire signed [16:0] t8,  t9,  t10, t11, t12, t13, t14, t15,
    output wire signed [20:0] sum_out
);
    wire signed [17:0] s1_0 = t0  + t1;
    wire signed [17:0] s1_1 = t2  + t3;
    wire signed [17:0] s1_2 = t4  + t5;
    wire signed [17:0] s1_3 = t6  + t7;
    wire signed [17:0] s1_4 = t8  + t9;
    wire signed [17:0] s1_5 = t10 + t11;
    wire signed [17:0] s1_6 = t12 + t13;
    wire signed [17:0] s1_7 = t14 + t15;

    wire signed [18:0] s2_0 = s1_0 + s1_1;
    wire signed [18:0] s2_1 = s1_2 + s1_3;
    wire signed [18:0] s2_2 = s1_4 + s1_5;
    wire signed [18:0] s2_3 = s1_6 + s1_7;

    wire signed [19:0] s3_0 = s2_0 + s2_1;
    wire signed [19:0] s3_1 = s2_2 + s2_3;

    assign sum_out = s3_0 + s3_1;
endmodule

// ============================================================================
// Lane PE 1: Zero-Multiplier R2 Log8 with Radiation-Hard Zero at 0x7F (127)
//   mag_code = x[6:0] in 0..126 -> 2^(-mag_code / 8); mag_code == 127 -> 0.0
//   Notice: k = mx + mw needs NO "-2" subtractor!
// ============================================================================
module pe_r2_log8_z127 (
    input  wire [7:0]         x,
    input  wire [7:0]         w,
    output wire signed [16:0] term
);
    wire [7:0] k = {1'b0, x[6:0]} + {1'b0, w[6:0]};
    reg [14:0] coeff;
    always @(*) begin
        case (k[2:0])
            3'd0: coeff = 15'd16384;
            3'd1: coeff = 15'd15024;
            3'd2: coeff = 15'd13777;
            3'd3: coeff = 15'd12634;
            3'd4: coeff = 15'd11585;
            3'd5: coeff = 15'd10624;
            3'd6: coeff = 15'd9742;
            3'd7: coeff = 15'd8933;
        endcase
    end
    wire nz = (~(&x[6:0])) & (~(&w[6:0]));
    wire [15:0] mag = (nz && (k[7:3] < 5'd16)) ? ({1'b0, coeff} >> k[7:3]) : 16'd0;
    assign term = (x[7] ^ w[7]) ? -$signed({1'b0, mag}) : $signed({1'b0, mag});
endmodule

// Legacy R2 Log8 (zero = 0x00) for direct RTL sparse-SEU control
module pe_r2_log8_z0 (
    input  wire [7:0]         x,
    input  wire [7:0]         w,
    output wire signed [16:0] term
);
    wire [7:0] k = {1'b0, x[6:0]} + {1'b0, w[6:0]} - 8'd2;
    reg [14:0] coeff;
    always @(*) begin
        case (k[2:0])
            3'd0: coeff = 15'd16384;
            3'd1: coeff = 15'd15024;
            3'd2: coeff = 15'd13777;
            3'd3: coeff = 15'd12634;
            3'd4: coeff = 15'd11585;
            3'd5: coeff = 15'd10624;
            3'd6: coeff = 15'd9742;
            3'd7: coeff = 15'd8933;
        endcase
    end
    wire nz = (|x[6:0]) & (|w[6:0]);
    wire [15:0] mag = (nz && (k[7:3] < 5'd16)) ? ({1'b0, coeff} >> k[7:3]) : 16'd0;
    assign term = (x[7] ^ w[7]) ? -$signed({1'b0, mag}) : $signed({1'b0, mag});
endmodule

// ============================================================================
// Lane PE 2: Zero-Multiplier R2 Log4-Opt with Radiation-Hard Zero at code 7
//   w4[3] = sign; w4[2:0] = 0..6 -> 2^(-mag8/8), w4[2:0] == 7 -> 0.0 (mag8=127)
//   Single-bit flip on zero (3'b111) lands on 6 (0.105), 5 (0.193), or 3 (0.420).
// ============================================================================
module log4_z7_to_log8_z127 (
    input  wire [3:0] w4,
    output wire [7:0] w8
);
    reg [6:0] mag8;
    always @(*) begin
        case (w4[2:0])
            3'd0: mag8 = 7'd0;
            3'd1: mag8 = 7'd4;
            3'd2: mag8 = 7'd7;
            3'd3: mag8 = 7'd10;
            3'd4: mag8 = 7'd14;
            3'd5: mag8 = 7'd19;
            3'd6: mag8 = 7'd26;
            3'd7: mag8 = 7'd127; // exact zero!
        endcase
    end
    assign w8 = {w4[3], mag8};
endmodule

// ============================================================================
// Lane PE 3: Fair Sign-Magnitude INT8 (7x7 unsigned multiplier + sign XOR)
//   max mag = 127 * 127 = 16129 (fits cleanly in 14b unsigned -> 17b signed)
// ============================================================================
module pe_int8_sm (
    input  wire [7:0]         x,
    input  wire [7:0]         w,
    output wire signed [16:0] term
);
    wire [13:0] mag = x[6:0] * w[6:0];
    assign term = (x[7] ^ w[7]) ? -$signed({3'b000, mag}) : $signed({3'b000, mag});
endmodule

// ============================================================================
// Lane PE 4: Fair FP8-E4M3 Saturating (No NaN; 0x7F/0xFF -> +/-480.0)
//   4x4 unsigned multiplier + fixed-point Q(-2) shift (448*448 -> 50176, 480*480 -> 57600)
// ============================================================================
module pe_fp8_sat (
    input  wire [7:0]         x,
    input  wire [7:0]         w,
    output wire signed [16:0] term
);
    wire hx = |x[6:3];
    wire hw = |w[6:3];
    wire [3:0] ex = x[6:3] | {3'b000, ~hx};
    wire [3:0] ew = w[6:3] | {3'b000, ~hw};
    wire [7:0] p  = {hx, x[2:0]} * {hw, w[2:0]};
    wire [4:0] k  = 5'd30 - {1'b0, ex} - {1'b0, ew};
    wire [21:0] sh = {p, 14'd0} >> k;
    wire [15:0] mag = sh[21:6];
    assign term = (x[7] ^ w[7]) ? -$signed({1'b0, mag}) : $signed({1'b0, mag});
endmodule

// ============================================================================
// TILE 1: tile_r2_log8_z127 (0 multipliers, zero=0x7F, Hamming(22,16) scale ECC)
// ============================================================================
module tile_r2_log8_z127 (
    input  wire         clk,
    input  wire         rst,
    input  wire         w_we,
    input  wire         w_bank_sel,
    input  wire [127:0] w_in,
    input  wire         scale_we,
    input  wire [15:0]  scale_fp16_in,
    input  wire         mac_bank_sel,
    input  wire         clear,
    input  wire         acc_en,
    input  wire [127:0] x_in,
    output wire [31:0]  acc_out,
    output wire [15:0]  scale_fp16_out,
    output wire         ecc_single_err,
    output wire         ecc_double_err
);
    reg [127:0] w_bank0;
    reg [127:0] w_bank1;
    reg [21:0]  scale_ecc_reg;
    reg [127:0] x_s;
    reg         cl_s, en_s, bk_s;
    reg signed [31:0] acc_reg;

    wire [21:0] scale_cw_in;
    hamming22_16_enc u_scale_enc (.d(scale_fp16_in), .cw(scale_cw_in));
    hamming22_16_dec u_scale_dec (
        .cw(scale_ecc_reg),
        .data_out(scale_fp16_out),
        .single_err(ecc_single_err),
        .double_err(ecc_double_err)
    );

    always @(posedge clk) begin
        if (rst) begin
            w_bank0       <= {16{8'h7F}};
            w_bank1       <= {16{8'h7F}};
            scale_ecc_reg <= 22'd0;
            x_s           <= {16{8'h7F}};
            cl_s          <= 1'b0;
            en_s          <= 1'b0;
            bk_s          <= 1'b0;
        end else begin
            if (w_we) begin
                if (w_bank_sel) w_bank1 <= w_in;
                else            w_bank0 <= w_in;
            end
            if (scale_we) scale_ecc_reg <= scale_cw_in;
            x_s  <= x_in;
            cl_s <= clear;
            en_s <= acc_en;
            bk_s <= mac_bank_sel;
        end
    end

    wire [127:0] w_active = bk_s ? w_bank1 : w_bank0;
    wire signed [16:0] terms [0:15];
    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : g_lane
            pe_r2_log8_z127 u_pe (
                .x(x_s[i*8 +: 8]),
                .w(w_active[i*8 +: 8]),
                .term(terms[i])
            );
        end
    endgenerate

    wire signed [20:0] tree_sum;
    adder_tree_16x17 u_tree (
        .t0(terms[0]),   .t1(terms[1]),   .t2(terms[2]),   .t3(terms[3]),
        .t4(terms[4]),   .t5(terms[5]),   .t6(terms[6]),   .t7(terms[7]),
        .t8(terms[8]),   .t9(terms[9]),   .t10(terms[10]), .t11(terms[11]),
        .t12(terms[12]), .t13(terms[13]), .t14(terms[14]), .t15(terms[15]),
        .sum_out(tree_sum)
    );

    wire signed [31:0] tree_ext = {{11{tree_sum[20]}}, tree_sum};
    always @(posedge clk) begin
        if (rst)         acc_reg <= 32'sd0;
        else if (en_s)   acc_reg <= cl_s ? tree_ext : (acc_reg + tree_ext);
        else if (cl_s)   acc_reg <= 32'sd0;
    end
    assign acc_out = acc_reg;
endmodule

// ============================================================================
// TILE 2: tile_r2_log4_z7 (0 multipliers, 4b weights zero=7, Hamming(22,16) ECC)
// ============================================================================
module tile_r2_log4_z7 (
    input  wire         clk,
    input  wire         rst,
    input  wire         w_we,
    input  wire         w_bank_sel,
    input  wire [63:0]  w_in,
    input  wire         scale_we,
    input  wire [15:0]  scale_fp16_in,
    input  wire         mac_bank_sel,
    input  wire         clear,
    input  wire         acc_en,
    input  wire [127:0] x_in,
    output wire [31:0]  acc_out,
    output wire [15:0]  scale_fp16_out,
    output wire         ecc_single_err,
    output wire         ecc_double_err
);
    reg [63:0]  w_bank0;
    reg [63:0]  w_bank1;
    reg [21:0]  scale_ecc_reg;
    reg [127:0] x_s;
    reg         cl_s, en_s, bk_s;
    reg signed [31:0] acc_reg;

    wire [21:0] scale_cw_in;
    hamming22_16_enc u_scale_enc (.d(scale_fp16_in), .cw(scale_cw_in));
    hamming22_16_dec u_scale_dec (
        .cw(scale_ecc_reg),
        .data_out(scale_fp16_out),
        .single_err(ecc_single_err),
        .double_err(ecc_double_err)
    );

    always @(posedge clk) begin
        if (rst) begin
            w_bank0       <= {16{4'h7}};
            w_bank1       <= {16{4'h7}};
            scale_ecc_reg <= 22'd0;
            x_s           <= {16{8'h7F}};
            cl_s          <= 1'b0;
            en_s          <= 1'b0;
            bk_s          <= 1'b0;
        end else begin
            if (w_we) begin
                if (w_bank_sel) w_bank1 <= w_in;
                else            w_bank0 <= w_in;
            end
            if (scale_we) scale_ecc_reg <= scale_cw_in;
            x_s  <= x_in;
            cl_s <= clear;
            en_s <= acc_en;
            bk_s <= mac_bank_sel;
        end
    end

    wire [63:0] w_active = bk_s ? w_bank1 : w_bank0;
    wire signed [16:0] terms [0:15];
    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : g_lane
            wire [7:0] w8_exp;
            log4_z7_to_log8_z127 u_exp (.w4(w_active[i*4 +: 4]), .w8(w8_exp));
            pe_r2_log8_z127 u_pe (
                .x(x_s[i*8 +: 8]),
                .w(w8_exp),
                .term(terms[i])
            );
        end
    endgenerate

    wire signed [20:0] tree_sum;
    adder_tree_16x17 u_tree (
        .t0(terms[0]),   .t1(terms[1]),   .t2(terms[2]),   .t3(terms[3]),
        .t4(terms[4]),   .t5(terms[5]),   .t6(terms[6]),   .t7(terms[7]),
        .t8(terms[8]),   .t9(terms[9]),   .t10(terms[10]), .t11(terms[11]),
        .t12(terms[12]), .t13(terms[13]), .t14(terms[14]), .t15(terms[15]),
        .sum_out(tree_sum)
    );

    wire signed [31:0] tree_ext = {{11{tree_sum[20]}}, tree_sum};
    always @(posedge clk) begin
        if (rst)         acc_reg <= 32'sd0;
        else if (en_s)   acc_reg <= cl_s ? tree_ext : (acc_reg + tree_ext);
        else if (cl_s)   acc_reg <= 32'sd0;
    end
    assign acc_out = acc_reg;
endmodule

// ============================================================================
// TILE 3: tile_int8_sm_ecc (Fair Sign-Magnitude INT8 + Hamming(22,16) scale ECC)
// ============================================================================
module tile_int8_sm_ecc (
    input  wire         clk,
    input  wire         rst,
    input  wire         w_we,
    input  wire         w_bank_sel,
    input  wire [127:0] w_in,
    input  wire         scale_we,
    input  wire [15:0]  scale_fp16_in,
    input  wire         mac_bank_sel,
    input  wire         clear,
    input  wire         acc_en,
    input  wire [127:0] x_in,
    output wire [31:0]  acc_out,
    output wire [15:0]  scale_fp16_out,
    output wire         ecc_single_err,
    output wire         ecc_double_err
);
    reg [127:0] w_bank0;
    reg [127:0] w_bank1;
    reg [21:0]  scale_ecc_reg;
    reg [127:0] x_s;
    reg         cl_s, en_s, bk_s;
    reg signed [31:0] acc_reg;

    wire [21:0] scale_cw_in;
    hamming22_16_enc u_scale_enc (.d(scale_fp16_in), .cw(scale_cw_in));
    hamming22_16_dec u_scale_dec (
        .cw(scale_ecc_reg),
        .data_out(scale_fp16_out),
        .single_err(ecc_single_err),
        .double_err(ecc_double_err)
    );

    always @(posedge clk) begin
        if (rst) begin
            w_bank0       <= 128'd0;
            w_bank1       <= 128'd0;
            scale_ecc_reg <= 22'd0;
            x_s           <= 128'd0;
            cl_s          <= 1'b0;
            en_s          <= 1'b0;
            bk_s          <= 1'b0;
        end else begin
            if (w_we) begin
                if (w_bank_sel) w_bank1 <= w_in;
                else            w_bank0 <= w_in;
            end
            if (scale_we) scale_ecc_reg <= scale_cw_in;
            x_s  <= x_in;
            cl_s <= clear;
            en_s <= acc_en;
            bk_s <= mac_bank_sel;
        end
    end

    wire [127:0] w_active = bk_s ? w_bank1 : w_bank0;
    wire signed [16:0] terms [0:15];
    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : g_lane
            pe_int8_sm u_pe (
                .x(x_s[i*8 +: 8]),
                .w(w_active[i*8 +: 8]),
                .term(terms[i])
            );
        end
    endgenerate

    wire signed [20:0] tree_sum;
    adder_tree_16x17 u_tree (
        .t0(terms[0]),   .t1(terms[1]),   .t2(terms[2]),   .t3(terms[3]),
        .t4(terms[4]),   .t5(terms[5]),   .t6(terms[6]),   .t7(terms[7]),
        .t8(terms[8]),   .t9(terms[9]),   .t10(terms[10]), .t11(terms[11]),
        .t12(terms[12]), .t13(terms[13]), .t14(terms[14]), .t15(terms[15]),
        .sum_out(tree_sum)
    );

    wire signed [31:0] tree_ext = {{11{tree_sum[20]}}, tree_sum};
    always @(posedge clk) begin
        if (rst)         acc_reg <= 32'sd0;
        else if (en_s)   acc_reg <= cl_s ? tree_ext : (acc_reg + tree_ext);
        else if (cl_s)   acc_reg <= 32'sd0;
    end
    assign acc_out = acc_reg;
endmodule

// ============================================================================
// TILE 4: tile_fp8_sat_ecc (Fair FP8-E4M3 Saturating No-NaN + Hamming(22,16) ECC)
// ============================================================================
module tile_fp8_sat_ecc (
    input  wire         clk,
    input  wire         rst,
    input  wire         w_we,
    input  wire         w_bank_sel,
    input  wire [127:0] w_in,
    input  wire         scale_we,
    input  wire [15:0]  scale_fp16_in,
    input  wire         mac_bank_sel,
    input  wire         clear,
    input  wire         acc_en,
    input  wire [127:0] x_in,
    output wire [31:0]  acc_out,
    output wire [15:0]  scale_fp16_out,
    output wire         ecc_single_err,
    output wire         ecc_double_err
);
    reg [127:0] w_bank0;
    reg [127:0] w_bank1;
    reg [21:0]  scale_ecc_reg;
    reg [127:0] x_s;
    reg         cl_s, en_s, bk_s;
    reg signed [31:0] acc_reg;

    wire [21:0] scale_cw_in;
    hamming22_16_enc u_scale_enc (.d(scale_fp16_in), .cw(scale_cw_in));
    hamming22_16_dec u_scale_dec (
        .cw(scale_ecc_reg),
        .data_out(scale_fp16_out),
        .single_err(ecc_single_err),
        .double_err(ecc_double_err)
    );

    always @(posedge clk) begin
        if (rst) begin
            w_bank0       <= 128'd0;
            w_bank1       <= 128'd0;
            scale_ecc_reg <= 22'd0;
            x_s           <= 128'd0;
            cl_s          <= 1'b0;
            en_s          <= 1'b0;
            bk_s          <= 1'b0;
        end else begin
            if (w_we) begin
                if (w_bank_sel) w_bank1 <= w_in;
                else            w_bank0 <= w_in;
            end
            if (scale_we) scale_ecc_reg <= scale_cw_in;
            x_s  <= x_in;
            cl_s <= clear;
            en_s <= acc_en;
            bk_s <= mac_bank_sel;
        end
    end

    wire [127:0] w_active = bk_s ? w_bank1 : w_bank0;
    wire signed [16:0] terms [0:15];
    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : g_lane
            pe_fp8_sat u_pe (
                .x(x_s[i*8 +: 8]),
                .w(w_active[i*8 +: 8]),
                .term(terms[i])
            );
        end
    endgenerate

    wire signed [20:0] tree_sum;
    adder_tree_16x17 u_tree (
        .t0(terms[0]),   .t1(terms[1]),   .t2(terms[2]),   .t3(terms[3]),
        .t4(terms[4]),   .t5(terms[5]),   .t6(terms[6]),   .t7(terms[7]),
        .t8(terms[8]),   .t9(terms[9]),   .t10(terms[10]), .t11(terms[11]),
        .t12(terms[12]), .t13(terms[13]), .t14(terms[14]), .t15(terms[15]),
        .sum_out(tree_sum)
    );

    wire signed [31:0] tree_ext = {{11{tree_sum[20]}}, tree_sum};
    always @(posedge clk) begin
        if (rst)         acc_reg <= 32'sd0;
        else if (en_s)   acc_reg <= cl_s ? tree_ext : (acc_reg + tree_ext);
        else if (cl_s)   acc_reg <= 32'sd0;
    end
    assign acc_out = acc_reg;
endmodule

// ============================================================================
// NEGATIVE CONTROL: tile_r2_log8_z127_noecc (Unprotected 16b FP16 scale_reg)
//   Reproduces the real un-ECC'd FP16 scale crash mode AND measures exact
//   in-tile silicon area/power/delay overhead of Hamming(22,16) SEC-DED ECC.
// ============================================================================
module tile_r2_log8_z127_noecc (
    input  wire         clk,
    input  wire         rst,
    input  wire         w_we,
    input  wire         w_bank_sel,
    input  wire [127:0] w_in,
    input  wire         scale_we,
    input  wire [15:0]  scale_fp16_in,
    input  wire         mac_bank_sel,
    input  wire         clear,
    input  wire         acc_en,
    input  wire [127:0] x_in,
    output wire [31:0]  acc_out,
    output wire [15:0]  scale_fp16_out,
    output wire         ecc_single_err,
    output wire         ecc_double_err
);
    reg [127:0] w_bank0;
    reg [127:0] w_bank1;
    reg [15:0]  scale_reg;
    reg [127:0] x_s;
    reg         cl_s, en_s, bk_s;
    reg signed [31:0] acc_reg;

    assign scale_fp16_out = scale_reg;
    assign ecc_single_err = 1'b0;
    assign ecc_double_err = 1'b0;

    always @(posedge clk) begin
        if (rst) begin
            w_bank0   <= {16{8'h7F}};
            w_bank1   <= {16{8'h7F}};
            scale_reg <= 16'd0;
            x_s       <= {16{8'h7F}};
            cl_s      <= 1'b0;
            en_s      <= 1'b0;
            bk_s      <= 1'b0;
        end else begin
            if (w_we) begin
                if (w_bank_sel) w_bank1 <= w_in;
                else            w_bank0 <= w_in;
            end
            if (scale_we) scale_reg <= scale_fp16_in;
            x_s  <= x_in;
            cl_s <= clear;
            en_s <= acc_en;
            bk_s <= mac_bank_sel;
        end
    end

    wire [127:0] w_active = bk_s ? w_bank1 : w_bank0;
    wire signed [16:0] terms [0:15];
    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : g_lane
            pe_r2_log8_z127 u_pe (
                .x(x_s[i*8 +: 8]),
                .w(w_active[i*8 +: 8]),
                .term(terms[i])
            );
        end
    endgenerate

    wire signed [20:0] tree_sum;
    adder_tree_16x17 u_tree (
        .t0(terms[0]),   .t1(terms[1]),   .t2(terms[2]),   .t3(terms[3]),
        .t4(terms[4]),   .t5(terms[5]),   .t6(terms[6]),   .t7(terms[7]),
        .t8(terms[8]),   .t9(terms[9]),   .t10(terms[10]), .t11(terms[11]),
        .t12(terms[12]), .t13(terms[13]), .t14(terms[14]), .t15(terms[15]),
        .sum_out(tree_sum)
    );

    wire signed [31:0] tree_ext = {{11{tree_sum[20]}}, tree_sum};
    always @(posedge clk) begin
        if (rst)         acc_reg <= 32'sd0;
        else if (en_s)   acc_reg <= cl_s ? tree_ext : (acc_reg + tree_ext);
        else if (cl_s)   acc_reg <= 32'sd0;
    end
    assign acc_out = acc_reg;
endmodule

// ============================================================================
// LEGACY CONTROL: tile_r2_log8_z0_ecc (Zero at 0x00 + Hamming(22,16) scale ECC)
//   Proves the 1-line zero-code fix (0x00 -> 0x7F) directly in real RTL.
// ============================================================================
module tile_r2_log8_z0_ecc (
    input  wire         clk,
    input  wire         rst,
    input  wire         w_we,
    input  wire         w_bank_sel,
    input  wire [127:0] w_in,
    input  wire         scale_we,
    input  wire [15:0]  scale_fp16_in,
    input  wire         mac_bank_sel,
    input  wire         clear,
    input  wire         acc_en,
    input  wire [127:0] x_in,
    output wire [31:0]  acc_out,
    output wire [15:0]  scale_fp16_out,
    output wire         ecc_single_err,
    output wire         ecc_double_err
);
    reg [127:0] w_bank0;
    reg [127:0] w_bank1;
    reg [21:0]  scale_ecc_reg;
    reg [127:0] x_s;
    reg         cl_s, en_s, bk_s;
    reg signed [31:0] acc_reg;

    wire [21:0] scale_cw_in;
    hamming22_16_enc u_scale_enc (.d(scale_fp16_in), .cw(scale_cw_in));
    hamming22_16_dec u_scale_dec (
        .cw(scale_ecc_reg),
        .data_out(scale_fp16_out),
        .single_err(ecc_single_err),
        .double_err(ecc_double_err)
    );

    always @(posedge clk) begin
        if (rst) begin
            w_bank0       <= 128'd0;
            w_bank1       <= 128'd0;
            scale_ecc_reg <= 22'd0;
            x_s           <= 128'd0;
            cl_s          <= 1'b0;
            en_s          <= 1'b0;
            bk_s          <= 1'b0;
        end else begin
            if (w_we) begin
                if (w_bank_sel) w_bank1 <= w_in;
                else            w_bank0 <= w_in;
            end
            if (scale_we) scale_ecc_reg <= scale_cw_in;
            x_s  <= x_in;
            cl_s <= clear;
            en_s <= acc_en;
            bk_s <= mac_bank_sel;
        end
    end

    wire [127:0] w_active = bk_s ? w_bank1 : w_bank0;
    wire signed [16:0] terms [0:15];
    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : g_lane
            pe_r2_log8_z0 u_pe (
                .x(x_s[i*8 +: 8]),
                .w(w_active[i*8 +: 8]),
                .term(terms[i])
            );
        end
    endgenerate

    wire signed [20:0] tree_sum;
    adder_tree_16x17 u_tree (
        .t0(terms[0]),   .t1(terms[1]),   .t2(terms[2]),   .t3(terms[3]),
        .t4(terms[4]),   .t5(terms[5]),   .t6(terms[6]),   .t7(terms[7]),
        .t8(terms[8]),   .t9(terms[9]),   .t10(terms[10]), .t11(terms[11]),
        .t12(terms[12]), .t13(terms[13]), .t14(terms[14]), .t15(terms[15]),
        .sum_out(tree_sum)
    );

    wire signed [31:0] tree_ext = {{11{tree_sum[20]}}, tree_sum};
    always @(posedge clk) begin
        if (rst)         acc_reg <= 32'sd0;
        else if (en_s)   acc_reg <= cl_s ? tree_ext : (acc_reg + tree_ext);
        else if (cl_s)   acc_reg <= 32'sd0;
    end
    assign acc_out = acc_reg;
endmodule
