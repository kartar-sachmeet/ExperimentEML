`timescale 1ns/1ps
module tb_all_kernels;
    reg clk = 0;
    always #5 clk = ~clk;
    reg signed [31:0] a0_cl20_7mult = 0; reg signed [31:0] a1_cl20_7mult = 0; reg signed [31:0] a2_cl20_7mult = 0; reg signed [31:0] a3_cl20_7mult = 0;
    reg signed [31:0] b0_cl20_7mult = 0; reg signed [31:0] b1_cl20_7mult = 0; reg signed [31:0] b2_cl20_7mult = 0; reg signed [31:0] b3_cl20_7mult = 0;
    wire signed [63:0] out0_cl20_7mult; wire signed [63:0] out1_cl20_7mult; wire signed [63:0] out2_cl20_7mult; wire signed [63:0] out3_cl20_7mult;
    reg signed [31:0] a0_sym2_matmul_6mult = 0; reg signed [31:0] a1_sym2_matmul_6mult = 0; reg signed [31:0] a2_sym2_matmul_6mult = 0;
    reg signed [31:0] b0_sym2_matmul_6mult = 0; reg signed [31:0] b1_sym2_matmul_6mult = 0; reg signed [31:0] b2_sym2_matmul_6mult = 0;
    wire signed [63:0] out0_sym2_matmul_6mult; wire signed [63:0] out1_sym2_matmul_6mult; wire signed [63:0] out2_sym2_matmul_6mult; wire signed [63:0] out3_sym2_matmul_6mult;
    reg signed [31:0] a0_so3_cross_5mult = 0; reg signed [31:0] a1_so3_cross_5mult = 0; reg signed [31:0] a2_so3_cross_5mult = 0;
    reg signed [31:0] b0_so3_cross_5mult = 0; reg signed [31:0] b1_so3_cross_5mult = 0; reg signed [31:0] b2_so3_cross_5mult = 0;
    wire signed [63:0] out0_so3_cross_5mult; wire signed [63:0] out1_so3_cross_5mult; wire signed [63:0] out2_so3_cross_5mult;
    reg signed [31:0] a0_winograd_f23_4mult = 0; reg signed [31:0] a1_winograd_f23_4mult = 0; reg signed [31:0] a2_winograd_f23_4mult = 0;
    reg signed [31:0] b0_winograd_f23_4mult = 0; reg signed [31:0] b1_winograd_f23_4mult = 0; reg signed [31:0] b2_winograd_f23_4mult = 0; reg signed [31:0] b3_winograd_f23_4mult = 0;
    wire signed [63:0] out0_winograd_f23_4mult; wire signed [63:0] out1_winograd_f23_4mult;
    reg signed [31:0] a0_winograd_f33_5mult = 0; reg signed [31:0] a1_winograd_f33_5mult = 0; reg signed [31:0] a2_winograd_f33_5mult = 0;
    reg signed [31:0] b0_winograd_f33_5mult = 0; reg signed [31:0] b1_winograd_f33_5mult = 0; reg signed [31:0] b2_winograd_f33_5mult = 0; reg signed [31:0] b3_winograd_f33_5mult = 0; reg signed [31:0] b4_winograd_f33_5mult = 0;
    wire signed [63:0] out0_winograd_f33_5mult; wire signed [63:0] out1_winograd_f33_5mult; wire signed [63:0] out2_winograd_f33_5mult;
    reg signed [31:0] a0_rect232_matmul_11mult = 0; reg signed [31:0] a1_rect232_matmul_11mult = 0; reg signed [31:0] a2_rect232_matmul_11mult = 0; reg signed [31:0] a3_rect232_matmul_11mult = 0; reg signed [31:0] a4_rect232_matmul_11mult = 0; reg signed [31:0] a5_rect232_matmul_11mult = 0;
    reg signed [31:0] b0_rect232_matmul_11mult = 0; reg signed [31:0] b1_rect232_matmul_11mult = 0; reg signed [31:0] b2_rect232_matmul_11mult = 0; reg signed [31:0] b3_rect232_matmul_11mult = 0; reg signed [31:0] b4_rect232_matmul_11mult = 0; reg signed [31:0] b5_rect232_matmul_11mult = 0;
    wire signed [63:0] out0_rect232_matmul_11mult; wire signed [63:0] out1_rect232_matmul_11mult; wire signed [63:0] out2_rect232_matmul_11mult; wire signed [63:0] out3_rect232_matmul_11mult;
    reg signed [31:0] a0_sym3_matmul_18mult = 0; reg signed [31:0] a1_sym3_matmul_18mult = 0; reg signed [31:0] a2_sym3_matmul_18mult = 0; reg signed [31:0] a3_sym3_matmul_18mult = 0; reg signed [31:0] a4_sym3_matmul_18mult = 0; reg signed [31:0] a5_sym3_matmul_18mult = 0;
    reg signed [31:0] b0_sym3_matmul_18mult = 0; reg signed [31:0] b1_sym3_matmul_18mult = 0; reg signed [31:0] b2_sym3_matmul_18mult = 0; reg signed [31:0] b3_sym3_matmul_18mult = 0; reg signed [31:0] b4_sym3_matmul_18mult = 0; reg signed [31:0] b5_sym3_matmul_18mult = 0;
    wire signed [63:0] out0_sym3_matmul_18mult; wire signed [63:0] out1_sym3_matmul_18mult; wire signed [63:0] out2_sym3_matmul_18mult; wire signed [63:0] out3_sym3_matmul_18mult; wire signed [63:0] out4_sym3_matmul_18mult; wire signed [63:0] out5_sym3_matmul_18mult; wire signed [63:0] out6_sym3_matmul_18mult; wire signed [63:0] out7_sym3_matmul_18mult; wire signed [63:0] out8_sym3_matmul_18mult;
    reg signed [31:0] a0_cl30_21mult = 0; reg signed [31:0] a1_cl30_21mult = 0; reg signed [31:0] a2_cl30_21mult = 0; reg signed [31:0] a3_cl30_21mult = 0; reg signed [31:0] a4_cl30_21mult = 0; reg signed [31:0] a5_cl30_21mult = 0; reg signed [31:0] a6_cl30_21mult = 0; reg signed [31:0] a7_cl30_21mult = 0;
    reg signed [31:0] b0_cl30_21mult = 0; reg signed [31:0] b1_cl30_21mult = 0; reg signed [31:0] b2_cl30_21mult = 0; reg signed [31:0] b3_cl30_21mult = 0; reg signed [31:0] b4_cl30_21mult = 0; reg signed [31:0] b5_cl30_21mult = 0; reg signed [31:0] b6_cl30_21mult = 0; reg signed [31:0] b7_cl30_21mult = 0;
    wire signed [63:0] out0_cl30_21mult; wire signed [63:0] out1_cl30_21mult; wire signed [63:0] out2_cl30_21mult; wire signed [63:0] out3_cl30_21mult; wire signed [63:0] out4_cl30_21mult; wire signed [63:0] out5_cl30_21mult; wire signed [63:0] out6_cl30_21mult; wire signed [63:0] out7_cl30_21mult;
    reg signed [31:0] a0_dual_quat_24mult = 0; reg signed [31:0] a1_dual_quat_24mult = 0; reg signed [31:0] a2_dual_quat_24mult = 0; reg signed [31:0] a3_dual_quat_24mult = 0; reg signed [31:0] a4_dual_quat_24mult = 0; reg signed [31:0] a5_dual_quat_24mult = 0; reg signed [31:0] a6_dual_quat_24mult = 0; reg signed [31:0] a7_dual_quat_24mult = 0;
    reg signed [31:0] b0_dual_quat_24mult = 0; reg signed [31:0] b1_dual_quat_24mult = 0; reg signed [31:0] b2_dual_quat_24mult = 0; reg signed [31:0] b3_dual_quat_24mult = 0; reg signed [31:0] b4_dual_quat_24mult = 0; reg signed [31:0] b5_dual_quat_24mult = 0; reg signed [31:0] b6_dual_quat_24mult = 0; reg signed [31:0] b7_dual_quat_24mult = 0;
    wire signed [63:0] out0_dual_quat_24mult; wire signed [63:0] out1_dual_quat_24mult; wire signed [63:0] out2_dual_quat_24mult; wire signed [63:0] out3_dual_quat_24mult; wire signed [63:0] out4_dual_quat_24mult; wire signed [63:0] out5_dual_quat_24mult; wire signed [63:0] out6_dual_quat_24mult; wire signed [63:0] out7_dual_quat_24mult;
    reg signed [31:0] a0_sym4_matmul_44mult = 0; reg signed [31:0] a1_sym4_matmul_44mult = 0; reg signed [31:0] a2_sym4_matmul_44mult = 0; reg signed [31:0] a3_sym4_matmul_44mult = 0; reg signed [31:0] a4_sym4_matmul_44mult = 0; reg signed [31:0] a5_sym4_matmul_44mult = 0; reg signed [31:0] a6_sym4_matmul_44mult = 0; reg signed [31:0] a7_sym4_matmul_44mult = 0; reg signed [31:0] a8_sym4_matmul_44mult = 0; reg signed [31:0] a9_sym4_matmul_44mult = 0;
    reg signed [31:0] b0_sym4_matmul_44mult = 0; reg signed [31:0] b1_sym4_matmul_44mult = 0; reg signed [31:0] b2_sym4_matmul_44mult = 0; reg signed [31:0] b3_sym4_matmul_44mult = 0; reg signed [31:0] b4_sym4_matmul_44mult = 0; reg signed [31:0] b5_sym4_matmul_44mult = 0; reg signed [31:0] b6_sym4_matmul_44mult = 0; reg signed [31:0] b7_sym4_matmul_44mult = 0; reg signed [31:0] b8_sym4_matmul_44mult = 0; reg signed [31:0] b9_sym4_matmul_44mult = 0;
    wire signed [63:0] out0_sym4_matmul_44mult; wire signed [63:0] out1_sym4_matmul_44mult; wire signed [63:0] out2_sym4_matmul_44mult; wire signed [63:0] out3_sym4_matmul_44mult; wire signed [63:0] out4_sym4_matmul_44mult; wire signed [63:0] out5_sym4_matmul_44mult; wire signed [63:0] out6_sym4_matmul_44mult; wire signed [63:0] out7_sym4_matmul_44mult; wire signed [63:0] out8_sym4_matmul_44mult; wire signed [63:0] out9_sym4_matmul_44mult; wire signed [63:0] out10_sym4_matmul_44mult; wire signed [63:0] out11_sym4_matmul_44mult; wire signed [63:0] out12_sym4_matmul_44mult; wire signed [63:0] out13_sym4_matmul_44mult; wire signed [63:0] out14_sym4_matmul_44mult; wire signed [63:0] out15_sym4_matmul_44mult;
    reg signed [31:0] a0_mat333_23mult = 0; reg signed [31:0] a1_mat333_23mult = 0; reg signed [31:0] a2_mat333_23mult = 0; reg signed [31:0] a3_mat333_23mult = 0; reg signed [31:0] a4_mat333_23mult = 0; reg signed [31:0] a5_mat333_23mult = 0; reg signed [31:0] a6_mat333_23mult = 0; reg signed [31:0] a7_mat333_23mult = 0; reg signed [31:0] a8_mat333_23mult = 0;
    reg signed [31:0] b0_mat333_23mult = 0; reg signed [31:0] b1_mat333_23mult = 0; reg signed [31:0] b2_mat333_23mult = 0; reg signed [31:0] b3_mat333_23mult = 0; reg signed [31:0] b4_mat333_23mult = 0; reg signed [31:0] b5_mat333_23mult = 0; reg signed [31:0] b6_mat333_23mult = 0; reg signed [31:0] b7_mat333_23mult = 0; reg signed [31:0] b8_mat333_23mult = 0;
    wire signed [63:0] out0_mat333_23mult; wire signed [63:0] out1_mat333_23mult; wire signed [63:0] out2_mat333_23mult; wire signed [63:0] out3_mat333_23mult; wire signed [63:0] out4_mat333_23mult; wire signed [63:0] out5_mat333_23mult; wire signed [63:0] out6_mat333_23mult; wire signed [63:0] out7_mat333_23mult; wire signed [63:0] out8_mat333_23mult;
    cl20_7mult u_cl20_7mult (.clk(clk), .a0(a0_cl20_7mult), .a1(a1_cl20_7mult), .a2(a2_cl20_7mult), .a3(a3_cl20_7mult), .b0(b0_cl20_7mult), .b1(b1_cl20_7mult), .b2(b2_cl20_7mult), .b3(b3_cl20_7mult), .out0(out0_cl20_7mult), .out1(out1_cl20_7mult), .out2(out2_cl20_7mult), .out3(out3_cl20_7mult));
    sym2_matmul_6mult u_sym2_matmul_6mult (.clk(clk), .a0(a0_sym2_matmul_6mult), .a1(a1_sym2_matmul_6mult), .a2(a2_sym2_matmul_6mult), .b0(b0_sym2_matmul_6mult), .b1(b1_sym2_matmul_6mult), .b2(b2_sym2_matmul_6mult), .out0(out0_sym2_matmul_6mult), .out1(out1_sym2_matmul_6mult), .out2(out2_sym2_matmul_6mult), .out3(out3_sym2_matmul_6mult));
    so3_cross_5mult u_so3_cross_5mult (.clk(clk), .a0(a0_so3_cross_5mult), .a1(a1_so3_cross_5mult), .a2(a2_so3_cross_5mult), .b0(b0_so3_cross_5mult), .b1(b1_so3_cross_5mult), .b2(b2_so3_cross_5mult), .out0(out0_so3_cross_5mult), .out1(out1_so3_cross_5mult), .out2(out2_so3_cross_5mult));
    winograd_f23_4mult u_winograd_f23_4mult (.clk(clk), .a0(a0_winograd_f23_4mult), .a1(a1_winograd_f23_4mult), .a2(a2_winograd_f23_4mult), .b0(b0_winograd_f23_4mult), .b1(b1_winograd_f23_4mult), .b2(b2_winograd_f23_4mult), .b3(b3_winograd_f23_4mult), .out0(out0_winograd_f23_4mult), .out1(out1_winograd_f23_4mult));
    winograd_f33_5mult u_winograd_f33_5mult (.clk(clk), .a0(a0_winograd_f33_5mult), .a1(a1_winograd_f33_5mult), .a2(a2_winograd_f33_5mult), .b0(b0_winograd_f33_5mult), .b1(b1_winograd_f33_5mult), .b2(b2_winograd_f33_5mult), .b3(b3_winograd_f33_5mult), .b4(b4_winograd_f33_5mult), .out0(out0_winograd_f33_5mult), .out1(out1_winograd_f33_5mult), .out2(out2_winograd_f33_5mult));
    rect232_matmul_11mult u_rect232_matmul_11mult (.clk(clk), .a0(a0_rect232_matmul_11mult), .a1(a1_rect232_matmul_11mult), .a2(a2_rect232_matmul_11mult), .a3(a3_rect232_matmul_11mult), .a4(a4_rect232_matmul_11mult), .a5(a5_rect232_matmul_11mult), .b0(b0_rect232_matmul_11mult), .b1(b1_rect232_matmul_11mult), .b2(b2_rect232_matmul_11mult), .b3(b3_rect232_matmul_11mult), .b4(b4_rect232_matmul_11mult), .b5(b5_rect232_matmul_11mult), .out0(out0_rect232_matmul_11mult), .out1(out1_rect232_matmul_11mult), .out2(out2_rect232_matmul_11mult), .out3(out3_rect232_matmul_11mult));
    sym3_matmul_18mult u_sym3_matmul_18mult (.clk(clk), .a0(a0_sym3_matmul_18mult), .a1(a1_sym3_matmul_18mult), .a2(a2_sym3_matmul_18mult), .a3(a3_sym3_matmul_18mult), .a4(a4_sym3_matmul_18mult), .a5(a5_sym3_matmul_18mult), .b0(b0_sym3_matmul_18mult), .b1(b1_sym3_matmul_18mult), .b2(b2_sym3_matmul_18mult), .b3(b3_sym3_matmul_18mult), .b4(b4_sym3_matmul_18mult), .b5(b5_sym3_matmul_18mult), .out0(out0_sym3_matmul_18mult), .out1(out1_sym3_matmul_18mult), .out2(out2_sym3_matmul_18mult), .out3(out3_sym3_matmul_18mult), .out4(out4_sym3_matmul_18mult), .out5(out5_sym3_matmul_18mult), .out6(out6_sym3_matmul_18mult), .out7(out7_sym3_matmul_18mult), .out8(out8_sym3_matmul_18mult));
    cl30_21mult u_cl30_21mult (.clk(clk), .a0(a0_cl30_21mult), .a1(a1_cl30_21mult), .a2(a2_cl30_21mult), .a3(a3_cl30_21mult), .a4(a4_cl30_21mult), .a5(a5_cl30_21mult), .a6(a6_cl30_21mult), .a7(a7_cl30_21mult), .b0(b0_cl30_21mult), .b1(b1_cl30_21mult), .b2(b2_cl30_21mult), .b3(b3_cl30_21mult), .b4(b4_cl30_21mult), .b5(b5_cl30_21mult), .b6(b6_cl30_21mult), .b7(b7_cl30_21mult), .out0(out0_cl30_21mult), .out1(out1_cl30_21mult), .out2(out2_cl30_21mult), .out3(out3_cl30_21mult), .out4(out4_cl30_21mult), .out5(out5_cl30_21mult), .out6(out6_cl30_21mult), .out7(out7_cl30_21mult));
    dual_quat_24mult u_dual_quat_24mult (.clk(clk), .a0(a0_dual_quat_24mult), .a1(a1_dual_quat_24mult), .a2(a2_dual_quat_24mult), .a3(a3_dual_quat_24mult), .a4(a4_dual_quat_24mult), .a5(a5_dual_quat_24mult), .a6(a6_dual_quat_24mult), .a7(a7_dual_quat_24mult), .b0(b0_dual_quat_24mult), .b1(b1_dual_quat_24mult), .b2(b2_dual_quat_24mult), .b3(b3_dual_quat_24mult), .b4(b4_dual_quat_24mult), .b5(b5_dual_quat_24mult), .b6(b6_dual_quat_24mult), .b7(b7_dual_quat_24mult), .out0(out0_dual_quat_24mult), .out1(out1_dual_quat_24mult), .out2(out2_dual_quat_24mult), .out3(out3_dual_quat_24mult), .out4(out4_dual_quat_24mult), .out5(out5_dual_quat_24mult), .out6(out6_dual_quat_24mult), .out7(out7_dual_quat_24mult));
    sym4_matmul_44mult u_sym4_matmul_44mult (.clk(clk), .a0(a0_sym4_matmul_44mult), .a1(a1_sym4_matmul_44mult), .a2(a2_sym4_matmul_44mult), .a3(a3_sym4_matmul_44mult), .a4(a4_sym4_matmul_44mult), .a5(a5_sym4_matmul_44mult), .a6(a6_sym4_matmul_44mult), .a7(a7_sym4_matmul_44mult), .a8(a8_sym4_matmul_44mult), .a9(a9_sym4_matmul_44mult), .b0(b0_sym4_matmul_44mult), .b1(b1_sym4_matmul_44mult), .b2(b2_sym4_matmul_44mult), .b3(b3_sym4_matmul_44mult), .b4(b4_sym4_matmul_44mult), .b5(b5_sym4_matmul_44mult), .b6(b6_sym4_matmul_44mult), .b7(b7_sym4_matmul_44mult), .b8(b8_sym4_matmul_44mult), .b9(b9_sym4_matmul_44mult), .out0(out0_sym4_matmul_44mult), .out1(out1_sym4_matmul_44mult), .out2(out2_sym4_matmul_44mult), .out3(out3_sym4_matmul_44mult), .out4(out4_sym4_matmul_44mult), .out5(out5_sym4_matmul_44mult), .out6(out6_sym4_matmul_44mult), .out7(out7_sym4_matmul_44mult), .out8(out8_sym4_matmul_44mult), .out9(out9_sym4_matmul_44mult), .out10(out10_sym4_matmul_44mult), .out11(out11_sym4_matmul_44mult), .out12(out12_sym4_matmul_44mult), .out13(out13_sym4_matmul_44mult), .out14(out14_sym4_matmul_44mult), .out15(out15_sym4_matmul_44mult));
    mat333_23mult u_mat333_23mult (.clk(clk), .a0(a0_mat333_23mult), .a1(a1_mat333_23mult), .a2(a2_mat333_23mult), .a3(a3_mat333_23mult), .a4(a4_mat333_23mult), .a5(a5_mat333_23mult), .a6(a6_mat333_23mult), .a7(a7_mat333_23mult), .a8(a8_mat333_23mult), .b0(b0_mat333_23mult), .b1(b1_mat333_23mult), .b2(b2_mat333_23mult), .b3(b3_mat333_23mult), .b4(b4_mat333_23mult), .b5(b5_mat333_23mult), .b6(b6_mat333_23mult), .b7(b7_mat333_23mult), .b8(b8_mat333_23mult), .out0(out0_mat333_23mult), .out1(out1_mat333_23mult), .out2(out2_mat333_23mult), .out3(out3_mat333_23mult), .out4(out4_mat333_23mult), .out5(out5_mat333_23mult), .out6(out6_mat333_23mult), .out7(out7_mat333_23mult), .out8(out8_mat333_23mult));
    initial begin
        #2;
        a0_cl20_7mult = 32'sd92; a1_cl20_7mult = 32'sd756; a2_cl20_7mult = 32'sd454; a3_cl20_7mult = -32'sd630; b0_cl20_7mult = 32'sd80; b1_cl20_7mult = 32'sd842; b2_cl20_7mult = -32'sd218; b3_cl20_7mult = 32'sd894;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== 64'sd1108160) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=0 k=0 got=%0d exp=%0d", out0_cl20_7mult, 64'sd1108160); $finish(1); end
        if (out1_cl20_7mult !== -64'sd130592) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=0 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd130592); $finish(1); end
        if (out2_cl20_7mult !== 64'sd1222588) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=0 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd1222588); $finish(1); end
        if (out3_cl20_7mult !== -64'sd515228) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=0 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd515228); $finish(1); end
        a0_cl20_7mult = -32'sd422; a1_cl20_7mult = 32'sd750; a2_cl20_7mult = -32'sd76; a3_cl20_7mult = -32'sd770; b0_cl20_7mult = -32'sd882; b1_cl20_7mult = -32'sd614; b2_cl20_7mult = -32'sd670; b3_cl20_7mult = -32'sd316;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd280696) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=1 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd280696); $finish(1); end
        if (out1_cl20_7mult !== 64'sd89492) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=1 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd89492); $finish(1); end
        if (out2_cl20_7mult !== -64'sd360008) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=1 k=2 got=%0d exp=%0d", out2_cl20_7mult, -64'sd360008); $finish(1); end
        if (out3_cl20_7mult !== 64'sd263328) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=1 k=3 got=%0d exp=%0d", out3_cl20_7mult, 64'sd263328); $finish(1); end
        a0_cl20_7mult = -32'sd448; a1_cl20_7mult = -32'sd8; a2_cl20_7mult = 32'sd130; a3_cl20_7mult = 32'sd798; b0_cl20_7mult = -32'sd522; b1_cl20_7mult = -32'sd988; b2_cl20_7mult = 32'sd44; b3_cl20_7mult = -32'sd546;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== 64'sd683188) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=2 k=0 got=%0d exp=%0d", out0_cl20_7mult, 64'sd683188); $finish(1); end
        if (out1_cl20_7mult !== 64'sd552892) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=2 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd552892); $finish(1); end
        if (out2_cl20_7mult !== 64'sd705220) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=2 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd705220); $finish(1); end
        if (out3_cl20_7mult !== -64'sd43860) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=2 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd43860); $finish(1); end
        a0_cl20_7mult = 32'sd786; a1_cl20_7mult = 32'sd588; a2_cl20_7mult = -32'sd712; a3_cl20_7mult = -32'sd172; b0_cl20_7mult = -32'sd332; b1_cl20_7mult = -32'sd834; b2_cl20_7mult = 32'sd534; b3_cl20_7mult = -32'sd216;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd1168704) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=3 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd1168704); $finish(1); end
        if (out1_cl20_7mult !== -64'sd1096380) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=3 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd1096380); $finish(1); end
        if (out2_cl20_7mult !== 64'sd385652) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=3 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd385652); $finish(1); end
        if (out3_cl20_7mult !== -64'sd392488) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=3 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd392488); $finish(1); end
        a0_cl20_7mult = -32'sd62; a1_cl20_7mult = -32'sd322; a2_cl20_7mult = -32'sd484; a3_cl20_7mult = -32'sd956; b0_cl20_7mult = -32'sd884; b1_cl20_7mult = 32'sd782; b2_cl20_7mult = -32'sd82; b3_cl20_7mult = -32'sd954;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd1069332) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=4 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd1069332); $finish(1); end
        if (out1_cl20_7mult !== -64'sd147180) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=4 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd147180); $finish(1); end
        if (out2_cl20_7mult !== 64'sd1487720) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=4 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd1487720); $finish(1); end
        if (out3_cl20_7mult !== 64'sd1309144) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=4 k=3 got=%0d exp=%0d", out3_cl20_7mult, 64'sd1309144); $finish(1); end
        a0_cl20_7mult = -32'sd194; a1_cl20_7mult = 32'sd672; a2_cl20_7mult = 32'sd832; a3_cl20_7mult = -32'sd80; b0_cl20_7mult = 32'sd784; b1_cl20_7mult = -32'sd920; b2_cl20_7mult = -32'sd996; b3_cl20_7mult = 32'sd626;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd1548928) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=5 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd1548928); $finish(1); end
        if (out1_cl20_7mult !== 64'sd264176) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=5 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd264176); $finish(1); end
        if (out2_cl20_7mult !== 64'sd1192584) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=5 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd1192584); $finish(1); end
        if (out3_cl20_7mult !== -64'sd88036) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=5 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd88036); $finish(1); end
        a0_cl20_7mult = -32'sd396; a1_cl20_7mult = 32'sd554; a2_cl20_7mult = -32'sd88; a3_cl20_7mult = 32'sd434; b0_cl20_7mult = 32'sd198; b1_cl20_7mult = -32'sd870; b2_cl20_7mult = 32'sd442; b3_cl20_7mult = 32'sd258;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd711256) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=6 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd711256); $finish(1); end
        if (out1_cl20_7mult !== 64'sd668744) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=6 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd668744); $finish(1); end
        if (out2_cl20_7mult !== 64'sd328056) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=6 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd328056); $finish(1); end
        if (out3_cl20_7mult !== 64'sd152072) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=6 k=3 got=%0d exp=%0d", out3_cl20_7mult, 64'sd152072); $finish(1); end
        a0_cl20_7mult = 32'sd922; a1_cl20_7mult = 32'sd974; a2_cl20_7mult = 32'sd618; a3_cl20_7mult = 32'sd544; b0_cl20_7mult = -32'sd296; b1_cl20_7mult = -32'sd572; b2_cl20_7mult = -32'sd92; b3_cl20_7mult = -32'sd830;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd435376) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=7 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd435376); $finish(1); end
        if (out1_cl20_7mult !== -64'sd352796) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=7 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd352796); $finish(1); end
        if (out2_cl20_7mult !== -64'sd765004) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=7 k=2 got=%0d exp=%0d", out2_cl20_7mult, -64'sd765004); $finish(1); end
        if (out3_cl20_7mult !== -64'sd662396) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=7 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd662396); $finish(1); end
        a0_cl20_7mult = -32'sd858; a1_cl20_7mult = 32'sd948; a2_cl20_7mult = -32'sd276; a3_cl20_7mult = 32'sd482; b0_cl20_7mult = 32'sd8; b1_cl20_7mult = 32'sd958; b2_cl20_7mult = 32'sd160; b3_cl20_7mult = 32'sd572;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== 64'sd581456) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=8 k=0 got=%0d exp=%0d", out0_cl20_7mult, 64'sd581456); $finish(1); end
        if (out1_cl20_7mult !== -64'sd579388) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=8 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd579388); $finish(1); end
        if (out2_cl20_7mult !== -64'sd58988) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=8 k=2 got=%0d exp=%0d", out2_cl20_7mult, -64'sd58988); $finish(1); end
        if (out3_cl20_7mult !== -64'sd70832) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=8 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd70832); $finish(1); end
        a0_cl20_7mult = 32'sd556; a1_cl20_7mult = -32'sd734; a2_cl20_7mult = 32'sd420; a3_cl20_7mult = -32'sd762; b0_cl20_7mult = -32'sd412; b1_cl20_7mult = -32'sd556; b2_cl20_7mult = -32'sd162; b3_cl20_7mult = 32'sd252;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== 64'sd303016) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=9 k=0 got=%0d exp=%0d", out0_cl20_7mult, 64'sd303016); $finish(1); end
        if (out1_cl20_7mult !== 64'sd10876) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=9 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd10876); $finish(1); end
        if (out2_cl20_7mult !== -64'sd871752) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=9 k=2 got=%0d exp=%0d", out2_cl20_7mult, -64'sd871752); $finish(1); end
        if (out3_cl20_7mult !== 64'sd806484) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=9 k=3 got=%0d exp=%0d", out3_cl20_7mult, 64'sd806484); $finish(1); end
        a0_cl20_7mult = 32'sd976; a1_cl20_7mult = 32'sd402; a2_cl20_7mult = -32'sd944; a3_cl20_7mult = 32'sd540; b0_cl20_7mult = -32'sd200; b1_cl20_7mult = -32'sd190; b2_cl20_7mult = -32'sd352; b3_cl20_7mult = -32'sd298;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== 64'sd221628) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=10 k=0 got=%0d exp=%0d", out0_cl20_7mult, 64'sd221628); $finish(1); end
        if (out1_cl20_7mult !== -64'sd737232) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=10 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd737232); $finish(1); end
        if (out2_cl20_7mult !== -64'sd171948) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=10 k=2 got=%0d exp=%0d", out2_cl20_7mult, -64'sd171948); $finish(1); end
        if (out3_cl20_7mult !== -64'sd719712) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=10 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd719712); $finish(1); end
        a0_cl20_7mult = 32'sd226; a1_cl20_7mult = 32'sd804; a2_cl20_7mult = -32'sd82; a3_cl20_7mult = -32'sd816; b0_cl20_7mult = 32'sd648; b1_cl20_7mult = -32'sd590; b2_cl20_7mult = 32'sd300; b3_cl20_7mult = -32'sd352;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd639744) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=11 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd639744); $finish(1); end
        if (out1_cl20_7mult !== 64'sd113988) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=11 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd113988); $finish(1); end
        if (out2_cl20_7mult !== -64'sd749784) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=11 k=2 got=%0d exp=%0d", out2_cl20_7mult, -64'sd749784); $finish(1); end
        if (out3_cl20_7mult !== -64'sd415500) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=11 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd415500); $finish(1); end
        a0_cl20_7mult = -32'sd958; a1_cl20_7mult = 32'sd616; a2_cl20_7mult = -32'sd544; a3_cl20_7mult = -32'sd74; b0_cl20_7mult = 32'sd102; b1_cl20_7mult = 32'sd708; b2_cl20_7mult = -32'sd556; b3_cl20_7mult = 32'sd834;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== 64'sd702592) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=12 k=0 got=%0d exp=%0d", out0_cl20_7mult, 64'sd702592); $finish(1); end
        if (out1_cl20_7mult !== -64'sd120592) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=12 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd120592); $finish(1); end
        if (out2_cl20_7mult !== 64'sd1043296) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=12 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd1043296); $finish(1); end
        if (out3_cl20_7mult !== -64'sd763864) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=12 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd763864); $finish(1); end
        a0_cl20_7mult = 32'sd476; a1_cl20_7mult = -32'sd436; a2_cl20_7mult = 32'sd914; a3_cl20_7mult = -32'sd376; b0_cl20_7mult = 32'sd280; b1_cl20_7mult = -32'sd766; b2_cl20_7mult = 32'sd886; b3_cl20_7mult = -32'sd718;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== 64'sd1007092) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=13 k=0 got=%0d exp=%0d", out0_cl20_7mult, 64'sd1007092); $finish(1); end
        if (out1_cl20_7mult !== -64'sd163580) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=13 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd163580); $finish(1); end
        if (out2_cl20_7mult !== 64'sd702688) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=13 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd702688); $finish(1); end
        if (out3_cl20_7mult !== -64'sd133220) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=13 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd133220); $finish(1); end
        a0_cl20_7mult = -32'sd628; a1_cl20_7mult = 32'sd632; a2_cl20_7mult = -32'sd96; a3_cl20_7mult = -32'sd492; b0_cl20_7mult = 32'sd368; b1_cl20_7mult = -32'sd834; b2_cl20_7mult = 32'sd496; b3_cl20_7mult = 32'sd764;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd429920) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=14 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd429920); $finish(1); end
        if (out1_cl20_7mult !== 64'sd585640) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=14 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd585640); $finish(1); end
        if (out2_cl20_7mult !== -64'sd274296) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=14 k=2 got=%0d exp=%0d", out2_cl20_7mult, -64'sd274296); $finish(1); end
        if (out3_cl20_7mult !== -64'sd427440) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=14 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd427440); $finish(1); end
        a0_cl20_7mult = 32'sd934; a1_cl20_7mult = -32'sd394; a2_cl20_7mult = 32'sd412; a3_cl20_7mult = 32'sd624; b0_cl20_7mult = -32'sd142; b1_cl20_7mult = -32'sd874; b2_cl20_7mult = -32'sd758; b3_cl20_7mult = 32'sd356;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd322712) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=15 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd322712); $finish(1); end
        if (out1_cl20_7mult !== -64'sd1380032) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=15 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd1380032); $finish(1); end
        if (out2_cl20_7mult !== -64'sd361364) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=15 k=2 got=%0d exp=%0d", out2_cl20_7mult, -64'sd361364); $finish(1); end
        if (out3_cl20_7mult !== 64'sd902636) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=15 k=3 got=%0d exp=%0d", out3_cl20_7mult, 64'sd902636); $finish(1); end
        a0_cl20_7mult = -32'sd698; a1_cl20_7mult = -32'sd846; a2_cl20_7mult = -32'sd434; a3_cl20_7mult = -32'sd110; b0_cl20_7mult = 32'sd578; b1_cl20_7mult = -32'sd242; b2_cl20_7mult = 32'sd14; b3_cl20_7mult = -32'sd490;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd258688) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=16 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd258688); $finish(1); end
        if (out1_cl20_7mult !== -64'sd534272) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=16 k=1 got=%0d exp=%0d", out1_cl20_7mult, -64'sd534272); $finish(1); end
        if (out2_cl20_7mult !== 64'sd127296) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=16 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd127296); $finish(1); end
        if (out3_cl20_7mult !== 64'sd161568) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=16 k=3 got=%0d exp=%0d", out3_cl20_7mult, 64'sd161568); $finish(1); end
        a0_cl20_7mult = 32'sd556; a1_cl20_7mult = -32'sd410; a2_cl20_7mult = -32'sd542; a3_cl20_7mult = -32'sd544; b0_cl20_7mult = -32'sd364; b1_cl20_7mult = 32'sd424; b2_cl20_7mult = -32'sd758; b3_cl20_7mult = -32'sd726;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd360332) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=17 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd360332); $finish(1); end
        if (out1_cl20_7mult !== 64'sd403844) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=17 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd403844); $finish(1); end
        if (out2_cl20_7mult !== 64'sd304156) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=17 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd304156); $finish(1); end
        if (out3_cl20_7mult !== 64'sd334948) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=17 k=3 got=%0d exp=%0d", out3_cl20_7mult, 64'sd334948); $finish(1); end
        a0_cl20_7mult = 32'sd612; a1_cl20_7mult = 32'sd240; a2_cl20_7mult = 32'sd304; a3_cl20_7mult = -32'sd682; b0_cl20_7mult = -32'sd658; b1_cl20_7mult = 32'sd934; b2_cl20_7mult = -32'sd352; b3_cl20_7mult = 32'sd184;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== -64'sd160056) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=18 k=0 got=%0d exp=%0d", out0_cl20_7mult, -64'sd160056); $finish(1); end
        if (out1_cl20_7mult !== 64'sd597816) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=18 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd597816); $finish(1); end
        if (out2_cl20_7mult !== 64'sd265692) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=18 k=2 got=%0d exp=%0d", out2_cl20_7mult, 64'sd265692); $finish(1); end
        if (out3_cl20_7mult !== 64'sd192948) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=18 k=3 got=%0d exp=%0d", out3_cl20_7mult, 64'sd192948); $finish(1); end
        a0_cl20_7mult = -32'sd608; a1_cl20_7mult = 32'sd26; a2_cl20_7mult = 32'sd248; a3_cl20_7mult = 32'sd258; b0_cl20_7mult = -32'sd370; b1_cl20_7mult = -32'sd180; b2_cl20_7mult = 32'sd448; b3_cl20_7mult = 32'sd488;
        @(posedge clk); #1;
        if (out0_cl20_7mult !== 64'sd205480) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=19 k=0 got=%0d exp=%0d", out0_cl20_7mult, 64'sd205480); $finish(1); end
        if (out1_cl20_7mult !== 64'sd94380) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=19 k=1 got=%0d exp=%0d", out1_cl20_7mult, 64'sd94380); $finish(1); end
        if (out2_cl20_7mult !== -64'sd305016) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=19 k=2 got=%0d exp=%0d", out2_cl20_7mult, -64'sd305016); $finish(1); end
        if (out3_cl20_7mult !== -64'sd335876) begin $display("RTL_MISMATCH kernel=cl20_7mult trial=19 k=3 got=%0d exp=%0d", out3_cl20_7mult, -64'sd335876); $finish(1); end
        a0_sym2_matmul_6mult = -32'sd80; a1_sym2_matmul_6mult = -32'sd64; a2_sym2_matmul_6mult = 32'sd64; b0_sym2_matmul_6mult = 32'sd302; b1_sym2_matmul_6mult = -32'sd680; b2_sym2_matmul_6mult = -32'sd718;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== 64'sd19360) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=0 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, 64'sd19360); $finish(1); end
        if (out1_sym2_matmul_6mult !== 64'sd100352) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=0 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, 64'sd100352); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd62848) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=0 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd62848); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd2432) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=0 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd2432); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd378; a1_sym2_matmul_6mult = 32'sd496; a2_sym2_matmul_6mult = 32'sd390; b0_sym2_matmul_6mult = 32'sd16; b1_sym2_matmul_6mult = 32'sd446; b2_sym2_matmul_6mult = -32'sd648;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== 64'sd227264) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=1 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, 64'sd227264); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd152820) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=1 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd152820); $finish(1); end
        if (out2_sym2_matmul_6mult !== 64'sd181876) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=1 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, 64'sd181876); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd31504) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=1 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd31504); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd274; a1_sym2_matmul_6mult = -32'sd206; a2_sym2_matmul_6mult = 32'sd130; b0_sym2_matmul_6mult = 32'sd112; b1_sym2_matmul_6mult = 32'sd404; b2_sym2_matmul_6mult = -32'sd956;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd52536) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=2 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd52536); $finish(1); end
        if (out1_sym2_matmul_6mult !== 64'sd307632) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=2 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, 64'sd307632); $finish(1); end
        if (out2_sym2_matmul_6mult !== 64'sd29448) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=2 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, 64'sd29448); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd207504) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=2 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd207504); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd382; a1_sym2_matmul_6mult = 32'sd812; a2_sym2_matmul_6mult = -32'sd16; b0_sym2_matmul_6mult = 32'sd86; b1_sym2_matmul_6mult = -32'sd434; b2_sym2_matmul_6mult = -32'sd402;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd319556) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=3 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd319556); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd492212) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=3 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd492212); $finish(1); end
        if (out2_sym2_matmul_6mult !== 64'sd76776) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=3 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, 64'sd76776); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd345976) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=3 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd345976); $finish(1); end
        a0_sym2_matmul_6mult = -32'sd24; a1_sym2_matmul_6mult = 32'sd290; a2_sym2_matmul_6mult = -32'sd466; b0_sym2_matmul_6mult = -32'sd958; b1_sym2_matmul_6mult = 32'sd300; b2_sym2_matmul_6mult = -32'sd654;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== 64'sd109992) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=4 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, 64'sd109992); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd196860) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=4 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd196860); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd417620) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=4 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd417620); $finish(1); end
        if (out3_sym2_matmul_6mult !== 64'sd391764) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=4 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, 64'sd391764); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd374; a1_sym2_matmul_6mult = 32'sd204; a2_sym2_matmul_6mult = 32'sd688; b0_sym2_matmul_6mult = -32'sd736; b1_sym2_matmul_6mult = -32'sd512; b2_sym2_matmul_6mult = 32'sd942;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd379712) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=5 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd379712); $finish(1); end
        if (out1_sym2_matmul_6mult !== 64'sd680) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=5 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, 64'sd680); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd502400) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=5 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd502400); $finish(1); end
        if (out3_sym2_matmul_6mult !== 64'sd543648) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=5 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, 64'sd543648); $finish(1); end
        a0_sym2_matmul_6mult = -32'sd956; a1_sym2_matmul_6mult = 32'sd820; a2_sym2_matmul_6mult = -32'sd906; b0_sym2_matmul_6mult = -32'sd212; b1_sym2_matmul_6mult = -32'sd582; b2_sym2_matmul_6mult = -32'sd724;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd274568) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=6 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd274568); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd37288) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=6 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd37288); $finish(1); end
        if (out2_sym2_matmul_6mult !== 64'sd353452) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=6 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, 64'sd353452); $finish(1); end
        if (out3_sym2_matmul_6mult !== 64'sd178704) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=6 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, 64'sd178704); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd926; a1_sym2_matmul_6mult = 32'sd896; a2_sym2_matmul_6mult = 32'sd300; b0_sym2_matmul_6mult = 32'sd16; b1_sym2_matmul_6mult = -32'sd286; b2_sym2_matmul_6mult = 32'sd340;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd241440) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=7 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd241440); $finish(1); end
        if (out1_sym2_matmul_6mult !== 64'sd39804) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=7 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, 64'sd39804); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd71464) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=7 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd71464); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd154256) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=7 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd154256); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd132; a1_sym2_matmul_6mult = 32'sd66; a2_sym2_matmul_6mult = -32'sd8; b0_sym2_matmul_6mult = -32'sd448; b1_sym2_matmul_6mult = -32'sd232; b2_sym2_matmul_6mult = -32'sd444;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd74448) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=8 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd74448); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd59928) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=8 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd59928); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd27712) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=8 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd27712); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd11760) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=8 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd11760); $finish(1); end
        a0_sym2_matmul_6mult = -32'sd678; a1_sym2_matmul_6mult = -32'sd168; a2_sym2_matmul_6mult = 32'sd552; b0_sym2_matmul_6mult = -32'sd498; b1_sym2_matmul_6mult = -32'sd334; b2_sym2_matmul_6mult = 32'sd20;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== 64'sd393756) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=9 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, 64'sd393756); $finish(1); end
        if (out1_sym2_matmul_6mult !== 64'sd223092) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=9 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, 64'sd223092); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd100704) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=9 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd100704); $finish(1); end
        if (out3_sym2_matmul_6mult !== 64'sd67152) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=9 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, 64'sd67152); $finish(1); end
        a0_sym2_matmul_6mult = -32'sd502; a1_sym2_matmul_6mult = -32'sd432; a2_sym2_matmul_6mult = 32'sd120; b0_sym2_matmul_6mult = 32'sd60; b1_sym2_matmul_6mult = -32'sd52; b2_sym2_matmul_6mult = -32'sd620;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd7656) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=10 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd7656); $finish(1); end
        if (out1_sym2_matmul_6mult !== 64'sd293944) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=10 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, 64'sd293944); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd32160) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=10 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd32160); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd51936) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=10 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd51936); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd858; a1_sym2_matmul_6mult = -32'sd544; a2_sym2_matmul_6mult = 32'sd970; b0_sym2_matmul_6mult = 32'sd428; b1_sym2_matmul_6mult = -32'sd218; b2_sym2_matmul_6mult = 32'sd222;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== 64'sd485816) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=11 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, 64'sd485816); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd307812) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=11 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd307812); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd444292) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=11 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd444292); $finish(1); end
        if (out3_sym2_matmul_6mult !== 64'sd333932) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=11 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, 64'sd333932); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd548; a1_sym2_matmul_6mult = 32'sd738; a2_sym2_matmul_6mult = 32'sd392; b0_sym2_matmul_6mult = -32'sd114; b1_sym2_matmul_6mult = -32'sd80; b2_sym2_matmul_6mult = 32'sd206;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd121512) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=12 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd121512); $finish(1); end
        if (out1_sym2_matmul_6mult !== 64'sd108188) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=12 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, 64'sd108188); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd115492) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=12 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd115492); $finish(1); end
        if (out3_sym2_matmul_6mult !== 64'sd21712) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=12 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, 64'sd21712); $finish(1); end
        a0_sym2_matmul_6mult = -32'sd552; a1_sym2_matmul_6mult = 32'sd964; a2_sym2_matmul_6mult = -32'sd532; b0_sym2_matmul_6mult = 32'sd224; b1_sym2_matmul_6mult = -32'sd530; b2_sym2_matmul_6mult = -32'sd840;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd634568) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=13 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd634568); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd517200) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=13 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd517200); $finish(1); end
        if (out2_sym2_matmul_6mult !== 64'sd497896) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=13 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, 64'sd497896); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd64040) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=13 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd64040); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd74; a1_sym2_matmul_6mult = 32'sd300; a2_sym2_matmul_6mult = 32'sd846; b0_sym2_matmul_6mult = 32'sd970; b1_sym2_matmul_6mult = 32'sd36; b2_sym2_matmul_6mult = -32'sd296;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== 64'sd82580) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=14 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, 64'sd82580); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd86136) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=14 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd86136); $finish(1); end
        if (out2_sym2_matmul_6mult !== 64'sd321456) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=14 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, 64'sd321456); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd239616) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=14 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd239616); $finish(1); end
        a0_sym2_matmul_6mult = -32'sd40; a1_sym2_matmul_6mult = 32'sd696; a2_sym2_matmul_6mult = -32'sd954; b0_sym2_matmul_6mult = -32'sd368; b1_sym2_matmul_6mult = -32'sd42; b2_sym2_matmul_6mult = -32'sd236;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd14512) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=15 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd14512); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd162576) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=15 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd162576); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd216060) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=15 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd216060); $finish(1); end
        if (out3_sym2_matmul_6mult !== 64'sd195912) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=15 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, 64'sd195912); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd380; a1_sym2_matmul_6mult = -32'sd782; a2_sym2_matmul_6mult = -32'sd382; b0_sym2_matmul_6mult = 32'sd234; b1_sym2_matmul_6mult = 32'sd664; b2_sym2_matmul_6mult = 32'sd918;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd430328) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=16 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd430328); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd465556) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=16 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd465556); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd436636) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=16 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd436636); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd869924) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=16 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd869924); $finish(1); end
        a0_sym2_matmul_6mult = -32'sd970; a1_sym2_matmul_6mult = -32'sd694; a2_sym2_matmul_6mult = -32'sd690; b0_sym2_matmul_6mult = 32'sd964; b1_sym2_matmul_6mult = -32'sd490; b2_sym2_matmul_6mult = 32'sd572;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd595020) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=17 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd595020); $finish(1); end
        if (out1_sym2_matmul_6mult !== 64'sd78332) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=17 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, 64'sd78332); $finish(1); end
        if (out2_sym2_matmul_6mult !== -64'sd330916) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=17 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, -64'sd330916); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd54620) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=17 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd54620); $finish(1); end
        a0_sym2_matmul_6mult = 32'sd712; a1_sym2_matmul_6mult = -32'sd804; a2_sym2_matmul_6mult = 32'sd524; b0_sym2_matmul_6mult = -32'sd902; b1_sym2_matmul_6mult = -32'sd806; b2_sym2_matmul_6mult = -32'sd214;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== 64'sd5800) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=18 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, 64'sd5800); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd401816) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=18 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd401816); $finish(1); end
        if (out2_sym2_matmul_6mult !== 64'sd302864) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=18 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, 64'sd302864); $finish(1); end
        if (out3_sym2_matmul_6mult !== 64'sd535888) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=18 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, 64'sd535888); $finish(1); end
        a0_sym2_matmul_6mult = -32'sd964; a1_sym2_matmul_6mult = 32'sd394; a2_sym2_matmul_6mult = 32'sd686; b0_sym2_matmul_6mult = 32'sd614; b1_sym2_matmul_6mult = 32'sd252; b2_sym2_matmul_6mult = -32'sd834;
        @(posedge clk); #1;
        if (out0_sym2_matmul_6mult !== -64'sd492608) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=19 k=0 got=%0d exp=%0d", out0_sym2_matmul_6mult, -64'sd492608); $finish(1); end
        if (out1_sym2_matmul_6mult !== -64'sd571524) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=19 k=1 got=%0d exp=%0d", out1_sym2_matmul_6mult, -64'sd571524); $finish(1); end
        if (out2_sym2_matmul_6mult !== 64'sd414788) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=19 k=2 got=%0d exp=%0d", out2_sym2_matmul_6mult, 64'sd414788); $finish(1); end
        if (out3_sym2_matmul_6mult !== -64'sd472836) begin $display("RTL_MISMATCH kernel=sym2_matmul_6mult trial=19 k=3 got=%0d exp=%0d", out3_sym2_matmul_6mult, -64'sd472836); $finish(1); end
        a0_so3_cross_5mult = 32'sd369; a1_so3_cross_5mult = -32'sd175; a2_so3_cross_5mult = 32'sd123; b0_so3_cross_5mult = -32'sd186; b1_so3_cross_5mult = -32'sd272; b2_so3_cross_5mult = -32'sd325;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd90331) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=0 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd90331); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd97047) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=0 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd97047); $finish(1); end
        if (out2_so3_cross_5mult !== -64'sd132918) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=0 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, -64'sd132918); $finish(1); end
        a0_so3_cross_5mult = 32'sd379; a1_so3_cross_5mult = 32'sd452; a2_so3_cross_5mult = 32'sd273; b0_so3_cross_5mult = -32'sd30; b1_so3_cross_5mult = 32'sd294; b2_so3_cross_5mult = -32'sd8;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd83878) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=1 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd83878); $finish(1); end
        if (out1_so3_cross_5mult !== -64'sd5158) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=1 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, -64'sd5158); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd124986) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=1 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd124986); $finish(1); end
        a0_so3_cross_5mult = -32'sd412; a1_so3_cross_5mult = -32'sd229; a2_so3_cross_5mult = -32'sd146; b0_so3_cross_5mult = 32'sd248; b1_so3_cross_5mult = 32'sd55; b2_so3_cross_5mult = 32'sd433;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd91127) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=2 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd91127); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd142188) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=2 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd142188); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd34132) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=2 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd34132); $finish(1); end
        a0_so3_cross_5mult = 32'sd50; a1_so3_cross_5mult = 32'sd174; a2_so3_cross_5mult = 32'sd153; b0_so3_cross_5mult = 32'sd395; b1_so3_cross_5mult = 32'sd69; b2_so3_cross_5mult = -32'sd219;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd48663) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=3 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd48663); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd71385) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=3 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd71385); $finish(1); end
        if (out2_so3_cross_5mult !== -64'sd65280) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=3 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, -64'sd65280); $finish(1); end
        a0_so3_cross_5mult = 32'sd236; a1_so3_cross_5mult = 32'sd118; a2_so3_cross_5mult = 32'sd212; b0_so3_cross_5mult = -32'sd260; b1_so3_cross_5mult = -32'sd315; b2_so3_cross_5mult = -32'sd447;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd14034) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=4 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd14034); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd50372) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=4 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd50372); $finish(1); end
        if (out2_so3_cross_5mult !== -64'sd43660) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=4 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, -64'sd43660); $finish(1); end
        a0_so3_cross_5mult = -32'sd197; a1_so3_cross_5mult = 32'sd398; a2_so3_cross_5mult = 32'sd267; b0_so3_cross_5mult = -32'sd4; b1_so3_cross_5mult = -32'sd441; b2_so3_cross_5mult = 32'sd474;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd306399) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=5 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd306399); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd92310) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=5 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd92310); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd88469) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=5 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd88469); $finish(1); end
        a0_so3_cross_5mult = 32'sd447; a1_so3_cross_5mult = -32'sd448; a2_so3_cross_5mult = -32'sd175; b0_so3_cross_5mult = 32'sd96; b1_so3_cross_5mult = 32'sd327; b2_so3_cross_5mult = 32'sd367;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd107191) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=6 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd107191); $finish(1); end
        if (out1_so3_cross_5mult !== -64'sd180849) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=6 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, -64'sd180849); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd189177) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=6 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd189177); $finish(1); end
        a0_so3_cross_5mult = 32'sd236; a1_so3_cross_5mult = -32'sd13; a2_so3_cross_5mult = -32'sd391; b0_so3_cross_5mult = 32'sd313; b1_so3_cross_5mult = -32'sd446; b2_so3_cross_5mult = -32'sd77;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd173385) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=7 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd173385); $finish(1); end
        if (out1_so3_cross_5mult !== -64'sd104211) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=7 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, -64'sd104211); $finish(1); end
        if (out2_so3_cross_5mult !== -64'sd101187) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=7 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, -64'sd101187); $finish(1); end
        a0_so3_cross_5mult = 32'sd244; a1_so3_cross_5mult = 32'sd12; a2_so3_cross_5mult = -32'sd415; b0_so3_cross_5mult = 32'sd449; b1_so3_cross_5mult = 32'sd323; b2_so3_cross_5mult = -32'sd408;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd129149) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=8 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd129149); $finish(1); end
        if (out1_so3_cross_5mult !== -64'sd86783) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=8 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, -64'sd86783); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd73424) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=8 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd73424); $finish(1); end
        a0_so3_cross_5mult = -32'sd285; a1_so3_cross_5mult = 32'sd484; a2_so3_cross_5mult = -32'sd423; b0_so3_cross_5mult = 32'sd239; b1_so3_cross_5mult = -32'sd193; b2_so3_cross_5mult = -32'sd131;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd145043) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=9 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd145043); $finish(1); end
        if (out1_so3_cross_5mult !== -64'sd138432) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=9 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, -64'sd138432); $finish(1); end
        if (out2_so3_cross_5mult !== -64'sd60671) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=9 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, -64'sd60671); $finish(1); end
        a0_so3_cross_5mult = 32'sd4; a1_so3_cross_5mult = 32'sd244; a2_so3_cross_5mult = -32'sd160; b0_so3_cross_5mult = -32'sd463; b1_so3_cross_5mult = 32'sd114; b2_so3_cross_5mult = -32'sd61;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd3356) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=10 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd3356); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd74324) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=10 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd74324); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd113428) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=10 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd113428); $finish(1); end
        a0_so3_cross_5mult = 32'sd229; a1_so3_cross_5mult = -32'sd480; a2_so3_cross_5mult = 32'sd363; b0_so3_cross_5mult = -32'sd266; b1_so3_cross_5mult = 32'sd251; b2_so3_cross_5mult = 32'sd62;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd120873) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=11 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd120873); $finish(1); end
        if (out1_so3_cross_5mult !== -64'sd110756) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=11 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, -64'sd110756); $finish(1); end
        if (out2_so3_cross_5mult !== -64'sd70201) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=11 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, -64'sd70201); $finish(1); end
        a0_so3_cross_5mult = 32'sd474; a1_so3_cross_5mult = 32'sd280; a2_so3_cross_5mult = -32'sd230; b0_so3_cross_5mult = -32'sd392; b1_so3_cross_5mult = 32'sd475; b2_so3_cross_5mult = -32'sd136;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd71170) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=12 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd71170); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd154624) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=12 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd154624); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd334910) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=12 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd334910); $finish(1); end
        a0_so3_cross_5mult = -32'sd265; a1_so3_cross_5mult = 32'sd99; a2_so3_cross_5mult = -32'sd405; b0_so3_cross_5mult = -32'sd481; b1_so3_cross_5mult = -32'sd132; b2_so3_cross_5mult = 32'sd393;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd14553) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=13 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd14553); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd298950) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=13 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd298950); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd82599) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=13 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd82599); $finish(1); end
        a0_so3_cross_5mult = -32'sd463; a1_so3_cross_5mult = 32'sd213; a2_so3_cross_5mult = 32'sd344; b0_so3_cross_5mult = 32'sd249; b1_so3_cross_5mult = -32'sd391; b2_so3_cross_5mult = 32'sd269;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd191801) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=14 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd191801); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd210203) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=14 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd210203); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd127996) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=14 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd127996); $finish(1); end
        a0_so3_cross_5mult = 32'sd325; a1_so3_cross_5mult = -32'sd315; a2_so3_cross_5mult = 32'sd92; b0_so3_cross_5mult = -32'sd200; b1_so3_cross_5mult = 32'sd270; b2_so3_cross_5mult = 32'sd413;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd154935) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=15 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd154935); $finish(1); end
        if (out1_so3_cross_5mult !== -64'sd152625) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=15 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, -64'sd152625); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd24750) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=15 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd24750); $finish(1); end
        a0_so3_cross_5mult = -32'sd354; a1_so3_cross_5mult = -32'sd490; a2_so3_cross_5mult = -32'sd464; b0_so3_cross_5mult = 32'sd301; b1_so3_cross_5mult = 32'sd25; b2_so3_cross_5mult = -32'sd75;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd48350) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=16 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd48350); $finish(1); end
        if (out1_so3_cross_5mult !== -64'sd166214) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=16 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, -64'sd166214); $finish(1); end
        if (out2_so3_cross_5mult !== 64'sd138640) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=16 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, 64'sd138640); $finish(1); end
        a0_so3_cross_5mult = -32'sd422; a1_so3_cross_5mult = 32'sd215; a2_so3_cross_5mult = -32'sd213; b0_so3_cross_5mult = 32'sd422; b1_so3_cross_5mult = 32'sd308; b2_so3_cross_5mult = 32'sd441;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd160419) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=17 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd160419); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd96216) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=17 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd96216); $finish(1); end
        if (out2_so3_cross_5mult !== -64'sd220706) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=17 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, -64'sd220706); $finish(1); end
        a0_so3_cross_5mult = -32'sd30; a1_so3_cross_5mult = -32'sd322; a2_so3_cross_5mult = -32'sd376; b0_so3_cross_5mult = -32'sd359; b1_so3_cross_5mult = -32'sd92; b2_so3_cross_5mult = -32'sd96;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== -64'sd3680) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=18 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, -64'sd3680); $finish(1); end
        if (out1_so3_cross_5mult !== 64'sd132104) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=18 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, 64'sd132104); $finish(1); end
        if (out2_so3_cross_5mult !== -64'sd112838) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=18 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, -64'sd112838); $finish(1); end
        a0_so3_cross_5mult = 32'sd296; a1_so3_cross_5mult = 32'sd254; a2_so3_cross_5mult = 32'sd414; b0_so3_cross_5mult = 32'sd209; b1_so3_cross_5mult = -32'sd232; b2_so3_cross_5mult = 32'sd375;
        @(posedge clk); #1;
        if (out0_so3_cross_5mult !== 64'sd191298) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=19 k=0 got=%0d exp=%0d", out0_so3_cross_5mult, 64'sd191298); $finish(1); end
        if (out1_so3_cross_5mult !== -64'sd24474) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=19 k=1 got=%0d exp=%0d", out1_so3_cross_5mult, -64'sd24474); $finish(1); end
        if (out2_so3_cross_5mult !== -64'sd121758) begin $display("RTL_MISMATCH kernel=so3_cross_5mult trial=19 k=2 got=%0d exp=%0d", out2_so3_cross_5mult, -64'sd121758); $finish(1); end
        a0_winograd_f23_4mult = -32'sd868; a1_winograd_f23_4mult = -32'sd388; a2_winograd_f23_4mult = -32'sd920; b0_winograd_f23_4mult = 32'sd302; b1_winograd_f23_4mult = 32'sd962; b2_winograd_f23_4mult = 32'sd458; b3_winograd_f23_4mult = -32'sd838;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd1056752) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=0 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd1056752); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd241760) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=0 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd241760); $finish(1); end
        a0_winograd_f23_4mult = 32'sd108; a1_winograd_f23_4mult = 32'sd284; a2_winograd_f23_4mult = 32'sd910; b0_winograd_f23_4mult = 32'sd752; b1_winograd_f23_4mult = 32'sd242; b2_winograd_f23_4mult = 32'sd174; b3_winograd_f23_4mult = -32'sd226;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== 64'sd308284) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=1 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, 64'sd308284); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd130108) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=1 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd130108); $finish(1); end
        a0_winograd_f23_4mult = -32'sd454; a1_winograd_f23_4mult = 32'sd94; a2_winograd_f23_4mult = 32'sd128; b0_winograd_f23_4mult = -32'sd556; b1_winograd_f23_4mult = 32'sd274; b2_winograd_f23_4mult = -32'sd756; b3_winograd_f23_4mult = 32'sd622;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== 64'sd181412) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=2 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, 64'sd181412); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd115844) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=2 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd115844); $finish(1); end
        a0_winograd_f23_4mult = -32'sd26; a1_winograd_f23_4mult = 32'sd766; a2_winograd_f23_4mult = -32'sd336; b0_winograd_f23_4mult = -32'sd954; b1_winograd_f23_4mult = -32'sd306; b2_winograd_f23_4mult = -32'sd580; b3_winograd_f23_4mult = -32'sd368;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd14712) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=3 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd14712); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd312676) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=3 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd312676); $finish(1); end
        a0_winograd_f23_4mult = -32'sd898; a1_winograd_f23_4mult = 32'sd348; a2_winograd_f23_4mult = 32'sd342; b0_winograd_f23_4mult = 32'sd322; b1_winograd_f23_4mult = 32'sd184; b2_winograd_f23_4mult = 32'sd0; b3_winograd_f23_4mult = -32'sd470;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd225124) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=4 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd225124); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd325972) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=4 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd325972); $finish(1); end
        a0_winograd_f23_4mult = 32'sd388; a1_winograd_f23_4mult = -32'sd300; a2_winograd_f23_4mult = -32'sd856; b0_winograd_f23_4mult = -32'sd746; b1_winograd_f23_4mult = -32'sd260; b2_winograd_f23_4mult = -32'sd752; b3_winograd_f23_4mult = -32'sd886;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== 64'sd432264) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=5 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, 64'sd432264); $finish(1); end
        if (out1_winograd_f23_4mult !== 64'sd883136) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=5 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, 64'sd883136); $finish(1); end
        a0_winograd_f23_4mult = -32'sd518; a1_winograd_f23_4mult = 32'sd900; a2_winograd_f23_4mult = -32'sd840; b0_winograd_f23_4mult = -32'sd636; b1_winograd_f23_4mult = 32'sd866; b2_winograd_f23_4mult = 32'sd688; b3_winograd_f23_4mult = -32'sd868;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== 64'sd530928) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=6 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, 64'sd530928); $finish(1); end
        if (out1_winograd_f23_4mult !== 64'sd899732) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=6 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, 64'sd899732); $finish(1); end
        a0_winograd_f23_4mult = 32'sd316; a1_winograd_f23_4mult = -32'sd816; a2_winograd_f23_4mult = -32'sd146; b0_winograd_f23_4mult = -32'sd938; b1_winograd_f23_4mult = 32'sd164; b2_winograd_f23_4mult = 32'sd216; b3_winograd_f23_4mult = 32'sd812;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd461768) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=7 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd461768); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd242984) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=7 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd242984); $finish(1); end
        a0_winograd_f23_4mult = -32'sd232; a1_winograd_f23_4mult = 32'sd810; a2_winograd_f23_4mult = 32'sd670; b0_winograd_f23_4mult = -32'sd34; b1_winograd_f23_4mult = 32'sd218; b2_winograd_f23_4mult = -32'sd494; b3_winograd_f23_4mult = -32'sd408;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd146512) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=8 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd146512); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd724076) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=8 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd724076); $finish(1); end
        a0_winograd_f23_4mult = -32'sd38; a1_winograd_f23_4mult = 32'sd224; a2_winograd_f23_4mult = -32'sd222; b0_winograd_f23_4mult = -32'sd556; b1_winograd_f23_4mult = -32'sd426; b2_winograd_f23_4mult = -32'sd764; b3_winograd_f23_4mult = -32'sd522;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== 64'sd95312) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=9 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, 64'sd95312); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd39064) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=9 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd39064); $finish(1); end
        a0_winograd_f23_4mult = -32'sd988; a1_winograd_f23_4mult = -32'sd876; a2_winograd_f23_4mult = -32'sd52; b0_winograd_f23_4mult = 32'sd744; b1_winograd_f23_4mult = -32'sd140; b2_winograd_f23_4mult = 32'sd662; b3_winograd_f23_4mult = -32'sd710;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd646856) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=10 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd646856); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd404672) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=10 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd404672); $finish(1); end
        a0_winograd_f23_4mult = -32'sd224; a1_winograd_f23_4mult = 32'sd192; a2_winograd_f23_4mult = -32'sd696; b0_winograd_f23_4mult = 32'sd754; b1_winograd_f23_4mult = -32'sd566; b2_winograd_f23_4mult = -32'sd150; b3_winograd_f23_4mult = 32'sd2;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd173168) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=11 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd173168); $finish(1); end
        if (out1_winograd_f23_4mult !== 64'sd96592) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=11 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, 64'sd96592); $finish(1); end
        a0_winograd_f23_4mult = 32'sd780; a1_winograd_f23_4mult = -32'sd872; a2_winograd_f23_4mult = -32'sd720; b0_winograd_f23_4mult = 32'sd178; b1_winograd_f23_4mult = 32'sd540; b2_winograd_f23_4mult = 32'sd944; b3_winograd_f23_4mult = -32'sd434;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd1011720) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=12 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd1011720); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd89488) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=12 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd89488); $finish(1); end
        a0_winograd_f23_4mult = -32'sd866; a1_winograd_f23_4mult = -32'sd812; a2_winograd_f23_4mult = -32'sd626; b0_winograd_f23_4mult = -32'sd6; b1_winograd_f23_4mult = -32'sd176; b2_winograd_f23_4mult = 32'sd398; b3_winograd_f23_4mult = -32'sd8;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd101040) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=13 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd101040); $finish(1); end
        if (out1_winograd_f23_4mult !== -64'sd165752) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=13 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, -64'sd165752); $finish(1); end
        a0_winograd_f23_4mult = -32'sd608; a1_winograd_f23_4mult = -32'sd452; a2_winograd_f23_4mult = 32'sd818; b0_winograd_f23_4mult = -32'sd496; b1_winograd_f23_4mult = 32'sd560; b2_winograd_f23_4mult = -32'sd892; b3_winograd_f23_4mult = 32'sd370;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd681208) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=14 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd681208); $finish(1); end
        if (out1_winograd_f23_4mult !== 64'sd365364) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=14 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, 64'sd365364); $finish(1); end
        a0_winograd_f23_4mult = -32'sd852; a1_winograd_f23_4mult = 32'sd628; a2_winograd_f23_4mult = -32'sd736; b0_winograd_f23_4mult = -32'sd308; b1_winograd_f23_4mult = 32'sd284; b2_winograd_f23_4mult = 32'sd416; b3_winograd_f23_4mult = -32'sd976;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== 64'sd134592) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=15 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, 64'sd134592); $finish(1); end
        if (out1_winograd_f23_4mult !== 64'sd737616) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=15 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, 64'sd737616); $finish(1); end
        a0_winograd_f23_4mult = -32'sd764; a1_winograd_f23_4mult = 32'sd48; a2_winograd_f23_4mult = -32'sd30; b0_winograd_f23_4mult = 32'sd992; b1_winograd_f23_4mult = -32'sd914; b2_winograd_f23_4mult = -32'sd950; b3_winograd_f23_4mult = 32'sd880;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd773260) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=16 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd773260); $finish(1); end
        if (out1_winograd_f23_4mult !== 64'sd626296) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=16 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, 64'sd626296); $finish(1); end
        a0_winograd_f23_4mult = -32'sd418; a1_winograd_f23_4mult = -32'sd588; a2_winograd_f23_4mult = -32'sd116; b0_winograd_f23_4mult = 32'sd744; b1_winograd_f23_4mult = -32'sd182; b2_winograd_f23_4mult = -32'sd598; b3_winograd_f23_4mult = -32'sd520;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== -64'sd134608) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=17 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, -64'sd134608); $finish(1); end
        if (out1_winograd_f23_4mult !== 64'sd488020) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=17 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, 64'sd488020); $finish(1); end
        a0_winograd_f23_4mult = -32'sd796; a1_winograd_f23_4mult = -32'sd846; a2_winograd_f23_4mult = -32'sd776; b0_winograd_f23_4mult = 32'sd564; b1_winograd_f23_4mult = -32'sd550; b2_winograd_f23_4mult = -32'sd936; b3_winograd_f23_4mult = 32'sd158;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== 64'sd742692) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=18 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, 64'sd742692); $finish(1); end
        if (out1_winograd_f23_4mult !== 64'sd1107048) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=18 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, 64'sd1107048); $finish(1); end
        a0_winograd_f23_4mult = 32'sd180; a1_winograd_f23_4mult = -32'sd46; a2_winograd_f23_4mult = -32'sd330; b0_winograd_f23_4mult = -32'sd852; b1_winograd_f23_4mult = 32'sd668; b2_winograd_f23_4mult = -32'sd644; b3_winograd_f23_4mult = 32'sd274;
        @(posedge clk); #1;
        if (out0_winograd_f23_4mult !== 64'sd28432) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=19 k=0 got=%0d exp=%0d", out0_winograd_f23_4mult, 64'sd28432); $finish(1); end
        if (out1_winograd_f23_4mult !== 64'sd59444) begin $display("RTL_MISMATCH kernel=winograd_f23_4mult trial=19 k=1 got=%0d exp=%0d", out1_winograd_f23_4mult, 64'sd59444); $finish(1); end
        a0_winograd_f33_5mult = 32'sd2154; a1_winograd_f33_5mult = 32'sd2202; a2_winograd_f33_5mult = -32'sd2808; b0_winograd_f33_5mult = -32'sd1884; b1_winograd_f33_5mult = -32'sd24; b2_winograd_f33_5mult = 32'sd156; b3_winograd_f33_5mult = 32'sd1914; b4_winograd_f33_5mult = -32'sd2586;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd4549032) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=0 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd4549032); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd5082696) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=0 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd5082696); $finish(1); end
        if (out2_winograd_f33_5mult !== 64'sd11812140) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=0 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, 64'sd11812140); $finish(1); end
        a0_winograd_f33_5mult = 32'sd288; a1_winograd_f33_5mult = 32'sd2262; a2_winograd_f33_5mult = 32'sd72; b0_winograd_f33_5mult = -32'sd270; b1_winograd_f33_5mult = -32'sd2658; b2_winograd_f33_5mult = -32'sd1008; b3_winograd_f33_5mult = 32'sd876; b4_winograd_f33_5mult = -32'sd2772;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd6162732) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=1 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd6162732); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd2982528) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=1 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd2982528); $finish(1); end
        if (out2_winograd_f33_5mult !== 64'sd1491624) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=1 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, 64'sd1491624); $finish(1); end
        a0_winograd_f33_5mult = -32'sd1548; a1_winograd_f33_5mult = 32'sd372; a2_winograd_f33_5mult = 32'sd2322; b0_winograd_f33_5mult = 32'sd720; b1_winograd_f33_5mult = -32'sd2382; b2_winograd_f33_5mult = -32'sd2340; b3_winograd_f33_5mult = -32'sd2982; b4_winograd_f33_5mult = 32'sd426;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd7434144) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=2 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd7434144); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd4107348) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=2 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd4107348); $finish(1); end
        if (out2_winograd_f33_5mult !== 64'sd3502188) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=2 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, 64'sd3502188); $finish(1); end
        a0_winograd_f33_5mult = 32'sd690; a1_winograd_f33_5mult = -32'sd1836; a2_winograd_f33_5mult = -32'sd2598; b0_winograd_f33_5mult = -32'sd1344; b1_winograd_f33_5mult = 32'sd708; b2_winograd_f33_5mult = -32'sd552; b3_winograd_f33_5mult = 32'sd1938; b4_winograd_f33_5mult = -32'sd636;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd793152) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=3 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd793152); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd3532932) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=3 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd3532932); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd2286720) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=3 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd2286720); $finish(1); end
        a0_winograd_f33_5mult = -32'sd150; a1_winograd_f33_5mult = 32'sd1746; a2_winograd_f33_5mult = 32'sd1920; b0_winograd_f33_5mult = 32'sd840; b1_winograd_f33_5mult = -32'sd42; b2_winograd_f33_5mult = -32'sd588; b3_winograd_f33_5mult = -32'sd204; b4_winograd_f33_5mult = -32'sd2442;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd1328292) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=4 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd1328292); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd1412028) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=4 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd1412028); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd4956624) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=4 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd4956624); $finish(1); end
        a0_winograd_f33_5mult = -32'sd2706; a1_winograd_f33_5mult = 32'sd2520; a2_winograd_f33_5mult = 32'sd1050; b0_winograd_f33_5mult = -32'sd792; b1_winograd_f33_5mult = 32'sd54; b2_winograd_f33_5mult = -32'sd2508; b3_winograd_f33_5mult = 32'sd762; b4_winograd_f33_5mult = 32'sd1962;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd354168) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=5 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd354168); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd5666184) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=5 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd5666184); $finish(1); end
        if (out2_winograd_f33_5mult !== 64'sd10766988) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=5 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, 64'sd10766988); $finish(1); end
        a0_winograd_f33_5mult = -32'sd1326; a1_winograd_f33_5mult = -32'sd564; a2_winograd_f33_5mult = -32'sd2040; b0_winograd_f33_5mult = -32'sd2982; b1_winograd_f33_5mult = -32'sd2346; b2_winograd_f33_5mult = 32'sd2106; b3_winograd_f33_5mult = -32'sd2682; b4_winograd_f33_5mult = -32'sd2712;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== 64'sd981036) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=6 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, 64'sd981036); $finish(1); end
        if (out1_winograd_f33_5mult !== 64'sd7394292) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=6 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, 64'sd7394292); $finish(1); end
        if (out2_winograd_f33_5mult !== 64'sd4252572) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=6 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, 64'sd4252572); $finish(1); end
        a0_winograd_f33_5mult = -32'sd1542; a1_winograd_f33_5mult = 32'sd522; a2_winograd_f33_5mult = -32'sd750; b0_winograd_f33_5mult = -32'sd2616; b1_winograd_f33_5mult = -32'sd1326; b2_winograd_f33_5mult = 32'sd636; b3_winograd_f33_5mult = 32'sd948; b4_winograd_f33_5mult = -32'sd354;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== 64'sd2864700) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=7 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, 64'sd2864700); $finish(1); end
        if (out1_winograd_f33_5mult !== 64'sd1665684) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=7 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, 64'sd1665684); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd220356) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=7 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd220356); $finish(1); end
        a0_winograd_f33_5mult = -32'sd2760; a1_winograd_f33_5mult = -32'sd2154; a2_winograd_f33_5mult = -32'sd1734; b0_winograd_f33_5mult = 32'sd1530; b1_winograd_f33_5mult = -32'sd2202; b2_winograd_f33_5mult = 32'sd1290; b3_winograd_f33_5mult = -32'sd1488; b4_winograd_f33_5mult = 32'sd2430;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd1716552) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=8 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd1716552); $finish(1); end
        if (out1_winograd_f33_5mult !== 64'sd5879052) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=8 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, 64'sd5879052); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd4568868) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=8 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd4568868); $finish(1); end
        a0_winograd_f33_5mult = 32'sd138; a1_winograd_f33_5mult = 32'sd558; a2_winograd_f33_5mult = 32'sd2016; b0_winograd_f33_5mult = 32'sd1782; b1_winograd_f33_5mult = -32'sd2904; b2_winograd_f33_5mult = 32'sd390; b3_winograd_f33_5mult = 32'sd2142; b4_winograd_f33_5mult = -32'sd804;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd588276) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=9 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd588276); $finish(1); end
        if (out1_winograd_f33_5mult !== 64'sd4135140) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=9 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, 64'sd4135140); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd371808) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=9 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd371808); $finish(1); end
        a0_winograd_f33_5mult = 32'sd2754; a1_winograd_f33_5mult = 32'sd2406; a2_winograd_f33_5mult = 32'sd2712; b0_winograd_f33_5mult = -32'sd1188; b1_winograd_f33_5mult = 32'sd2244; b2_winograd_f33_5mult = -32'sd1116; b3_winograd_f33_5mult = -32'sd1836; b4_winograd_f33_5mult = 32'sd2586;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd899280) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=10 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd899280); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd1484352) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=10 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd1484352); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd477648) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=10 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd477648); $finish(1); end
        a0_winograd_f33_5mult = 32'sd1254; a1_winograd_f33_5mult = -32'sd2724; a2_winograd_f33_5mult = -32'sd2850; b0_winograd_f33_5mult = 32'sd2520; b1_winograd_f33_5mult = -32'sd2694; b2_winograd_f33_5mult = -32'sd2778; b3_winograd_f33_5mult = 32'sd1776; b4_winograd_f33_5mult = -32'sd2778;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== 64'sd18415836) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=11 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, 64'sd18415836); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd872604) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=11 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd872604); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd404136) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=11 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd404136); $finish(1); end
        a0_winograd_f33_5mult = -32'sd2370; a1_winograd_f33_5mult = 32'sd1770; a2_winograd_f33_5mult = -32'sd1068; b0_winograd_f33_5mult = -32'sd930; b1_winograd_f33_5mult = 32'sd2754; b2_winograd_f33_5mult = 32'sd1068; b3_winograd_f33_5mult = -32'sd66; b4_winograd_f33_5mult = -32'sd156;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== 64'sd5938056) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=12 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, 64'sd5938056); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd4566132) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=12 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd4566132); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd2481372) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=12 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd2481372); $finish(1); end
        a0_winograd_f33_5mult = -32'sd906; a1_winograd_f33_5mult = 32'sd1566; a2_winograd_f33_5mult = -32'sd2598; b0_winograd_f33_5mult = -32'sd102; b1_winograd_f33_5mult = 32'sd360; b2_winograd_f33_5mult = -32'sd1632; b3_winograd_f33_5mult = -32'sd2766; b4_winograd_f33_5mult = 32'sd1158;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== 64'sd4896108) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=13 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, 64'sd4896108); $finish(1); end
        if (out1_winograd_f33_5mult !== 64'sd4304196) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=13 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, 64'sd4304196); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd5861448) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=13 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd5861448); $finish(1); end
        a0_winograd_f33_5mult = -32'sd1488; a1_winograd_f33_5mult = 32'sd2772; a2_winograd_f33_5mult = 32'sd216; b0_winograd_f33_5mult = -32'sd2904; b1_winograd_f33_5mult = -32'sd2424; b2_winograd_f33_5mult = -32'sd342; b3_winograd_f33_5mult = 32'sd2508; b4_winograd_f33_5mult = 32'sd906;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd2472048) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=14 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd2472048); $finish(1); end
        if (out1_winograd_f33_5mult !== 64'sd3200616) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=14 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, 64'sd3200616); $finish(1); end
        if (out2_winograd_f33_5mult !== 64'sd7656768) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=14 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, 64'sd7656768); $finish(1); end
        a0_winograd_f33_5mult = 32'sd732; a1_winograd_f33_5mult = 32'sd540; a2_winograd_f33_5mult = -32'sd768; b0_winograd_f33_5mult = -32'sd390; b1_winograd_f33_5mult = -32'sd486; b2_winograd_f33_5mult = 32'sd2466; b3_winograd_f33_5mult = -32'sd2364; b4_winograd_f33_5mult = 32'sd2652;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd2441808) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=15 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd2441808); $finish(1); end
        if (out1_winograd_f33_5mult !== 64'sd2791440) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=15 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, 64'sd2791440); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd1508184) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=15 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd1508184); $finish(1); end
        a0_winograd_f33_5mult = -32'sd2388; a1_winograd_f33_5mult = 32'sd252; a2_winograd_f33_5mult = 32'sd522; b0_winograd_f33_5mult = -32'sd2226; b1_winograd_f33_5mult = -32'sd2646; b2_winograd_f33_5mult = 32'sd2544; b3_winograd_f33_5mult = 32'sd1878; b4_winograd_f33_5mult = -32'sd1422;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== 64'sd5976864) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=16 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, 64'sd5976864); $finish(1); end
        if (out1_winograd_f33_5mult !== 64'sd7940052) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=16 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, 64'sd7940052); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd6344100) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=16 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd6344100); $finish(1); end
        a0_winograd_f33_5mult = 32'sd2208; a1_winograd_f33_5mult = 32'sd2154; a2_winograd_f33_5mult = 32'sd900; b0_winograd_f33_5mult = 32'sd2250; b1_winograd_f33_5mult = 32'sd42; b2_winograd_f33_5mult = -32'sd360; b3_winograd_f33_5mult = 32'sd1116; b4_winograd_f33_5mult = 32'sd210;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== 64'sd4734468) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=17 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, 64'sd4734468); $finish(1); end
        if (out1_winograd_f33_5mult !== 64'sd321696) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=17 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, 64'sd321696); $finish(1); end
        if (out2_winograd_f33_5mult !== 64'sd1797984) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=17 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, 64'sd1797984); $finish(1); end
        a0_winograd_f33_5mult = 32'sd258; a1_winograd_f33_5mult = 32'sd768; a2_winograd_f33_5mult = 32'sd1386; b0_winograd_f33_5mult = -32'sd2526; b1_winograd_f33_5mult = -32'sd2268; b2_winograd_f33_5mult = 32'sd144; b3_winograd_f33_5mult = -32'sd708; b4_winograd_f33_5mult = -32'sd126;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== -64'sd2193948) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=18 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, -64'sd2193948); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd1455840) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=18 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd1455840); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd681228) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=18 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd681228); $finish(1); end
        a0_winograd_f33_5mult = -32'sd1920; a1_winograd_f33_5mult = 32'sd342; a2_winograd_f33_5mult = 32'sd2130; b0_winograd_f33_5mult = 32'sd354; b1_winograd_f33_5mult = 32'sd1440; b2_winograd_f33_5mult = 32'sd2586; b3_winograd_f33_5mult = -32'sd2178; b4_winograd_f33_5mult = -32'sd396;
        @(posedge clk); #1;
        if (out0_winograd_f33_5mult !== 64'sd5320980) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=19 k=0 got=%0d exp=%0d", out0_winograd_f33_5mult, 64'sd5320980); $finish(1); end
        if (out1_winograd_f33_5mult !== -64'sd6519528) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=19 k=1 got=%0d exp=%0d", out1_winograd_f33_5mult, -64'sd6519528); $finish(1); end
        if (out2_winograd_f33_5mult !== -64'sd6553476) begin $display("RTL_MISMATCH kernel=winograd_f33_5mult trial=19 k=2 got=%0d exp=%0d", out2_winograd_f33_5mult, -64'sd6553476); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd250; a1_rect232_matmul_11mult = 32'sd251; a2_rect232_matmul_11mult = 32'sd326; a3_rect232_matmul_11mult = -32'sd169; a4_rect232_matmul_11mult = 32'sd89; a5_rect232_matmul_11mult = 32'sd350; b0_rect232_matmul_11mult = -32'sd123; b1_rect232_matmul_11mult = 32'sd233; b2_rect232_matmul_11mult = 32'sd233; b3_rect232_matmul_11mult = -32'sd3; b4_rect232_matmul_11mult = 32'sd293; b5_rect232_matmul_11mult = 32'sd418;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd184751) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=0 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd184751); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd77265) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=0 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd77265); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd144074) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=0 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd144074); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd106656) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=0 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd106656); $finish(1); end
        a0_rect232_matmul_11mult = 32'sd428; a1_rect232_matmul_11mult = -32'sd323; a2_rect232_matmul_11mult = -32'sd23; a3_rect232_matmul_11mult = -32'sd432; a4_rect232_matmul_11mult = -32'sd53; a5_rect232_matmul_11mult = -32'sd330; b0_rect232_matmul_11mult = -32'sd355; b1_rect232_matmul_11mult = 32'sd461; b2_rect232_matmul_11mult = -32'sd143; b3_rect232_matmul_11mult = 32'sd277; b4_rect232_matmul_11mult = -32'sd98; b5_rect232_matmul_11mult = 32'sd222;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== -64'sd103497) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=1 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, -64'sd103497); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd102731) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=1 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd102731); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd193279) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=1 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd193279); $finish(1); end
        if (out3_rect232_matmul_11mult !== -64'sd287093) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=1 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, -64'sd287093); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd118; a1_rect232_matmul_11mult = 32'sd288; a2_rect232_matmul_11mult = 32'sd58; a3_rect232_matmul_11mult = -32'sd160; a4_rect232_matmul_11mult = -32'sd466; a5_rect232_matmul_11mult = 32'sd500; b0_rect232_matmul_11mult = -32'sd118; b1_rect232_matmul_11mult = 32'sd299; b2_rect232_matmul_11mult = 32'sd62; b3_rect232_matmul_11mult = 32'sd315; b4_rect232_matmul_11mult = -32'sd369; b5_rect232_matmul_11mult = 32'sd178;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd10378) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=2 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd10378); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd65762) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=2 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd65762); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd194512) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=2 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd194512); $finish(1); end
        if (out3_rect232_matmul_11mult !== -64'sd105630) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=2 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, -64'sd105630); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd450; a1_rect232_matmul_11mult = 32'sd48; a2_rect232_matmul_11mult = 32'sd420; a3_rect232_matmul_11mult = 32'sd62; a4_rect232_matmul_11mult = -32'sd113; a5_rect232_matmul_11mult = -32'sd302; b0_rect232_matmul_11mult = 32'sd14; b1_rect232_matmul_11mult = -32'sd111; b2_rect232_matmul_11mult = -32'sd383; b3_rect232_matmul_11mult = 32'sd195; b4_rect232_matmul_11mult = 32'sd262; b5_rect232_matmul_11mult = 32'sd403;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd85356) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=3 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd85356); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd228570) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=3 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd228570); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd34977) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=3 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd34977); $finish(1); end
        if (out3_rect232_matmul_11mult !== -64'sd150623) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=3 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, -64'sd150623); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd411; a1_rect232_matmul_11mult = -32'sd248; a2_rect232_matmul_11mult = 32'sd417; a3_rect232_matmul_11mult = -32'sd427; a4_rect232_matmul_11mult = -32'sd147; a5_rect232_matmul_11mult = 32'sd55; b0_rect232_matmul_11mult = 32'sd414; b1_rect232_matmul_11mult = -32'sd279; b2_rect232_matmul_11mult = -32'sd256; b3_rect232_matmul_11mult = 32'sd0; b4_rect232_matmul_11mult = 32'sd20; b5_rect232_matmul_11mult = 32'sd342;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== -64'sd98326) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=4 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, -64'sd98326); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd257283) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=4 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd257283); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd138046) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=4 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd138046); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd137943) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=4 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd137943); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd424; a1_rect232_matmul_11mult = -32'sd142; a2_rect232_matmul_11mult = -32'sd467; a3_rect232_matmul_11mult = 32'sd289; a4_rect232_matmul_11mult = 32'sd36; a5_rect232_matmul_11mult = 32'sd331; b0_rect232_matmul_11mult = -32'sd394; b1_rect232_matmul_11mult = -32'sd307; b2_rect232_matmul_11mult = -32'sd401; b3_rect232_matmul_11mult = -32'sd425; b4_rect232_matmul_11mult = -32'sd285; b5_rect232_matmul_11mult = 32'sd141;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd357093) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=5 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd357093); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd124671) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=5 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd124671); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd222637) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=5 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd222637); $finish(1); end
        if (out3_rect232_matmul_11mult !== -64'sd57352) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=5 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, -64'sd57352); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd6; a1_rect232_matmul_11mult = -32'sd260; a2_rect232_matmul_11mult = -32'sd430; a3_rect232_matmul_11mult = -32'sd421; a4_rect232_matmul_11mult = 32'sd340; a5_rect232_matmul_11mult = 32'sd245; b0_rect232_matmul_11mult = -32'sd275; b1_rect232_matmul_11mult = -32'sd452; b2_rect232_matmul_11mult = 32'sd356; b3_rect232_matmul_11mult = -32'sd118; b4_rect232_matmul_11mult = 32'sd123; b5_rect232_matmul_11mult = 32'sd58;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== -64'sd143800) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=6 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, -64'sd143800); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd8452) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=6 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd8452); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd266950) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=6 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd266950); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd164382) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=6 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd164382); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd422; a1_rect232_matmul_11mult = -32'sd55; a2_rect232_matmul_11mult = -32'sd179; a3_rect232_matmul_11mult = -32'sd267; a4_rect232_matmul_11mult = 32'sd466; a5_rect232_matmul_11mult = -32'sd151; b0_rect232_matmul_11mult = 32'sd364; b1_rect232_matmul_11mult = 32'sd43; b2_rect232_matmul_11mult = -32'sd336; b3_rect232_matmul_11mult = 32'sd327; b4_rect232_matmul_11mult = -32'sd426; b5_rect232_matmul_11mult = 32'sd160;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== -64'sd58874) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=7 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, -64'sd58874); $finish(1); end
        if (out1_rect232_matmul_11mult !== -64'sd64771) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=7 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, -64'sd64771); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd189438) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=7 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd189438); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd116741) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=7 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd116741); $finish(1); end
        a0_rect232_matmul_11mult = 32'sd384; a1_rect232_matmul_11mult = -32'sd135; a2_rect232_matmul_11mult = 32'sd191; a3_rect232_matmul_11mult = 32'sd299; a4_rect232_matmul_11mult = 32'sd48; a5_rect232_matmul_11mult = -32'sd492; b0_rect232_matmul_11mult = 32'sd196; b1_rect232_matmul_11mult = 32'sd449; b2_rect232_matmul_11mult = 32'sd257; b3_rect232_matmul_11mult = -32'sd327; b4_rect232_matmul_11mult = -32'sd232; b5_rect232_matmul_11mult = -32'sd188;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== -64'sd3743) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=8 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, -64'sd3743); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd180653) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=8 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd180653); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd185084) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=8 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd185084); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd211051) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=8 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd211051); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd372; a1_rect232_matmul_11mult = 32'sd466; a2_rect232_matmul_11mult = -32'sd110; a3_rect232_matmul_11mult = -32'sd337; a4_rect232_matmul_11mult = -32'sd130; a5_rect232_matmul_11mult = 32'sd157; b0_rect232_matmul_11mult = 32'sd117; b1_rect232_matmul_11mult = -32'sd486; b2_rect232_matmul_11mult = -32'sd105; b3_rect232_matmul_11mult = 32'sd342; b4_rect232_matmul_11mult = -32'sd227; b5_rect232_matmul_11mult = -32'sd357;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== -64'sd67484) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=9 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, -64'sd67484); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd379434) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=9 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd379434); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd61418) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=9 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd61418); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd63273) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=9 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd63273); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd29; a1_rect232_matmul_11mult = 32'sd314; a2_rect232_matmul_11mult = 32'sd302; a3_rect232_matmul_11mult = 32'sd66; a4_rect232_matmul_11mult = 32'sd389; a5_rect232_matmul_11mult = -32'sd202; b0_rect232_matmul_11mult = 32'sd196; b1_rect232_matmul_11mult = -32'sd313; b2_rect232_matmul_11mult = 32'sd134; b3_rect232_matmul_11mult = -32'sd304; b4_rect232_matmul_11mult = -32'sd290; b5_rect232_matmul_11mult = -32'sd458;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== -64'sd51188) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=10 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, -64'sd51188); $finish(1); end
        if (out1_rect232_matmul_11mult !== -64'sd224695) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=10 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, -64'sd224695); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd123642) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=10 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd123642); $finish(1); end
        if (out3_rect232_matmul_11mult !== -64'sd46398) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=10 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, -64'sd46398); $finish(1); end
        a0_rect232_matmul_11mult = 32'sd372; a1_rect232_matmul_11mult = 32'sd406; a2_rect232_matmul_11mult = 32'sd214; a3_rect232_matmul_11mult = 32'sd84; a4_rect232_matmul_11mult = -32'sd327; a5_rect232_matmul_11mult = -32'sd213; b0_rect232_matmul_11mult = 32'sd446; b1_rect232_matmul_11mult = 32'sd85; b2_rect232_matmul_11mult = 32'sd483; b3_rect232_matmul_11mult = -32'sd141; b4_rect232_matmul_11mult = 32'sd200; b5_rect232_matmul_11mult = 32'sd359;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd404810) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=11 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd404810); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd51200) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=11 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd51200); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd163077) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=11 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd163077); $finish(1); end
        if (out3_rect232_matmul_11mult !== -64'sd23220) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=11 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, -64'sd23220); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd177; a1_rect232_matmul_11mult = 32'sd161; a2_rect232_matmul_11mult = 32'sd169; a3_rect232_matmul_11mult = 32'sd12; a4_rect232_matmul_11mult = 32'sd439; a5_rect232_matmul_11mult = -32'sd192; b0_rect232_matmul_11mult = -32'sd395; b1_rect232_matmul_11mult = 32'sd295; b2_rect232_matmul_11mult = -32'sd327; b3_rect232_matmul_11mult = 32'sd152; b4_rect232_matmul_11mult = 32'sd342; b5_rect232_matmul_11mult = 32'sd185;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd75066) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=12 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd75066); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd3522) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=12 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd3522); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd213957) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=12 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd213957); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd34748) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=12 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd34748); $finish(1); end
        a0_rect232_matmul_11mult = 32'sd235; a1_rect232_matmul_11mult = -32'sd368; a2_rect232_matmul_11mult = 32'sd339; a3_rect232_matmul_11mult = -32'sd61; a4_rect232_matmul_11mult = -32'sd442; a5_rect232_matmul_11mult = -32'sd87; b0_rect232_matmul_11mult = 32'sd64; b1_rect232_matmul_11mult = -32'sd69; b2_rect232_matmul_11mult = -32'sd5; b3_rect232_matmul_11mult = -32'sd394; b4_rect232_matmul_11mult = 32'sd50; b5_rect232_matmul_11mult = 32'sd88;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd33830) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=13 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd33830); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd158609) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=13 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd158609); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd6044) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=13 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd6044); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd170701) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=13 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd170701); $finish(1); end
        a0_rect232_matmul_11mult = 32'sd290; a1_rect232_matmul_11mult = 32'sd245; a2_rect232_matmul_11mult = -32'sd410; a3_rect232_matmul_11mult = -32'sd399; a4_rect232_matmul_11mult = 32'sd291; a5_rect232_matmul_11mult = 32'sd112; b0_rect232_matmul_11mult = -32'sd56; b1_rect232_matmul_11mult = -32'sd341; b2_rect232_matmul_11mult = -32'sd1; b3_rect232_matmul_11mult = -32'sd493; b4_rect232_matmul_11mult = -32'sd52; b5_rect232_matmul_11mult = 32'sd383;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd4835) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=14 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd4835); $finish(1); end
        if (out1_rect232_matmul_11mult !== -64'sd376705) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=14 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, -64'sd376705); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd16229) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=14 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd16229); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd35492) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=14 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd35492); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd388; a1_rect232_matmul_11mult = -32'sd41; a2_rect232_matmul_11mult = -32'sd289; a3_rect232_matmul_11mult = -32'sd403; a4_rect232_matmul_11mult = -32'sd333; a5_rect232_matmul_11mult = -32'sd236; b0_rect232_matmul_11mult = -32'sd9; b1_rect232_matmul_11mult = 32'sd194; b2_rect232_matmul_11mult = -32'sd113; b3_rect232_matmul_11mult = -32'sd36; b4_rect232_matmul_11mult = 32'sd50; b5_rect232_matmul_11mult = 32'sd274;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== -64'sd6325) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=15 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, -64'sd6325); $finish(1); end
        if (out1_rect232_matmul_11mult !== -64'sd152982) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=15 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, -64'sd152982); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd29456) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=15 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd29456); $finish(1); end
        if (out3_rect232_matmul_11mult !== -64'sd130858) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=15 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, -64'sd130858); $finish(1); end
        a0_rect232_matmul_11mult = 32'sd366; a1_rect232_matmul_11mult = -32'sd297; a2_rect232_matmul_11mult = -32'sd367; a3_rect232_matmul_11mult = 32'sd393; a4_rect232_matmul_11mult = 32'sd38; a5_rect232_matmul_11mult = -32'sd66; b0_rect232_matmul_11mult = 32'sd474; b1_rect232_matmul_11mult = 32'sd335; b2_rect232_matmul_11mult = 32'sd305; b3_rect232_matmul_11mult = 32'sd1; b4_rect232_matmul_11mult = 32'sd373; b5_rect232_matmul_11mult = 32'sd495;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== -64'sd53992) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=16 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, -64'sd53992); $finish(1); end
        if (out1_rect232_matmul_11mult !== -64'sd59352) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=16 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, -64'sd59352); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd173254) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=16 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd173254); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd99023) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=16 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd99023); $finish(1); end
        a0_rect232_matmul_11mult = 32'sd184; a1_rect232_matmul_11mult = -32'sd475; a2_rect232_matmul_11mult = 32'sd467; a3_rect232_matmul_11mult = -32'sd63; a4_rect232_matmul_11mult = 32'sd298; a5_rect232_matmul_11mult = -32'sd220; b0_rect232_matmul_11mult = -32'sd224; b1_rect232_matmul_11mult = -32'sd132; b2_rect232_matmul_11mult = 32'sd31; b3_rect232_matmul_11mult = 32'sd318; b4_rect232_matmul_11mult = 32'sd283; b5_rect232_matmul_11mult = -32'sd471;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd76220) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=17 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd76220); $finish(1); end
        if (out1_rect232_matmul_11mult !== -64'sd395295) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=17 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, -64'sd395295); $finish(1); end
        if (out2_rect232_matmul_11mult !== -64'sd38910) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=17 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, -64'sd38910); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd206700) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=17 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd206700); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd36; a1_rect232_matmul_11mult = -32'sd415; a2_rect232_matmul_11mult = 32'sd453; a3_rect232_matmul_11mult = 32'sd322; a4_rect232_matmul_11mult = 32'sd137; a5_rect232_matmul_11mult = 32'sd334; b0_rect232_matmul_11mult = -32'sd108; b1_rect232_matmul_11mult = -32'sd297; b2_rect232_matmul_11mult = 32'sd494; b3_rect232_matmul_11mult = -32'sd342; b4_rect232_matmul_11mult = 32'sd487; b5_rect232_matmul_11mult = 32'sd45;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd19489) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=18 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd19489); $finish(1); end
        if (out1_rect232_matmul_11mult !== 64'sd173007) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=18 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, 64'sd173007); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd195560) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=18 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd195560); $finish(1); end
        if (out3_rect232_matmul_11mult !== -64'sd127458) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=18 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, -64'sd127458); $finish(1); end
        a0_rect232_matmul_11mult = -32'sd440; a1_rect232_matmul_11mult = -32'sd383; a2_rect232_matmul_11mult = 32'sd483; a3_rect232_matmul_11mult = -32'sd200; a4_rect232_matmul_11mult = 32'sd224; a5_rect232_matmul_11mult = -32'sd26; b0_rect232_matmul_11mult = -32'sd24; b1_rect232_matmul_11mult = 32'sd87; b2_rect232_matmul_11mult = 32'sd253; b3_rect232_matmul_11mult = 32'sd302; b4_rect232_matmul_11mult = 32'sd315; b5_rect232_matmul_11mult = 32'sd57;
        @(posedge clk); #1;
        if (out0_rect232_matmul_11mult !== 64'sd65806) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=19 k=0 got=%0d exp=%0d", out0_rect232_matmul_11mult, 64'sd65806); $finish(1); end
        if (out1_rect232_matmul_11mult !== -64'sd126415) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=19 k=1 got=%0d exp=%0d", out1_rect232_matmul_11mult, -64'sd126415); $finish(1); end
        if (out2_rect232_matmul_11mult !== 64'sd53282) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=19 k=2 got=%0d exp=%0d", out2_rect232_matmul_11mult, 64'sd53282); $finish(1); end
        if (out3_rect232_matmul_11mult !== 64'sd48766) begin $display("RTL_MISMATCH kernel=rect232_matmul_11mult trial=19 k=3 got=%0d exp=%0d", out3_rect232_matmul_11mult, 64'sd48766); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd409; a1_sym3_matmul_18mult = -32'sd87; a2_sym3_matmul_18mult = -32'sd29; a3_sym3_matmul_18mult = -32'sd150; a4_sym3_matmul_18mult = 32'sd499; a5_sym3_matmul_18mult = 32'sd228; b0_sym3_matmul_18mult = 32'sd131; b1_sym3_matmul_18mult = -32'sd199; b2_sym3_matmul_18mult = 32'sd51; b3_sym3_matmul_18mult = -32'sd145; b4_sym3_matmul_18mult = -32'sd83; b5_sym3_matmul_18mult = -32'sd1;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd37745) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=0 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd37745); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd96413) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=0 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd96413); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd13609) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=0 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd13609); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd43902) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=0 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd43902); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd2354) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=0 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd2354); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd7514) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=0 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd7514); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd91472) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=0 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd91472); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd85508) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=0 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd85508); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd43124) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=0 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd43124); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd474; a1_sym3_matmul_18mult = -32'sd190; a2_sym3_matmul_18mult = -32'sd128; a3_sym3_matmul_18mult = -32'sd323; a4_sym3_matmul_18mult = 32'sd197; a5_sym3_matmul_18mult = 32'sd179; b0_sym3_matmul_18mult = -32'sd448; b1_sym3_matmul_18mult = -32'sd226; b2_sym3_matmul_18mult = 32'sd104; b3_sym3_matmul_18mult = 32'sd66; b4_sym3_matmul_18mult = -32'sd346; b5_sym3_matmul_18mult = -32'sd221;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd241980) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=1 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd241980); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd138872) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=1 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd138872); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd44732) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=1 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd44732); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd178606) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=1 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd178606); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd46540) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=1 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd46540); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd48461) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=1 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd48461); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd31438) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=1 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd31438); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd20004) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=1 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd20004); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd121033) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=1 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd121033); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd217; a1_sym3_matmul_18mult = 32'sd284; a2_sym3_matmul_18mult = 32'sd225; a3_sym3_matmul_18mult = -32'sd103; a4_sym3_matmul_18mult = 32'sd429; a5_sym3_matmul_18mult = 32'sd57; b0_sym3_matmul_18mult = 32'sd277; b1_sym3_matmul_18mult = -32'sd35; b2_sym3_matmul_18mult = 32'sd77; b3_sym3_matmul_18mult = -32'sd183; b4_sym3_matmul_18mult = 32'sd45; b5_sym3_matmul_18mult = -32'sd279;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd52724) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=2 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd52724); $finish(1); end
        if (out1_sym3_matmul_18mult !== -64'sd34252) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=2 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, -64'sd34252); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd66704) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=2 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd66704); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd115306) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=2 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd115306); $finish(1); end
        if (out4_sym3_matmul_18mult !== 64'sd28214) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=2 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, 64'sd28214); $finish(1); end
        if (out5_sym3_matmul_18mult !== -64'sd102458) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=2 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, -64'sd102458); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd51699) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=2 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd51699); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd83817) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=2 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd83817); $finish(1); end
        if (out8_sym3_matmul_18mult !== 64'sd20727) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=2 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, 64'sd20727); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd84; a1_sym3_matmul_18mult = 32'sd118; a2_sym3_matmul_18mult = 32'sd380; a3_sym3_matmul_18mult = 32'sd193; a4_sym3_matmul_18mult = 32'sd493; a5_sym3_matmul_18mult = -32'sd180; b0_sym3_matmul_18mult = -32'sd403; b1_sym3_matmul_18mult = -32'sd258; b2_sym3_matmul_18mult = -32'sd348; b3_sym3_matmul_18mult = -32'sd365; b4_sym3_matmul_18mult = -32'sd131; b5_sym3_matmul_18mult = 32'sd212;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd128832) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=3 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd128832); $finish(1); end
        if (out1_sym3_matmul_18mult !== -64'sd71178) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=3 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, -64'sd71178); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd94334) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=3 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd94334); $finish(1); end
        if (out3_sym3_matmul_18mult !== -64'sd268912) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=3 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, -64'sd268912); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd165472) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=3 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd165472); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd38169) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=3 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd38169); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd217694) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=3 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd217694); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd254405) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=3 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd254405); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd234983) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=3 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd234983); $finish(1); end
        a0_sym3_matmul_18mult = 32'sd262; a1_sym3_matmul_18mult = 32'sd443; a2_sym3_matmul_18mult = -32'sd344; a3_sym3_matmul_18mult = -32'sd289; a4_sym3_matmul_18mult = 32'sd166; a5_sym3_matmul_18mult = -32'sd173; b0_sym3_matmul_18mult = -32'sd413; b1_sym3_matmul_18mult = 32'sd115; b2_sym3_matmul_18mult = -32'sd457; b3_sym3_matmul_18mult = 32'sd419; b4_sym3_matmul_18mult = 32'sd363; b5_sym3_matmul_18mult = 32'sd168;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd99947) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=4 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd99947); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd90875) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=4 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd90875); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd16717) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=4 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd16717); $finish(1); end
        if (out3_sym3_matmul_18mult !== -64'sd292056) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=4 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, -64'sd292056); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd9888) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=4 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd9888); $finish(1); end
        if (out5_sym3_matmul_18mult !== -64'sd279470) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=4 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, -64'sd279470); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd240223) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=4 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd240223); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd32805) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=4 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd32805); $finish(1); end
        if (out8_sym3_matmul_18mult !== 64'sd188402) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=4 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, 64'sd188402); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd321; a1_sym3_matmul_18mult = -32'sd472; a2_sym3_matmul_18mult = 32'sd414; a3_sym3_matmul_18mult = 32'sd278; a4_sym3_matmul_18mult = 32'sd76; a5_sym3_matmul_18mult = -32'sd344; b0_sym3_matmul_18mult = -32'sd496; b1_sym3_matmul_18mult = -32'sd325; b2_sym3_matmul_18mult = -32'sd20; b3_sym3_matmul_18mult = 32'sd75; b4_sym3_matmul_18mult = -32'sd83; b5_sym3_matmul_18mult = 32'sd234;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd304336) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=5 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd304336); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd34563) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=5 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd34563); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd142472) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=5 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd142472); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd142242) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=5 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd142242); $finish(1); end
        if (out4_sym3_matmul_18mult !== 64'sd167942) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=5 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, 64'sd167942); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd4150) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=5 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd4150); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd223164) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=5 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd223164); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd100298) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=5 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd100298); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd95084) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=5 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd95084); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd81; a1_sym3_matmul_18mult = -32'sd117; a2_sym3_matmul_18mult = 32'sd83; a3_sym3_matmul_18mult = 32'sd364; a4_sym3_matmul_18mult = 32'sd2; a5_sym3_matmul_18mult = -32'sd9; b0_sym3_matmul_18mult = -32'sd233; b1_sym3_matmul_18mult = -32'sd375; b2_sym3_matmul_18mult = 32'sd195; b3_sym3_matmul_18mult = -32'sd127; b4_sym3_matmul_18mult = 32'sd151; b5_sym3_matmul_18mult = 32'sd36;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd78933) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=6 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd78933); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd57767) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=6 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd57767); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd30474) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=6 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd30474); $finish(1); end
        if (out3_sym3_matmul_18mult !== -64'sd108849) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=6 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, -64'sd108849); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd2051) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=6 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd2051); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd32221) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=6 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd32221); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd21844) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=6 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd21844); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd32738) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=6 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd32738); $finish(1); end
        if (out8_sym3_matmul_18mult !== 64'sd16163) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=6 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, 64'sd16163); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd433; a1_sym3_matmul_18mult = 32'sd496; a2_sym3_matmul_18mult = 32'sd110; a3_sym3_matmul_18mult = 32'sd365; a4_sym3_matmul_18mult = 32'sd161; a5_sym3_matmul_18mult = 32'sd61; b0_sym3_matmul_18mult = -32'sd95; b1_sym3_matmul_18mult = -32'sd458; b2_sym3_matmul_18mult = -32'sd157; b3_sym3_matmul_18mult = 32'sd3; b4_sym3_matmul_18mult = -32'sd292; b5_sym3_matmul_18mult = 32'sd54;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd203303) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=7 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd203303); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd167682) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=7 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd167682); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd70911) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=7 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd70911); $finish(1); end
        if (out3_sym3_matmul_18mult !== -64'sd239567) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=7 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, -64'sd239567); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd273085) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=7 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd273085); $finish(1); end
        if (out5_sym3_matmul_18mult !== -64'sd175758) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=7 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, -64'sd175758); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd93765) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=7 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd93765); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd67709) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=7 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd67709); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd60988) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=7 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd60988); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd21; a1_sym3_matmul_18mult = 32'sd75; a2_sym3_matmul_18mult = -32'sd462; a3_sym3_matmul_18mult = 32'sd252; a4_sym3_matmul_18mult = -32'sd229; a5_sym3_matmul_18mult = 32'sd252; b0_sym3_matmul_18mult = -32'sd202; b1_sym3_matmul_18mult = 32'sd486; b2_sym3_matmul_18mult = -32'sd251; b3_sym3_matmul_18mult = -32'sd133; b4_sym3_matmul_18mult = 32'sd100; b5_sym3_matmul_18mult = -32'sd225;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd156654) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=8 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd156654); $finish(1); end
        if (out1_sym3_matmul_18mult !== -64'sd66381) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=8 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, -64'sd66381); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd116721) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=8 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd116721); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd164801) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=8 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd164801); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd19966) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=8 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd19966); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd57900) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=8 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd57900); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd81222) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=8 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd81222); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd168875) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=8 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd168875); $finish(1); end
        if (out8_sym3_matmul_18mult !== 64'sd36362) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=8 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, 64'sd36362); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd354; a1_sym3_matmul_18mult = 32'sd290; a2_sym3_matmul_18mult = -32'sd222; a3_sym3_matmul_18mult = 32'sd244; a4_sym3_matmul_18mult = -32'sd298; a5_sym3_matmul_18mult = 32'sd248; b0_sym3_matmul_18mult = 32'sd211; b1_sym3_matmul_18mult = 32'sd264; b2_sym3_matmul_18mult = -32'sd470; b3_sym3_matmul_18mult = -32'sd35; b4_sym3_matmul_18mult = -32'sd358; b5_sym3_matmul_18mult = -32'sd435;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd106206) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=9 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd106206); $finish(1); end
        if (out1_sym3_matmul_18mult !== -64'sd24130) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=9 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, -64'sd24130); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd159130) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=9 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd159130); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd265666) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=9 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd265666); $finish(1); end
        if (out4_sym3_matmul_18mult !== 64'sd174704) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=9 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, 64'sd174704); $finish(1); end
        if (out5_sym3_matmul_18mult !== -64'sd94022) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=9 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, -64'sd94022); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd242074) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=9 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd242074); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd136962) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=9 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd136962); $finish(1); end
        if (out8_sym3_matmul_18mult !== 64'sd103144) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=9 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, 64'sd103144); $finish(1); end
        a0_sym3_matmul_18mult = 32'sd448; a1_sym3_matmul_18mult = 32'sd209; a2_sym3_matmul_18mult = -32'sd439; a3_sym3_matmul_18mult = 32'sd41; a4_sym3_matmul_18mult = -32'sd310; a5_sym3_matmul_18mult = 32'sd410; b0_sym3_matmul_18mult = 32'sd218; b1_sym3_matmul_18mult = 32'sd213; b2_sym3_matmul_18mult = 32'sd289; b3_sym3_matmul_18mult = -32'sd489; b4_sym3_matmul_18mult = 32'sd455; b5_sym3_matmul_18mult = 32'sd165;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd15310) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=10 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd15310); $finish(1); end
        if (out1_sym3_matmul_18mult !== -64'sd206522) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=10 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, -64'sd206522); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd152132) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=10 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd152132); $finish(1); end
        if (out3_sym3_matmul_18mult !== -64'sd35295) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=10 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, -64'sd35295); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd116582) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=10 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd116582); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd27906) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=10 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd27906); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd43242) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=10 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd43242); $finish(1); end
        if (out7_sym3_matmul_18mult !== 64'sd244633) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=10 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, 64'sd244633); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd200271) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=10 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd200271); $finish(1); end
        a0_sym3_matmul_18mult = 32'sd70; a1_sym3_matmul_18mult = -32'sd424; a2_sym3_matmul_18mult = -32'sd329; a3_sym3_matmul_18mult = -32'sd6; a4_sym3_matmul_18mult = 32'sd261; a5_sym3_matmul_18mult = -32'sd496; b0_sym3_matmul_18mult = -32'sd170; b1_sym3_matmul_18mult = 32'sd101; b2_sym3_matmul_18mult = -32'sd185; b3_sym3_matmul_18mult = -32'sd3; b4_sym3_matmul_18mult = -32'sd300; b5_sym3_matmul_18mult = -32'sd201;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd6141) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=11 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd6141); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd107042) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=11 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd107042); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd180379) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=11 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd180379); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd23189) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=11 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd23189); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd121106) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=11 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd121106); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd27779) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=11 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd27779); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd174051) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=11 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd174051); $finish(1); end
        if (out7_sym3_matmul_18mult !== 64'sd114788) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=11 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, 64'sd114788); $finish(1); end
        if (out8_sym3_matmul_18mult !== 64'sd82261) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=11 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, 64'sd82261); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd356; a1_sym3_matmul_18mult = 32'sd79; a2_sym3_matmul_18mult = 32'sd76; a3_sym3_matmul_18mult = 32'sd423; a4_sym3_matmul_18mult = -32'sd184; a5_sym3_matmul_18mult = -32'sd446; b0_sym3_matmul_18mult = 32'sd242; b1_sym3_matmul_18mult = -32'sd65; b2_sym3_matmul_18mult = 32'sd44; b3_sym3_matmul_18mult = 32'sd257; b4_sym3_matmul_18mult = 32'sd16; b5_sym3_matmul_18mult = -32'sd284;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd87943) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=12 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd87943); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd44659) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=12 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd44659); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd35984) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=12 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd35984); $finish(1); end
        if (out3_sym3_matmul_18mult !== -64'sd16473) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=12 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, -64'sd16473); $finish(1); end
        if (out4_sym3_matmul_18mult !== 64'sd100632) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=12 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, 64'sd100632); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd62500) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=12 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd62500); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd10728) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=12 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd10728); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd59364) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=12 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd59364); $finish(1); end
        if (out8_sym3_matmul_18mult !== 64'sd127064) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=12 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, 64'sd127064); $finish(1); end
        a0_sym3_matmul_18mult = 32'sd482; a1_sym3_matmul_18mult = -32'sd465; a2_sym3_matmul_18mult = 32'sd194; a3_sym3_matmul_18mult = 32'sd233; a4_sym3_matmul_18mult = 32'sd341; a5_sym3_matmul_18mult = -32'sd209; b0_sym3_matmul_18mult = -32'sd490; b1_sym3_matmul_18mult = 32'sd411; b2_sym3_matmul_18mult = -32'sd423; b3_sym3_matmul_18mult = 32'sd457; b4_sym3_matmul_18mult = 32'sd238; b5_sym3_matmul_18mult = -32'sd495;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd509357) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=13 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd509357); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd31769) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=13 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd31769); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd410586) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=13 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd410586); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd179370) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=13 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd179370); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd3476) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=13 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd3476); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd83354) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=13 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd83354); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd133498) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=13 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd133498); $finish(1); end
        if (out7_sym3_matmul_18mult !== 64'sd185829) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=13 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, 64'sd185829); $finish(1); end
        if (out8_sym3_matmul_18mult !== 64'sd102551) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=13 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, 64'sd102551); $finish(1); end
        a0_sym3_matmul_18mult = 32'sd80; a1_sym3_matmul_18mult = 32'sd93; a2_sym3_matmul_18mult = -32'sd175; a3_sym3_matmul_18mult = -32'sd160; a4_sym3_matmul_18mult = -32'sd317; a5_sym3_matmul_18mult = 32'sd162; b0_sym3_matmul_18mult = 32'sd118; b1_sym3_matmul_18mult = 32'sd368; b2_sym3_matmul_18mult = 32'sd200; b3_sym3_matmul_18mult = -32'sd68; b4_sym3_matmul_18mult = 32'sd240; b5_sym3_matmul_18mult = -32'sd325;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd8664) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=14 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd8664); $finish(1); end
        if (out1_sym3_matmul_18mult !== -64'sd18884) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=14 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, -64'sd18884); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd95195) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=14 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd95195); $finish(1); end
        if (out3_sym3_matmul_18mult !== -64'sd111306) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=14 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, -64'sd111306); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd30976) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=14 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd30976); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd83225) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=14 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd83225); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd104906) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=14 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd104906); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd3964) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=14 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd3964); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd163730) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=14 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd163730); $finish(1); end
        a0_sym3_matmul_18mult = 32'sd99; a1_sym3_matmul_18mult = -32'sd92; a2_sym3_matmul_18mult = -32'sd312; a3_sym3_matmul_18mult = 32'sd238; a4_sym3_matmul_18mult = -32'sd74; a5_sym3_matmul_18mult = 32'sd478; b0_sym3_matmul_18mult = 32'sd390; b1_sym3_matmul_18mult = 32'sd432; b2_sym3_matmul_18mult = 32'sd409; b3_sym3_matmul_18mult = 32'sd316; b4_sym3_matmul_18mult = 32'sd429; b5_sym3_matmul_18mult = 32'sd328;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd128742) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=15 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd128742); $finish(1); end
        if (out1_sym3_matmul_18mult !== -64'sd120152) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=15 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, -64'sd120152); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd101313) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=15 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd101313); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd36670) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=15 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd36670); $finish(1); end
        if (out4_sym3_matmul_18mult !== 64'sd3718) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=15 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, 64'sd3718); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd40202) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=15 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd40202); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd41854) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=15 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd41854); $finish(1); end
        if (out7_sym3_matmul_18mult !== 64'sd46894) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=15 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, 64'sd46894); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd2570) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=15 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd2570); $finish(1); end
        a0_sym3_matmul_18mult = 32'sd285; a1_sym3_matmul_18mult = -32'sd381; a2_sym3_matmul_18mult = -32'sd60; a3_sym3_matmul_18mult = 32'sd53; a4_sym3_matmul_18mult = -32'sd446; a5_sym3_matmul_18mult = -32'sd122; b0_sym3_matmul_18mult = -32'sd239; b1_sym3_matmul_18mult = -32'sd183; b2_sym3_matmul_18mult = 32'sd209; b3_sym3_matmul_18mult = 32'sd443; b4_sym3_matmul_18mult = -32'sd98; b5_sym3_matmul_18mult = 32'sd38;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd10932) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=16 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd10932); $finish(1); end
        if (out1_sym3_matmul_18mult !== -64'sd215058) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=16 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, -64'sd215058); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd94623) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=16 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd94623); $finish(1); end
        if (out3_sym3_matmul_18mult !== -64'sd11854) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=16 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, -64'sd11854); $finish(1); end
        if (out4_sym3_matmul_18mult !== 64'sd136910) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=16 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, 64'sd136910); $finish(1); end
        if (out5_sym3_matmul_18mult !== -64'sd101771) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=16 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, -64'sd101771); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd70460) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=16 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd70460); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd174642) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=16 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd174642); $finish(1); end
        if (out8_sym3_matmul_18mult !== 64'sd26532) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=16 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, 64'sd26532); $finish(1); end
        a0_sym3_matmul_18mult = 32'sd419; a1_sym3_matmul_18mult = 32'sd26; a2_sym3_matmul_18mult = 32'sd314; a3_sym3_matmul_18mult = -32'sd342; a4_sym3_matmul_18mult = -32'sd287; a5_sym3_matmul_18mult = -32'sd188; b0_sym3_matmul_18mult = 32'sd226; b1_sym3_matmul_18mult = -32'sd209; b2_sym3_matmul_18mult = 32'sd47; b3_sym3_matmul_18mult = -32'sd180; b4_sym3_matmul_18mult = 32'sd429; b5_sym3_matmul_18mult = -32'sd218;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== 64'sd104018) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=17 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, 64'sd104018); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd42455) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=17 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd42455); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd37605) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=17 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd37605); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd63865) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=17 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd63865); $finish(1); end
        if (out4_sym3_matmul_18mult !== -64'sd66997) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=17 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, -64'sd66997); $finish(1); end
        if (out5_sym3_matmul_18mult !== -64'sd82930) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=17 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, -64'sd82930); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd122111) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=17 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd122111); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd94618) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=17 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd94618); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd67381) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=17 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd67381); $finish(1); end
        a0_sym3_matmul_18mult = 32'sd318; a1_sym3_matmul_18mult = -32'sd106; a2_sym3_matmul_18mult = -32'sd228; a3_sym3_matmul_18mult = -32'sd371; a4_sym3_matmul_18mult = 32'sd129; a5_sym3_matmul_18mult = 32'sd200; b0_sym3_matmul_18mult = -32'sd297; b1_sym3_matmul_18mult = -32'sd201; b2_sym3_matmul_18mult = 32'sd57; b3_sym3_matmul_18mult = -32'sd103; b4_sym3_matmul_18mult = -32'sd241; b5_sym3_matmul_18mult = -32'sd405;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd86136) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=18 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd86136); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd1948) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=18 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd1948); $finish(1); end
        if (out2_sym3_matmul_18mult !== 64'sd136012) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=18 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, 64'sd136012); $finish(1); end
        if (out3_sym3_matmul_18mult !== 64'sd113406) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=18 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, 64'sd113406); $finish(1); end
        if (out4_sym3_matmul_18mult !== 64'sd28430) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=18 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, 64'sd28430); $finish(1); end
        if (out5_sym3_matmul_18mult !== 64'sd31124) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=18 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, 64'sd31124); $finish(1); end
        if (out6_sym3_matmul_18mult !== 64'sd53187) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=18 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, 64'sd53187); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd15659) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=18 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd15659); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd125085) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=18 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd125085); $finish(1); end
        a0_sym3_matmul_18mult = -32'sd401; a1_sym3_matmul_18mult = 32'sd376; a2_sym3_matmul_18mult = 32'sd416; a3_sym3_matmul_18mult = 32'sd399; a4_sym3_matmul_18mult = -32'sd78; a5_sym3_matmul_18mult = -32'sd184; b0_sym3_matmul_18mult = -32'sd284; b1_sym3_matmul_18mult = -32'sd225; b2_sym3_matmul_18mult = -32'sd365; b3_sym3_matmul_18mult = 32'sd370; b4_sym3_matmul_18mult = -32'sd247; b5_sym3_matmul_18mult = -32'sd317;
        @(posedge clk); #1;
        if (out0_sym3_matmul_18mult !== -64'sd122556) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=19 k=0 got=%0d exp=%0d", out0_sym3_matmul_18mult, -64'sd122556); $finish(1); end
        if (out1_sym3_matmul_18mult !== 64'sd126593) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=19 k=1 got=%0d exp=%0d", out1_sym3_matmul_18mult, 64'sd126593); $finish(1); end
        if (out2_sym3_matmul_18mult !== -64'sd78379) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=19 k=2 got=%0d exp=%0d", out2_sym3_matmul_18mult, -64'sd78379); $finish(1); end
        if (out3_sym3_matmul_18mult !== -64'sd168089) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=19 k=3 got=%0d exp=%0d", out3_sym3_matmul_18mult, -64'sd168089); $finish(1); end
        if (out4_sym3_matmul_18mult !== 64'sd82296) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=19 k=4 got=%0d exp=%0d", out4_sym3_matmul_18mult, 64'sd82296); $finish(1); end
        if (out5_sym3_matmul_18mult !== -64'sd211067) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=19 k=5 got=%0d exp=%0d", out5_sym3_matmul_18mult, -64'sd211067); $finish(1); end
        if (out6_sym3_matmul_18mult !== -64'sd33434) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=19 k=6 got=%0d exp=%0d", out6_sym3_matmul_18mult, -64'sd33434); $finish(1); end
        if (out7_sym3_matmul_18mult !== -64'sd77012) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=19 k=7 got=%0d exp=%0d", out7_sym3_matmul_18mult, -64'sd77012); $finish(1); end
        if (out8_sym3_matmul_18mult !== -64'sd74246) begin $display("RTL_MISMATCH kernel=sym3_matmul_18mult trial=19 k=8 got=%0d exp=%0d", out8_sym3_matmul_18mult, -64'sd74246); $finish(1); end
        a0_cl30_21mult = 32'sd240; a1_cl30_21mult = 32'sd916; a2_cl30_21mult = -32'sd578; a3_cl30_21mult = -32'sd406; a4_cl30_21mult = 32'sd772; a5_cl30_21mult = -32'sd482; a6_cl30_21mult = -32'sd482; a7_cl30_21mult = -32'sd604; b0_cl30_21mult = 32'sd280; b1_cl30_21mult = 32'sd706; b2_cl30_21mult = -32'sd952; b3_cl30_21mult = 32'sd180; b4_cl30_21mult = -32'sd978; b5_cl30_21mult = -32'sd226; b6_cl30_21mult = -32'sd386; b7_cl30_21mult = 32'sd408;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== 64'sd533664) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=0 k=0 got=%0d exp=%0d", out0_cl30_21mult, 64'sd533664); $finish(1); end
        if (out1_cl30_21mult !== 64'sd1525852) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=0 k=1 got=%0d exp=%0d", out1_cl30_21mult, 64'sd1525852); $finish(1); end
        if (out2_cl30_21mult !== 64'sd770432) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=0 k=2 got=%0d exp=%0d", out2_cl30_21mult, 64'sd770432); $finish(1); end
        if (out3_cl30_21mult !== 64'sd294124) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=0 k=3 got=%0d exp=%0d", out3_cl30_21mult, 64'sd294124); $finish(1); end
        if (out4_cl30_21mult !== 64'sd153328) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=0 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd153328); $finish(1); end
        if (out5_cl30_21mult !== -64'sd1725788) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=0 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd1725788); $finish(1); end
        if (out6_cl30_21mult !== 64'sd841416) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=0 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd841416); $finish(1); end
        if (out7_cl30_21mult !== -64'sd818532) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=0 k=7 got=%0d exp=%0d", out7_cl30_21mult, -64'sd818532); $finish(1); end
        a0_cl30_21mult = 32'sd642; a1_cl30_21mult = -32'sd242; a2_cl30_21mult = 32'sd82; a3_cl30_21mult = -32'sd118; a4_cl30_21mult = -32'sd890; a5_cl30_21mult = -32'sd50; a6_cl30_21mult = -32'sd26; a7_cl30_21mult = 32'sd882; b0_cl30_21mult = -32'sd864; b1_cl30_21mult = 32'sd156; b2_cl30_21mult = 32'sd284; b3_cl30_21mult = -32'sd280; b4_cl30_21mult = -32'sd422; b5_cl30_21mult = 32'sd890; b6_cl30_21mult = -32'sd548; b7_cl30_21mult = -32'sd248;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== 64'sd22376) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=1 k=0 got=%0d exp=%0d", out0_cl30_21mult, 64'sd22376); $finish(1); end
        if (out1_cl30_21mult !== 64'sd1588776) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=1 k=1 got=%0d exp=%0d", out1_cl30_21mult, 64'sd1588776); $finish(1); end
        if (out2_cl30_21mult !== 64'sd518280) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=1 k=2 got=%0d exp=%0d", out2_cl30_21mult, 64'sd518280); $finish(1); end
        if (out3_cl30_21mult !== -64'sd361352) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=1 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd361352); $finish(1); end
        if (out4_cl30_21mult !== 64'sd470600) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=1 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd470600); $finish(1); end
        if (out5_cl30_21mult !== 64'sd682776) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=1 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd682776); $finish(1); end
        if (out6_cl30_21mult !== 64'sd205432) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=1 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd205432); $finish(1); end
        if (out7_cl30_21mult !== -64'sd552488) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=1 k=7 got=%0d exp=%0d", out7_cl30_21mult, -64'sd552488); $finish(1); end
        a0_cl30_21mult = 32'sd1000; a1_cl30_21mult = 32'sd740; a2_cl30_21mult = 32'sd494; a3_cl30_21mult = -32'sd96; a4_cl30_21mult = 32'sd40; a5_cl30_21mult = 32'sd376; a6_cl30_21mult = 32'sd322; a7_cl30_21mult = -32'sd980; b0_cl30_21mult = 32'sd418; b1_cl30_21mult = -32'sd664; b2_cl30_21mult = -32'sd662; b3_cl30_21mult = 32'sd1000; b4_cl30_21mult = -32'sd498; b5_cl30_21mult = 32'sd126; b6_cl30_21mult = 32'sd348; b7_cl30_21mult = 32'sd732;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== 64'sd233620) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=2 k=0 got=%0d exp=%0d", out0_cl30_21mult, 64'sd233620); $finish(1); end
        if (out1_cl30_21mult !== -64'sd872080) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=2 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd872080); $finish(1); end
        if (out2_cl30_21mult !== 64'sd198224) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=2 k=2 got=%0d exp=%0d", out2_cl30_21mult, 64'sd198224); $finish(1); end
        if (out3_cl30_21mult !== 64'sd1225052) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=2 k=3 got=%0d exp=%0d", out3_cl30_21mult, 64'sd1225052); $finish(1); end
        if (out4_cl30_21mult !== 64'sd1296972) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=2 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd1296972); $finish(1); end
        if (out5_cl30_21mult !== -64'sd1424568) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=2 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd1424568); $finish(1); end
        if (out6_cl30_21mult !== 64'sd1843560) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=2 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd1843560); $finish(1); end
        if (out7_cl30_21mult !== 64'sd640548) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=2 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd640548); $finish(1); end
        a0_cl30_21mult = -32'sd272; a1_cl30_21mult = 32'sd868; a2_cl30_21mult = 32'sd182; a3_cl30_21mult = 32'sd16; a4_cl30_21mult = -32'sd274; a5_cl30_21mult = 32'sd916; a6_cl30_21mult = 32'sd528; a7_cl30_21mult = 32'sd676; b0_cl30_21mult = 32'sd874; b1_cl30_21mult = -32'sd820; b2_cl30_21mult = 32'sd524; b3_cl30_21mult = -32'sd714; b4_cl30_21mult = 32'sd1000; b5_cl30_21mult = -32'sd790; b6_cl30_21mult = 32'sd724; b7_cl30_21mult = 32'sd384;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd1034912) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=3 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd1034912); $finish(1); end
        if (out1_cl30_21mult !== 64'sd1127368) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=3 k=1 got=%0d exp=%0d", out1_cl30_21mult, 64'sd1127368); $finish(1); end
        if (out2_cl30_21mult !== -64'sd46012) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=3 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd46012); $finish(1); end
        if (out3_cl30_21mult !== 64'sd302744) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=3 k=3 got=%0d exp=%0d", out3_cl30_21mult, 64'sd302744); $finish(1); end
        if (out4_cl30_21mult !== -64'sd114460) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=3 k=4 got=%0d exp=%0d", out4_cl30_21mult, -64'sd114460); $finish(1); end
        if (out5_cl30_21mult !== 64'sd1623248) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=3 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd1623248); $finish(1); end
        if (out6_cl30_21mult !== -64'sd272272) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=3 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd272272); $finish(1); end
        if (out7_cl30_21mult !== 64'sd557280) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=3 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd557280); $finish(1); end
        a0_cl30_21mult = 32'sd884; a1_cl30_21mult = -32'sd548; a2_cl30_21mult = -32'sd472; a3_cl30_21mult = 32'sd968; a4_cl30_21mult = 32'sd568; a5_cl30_21mult = 32'sd244; a6_cl30_21mult = 32'sd450; a7_cl30_21mult = 32'sd980; b0_cl30_21mult = 32'sd560; b1_cl30_21mult = 32'sd152; b2_cl30_21mult = -32'sd714; b3_cl30_21mult = -32'sd670; b4_cl30_21mult = -32'sd424; b5_cl30_21mult = -32'sd758; b6_cl30_21mult = 32'sd126; b7_cl30_21mult = 32'sd490;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== 64'sd804532) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=4 k=0 got=%0d exp=%0d", out0_cl30_21mult, 64'sd804532); $finish(1); end
        if (out1_cl30_21mult !== -64'sd1196796) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=4 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd1196796); $finish(1); end
        if (out2_cl30_21mult !== -64'sd1561120) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=4 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd1561120); $finish(1); end
        if (out3_cl30_21mult !== -64'sd96228) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=4 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd96228); $finish(1); end
        if (out4_cl30_21mult !== 64'sd765668) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=4 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd765668); $finish(1); end
        if (out5_cl30_21mult !== 64'sd967052) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=4 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd967052); $finish(1); end
        if (out6_cl30_21mult !== 64'sd1419768) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=4 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd1419768); $finish(1); end
        if (out7_cl30_21mult !== 64'sd6760) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=4 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd6760); $finish(1); end
        a0_cl30_21mult = 32'sd532; a1_cl30_21mult = -32'sd760; a2_cl30_21mult = 32'sd84; a3_cl30_21mult = 32'sd166; a4_cl30_21mult = -32'sd400; a5_cl30_21mult = -32'sd424; a6_cl30_21mult = 32'sd64; a7_cl30_21mult = -32'sd300; b0_cl30_21mult = -32'sd180; b1_cl30_21mult = 32'sd448; b2_cl30_21mult = -32'sd686; b3_cl30_21mult = 32'sd168; b4_cl30_21mult = -32'sd136; b5_cl30_21mult = 32'sd650; b6_cl30_21mult = 32'sd508; b7_cl30_21mult = -32'sd170;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd275264) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=5 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd275264); $finish(1); end
        if (out1_cl30_21mult !== 64'sd728092) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=5 k=1 got=%0d exp=%0d", out1_cl30_21mult, 64'sd728092); $finish(1); end
        if (out2_cl30_21mult !== -64'sd510544) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=5 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd510544); $finish(1); end
        if (out3_cl30_21mult !== 64'sd909016) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=5 k=3 got=%0d exp=%0d", out3_cl30_21mult, 64'sd909016); $finish(1); end
        if (out4_cl30_21mult !== -64'sd139204) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=5 k=4 got=%0d exp=%0d", out4_cl30_21mult, -64'sd139204); $finish(1); end
        if (out5_cl30_21mult !== 64'sd586736) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=5 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd586736); $finish(1); end
        if (out6_cl30_21mult !== -64'sd211420) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=5 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd211420); $finish(1); end
        if (out7_cl30_21mult !== -64'sd829088) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=5 k=7 got=%0d exp=%0d", out7_cl30_21mult, -64'sd829088); $finish(1); end
        a0_cl30_21mult = -32'sd802; a1_cl30_21mult = 32'sd636; a2_cl30_21mult = 32'sd372; a3_cl30_21mult = 32'sd14; a4_cl30_21mult = -32'sd520; a5_cl30_21mult = -32'sd686; a6_cl30_21mult = -32'sd560; a7_cl30_21mult = -32'sd900; b0_cl30_21mult = 32'sd450; b1_cl30_21mult = 32'sd184; b2_cl30_21mult = 32'sd118; b3_cl30_21mult = -32'sd426; b4_cl30_21mult = 32'sd996; b5_cl30_21mult = 32'sd368; b6_cl30_21mult = -32'sd682; b7_cl30_21mult = -32'sd440;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd1237408) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=6 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd1237408); $finish(1); end
        if (out1_cl30_21mult !== -64'sd1053340) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=6 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd1053340); $finish(1); end
        if (out2_cl30_21mult !== -64'sd1142508) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=6 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd1142508); $finish(1); end
        if (out3_cl30_21mult !== -64'sd986980) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=6 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd986980); $finish(1); end
        if (out4_cl30_21mult !== -64'sd1237384) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=6 k=4 got=%0d exp=%0d", out4_cl30_21mult, -64'sd1237384); $finish(1); end
        if (out5_cl30_21mult !== 64'sd147072) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=6 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd147072); $finish(1); end
        if (out6_cl30_21mult !== 64'sd568480) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=6 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd568480); $finish(1); end
        if (out7_cl30_21mult !== -64'sd409396) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=6 k=7 got=%0d exp=%0d", out7_cl30_21mult, -64'sd409396); $finish(1); end
        a0_cl30_21mult = 32'sd624; a1_cl30_21mult = 32'sd438; a2_cl30_21mult = 32'sd24; a3_cl30_21mult = -32'sd380; a4_cl30_21mult = -32'sd316; a5_cl30_21mult = -32'sd544; a6_cl30_21mult = -32'sd406; a7_cl30_21mult = -32'sd842; b0_cl30_21mult = 32'sd154; b1_cl30_21mult = -32'sd202; b2_cl30_21mult = -32'sd54; b3_cl30_21mult = -32'sd562; b4_cl30_21mult = -32'sd370; b5_cl30_21mult = 32'sd592; b6_cl30_21mult = -32'sd982; b7_cl30_21mult = -32'sd786;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd828772) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=7 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd828772); $finish(1); end
        if (out1_cl30_21mult !== -64'sd782196) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=7 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd782196); $finish(1); end
        if (out2_cl30_21mult !== -64'sd583888) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=7 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd583888); $finish(1); end
        if (out3_cl30_21mult !== -64'sd642656) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=7 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd642656); $finish(1); end
        if (out4_cl30_21mult !== -64'sd947512) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=7 k=4 got=%0d exp=%0d", out4_cl30_21mult, -64'sd947512); $finish(1); end
        if (out5_cl30_21mult !== 64'sd178124) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=7 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd178124); $finish(1); end
        if (out6_cl30_21mult !== -64'sd344732) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=7 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd344732); $finish(1); end
        if (out7_cl30_21mult !== -64'sd693628) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=7 k=7 got=%0d exp=%0d", out7_cl30_21mult, -64'sd693628); $finish(1); end
        a0_cl30_21mult = 32'sd586; a1_cl30_21mult = -32'sd834; a2_cl30_21mult = -32'sd372; a3_cl30_21mult = -32'sd458; a4_cl30_21mult = -32'sd16; a5_cl30_21mult = -32'sd632; a6_cl30_21mult = 32'sd546; a7_cl30_21mult = 32'sd730; b0_cl30_21mult = 32'sd444; b1_cl30_21mult = -32'sd840; b2_cl30_21mult = -32'sd156; b3_cl30_21mult = -32'sd478; b4_cl30_21mult = -32'sd880; b5_cl30_21mult = -32'sd294; b6_cl30_21mult = 32'sd802; b7_cl30_21mult = -32'sd596;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== 64'sd625312) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=8 k=0 got=%0d exp=%0d", out0_cl30_21mult, 64'sd625312); $finish(1); end
        if (out1_cl30_21mult !== -64'sd677492) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=8 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd677492); $finish(1); end
        if (out2_cl30_21mult !== -64'sd548248) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=8 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd548248); $finish(1); end
        if (out3_cl30_21mult !== -64'sd952360) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=8 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd952360); $finish(1); end
        if (out4_cl30_21mult !== -64'sd945664) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=8 k=4 got=%0d exp=%0d", out4_cl30_21mult, -64'sd945664); $finish(1); end
        if (out5_cl30_21mult !== 64'sd53428) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=8 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd53428); $finish(1); end
        if (out6_cl30_21mult !== 64'sd1088568) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=8 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd1088568); $finish(1); end
        if (out7_cl30_21mult !== -64'sd949916) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=8 k=7 got=%0d exp=%0d", out7_cl30_21mult, -64'sd949916); $finish(1); end
        a0_cl30_21mult = 32'sd354; a1_cl30_21mult = 32'sd944; a2_cl30_21mult = -32'sd788; a3_cl30_21mult = 32'sd622; a4_cl30_21mult = 32'sd702; a5_cl30_21mult = 32'sd320; a6_cl30_21mult = 32'sd522; a7_cl30_21mult = -32'sd82; b0_cl30_21mult = 32'sd28; b1_cl30_21mult = 32'sd622; b2_cl30_21mult = -32'sd612; b3_cl30_21mult = -32'sd126; b4_cl30_21mult = 32'sd538; b5_cl30_21mult = 32'sd610; b6_cl30_21mult = -32'sd244; b7_cl30_21mult = -32'sd450;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== 64'sd1430652) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=9 k=0 got=%0d exp=%0d", out0_cl30_21mult, 64'sd1430652); $finish(1); end
        if (out1_cl30_21mult !== -64'sd274500) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=9 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd274500); $finish(1); end
        if (out2_cl30_21mult !== -64'sd486436) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=9 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd486436); $finish(1); end
        if (out3_cl30_21mult !== -64'sd78296) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=9 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd78296); $finish(1); end
        if (out4_cl30_21mult !== 64'sd1368212) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=9 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd1368212); $finish(1); end
        if (out5_cl30_21mult !== -64'sd194652) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=9 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd194652); $finish(1); end
        if (out6_cl30_21mult !== -64'sd961624) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=9 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd961624); $finish(1); end
        if (out7_cl30_21mult !== 64'sd855456) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=9 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd855456); $finish(1); end
        a0_cl30_21mult = -32'sd528; a1_cl30_21mult = -32'sd872; a2_cl30_21mult = -32'sd612; a3_cl30_21mult = -32'sd302; a4_cl30_21mult = 32'sd164; a5_cl30_21mult = -32'sd158; a6_cl30_21mult = 32'sd282; a7_cl30_21mult = 32'sd618; b0_cl30_21mult = 32'sd220; b1_cl30_21mult = -32'sd80; b2_cl30_21mult = 32'sd934; b3_cl30_21mult = -32'sd62; b4_cl30_21mult = -32'sd704; b5_cl30_21mult = -32'sd914; b6_cl30_21mult = -32'sd870; b7_cl30_21mult = -32'sd244;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd500468) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=10 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd500468); $finish(1); end
        if (out1_cl30_21mult !== 64'sd397984) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=10 k=1 got=%0d exp=%0d", out1_cl30_21mult, 64'sd397984); $finish(1); end
        if (out2_cl30_21mult !== -64'sd1180036) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=10 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd1180036); $finish(1); end
        if (out3_cl30_21mult !== -64'sd1767408) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=10 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd1767408); $finish(1); end
        if (out4_cl30_21mult !== 64'sd1425840) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=10 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd1425840); $finish(1); end
        if (out5_cl30_21mult !== 64'sd628524) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=10 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd628524); $finish(1); end
        if (out6_cl30_21mult !== 64'sd696168) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=10 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd696168); $finish(1); end
        if (out7_cl30_21mult !== 64'sd791516) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=10 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd791516); $finish(1); end
        a0_cl30_21mult = -32'sd204; a1_cl30_21mult = -32'sd398; a2_cl30_21mult = -32'sd912; a3_cl30_21mult = 32'sd810; a4_cl30_21mult = -32'sd622; a5_cl30_21mult = -32'sd308; a6_cl30_21mult = 32'sd484; a7_cl30_21mult = 32'sd866; b0_cl30_21mult = 32'sd26; b1_cl30_21mult = 32'sd142; b2_cl30_21mult = 32'sd496; b3_cl30_21mult = 32'sd320; b4_cl30_21mult = -32'sd558; b5_cl30_21mult = 32'sd568; b6_cl30_21mult = -32'sd136; b7_cl30_21mult = 32'sd448;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd573496) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=11 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd573496); $finish(1); end
        if (out1_cl30_21mult !== 64'sd1080388) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=11 k=1 got=%0d exp=%0d", out1_cl30_21mult, 64'sd1080388); $finish(1); end
        if (out2_cl30_21mult !== -64'sd368036) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=11 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd368036); $finish(1); end
        if (out3_cl30_21mult !== -64'sd640984) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=11 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd640984); $finish(1); end
        if (out4_cl30_21mult !== -64'sd840700) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=11 k=4 got=%0d exp=%0d", out4_cl30_21mult, -64'sd840700); $finish(1); end
        if (out5_cl30_21mult !== -64'sd99472) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=11 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd99472); $finish(1); end
        if (out6_cl30_21mult !== 64'sd243764) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=11 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd243764); $finish(1); end
        if (out7_cl30_21mult !== 64'sd73744) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=11 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd73744); $finish(1); end
        a0_cl30_21mult = -32'sd50; a1_cl30_21mult = 32'sd148; a2_cl30_21mult = 32'sd86; a3_cl30_21mult = 32'sd290; a4_cl30_21mult = -32'sd296; a5_cl30_21mult = 32'sd180; a6_cl30_21mult = -32'sd342; a7_cl30_21mult = -32'sd894; b0_cl30_21mult = -32'sd510; b1_cl30_21mult = 32'sd174; b2_cl30_21mult = 32'sd18; b3_cl30_21mult = 32'sd16; b4_cl30_21mult = -32'sd196; b5_cl30_21mult = 32'sd670; b6_cl30_21mult = -32'sd114; b7_cl30_21mult = 32'sd52;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd6924) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=12 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd6924); $finish(1); end
        if (out1_cl30_21mult !== -64'sd1428) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=12 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd1428); $finish(1); end
        if (out2_cl30_21mult !== -64'sd649184) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=12 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd649184); $finish(1); end
        if (out3_cl30_21mult !== -64'sd209788) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=12 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd209788); $finish(1); end
        if (out4_cl30_21mult !== 64'sd224176) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=12 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd224176); $finish(1); end
        if (out5_cl30_21mult !== -64'sd118772) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=12 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd118772); $finish(1); end
        if (out6_cl30_21mult !== -64'sd170688) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=12 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd170688); $finish(1); end
        if (out7_cl30_21mult !== 64'sd254524) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=12 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd254524); $finish(1); end
        a0_cl30_21mult = 32'sd944; a1_cl30_21mult = -32'sd542; a2_cl30_21mult = 32'sd6; a3_cl30_21mult = -32'sd832; a4_cl30_21mult = -32'sd858; a5_cl30_21mult = -32'sd236; a6_cl30_21mult = -32'sd490; a7_cl30_21mult = -32'sd84; b0_cl30_21mult = 32'sd430; b1_cl30_21mult = -32'sd34; b2_cl30_21mult = 32'sd780; b3_cl30_21mult = 32'sd268; b4_cl30_21mult = 32'sd342; b5_cl30_21mult = -32'sd890; b6_cl30_21mult = -32'sd308; b7_cl30_21mult = 32'sd518;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== 64'sd41120) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=13 k=0 got=%0d exp=%0d", out0_cl30_21mult, 64'sd41120); $finish(1); end
        if (out1_cl30_21mult !== -64'sd1532108) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=13 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd1532108); $finish(1); end
        if (out2_cl30_21mult !== 64'sd86024) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=13 k=2 got=%0d exp=%0d", out2_cl30_21mult, 64'sd86024); $finish(1); end
        if (out3_cl30_21mult !== -64'sd637084) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=13 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd637084); $finish(1); end
        if (out4_cl30_21mult !== 64'sd1262104) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=13 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd1262104); $finish(1); end
        if (out5_cl30_21mult !== -64'sd706188) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=13 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd706188); $finish(1); end
        if (out6_cl30_21mult !== -64'sd911788) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=13 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd911788); $finish(1); end
        if (out7_cl30_21mult !== 64'sd311400) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=13 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd311400); $finish(1); end
        a0_cl30_21mult = 32'sd302; a1_cl30_21mult = 32'sd174; a2_cl30_21mult = -32'sd900; a3_cl30_21mult = 32'sd828; a4_cl30_21mult = -32'sd396; a5_cl30_21mult = 32'sd694; a6_cl30_21mult = -32'sd68; a7_cl30_21mult = 32'sd826; b0_cl30_21mult = 32'sd418; b1_cl30_21mult = -32'sd460; b2_cl30_21mult = 32'sd18; b3_cl30_21mult = 32'sd962; b4_cl30_21mult = -32'sd308; b5_cl30_21mult = 32'sd602; b6_cl30_21mult = -32'sd786; b7_cl30_21mult = -32'sd926;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd350932) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=14 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd350932); $finish(1); end
        if (out1_cl30_21mult !== 64'sd1425424) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=14 k=1 got=%0d exp=%0d", out1_cl30_21mult, 64'sd1425424); $finish(1); end
        if (out2_cl30_21mult !== -64'sd258200) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=14 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd258200); $finish(1); end
        if (out3_cl30_21mult !== 64'sd842596) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=14 k=3 got=%0d exp=%0d", out3_cl30_21mult, 64'sd842596); $finish(1); end
        if (out4_cl30_21mult !== 64'sd846184) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=14 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd846184); $finish(1); end
        if (out5_cl30_21mult !== -64'sd1197516) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=14 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd1197516); $finish(1); end
        if (out6_cl30_21mult !== -64'sd353380) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=14 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd353380); $finish(1); end
        if (out7_cl30_21mult !== -64'sd146536) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=14 k=7 got=%0d exp=%0d", out7_cl30_21mult, -64'sd146536); $finish(1); end
        a0_cl30_21mult = 32'sd648; a1_cl30_21mult = -32'sd818; a2_cl30_21mult = 32'sd968; a3_cl30_21mult = -32'sd758; a4_cl30_21mult = 32'sd342; a5_cl30_21mult = 32'sd850; a6_cl30_21mult = 32'sd428; a7_cl30_21mult = -32'sd638; b0_cl30_21mult = 32'sd458; b1_cl30_21mult = -32'sd54; b2_cl30_21mult = 32'sd880; b3_cl30_21mult = 32'sd20; b4_cl30_21mult = 32'sd740; b5_cl30_21mult = -32'sd756; b6_cl30_21mult = 32'sd146; b7_cl30_21mult = 32'sd956;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== 64'sd2651076) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=15 k=0 got=%0d exp=%0d", out0_cl30_21mult, 64'sd2651076); $finish(1); end
        if (out1_cl30_21mult !== -64'sd524504) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=15 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd524504); $finish(1); end
        if (out2_cl30_21mult !== 64'sd2518008) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=15 k=2 got=%0d exp=%0d", out2_cl30_21mult, 64'sd2518008); $finish(1); end
        if (out3_cl30_21mult !== -64'sd1594608) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=15 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd1594608); $finish(1); end
        if (out4_cl30_21mult !== 64'sd1802560) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=15 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd1802560); $finish(1); end
        if (out5_cl30_21mult !== -64'sd1170636) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=15 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd1170636); $finish(1); end
        if (out6_cl30_21mult !== -64'sd597612) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=15 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd597612); $finish(1); end
        if (out7_cl30_21mult !== -64'sd385528) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=15 k=7 got=%0d exp=%0d", out7_cl30_21mult, -64'sd385528); $finish(1); end
        a0_cl30_21mult = -32'sd858; a1_cl30_21mult = 32'sd932; a2_cl30_21mult = 32'sd920; a3_cl30_21mult = 32'sd32; a4_cl30_21mult = 32'sd816; a5_cl30_21mult = 32'sd296; a6_cl30_21mult = -32'sd542; a7_cl30_21mult = -32'sd166; b0_cl30_21mult = 32'sd774; b1_cl30_21mult = 32'sd612; b2_cl30_21mult = -32'sd496; b3_cl30_21mult = 32'sd234; b4_cl30_21mult = 32'sd176; b5_cl30_21mult = -32'sd440; b6_cl30_21mult = 32'sd330; b7_cl30_21mult = 32'sd178;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd75252) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=16 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd75252); $finish(1); end
        if (out1_cl30_21mult !== 64'sd527512) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=16 k=1 got=%0d exp=%0d", out1_cl30_21mult, 64'sd527512); $finish(1); end
        if (out2_cl30_21mult !== 64'sd1097208) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=16 k=2 got=%0d exp=%0d", out2_cl30_21mult, 64'sd1097208); $finish(1); end
        if (out3_cl30_21mult !== -64'sd944484) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=16 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd944484); $finish(1); end
        if (out4_cl30_21mult !== -64'sd42740) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=16 k=4 got=%0d exp=%0d", out4_cl30_21mult, -64'sd42740); $finish(1); end
        if (out5_cl30_21mult !== 64'sd162556) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=16 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd162556); $finish(1); end
        if (out6_cl30_21mult !== 64'sd11656) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=16 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd11656); $finish(1); end
        if (out7_cl30_21mult !== 64'sd442840) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=16 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd442840); $finish(1); end
        a0_cl30_21mult = -32'sd80; a1_cl30_21mult = 32'sd248; a2_cl30_21mult = -32'sd464; a3_cl30_21mult = 32'sd582; a4_cl30_21mult = -32'sd322; a5_cl30_21mult = -32'sd552; a6_cl30_21mult = -32'sd834; a7_cl30_21mult = 32'sd196; b0_cl30_21mult = 32'sd98; b1_cl30_21mult = -32'sd188; b2_cl30_21mult = 32'sd442; b3_cl30_21mult = 32'sd326; b4_cl30_21mult = 32'sd546; b5_cl30_21mult = -32'sd816; b6_cl30_21mult = -32'sd884; b7_cl30_21mult = -32'sd800;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd1655984) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=17 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd1655984); $finish(1); end
        if (out1_cl30_21mult !== -64'sd610228) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=17 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd610228); $finish(1); end
        if (out2_cl30_21mult !== -64'sd348916) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=17 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd348916); $finish(1); end
        if (out3_cl30_21mult !== 64'sd610532) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=17 k=3 got=%0d exp=%0d", out3_cl30_21mult, 64'sd610532); $finish(1); end
        if (out4_cl30_21mult !== 64'sd799128) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=17 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd799128); $finish(1); end
        if (out5_cl30_21mult !== -64'sd614380) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=17 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd614380); $finish(1); end
        if (out6_cl30_21mult !== -64'sd62320) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=17 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd62320); $finish(1); end
        if (out7_cl30_21mult !== 64'sd98928) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=17 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd98928); $finish(1); end
        a0_cl30_21mult = 32'sd740; a1_cl30_21mult = 32'sd792; a2_cl30_21mult = 32'sd56; a3_cl30_21mult = -32'sd498; a4_cl30_21mult = 32'sd384; a5_cl30_21mult = 32'sd704; a6_cl30_21mult = 32'sd628; a7_cl30_21mult = -32'sd224; b0_cl30_21mult = 32'sd820; b1_cl30_21mult = 32'sd820; b2_cl30_21mult = -32'sd974; b3_cl30_21mult = 32'sd430; b4_cl30_21mult = -32'sd152; b5_cl30_21mult = -32'sd390; b6_cl30_21mult = -32'sd548; b7_cl30_21mult = 32'sd440;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== 64'sd2074732) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=18 k=0 got=%0d exp=%0d", out0_cl30_21mult, 64'sd2074732); $finish(1); end
        if (out1_cl30_21mult !== 64'sd1360892) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=18 k=1 got=%0d exp=%0d", out1_cl30_21mult, 64'sd1360892); $finish(1); end
        if (out2_cl30_21mult !== 64'sd586176) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=18 k=2 got=%0d exp=%0d", out2_cl30_21mult, 64'sd586176); $finish(1); end
        if (out3_cl30_21mult !== -64'sd563608) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=18 k=3 got=%0d exp=%0d", out3_cl30_21mult, -64'sd563608); $finish(1); end
        if (out4_cl30_21mult !== 64'sd212664) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=18 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd212664); $finish(1); end
        if (out5_cl30_21mult !== -64'sd386536) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=18 k=5 got=%0d exp=%0d", out5_cl30_21mult, -64'sd386536); $finish(1); end
        if (out6_cl30_21mult !== 64'sd748244) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=18 k=6 got=%0d exp=%0d", out6_cl30_21mult, 64'sd748244); $finish(1); end
        if (out7_cl30_21mult !== 64'sd1171216) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=18 k=7 got=%0d exp=%0d", out7_cl30_21mult, 64'sd1171216); $finish(1); end
        a0_cl30_21mult = 32'sd342; a1_cl30_21mult = -32'sd150; a2_cl30_21mult = 32'sd800; a3_cl30_21mult = 32'sd834; a4_cl30_21mult = 32'sd114; a5_cl30_21mult = -32'sd208; a6_cl30_21mult = 32'sd388; a7_cl30_21mult = -32'sd592; b0_cl30_21mult = 32'sd328; b1_cl30_21mult = 32'sd436; b2_cl30_21mult = -32'sd174; b3_cl30_21mult = 32'sd798; b4_cl30_21mult = 32'sd144; b5_cl30_21mult = 32'sd910; b6_cl30_21mult = 32'sd920; b7_cl30_21mult = -32'sd64;
        @(posedge clk); #1;
        if (out0_cl30_21mult !== -64'sd947108) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=19 k=0 got=%0d exp=%0d", out0_cl30_21mult, -64'sd947108); $finish(1); end
        if (out1_cl30_21mult !== -64'sd247824) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=19 k=1 got=%0d exp=%0d", out1_cl30_21mult, -64'sd247824); $finish(1); end
        if (out2_cl30_21mult !== -64'sd854848) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=19 k=2 got=%0d exp=%0d", out2_cl30_21mult, -64'sd854848); $finish(1); end
        if (out3_cl30_21mult !== 64'sd675664) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=19 k=3 got=%0d exp=%0d", out3_cl30_21mult, 64'sd675664); $finish(1); end
        if (out4_cl30_21mult !== 64'sd1370132) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=19 k=4 got=%0d exp=%0d", out4_cl30_21mult, 64'sd1370132); $finish(1); end
        if (out5_cl30_21mult !== 64'sd577540) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=19 k=5 got=%0d exp=%0d", out5_cl30_21mult, 64'sd577540); $finish(1); end
        if (out6_cl30_21mult !== -64'sd596496) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=19 k=6 got=%0d exp=%0d", out6_cl30_21mult, -64'sd596496); $finish(1); end
        if (out7_cl30_21mult !== -64'sd738020) begin $display("RTL_MISMATCH kernel=cl30_21mult trial=19 k=7 got=%0d exp=%0d", out7_cl30_21mult, -64'sd738020); $finish(1); end
        a0_dual_quat_24mult = 32'sd998; a1_dual_quat_24mult = -32'sd38; a2_dual_quat_24mult = 32'sd334; a3_dual_quat_24mult = 32'sd818; a4_dual_quat_24mult = -32'sd262; a5_dual_quat_24mult = -32'sd404; a6_dual_quat_24mult = -32'sd294; a7_dual_quat_24mult = -32'sd572; b0_dual_quat_24mult = -32'sd78; b1_dual_quat_24mult = 32'sd158; b2_dual_quat_24mult = -32'sd258; b3_dual_quat_24mult = -32'sd118; b4_dual_quat_24mult = 32'sd440; b5_dual_quat_24mult = -32'sd464; b6_dual_quat_24mult = 32'sd862; b7_dual_quat_24mult = -32'sd668;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd110856) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=0 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd110856); $finish(1); end
        if (out1_dual_quat_24mult !== 64'sd332280) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=0 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, 64'sd332280); $finish(1); end
        if (out2_dual_quat_24mult !== -64'sd158776) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=0 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, -64'sd158776); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd224536) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=0 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd224536); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd620924) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=0 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd620924); $finish(1); end
        if (out5_dual_quat_24mult !== -64'sd1530788) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=0 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, -64'sd1530788); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd554780) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=0 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd554780); $finish(1); end
        if (out7_dual_quat_24mult !== 64'sd41692) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=0 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, 64'sd41692); $finish(1); end
        a0_dual_quat_24mult = -32'sd710; a1_dual_quat_24mult = -32'sd442; a2_dual_quat_24mult = 32'sd478; a3_dual_quat_24mult = 32'sd592; a4_dual_quat_24mult = 32'sd834; a5_dual_quat_24mult = -32'sd332; a6_dual_quat_24mult = -32'sd544; a7_dual_quat_24mult = 32'sd192; b0_dual_quat_24mult = 32'sd772; b1_dual_quat_24mult = -32'sd116; b2_dual_quat_24mult = -32'sd778; b3_dual_quat_24mult = -32'sd256; b4_dual_quat_24mult = -32'sd500; b5_dual_quat_24mult = -32'sd724; b6_dual_quat_24mult = -32'sd156; b7_dual_quat_24mult = -32'sd754;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== -64'sd75956) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=1 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, -64'sd75956); $finish(1); end
        if (out1_dual_quat_24mult !== 64'sd79344) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=1 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, 64'sd79344); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd739572) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=1 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd739572); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd1038108) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=1 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd1038108); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd787184) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=1 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd787184); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd402572) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=1 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd402572); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd2066200) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=1 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd2066200); $finish(1); end
        if (out7_dual_quat_24mult !== 64'sd784276) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=1 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, 64'sd784276); $finish(1); end
        a0_dual_quat_24mult = -32'sd956; a1_dual_quat_24mult = 32'sd70; a2_dual_quat_24mult = 32'sd264; a3_dual_quat_24mult = -32'sd674; a4_dual_quat_24mult = 32'sd150; a5_dual_quat_24mult = -32'sd938; a6_dual_quat_24mult = 32'sd926; a7_dual_quat_24mult = 32'sd344; b0_dual_quat_24mult = -32'sd932; b1_dual_quat_24mult = -32'sd534; b2_dual_quat_24mult = 32'sd18; b3_dual_quat_24mult = 32'sd782; b4_dual_quat_24mult = 32'sd914; b5_dual_quat_24mult = 32'sd298; b6_dual_quat_24mult = 32'sd22; b7_dual_quat_24mult = -32'sd154;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd1450688) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=2 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd1450688); $finish(1); end
        if (out1_dual_quat_24mult !== 64'sd663844) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=2 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, 64'sd663844); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd41920) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=2 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd41920); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd22812) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=2 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd22812); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd1930616) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=2 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd1930616); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd1265320) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=2 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd1265320); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd280320) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=2 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd280320); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd271652) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=2 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd271652); $finish(1); end
        a0_dual_quat_24mult = 32'sd24; a1_dual_quat_24mult = -32'sd818; a2_dual_quat_24mult = -32'sd898; a3_dual_quat_24mult = -32'sd506; a4_dual_quat_24mult = 32'sd890; a5_dual_quat_24mult = -32'sd6; a6_dual_quat_24mult = -32'sd588; a7_dual_quat_24mult = 32'sd560; b0_dual_quat_24mult = -32'sd700; b1_dual_quat_24mult = -32'sd602; b2_dual_quat_24mult = -32'sd80; b3_dual_quat_24mult = 32'sd70; b4_dual_quat_24mult = 32'sd954; b5_dual_quat_24mult = -32'sd290; b6_dual_quat_24mult = -32'sd954; b7_dual_quat_24mult = -32'sd474;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== -64'sd545656) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=3 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, -64'sd545656); $finish(1); end
        if (out1_dual_quat_24mult !== 64'sd454812) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=3 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, 64'sd454812); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd988552) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=3 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd988552); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd119276) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=3 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd119276); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd2023712) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=3 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd2023712); $finish(1); end
        if (out5_dual_quat_24mult !== -64'sd1372344) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=3 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, -64'sd1372344); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd1116880) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=3 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd1116880); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd657344) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=3 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd657344); $finish(1); end
        a0_dual_quat_24mult = 32'sd440; a1_dual_quat_24mult = -32'sd786; a2_dual_quat_24mult = -32'sd718; a3_dual_quat_24mult = -32'sd742; a4_dual_quat_24mult = 32'sd658; a5_dual_quat_24mult = 32'sd920; a6_dual_quat_24mult = 32'sd586; a7_dual_quat_24mult = -32'sd52; b0_dual_quat_24mult = -32'sd422; b1_dual_quat_24mult = -32'sd406; b2_dual_quat_24mult = 32'sd350; b3_dual_quat_24mult = 32'sd748; b4_dual_quat_24mult = 32'sd88; b5_dual_quat_24mult = -32'sd932; b6_dual_quat_24mult = 32'sd668; b7_dual_quat_24mult = -32'sd184;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd301520) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=4 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd301520); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd124312) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=4 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd124312); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd1346176) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=4 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd1346176); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd75636) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=4 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd75636); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd421096) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=4 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd421096); $finish(1); end
        if (out5_dual_quat_24mult !== -64'sd50340) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=4 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, -64'sd50340); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd93616) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=4 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd93616); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd266436) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=4 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd266436); $finish(1); end
        a0_dual_quat_24mult = -32'sd84; a1_dual_quat_24mult = -32'sd636; a2_dual_quat_24mult = -32'sd326; a3_dual_quat_24mult = 32'sd170; a4_dual_quat_24mult = 32'sd834; a5_dual_quat_24mult = -32'sd782; a6_dual_quat_24mult = -32'sd264; a7_dual_quat_24mult = 32'sd686; b0_dual_quat_24mult = -32'sd800; b1_dual_quat_24mult = -32'sd86; b2_dual_quat_24mult = 32'sd52; b3_dual_quat_24mult = -32'sd936; b4_dual_quat_24mult = -32'sd306; b5_dual_quat_24mult = -32'sd832; b6_dual_quat_24mult = -32'sd54; b7_dual_quat_24mult = 32'sd978;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd188576) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=5 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd188576); $finish(1); end
        if (out1_dual_quat_24mult !== 64'sd812320) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=5 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, 64'sd812320); $finish(1); end
        if (out2_dual_quat_24mult !== -64'sd353484) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=5 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, -64'sd353484); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd118484) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=5 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd118484); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd765940) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=5 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd765940); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd720164) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=5 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd720164); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd48480) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=5 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd48480); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd1763852) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=5 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd1763852); $finish(1); end
        a0_dual_quat_24mult = 32'sd304; a1_dual_quat_24mult = 32'sd442; a2_dual_quat_24mult = 32'sd332; a3_dual_quat_24mult = -32'sd934; a4_dual_quat_24mult = -32'sd6; a5_dual_quat_24mult = 32'sd592; a6_dual_quat_24mult = 32'sd340; a7_dual_quat_24mult = -32'sd864; b0_dual_quat_24mult = -32'sd672; b1_dual_quat_24mult = -32'sd776; b2_dual_quat_24mult = -32'sd370; b3_dual_quat_24mult = 32'sd426; b4_dual_quat_24mult = -32'sd18; b5_dual_quat_24mult = 32'sd682; b6_dual_quat_24mult = 32'sd888; b7_dual_quat_24mult = -32'sd540;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd659428) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=6 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd659428); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd737076) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=6 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd737076); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd200908) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=6 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd200908); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd851244) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=6 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd851244); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd148804) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=6 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd148804); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd281476) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=6 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd281476); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd57680) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=6 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd57680); $finish(1); end
        if (out7_dual_quat_24mult !== 64'sd641576) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=6 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, 64'sd641576); $finish(1); end
        a0_dual_quat_24mult = -32'sd126; a1_dual_quat_24mult = -32'sd720; a2_dual_quat_24mult = -32'sd246; a3_dual_quat_24mult = -32'sd462; a4_dual_quat_24mult = -32'sd742; a5_dual_quat_24mult = -32'sd960; a6_dual_quat_24mult = -32'sd650; a7_dual_quat_24mult = -32'sd484; b0_dual_quat_24mult = 32'sd366; b1_dual_quat_24mult = -32'sd708; b2_dual_quat_24mult = -32'sd280; b3_dual_quat_24mult = -32'sd794; b4_dual_quat_24mult = -32'sd290; b5_dual_quat_24mult = -32'sd242; b6_dual_quat_24mult = -32'sd280; b7_dual_quat_24mult = -32'sd584;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== -64'sd991584) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=7 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, -64'sd991584); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd108348) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=7 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd108348); $finish(1); end
        if (out2_dual_quat_24mult !== -64'sd299340) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=7 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, -64'sd299340); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd41616) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=7 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd41616); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd1993936) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=7 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd1993936); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd808152) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=7 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd808152); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd651764) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=7 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd651764); $finish(1); end
        if (out7_dual_quat_24mult !== 64'sd570236) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=7 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, 64'sd570236); $finish(1); end
        a0_dual_quat_24mult = -32'sd406; a1_dual_quat_24mult = 32'sd426; a2_dual_quat_24mult = -32'sd772; a3_dual_quat_24mult = -32'sd756; a4_dual_quat_24mult = -32'sd790; a5_dual_quat_24mult = -32'sd520; a6_dual_quat_24mult = 32'sd74; a7_dual_quat_24mult = -32'sd350; b0_dual_quat_24mult = 32'sd252; b1_dual_quat_24mult = -32'sd786; b2_dual_quat_24mult = -32'sd386; b3_dual_quat_24mult = 32'sd640; b4_dual_quat_24mult = -32'sd698; b5_dual_quat_24mult = -32'sd276; b6_dual_quat_24mult = 32'sd998; b7_dual_quat_24mult = 32'sd544;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd418372) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=8 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd418372); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd359428) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=8 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd359428); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd283748) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=8 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd283748); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd1221580) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=8 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd1221580); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd1227448) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=8 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd1227448); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd551388) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=8 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd551388); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd1042068) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=8 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd1042068); $finish(1); end
        if (out7_dual_quat_24mult !== 64'sd183984) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=8 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, 64'sd183984); $finish(1); end
        a0_dual_quat_24mult = 32'sd100; a1_dual_quat_24mult = 32'sd602; a2_dual_quat_24mult = 32'sd160; a3_dual_quat_24mult = -32'sd186; a4_dual_quat_24mult = -32'sd8; a5_dual_quat_24mult = 32'sd590; a6_dual_quat_24mult = 32'sd30; a7_dual_quat_24mult = 32'sd554; b0_dual_quat_24mult = -32'sd410; b1_dual_quat_24mult = -32'sd568; b2_dual_quat_24mult = -32'sd890; b3_dual_quat_24mult = 32'sd284; b4_dual_quat_24mult = 32'sd166; b5_dual_quat_24mult = -32'sd874; b6_dual_quat_24mult = 32'sd412; b7_dual_quat_24mult = 32'sd226;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd496160) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=9 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd496160); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd423720) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=9 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd423720); $finish(1); end
        if (out2_dual_quat_24mult !== -64'sd219920) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=9 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, -64'sd219920); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd340240) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=9 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd340240); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd726628) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=9 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd726628); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd389548) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=9 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd389548); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd393140) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=9 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd393140); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd357884) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=9 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd357884); $finish(1); end
        a0_dual_quat_24mult = -32'sd140; a1_dual_quat_24mult = 32'sd846; a2_dual_quat_24mult = 32'sd20; a3_dual_quat_24mult = 32'sd460; a4_dual_quat_24mult = -32'sd770; a5_dual_quat_24mult = 32'sd562; a6_dual_quat_24mult = 32'sd16; a7_dual_quat_24mult = -32'sd432; b0_dual_quat_24mult = -32'sd574; b1_dual_quat_24mult = -32'sd260; b2_dual_quat_24mult = 32'sd238; b3_dual_quat_24mult = -32'sd120; b4_dual_quat_24mult = 32'sd964; b5_dual_quat_24mult = 32'sd32; b6_dual_quat_24mult = 32'sd78; b7_dual_quat_24mult = -32'sd722;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd350760) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=10 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd350760); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd561084) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=10 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd561084); $finish(1); end
        if (out2_dual_quat_24mult !== -64'sd62880) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=10 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, -64'sd62880); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd40692) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=10 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd40692); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd700980) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=10 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd700980); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd739252) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=10 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd739252); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd621208) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=10 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd621208); $finish(1); end
        if (out7_dual_quat_24mult !== 64'sd1088152) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=10 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, 64'sd1088152); $finish(1); end
        a0_dual_quat_24mult = 32'sd298; a1_dual_quat_24mult = 32'sd206; a2_dual_quat_24mult = 32'sd572; a3_dual_quat_24mult = 32'sd704; a4_dual_quat_24mult = 32'sd478; a5_dual_quat_24mult = -32'sd154; a6_dual_quat_24mult = -32'sd744; a7_dual_quat_24mult = -32'sd252; b0_dual_quat_24mult = 32'sd906; b1_dual_quat_24mult = 32'sd126; b2_dual_quat_24mult = 32'sd992; b3_dual_quat_24mult = 32'sd636; b4_dual_quat_24mult = -32'sd14; b5_dual_quat_24mult = 32'sd824; b6_dual_quat_24mult = -32'sd766; b7_dual_quat_24mult = -32'sd510;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== -64'sd771136) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=11 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, -64'sd771136); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd110392) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=11 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd110392); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd771536) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=11 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd771536); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd959632) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=11 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd959632); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd1974068) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=11 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd1974068); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd187716) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=11 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd187716); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd315184) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=11 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd315184); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd774288) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=11 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd774288); $finish(1); end
        a0_dual_quat_24mult = 32'sd734; a1_dual_quat_24mult = 32'sd612; a2_dual_quat_24mult = -32'sd106; a3_dual_quat_24mult = 32'sd448; a4_dual_quat_24mult = -32'sd490; a5_dual_quat_24mult = 32'sd528; a6_dual_quat_24mult = -32'sd604; a7_dual_quat_24mult = -32'sd104; b0_dual_quat_24mult = -32'sd66; b1_dual_quat_24mult = 32'sd128; b2_dual_quat_24mult = 32'sd206; b3_dual_quat_24mult = 32'sd982; b4_dual_quat_24mult = -32'sd432; b5_dual_quat_24mult = 32'sd590; b6_dual_quat_24mult = -32'sd740; b7_dual_quat_24mult = 32'sd952;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== -64'sd544880) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=12 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, -64'sd544880); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd142820) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=12 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd142820); $finish(1); end
        if (out2_dual_quat_24mult !== -64'sd385440) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=12 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, -64'sd385440); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd830860) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=12 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd830860); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd991796) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=12 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd991796); $finish(1); end
        if (out5_dual_quat_24mult !== -64'sd269988) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=12 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, -64'sd269988); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd1408556) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=12 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd1408556); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd173344) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=12 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd173344); $finish(1); end
        a0_dual_quat_24mult = 32'sd646; a1_dual_quat_24mult = -32'sd208; a2_dual_quat_24mult = -32'sd28; a3_dual_quat_24mult = -32'sd666; a4_dual_quat_24mult = -32'sd660; a5_dual_quat_24mult = -32'sd6; a6_dual_quat_24mult = -32'sd280; a7_dual_quat_24mult = 32'sd378; b0_dual_quat_24mult = -32'sd318; b1_dual_quat_24mult = -32'sd548; b2_dual_quat_24mult = -32'sd470; b3_dual_quat_24mult = -32'sd114; b4_dual_quat_24mult = 32'sd214; b5_dual_quat_24mult = 32'sd20; b6_dual_quat_24mult = 32'sd708; b7_dual_quat_24mult = -32'sd658;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== -64'sd408496) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=13 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, -64'sd408496); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd597692) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=13 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd597692); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd46540) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=13 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd46540); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd220560) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=13 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd220560); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd157916) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=13 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd157916); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd1031528) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=13 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd1031528); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd492604) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=13 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd492604); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd909880) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=13 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd909880); $finish(1); end
        a0_dual_quat_24mult = 32'sd62; a1_dual_quat_24mult = 32'sd492; a2_dual_quat_24mult = 32'sd272; a3_dual_quat_24mult = -32'sd614; a4_dual_quat_24mult = -32'sd558; a5_dual_quat_24mult = 32'sd552; a6_dual_quat_24mult = -32'sd518; a7_dual_quat_24mult = -32'sd746; b0_dual_quat_24mult = -32'sd982; b1_dual_quat_24mult = -32'sd284; b2_dual_quat_24mult = 32'sd472; b3_dual_quat_24mult = -32'sd626; b4_dual_quat_24mult = 32'sd996; b5_dual_quat_24mult = -32'sd892; b6_dual_quat_24mult = 32'sd210; b7_dual_quat_24mult = 32'sd450;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== -64'sd433904) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=14 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, -64'sd433904); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd381216) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=14 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd381216); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd244528) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=14 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd244528); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd873608) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=14 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd873608); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd1202020) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=14 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd1202020); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd978856) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=14 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd978856); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd1412936) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=14 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd1412936); $finish(1); end
        if (out7_dual_quat_24mult !== 64'sd957612) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=14 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, 64'sd957612); $finish(1); end
        a0_dual_quat_24mult = -32'sd658; a1_dual_quat_24mult = 32'sd930; a2_dual_quat_24mult = -32'sd528; a3_dual_quat_24mult = 32'sd610; a4_dual_quat_24mult = 32'sd890; a5_dual_quat_24mult = 32'sd674; a6_dual_quat_24mult = -32'sd136; a7_dual_quat_24mult = -32'sd210; b0_dual_quat_24mult = -32'sd328; b1_dual_quat_24mult = -32'sd30; b2_dual_quat_24mult = -32'sd964; b3_dual_quat_24mult = -32'sd830; b4_dual_quat_24mult = 32'sd754; b5_dual_quat_24mult = -32'sd548; b6_dual_quat_24mult = -32'sd658; b7_dual_quat_24mult = 32'sd84;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd241032) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=15 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd241032); $finish(1); end
        if (out1_dual_quat_24mult !== 64'sd740980) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=15 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, 64'sd740980); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd1561096) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=15 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd1561096); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd566300) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=15 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd566300); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd962260) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=15 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd962260); $finish(1); end
        if (out5_dual_quat_24mult !== 64'sd1081500) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=15 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, 64'sd1081500); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd625180) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=15 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd625180); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd1820252) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=15 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd1820252); $finish(1); end
        a0_dual_quat_24mult = -32'sd814; a1_dual_quat_24mult = 32'sd470; a2_dual_quat_24mult = -32'sd334; a3_dual_quat_24mult = -32'sd526; a4_dual_quat_24mult = -32'sd14; a5_dual_quat_24mult = 32'sd708; a6_dual_quat_24mult = 32'sd770; a7_dual_quat_24mult = -32'sd394; b0_dual_quat_24mult = -32'sd90; b1_dual_quat_24mult = 32'sd362; b2_dual_quat_24mult = 32'sd204; b3_dual_quat_24mult = -32'sd416; b4_dual_quat_24mult = -32'sd124; b5_dual_quat_24mult = 32'sd56; b6_dual_quat_24mult = 32'sd296; b7_dual_quat_24mult = 32'sd216;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== -64'sd247560) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=16 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, -64'sd247560); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd90720) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=16 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd90720); $finish(1); end
        if (out2_dual_quat_24mult !== -64'sd130888) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=16 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, -64'sd130888); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd602752) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=16 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd602752); $finish(1); end
        if (out4_dual_quat_24mult !== -64'sd288924) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=16 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, -64'sd288924); $finish(1); end
        if (out5_dual_quat_24mult !== -64'sd329044) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=16 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, -64'sd329044); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd250760) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=16 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd250760); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd45800) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=16 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd45800); $finish(1); end
        a0_dual_quat_24mult = -32'sd206; a1_dual_quat_24mult = -32'sd170; a2_dual_quat_24mult = 32'sd400; a3_dual_quat_24mult = 32'sd712; a4_dual_quat_24mult = 32'sd864; a5_dual_quat_24mult = -32'sd506; a6_dual_quat_24mult = -32'sd680; a7_dual_quat_24mult = 32'sd780; b0_dual_quat_24mult = 32'sd982; b1_dual_quat_24mult = -32'sd402; b2_dual_quat_24mult = -32'sd336; b3_dual_quat_24mult = -32'sd324; b4_dual_quat_24mult = -32'sd418; b5_dual_quat_24mult = -32'sd570; b6_dual_quat_24mult = 32'sd148; b7_dual_quat_24mult = -32'sd2;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd94456) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=17 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd94456); $finish(1); end
        if (out1_dual_quat_24mult !== 64'sd25504) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=17 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, 64'sd25504); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd120712) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=17 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd120712); $finish(1); end
        if (out3_dual_quat_24mult !== 64'sd983848) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=17 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, 64'sd983848); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd600708) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=17 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd600708); $finish(1); end
        if (out5_dual_quat_24mult !== -64'sd279516) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=17 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, -64'sd279516); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd2039436) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=17 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd2039436); $finish(1); end
        if (out7_dual_quat_24mult !== 64'sd288316) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=17 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, 64'sd288316); $finish(1); end
        a0_dual_quat_24mult = -32'sd680; a1_dual_quat_24mult = 32'sd8; a2_dual_quat_24mult = 32'sd470; a3_dual_quat_24mult = -32'sd334; a4_dual_quat_24mult = 32'sd776; a5_dual_quat_24mult = -32'sd132; a6_dual_quat_24mult = 32'sd968; a7_dual_quat_24mult = -32'sd598; b0_dual_quat_24mult = 32'sd498; b1_dual_quat_24mult = 32'sd544; b2_dual_quat_24mult = -32'sd966; b3_dual_quat_24mult = 32'sd242; b4_dual_quat_24mult = -32'sd986; b5_dual_quat_24mult = 32'sd748; b6_dual_quat_24mult = 32'sd918; b7_dual_quat_24mult = 32'sd0;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd191856) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=18 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd191856); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd574840) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=18 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd574840); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd707308) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=18 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd707308); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd594300) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=18 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd594300); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd1771096) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=18 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd1771096); $finish(1); end
        if (out5_dual_quat_24mult !== -64'sd196920) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=18 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, -64'sd196920); $finish(1); end
        if (out6_dual_quat_24mult !== -64'sd1898412) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=18 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, -64'sd1898412); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd523984) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=18 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd523984); $finish(1); end
        a0_dual_quat_24mult = 32'sd968; a1_dual_quat_24mult = 32'sd998; a2_dual_quat_24mult = -32'sd318; a3_dual_quat_24mult = 32'sd92; a4_dual_quat_24mult = 32'sd808; a5_dual_quat_24mult = 32'sd182; a6_dual_quat_24mult = -32'sd876; a7_dual_quat_24mult = -32'sd216; b0_dual_quat_24mult = -32'sd538; b1_dual_quat_24mult = -32'sd718; b2_dual_quat_24mult = 32'sd500; b3_dual_quat_24mult = -32'sd500; b4_dual_quat_24mult = 32'sd104; b5_dual_quat_24mult = -32'sd468; b6_dual_quat_24mult = -32'sd522; b7_dual_quat_24mult = -32'sd950;
        @(posedge clk); #1;
        if (out0_dual_quat_24mult !== 64'sd400780) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=19 k=0 got=%0d exp=%0d", out0_dual_quat_24mult, 64'sd400780); $finish(1); end
        if (out1_dual_quat_24mult !== -64'sd1118948) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=19 k=1 got=%0d exp=%0d", out1_dual_quat_24mult, -64'sd1118948); $finish(1); end
        if (out2_dual_quat_24mult !== 64'sd1088028) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=19 k=2 got=%0d exp=%0d", out2_dual_quat_24mult, 64'sd1088028); $finish(1); end
        if (out3_dual_quat_24mult !== -64'sd262820) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=19 k=3 got=%0d exp=%0d", out3_dual_quat_24mult, -64'sd262820); $finish(1); end
        if (out4_dual_quat_24mult !== 64'sd515112) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=19 k=4 got=%0d exp=%0d", out4_dual_quat_24mult, 64'sd515112); $finish(1); end
        if (out5_dual_quat_24mult !== -64'sd131168) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=19 k=5 got=%0d exp=%0d", out5_dual_quat_24mult, -64'sd131168); $finish(1); end
        if (out6_dual_quat_24mult !== 64'sd1488052) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=19 k=6 got=%0d exp=%0d", out6_dual_quat_24mult, 64'sd1488052); $finish(1); end
        if (out7_dual_quat_24mult !== -64'sd2405572) begin $display("RTL_MISMATCH kernel=dual_quat_24mult trial=19 k=7 got=%0d exp=%0d", out7_dual_quat_24mult, -64'sd2405572); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd353; a1_sym4_matmul_44mult = 32'sd124; a2_sym4_matmul_44mult = 32'sd340; a3_sym4_matmul_44mult = 32'sd14; a4_sym4_matmul_44mult = 32'sd473; a5_sym4_matmul_44mult = -32'sd45; a6_sym4_matmul_44mult = -32'sd438; a7_sym4_matmul_44mult = -32'sd91; a8_sym4_matmul_44mult = -32'sd302; a9_sym4_matmul_44mult = 32'sd260; b0_sym4_matmul_44mult = 32'sd79; b1_sym4_matmul_44mult = -32'sd183; b2_sym4_matmul_44mult = -32'sd243; b3_sym4_matmul_44mult = -32'sd84; b4_sym4_matmul_44mult = 32'sd4; b5_sym4_matmul_44mult = 32'sd263; b6_sym4_matmul_44mult = -32'sd98; b7_sym4_matmul_44mult = 32'sd112; b8_sym4_matmul_44mult = 32'sd424; b9_sym4_matmul_44mult = 32'sd54;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd134375) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd134375); $finish(1); end
        if (out1_sym4_matmul_44mult !== 64'sd153143) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, 64'sd153143); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd162407) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd162407); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd162416) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd162416); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd29036) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd29036); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd10289) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd10289); $finish(1); end
        if (out6_sym4_matmul_44mult !== -64'sd96485) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, -64'sd96485); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd99502) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd99502); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd82576) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd82576); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd56737) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd56737); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd232695) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd232695); $finish(1); end
        if (out11_sym4_matmul_44mult !== -64'sd79042) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, -64'sd79042); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd132806) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd132806); $finish(1); end
        if (out13_sym4_matmul_44mult !== -64'sd109220) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, -64'sd109220); $finish(1); end
        if (out14_sym4_matmul_44mult !== -64'sd42180) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, -64'sd42180); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd72260) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=0 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd72260); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd78; a1_sym4_matmul_44mult = 32'sd283; a2_sym4_matmul_44mult = -32'sd170; a3_sym4_matmul_44mult = 32'sd304; a4_sym4_matmul_44mult = -32'sd83; a5_sym4_matmul_44mult = -32'sd139; a6_sym4_matmul_44mult = 32'sd268; a7_sym4_matmul_44mult = -32'sd499; a8_sym4_matmul_44mult = -32'sd147; a9_sym4_matmul_44mult = -32'sd164; b0_sym4_matmul_44mult = 32'sd23; b1_sym4_matmul_44mult = 32'sd173; b2_sym4_matmul_44mult = -32'sd173; b3_sym4_matmul_44mult = -32'sd357; b4_sym4_matmul_44mult = 32'sd81; b5_sym4_matmul_44mult = 32'sd64; b6_sym4_matmul_44mult = -32'sd444; b7_sym4_matmul_44mult = -32'sd300; b8_sym4_matmul_44mult = -32'sd21; b9_sym4_matmul_44mult = 32'sd478;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd31953) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd31953); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd136427) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd136427); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd76222) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd76222); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd51076) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd51076); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd79479) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd79479); $finish(1); end
        if (out5_sym4_matmul_44mult !== -64'sd85652) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, -64'sd85652); $finish(1); end
        if (out6_sym4_matmul_44mult !== -64'sd18199) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, -64'sd18199); $finish(1); end
        if (out7_sym4_matmul_44mult !== 64'sd66844) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, 64'sd66844); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd110849) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd110849); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd7337) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd7337); $finish(1); end
        if (out10_sym4_matmul_44mult !== 64'sd173301) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, 64'sd173301); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd62619) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd62619); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd137335) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd137335); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd137708) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd137708); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd12104) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd12104); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd302825) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=1 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd302825); $finish(1); end
        a0_sym4_matmul_44mult = 32'sd430; a1_sym4_matmul_44mult = -32'sd135; a2_sym4_matmul_44mult = -32'sd370; a3_sym4_matmul_44mult = 32'sd238; a4_sym4_matmul_44mult = -32'sd85; a5_sym4_matmul_44mult = -32'sd320; a6_sym4_matmul_44mult = -32'sd488; a7_sym4_matmul_44mult = -32'sd394; a8_sym4_matmul_44mult = -32'sd321; a9_sym4_matmul_44mult = 32'sd294; b0_sym4_matmul_44mult = 32'sd473; b1_sym4_matmul_44mult = -32'sd118; b2_sym4_matmul_44mult = -32'sd360; b3_sym4_matmul_44mult = -32'sd296; b4_sym4_matmul_44mult = 32'sd287; b5_sym4_matmul_44mult = 32'sd494; b6_sym4_matmul_44mult = -32'sd492; b7_sym4_matmul_44mult = -32'sd303; b8_sym4_matmul_44mult = 32'sd133; b9_sym4_matmul_44mult = -32'sd261;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== 64'sd282072) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, 64'sd282072); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd389361) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd389361); $finish(1); end
        if (out2_sym4_matmul_44mult !== -64'sd77726) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, -64'sd77726); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd172188) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd172188); $finish(1); end
        if (out4_sym4_matmul_44mult !== 64'sd205823) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, 64'sd205823); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd73551) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd73551); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd38666) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd38666); $finish(1); end
        if (out7_sym4_matmul_44mult !== 64'sd166588) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, 64'sd166588); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd99606) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd99606); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd84884) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd84884); $finish(1); end
        if (out10_sym4_matmul_44mult !== 64'sd51809) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, 64'sd51809); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd298339) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd298339); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd198694) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd198694); $finish(1); end
        if (out13_sym4_matmul_44mult !== -64'sd471362) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, -64'sd471362); $finish(1); end
        if (out14_sym4_matmul_44mult !== -64'sd190387) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, -64'sd190387); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd50221) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=2 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd50221); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd309; a1_sym4_matmul_44mult = 32'sd66; a2_sym4_matmul_44mult = 32'sd213; a3_sym4_matmul_44mult = -32'sd223; a4_sym4_matmul_44mult = -32'sd262; a5_sym4_matmul_44mult = -32'sd494; a6_sym4_matmul_44mult = -32'sd196; a7_sym4_matmul_44mult = 32'sd473; a8_sym4_matmul_44mult = 32'sd452; a9_sym4_matmul_44mult = 32'sd86; b0_sym4_matmul_44mult = 32'sd447; b1_sym4_matmul_44mult = -32'sd2; b2_sym4_matmul_44mult = 32'sd394; b3_sym4_matmul_44mult = -32'sd204; b4_sym4_matmul_44mult = -32'sd153; b5_sym4_matmul_44mult = 32'sd449; b6_sym4_matmul_44mult = -32'sd326; b7_sym4_matmul_44mult = -32'sd83; b8_sym4_matmul_44mult = 32'sd361; b9_sym4_matmul_44mult = -32'sd425;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd8841) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd8841); $finish(1); end
        if (out1_sym4_matmul_44mult !== 64'sd158855) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, 64'sd158855); $finish(1); end
        if (out2_sym4_matmul_44mult !== -64'sd190294) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, -64'sd190294); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd213188) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd213188); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd124626) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd124626); $finish(1); end
        if (out5_sym4_matmul_44mult !== -64'sd117956) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, -64'sd117956); $finish(1); end
        if (out6_sym4_matmul_44mult !== -64'sd121388) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, -64'sd121388); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd23086) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd23086); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd190353) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd190353); $finish(1); end
        if (out9_sym4_matmul_44mult !== 64'sd140181) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, 64'sd140181); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd13971) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd13971); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd96245) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd96245); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd61255) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd61255); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd205346) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd205346); $finish(1); end
        if (out14_sym4_matmul_44mult !== -64'sd182336) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, -64'sd182336); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd236010) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=3 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd236010); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd286; a1_sym4_matmul_44mult = -32'sd334; a2_sym4_matmul_44mult = 32'sd424; a3_sym4_matmul_44mult = 32'sd268; a4_sym4_matmul_44mult = -32'sd155; a5_sym4_matmul_44mult = -32'sd153; a6_sym4_matmul_44mult = -32'sd192; a7_sym4_matmul_44mult = 32'sd241; a8_sym4_matmul_44mult = 32'sd282; a9_sym4_matmul_44mult = -32'sd83; b0_sym4_matmul_44mult = 32'sd149; b1_sym4_matmul_44mult = 32'sd25; b2_sym4_matmul_44mult = -32'sd253; b3_sym4_matmul_44mult = 32'sd241; b4_sym4_matmul_44mult = -32'sd358; b5_sym4_matmul_44mult = -32'sd20; b6_sym4_matmul_44mult = 32'sd206; b7_sym4_matmul_44mult = -32'sd470; b8_sym4_matmul_44mult = -32'sd98; b9_sym4_matmul_44mult = 32'sd417;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd93648) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd93648); $finish(1); end
        if (out1_sym4_matmul_44mult !== 64'sd159150) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, 64'sd159150); $finish(1); end
        if (out2_sym4_matmul_44mult !== -64'sd146506) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, -64'sd146506); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd67526) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd67526); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd61204) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd61204); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd10648) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd10648); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd178328) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd178328); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd177494) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd177494); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd66340) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd66340); $finish(1); end
        if (out9_sym4_matmul_44mult !== 64'sd118646) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, 64'sd118646); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd245118) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd245118); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd164642) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd164642); $finish(1); end
        if (out12_sym4_matmul_44mult !== -64'sd56217) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, -64'sd56217); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd52698) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd52698); $finish(1); end
        if (out14_sym4_matmul_44mult !== -64'sd188370) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, -64'sd188370); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd37211) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=4 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd37211); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd178; a1_sym4_matmul_44mult = -32'sd265; a2_sym4_matmul_44mult = 32'sd388; a3_sym4_matmul_44mult = -32'sd36; a4_sym4_matmul_44mult = 32'sd95; a5_sym4_matmul_44mult = 32'sd124; a6_sym4_matmul_44mult = -32'sd337; a7_sym4_matmul_44mult = -32'sd117; a8_sym4_matmul_44mult = 32'sd115; a9_sym4_matmul_44mult = -32'sd32; b0_sym4_matmul_44mult = -32'sd321; b1_sym4_matmul_44mult = -32'sd404; b2_sym4_matmul_44mult = -32'sd198; b3_sym4_matmul_44mult = 32'sd308; b4_sym4_matmul_44mult = -32'sd42; b5_sym4_matmul_44mult = -32'sd411; b6_sym4_matmul_44mult = -32'sd313; b7_sym4_matmul_44mult = 32'sd409; b8_sym4_matmul_44mult = -32'sd352; b9_sym4_matmul_44mult = -32'sd201;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== 64'sd76286) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, 64'sd76286); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd65158) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd65158); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd315523) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd315523); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd101219) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd101219); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd81663) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd81663); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd157587) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd157587); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd182765) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd182765); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd87266) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd87266); $finish(1); end
        if (out8_sym4_matmul_44mult !== -64'sd116058) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, -64'sd116058); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd149868) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd149868); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd216121) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd216121); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd98761) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd98761); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd115078) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd115078); $finish(1); end
        if (out13_sym4_matmul_44mult !== -64'sd8551) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, -64'sd8551); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd203934) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd203934); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd60345) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=5 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd60345); $finish(1); end
        a0_sym4_matmul_44mult = 32'sd126; a1_sym4_matmul_44mult = 32'sd281; a2_sym4_matmul_44mult = 32'sd490; a3_sym4_matmul_44mult = -32'sd261; a4_sym4_matmul_44mult = -32'sd493; a5_sym4_matmul_44mult = 32'sd429; a6_sym4_matmul_44mult = -32'sd278; a7_sym4_matmul_44mult = -32'sd74; a8_sym4_matmul_44mult = -32'sd167; a9_sym4_matmul_44mult = 32'sd42; b0_sym4_matmul_44mult = -32'sd162; b1_sym4_matmul_44mult = -32'sd362; b2_sym4_matmul_44mult = 32'sd378; b3_sym4_matmul_44mult = 32'sd224; b4_sym4_matmul_44mult = -32'sd155; b5_sym4_matmul_44mult = -32'sd488; b6_sym4_matmul_44mult = 32'sd461; b7_sym4_matmul_44mult = 32'sd163; b8_sym4_matmul_44mult = 32'sd458; b9_sym4_matmul_44mult = -32'sd118;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== 64'sd4622) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, 64'sd4622); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd448608) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd448608); $finish(1); end
        if (out2_sym4_matmul_44mult !== -64'sd129168) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, -64'sd129168); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd412983) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd412983); $finish(1); end
        if (out4_sym4_matmul_44mult !== 64'sd232834) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, 64'sd232834); $finish(1); end
        if (out5_sym4_matmul_44mult !== -64'sd362817) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, -64'sd362817); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd289405) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd289405); $finish(1); end
        if (out7_sym4_matmul_44mult !== 64'sd64957) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, 64'sd64957); $finish(1); end
        if (out8_sym4_matmul_44mult !== -64'sd300058) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, -64'sd300058); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd284750) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd284750); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd112680) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd112680); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd293343) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd293343); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd89200) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd89200); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd238430) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd238430); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd29021) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd29021); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd268064) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=6 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd268064); $finish(1); end
        a0_sym4_matmul_44mult = 32'sd410; a1_sym4_matmul_44mult = -32'sd25; a2_sym4_matmul_44mult = 32'sd424; a3_sym4_matmul_44mult = 32'sd308; a4_sym4_matmul_44mult = -32'sd394; a5_sym4_matmul_44mult = 32'sd486; a6_sym4_matmul_44mult = 32'sd344; a7_sym4_matmul_44mult = 32'sd42; a8_sym4_matmul_44mult = -32'sd81; a9_sym4_matmul_44mult = 32'sd84; b0_sym4_matmul_44mult = 32'sd348; b1_sym4_matmul_44mult = -32'sd107; b2_sym4_matmul_44mult = 32'sd349; b3_sym4_matmul_44mult = 32'sd230; b4_sym4_matmul_44mult = -32'sd396; b5_sym4_matmul_44mult = 32'sd238; b6_sym4_matmul_44mult = -32'sd419; b7_sym4_matmul_44mult = 32'sd211; b8_sym4_matmul_44mult = -32'sd198; b9_sym4_matmul_44mult = 32'sd366;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== 64'sd364171) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, 64'sd364171); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd62110) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd62110); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd165620) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd165620); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd133551) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd133551); $finish(1); end
        if (out4_sym4_matmul_44mult !== 64'sd282192) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, 64'sd282192); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd130231) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd130231); $finish(1); end
        if (out6_sym4_matmul_44mult !== -64'sd68063) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, -64'sd68063); $finish(1); end
        if (out7_sym4_matmul_44mult !== 64'sd189012) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, 64'sd189012); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd91578) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd91578); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd193889) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd193889); $finish(1); end
        if (out10_sym4_matmul_44mult !== 64'sd288544) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, 64'sd288544); $finish(1); end
        if (out11_sym4_matmul_44mult !== -64'sd144076) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, -64'sd144076); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd61427) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd61427); $finish(1); end
        if (out13_sym4_matmul_44mult !== -64'sd223654) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, -64'sd223654); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd155641) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd155641); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd26514) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=7 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd26514); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd486; a1_sym4_matmul_44mult = 32'sd297; a2_sym4_matmul_44mult = -32'sd325; a3_sym4_matmul_44mult = 32'sd297; a4_sym4_matmul_44mult = -32'sd466; a5_sym4_matmul_44mult = 32'sd318; a6_sym4_matmul_44mult = -32'sd440; a7_sym4_matmul_44mult = -32'sd260; a8_sym4_matmul_44mult = 32'sd264; a9_sym4_matmul_44mult = -32'sd234; b0_sym4_matmul_44mult = 32'sd425; b1_sym4_matmul_44mult = 32'sd187; b2_sym4_matmul_44mult = 32'sd190; b3_sym4_matmul_44mult = -32'sd310; b4_sym4_matmul_44mult = -32'sd150; b5_sym4_matmul_44mult = 32'sd228; b6_sym4_matmul_44mult = -32'sd232; b7_sym4_matmul_44mult = 32'sd394; b8_sym4_matmul_44mult = 32'sd305; b9_sym4_matmul_44mult = 32'sd311;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd304831) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd304831); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd278436) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd278436); $finish(1); end
        if (out2_sym4_matmul_44mult !== -64'sd62089) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, -64'sd62089); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd74998) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd74998); $finish(1); end
        if (out4_sym4_matmul_44mult !== 64'sd235903) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, 64'sd235903); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd300023) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd300023); $finish(1); end
        if (out6_sym4_matmul_44mult !== -64'sd58726) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, -64'sd58726); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd23808) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd23808); $finish(1); end
        if (out8_sym4_matmul_44mult !== -64'sd209899) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, -64'sd209899); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd229003) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd229003); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd11166) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd11166); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd29778) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd29778); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd166645) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd166645); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd236019) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd236019); $finish(1); end
        if (out14_sym4_matmul_44mult !== -64'sd11244) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, -64'sd11244); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd17756) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=8 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd17756); $finish(1); end
        a0_sym4_matmul_44mult = 32'sd296; a1_sym4_matmul_44mult = -32'sd363; a2_sym4_matmul_44mult = 32'sd19; a3_sym4_matmul_44mult = -32'sd114; a4_sym4_matmul_44mult = 32'sd221; a5_sym4_matmul_44mult = -32'sd102; a6_sym4_matmul_44mult = 32'sd428; a7_sym4_matmul_44mult = 32'sd183; a8_sym4_matmul_44mult = -32'sd483; a9_sym4_matmul_44mult = 32'sd37; b0_sym4_matmul_44mult = -32'sd315; b1_sym4_matmul_44mult = -32'sd357; b2_sym4_matmul_44mult = 32'sd337; b3_sym4_matmul_44mult = -32'sd344; b4_sym4_matmul_44mult = 32'sd445; b5_sym4_matmul_44mult = -32'sd235; b6_sym4_matmul_44mult = 32'sd26; b7_sym4_matmul_44mult = -32'sd171; b8_sym4_matmul_44mult = 32'sd484; b9_sym4_matmul_44mult = 32'sd126;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== 64'sd81970) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, 64'sd81970); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd274636) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd274636); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd126632) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd126632); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd116430) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd116430); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd146158) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd146158); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd263034) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd263034); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd50328) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd50328); $finish(1); end
        if (out7_sym4_matmul_44mult !== 64'sd135178) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, 64'sd135178); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd258252) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd258252); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd107736) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd107736); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd234692) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd234692); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd18526) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd18526); $finish(1); end
        if (out12_sym4_matmul_44mult !== -64'sd292385) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, -64'sd292385); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd345625) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd345625); $finish(1); end
        if (out14_sym4_matmul_44mult !== -64'sd38497) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, -64'sd38497); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd178766) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=9 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd178766); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd185; a1_sym4_matmul_44mult = 32'sd346; a2_sym4_matmul_44mult = -32'sd376; a3_sym4_matmul_44mult = 32'sd100; a4_sym4_matmul_44mult = 32'sd106; a5_sym4_matmul_44mult = -32'sd309; a6_sym4_matmul_44mult = -32'sd123; a7_sym4_matmul_44mult = -32'sd82; a8_sym4_matmul_44mult = 32'sd152; a9_sym4_matmul_44mult = 32'sd284; b0_sym4_matmul_44mult = 32'sd426; b1_sym4_matmul_44mult = -32'sd391; b2_sym4_matmul_44mult = 32'sd70; b3_sym4_matmul_44mult = 32'sd59; b4_sym4_matmul_44mult = -32'sd173; b5_sym4_matmul_44mult = 32'sd461; b6_sym4_matmul_44mult = -32'sd208; b7_sym4_matmul_44mult = -32'sd133; b8_sym4_matmul_44mult = 32'sd486; b9_sym4_matmul_44mult = -32'sd468;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd234516) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd234516); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd181659) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd181659); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd245164) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd245164); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd312419) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd312419); $finish(1); end
        if (out4_sym4_matmul_44mult !== 64'sd77063) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, 64'sd77063); $finish(1); end
        if (out5_sym4_matmul_44mult !== -64'sd270489) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, -64'sd270489); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd54405) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd54405); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd94244) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd94244); $finish(1); end
        if (out8_sym4_matmul_44mult !== -64'sd36129) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, -64'sd36129); $finish(1); end
        if (out9_sym4_matmul_44mult !== 64'sd131055) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, 64'sd131055); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd83991) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd83991); $finish(1); end
        if (out11_sym4_matmul_44mult !== -64'sd68900) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, -64'sd68900); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd118089) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd118089); $finish(1); end
        if (out13_sym4_matmul_44mult !== -64'sd6821) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, -64'sd6821); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd68105) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd68105); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd27556) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=10 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd27556); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd204; a1_sym4_matmul_44mult = 32'sd185; a2_sym4_matmul_44mult = -32'sd186; a3_sym4_matmul_44mult = -32'sd111; a4_sym4_matmul_44mult = 32'sd260; a5_sym4_matmul_44mult = 32'sd389; a6_sym4_matmul_44mult = 32'sd384; a7_sym4_matmul_44mult = -32'sd475; a8_sym4_matmul_44mult = 32'sd460; a9_sym4_matmul_44mult = 32'sd175; b0_sym4_matmul_44mult = 32'sd13; b1_sym4_matmul_44mult = 32'sd252; b2_sym4_matmul_44mult = 32'sd467; b3_sym4_matmul_44mult = 32'sd160; b4_sym4_matmul_44mult = -32'sd397; b5_sym4_matmul_44mult = 32'sd20; b6_sym4_matmul_44mult = -32'sd409; b7_sym4_matmul_44mult = 32'sd311; b8_sym4_matmul_44mult = 32'sd165; b9_sym4_matmul_44mult = -32'sd465;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd60654) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd60654); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd83174) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd83174); $finish(1); end
        if (out2_sym4_matmul_44mult !== -64'sd167729) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, -64'sd167729); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd87380) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd87380); $finish(1); end
        if (out4_sym4_matmul_44mult !== 64'sd311028) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, 64'sd311028); $finish(1); end
        if (out5_sym4_matmul_44mult !== -64'sd205876) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, -64'sd205876); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd275934) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd275934); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd191115) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd191115); $finish(1); end
        if (out8_sym4_matmul_44mult !== -64'sd52615) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, -64'sd52615); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd398945) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd398945); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd150907) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd150907); $finish(1); end
        if (out11_sym4_matmul_44mult !== -64'sd481136) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, -64'sd481136); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd338145) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd338145); $finish(1); end
        if (out13_sym4_matmul_44mult !== -64'sd242795) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, -64'sd242795); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd127778) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd127778); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd180291) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=11 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd180291); $finish(1); end
        a0_sym4_matmul_44mult = 32'sd254; a1_sym4_matmul_44mult = 32'sd444; a2_sym4_matmul_44mult = 32'sd195; a3_sym4_matmul_44mult = -32'sd164; a4_sym4_matmul_44mult = 32'sd476; a5_sym4_matmul_44mult = 32'sd240; a6_sym4_matmul_44mult = -32'sd299; a7_sym4_matmul_44mult = -32'sd302; a8_sym4_matmul_44mult = -32'sd141; a9_sym4_matmul_44mult = 32'sd443; b0_sym4_matmul_44mult = -32'sd447; b1_sym4_matmul_44mult = -32'sd207; b2_sym4_matmul_44mult = -32'sd253; b3_sym4_matmul_44mult = 32'sd17; b4_sym4_matmul_44mult = 32'sd12; b5_sym4_matmul_44mult = -32'sd74; b6_sym4_matmul_44mult = 32'sd92; b7_sym4_matmul_44mult = -32'sd17; b8_sym4_matmul_44mult = -32'sd230; b9_sym4_matmul_44mult = 32'sd414;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd257569) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd257569); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd76768) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd76768); $finish(1); end
        if (out2_sym4_matmul_44mult !== -64'sd62713) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, -64'sd62713); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd67580) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd67580); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd362803) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd362803); $finish(1); end
        if (out5_sym4_matmul_44mult !== -64'sd131464) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, -64'sd131464); $finish(1); end
        if (out6_sym4_matmul_44mult !== -64'sd82866) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, -64'sd82866); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd127646) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd127646); $finish(1); end
        if (out8_sym4_matmul_44mult !== -64'sd62836) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, -64'sd62836); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd28109) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd28109); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd29531) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd29531); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd36481) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd36481); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd178405) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd178405); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd81550) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd81550); $finish(1); end
        if (out14_sym4_matmul_44mult !== -64'sd35875) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, -64'sd35875); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd185536) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=12 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd185536); $finish(1); end
        a0_sym4_matmul_44mult = 32'sd108; a1_sym4_matmul_44mult = -32'sd383; a2_sym4_matmul_44mult = 32'sd187; a3_sym4_matmul_44mult = 32'sd358; a4_sym4_matmul_44mult = 32'sd261; a5_sym4_matmul_44mult = 32'sd180; a6_sym4_matmul_44mult = 32'sd445; a7_sym4_matmul_44mult = -32'sd5; a8_sym4_matmul_44mult = -32'sd122; a9_sym4_matmul_44mult = 32'sd42; b0_sym4_matmul_44mult = 32'sd105; b1_sym4_matmul_44mult = 32'sd177; b2_sym4_matmul_44mult = 32'sd79; b3_sym4_matmul_44mult = -32'sd391; b4_sym4_matmul_44mult = 32'sd271; b5_sym4_matmul_44mult = 32'sd154; b6_sym4_matmul_44mult = 32'sd211; b7_sym4_matmul_44mult = 32'sd12; b8_sym4_matmul_44mult = 32'sd438; b9_sym4_matmul_44mult = 32'sd361;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd181656) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd181656); $finish(1); end
        if (out1_sym4_matmul_44mult !== 64'sd19659) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, 64'sd19659); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd108598) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd108598); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd88103) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd88103); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd153793) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd153793); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd124555) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd124555); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd207007) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd207007); $finish(1); end
        if (out7_sym4_matmul_44mult !== 64'sd444309) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, 64'sd444309); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd98802) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd98802); $finish(1); end
        if (out9_sym4_matmul_44mult !== 64'sd55367) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, 64'sd55367); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd11003) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd11003); $finish(1); end
        if (out11_sym4_matmul_44mult !== -64'sd81369) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, -64'sd81369); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd90295) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd90295); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd174035) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd174035); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd113744) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd113744); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd84357) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=13 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd84357); $finish(1); end
        a0_sym4_matmul_44mult = 32'sd108; a1_sym4_matmul_44mult = -32'sd379; a2_sym4_matmul_44mult = 32'sd148; a3_sym4_matmul_44mult = -32'sd67; a4_sym4_matmul_44mult = 32'sd94; a5_sym4_matmul_44mult = 32'sd289; a6_sym4_matmul_44mult = -32'sd372; a7_sym4_matmul_44mult = -32'sd444; a8_sym4_matmul_44mult = 32'sd141; a9_sym4_matmul_44mult = 32'sd449; b0_sym4_matmul_44mult = 32'sd284; b1_sym4_matmul_44mult = 32'sd39; b2_sym4_matmul_44mult = 32'sd186; b3_sym4_matmul_44mult = -32'sd30; b4_sym4_matmul_44mult = 32'sd365; b5_sym4_matmul_44mult = 32'sd83; b6_sym4_matmul_44mult = -32'sd144; b7_sym4_matmul_44mult = 32'sd453; b8_sym4_matmul_44mult = -32'sd92; b9_sym4_matmul_44mult = 32'sd40;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== 64'sd45429) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, 64'sd45429); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd112191) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd112191); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd61839) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd61839); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd35040) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd35040); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd39056) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd39056); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd97084) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd97084); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd102449) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd102449); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd43634) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd43634); $finish(1); end
        if (out8_sym4_matmul_44mult !== -64'sd33511) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, -64'sd33511); $finish(1); end
        if (out9_sym4_matmul_44mult !== 64'sd54101) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, 64'sd54101); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd162589) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd162589); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd432) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd432); $finish(1); end
        if (out12_sym4_matmul_44mult !== -64'sd20780) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, -64'sd20780); $finish(1); end
        if (out13_sym4_matmul_44mult !== -64'sd191346) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, -64'sd191346); $finish(1); end
        if (out14_sym4_matmul_44mult !== -64'sd20773) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, -64'sd20773); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd60566) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=14 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd60566); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd148; a1_sym4_matmul_44mult = 32'sd181; a2_sym4_matmul_44mult = 32'sd281; a3_sym4_matmul_44mult = -32'sd384; a4_sym4_matmul_44mult = -32'sd255; a5_sym4_matmul_44mult = -32'sd143; a6_sym4_matmul_44mult = -32'sd155; a7_sym4_matmul_44mult = 32'sd391; a8_sym4_matmul_44mult = -32'sd309; a9_sym4_matmul_44mult = -32'sd206; b0_sym4_matmul_44mult = -32'sd157; b1_sym4_matmul_44mult = -32'sd81; b2_sym4_matmul_44mult = -32'sd80; b3_sym4_matmul_44mult = -32'sd346; b4_sym4_matmul_44mult = 32'sd29; b5_sym4_matmul_44mult = -32'sd286; b6_sym4_matmul_44mult = 32'sd388; b7_sym4_matmul_44mult = -32'sd285; b8_sym4_matmul_44mult = 32'sd369; b9_sym4_matmul_44mult = -32'sd335;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== 64'sd118959) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, 64'sd118959); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd212121) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd212121); $finish(1); end
        if (out2_sym4_matmul_44mult !== -64'sd261707) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, -64'sd261707); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd353765) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd353765); $finish(1); end
        if (out4_sym4_matmul_44mult !== 64'sd57308) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, 64'sd57308); $finish(1); end
        if (out5_sym4_matmul_44mult !== -64'sd41298) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, -64'sd41298); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd42010) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd42010); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd162408) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd162408); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd43100) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd43100); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd258626) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd258626); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd207038) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd207038); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd95084) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd95084); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd168839) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd168839); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd35055) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd35055); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd87101) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd87101); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd27713) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=15 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd27713); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd290; a1_sym4_matmul_44mult = 32'sd123; a2_sym4_matmul_44mult = -32'sd163; a3_sym4_matmul_44mult = 32'sd275; a4_sym4_matmul_44mult = 32'sd457; a5_sym4_matmul_44mult = -32'sd393; a6_sym4_matmul_44mult = -32'sd377; a7_sym4_matmul_44mult = -32'sd345; a8_sym4_matmul_44mult = -32'sd212; a9_sym4_matmul_44mult = -32'sd396; b0_sym4_matmul_44mult = -32'sd197; b1_sym4_matmul_44mult = -32'sd106; b2_sym4_matmul_44mult = 32'sd113; b3_sym4_matmul_44mult = 32'sd85; b4_sym4_matmul_44mult = -32'sd241; b5_sym4_matmul_44mult = -32'sd209; b6_sym4_matmul_44mult = -32'sd353; b7_sym4_matmul_44mult = -32'sd390; b8_sym4_matmul_44mult = 32'sd472; b9_sym4_matmul_44mult = -32'sd457;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== 64'sd49048) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, 64'sd49048); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd61911) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd61911); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd134893) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd134893); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd270680) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd270680); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd149127) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd149127); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd92043) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd92043); $finish(1); end
        if (out6_sym4_matmul_44mult !== -64'sd106288) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, -64'sd106288); $finish(1); end
        if (out7_sym4_matmul_44mult !== -64'sd164073) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, -64'sd164073); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd16764) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd16764); $finish(1); end
        if (out9_sym4_matmul_44mult !== 64'sd258932) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, 64'sd258932); $finish(1); end
        if (out10_sym4_matmul_44mult !== 64'sd98204) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, 64'sd98204); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd58918) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd58918); $finish(1); end
        if (out12_sym4_matmul_44mult !== -64'sd71829) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, -64'sd71829); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd245803) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd245803); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd5636) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd5636); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd237364) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=16 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd237364); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd322; a1_sym4_matmul_44mult = -32'sd308; a2_sym4_matmul_44mult = 32'sd294; a3_sym4_matmul_44mult = -32'sd44; a4_sym4_matmul_44mult = -32'sd320; a5_sym4_matmul_44mult = 32'sd182; a6_sym4_matmul_44mult = 32'sd466; a7_sym4_matmul_44mult = -32'sd25; a8_sym4_matmul_44mult = 32'sd100; a9_sym4_matmul_44mult = -32'sd332; b0_sym4_matmul_44mult = -32'sd102; b1_sym4_matmul_44mult = 32'sd416; b2_sym4_matmul_44mult = -32'sd73; b3_sym4_matmul_44mult = -32'sd338; b4_sym4_matmul_44mult = -32'sd340; b5_sym4_matmul_44mult = -32'sd427; b6_sym4_matmul_44mult = 32'sd210; b7_sym4_matmul_44mult = 32'sd215; b8_sym4_matmul_44mult = 32'sd94; b9_sym4_matmul_44mult = 32'sd58;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd101874) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd101874); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd164010) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd164010); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd214096) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd214096); $finish(1); end
        if (out3_sym4_matmul_44mult !== 64'sd69240) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, 64'sd69240); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd272498) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd272498); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd818) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd818); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd242058) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd242058); $finish(1); end
        if (out7_sym4_matmul_44mult !== 64'sd81040) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, 64'sd81040); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd13749) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd13749); $finish(1); end
        if (out9_sym4_matmul_44mult !== 64'sd92099) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, 64'sd92099); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd95151) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd95151); $finish(1); end
        if (out11_sym4_matmul_44mult !== -64'sd57702) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, -64'sd57702); $finish(1); end
        if (out12_sym4_matmul_44mult !== 64'sd303260) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, 64'sd303260); $finish(1); end
        if (out13_sym4_matmul_44mult !== -64'sd289164) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, -64'sd289164); $finish(1); end
        if (out14_sym4_matmul_44mult !== -64'sd205478) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, -64'sd205478); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd102876) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=17 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd102876); $finish(1); end
        a0_sym4_matmul_44mult = -32'sd141; a1_sym4_matmul_44mult = -32'sd192; a2_sym4_matmul_44mult = 32'sd241; a3_sym4_matmul_44mult = 32'sd363; a4_sym4_matmul_44mult = -32'sd418; a5_sym4_matmul_44mult = -32'sd393; a6_sym4_matmul_44mult = -32'sd49; a7_sym4_matmul_44mult = -32'sd169; a8_sym4_matmul_44mult = -32'sd386; a9_sym4_matmul_44mult = -32'sd275; b0_sym4_matmul_44mult = 32'sd376; b1_sym4_matmul_44mult = -32'sd274; b2_sym4_matmul_44mult = 32'sd232; b3_sym4_matmul_44mult = 32'sd308; b4_sym4_matmul_44mult = -32'sd338; b5_sym4_matmul_44mult = -32'sd237; b6_sym4_matmul_44mult = -32'sd477; b7_sym4_matmul_44mult = -32'sd169; b8_sym4_matmul_44mult = -32'sd261; b9_sym4_matmul_44mult = -32'sd425;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== 64'sd167308) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, 64'sd167308); $finish(1); end
        if (out1_sym4_matmul_44mult !== -64'sd126738) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, -64'sd126738); $finish(1); end
        if (out2_sym4_matmul_44mult !== -64'sd122680) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, -64'sd122680); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd169020) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd169020); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd63928) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd63928); $finish(1); end
        if (out5_sym4_matmul_44mult !== 64'sd310406) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, 64'sd310406); $finish(1); end
        if (out6_sym4_matmul_44mult !== 64'sd133728) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, 64'sd133728); $finish(1); end
        if (out7_sym4_matmul_44mult !== 64'sd263648) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, 64'sd263648); $finish(1); end
        if (out8_sym4_matmul_44mult !== 64'sd40202) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, 64'sd40202); $finish(1); end
        if (out9_sym4_matmul_44mult !== 64'sd290975) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, 64'sd290975); $finish(1); end
        if (out10_sym4_matmul_44mult !== 64'sd278360) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, 64'sd278360); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd469848) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd469848); $finish(1); end
        if (out12_sym4_matmul_44mult !== -64'sd24338) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, -64'sd24338); $finish(1); end
        if (out13_sym4_matmul_44mult !== 64'sd139757) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, 64'sd139757); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd232838) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd232838); $finish(1); end
        if (out15_sym4_matmul_44mult !== 64'sd352798) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=18 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, 64'sd352798); $finish(1); end
        a0_sym4_matmul_44mult = 32'sd393; a1_sym4_matmul_44mult = -32'sd50; a2_sym4_matmul_44mult = 32'sd313; a3_sym4_matmul_44mult = 32'sd477; a4_sym4_matmul_44mult = -32'sd87; a5_sym4_matmul_44mult = -32'sd264; a6_sym4_matmul_44mult = -32'sd159; a7_sym4_matmul_44mult = -32'sd367; a8_sym4_matmul_44mult = 32'sd336; a9_sym4_matmul_44mult = -32'sd123; b0_sym4_matmul_44mult = -32'sd441; b1_sym4_matmul_44mult = -32'sd372; b2_sym4_matmul_44mult = 32'sd352; b3_sym4_matmul_44mult = -32'sd201; b4_sym4_matmul_44mult = -32'sd303; b5_sym4_matmul_44mult = 32'sd276; b6_sym4_matmul_44mult = 32'sd252; b7_sym4_matmul_44mult = 32'sd469; b8_sym4_matmul_44mult = -32'sd380; b9_sym4_matmul_44mult = 32'sd188;
        @(posedge clk); #1;
        if (out0_sym4_matmul_44mult !== -64'sd140414) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=0 got=%0d exp=%0d", out0_sym4_matmul_44mult, -64'sd140414); $finish(1); end
        if (out1_sym4_matmul_44mult !== 64'sd75546) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=1 got=%0d exp=%0d", out1_sym4_matmul_44mult, 64'sd75546); $finish(1); end
        if (out2_sym4_matmul_44mult !== 64'sd90073) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=2 got=%0d exp=%0d", out2_sym4_matmul_44mult, 64'sd90073); $finish(1); end
        if (out3_sym4_matmul_44mult !== -64'sd120857) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=3 got=%0d exp=%0d", out3_sym4_matmul_44mult, -64'sd120857); $finish(1); end
        if (out4_sym4_matmul_44mult !== -64'sd6555) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=4 got=%0d exp=%0d", out4_sym4_matmul_44mult, -64'sd6555); $finish(1); end
        if (out5_sym4_matmul_44mult !== -64'sd67971) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=5 got=%0d exp=%0d", out5_sym4_matmul_44mult, -64'sd67971); $finish(1); end
        if (out6_sym4_matmul_44mult !== -64'sd105008) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=6 got=%0d exp=%0d", out6_sym4_matmul_44mult, -64'sd105008); $finish(1); end
        if (out7_sym4_matmul_44mult !== 64'sd58554) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=7 got=%0d exp=%0d", out7_sym4_matmul_44mult, 64'sd58554); $finish(1); end
        if (out8_sym4_matmul_44mult !== -64'sd236545) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=8 got=%0d exp=%0d", out8_sym4_matmul_44mult, -64'sd236545); $finish(1); end
        if (out9_sym4_matmul_44mult !== -64'sd53064) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=9 got=%0d exp=%0d", out9_sym4_matmul_44mult, -64'sd53064); $finish(1); end
        if (out10_sym4_matmul_44mult !== -64'sd262491) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=10 got=%0d exp=%0d", out10_sym4_matmul_44mult, -64'sd262491); $finish(1); end
        if (out11_sym4_matmul_44mult !== 64'sd73187) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=11 got=%0d exp=%0d", out11_sym4_matmul_44mult, 64'sd73187); $finish(1); end
        if (out12_sym4_matmul_44mult !== -64'sd8214) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=12 got=%0d exp=%0d", out12_sym4_matmul_44mult, -64'sd8214); $finish(1); end
        if (out13_sym4_matmul_44mult !== -64'sd67527) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=13 got=%0d exp=%0d", out13_sym4_matmul_44mult, -64'sd67527); $finish(1); end
        if (out14_sym4_matmul_44mult !== 64'sd328344) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=14 got=%0d exp=%0d", out14_sym4_matmul_44mult, 64'sd328344); $finish(1); end
        if (out15_sym4_matmul_44mult !== -64'sd286749) begin $display("RTL_MISMATCH kernel=sym4_matmul_44mult trial=19 k=15 got=%0d exp=%0d", out15_sym4_matmul_44mult, -64'sd286749); $finish(1); end
        a0_mat333_23mult = -32'sd331; a1_mat333_23mult = 32'sd248; a2_mat333_23mult = 32'sd13; a3_mat333_23mult = 32'sd180; a4_mat333_23mult = 32'sd109; a5_mat333_23mult = 32'sd150; a6_mat333_23mult = -32'sd92; a7_mat333_23mult = 32'sd299; a8_mat333_23mult = -32'sd268; b0_mat333_23mult = -32'sd194; b1_mat333_23mult = -32'sd486; b2_mat333_23mult = -32'sd194; b3_mat333_23mult = -32'sd397; b4_mat333_23mult = -32'sd477; b5_mat333_23mult = -32'sd51; b6_mat333_23mult = 32'sd314; b7_mat333_23mult = 32'sd318; b8_mat333_23mult = 32'sd190;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd30160) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=0 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd30160); $finish(1); end
        if (out1_mat333_23mult !== 64'sd46704) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=0 k=1 got=%0d exp=%0d", out1_mat333_23mult, 64'sd46704); $finish(1); end
        if (out2_mat333_23mult !== 64'sd54036) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=0 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd54036); $finish(1); end
        if (out3_mat333_23mult !== -64'sd31093) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=0 k=3 got=%0d exp=%0d", out3_mat333_23mult, -64'sd31093); $finish(1); end
        if (out4_mat333_23mult !== -64'sd91773) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=0 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd91773); $finish(1); end
        if (out5_mat333_23mult !== -64'sd11979) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=0 k=5 got=%0d exp=%0d", out5_mat333_23mult, -64'sd11979); $finish(1); end
        if (out6_mat333_23mult !== -64'sd185007) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=0 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd185007); $finish(1); end
        if (out7_mat333_23mult !== -64'sd183135) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=0 k=7 got=%0d exp=%0d", out7_mat333_23mult, -64'sd183135); $finish(1); end
        if (out8_mat333_23mult !== -64'sd48321) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=0 k=8 got=%0d exp=%0d", out8_mat333_23mult, -64'sd48321); $finish(1); end
        a0_mat333_23mult = 32'sd455; a1_mat333_23mult = -32'sd308; a2_mat333_23mult = -32'sd249; a3_mat333_23mult = -32'sd235; a4_mat333_23mult = -32'sd179; a5_mat333_23mult = 32'sd239; a6_mat333_23mult = 32'sd90; a7_mat333_23mult = 32'sd272; a8_mat333_23mult = -32'sd8; b0_mat333_23mult = -32'sd378; b1_mat333_23mult = -32'sd480; b2_mat333_23mult = -32'sd360; b3_mat333_23mult = -32'sd72; b4_mat333_23mult = 32'sd207; b5_mat333_23mult = -32'sd120; b6_mat333_23mult = -32'sd73; b7_mat333_23mult = 32'sd244; b8_mat333_23mult = -32'sd17;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd131637) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=1 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd131637); $finish(1); end
        if (out1_mat333_23mult !== -64'sd342912) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=1 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd342912); $finish(1); end
        if (out2_mat333_23mult !== -64'sd122607) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=1 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd122607); $finish(1); end
        if (out3_mat333_23mult !== 64'sd84271) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=1 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd84271); $finish(1); end
        if (out4_mat333_23mult !== 64'sd134063) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=1 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd134063); $finish(1); end
        if (out5_mat333_23mult !== 64'sd102017) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=1 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd102017); $finish(1); end
        if (out6_mat333_23mult !== -64'sd53020) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=1 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd53020); $finish(1); end
        if (out7_mat333_23mult !== 64'sd11152) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=1 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd11152); $finish(1); end
        if (out8_mat333_23mult !== -64'sd64904) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=1 k=8 got=%0d exp=%0d", out8_mat333_23mult, -64'sd64904); $finish(1); end
        a0_mat333_23mult = -32'sd316; a1_mat333_23mult = 32'sd65; a2_mat333_23mult = -32'sd239; a3_mat333_23mult = -32'sd381; a4_mat333_23mult = 32'sd403; a5_mat333_23mult = 32'sd47; a6_mat333_23mult = -32'sd489; a7_mat333_23mult = -32'sd115; a8_mat333_23mult = -32'sd237; b0_mat333_23mult = 32'sd201; b1_mat333_23mult = -32'sd373; b2_mat333_23mult = -32'sd61; b3_mat333_23mult = -32'sd245; b4_mat333_23mult = 32'sd153; b5_mat333_23mult = 32'sd283; b6_mat333_23mult = -32'sd43; b7_mat333_23mult = 32'sd71; b8_mat333_23mult = 32'sd363;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd69164) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=2 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd69164); $finish(1); end
        if (out1_mat333_23mult !== 64'sd110844) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=2 k=1 got=%0d exp=%0d", out1_mat333_23mult, 64'sd110844); $finish(1); end
        if (out2_mat333_23mult !== -64'sd49086) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=2 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd49086); $finish(1); end
        if (out3_mat333_23mult !== -64'sd177337) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=2 k=3 got=%0d exp=%0d", out3_mat333_23mult, -64'sd177337); $finish(1); end
        if (out4_mat333_23mult !== 64'sd207109) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=2 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd207109); $finish(1); end
        if (out5_mat333_23mult !== 64'sd154351) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=2 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd154351); $finish(1); end
        if (out6_mat333_23mult !== -64'sd59923) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=2 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd59923); $finish(1); end
        if (out7_mat333_23mult !== 64'sd147975) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=2 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd147975); $finish(1); end
        if (out8_mat333_23mult !== -64'sd88747) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=2 k=8 got=%0d exp=%0d", out8_mat333_23mult, -64'sd88747); $finish(1); end
        a0_mat333_23mult = -32'sd19; a1_mat333_23mult = 32'sd328; a2_mat333_23mult = -32'sd267; a3_mat333_23mult = -32'sd110; a4_mat333_23mult = -32'sd486; a5_mat333_23mult = -32'sd480; a6_mat333_23mult = 32'sd121; a7_mat333_23mult = 32'sd411; a8_mat333_23mult = -32'sd163; b0_mat333_23mult = -32'sd481; b1_mat333_23mult = -32'sd116; b2_mat333_23mult = 32'sd348; b3_mat333_23mult = 32'sd226; b4_mat333_23mult = -32'sd3; b5_mat333_23mult = -32'sd314; b6_mat333_23mult = 32'sd98; b7_mat333_23mult = 32'sd202; b8_mat333_23mult = -32'sd62;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== 64'sd57101) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=3 k=0 got=%0d exp=%0d", out0_mat333_23mult, 64'sd57101); $finish(1); end
        if (out1_mat333_23mult !== -64'sd52714) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=3 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd52714); $finish(1); end
        if (out2_mat333_23mult !== -64'sd93050) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=3 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd93050); $finish(1); end
        if (out3_mat333_23mult !== -64'sd103966) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=3 k=3 got=%0d exp=%0d", out3_mat333_23mult, -64'sd103966); $finish(1); end
        if (out4_mat333_23mult !== -64'sd82742) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=3 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd82742); $finish(1); end
        if (out5_mat333_23mult !== 64'sd144084) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=3 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd144084); $finish(1); end
        if (out6_mat333_23mult !== 64'sd18711) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=3 k=6 got=%0d exp=%0d", out6_mat333_23mult, 64'sd18711); $finish(1); end
        if (out7_mat333_23mult !== -64'sd48195) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=3 k=7 got=%0d exp=%0d", out7_mat333_23mult, -64'sd48195); $finish(1); end
        if (out8_mat333_23mult !== -64'sd76840) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=3 k=8 got=%0d exp=%0d", out8_mat333_23mult, -64'sd76840); $finish(1); end
        a0_mat333_23mult = 32'sd342; a1_mat333_23mult = -32'sd353; a2_mat333_23mult = -32'sd54; a3_mat333_23mult = -32'sd414; a4_mat333_23mult = -32'sd422; a5_mat333_23mult = 32'sd122; a6_mat333_23mult = 32'sd401; a7_mat333_23mult = -32'sd88; a8_mat333_23mult = 32'sd268; b0_mat333_23mult = 32'sd223; b1_mat333_23mult = 32'sd316; b2_mat333_23mult = -32'sd6; b3_mat333_23mult = 32'sd85; b4_mat333_23mult = -32'sd371; b5_mat333_23mult = -32'sd36; b6_mat333_23mult = 32'sd210; b7_mat333_23mult = 32'sd49; b8_mat333_23mult = 32'sd200;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== 64'sd34921) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=4 k=0 got=%0d exp=%0d", out0_mat333_23mult, 64'sd34921); $finish(1); end
        if (out1_mat333_23mult !== 64'sd236389) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=4 k=1 got=%0d exp=%0d", out1_mat333_23mult, 64'sd236389); $finish(1); end
        if (out2_mat333_23mult !== -64'sd144) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=4 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd144); $finish(1); end
        if (out3_mat333_23mult !== -64'sd102572) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=4 k=3 got=%0d exp=%0d", out3_mat333_23mult, -64'sd102572); $finish(1); end
        if (out4_mat333_23mult !== 64'sd31716) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=4 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd31716); $finish(1); end
        if (out5_mat333_23mult !== 64'sd42076) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=4 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd42076); $finish(1); end
        if (out6_mat333_23mult !== 64'sd138223) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=4 k=6 got=%0d exp=%0d", out6_mat333_23mult, 64'sd138223); $finish(1); end
        if (out7_mat333_23mult !== 64'sd172496) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=4 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd172496); $finish(1); end
        if (out8_mat333_23mult !== 64'sd54362) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=4 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd54362); $finish(1); end
        a0_mat333_23mult = 32'sd78; a1_mat333_23mult = -32'sd396; a2_mat333_23mult = -32'sd89; a3_mat333_23mult = -32'sd111; a4_mat333_23mult = -32'sd335; a5_mat333_23mult = -32'sd375; a6_mat333_23mult = -32'sd422; a7_mat333_23mult = -32'sd46; a8_mat333_23mult = 32'sd106; b0_mat333_23mult = 32'sd234; b1_mat333_23mult = -32'sd421; b2_mat333_23mult = -32'sd53; b3_mat333_23mult = -32'sd92; b4_mat333_23mult = 32'sd276; b5_mat333_23mult = -32'sd362; b6_mat333_23mult = 32'sd413; b7_mat333_23mult = 32'sd308; b8_mat333_23mult = 32'sd317;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== 64'sd17927) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=5 k=0 got=%0d exp=%0d", out0_mat333_23mult, 64'sd17927); $finish(1); end
        if (out1_mat333_23mult !== -64'sd169546) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=5 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd169546); $finish(1); end
        if (out2_mat333_23mult !== 64'sd111005) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=5 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd111005); $finish(1); end
        if (out3_mat333_23mult !== -64'sd150029) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=5 k=3 got=%0d exp=%0d", out3_mat333_23mult, -64'sd150029); $finish(1); end
        if (out4_mat333_23mult !== -64'sd161229) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=5 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd161229); $finish(1); end
        if (out5_mat333_23mult !== 64'sd8278) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=5 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd8278); $finish(1); end
        if (out6_mat333_23mult !== -64'sd50738) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=5 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd50738); $finish(1); end
        if (out7_mat333_23mult !== 64'sd197614) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=5 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd197614); $finish(1); end
        if (out8_mat333_23mult !== 64'sd72620) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=5 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd72620); $finish(1); end
        a0_mat333_23mult = -32'sd132; a1_mat333_23mult = -32'sd286; a2_mat333_23mult = -32'sd437; a3_mat333_23mult = 32'sd66; a4_mat333_23mult = -32'sd58; a5_mat333_23mult = 32'sd37; a6_mat333_23mult = -32'sd469; a7_mat333_23mult = 32'sd168; a8_mat333_23mult = 32'sd378; b0_mat333_23mult = 32'sd456; b1_mat333_23mult = -32'sd24; b2_mat333_23mult = -32'sd219; b3_mat333_23mult = 32'sd149; b4_mat333_23mult = 32'sd40; b5_mat333_23mult = 32'sd481; b6_mat333_23mult = 32'sd209; b7_mat333_23mult = 32'sd490; b8_mat333_23mult = 32'sd397;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd194139) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=6 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd194139); $finish(1); end
        if (out1_mat333_23mult !== -64'sd222402) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=6 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd222402); $finish(1); end
        if (out2_mat333_23mult !== -64'sd282147) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=6 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd282147); $finish(1); end
        if (out3_mat333_23mult !== 64'sd29187) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=6 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd29187); $finish(1); end
        if (out4_mat333_23mult !== 64'sd14226) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=6 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd14226); $finish(1); end
        if (out5_mat333_23mult !== -64'sd27663) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=6 k=5 got=%0d exp=%0d", out5_mat333_23mult, -64'sd27663); $finish(1); end
        if (out6_mat333_23mult !== -64'sd109830) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=6 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd109830); $finish(1); end
        if (out7_mat333_23mult !== 64'sd203196) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=6 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd203196); $finish(1); end
        if (out8_mat333_23mult !== 64'sd333585) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=6 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd333585); $finish(1); end
        a0_mat333_23mult = -32'sd142; a1_mat333_23mult = -32'sd47; a2_mat333_23mult = 32'sd48; a3_mat333_23mult = -32'sd311; a4_mat333_23mult = -32'sd443; a5_mat333_23mult = -32'sd251; a6_mat333_23mult = -32'sd424; a7_mat333_23mult = 32'sd326; a8_mat333_23mult = 32'sd265; b0_mat333_23mult = 32'sd399; b1_mat333_23mult = 32'sd103; b2_mat333_23mult = -32'sd1; b3_mat333_23mult = -32'sd416; b4_mat333_23mult = 32'sd482; b5_mat333_23mult = -32'sd489; b6_mat333_23mult = 32'sd174; b7_mat333_23mult = 32'sd178; b8_mat333_23mult = 32'sd274;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd28754) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=7 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd28754); $finish(1); end
        if (out1_mat333_23mult !== -64'sd28736) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=7 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd28736); $finish(1); end
        if (out2_mat333_23mult !== 64'sd36277) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=7 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd36277); $finish(1); end
        if (out3_mat333_23mult !== 64'sd16525) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=7 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd16525); $finish(1); end
        if (out4_mat333_23mult !== -64'sd290237) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=7 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd290237); $finish(1); end
        if (out5_mat333_23mult !== 64'sd148164) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=7 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd148164); $finish(1); end
        if (out6_mat333_23mult !== -64'sd258682) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=7 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd258682); $finish(1); end
        if (out7_mat333_23mult !== 64'sd160630) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=7 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd160630); $finish(1); end
        if (out8_mat333_23mult !== -64'sd86380) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=7 k=8 got=%0d exp=%0d", out8_mat333_23mult, -64'sd86380); $finish(1); end
        a0_mat333_23mult = 32'sd448; a1_mat333_23mult = 32'sd89; a2_mat333_23mult = -32'sd7; a3_mat333_23mult = -32'sd426; a4_mat333_23mult = -32'sd445; a5_mat333_23mult = 32'sd128; a6_mat333_23mult = -32'sd225; a7_mat333_23mult = -32'sd310; a8_mat333_23mult = 32'sd337; b0_mat333_23mult = 32'sd353; b1_mat333_23mult = -32'sd235; b2_mat333_23mult = -32'sd497; b3_mat333_23mult = -32'sd66; b4_mat333_23mult = -32'sd354; b5_mat333_23mult = -32'sd283; b6_mat333_23mult = -32'sd63; b7_mat333_23mult = 32'sd73; b8_mat333_23mult = 32'sd484;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== 64'sd152711) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=8 k=0 got=%0d exp=%0d", out0_mat333_23mult, 64'sd152711); $finish(1); end
        if (out1_mat333_23mult !== -64'sd137297) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=8 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd137297); $finish(1); end
        if (out2_mat333_23mult !== -64'sd251231) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=8 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd251231); $finish(1); end
        if (out3_mat333_23mult !== -64'sd129072) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=8 k=3 got=%0d exp=%0d", out3_mat333_23mult, -64'sd129072); $finish(1); end
        if (out4_mat333_23mult !== 64'sd266984) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=8 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd266984); $finish(1); end
        if (out5_mat333_23mult !== 64'sd399609) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=8 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd399609); $finish(1); end
        if (out6_mat333_23mult !== -64'sd80196) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=8 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd80196); $finish(1); end
        if (out7_mat333_23mult !== 64'sd187216) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=8 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd187216); $finish(1); end
        if (out8_mat333_23mult !== 64'sd362663) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=8 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd362663); $finish(1); end
        a0_mat333_23mult = 32'sd105; a1_mat333_23mult = -32'sd161; a2_mat333_23mult = -32'sd401; a3_mat333_23mult = -32'sd171; a4_mat333_23mult = -32'sd87; a5_mat333_23mult = 32'sd206; a6_mat333_23mult = 32'sd406; a7_mat333_23mult = -32'sd372; a8_mat333_23mult = -32'sd53; b0_mat333_23mult = 32'sd423; b1_mat333_23mult = 32'sd263; b2_mat333_23mult = 32'sd429; b3_mat333_23mult = -32'sd43; b4_mat333_23mult = -32'sd439; b5_mat333_23mult = 32'sd97; b6_mat333_23mult = -32'sd181; b7_mat333_23mult = -32'sd48; b8_mat333_23mult = -32'sd360;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== 64'sd123919) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=9 k=0 got=%0d exp=%0d", out0_mat333_23mult, 64'sd123919); $finish(1); end
        if (out1_mat333_23mult !== 64'sd117542) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=9 k=1 got=%0d exp=%0d", out1_mat333_23mult, 64'sd117542); $finish(1); end
        if (out2_mat333_23mult !== 64'sd173788) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=9 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd173788); $finish(1); end
        if (out3_mat333_23mult !== -64'sd105878) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=9 k=3 got=%0d exp=%0d", out3_mat333_23mult, -64'sd105878); $finish(1); end
        if (out4_mat333_23mult !== -64'sd16668) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=9 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd16668); $finish(1); end
        if (out5_mat333_23mult !== -64'sd155958) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=9 k=5 got=%0d exp=%0d", out5_mat333_23mult, -64'sd155958); $finish(1); end
        if (out6_mat333_23mult !== 64'sd197327) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=9 k=6 got=%0d exp=%0d", out6_mat333_23mult, 64'sd197327); $finish(1); end
        if (out7_mat333_23mult !== 64'sd272630) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=9 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd272630); $finish(1); end
        if (out8_mat333_23mult !== 64'sd157170) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=9 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd157170); $finish(1); end
        a0_mat333_23mult = 32'sd92; a1_mat333_23mult = -32'sd85; a2_mat333_23mult = 32'sd63; a3_mat333_23mult = -32'sd168; a4_mat333_23mult = 32'sd373; a5_mat333_23mult = -32'sd46; a6_mat333_23mult = -32'sd219; a7_mat333_23mult = -32'sd76; a8_mat333_23mult = 32'sd334; b0_mat333_23mult = -32'sd358; b1_mat333_23mult = -32'sd211; b2_mat333_23mult = -32'sd446; b3_mat333_23mult = -32'sd138; b4_mat333_23mult = -32'sd447; b5_mat333_23mult = 32'sd438; b6_mat333_23mult = -32'sd36; b7_mat333_23mult = -32'sd500; b8_mat333_23mult = 32'sd290;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd23474) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=10 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd23474); $finish(1); end
        if (out1_mat333_23mult !== -64'sd12917) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=10 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd12917); $finish(1); end
        if (out2_mat333_23mult !== -64'sd59992) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=10 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd59992); $finish(1); end
        if (out3_mat333_23mult !== 64'sd10326) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=10 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd10326); $finish(1); end
        if (out4_mat333_23mult !== -64'sd108283) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=10 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd108283); $finish(1); end
        if (out5_mat333_23mult !== 64'sd224962) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=10 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd224962); $finish(1); end
        if (out6_mat333_23mult !== 64'sd76866) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=10 k=6 got=%0d exp=%0d", out6_mat333_23mult, 64'sd76866); $finish(1); end
        if (out7_mat333_23mult !== -64'sd86819) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=10 k=7 got=%0d exp=%0d", out7_mat333_23mult, -64'sd86819); $finish(1); end
        if (out8_mat333_23mult !== 64'sd161246) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=10 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd161246); $finish(1); end
        a0_mat333_23mult = 32'sd362; a1_mat333_23mult = 32'sd219; a2_mat333_23mult = 32'sd240; a3_mat333_23mult = -32'sd391; a4_mat333_23mult = 32'sd96; a5_mat333_23mult = -32'sd440; a6_mat333_23mult = 32'sd308; a7_mat333_23mult = 32'sd256; a8_mat333_23mult = -32'sd146; b0_mat333_23mult = -32'sd252; b1_mat333_23mult = -32'sd390; b2_mat333_23mult = 32'sd134; b3_mat333_23mult = -32'sd66; b4_mat333_23mult = 32'sd108; b5_mat333_23mult = 32'sd182; b6_mat333_23mult = -32'sd139; b7_mat333_23mult = 32'sd19; b8_mat333_23mult = -32'sd289;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd139038) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=11 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd139038); $finish(1); end
        if (out1_mat333_23mult !== -64'sd112968) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=11 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd112968); $finish(1); end
        if (out2_mat333_23mult !== 64'sd19006) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=11 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd19006); $finish(1); end
        if (out3_mat333_23mult !== 64'sd153356) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=11 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd153356); $finish(1); end
        if (out4_mat333_23mult !== 64'sd154498) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=11 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd154498); $finish(1); end
        if (out5_mat333_23mult !== 64'sd92238) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=11 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd92238); $finish(1); end
        if (out6_mat333_23mult !== -64'sd74218) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=11 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd74218); $finish(1); end
        if (out7_mat333_23mult !== -64'sd95246) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=11 k=7 got=%0d exp=%0d", out7_mat333_23mult, -64'sd95246); $finish(1); end
        if (out8_mat333_23mult !== 64'sd130058) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=11 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd130058); $finish(1); end
        a0_mat333_23mult = -32'sd500; a1_mat333_23mult = -32'sd159; a2_mat333_23mult = 32'sd22; a3_mat333_23mult = 32'sd235; a4_mat333_23mult = -32'sd13; a5_mat333_23mult = -32'sd232; a6_mat333_23mult = -32'sd384; a7_mat333_23mult = 32'sd171; a8_mat333_23mult = 32'sd120; b0_mat333_23mult = 32'sd191; b1_mat333_23mult = -32'sd15; b2_mat333_23mult = 32'sd338; b3_mat333_23mult = 32'sd439; b4_mat333_23mult = -32'sd134; b5_mat333_23mult = -32'sd475; b6_mat333_23mult = 32'sd383; b7_mat333_23mult = 32'sd230; b8_mat333_23mult = -32'sd129;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd156875) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=12 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd156875); $finish(1); end
        if (out1_mat333_23mult !== 64'sd33866) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=12 k=1 got=%0d exp=%0d", out1_mat333_23mult, 64'sd33866); $finish(1); end
        if (out2_mat333_23mult !== -64'sd96313) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=12 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd96313); $finish(1); end
        if (out3_mat333_23mult !== -64'sd49678) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=12 k=3 got=%0d exp=%0d", out3_mat333_23mult, -64'sd49678); $finish(1); end
        if (out4_mat333_23mult !== -64'sd55143) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=12 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd55143); $finish(1); end
        if (out5_mat333_23mult !== 64'sd115533) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=12 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd115533); $finish(1); end
        if (out6_mat333_23mult !== 64'sd47685) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=12 k=6 got=%0d exp=%0d", out6_mat333_23mult, 64'sd47685); $finish(1); end
        if (out7_mat333_23mult !== 64'sd10446) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=12 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd10446); $finish(1); end
        if (out8_mat333_23mult !== -64'sd226497) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=12 k=8 got=%0d exp=%0d", out8_mat333_23mult, -64'sd226497); $finish(1); end
        a0_mat333_23mult = -32'sd11; a1_mat333_23mult = 32'sd65; a2_mat333_23mult = 32'sd62; a3_mat333_23mult = -32'sd71; a4_mat333_23mult = -32'sd296; a5_mat333_23mult = 32'sd430; a6_mat333_23mult = 32'sd286; a7_mat333_23mult = -32'sd362; a8_mat333_23mult = 32'sd325; b0_mat333_23mult = 32'sd444; b1_mat333_23mult = 32'sd89; b2_mat333_23mult = 32'sd335; b3_mat333_23mult = 32'sd28; b4_mat333_23mult = -32'sd374; b5_mat333_23mult = 32'sd51; b6_mat333_23mult = 32'sd289; b7_mat333_23mult = 32'sd118; b8_mat333_23mult = 32'sd58;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== 64'sd14854) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=13 k=0 got=%0d exp=%0d", out0_mat333_23mult, 64'sd14854); $finish(1); end
        if (out1_mat333_23mult !== -64'sd17973) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=13 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd17973); $finish(1); end
        if (out2_mat333_23mult !== 64'sd3226) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=13 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd3226); $finish(1); end
        if (out3_mat333_23mult !== 64'sd84458) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=13 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd84458); $finish(1); end
        if (out4_mat333_23mult !== 64'sd155125) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=13 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd155125); $finish(1); end
        if (out5_mat333_23mult !== -64'sd13941) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=13 k=5 got=%0d exp=%0d", out5_mat333_23mult, -64'sd13941); $finish(1); end
        if (out6_mat333_23mult !== 64'sd210773) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=13 k=6 got=%0d exp=%0d", out6_mat333_23mult, 64'sd210773); $finish(1); end
        if (out7_mat333_23mult !== 64'sd199192) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=13 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd199192); $finish(1); end
        if (out8_mat333_23mult !== 64'sd96198) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=13 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd96198); $finish(1); end
        a0_mat333_23mult = 32'sd330; a1_mat333_23mult = -32'sd485; a2_mat333_23mult = -32'sd489; a3_mat333_23mult = 32'sd152; a4_mat333_23mult = -32'sd462; a5_mat333_23mult = -32'sd54; a6_mat333_23mult = 32'sd59; a7_mat333_23mult = 32'sd302; a8_mat333_23mult = -32'sd296; b0_mat333_23mult = 32'sd335; b1_mat333_23mult = -32'sd358; b2_mat333_23mult = 32'sd493; b3_mat333_23mult = -32'sd164; b4_mat333_23mult = 32'sd149; b5_mat333_23mult = -32'sd395; b6_mat333_23mult = 32'sd391; b7_mat333_23mult = -32'sd117; b8_mat333_23mult = 32'sd186;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd1109) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=14 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd1109); $finish(1); end
        if (out1_mat333_23mult !== -64'sd133192) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=14 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd133192); $finish(1); end
        if (out2_mat333_23mult !== 64'sd263311) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=14 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd263311); $finish(1); end
        if (out3_mat333_23mult !== 64'sd105574) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=14 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd105574); $finish(1); end
        if (out4_mat333_23mult !== -64'sd116936) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=14 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd116936); $finish(1); end
        if (out5_mat333_23mult !== 64'sd247382) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=14 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd247382); $finish(1); end
        if (out6_mat333_23mult !== -64'sd145499) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=14 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd145499); $finish(1); end
        if (out7_mat333_23mult !== 64'sd58508) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=14 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd58508); $finish(1); end
        if (out8_mat333_23mult !== -64'sd145259) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=14 k=8 got=%0d exp=%0d", out8_mat333_23mult, -64'sd145259); $finish(1); end
        a0_mat333_23mult = 32'sd137; a1_mat333_23mult = -32'sd490; a2_mat333_23mult = 32'sd280; a3_mat333_23mult = 32'sd224; a4_mat333_23mult = 32'sd400; a5_mat333_23mult = 32'sd400; a6_mat333_23mult = 32'sd130; a7_mat333_23mult = -32'sd81; a8_mat333_23mult = 32'sd298; b0_mat333_23mult = 32'sd331; b1_mat333_23mult = -32'sd207; b2_mat333_23mult = -32'sd384; b3_mat333_23mult = 32'sd201; b4_mat333_23mult = -32'sd111; b5_mat333_23mult = -32'sd116; b6_mat333_23mult = 32'sd468; b7_mat333_23mult = 32'sd15; b8_mat333_23mult = -32'sd413;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== 64'sd77897) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=15 k=0 got=%0d exp=%0d", out0_mat333_23mult, 64'sd77897); $finish(1); end
        if (out1_mat333_23mult !== 64'sd30231) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=15 k=1 got=%0d exp=%0d", out1_mat333_23mult, 64'sd30231); $finish(1); end
        if (out2_mat333_23mult !== -64'sd111408) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=15 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd111408); $finish(1); end
        if (out3_mat333_23mult !== 64'sd341744) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=15 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd341744); $finish(1); end
        if (out4_mat333_23mult !== -64'sd84768) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=15 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd84768); $finish(1); end
        if (out5_mat333_23mult !== -64'sd297616) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=15 k=5 got=%0d exp=%0d", out5_mat333_23mult, -64'sd297616); $finish(1); end
        if (out6_mat333_23mult !== 64'sd166213) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=15 k=6 got=%0d exp=%0d", out6_mat333_23mult, 64'sd166213); $finish(1); end
        if (out7_mat333_23mult !== -64'sd13449) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=15 k=7 got=%0d exp=%0d", out7_mat333_23mult, -64'sd13449); $finish(1); end
        if (out8_mat333_23mult !== -64'sd163598) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=15 k=8 got=%0d exp=%0d", out8_mat333_23mult, -64'sd163598); $finish(1); end
        a0_mat333_23mult = 32'sd347; a1_mat333_23mult = -32'sd425; a2_mat333_23mult = -32'sd323; a3_mat333_23mult = 32'sd444; a4_mat333_23mult = 32'sd20; a5_mat333_23mult = -32'sd211; a6_mat333_23mult = -32'sd51; a7_mat333_23mult = 32'sd400; a8_mat333_23mult = 32'sd106; b0_mat333_23mult = 32'sd467; b1_mat333_23mult = 32'sd468; b2_mat333_23mult = 32'sd45; b3_mat333_23mult = 32'sd499; b4_mat333_23mult = -32'sd413; b5_mat333_23mult = 32'sd448; b6_mat333_23mult = 32'sd88; b7_mat333_23mult = -32'sd263; b8_mat333_23mult = -32'sd262;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd78450) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=16 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd78450); $finish(1); end
        if (out1_mat333_23mult !== 64'sd422870) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=16 k=1 got=%0d exp=%0d", out1_mat333_23mult, 64'sd422870); $finish(1); end
        if (out2_mat333_23mult !== -64'sd90159) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=16 k=2 got=%0d exp=%0d", out2_mat333_23mult, -64'sd90159); $finish(1); end
        if (out3_mat333_23mult !== 64'sd198760) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=16 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd198760); $finish(1); end
        if (out4_mat333_23mult !== 64'sd255025) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=16 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd255025); $finish(1); end
        if (out5_mat333_23mult !== 64'sd84222) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=16 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd84222); $finish(1); end
        if (out6_mat333_23mult !== 64'sd185111) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=16 k=6 got=%0d exp=%0d", out6_mat333_23mult, 64'sd185111); $finish(1); end
        if (out7_mat333_23mult !== -64'sd216946) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=16 k=7 got=%0d exp=%0d", out7_mat333_23mult, -64'sd216946); $finish(1); end
        if (out8_mat333_23mult !== 64'sd149133) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=16 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd149133); $finish(1); end
        a0_mat333_23mult = 32'sd431; a1_mat333_23mult = -32'sd165; a2_mat333_23mult = -32'sd411; a3_mat333_23mult = -32'sd281; a4_mat333_23mult = -32'sd94; a5_mat333_23mult = 32'sd484; a6_mat333_23mult = 32'sd70; a7_mat333_23mult = -32'sd181; a8_mat333_23mult = 32'sd145; b0_mat333_23mult = -32'sd376; b1_mat333_23mult = 32'sd108; b2_mat333_23mult = 32'sd458; b3_mat333_23mult = 32'sd123; b4_mat333_23mult = -32'sd248; b5_mat333_23mult = 32'sd47; b6_mat333_23mult = -32'sd35; b7_mat333_23mult = 32'sd305; b8_mat333_23mult = 32'sd19;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd167966) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=17 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd167966); $finish(1); end
        if (out1_mat333_23mult !== -64'sd37887) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=17 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd37887); $finish(1); end
        if (out2_mat333_23mult !== 64'sd181834) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=17 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd181834); $finish(1); end
        if (out3_mat333_23mult !== 64'sd77154) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=17 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd77154); $finish(1); end
        if (out4_mat333_23mult !== 64'sd140584) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=17 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd140584); $finish(1); end
        if (out5_mat333_23mult !== -64'sd123920) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=17 k=5 got=%0d exp=%0d", out5_mat333_23mult, -64'sd123920); $finish(1); end
        if (out6_mat333_23mult !== -64'sd53658) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=17 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd53658); $finish(1); end
        if (out7_mat333_23mult !== 64'sd96673) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=17 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd96673); $finish(1); end
        if (out8_mat333_23mult !== 64'sd26308) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=17 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd26308); $finish(1); end
        a0_mat333_23mult = 32'sd76; a1_mat333_23mult = 32'sd465; a2_mat333_23mult = 32'sd218; a3_mat333_23mult = -32'sd76; a4_mat333_23mult = -32'sd53; a5_mat333_23mult = 32'sd442; a6_mat333_23mult = -32'sd449; a7_mat333_23mult = 32'sd229; a8_mat333_23mult = -32'sd120; b0_mat333_23mult = -32'sd450; b1_mat333_23mult = 32'sd377; b2_mat333_23mult = -32'sd174; b3_mat333_23mult = -32'sd320; b4_mat333_23mult = 32'sd9; b5_mat333_23mult = 32'sd225; b6_mat333_23mult = -32'sd63; b7_mat333_23mult = -32'sd264; b8_mat333_23mult = 32'sd87;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd196734) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=18 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd196734); $finish(1); end
        if (out1_mat333_23mult !== -64'sd24715) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=18 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd24715); $finish(1); end
        if (out2_mat333_23mult !== 64'sd110367) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=18 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd110367); $finish(1); end
        if (out3_mat333_23mult !== 64'sd23314) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=18 k=3 got=%0d exp=%0d", out3_mat333_23mult, 64'sd23314); $finish(1); end
        if (out4_mat333_23mult !== -64'sd145817) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=18 k=4 got=%0d exp=%0d", out4_mat333_23mult, -64'sd145817); $finish(1); end
        if (out5_mat333_23mult !== 64'sd39753) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=18 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd39753); $finish(1); end
        if (out6_mat333_23mult !== 64'sd136330) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=18 k=6 got=%0d exp=%0d", out6_mat333_23mult, 64'sd136330); $finish(1); end
        if (out7_mat333_23mult !== -64'sd135532) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=18 k=7 got=%0d exp=%0d", out7_mat333_23mult, -64'sd135532); $finish(1); end
        if (out8_mat333_23mult !== 64'sd119211) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=18 k=8 got=%0d exp=%0d", out8_mat333_23mult, 64'sd119211); $finish(1); end
        a0_mat333_23mult = 32'sd211; a1_mat333_23mult = 32'sd335; a2_mat333_23mult = 32'sd481; a3_mat333_23mult = 32'sd280; a4_mat333_23mult = -32'sd261; a5_mat333_23mult = -32'sd194; a6_mat333_23mult = 32'sd419; a7_mat333_23mult = 32'sd344; a8_mat333_23mult = -32'sd229; b0_mat333_23mult = -32'sd419; b1_mat333_23mult = 32'sd274; b2_mat333_23mult = 32'sd287; b3_mat333_23mult = -32'sd76; b4_mat333_23mult = -32'sd257; b5_mat333_23mult = -32'sd178; b6_mat333_23mult = -32'sd270; b7_mat333_23mult = -32'sd68; b8_mat333_23mult = 32'sd411;
        @(posedge clk); #1;
        if (out0_mat333_23mult !== -64'sd243739) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=19 k=0 got=%0d exp=%0d", out0_mat333_23mult, -64'sd243739); $finish(1); end
        if (out1_mat333_23mult !== -64'sd60989) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=19 k=1 got=%0d exp=%0d", out1_mat333_23mult, -64'sd60989); $finish(1); end
        if (out2_mat333_23mult !== 64'sd198618) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=19 k=2 got=%0d exp=%0d", out2_mat333_23mult, 64'sd198618); $finish(1); end
        if (out3_mat333_23mult !== -64'sd45104) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=19 k=3 got=%0d exp=%0d", out3_mat333_23mult, -64'sd45104); $finish(1); end
        if (out4_mat333_23mult !== 64'sd156989) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=19 k=4 got=%0d exp=%0d", out4_mat333_23mult, 64'sd156989); $finish(1); end
        if (out5_mat333_23mult !== 64'sd47084) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=19 k=5 got=%0d exp=%0d", out5_mat333_23mult, 64'sd47084); $finish(1); end
        if (out6_mat333_23mult !== -64'sd139875) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=19 k=6 got=%0d exp=%0d", out6_mat333_23mult, -64'sd139875); $finish(1); end
        if (out7_mat333_23mult !== 64'sd41970) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=19 k=7 got=%0d exp=%0d", out7_mat333_23mult, 64'sd41970); $finish(1); end
        if (out8_mat333_23mult !== -64'sd35098) begin $display("RTL_MISMATCH kernel=mat333_23mult trial=19 k=8 got=%0d exp=%0d", out8_mat333_23mult, -64'sd35098); $finish(1); end
        $display("RTL_VERIFY_OK modules=11 total_scalar_checks=1400");
        $finish;
    end
endmodule
