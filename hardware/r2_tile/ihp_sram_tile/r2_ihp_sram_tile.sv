// Shot 4: Real Foundry-Characterized IHP SG13G2 130nm SRAM-Backed R2 Dual Log8/Log4 Tile.
// Instantiates TWO real foundry RM_IHPSG13_1P_512x64_c2_bm_bist macros (8 KiB double-buffered
// ping-pong weight SRAM, 64b/cycle read port) driving 8x2 = 16 zero-multiplier R2 Dual Log8/Log4 PEs:
//   - w4_mode=0 (W8-Log8):       8 x 8b weights/cycle x 2 contexts = 16 MACs/cycle (100% 64b SRAM BW)
//   - w4_mode=1 (W4-Log4-step4): 8 x 4b weights/cycle (lo/hi bank half via w4_hi) x 2 ctx (2x capacity!)
// Passes `select -assert-none t:$mul t:$macc` and `select -assert-count 2 t:RM_IHPSG13_1P_512x64_c2_bm_bist`.

`timescale 1ns/10ps

module r2_ihp_pe_log8 (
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

module r2_ihp_log4_step4 (
    input  wire [3:0] w4,
    output wire [7:0] w8
);
    wire [2:0] m_minus_1 = w4[2:0] - 3'd1;
    wire [6:0] mag8 = (w4[2:0] == 3'd0) ? 7'd0 : ({2'b00, m_minus_1, 2'b00} + 7'd1);
    assign w8 = {w4[3], mag8};
endmodule

module r2_ihp_sram_tile (
    input  wire        clk,
    input  wire        rst,
    input  wire        wr_en,
    input  wire        wr_bank,
    input  wire [8:0]  wr_addr,
    input  wire [63:0] wr_data,
    input  wire        rd_en,
    input  wire        rd_bank,
    input  wire [8:0]  rd_addr,
    input  wire        w4_mode,
    input  wire        w4_hi,
    input  wire        clear,
    input  wire [15:0] x_vec,      // 2 x 8b Log8 activations (B=2 weight sharing)
    output wire [63:0] y_fold      // 2 x 32b XOR-folded accumulators across all 8 rows
);
    wire [63:0] dout0, dout1;
    wire b0_we = wr_en && !wr_bank;
    wire b1_we = wr_en &&  wr_bank;
    wire b0_re = rd_en && !rd_bank;
    wire b1_re = rd_en &&  rd_bank;
    wire [8:0] b0_addr = b0_we ? wr_addr : rd_addr;
    wire [8:0] b1_addr = b1_we ? wr_addr : rd_addr;

    RM_IHPSG13_1P_512x64_c2_bm_bist u_sram_bank0 (
        .A_CLK(clk), .A_MEN(b0_we || b0_re), .A_WEN(b0_we), .A_REN(b0_re),
        .A_ADDR(b0_addr), .A_DIN(wr_data), .A_DLY(1'b1), .A_DOUT(dout0),
        .A_BM(64'hFFFF_FFFF_FFFF_FFFF),
        .A_BIST_CLK(1'b0), .A_BIST_EN(1'b0), .A_BIST_MEN(1'b0), .A_BIST_WEN(1'b0),
        .A_BIST_REN(1'b0), .A_BIST_ADDR(9'd0), .A_BIST_DIN(64'd0), .A_BIST_BM(64'd0)
    );

    RM_IHPSG13_1P_512x64_c2_bm_bist u_sram_bank1 (
        .A_CLK(clk), .A_MEN(b1_we || b1_re), .A_WEN(b1_we), .A_REN(b1_re),
        .A_ADDR(b1_addr), .A_DIN(wr_data), .A_DLY(1'b1), .A_DOUT(dout1),
        .A_BM(64'hFFFF_FFFF_FFFF_FFFF),
        .A_BIST_CLK(1'b0), .A_BIST_EN(1'b0), .A_BIST_MEN(1'b0), .A_BIST_WEN(1'b0),
        .A_BIST_REN(1'b0), .A_BIST_ADDR(9'd0), .A_BIST_DIN(64'd0), .A_BIST_BM(64'd0)
    );

    logic issue_d1, rd_bank_d1, w4_d1, w4_hi_d1, clear_d1;
    logic [15:0] x_d1;
    always_ff @(posedge clk) begin
        if (rst) begin
            issue_d1<=0; rd_bank_d1<=0; w4_d1<=0; w4_hi_d1<=0; clear_d1<=0; x_d1<=16'd0;
        end else begin
            issue_d1<=rd_en; rd_bank_d1<=rd_bank; w4_d1<=w4_mode; w4_hi_d1<=w4_hi;
            clear_d1<=clear; x_d1<=x_vec;
        end
    end

    wire [63:0] sram_word = rd_bank_d1 ? dout1 : dout0;
    wire [31:0] w4_half = w4_hi_d1 ? sram_word[63:32] : sram_word[31:0];

    wire signed [31:0] sums [0:1][0:7];
    genvar r, c;
    generate
        for (r = 0; r < 8; r = r + 1) begin : g_r
            wire [7:0] w4_exp;
            r2_ihp_log4_step4 u_exp (.w4(w4_half[r*4 +: 4]), .w8(w4_exp));
            wire [7:0] w_lane = w4_d1 ? w4_exp : sram_word[r*8 +: 8];
            for (c = 0; c < 2; c = c + 1) begin : g_c
                r2_ihp_pe_log8 u_pe (
                    .clk(clk), .rst(rst), .clear(clear_d1), .acc_en(issue_d1),
                    .x(x_d1[c*8 +: 8]), .w(w_lane), .sum(sums[c][r])
                );
            end
        end
        for (c = 0; c < 2; c = c + 1) begin : g_out
            assign y_fold[c*32 +: 32] =
                sums[c][0] ^ sums[c][1] ^ sums[c][2] ^ sums[c][3] ^
                sums[c][4] ^ sums[c][5] ^ sums[c][6] ^ sums[c][7];
        end
    endgenerate
endmodule
