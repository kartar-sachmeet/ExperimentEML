`timescale 1ns/1ps
// 20 signed input vectors per kernel, with expected outputs from the Python references.
module tb_all_kernels;
    reg clk = 0;
    integer total_scalar_checks = 0;
    always #5 clk = ~clk;

    // cl20_7mult
    reg [255:0] in_cl20_7mult;
    wire [255:0] out_cl20_7mult;
    cl20_7mult u_cl20_7mult (
        .clk(clk),
        .a0(in_cl20_7mult[255:224]),
        .a1(in_cl20_7mult[223:192]),
        .a2(in_cl20_7mult[191:160]),
        .a3(in_cl20_7mult[159:128]),
        .b0(in_cl20_7mult[127:96]),
        .b1(in_cl20_7mult[95:64]),
        .b2(in_cl20_7mult[63:32]),
        .b3(in_cl20_7mult[31:0]),
        .out0(out_cl20_7mult[255:192]),
        .out1(out_cl20_7mult[191:128]),
        .out2(out_cl20_7mult[127:64]),
        .out3(out_cl20_7mult[63:0])
    );
    task check_cl20_7mult;
        input [255:0] operands;
        input [255:0] expected;
        begin
            @(negedge clk);
            in_cl20_7mult = operands;
            @(posedge clk);
            #1;
            if (out_cl20_7mult !== expected) begin
                $display("RTL_MISMATCH kernel=cl20_7mult inputs=%h got=%h expected=%h",
                         operands, out_cl20_7mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 4;
        end
    endtask

    // sym2_matmul_6mult
    reg [191:0] in_sym2_matmul_6mult;
    wire [255:0] out_sym2_matmul_6mult;
    sym2_matmul_6mult u_sym2_matmul_6mult (
        .clk(clk),
        .a0(in_sym2_matmul_6mult[191:160]),
        .a1(in_sym2_matmul_6mult[159:128]),
        .a2(in_sym2_matmul_6mult[127:96]),
        .b0(in_sym2_matmul_6mult[95:64]),
        .b1(in_sym2_matmul_6mult[63:32]),
        .b2(in_sym2_matmul_6mult[31:0]),
        .out0(out_sym2_matmul_6mult[255:192]),
        .out1(out_sym2_matmul_6mult[191:128]),
        .out2(out_sym2_matmul_6mult[127:64]),
        .out3(out_sym2_matmul_6mult[63:0])
    );
    task check_sym2_matmul_6mult;
        input [191:0] operands;
        input [255:0] expected;
        begin
            @(negedge clk);
            in_sym2_matmul_6mult = operands;
            @(posedge clk);
            #1;
            if (out_sym2_matmul_6mult !== expected) begin
                $display("RTL_MISMATCH kernel=sym2_matmul_6mult inputs=%h got=%h expected=%h",
                         operands, out_sym2_matmul_6mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 4;
        end
    endtask

    // so3_cross_5mult
    reg [191:0] in_so3_cross_5mult;
    wire [191:0] out_so3_cross_5mult;
    so3_cross_5mult u_so3_cross_5mult (
        .clk(clk),
        .a0(in_so3_cross_5mult[191:160]),
        .a1(in_so3_cross_5mult[159:128]),
        .a2(in_so3_cross_5mult[127:96]),
        .b0(in_so3_cross_5mult[95:64]),
        .b1(in_so3_cross_5mult[63:32]),
        .b2(in_so3_cross_5mult[31:0]),
        .out0(out_so3_cross_5mult[191:128]),
        .out1(out_so3_cross_5mult[127:64]),
        .out2(out_so3_cross_5mult[63:0])
    );
    task check_so3_cross_5mult;
        input [191:0] operands;
        input [191:0] expected;
        begin
            @(negedge clk);
            in_so3_cross_5mult = operands;
            @(posedge clk);
            #1;
            if (out_so3_cross_5mult !== expected) begin
                $display("RTL_MISMATCH kernel=so3_cross_5mult inputs=%h got=%h expected=%h",
                         operands, out_so3_cross_5mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 3;
        end
    endtask

    // winograd_f23_4mult
    reg [223:0] in_winograd_f23_4mult;
    wire [127:0] out_winograd_f23_4mult;
    winograd_f23_4mult u_winograd_f23_4mult (
        .clk(clk),
        .a0(in_winograd_f23_4mult[223:192]),
        .a1(in_winograd_f23_4mult[191:160]),
        .a2(in_winograd_f23_4mult[159:128]),
        .b0(in_winograd_f23_4mult[127:96]),
        .b1(in_winograd_f23_4mult[95:64]),
        .b2(in_winograd_f23_4mult[63:32]),
        .b3(in_winograd_f23_4mult[31:0]),
        .out0(out_winograd_f23_4mult[127:64]),
        .out1(out_winograd_f23_4mult[63:0])
    );
    task check_winograd_f23_4mult;
        input [223:0] operands;
        input [127:0] expected;
        begin
            @(negedge clk);
            in_winograd_f23_4mult = operands;
            @(posedge clk);
            #1;
            if (out_winograd_f23_4mult !== expected) begin
                $display("RTL_MISMATCH kernel=winograd_f23_4mult inputs=%h got=%h expected=%h",
                         operands, out_winograd_f23_4mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 2;
        end
    endtask

    // winograd_f33_5mult
    reg [255:0] in_winograd_f33_5mult;
    wire [191:0] out_winograd_f33_5mult;
    winograd_f33_5mult u_winograd_f33_5mult (
        .clk(clk),
        .a0(in_winograd_f33_5mult[255:224]),
        .a1(in_winograd_f33_5mult[223:192]),
        .a2(in_winograd_f33_5mult[191:160]),
        .b0(in_winograd_f33_5mult[159:128]),
        .b1(in_winograd_f33_5mult[127:96]),
        .b2(in_winograd_f33_5mult[95:64]),
        .b3(in_winograd_f33_5mult[63:32]),
        .b4(in_winograd_f33_5mult[31:0]),
        .out0(out_winograd_f33_5mult[191:128]),
        .out1(out_winograd_f33_5mult[127:64]),
        .out2(out_winograd_f33_5mult[63:0])
    );
    task check_winograd_f33_5mult;
        input [255:0] operands;
        input [191:0] expected;
        begin
            @(negedge clk);
            in_winograd_f33_5mult = operands;
            @(posedge clk);
            #1;
            if (out_winograd_f33_5mult !== expected) begin
                $display("RTL_MISMATCH kernel=winograd_f33_5mult inputs=%h got=%h expected=%h",
                         operands, out_winograd_f33_5mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 3;
        end
    endtask

    // rect232_matmul_11mult
    reg [383:0] in_rect232_matmul_11mult;
    wire [255:0] out_rect232_matmul_11mult;
    rect232_matmul_11mult u_rect232_matmul_11mult (
        .clk(clk),
        .a0(in_rect232_matmul_11mult[383:352]),
        .a1(in_rect232_matmul_11mult[351:320]),
        .a2(in_rect232_matmul_11mult[319:288]),
        .a3(in_rect232_matmul_11mult[287:256]),
        .a4(in_rect232_matmul_11mult[255:224]),
        .a5(in_rect232_matmul_11mult[223:192]),
        .b0(in_rect232_matmul_11mult[191:160]),
        .b1(in_rect232_matmul_11mult[159:128]),
        .b2(in_rect232_matmul_11mult[127:96]),
        .b3(in_rect232_matmul_11mult[95:64]),
        .b4(in_rect232_matmul_11mult[63:32]),
        .b5(in_rect232_matmul_11mult[31:0]),
        .out0(out_rect232_matmul_11mult[255:192]),
        .out1(out_rect232_matmul_11mult[191:128]),
        .out2(out_rect232_matmul_11mult[127:64]),
        .out3(out_rect232_matmul_11mult[63:0])
    );
    task check_rect232_matmul_11mult;
        input [383:0] operands;
        input [255:0] expected;
        begin
            @(negedge clk);
            in_rect232_matmul_11mult = operands;
            @(posedge clk);
            #1;
            if (out_rect232_matmul_11mult !== expected) begin
                $display("RTL_MISMATCH kernel=rect232_matmul_11mult inputs=%h got=%h expected=%h",
                         operands, out_rect232_matmul_11mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 4;
        end
    endtask

    // sym3_matmul_18mult
    reg [383:0] in_sym3_matmul_18mult;
    wire [575:0] out_sym3_matmul_18mult;
    sym3_matmul_18mult u_sym3_matmul_18mult (
        .clk(clk),
        .a0(in_sym3_matmul_18mult[383:352]),
        .a1(in_sym3_matmul_18mult[351:320]),
        .a2(in_sym3_matmul_18mult[319:288]),
        .a3(in_sym3_matmul_18mult[287:256]),
        .a4(in_sym3_matmul_18mult[255:224]),
        .a5(in_sym3_matmul_18mult[223:192]),
        .b0(in_sym3_matmul_18mult[191:160]),
        .b1(in_sym3_matmul_18mult[159:128]),
        .b2(in_sym3_matmul_18mult[127:96]),
        .b3(in_sym3_matmul_18mult[95:64]),
        .b4(in_sym3_matmul_18mult[63:32]),
        .b5(in_sym3_matmul_18mult[31:0]),
        .out0(out_sym3_matmul_18mult[575:512]),
        .out1(out_sym3_matmul_18mult[511:448]),
        .out2(out_sym3_matmul_18mult[447:384]),
        .out3(out_sym3_matmul_18mult[383:320]),
        .out4(out_sym3_matmul_18mult[319:256]),
        .out5(out_sym3_matmul_18mult[255:192]),
        .out6(out_sym3_matmul_18mult[191:128]),
        .out7(out_sym3_matmul_18mult[127:64]),
        .out8(out_sym3_matmul_18mult[63:0])
    );
    task check_sym3_matmul_18mult;
        input [383:0] operands;
        input [575:0] expected;
        begin
            @(negedge clk);
            in_sym3_matmul_18mult = operands;
            @(posedge clk);
            #1;
            if (out_sym3_matmul_18mult !== expected) begin
                $display("RTL_MISMATCH kernel=sym3_matmul_18mult inputs=%h got=%h expected=%h",
                         operands, out_sym3_matmul_18mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 9;
        end
    endtask

    // cl30_21mult
    reg [511:0] in_cl30_21mult;
    wire [511:0] out_cl30_21mult;
    cl30_21mult u_cl30_21mult (
        .clk(clk),
        .a0(in_cl30_21mult[511:480]),
        .a1(in_cl30_21mult[479:448]),
        .a2(in_cl30_21mult[447:416]),
        .a3(in_cl30_21mult[415:384]),
        .a4(in_cl30_21mult[383:352]),
        .a5(in_cl30_21mult[351:320]),
        .a6(in_cl30_21mult[319:288]),
        .a7(in_cl30_21mult[287:256]),
        .b0(in_cl30_21mult[255:224]),
        .b1(in_cl30_21mult[223:192]),
        .b2(in_cl30_21mult[191:160]),
        .b3(in_cl30_21mult[159:128]),
        .b4(in_cl30_21mult[127:96]),
        .b5(in_cl30_21mult[95:64]),
        .b6(in_cl30_21mult[63:32]),
        .b7(in_cl30_21mult[31:0]),
        .out0(out_cl30_21mult[511:448]),
        .out1(out_cl30_21mult[447:384]),
        .out2(out_cl30_21mult[383:320]),
        .out3(out_cl30_21mult[319:256]),
        .out4(out_cl30_21mult[255:192]),
        .out5(out_cl30_21mult[191:128]),
        .out6(out_cl30_21mult[127:64]),
        .out7(out_cl30_21mult[63:0])
    );
    task check_cl30_21mult;
        input [511:0] operands;
        input [511:0] expected;
        begin
            @(negedge clk);
            in_cl30_21mult = operands;
            @(posedge clk);
            #1;
            if (out_cl30_21mult !== expected) begin
                $display("RTL_MISMATCH kernel=cl30_21mult inputs=%h got=%h expected=%h",
                         operands, out_cl30_21mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 8;
        end
    endtask

    // dual_quat_24mult
    reg [511:0] in_dual_quat_24mult;
    wire [511:0] out_dual_quat_24mult;
    dual_quat_24mult u_dual_quat_24mult (
        .clk(clk),
        .a0(in_dual_quat_24mult[511:480]),
        .a1(in_dual_quat_24mult[479:448]),
        .a2(in_dual_quat_24mult[447:416]),
        .a3(in_dual_quat_24mult[415:384]),
        .a4(in_dual_quat_24mult[383:352]),
        .a5(in_dual_quat_24mult[351:320]),
        .a6(in_dual_quat_24mult[319:288]),
        .a7(in_dual_quat_24mult[287:256]),
        .b0(in_dual_quat_24mult[255:224]),
        .b1(in_dual_quat_24mult[223:192]),
        .b2(in_dual_quat_24mult[191:160]),
        .b3(in_dual_quat_24mult[159:128]),
        .b4(in_dual_quat_24mult[127:96]),
        .b5(in_dual_quat_24mult[95:64]),
        .b6(in_dual_quat_24mult[63:32]),
        .b7(in_dual_quat_24mult[31:0]),
        .out0(out_dual_quat_24mult[511:448]),
        .out1(out_dual_quat_24mult[447:384]),
        .out2(out_dual_quat_24mult[383:320]),
        .out3(out_dual_quat_24mult[319:256]),
        .out4(out_dual_quat_24mult[255:192]),
        .out5(out_dual_quat_24mult[191:128]),
        .out6(out_dual_quat_24mult[127:64]),
        .out7(out_dual_quat_24mult[63:0])
    );
    task check_dual_quat_24mult;
        input [511:0] operands;
        input [511:0] expected;
        begin
            @(negedge clk);
            in_dual_quat_24mult = operands;
            @(posedge clk);
            #1;
            if (out_dual_quat_24mult !== expected) begin
                $display("RTL_MISMATCH kernel=dual_quat_24mult inputs=%h got=%h expected=%h",
                         operands, out_dual_quat_24mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 8;
        end
    endtask

    // cmat2_21mult
    reg [511:0] in_cmat2_21mult;
    wire [511:0] out_cmat2_21mult;
    wire signed [36:0] narrow_cmat2_21mult_0;
    assign out_cmat2_21mult[511:448] = narrow_cmat2_21mult_0;
    wire signed [36:0] narrow_cmat2_21mult_1;
    assign out_cmat2_21mult[447:384] = narrow_cmat2_21mult_1;
    wire signed [36:0] narrow_cmat2_21mult_2;
    assign out_cmat2_21mult[383:320] = narrow_cmat2_21mult_2;
    wire signed [36:0] narrow_cmat2_21mult_3;
    assign out_cmat2_21mult[319:256] = narrow_cmat2_21mult_3;
    wire signed [36:0] narrow_cmat2_21mult_4;
    assign out_cmat2_21mult[255:192] = narrow_cmat2_21mult_4;
    wire signed [36:0] narrow_cmat2_21mult_5;
    assign out_cmat2_21mult[191:128] = narrow_cmat2_21mult_5;
    wire signed [36:0] narrow_cmat2_21mult_6;
    assign out_cmat2_21mult[127:64] = narrow_cmat2_21mult_6;
    wire signed [36:0] narrow_cmat2_21mult_7;
    assign out_cmat2_21mult[63:0] = narrow_cmat2_21mult_7;
    cmat2_21mult u_cmat2_21mult (
        .a0(in_cmat2_21mult[495:480]),
        .a1(in_cmat2_21mult[463:448]),
        .a2(in_cmat2_21mult[431:416]),
        .a3(in_cmat2_21mult[399:384]),
        .a4(in_cmat2_21mult[367:352]),
        .a5(in_cmat2_21mult[335:320]),
        .a6(in_cmat2_21mult[303:288]),
        .a7(in_cmat2_21mult[271:256]),
        .b0(in_cmat2_21mult[239:224]),
        .b1(in_cmat2_21mult[207:192]),
        .b2(in_cmat2_21mult[175:160]),
        .b3(in_cmat2_21mult[143:128]),
        .b4(in_cmat2_21mult[111:96]),
        .b5(in_cmat2_21mult[79:64]),
        .b6(in_cmat2_21mult[47:32]),
        .b7(in_cmat2_21mult[15:0]),
        .out0(narrow_cmat2_21mult_0),
        .out1(narrow_cmat2_21mult_1),
        .out2(narrow_cmat2_21mult_2),
        .out3(narrow_cmat2_21mult_3),
        .out4(narrow_cmat2_21mult_4),
        .out5(narrow_cmat2_21mult_5),
        .out6(narrow_cmat2_21mult_6),
        .out7(narrow_cmat2_21mult_7)
    );
    task check_cmat2_21mult;
        input [511:0] operands;
        input [511:0] expected;
        begin
            @(negedge clk);
            in_cmat2_21mult = operands;
            @(posedge clk);
            #1;
            if (out_cmat2_21mult !== expected) begin
                $display("RTL_MISMATCH kernel=cmat2_21mult inputs=%h got=%h expected=%h",
                         operands, out_cmat2_21mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 8;
        end
    endtask

    // quat_8mult
    reg [255:0] in_quat_8mult;
    wire [255:0] out_quat_8mult;
    wire signed [36:0] narrow_quat_8mult_0;
    assign out_quat_8mult[255:192] = narrow_quat_8mult_0;
    wire signed [36:0] narrow_quat_8mult_1;
    assign out_quat_8mult[191:128] = narrow_quat_8mult_1;
    wire signed [36:0] narrow_quat_8mult_2;
    assign out_quat_8mult[127:64] = narrow_quat_8mult_2;
    wire signed [36:0] narrow_quat_8mult_3;
    assign out_quat_8mult[63:0] = narrow_quat_8mult_3;
    quat_8mult u_quat_8mult (
        .a0(in_quat_8mult[239:224]),
        .a1(in_quat_8mult[207:192]),
        .a2(in_quat_8mult[175:160]),
        .a3(in_quat_8mult[143:128]),
        .b0(in_quat_8mult[111:96]),
        .b1(in_quat_8mult[79:64]),
        .b2(in_quat_8mult[47:32]),
        .b3(in_quat_8mult[15:0]),
        .out0(narrow_quat_8mult_0),
        .out1(narrow_quat_8mult_1),
        .out2(narrow_quat_8mult_2),
        .out3(narrow_quat_8mult_3)
    );
    task check_quat_8mult;
        input [255:0] operands;
        input [255:0] expected;
        begin
            @(negedge clk);
            in_quat_8mult = operands;
            @(posedge clk);
            #1;
            if (out_quat_8mult !== expected) begin
                $display("RTL_MISMATCH kernel=quat_8mult inputs=%h got=%h expected=%h",
                         operands, out_quat_8mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 4;
        end
    endtask

    // sym4_matmul_44mult
    reg [639:0] in_sym4_matmul_44mult;
    wire [1023:0] out_sym4_matmul_44mult;
    sym4_matmul_44mult u_sym4_matmul_44mult (
        .clk(clk),
        .a0(in_sym4_matmul_44mult[639:608]),
        .a1(in_sym4_matmul_44mult[607:576]),
        .a2(in_sym4_matmul_44mult[575:544]),
        .a3(in_sym4_matmul_44mult[543:512]),
        .a4(in_sym4_matmul_44mult[511:480]),
        .a5(in_sym4_matmul_44mult[479:448]),
        .a6(in_sym4_matmul_44mult[447:416]),
        .a7(in_sym4_matmul_44mult[415:384]),
        .a8(in_sym4_matmul_44mult[383:352]),
        .a9(in_sym4_matmul_44mult[351:320]),
        .b0(in_sym4_matmul_44mult[319:288]),
        .b1(in_sym4_matmul_44mult[287:256]),
        .b2(in_sym4_matmul_44mult[255:224]),
        .b3(in_sym4_matmul_44mult[223:192]),
        .b4(in_sym4_matmul_44mult[191:160]),
        .b5(in_sym4_matmul_44mult[159:128]),
        .b6(in_sym4_matmul_44mult[127:96]),
        .b7(in_sym4_matmul_44mult[95:64]),
        .b8(in_sym4_matmul_44mult[63:32]),
        .b9(in_sym4_matmul_44mult[31:0]),
        .out0(out_sym4_matmul_44mult[1023:960]),
        .out1(out_sym4_matmul_44mult[959:896]),
        .out2(out_sym4_matmul_44mult[895:832]),
        .out3(out_sym4_matmul_44mult[831:768]),
        .out4(out_sym4_matmul_44mult[767:704]),
        .out5(out_sym4_matmul_44mult[703:640]),
        .out6(out_sym4_matmul_44mult[639:576]),
        .out7(out_sym4_matmul_44mult[575:512]),
        .out8(out_sym4_matmul_44mult[511:448]),
        .out9(out_sym4_matmul_44mult[447:384]),
        .out10(out_sym4_matmul_44mult[383:320]),
        .out11(out_sym4_matmul_44mult[319:256]),
        .out12(out_sym4_matmul_44mult[255:192]),
        .out13(out_sym4_matmul_44mult[191:128]),
        .out14(out_sym4_matmul_44mult[127:64]),
        .out15(out_sym4_matmul_44mult[63:0])
    );
    task check_sym4_matmul_44mult;
        input [639:0] operands;
        input [1023:0] expected;
        begin
            @(negedge clk);
            in_sym4_matmul_44mult = operands;
            @(posedge clk);
            #1;
            if (out_sym4_matmul_44mult !== expected) begin
                $display("RTL_MISMATCH kernel=sym4_matmul_44mult inputs=%h got=%h expected=%h",
                         operands, out_sym4_matmul_44mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 16;
        end
    endtask

    // mat333_23mult
    reg [575:0] in_mat333_23mult;
    wire [575:0] out_mat333_23mult;
    mat333_23mult u_mat333_23mult (
        .clk(clk),
        .a0(in_mat333_23mult[575:544]),
        .a1(in_mat333_23mult[543:512]),
        .a2(in_mat333_23mult[511:480]),
        .a3(in_mat333_23mult[479:448]),
        .a4(in_mat333_23mult[447:416]),
        .a5(in_mat333_23mult[415:384]),
        .a6(in_mat333_23mult[383:352]),
        .a7(in_mat333_23mult[351:320]),
        .a8(in_mat333_23mult[319:288]),
        .b0(in_mat333_23mult[287:256]),
        .b1(in_mat333_23mult[255:224]),
        .b2(in_mat333_23mult[223:192]),
        .b3(in_mat333_23mult[191:160]),
        .b4(in_mat333_23mult[159:128]),
        .b5(in_mat333_23mult[127:96]),
        .b6(in_mat333_23mult[95:64]),
        .b7(in_mat333_23mult[63:32]),
        .b8(in_mat333_23mult[31:0]),
        .out0(out_mat333_23mult[575:512]),
        .out1(out_mat333_23mult[511:448]),
        .out2(out_mat333_23mult[447:384]),
        .out3(out_mat333_23mult[383:320]),
        .out4(out_mat333_23mult[319:256]),
        .out5(out_mat333_23mult[255:192]),
        .out6(out_mat333_23mult[191:128]),
        .out7(out_mat333_23mult[127:64]),
        .out8(out_mat333_23mult[63:0])
    );
    task check_mat333_23mult;
        input [575:0] operands;
        input [575:0] expected;
        begin
            @(negedge clk);
            in_mat333_23mult = operands;
            @(posedge clk);
            #1;
            if (out_mat333_23mult !== expected) begin
                $display("RTL_MISMATCH kernel=mat333_23mult inputs=%h got=%h expected=%h",
                         operands, out_mat333_23mult, expected);
                $finish(1);
            end
            total_scalar_checks = total_scalar_checks + 9;
        end
    endtask

    localparam [31:0] INT32_MIN = 32'h80000000;
    // The default W=16 instances above exercise the small-input vectors.
    wire [551:0] all_min_cmat2_21mult;
    cmat2_21mult #(.W(32)) u_all_min_cmat2_21mult (
        .a0(INT32_MIN), .a1(INT32_MIN), .a2(INT32_MIN), .a3(INT32_MIN), .a4(INT32_MIN), .a5(INT32_MIN), .a6(INT32_MIN), .a7(INT32_MIN),
        .b0(INT32_MIN), .b1(INT32_MIN), .b2(INT32_MIN), .b3(INT32_MIN), .b4(INT32_MIN), .b5(INT32_MIN), .b6(INT32_MIN), .b7(INT32_MIN),
        .out0(all_min_cmat2_21mult[551:483]), .out1(all_min_cmat2_21mult[482:414]),
        .out2(all_min_cmat2_21mult[413:345]), .out3(all_min_cmat2_21mult[344:276]),
        .out4(all_min_cmat2_21mult[275:207]), .out5(all_min_cmat2_21mult[206:138]),
        .out6(all_min_cmat2_21mult[137:69]), .out7(all_min_cmat2_21mult[68:0])
    );
    wire [275:0] all_min_quat_8mult;
    quat_8mult #(.W(32)) u_all_min_quat_8mult (
        .a0(INT32_MIN), .a1(INT32_MIN), .a2(INT32_MIN), .a3(INT32_MIN),
        .b0(INT32_MIN), .b1(INT32_MIN), .b2(INT32_MIN), .b3(INT32_MIN),
        .out0(all_min_quat_8mult[275:207]), .out1(all_min_quat_8mult[206:138]),
        .out2(all_min_quat_8mult[137:69]), .out3(all_min_quat_8mult[68:0])
    );

    initial begin
        check_cl20_7mult(256'hfffffe85ffffff530000000e000001da00000018000000a20000017c000001db, 256'hfffffffffffc1448000000000001a590fffffffffffb61c9fffffffffffc638f);
        check_cl20_7mult(256'hfffffe7500000195fffffef0000001a0000000730000008800000045ffffffba, 256'h0000000000004e2700000000000009d7fffffffffffdcf9b000000000002248b);
        check_cl20_7mult(256'h0000012e000000560000003c0000016a000000f8000001270000011e00000002, 256'h000000000001c7de0000000000034346ffffffffffffeb0a0000000000017bfc);
        check_cl20_7mult(256'h0000010d0000012300000064ffffffcfffffff01fffffe0e00000080fffffe5e, 256'hfffffffffffc9ff5fffffffffffd5da1fffffffffffde86cffffffffffffcd9d);
        check_cl20_7mult(256'hfffffe7dffffff3200000150fffffe70ffffffd8fffffe170000014e0000019c, 256'h0000000000060016fffffffffffedccbfffffffffff98afeffffffffffff44b8);
        check_cl20_7mult(256'h000000c900000002000000c3ffffff4dfffffee3ffffffa2ffffff0dffffff70, 256'hfffffffffffe01b6000000000000cb91fffffffffffe25440000000000009beb);
        check_cl20_7mult(256'h000001c3ffffff7900000144ffffff8d000001070000001900000099fffffe5a, 256'h000000000001c63800000000000172b7000000000003442cfffffffffffc3216);
        check_cl20_7mult(256'h000000f0ffffff68fffffe670000004600000032ffffff37ffffff32ffffffe0, 256'h000000000001f816fffffffffffeba6cffffffffffff38f4ffffffffffff28db);
        check_cl20_7mult(256'hfffffe9c0000018d000000a0000000dc000000e90000005bffffff48fffffe25, 256'h0000000000006e4f0000000000017589fffffffffffe62ad0000000000020690);
        check_cl20_7mult(256'h00000170000000e3ffffff85ffffff80ffffffe4ffffffbcfffffe68ffffffa4, 256'h000000000000317c0000000000002538fffffffffffd4f60fffffffffffdff4c);
        check_cl20_7mult(256'h0000019c00000063000000430000000a00000184fffffe83ffffffbf00000012, 256'h000000000001cb62fffffffffffe29a000000000000012c800000000000076b4);
        check_cl20_7mult(256'h000001410000010c00000183000000720000018c00000002ffffffa3000001b6, 256'h000000000000a301fffffffffffee186000000000003abab000000000002712c);
        check_cl20_7mult(256'h00000025ffffff140000016cffffffba0000004d000001c0fffffff600000019, 256'hfffffffffffe66bfffffffffffffd8f4000000000000cf7efffffffffffd7ac7);
        check_cl20_7mult(256'h0000001e00000144fffffe2500000059fffffef10000011cfffffe9000000151, 256'h0000000000037d55000000000000bba7000000000003137d000000000000067b);
        check_cl20_7mult(256'hfffffe3e000001e5000000dd0000002300000198000000bafffffe75000000ea, 256'hfffffffffffd1e35000000000000be01000000000005b872fffffffffffb0f8b);
        check_cl20_7mult(256'h00000089ffffffc3ffffffedfffffe9dfffffff900000195fffffef600000172, 256'h000000000001b09400000000000266bc0000000000014ba00000000000012d28);
        check_cl20_7mult(256'h00000197fffffe880000008d000000d9ffffffdf000000beffffffec000000e7, 256'hfffffffffffde5a6000000000000ce5bfffffffffffdd9b10000000000010802);
        check_cl20_7mult(256'h000001c3000001e20000003affffff0d00000049ffffffa7000000b9ffffff47, 256'hffffffffffff5358ffffffffffff66f6ffffffffffffa5a8ffffffffffffe546);
        check_cl20_7mult(256'h0000003d0000013e000000a20000000d000000d7fffffff60000014400000195, 256'h000000000000df4600000000000018da000000000002ccda0000000000020438);
        check_cl20_7mult(256'hffffffa7ffffffc7fffffedbffffff390000015fffffff1ffffffe15fffffe2d, 256'h0000000000007f04ffffffffffff6740fffffffffffed20cfffffffffffefd50);
        check_sym2_matmul_6mult(192'hfffffea5000000ab000001930000006f000001e3ffffffe1, 256'h000000000000ac2cfffffffffffd5c9a000000000003427e00000000000111d4);
        check_sym2_matmul_6mult(192'h0000014200000023000001c100000001ffffff7c000001bb, 256'hffffffffffffef36ffffffffffff9689ffffffffffff189f000000000002f6ef);
        check_sym2_matmul_6mult(192'hfffffed8ffffff16000000d1fffffffdffffffe900000017, 256'h000000000000187e0000000000000592ffffffffffffeff700000000000027cd);
        check_sym2_matmul_6mult(192'h0000011d0000015a0000000900000147ffffffc800000047, 256'h000000000001205b000000000000219e000000000001b7feffffffffffffb6cf);
        check_sym2_matmul_6mult(192'h000000b3000001adfffffe2e0000015fffffff35ffffff50, 256'hffffffffffffa13efffffffffffe4b1f000000000003bdb9ffffffffffffec31);
        check_sym2_matmul_6mult(192'hffffffe0000001b60000014bfffffe70ffffffcc000000cd, 256'hffffffffffffd908000000000001653efffffffffffd1064000000000000b017);
        check_sym2_matmul_6mult(192'h000000e90000012f000001e50000001bffffff15ffffffdb, 256'hffffffffffff026efffffffffffefe52fffffffffffe62befffffffffffea3c2);
        check_sym2_matmul_6mult(192'h000001bc000001e8fffffec7000001eaffffffbf0000016a, 256'h000000000002d5f00000000000024154000000000003f589fffffffffffdc97e);
        check_sym2_matmul_6mult(192'h000000f5fffffff6000001cefffffe4d000000a4ffffff1c, 256'hfffffffffffe5949000000000000a5dc00000000000138f6fffffffffffe5e20);
        check_sym2_matmul_6mult(192'h000001a80000000affffff87fffffe6efffffed300000109, 256'hfffffffffffd5a6efffffffffffe17d20000000000007e91ffffffffffff76fd);
        check_sym2_matmul_6mult(192'h00000179ffffffb1fffffea1ffffffd8000001b6fffffe1a, 256'hffffffffffff3dee0000000000031b00fffffffffffdb3ce0000000000021330);
        check_sym2_matmul_6mult(192'hfffffe6afffffe0cffffffda0000005e0000003b000001c6, 256'hfffffffffffef7b0fffffffffffc2bb6ffffffffffff3fa6ffffffffffff4960);
        check_sym2_matmul_6mult(192'h00000164fffffe610000007c00000138fffffed7ffffff09, 256'h0000000000039357fffffffffffff365fffffffffffd765c00000000000169d3);
        check_sym2_matmul_6mult(192'hfffffe8700000087fffffe390000010d0000003b000001df, 256'hfffffffffffe92f8000000000000a5b600000000000024fefffffffffffccbc4);
        check_sym2_matmul_6mult(192'hffffff1e000000b80000011300000096ffffff79fffffeaa, 256'hffffffffffff1a8cffffffffffff815effffffffffffdacbfffffffffffe2f96);
        check_sym2_matmul_6mult(192'hfffffe11ffffff4c000000b400000061000000580000011f, 256'hffffffffffff0691fffffffffffe8c0cfffffffffffff9ac0000000000008bec);
        check_sym2_matmul_6mult(192'h000001c0000001d80000017d00000003000000ce000000ed, 256'h00000000000181100000000000031d78000000000001381e000000000002dc89);
        check_sym2_matmul_6mult(192'h000001ccfffffe960000003afffffef0fffffff000000066, 256'hfffffffffffe2de0ffffffffffff53040000000000017d000000000000002dbc);
        check_sym2_matmul_6mult(192'hfffffe92000001e1000000700000018d000000d100000010, 256'hffffffffffff511bfffffffffffef342000000000003455d0000000000018fb1);
        check_sym2_matmul_6mult(192'hffffff35fffffe62ffffffb7000000b8fffffeaf000001c9, 256'h0000000000018f16fffffffffffe282dffffffffffff36890000000000019ead);
        check_so3_cross_5mult(192'hfffffe960000012e0000012d000001b400000064ffffff45, 192'hfffffffffffeadd2000000000000f836fffffffffffd7040);
        check_so3_cross_5mult(192'h00000013ffffffb1ffffff9b00000147fffffea400000020, 192'hffffffffffff6cd4ffffffffffff7c9d0000000000004b15);
        check_so3_cross_5mult(192'h00000146fffffed5ffffff8dfffffe1a000001e1fffffe78, 192'h000000000002a1eb000000000002cd820000000000002ce4);
        check_so3_cross_5mult(192'hffffff9a00000199fffffe57fffffe4000000161ffffff6f, 192'h0000000000016260000000000002adfa0000000000023f1a);
        check_so3_cross_5mult(192'h000000a1ffffff75000001c800000120000001d3fffffe26, 192'hfffffffffffdc1860000000000032b1a000000000001c213);
        check_so3_cross_5mult(192'hfffffe2600000016fffffff3ffffff5b000000c7ffffff42, 192'hfffffffffffff9c7fffffffffffea895fffffffffffe9db8);
        check_so3_cross_5mult(192'hffffffd8ffffff59000001b3fffffe8800000009000001d7, 192'hfffffffffffebd74fffffffffffdcab0ffffffffffff0950);
        check_so3_cross_5mult(192'hffffffe9000000550000008500000144fffffebafffffea9, 192'h000000000000377b0000000000008983ffffffffffffb1b6);
        check_so3_cross_5mult(192'h0000006900000020fffffedfffffffc80000008affffff64, 192'h000000000000884a0000000000007f340000000000003f9a);
        check_so3_cross_5mult(192'hffffffe100000070fffffefa000000c2000000e3fffffe53, 192'h0000000000002ca2ffffffffffff0581ffffffffffff8fa3);
        check_so3_cross_5mult(192'h0000003cffffffa4fffffe2efffffed4000000a2000001bb, 192'h00000000000087b0000000000001ba44ffffffffffffba28);
        check_so3_cross_5mult(192'hfffffebdfffffe3a000000a300000039000001c500000167, 192'hfffffffffffc62e7000000000001e940fffffffffffe2987);
        check_so3_cross_5mult(192'hfffffe3dffffffda00000184000001100000009cfffffecd, 192'hffffffffffff4122ffffffffffff7f67ffffffffffff158c);
        check_so3_cross_5mult(192'hfffffffb000000e4000000c20000018efffffe20fffffe90, 192'h0000000000002400000000000001266cfffffffffffea6e8);
        check_so3_cross_5mult(192'h000000a10000002afffffeeb00000130000001930000001d, 192'h000000000001b8d1fffffffffffea4d3000000000000cb93);
        check_so3_cross_5mult(192'h000001a0000001dffffffe99fffffeb0000000b10000016c, 192'h000000000003a14bffffffffffff87b00000000000039450);
        check_so3_cross_5mult(192'hfffffecaffffff9bffffff23ffffffbf0000002dffffffb4, 192'h00000000000044d5ffffffffffffdc15ffffffffffffafdd);
        check_so3_cross_5mult(192'h00000184fffffe5cffffff94ffffff44fffffecbffffff6c, 192'h00000000000070740000000000012fa0fffffffffffcf73c);
        check_so3_cross_5mult(192'hfffffebeffffff19ffffffe7000000090000012a0000014e, 192'hfffffffffffeefb8000000000001a33bfffffffffffe914b);
        check_so3_cross_5mult(192'hffffffb5ffffff32ffffffeafffffec1ffffff590000001f, 192'hffffffffffffd8b4000000000000247fffffffffffff303b);
        check_winograd_f23_4mult(224'hfffffff9ffffffd3fffffe86000000270000013b000000250000013b, 128'hffffffffffff90eefffffffffffe1fc4);
        check_winograd_f23_4mult(224'hffffff240000014ffffffe6c00000170fffffee7fffffef8fffffe11, 128'hfffffffffffef4a9000000000002a530);
        check_winograd_f23_4mult(224'h000001dcfffffe6b0000018fffffffdd000000a1ffffff5effffffad, 128'hfffffffffffdc3b9000000000001aa49);
        check_winograd_f23_4mult(224'h0000003a0000012e00000161000001710000016e000000bafffffec6, 128'h00000000000303d8ffffffffffff7d5e);
        check_winograd_f23_4mult(224'h000001e4fffffe27ffffff740000016efffffeacffffff740000004b, 128'h00000000000574bcfffffffffffe56d8);
        check_winograd_f23_4mult(224'h000000cb000000560000013600000033fffffee9fffffe7c00000087, 128'hfffffffffffdf4dfffffffffffff43e5);
        check_winograd_f23_4mult(224'h000000e9ffffff2b000000450000010d00000051000000f8fffffee7, 128'h000000000000f448ffffffffffff2fa4);
        check_winograd_f23_4mult(224'h00000053ffffff390000004cffffff1e000000ba00000045fffffe93, 128'hffffffffffff3aa0ffffffffffff9a4f);
        check_winograd_f23_4mult(224'hfffffe730000012cffffff1afffffe6e000001ddffffffcafffffebb, 128'h000000000004ceeafffffffffffe00fd);
        check_winograd_f23_4mult(224'hfffffe78000000c8fffffe4900000115ffffff78000000ef00000141, 128'hfffffffffffc53bfffffffffffff6481);
        check_winograd_f23_4mult(224'hfffffec9000000a100000091fffffe7800000012ffffff4dffffff27, 128'h0000000000018227fffffffffffefea6);
        check_winograd_f23_4mult(224'h0000006600000165fffffe4dffffff36000001c6ffffff4efffffeb1, 128'h0000000000035718000000000001f5e7);
        check_winograd_f23_4mult(224'hffffff17ffffff12fffffe4cfffffe1affffffb100000183000001a3, 128'hffffffffffff70acfffffffffffc1681);
        check_winograd_f23_4mult(224'h000001aa00000127ffffff13ffffffb4000001e8fffffe1bfffffe46, 128'h00000000000374e1000000000002965f);
        check_winograd_f23_4mult(224'hfffffe6efffffefcfffffe23ffffff49fffffe89fffffe6c000000ca, 128'h0000000000058cfe0000000000026ecc);
        check_winograd_f23_4mult(224'h0000004a0000005a000001ca0000017affffff72ffffff4e0000012a, 128'hfffffffffffefce4000000000001ad84);
        check_winograd_f23_4mult(224'hffffffde000000790000008c000000aa000000e700000081fffffe32, 128'h0000000000009d27ffffffffffff21a3);
        check_winograd_f23_4mult(224'h000001beffffffa9ffffff4f0000007afffffee80000006cffffffe5, 128'h000000000000e908fffffffffffe0627);
        check_winograd_f23_4mult(224'hffffffc0000000c00000018ffffffe86000000caffffff8b0000017d, 128'h0000000000003fa5000000000001c793);
        check_winograd_f23_4mult(224'h0000000d000000c5000001f1000001bdffffff0dffffff9affffff36, 128'hfffffffffffe9594fffffffffffe1d01);
        check_winograd_f33_5mult(256'h000001d500000150ffffff78fffffe47000000fd000000e8ffffffcb0000018f, 192'hfffffffffffda8e30000000000031c290000000000008f80);
        check_winograd_f33_5mult(256'hfffffe24ffffff2c000000d3ffffff5effffff34000000f4000001e10000011f, 192'h0000000000029f440000000000023db3fffffffffffd9889);
        check_winograd_f33_5mult(256'h0000013f000001b5fffffe89ffffff3c0000011effffffb6ffffff5200000063, 192'h0000000000016060000000000001e4f2fffffffffffde9bf);
        check_winograd_f33_5mult(256'h000001a8fffffe2000000037000001dfffffff6afffffed60000004afffffe45, 192'h000000000003f2920000000000014636fffffffffffd2883);
        check_winograd_f33_5mult(256'h000000eefffffe7ffffffeb200000085fffffe89fffffe85fffffe32fffffe8c, 192'h0000000000049e17000000000003381d0000000000033bcc);
        check_winograd_f33_5mult(256'h00000023ffffff760000006f000000a3000001f0000000abffffff41fffffe29, 192'hffffffffffff550effffffffffff94d1ffffffffffffb21e);
        check_winograd_f33_5mult(256'hffffffbe0000005cfffffe8dffffff78ffffffb5ffffff95ffffff8effffff01, 192'h000000000000a32d0000000000009218000000000001642b);
        check_winograd_f33_5mult(256'h00000127ffffffbb000000b2fffffeec00000125fffffe8cfffffec700000037, 192'hfffffffffffd7053000000000000dc45fffffffffffecdef);
        check_winograd_f33_5mult(256'hfffffe29000000b1000000ea000001c900000036000000c800000044ffffffa2, 192'hfffffffffffd93570000000000006516fffffffffffe6920);
        check_winograd_f33_5mult(256'h0000019affffff1100000131fffffea3fffffef5fffffe23fffffe1cffffff27, 192'hfffffffffffc9206fffffffffffdd111fffffffffffdc561);
        check_winograd_f33_5mult(256'h00000036fffffff6ffffffb7ffffff1a000001e1ffffff4efffffe99000001d2, 192'hffffffffffffef74000000000000d2c9ffffffffffff6398);
        check_winograd_f33_5mult(256'h0000008d0000006bfffffe6700000167fffffec300000042fffffe32000000a5, 192'hffffffffffffd7ca0000000000024f1bfffffffffffe5ba3);
        check_winograd_f33_5mult(256'h00000182000001e4000001570000001a00000153ffffff1bffffff6800000094, 192'h000000000001754dffffffffffff828afffffffffffe4da2);
        check_winograd_f33_5mult(256'h000000200000011000000104ffffff51fffffe45000000ad00000168fffffe17, 192'hfffffffffffec324000000000001ee10ffffffffffffa37c);
        check_winograd_f33_5mult(256'h0000008effffff04ffffffedfffffe47000001edfffffeef000000c300000014, 192'hfffffffffffd3a590000000000020fb9fffffffffffea722);
        check_winograd_f33_5mult(256'h0000017efffffea6000001c100000107000001ab00000188ffffffa4000000e0, 192'h000000000001f6dcffffffffffffc9fe0000000000044e28);
        check_winograd_f33_5mult(256'h000001f3ffffff7c000001d900000135fffffefa0000004b0000015cffffff26, 192'h0000000000036bfa0000000000005d9efffffffffffe4bf7);
        check_winograd_f33_5mult(256'hffffff6b0000017dfffffed9ffffff8bffffff7bffffffe200000098ffffffe0, 192'hffffffffffffa0baffffffffffff719b000000000001188e);
        check_winograd_f33_5mult(256'h0000003d0000014afffffff1000001a200000133000000bd0000005effffff4b, 192'h000000000001e4450000000000013747000000000000b0d0);
        check_winograd_f33_5mult(256'hfffffeccfffffeae0000008fffffffb0fffffea9fffffffc0000019ffffffe11, 192'h00000000000222e200000000000289c5fffffffffffccc61);
        check_rect232_matmul_11mult(384'h000001d9ffffff760000014d000001de0000016300000023000000dbffffffae0000013afffffe320000009afffffebc, 256'h000000000001b3b1fffffffffffebc160000000000036166fffffffffffcb9ee);
        check_rect232_matmul_11mult(384'hfffffe62ffffff3effffff890000003b000000f8ffffff1bfffffe99000000e700000101fffffe73000001a9fffffe1e, 256'h000000000000bc410000000000009756ffffffffffff2a0e00000000000063cf);
        check_rect232_matmul_11mult(384'h0000002efffffeea0000017200000171000000d400000060ffffff4600000056fffffe39000001deffffff9effffff91, 256'h0000000000013f0afffffffffffd67f2fffffffffffd565a000000000001de2e);
        check_rect232_matmul_11mult(384'h00000033000001e6000001ee0000001c0000014b0000009f000000b1fffffead000001e800000014fffffe77fffffe63, 256'h000000000000cb55fffffffffffcc579000000000001963dfffffffffffef445);
        check_rect232_matmul_11mult(384'hfffffe9d000000faffffff9affffff610000003cffffff17ffffff49fffffe36000000ff0000006a000000b200000132, 256'h000000000001afdf00000000000268b60000000000000b6b0000000000001ecc);
        check_rect232_matmul_11mult(384'hfffffecefffffeb2000001a4ffffff37ffffff3a00000036ffffff30ffffff79fffffe95000001f0ffffff99fffffecd, 256'h000000000002293efffffffffffc2292000000000001a658fffffffffffea99d);
        check_rect232_matmul_11mult(384'h000001f30000010800000090fffffe150000016f00000078000000a3fffffff7000001cdffffffbcffffff780000014b, 256'h000000000002cca100000000000062850000000000011c820000000000004aef);
        check_rect232_matmul_11mult(384'h00000122000001a7000001270000018e00000032fffffeba000000ef0000001cfffffe2afffffec3ffffff4e00000034, 256'hfffffffffffd3906fffffffffffe4fd9000000000001fa72ffffffffffffab66);
        check_rect232_matmul_11mult(384'hfffffea0fffffeb3fffffe2900000198fffffe830000001b000000b700000193000000dd0000009e0000011dfffffe0e, 256'hfffffffffffbd88c0000000000009c98fffffffffffff8ce000000000001629c);
        check_rect232_matmul_11mult(384'h0000016affffff8bfffffe4dffffff84ffffff41fffffee90000002cfffffea9000000710000007cffffff0afffffe8d, 256'h000000000001ac9500000000000058b7000000000000a27b000000000001ddf5);
        check_rect232_matmul_11mult(384'hfffffe78ffffff5afffffffcfffffe790000018a00000165000000f4fffffe56ffffff92ffffff1800000083ffffff40, 256'hfffffffffffecfa800000000000325c0fffffffffffe98b700000000000019d6);
        check_rect232_matmul_11mult(384'h000000a3fffffe84ffffff70fffffff1000001af0000000afffffe87000000440000001fffffff080000015cffffff7b, 256'hfffffffffffe1e31000000000001e63c00000000000057e0fffffffffffe554a);
        check_rect232_matmul_11mult(384'h000000c70000014effffffde000001b700000063ffffff6dfffffe60fffffe5200000129000001f2fffffe6500000147, 256'h00000000000076b4000000000001100cfffffffffffe957cfffffffffffd236f);
        check_rect232_matmul_11mult(384'h0000000600000128ffffff4bffffff1b0000010f000000b1fffffef3fffffeb8ffffff58ffffffc6000000120000004b, 256'hffffffffffff2ab8ffffffffffff80390000000000004b3b0000000000011bdd);
        check_rect232_matmul_11mult(384'hffffff5fffffff56000001ac000001a3000000f1000000ac0000017900000005ffffffa8ffffff4dfffffec0fffffed5, 256'hfffffffffffd3657fffffffffffe7fd50000000000013f33fffffffffffe96c8);
        check_rect232_matmul_11mult(384'h00000145ffffffe6fffffeed00000182000000cd000001b9ffffff700000011500000132ffffff72ffffffaf0000015f, 256'hffffffffffff811ffffffffffffff508ffffffffffff90610000000000038c9b);
        check_rect232_matmul_11mult(384'h0000014200000068ffffff92fffffee5fffffeaaffffffd00000010400000050000000ac000000fdfffffe8effffffc5, 256'h0000000000022be4000000000000e4c2fffffffffffe402cfffffffffffe60a2);
        check_rect232_matmul_11mult(384'hffffff1effffff5c00000163fffffe84ffffff53ffffff1c0000016900000183ffffffd3ffffff19fffffea00000003a, 256'hfffffffffffcf602ffffffffffff8ec4ffffffffffff400dfffffffffffe29ff);
        check_rect232_matmul_11mult(384'h0000008dffffff1efffffefbffffff5f000001effffffe9e0000004a00000122fffffe8affffff1effffff3800000058, 256'h0000000000023ed60000000000010d86fffffffffffe12dcfffffffffffd1af0);
        check_rect232_matmul_11mult(384'hffffffe100000094ffffffa6ffffffa5fffffe220000003e000000e9ffffff5d000000beffffffafffffff64fffffe6d, 256'h00000000000088790000000000007297fffffffffffe24a10000000000006f95);
        check_sym3_matmul_18mult(384'h000000c30000011d000001bd00000006000001ae000000c20000016f00000094000001db00000169000000b70000011a, 576'h000000000004f60000000000000340bc0000000000041fbe000000000004b9e5000000000001e09c000000000003eec5000000000004de81000000000003ea5000000000000542c5);
        check_sym3_matmul_18mult(384'h0000003b0000001dfffffee2ffffffbeffffff74000000a3ffffff5efffffe49000001bdffffffa5000000f1fffffebd, 576'hfffffffffffdb7c9fffffffffffe8346000000000001eab6ffffffffffff6b78ffffffffffff61ef000000000000a4eb000000000002c067000000000002b5a9fffffffffffcbd65);
        check_sym3_matmul_18mult(384'hfffffe16ffffff1d00000048000000daffffff0efffffe91ffffff620000005c0000009f0000007effffffb400000160, 576'h0000000000010990fffffffffffecaceffffffffffff760e00000000000044240000000000006190fffffffffffde58bfffffffffffe98a70000000000000fb8fffffffffffe7bf0);
        check_sym3_matmul_18mult(384'h0000012800000141fffffff3000001730000019afffffffaffffff66fffffe18fffffe3200000113fffffeed00000097, 576'hfffffffffffd017effffffffffff328afffffffffffc8952fffffffffff997c2fffffffffffd7233fffffffffffd1ffffffffffffffd0516000000000001d7a8fffffffffffe5b7e);
        check_sym3_matmul_18mult(384'hfffffe87000000b000000174000001d0ffffff1fffffff5afffffe1e0000012afffffee200000135ffffffe00000001b, 576'h000000000001f31afffffffffffeef16000000000001b66a000000000001cc1e0000000000031910fffffffffffee9a5fffffffffffcf722000000000000b633fffffffffffe6b06);
        check_sym3_matmul_18mult(384'hffffff270000008900000091ffffff86fffffe5c00000045000000d1fffffecc000000330000011ffffffe17fffffe6d, 576'hfffffffffffec6e600000000000089b2fffffffffffdead1000000000000aef5000000000001f4aa00000000000399810000000000027d70fffffffffffcf6e3000000000002d288);
        check_sym3_matmul_18mult(384'hfffffeabffffff5d000001effffffeec000001d1ffffffe6fffffedf00000078000000bdfffffeba000000deffffff48, 576'h000000000002a200000000000001dcfcfffffffffffd131d0000000000018df0000000000002a64efffffffffffd4a19fffffffffffe97f7fffffffffffe81560000000000031361);
        check_sym3_matmul_18mult(384'hfffffe6200000051ffffffb7000000e400000022000000c50000006700000048fffffe94fffffe7afffffe28ffffff21, 576'hffffffffffffd802ffffffffffff96c2000000000001f6e7000000000000305ffffffffffffe7cc0fffffffffffdcad6fffffffffffed415fffffffffffe4c74ffffffffffff7d81);
        check_sym3_matmul_18mult(384'h000001cdffffffb9fffffe39fffffec90000003f000000fb00000019fffffef8000001d2000001b0ffffffee000000ad, 576'hfffffffffffd39fffffffffffffdccc600000000000218ad000000000001ac77fffffffffffe37faffffffffffffbf330000000000015b7f0000000000022de2fffffffffffd68f3);
        check_sym3_matmul_18mult(384'h000000b2ffffff69ffffff6bffffff6fffffff5100000079fffffff7ffffff110000000000000194ffffff5a00000167, 576'h00000000000086b7fffffffffffecc24ffffffffffff90f70000000000008cae000000000000199fffffffffffff689d000000000000a89effffffffffff28790000000000011b29);
        check_sym3_matmul_18mult(384'hffffff0cfffffe310000009f00000001fffffe94fffffe22fffffff800000148ffffff82ffffff0f0000016400000111, 576'hfffffffffffd6826000000000001585bfffffffffffe9dcb000000000000c2e8fffffffffffbb3a7ffffffffffff611affffffffffff13ecffffffffffff89acfffffffffffbb9d0);
        check_sym3_matmul_18mult(384'hffffffe9fffffed7ffffff84ffffff24000000180000016a000000f9ffffffa5ffffff43fffffeeb0000005ffffffe43, 576'h000000000000aec00000000000011b860000000000007a50ffffffffffff1b9b00000000000160870000000000005fe9fffffffffffe739a0000000000009872fffffffffffdef32);
        check_sym3_matmul_18mult(384'h0000014effffffb00000017ffffffe4e000000f3000000ef000000a0000000b100000015000000c60000002d0000011c, 576'h000000000000b8db000000000000ec61000000000001b63afffffffffffeb5ddfffffffffffea3bb000000000000baba000000000001aafe000000000001eec40000000000015346);
        check_sym3_matmul_18mult(384'h0000017affffff3dfffffffa00000083fffffe680000017500000015000001f1000000220000006effffff5800000000, 576'hfffffffffffea3a30000000000028e00000000000000b22c000000000000b824ffffffffffffc977ffffffffffff9022fffffffffffd18f4fffffffffffe50420000000000010af4);
        check_sym3_matmul_18mult(384'hffffff51000000b0ffffff67ffffff7cfffffec5fffffe5b0000004b000001800000013dfffffebe00000115ffffff13, 576'h0000000000001746fffffffffffd76930000000000007362fffffffffffde78100000000000059310000000000016ebbfffffffffffbf15cfffffffffffedf2dffffffffffff7375);
        check_sym3_matmul_18mult(384'h000001e7000001d6000001e300000188000000280000002100000185ffffff9400000091fffffe78000001bf0000007b, 576'h0000000000032f4effffffffffffae3900000000000530920000000000023b76fffffffffffd2750000000000003c9e6000000000002dfc0ffffffffffff309b0000000000016746);
        check_sym3_matmul_18mult(384'hfffffee7fffffe29ffffffe6ffffff02fffffee2ffffffc3000000140000017800000027fffffe8d0000001afffffee4, 576'hfffffffffffd324e0000000000010b39ffffffffffffc233fffffffffffe3a92fffffffffffe9f46000000000000dbbbfffffffffffe509d000000000001721800000000000022aa);
        check_sym3_matmul_18mult(384'h000001360000017dffffff21000001260000018a000000e900000000fffffe9700000048000000c20000016800000179, 576'hfffffffffffda803fffffffffffe31fc0000000000012691fffffffffffed03a000000000000ef970000000000044cd2fffffffffffe15ee000000000003acb30000000000034279);
        check_sym3_matmul_18mult(384'hffffff59ffffff80000000a6ffffff9d0000002d00000082000000f300000034fffffecdfffffea70000007900000040, 576'hfffffffffffe8069000000000000d90a000000000000b545ffffffffffff3c6d00000000000080b000000000000075f50000000000000ad00000000000002285ffffffffffff6eb3);
        check_sym3_matmul_18mult(384'h000000ddfffffea8000000f6fffffe9ffffffe920000013c0000014f0000013e000000ac00000056fffffe4a00000141, 576'h0000000000001b2bfffffffffffefa120000000000041582fffffffffffb9172000000000000504effffffffffffa9e80000000000004f96fffffffffffe99f8000000000004a3b8);
        check_cl30_21mult(512'h000000b600000182fffffe2fffffff2b00000134ffffff3e000001cf00000153fffffec3fffffe9affffff1d000001e600000035000000d1ffffff79fffffe8f, 512'h000000000003ee790000000000037dad0000000000068005fffffffffffe1ea5fffffffffffdad4dffffffffffff1323fffffffffff94aaffffffffffffcef15);
        check_cl30_21mult(512'hffffffe0fffffeb8fffffecb000000d1fffffe420000010dfffffeca000000c4fffffea9ffffffb30000009c0000008900000001000001b20000003b000001e0, 512'hfffffffffffc6f8d000000000007f30e000000000004c414fffffffffff82301fffffffffffeff380000000000007be8ffffffffffff323cffffffffffff491b);
        check_cl30_21mult(512'hfffffe29ffffff3ffffffeee0000001affffff800000019900000037fffffe6affffffe8000000c400000109ffffffacfffffeaa000001a5ffffff58fffffea1, 512'hfffffffffffa871bfffffffffffc5b91fffffffffff8f39e000000000004d6da0000000000002400fffffffffffe647f000000000002434d000000000003771a);
        check_cl30_21mult(512'h000000e700000014fffffe35ffffffeefffffe13fffffe47fffffe6cffffff75000000640000016c000000dd000000d70000014c00000150ffffff13ffffff5c, 512'hfffffffffffcedef00000000000189dcfffffffffffcce3e00000000000035ec00000000000667340000000000040fc1fffffffffffbb577ffffffffffff0686);
        check_cl30_21mult(512'h00000112fffffe28fffffeb30000000ffffffecf0000018500000150fffffe68ffffffbc000000b3ffffffc7fffffed8000001610000016afffffebaffffff02, 512'hfffffffffffb151a000000000002c616fffffffffffebab9000000000002d7a7fffffffffffe4967ffffffffffff32b3fffffffffffb1ac8000000000006435a);
        check_cl30_21mult(512'hfffffef2000000b1000001eb00000006fffffee5ffffff89fffffeae0000003000000187ffffffbc000000eeffffffbdffffffe200000178ffffff7f000000dd, 512'hfffffffffffffad6000000000004c5b80000000000013ef4fffffffffffe5078ffffffffffff9df6fffffffffffb2dcafffffffffffff3c2fffffffffffd47a8);
        check_cl30_21mult(512'hfffffee2000001ebffffff480000009000000100ffffffcf000001c9000001d60000004800000079fffffff9fffffe690000018f000001a2fffffee400000100, 512'h0000000000038599fffffffffffd2c7b0000000000033618000000000008c91d000000000004f6f60000000000039f2a000000000002d1f5fffffffffffe9206);
        check_cl30_21mult(512'hfffffed4fffffe8200000112fffffe5cffffff76000000e7000000c300000089000000ccfffffeadfffffe81fffffebcfffffedc0000009cffffffc7fffffecd, 512'hfffffffffffe3da600000000000480f600000000000093c900000000000486d5000000000000cdc8000000000004681bffffffffffffc775000000000004681e);
        check_cl30_21mult(512'h000001a5000001d6000001e8ffffffc2fffffe2b0000003c000001eefffffea0000000a3000001a1000001b30000009500000134ffffff1fffffff3200000100, 512'h00000000000858effffffffffffdf660000000000007c2f5fffffffffffbd2e3fffffffffffb0bd9000000000003661a000000000004d4e10000000000025abd);
        check_cl30_21mult(512'hffffff81ffffffa3fffffe15fffffff400000021ffffffe300000198ffffff2300000168ffffff76fffffffffffffe99fffffe7a00000138fffffe9f00000049, 512'h000000000001d350fffffffffffb700efffffffffffa744e000000000002bc42000000000001e30c000000000002b3c20000000000066cea000000000000839a);
        check_cl30_21mult(512'hfffffeef000001ecffffff7bffffffdeffffff8e0000007b000000940000006bfffffe3d000001c5000000d6000000ba00000049ffffff5a00000111ffffff10, 512'h000000000004e6d1fffffffffffaf02900000000000192cf000000000001a26dfffffffffffceb23ffffffffffffc86ffffffffffffd44eb0000000000023c69);
        check_cl30_21mult(512'h000001ea000000c6fffffe5cffffffe4ffffffebffffff6e0000003b000001590000013b00000026000001540000002b000001d5fffffe700000014dffffff26, 512'h0000000000001da8fffffffffffea2e9ffffffffffff941200000000000460d3ffffffffffff85acfffffffffffa5e65ffffffffffff26bfffffffffffff0c64);
        check_cl30_21mult(512'hffffff3bfffffe32fffffe5e00000068fffffe36fffffe5300000028000001bcffffffdb0000004dfffffe7bffffff970000013e000000a00000013f00000058, 512'h0000000000004011fffffffffffb9061000000000004f4670000000000073730fffffffffffd740b000000000001d31bfffffffffffa9b40fffffffffffcfedb);
        check_cl30_21mult(512'h000001e2ffffffdf00000080fffffff600000035fffffe22fffffea8000001a3ffffff52fffffe95fffffe27fffffe77ffffff9dfffffe6afffffeb80000002f, 512'hfffffffffff8db15000000000001a6dafffffffffffa2b95fffffffffffd3a25fffffffffffc1599ffffffffffff8bc5ffffffffffff266ffffffffffffe5817);
        check_cl30_21mult(512'h0000017dffffff11fffffe1e000001effffffe3b0000010a000001eefffffe540000010e0000007400000021fffffe86000000fa000001e700000179000001aa, 512'hfffffffffffffea0000000000000ca74000000000001bf54fffffffffffe2357fffffffffff4a1ed00000000000cdcd8fffffffffffb17b70000000000082967);
        check_cl30_21mult(512'hffffff62000000eafffffea8ffffff46000001e1ffffffeeffffff03ffffff55000000ea000001a2ffffffeb000000cfffffff04ffffffa5ffffff000000001a, 512'hfffffffffffed4c200000000000124b7000000000003d47100000000000215d5000000000003fdd0fffffffffffdcb78ffffffffffffe0b5fffffffffffe8cd1);
        check_cl30_21mult(512'h0000017d00000170ffffff4cffffffb8fffffe3600000000ffffff0b0000006dfffffec8ffffffcdfffffecd0000011ffffffe8000000066fffffff300000068, 512'h0000000000018533000000000000334a000000000002245dfffffffffffe6689ffffffffffff0bb2fffffffffffff6ba0000000000009c7afffffffffffee651);
        check_cl30_21mult(512'hffffff92fffffffa0000002afffffe1c0000000a000001d4fffffeebffffff95000000f7fffffe2e0000002affffffe80000012ffffffe9bffffff39ffffff02, 512'h000000000000d14b00000000000148d5fffffffffffa2acc000000000000e8500000000000010646000000000004018afffffffffffd7437ffffffffffffb2c9);
        check_cl30_21mult(512'h0000017d00000021ffffff4dffffff1d0000011dffffffc600000180000000fc0000005efffffe26ffffff75000000740000018600000020fffffeb6000001dc, 512'h000000000002eab7fffffffffffc15e5000000000000c617000000000002730100000000000530f2000000000004a892fffffffffffc98c7ffffffffffff4d9e);
        check_cl30_21mult(512'h0000002bfffffe890000004cffffff8500000145fffffeea00000064fffffe5900000043fffffebaffffffe0ffffffab00000147fffffe7d00000140fffffe78, 512'hfffffffffffeac9d000000000002c1ca0000000000030106fffffffffffd178b0000000000008392fffffffffffefc0e000000000004d4dffffffffffffc4279);
        check_dual_quat_24mult(512'h00000144ffffffb5ffffffa6000001f3fffffe11ffffff06fffffed5fffffe40ffffff180000010d0000013ffffffeb900000025ffffff1c000001b2ffffff8b, 512'h00000000000216baffffffffffff9d9500000000000391d6fffffffffffc9f09000000000003684afffffffffffe365ffffffffffffbc9a4000000000002f5af);
        check_dual_quat_24mult(512'hfffffe62ffffff11fffffeb7000001cb000001b1fffffe31fffffeeb000000df0000016a0000009200000142000000e50000004bfffffe82000001a4ffffffd6, 512'hfffffffffffe421dfffffffffffa5a4bfffffffffffe019b000000000000a5bc0000000000048a6dfffffffffffbc0a2fffffffffffcda8efffffffffffe6da2);
        check_dual_quat_24mult(512'h0000003e000000b7fffffe30ffffff78000001e200000193000001e4000000d2ffffffea00000169000001d80000001b00000091000001c8fffffe2f000001df, 512'h0000000000025e750000000000011184ffffffffffffc71b000000000003f1f2fffffffffff69c91fffffffffffdafcb0000000000008ca20000000000027261);
        check_dual_quat_24mult(512'h000001c5000001a70000017b000001eafffffece000000a6000000a6000001eefffffff9fffffe3cffffff36fffffe69fffffeb8000000a7fffffe4fffffff29, 512'h000000000007148dfffffffffffbfcb2fffffffffffdcf8afffffffffffe71cd000000000005860c0000000000039da8fffffffffffc4bb6fffffffffffac821);
        check_dual_quat_24mult(512'hfffffeddfffffe13ffffff3100000084000000a1fffffe38ffffffee000001beffffff15fffffe5500000196000000d9000000f50000003bfffffeb70000003c, 512'hfffffffffffead380000000000022921ffffffffffffb63cfffffffffffa2906fffffffffff94844fffffffffffc21b5000000000000ec52fffffffffffee143);
        check_dual_quat_24mult(512'h000000960000001d0000006100000035fffffeff0000000700000153fffffe4200000036ffffff74fffffef500000031ffffff9effffffe7fffffe65ffffff04, 512'h0000000000008a86fffffffffffffdeeffffffffffff557b0000000000003eb10000000000021dddfffffffffffed99a0000000000014789ffffffffffff55ca);
        check_dual_quat_24mult(512'hfffffe2cfffffe1bffffffb3ffffff9700000045fffffe67ffffffcf000000bf00000089fffffec2fffffebbfffffefefffffeb400000048fffffed800000010, 512'hfffffffffffbdf830000000000010a18000000000000c293000000000003a78a0000000000014008000000000001666affffffffffff867e0000000000049c68);
        check_dual_quat_24mult(512'h00000112ffffff65ffffffa5ffffff29000000a1000000abfffffeb8ffffffebfffffe6afffffe1fffffff6cfffffe58000001090000010efffffe91000001ce, 512'hfffffffffffb9185ffffffffffff0d6c0000000000008529ffffffffffff3dcb0000000000022236fffffffffffe7d7f0000000000013bc0fffffffffffe999e);
        check_dual_quat_24mult(512'h000000500000017f0000001d00000129ffffff050000015600000151fffffff100000187000000d2fffffea4000000cb0000013effffff56fffffebf00000006, 512'hfffffffffffe7beb0000000000043554ffffffffffff8378ffffffffffffe4a1000000000000bd350000000000054f040000000000012dedfffffffffffbe285);
        check_dual_quat_24mult(512'h0000003ffffffe82fffffe9afffffe0d0000014dffffff90fffffe67000001e8000000d60000000900000090ffffffb8000000ba00000050ffffff6600000018, 512'h0000000000007f200000000000004043fffffffffffe7b31fffffffffffd82dc0000000000028630fffffffffffcbf03fffffffffffdb4f0000000000000faaf);
        check_dual_quat_24mult(512'h000001d1ffffff78fffffe6100000104000000c600000069fffffe21000000a5ffffff0efffffefffffffe82ffffff8e0000018effffff06000001d2ffffff43, 512'hfffffffffffbc86c000000000000ea85fffffffffffd90dcfffffffffffd65770000000000032e75fffffffffffd610dffffffffffff8d67fffffffffffa3e62);
        check_dual_quat_24mult(512'h0000006c000000bf0000005a000000c400000050fffffec3ffffff46000001080000002cfffffe16000001effffffe29ffffff6a000001ba000000fdfffffebf, 512'h0000000000023abcfffffffffffd318a000000000000c88d00000000000178910000000000001020fffffffffffda022fffffffffffeb214fffffffffffaf854);
        check_dual_quat_24mult(512'h000000e7ffffffe100000068fffffe6fffffff04000000b4ffffffee0000010c000001d0fffffeae00000079000001dd0000000e000001c7000000b2fffffff5, 512'h00000000000433c7000000000000162300000000000374e4ffffffffffff5244fffffffffffd243e0000000000049dfbfffffffffffa934affffffffffff5f43);
        check_dual_quat_24mult(512'hfffffe7ffffffe51fffffe8efffffe100000007f00000028ffffff4afffffea3ffffffad000001ceffffff0efffffe20ffffffd20000007bffffff3a000001d7, 512'hfffffffffffe86e1fffffffffffeb5cffffffffffffb3ca8000000000007a5daffffffffffffdadefffffffffffc4fa90000000000012f090000000000003994);
        check_dual_quat_24mult(512'hfffffea6ffffff92000000940000008cfffffe11ffffffd200000065fffffe88fffffe6efffffef40000015fffffff58ffffffd200000149fffffe510000016e, 512'h0000000000013d20000000000000f5e0fffffffffffc62720000000000000b5600000000000254790000000000042616000000000001a343000000000001b11c);
        check_dual_quat_24mult(512'hffffff96000001dcffffff24ffffffcd0000011fffffffd2000000f5000001ce0000015effffff3cffffff0cffffffd40000010100000088ffffffb0ffffffec, 512'h0000000000000110000000000002d124ffffffffffffb11cfffffffffffd5e5e000000000000ee100000000000021a68fffffffffffe2226000000000002e2f1);
        check_dual_quat_24mult(512'hffffff3b0000017cffffff4c00000151fffffeb8fffffe740000007f0000003dfffffe2bfffffeddfffffee6000000d7ffffff39000000e500000116ffffffa9, 512'h000000000001378effffffffffff03d1ffffffffffff648ffffffffffffa81f40000000000016aa5000000000001efc8000000000002ec790000000000023c04);
        check_dual_quat_24mult(512'hfffffef200000184000000d0000000b4ffffff59fffffeb50000013ffffffe73fffffef7ffffff96fffffe8f00000073ffffff63000000a000000031ffffffa0, 512'h000000000002931a0000000000003f0cffffffffffffb50afffffffffffcf33e00000000000270bdfffffffffffde7b10000000000012e550000000000037041);
        check_dual_quat_24mult(512'hfffffee0000000830000003effffff42000001b10000003700000033000001eeffffff8f000000d2ffffff19ffffff6f00000182000001bcffffffdbffffff04, 512'hffffffffffffdffefffffffffffe0b5d00000000000096d90000000000004dedfffffffffffd120e0000000000016552ffffffffffffd5b1fffffffffffd53c7);
        check_dual_quat_24mult(512'hfffffebf00000014ffffff41fffffe32000000fc0000008800000158fffffed4ffffff3ffffffeb900000170ffffffc4000000ba0000005efffffe8cffffffd3, 512'h000000000001b1d50000000000044fd70000000000011561000000000000d051fffffffffffb6398fffffffffffcd119000000000002a78a00000000000233d7);
        check_cmat2_21mult(512'hffffff8c0000009700000008000000c5fffffe480000007effffff46000000fffffffe310000013e0000006e0000001affffff650000004bffffff3d00000164, 512'hffffffffffffd7abfffffffffffde9e0fffffffffffea6c6ffffffffffffaa2b000000000002a52dfffffffffffc28abfffffffffffe6136fffffffffffe448f);
        check_cmat2_21mult(512'hffffffb3fffffef3000000cf00000090000001930000002f000001920000015d000001d6000001d500000017ffffff3000000140000000b40000015f000001df, 512'h000000000001fcf3fffffffffffeca9dffffffffffff2ce60000000000026f260000000000038ee30000000000060781ffffffffffffe4900000000000038b7a);
        check_cmat2_21mult(512'h0000008100000012ffffff720000015fffffff730000010dffffff9a00000026fffffeedfffffe19ffffffbb00000026ffffffc3ffffff98000000890000019d, 512'h0000000000004819fffffffffffedd50fffffffffffd584effffffffffffe50d000000000002bef00000000000000ba6ffffffffffff8a2fffffffffffff1259);
        check_cmat2_21mult(512'h000001afffffff8000000176000001d30000013fffffff050000004800000062ffffff8effffff7800000180000001040000018100000188fffffe29fffffe79, 512'hfffffffffffe63700000000000044f0b00000000000321abfffffffffffb5f4dfffffffffffec2d2000000000000c7f0000000000002eea2fffffffffffea936);
        check_cmat2_21mult(512'hfffffefdfffffee8fffffebf0000000200000084ffffff9ffffffff00000014dfffffeadffffffc900000019fffffeceffffff8afffffe2b0000003afffffe62, 512'h000000000001b271000000000003f596fffffffffffe528700000000000321d0000000000001a5ceffffffffffffe7e9000000000001afd8ffffffffffffbe11);
        check_cmat2_21mult(512'hfffffe73fffffe83fffffeeaffffffa3fffffe8affffffe000000073ffffff6f000000970000001c000001920000008dfffffe70ffffffb6fffffefcffffff54, 512'h000000000000d6ffffffffffffffd585ffffffffffff3e4bfffffffffffde849fffffffffffe494c000000000000858afffffffffffcf01cffffffffffff45c2);
        check_cmat2_21mult(512'hffffff4a000001a3fffffe0ffffffe6f0000019bfffffe4f00000118ffffff69000000aefffffea6ffffffe30000008effffffb3fffffe710000009ffffffe78, 512'hffffffffffffdf180000000000059202fffffffffffb917d0000000000016b8efffffffffffd8e8ffffffffffffb2737000000000000884fffffffffffff0a7e);
        check_cmat2_21mult(512'h0000015a00000152fffffecf0000018b0000013c000000430000017cfffffffdffffff690000006cfffffec5fffffe8bfffffe64ffffff6efffffefefffffea4, 512'h0000000000017174fffffffffffdfcd80000000000038f12fffffffffffc787efffffffffffcc412ffffffffffff89e7fffffffffffd59bffffffffffffbdf99);
        check_cmat2_21mult(512'hffffffd2ffffffe9000001d900000177000001b5fffffe71000001b80000003f0000013affffffbd0000010f000001d5fffffe92fffffe69fffffe21000000ca, 512'hffffffffffff7182fffffffffffae7b3fffffffffffb5c84fffffffffffe4af2ffffffffffff9eaefffffffffffa8ea100000000000140980000000000025f87);
        check_cmat2_21mult(512'hffffffe6ffffffbd0000018dfffffe4cffffffd000000009fffffe4affffffd7fffffff2ffffff7300000109fffffe70fffffe3cffffffadfffffec5ffffffc2, 512'hfffffffffffc92350000000000029315fffffffffffd2a4f0000000000019b9b000000000002ffa2000000000000f058000000000001ed64000000000000f0d8);
        check_cmat2_21mult(512'h0000009bfffffe52ffffff11000000e50000003a00000024ffffff0affffffbefffffe7bffffff72000001dafffffeb8fffffe1700000179fffffe9d00000074, 512'hfffffffffffe9d3fffffffffffff2208ffffffffffffdbb7fffffffffffa7361000000000001f2eefffffffffffebcec0000000000020c8effffffffffffe466);
        check_cmat2_21mult(512'h0000007800000136ffffff46ffffff140000012600000140ffffffc900000130fffffe74000000d3fffffef3ffffff81000001c70000010efffffe59ffffffb0, 512'hfffffffffffdf530fffffffffffc1bc000000000000105480000000000003ecefffffffffffb8f17000000000000e5a000000000000023b3fffffffffffc38c6);
        check_cmat2_21mult(512'h0000018d00000094fffffe600000005b0000011e00000084ffffff1affffff52ffffffc10000017a00000081000001830000005cffffff4afffffefb00000103, 512'hfffffffffffe6ef70000000000036e3a0000000000013460000000000000a114fffffffffffe285a000000000001eacc000000000001631a000000000001bb92);
        check_cmat2_21mult(512'h000001580000007700000024fffffec500000028ffffffb9ffffff0ffffffe2e000000440000007cffffff0d00000027ffffffe3ffffff35ffffffb300000100, 512'hffffffffffff23df000000000000cd5fffffffffffffd7830000000000004632fffffffffffed6cb000000000000f469000000000001ff56ffffffffffffe4a7);
        check_cmat2_21mult(512'h0000017400000185ffffff16fffffee0000000e0000001c600000123000000f500000068ffffffd0fffffeb2ffffff7a0000014e0000001dffffff48000001db, 512'hffffffffffffcf64fffffffffffec606000000000001a4d6fffffffffffc5e940000000000021009000000000001ef0dfffffffffffd31a5fffffffffffea645);
        check_cmat2_21mult(512'hffffff1bffffff4afffffe7c0000018900000078ffffff08fffffe0d000001b7fffffed6000000730000006dffffff65000000d5ffffff51000000f5000001bb, 512'h0000000000012627000000000002bd36fffffffffffb14e6ffffffffffff15daffffffffffff70a200000000000418f8fffffffffffac7b4fffffffffffd9262);
        check_cmat2_21mult(512'h000001e300000099fffffe89000000b0ffffff64ffffffab000000a2ffffffbe0000007effffffe40000007bffffff8d000000bffffffe79000001f3ffffff89, 512'h000000000000f37d000000000002d68bfffffffffffea3a700000000000175ebffffffffffffbdfcfffffffffffebe8e000000000000abf5ffffffffffff5149);
        check_cmat2_21mult(512'h0000018600000157ffffffc400000111000000c4ffffffdb00000062ffffff5800000053ffffff8effffff7afffffe1a00000116ffffff78ffffff97000000fd, 512'h000000000001671000000000000109df000000000000c9d5fffffffffffbbccd000000000000403efffffffffffeb239ffffffffffffd100ffffffffffff4508);
        check_cmat2_21mult(512'hffffff7300000137ffffff0d0000012dfffffff7fffffe16ffffff7cffffffb3ffffffe9fffffe3900000075fffffe2300000180000000e2ffffff3900000035, 512'hffffffffffffbf32000000000001cba4000000000002819e0000000000007892fffffffffffc17e3ffffffffffff53fdfffffffffffce16effffffffffff515a);
        check_cmat2_21mult(512'h000001f30000003900000138fffffe43fffffe8200000120ffffff5effffffc6ffffff17ffffff95ffffff3f000001b400000181000001db000000e2ffffff13, 512'h000000000003608ffffffffffffea139fffffffffffd9e300000000000007d310000000000014c0afffffffffffe15bafffffffffffe70c8fffffffffffcff0e);
        check_quat_8mult(256'hfffffe0efffffedffffffeebfffffe47fffffe5bfffffef6fffffec0fffffe3e, 256'hfffffffffffda53e000000000003a06300000000000404410000000000068a0f);
        check_quat_8mult(256'h000000e1ffffff83000001c900000186000001e40000008500000034ffffffdf, 256'h000000000001bfc7fffffffffffefe700000000000044839000000000001bd86);
        check_quat_8mult(256'hfffffe75000000c00000007f000000310000001c0000009400000084fffffe43, 256'hffffffffffff797dfffffffffffe3a9d000000000000ac4c000000000002cd8f);
        check_quat_8mult(256'hffffff34fffffe8dfffffe7a0000018bffffffb8fffffef6fffffe83000000d3, 256'hfffffffffffb2de300000000000246bd00000000000134a7ffffffffffff7baf);
        check_quat_8mult(256'hfffffe50000001adfffffe770000013900000137fffffe55000000670000018b, 256'hffffffffffff79eb000000000001fd69fffffffffff8d4bffffffffffffcfec7);
        check_quat_8mult(256'h000000fc000000edffffff99fffffe31fffffe98ffffffcf000001ed00000161, 256'h0000000000020fc7000000000001701800000000000187f60000000000059b46);
        check_quat_8mult(256'h0000004b000000fdfffffe2400000112000001200000017effffff31ffffffae, 256'hfffffffffffdb1ba0000000000030290ffffffffffff95c100000000000315ef);
        check_quat_8mult(256'h000001bcffffff8700000046000000c00000016200000138ffffffcffffffece, 256'h000000000003ec5600000000000146e2000000000000652efffffffffffeb8a1);
        check_quat_8mult(256'h000001c5fffffe40ffffffb4ffffff4bfffffea5ffffff1d0000009a000001c5, 256'hfffffffffffd7aba000000000000b3f700000000000530c5000000000002c60c);
        check_quat_8mult(256'h00000031fffffeb400000079ffffffa2000000e9fffffe3dfffffe52ffffffdc, 256'hfffffffffffea1bbfffffffffffdcc9900000000000092bd000000000002a661);
        check_quat_8mult(256'h000001e800000057ffffffb200000155fffffff5ffffffcf0000009600000097, 256'hffffffffffff6040fffffffffffea90b000000000000acb4000000000001353d);
        check_quat_8mult(256'hfffffea20000012ffffffe0cffffff32000001280000012bfffffe6c0000013b, 256'hfffffffffffaf1d5fffffffffffc193afffffffffffd80c9fffffffffffdccf6);
        check_quat_8mult(256'hfffffe8fffffffc4fffffed0ffffff20000001e600000102ffffffe500000024, 256'hfffffffffffd7f62fffffffffffdd7d6fffffffffffd0c7bffffffffffff5b90);
        check_quat_8mult(256'h00000088fffffea6fffffedeffffff55fffffeaf0000011900000140000000ce, 256'h000000000002bcdc0000000000024926000000000002827b000000000000dc5d);
        check_quat_8mult(256'hffffff3afffffe2b00000197fffffe75fffffed1ffffffe9ffffff97fffffe5a, 256'hfffffffffffedc04fffffffffffefbf8fffffffffffb8ddc000000000003fed7);
        check_quat_8mult(256'hffffff7cffffff9c000001eafffffe580000017afffffe16ffffff830000005a, 256'h0000000000000202000000000000463c00000000000662b00000000000013a40);
        check_quat_8mult(256'h000000bafffffe6affffff2700000041fffffeecfffffed3ffffff68ffffff12, 256'hfffffffffffd15b0000000000001cb5cfffffffffffeb5a3fffffffffffefeeb);
        check_quat_8mult(256'hfffffe6bffffff42000000330000004bfffffe7d0000015700000038fffffe56, 256'h000000000003d477fffffffffffe9b51fffffffffffe82a0000000000001c2ac);
        check_quat_8mult(256'h000000cefffffef2ffffffe700000047ffffff70000001310000012e00000186, 256'h0000000000007f220000000000011376000000000002f0fffffffffffffff129);
        check_quat_8mult(256'hfffffe98fffffebafffffea5fffffed200000041ffffff0e000000c7fffffe86, 256'hfffffffffffdc03d000000000003ecaafffffffffffdcc2dffffffffffff8172);
        check_sym4_matmul_44mult(640'hffffff9bffffff0d00000066000000a2ffffffeeffffff7ffffffecffffffecc00000116fffffec2000001ccffffff7cfffffff1fffffe4e000001af0000009b0000006dfffffe960000008affffff31, 1024'hfffffffffffeaf32ffffffffffff1db3ffffffffffff39e2fffffffffffff7c10000000000006145ffffffffffff8f0600000000000015570000000000024561ffffffffffff348cfffffffffffeae1b000000000001f54ffffffffffffd9555000000000003cb2efffffffffffdcbe5fffffffffffd094f000000000000027d);
        check_sym4_matmul_44mult(640'h0000013d0000013d0000002ffffffe3e00000044ffffff6d0000016f000001c9fffffef3000000ecffffff26fffffff100000096000001bbfffffe2e000001b7ffffff44fffffea7ffffff1effffffdd, 1024'hfffffffffffbf04fffffffffffff477400000000000427460000000000014fcb0000000000011305fffffffffffd680c000000000000b0770000000000024238ffffffffffff1ade000000000004de10fffffffffffda50effffffffffff4e9e0000000000026479fffffffffffb03b500000000000207dafffffffffffcb4fc);
        check_sym4_matmul_44mult(640'hffffff9e0000019a00000134000001d7000001ef000000e6fffffe75fffffee0ffffff46fffffe8affffff14000001ea000000c200000155ffffffb4fffffe55fffffff6ffffff4fffffff2effffff3d, 1024'h000000000006c7e7fffffffffffcb692fffffffffffab28cfffffffffffd0a05000000000000d9a30000000000010d9cfffffffffffea20f0000000000027f01fffffffffffeca4a000000000003f0e4000000000000c97a0000000000030b36fffffffffff8da9c0000000000053fa4000000000005ab2d0000000000043847);
        check_sym4_matmul_44mult(640'hfffffe92000001ee000001d0000000da000001b000000161fffffe3c000001c0fffffe51ffffff3600000112ffffffc9fffffe680000018dfffffeda000000a9fffffedb000001cb00000035fffffe17, 1024'hfffffffffffc7cb4fffffffffffe501c000000000006fa80fffffffffffa52aafffffffffffcc460000000000000941b0000000000002537000000000004b81ffffffffffffc3e660000000000011bf5000000000000cf8e000000000004cf92000000000002c016000000000001a2edfffffffffffa4b950000000000048005);
        check_sym4_matmul_44mult(640'hfffffe2affffff4efffffedafffffe280000008d00000168ffffff52fffffe6cffffff0f0000000a0000002100000166ffffffb1000000c7ffffff62000000350000010700000082fffffeecfffffe37, 1024'hfffffffffffdb650fffffffffffbbad2000000000001d3c40000000000026358ffffffffffffb7e2fffffffffffe47d4000000000001c687ffffffffffffb8fb00000000000192dffffffffffffc3b71000000000000dbee000000000003ef17ffffffffffff21f9fffffffffffdafb5ffffffffffffe878fffffffffffed050);
        check_sym4_matmul_44mult(640'hffffff7a0000016a000000c000000059000000ea00000004000001ca000000c900000000000000ceffffffc3fffffe4b0000008c000000a6ffffff6a0000018affffff7ffffffeda00000036000001cc, 1024'hfffffffffffe58b20000000000010b490000000000011a22ffffffffffffbb1effffffffffff4578fffffffffffc2c500000000000028a20000000000003aca20000000000003958ffffffffffffeb42ffffffffffff8852000000000000a4e2fffffffffffd628dfffffffffffdf3e90000000000031d04000000000000c514);
        check_sym4_matmul_44mult(640'hffffff10000000440000009500000025ffffff6c0000013cffffffa8000000320000017c00000119fffffe5e00000097000000a3000001980000011400000132fffffe21ffffffc7ffffffe8000001c7, 1024'h00000000000249d3000000000000289fffffffffffff93d3fffffffffffe360fffffffffffff76a0000000000001a6ecffffffffffff3c48000000000000c7440000000000024490ffffffffffff2153000000000001a9d50000000000013ce8000000000002417affffffffffff6f64ffffffffffff3f6b000000000002af6f);
        check_sym4_matmul_44mult(640'h000000c6fffffe410000009e00000070fffffe34ffffffeffffffea100000184000000affffffff0ffffffa9fffffe87000000e6000001b5000000a00000017effffff78000001e0fffffe88ffffff1a, 1024'h0000000000039c21fffffffffffe754efffffffffffe9aa2000000000000f2c6000000000000d6e400000000000213e1fffffffffffda3a6ffffffffffff4da70000000000026aaa000000000000f2b20000000000024b0efffffffffffe3fa400000000000260c1ffffffffffff8d52ffffffffffffb87e0000000000008700);
        check_sym4_matmul_44mult(640'hfffffe84ffffff04ffffffbcfffffef2000000a0fffffee0ffffff28fffffee6ffffffe3000001de000000c9fffffe15fffffe88fffffe3300000101000001ee00000028fffffff2ffffff73fffffebc, 1024'h000000000003030e0000000000012e70000000000000e0460000000000040018000000000001333c00000000000036740000000000032d980000000000038ecc000000000003c565fffffffffffd3c98fffffffffffe57850000000000010d7afffffffffffd981c0000000000013fbcfffffffffffee610ffffffffffff7777);
        check_sym4_matmul_44mult(640'hffffff9f000001a700000141000001d40000009efffffe930000014efffffed7000000da00000074ffffff40fffffec3ffffff470000010cffffffc5ffffff31ffffffbc00000154ffffffca00000045, 1024'hffffffffffff3eecfffffffffffe96c100000000000037acffffffffffff64860000000000006487fffffffffffe9e36fffffffffffc235700000000000237e00000000000028e12ffffffffffff7ce1fffffffffffe86ba0000000000022a68fffffffffffcdf50fffffffffffca06cfffffffffffea8ca0000000000018280);
        check_sym4_matmul_44mult(640'hffffffc6fffffed9fffffe67ffffffa2ffffff8c00000171ffffff840000018bfffffee80000007a00000038000001000000006f000000560000011e000000dd000001e000000001ffffff1800000122, 1024'hfffffffffffdfb65fffffffffffc6b19ffffffffffff3bc6fffffffffffecb90ffffffffffffc1cffffffffffffead75ffffffffffff8dc4fffffffffffce88600000000000164bdffffffffffff4b3d0000000000018c81ffffffffffff8752ffffffffffff1f04ffffffffffff0a80fffffffffffefc8a0000000000007fe0);
        check_sym4_matmul_44mult(640'hffffff50000000e7ffffff00000000f9000001980000014600000102000001750000012fffffff5e0000003ffffffe6700000178fffffed300000101ffffff1efffffecbfffffe5dffffffe3fffffec0, 1024'hfffffffffffbc6dc000000000001b68affffffffffffb85dfffffffffffe9dddfffffffffffe5c77fffffffffffdd153fffffffffffdb84cfffffffffffb9c7ffffffffffffe77bf0000000000002941fffffffffffae362fffffffffffdfe810000000000011c97ffffffffffff2d3dfffffffffffeac61fffffffffffe4bfe);
        check_sym4_matmul_44mult(640'hfffffeed000000ef00000124fffffef2000001c4ffffff4800000089ffffffacffffffe900000169ffffffddfffffe37000001d4ffffff2400000176000001e4000000ed0000019600000157ffffff35, 1024'h00000000000178ca000000000004762f000000000000327600000000000426edfffffffffffaf2530000000000000ca60000000000049f3bffffffffffff71e50000000000009ac0fffffffffffc35d100000000000015e7fffffffffffdfc69fffffffffffdd011000000000003ccdd000000000000d4a100000000000029c9);
        check_sym4_matmul_44mult(640'h000000d2fffffe6900000091fffffe3bffffff26000001610000019a00000128ffffffe7ffffff64000000d400000148fffffe5000000117ffffff980000019a0000002500000017ffffffc500000106, 1024'hfffffffffffbc20d0000000000025929fffffffffffc8738fffffffffffeb902fffffffffffd02ca000000000000bfb400000000000112e5ffffffffffff772e0000000000002d9d00000000000200d30000000000016105000000000000733e0000000000001658fffffffffffcd672000000000005aec9fffffffffffdb3aa);
        check_sym4_matmul_44mult(640'hffffff4dffffffb8fffffe69fffffe86000000d7000000caffffff2afffffe86000000defffffe440000002200000182fffffe90ffffff09000001d7ffffff59000001490000005a000001b3ffffff51, 1024'h0000000000033170fffffffffffd9159fffffffffffe1ee4fffffffffffe9efe000000000000e6b8ffffffffffff8835fffffffffffeb6a1000000000003434f00000000000243b400000000000121dc000000000002b9a0ffffffffffff723bfffffffffffef864fffffffffff970e40000000000000692000000000003026e);
        check_sym4_matmul_44mult(640'h000001d7fffffef3ffffff1b00000080000000bdffffff20fffffe19000000c3ffffff2e000001b0fffffeba0000004f000001c4ffffff2400000126fffffff8ffffff29ffffffe20000001e0000010c, 1024'hfffffffffffb52dffffffffffffef81300000000000371daffffffffffffb851000000000001a7e5000000000002260cfffffffffffe0052fffffffffffe305d000000000002eb42ffffffffffff625bfffffffffffe4336000000000000bbeefffffffffffbe0affffffffffffc93f60000000000013c74000000000002d6a5);
        check_sym4_matmul_44mult(640'h000000eb00000103fffffe580000011d0000003efffffe8fffffff1c00000143ffffff1cffffffa3fffffe14fffffec3ffffff9c000001e6fffffe6b00000084ffffff87ffffffa90000011100000048, 1024'hffffffffffffbe53fffffffffffbe1ed000000000001e9c5ffffffffffffcfb7fffffffffffca0c2fffffffffffe0ab3ffffffffffff450f00000000000004c3000000000002c8c9000000000005671dfffffffffffe8673fffffffffffea1ccfffffffffffe9f1affffffffffffbe30ffffffffffff056b0000000000017b86);
        check_sym4_matmul_44mult(640'h000000cefffffe130000010000000048fffffe0cfffffe53fffffe4400000195fffffe1c000000e9fffffe370000008dffffff4d00000095fffffe92fffffe1ffffffe2100000001fffffe400000011f, 1024'hfffffffffffcf7a1000000000000ca940000000000029143000000000002a311000000000002863c00000000000820200000000000080b7e0000000000038597fffffffffffb15d400000000000382fd000000000005c3a2fffffffffffed45700000000000064f50000000000047bdd0000000000017640000000000007bce3);
        check_sym4_matmul_44mult(640'hfffffe1e0000006b000001d2fffffe7affffffd20000011efffffe40fffffed70000010e000001420000006cfffffeab00000004fffffed9000001edfffffeecfffffe33ffffff8affffffdbfffffe2d, 1024'h0000000000006ed300000000000417fffffffffffffee6ae000000000003eed700000000000273220000000000010b4bfffffffffffff030000000000002df73fffffffffffe0bdcffffffffffff140affffffffffff34d0fffffffffffa225f0000000000004162fffffffffffb41cc00000000000131ea00000000000275be);
        check_sym4_matmul_44mult(640'hfffffed8fffffe31ffffff4b000000250000000ffffffff4ffffffd7000000d200000029000000d30000011ffffffe6e000001a1ffffffba000001e9000000e3ffffffa500000176fffffe5b000001a3, 1024'h0000000000005a43fffffffffffdaec3fffffffffffb3e040000000000025bbdfffffffffffdd90b000000000002f7a4fffffffffffd4d0300000000000049e600000000000092c9000000000001b0f1ffffffffffffbde6ffffffffffff1f8300000000000072f4ffffffffffff50effffffffffffef8d10000000000011a61);
        check_mat333_23mult(576'hfffffe77ffffff44ffffffa6ffffff00ffffff78fffffe61fffffe5efffffe11fffffecafffffe29ffffff0700000017ffffff02000001d6fffffe33fffffe3e00000172ffffff44, 576'h0000000000042bcbffffffffffffa3050000000000017155000000000005376efffffffffffda7820000000000020eac0000000000070d1cfffffffffffc49bc000000000004397d);
        check_mat333_23mult(576'hfffffe1100000090fffffedffffffe0f000001d8fffffe13ffffff48fffffeb6ffffff9bfffffed500000111ffffffd1000001e7fffffe640000018cffffffc500000004fffffe70, 576'h00000000000396b0fffffffffffd03dd000000000002fd310000000000063802fffffffffffaeeab00000000000637affffffffffffe7a690000000000014d4cfffffffffffec120);
        check_mat333_23mult(576'hffffff65000001aeffffff73fffffec20000014d00000069ffffff06000001b4fffffe39fffffe5f0000019afffffe99ffffffb8ffffffcefffffe3700000017000000ddfffffe6b, 576'h00000000000076e0fffffffffffe3a0dfffffffffffeb8d0000000000001b1c5fffffffffffe1c4ffffffffffffec560000000000000f3b9fffffffffffc91a90000000000012415);
        check_mat333_23mult(576'h0000012dfffffea500000126000000740000017e0000014bffffffd8fffffff1fffffe2000000182ffffff67000001310000000a00000076000000effffffebd00000062000000e3, 576'h000000000000455affffffffffff1cb5000000000001275affffffffffff1c33000000000000e976000000000003145700000000000220baffffffffffff593efffffffffffe18b7);
        check_mat333_23mult(576'h00000085fffffeb9fffffedc0000006c0000017000000014fffffe51000000fc0000018e000001a2fffffecefffffed500000003fffffe4a00000167fffffe8ffffffffe000000c8, 576'h0000000000027a3900000000000192c8fffffffffffcb5f800000000000097d4fffffffffffd0920000000000001958cfffffffffffb058800000000000050ea0000000000048fb9);
        check_mat333_23mult(576'h0000017dfffffe7300000018ffffffb9fffffe89ffffff84000000470000018bfffffe86fffffe960000014c000000610000017c0000018e0000006c00000071fffffe78000001b4, 576'hfffffffffffba28affffffffffff602600000000000011c1fffffffffffe0106fffffffffffe1acafffffffffffe73b50000000000013f1400000000000504fefffffffffffe3dc3);
        check_mat333_23mult(576'hffffff3700000000000001bffffffe23000000b5ffffffa8ffffffee00000157ffffff68ffffff4dffffff1600000039000001a9ffffff4dfffffe45ffffffbdffffffa0000001eb, 576'h000000000000178e000000000000101a0000000000032c94000000000002910c0000000000015673fffffffffffdb3cc0000000000026dcdffffffffffff599ffffffffffffc86e9);
        check_mat333_23mult(576'h000001e9fffffef70000014fffffff5dfffffe6effffffa00000000affffffb400000131000001660000001efffffea2000001a90000014dffffff500000005fffffffe6fffffed4, 576'h0000000000017036fffffffffffebe93fffffffffffc910efffffffffffc5d0cfffffffffffdebbc00000000000263ba00000000000000ffffffffffffff7f56fffffffffffec128);
        check_mat333_23mult(576'hffffff100000003d000000f2fffffe69fffffe99ffffff1cfffffe85ffffffde0000019f0000019f000000c8000000c5000000dffffffeb0ffffff8dffffff1bfffffef10000014d, 576'hfffffffffffdd799fffffffffffdf44200000000000066b3fffffffffffcff720000000000018a94fffffffffffe3f7efffffffffffc08c2fffffffffffd4d370000000000010772);
        check_mat333_23mult(576'h0000010bffffffacffffffa100000147fffffea70000001d0000014bfffffeba00000056fffffe25000000ae0000017b0000007e00000137fffffebefffffe1b00000028000000f8, 576'hfffffffffffe9b3a000000000000409600000000000198e9fffffffffffcc084ffffffffffff3fab000000000003b227fffffffffffc5675ffffffffffff6260000000000003d765);
        check_mat333_23mult(576'h0000019e000000e8000001cbfffffe95000000dd000000eeffffff49fffffeaa00000092fffffeaafffffe2700000108ffffff39fffffe97ffffffa9fffffeb300000022fffffef1, 576'hfffffffffffacd85fffffffffffbf8e0ffffffffffff7633000000000000039100000000000186aafffffffffffd429b000000000001406a00000000000347c9ffffffffffff1cf4);
        check_mat333_23mult(576'h000001d3ffffffea000000d0fffffe250000012f00000190000000c70000013c0000006c00000094000000d8ffffff81fffffe39ffffff93fffffe490000018e000000a2fffffe86, 576'h00000000000278760000000000021706fffffffffffe0aedffffffffffff40bbfffffffffffeeb55fffffffffffc956cfffffffffffee95000000000000065b4fffffffffffcdfeb);
        check_mat333_23mult(576'h000000370000002100000066000000ba00000044ffffffd8fffffe17ffffff3dfffffe89ffffff4cfffffe87ffffffe5000001af00000030fffffe4300000154fffffe77fffffefa, 576'h000000000000985bffffffffffff189bffffffffffff5872ffffffffffffba94ffffffffffff383effffffffffff9f1efffffffffffe1d7b000000000004eb400000000000030654);
        check_mat333_23mult(576'hfffffef80000010b0000008cfffffe9effffff6b00000182fffffec2ffffff9500000069ffffff810000019a00000106ffffffcb000000f6000001d4fffffed3000000a0ffffffed, 576'hffffffffffffa715ffffffffffffb142000000000000cf88ffffffffffff089dfffffffffffe2b1efffffffffffd68aa0000000000003874fffffffffffddd82fffffffffffdef25);
        check_mat333_23mult(576'h00000026000001cf0000015800000143fffffe9b000001b5ffffffebffffffa1000000d3fffffe2d0000009e00000017fffffe94fffffe6d000000cc0000017700000066ffffffa8, 576'hffffffffffff2042fffffffffffdc7a7000000000000fe1e0000000000022e86000000000003a777fffffffffffe6a51000000000001e278000000000000dca9ffffffffffff69e1);
        check_mat333_23mult(576'h0000008ffffffe7bfffffebffffffe6cfffffece00000029000001e3ffffff6dffffffa7fffffe4affffffdefffffe36fffffe20fffffeb6fffffe8ffffffee600000038ffffffaa, 576'h00000000000346500000000000019c3c0000000000019cb5000000000004c3ce000000000001c9140000000000047e14fffffffffffe3b4800000000000069e0fffffffffffd91ab);
        check_mat333_23mult(576'h00000118000000ce0000005dffffff9e00000073000001a6ffffff62fffffeddffffff16fffffeeefffffe8d00000002ffffff3a00000127ffffffa000000187ffffff520000017c, 576'hfffffffffffec307ffffffffffff18640000000000003efc000000000002947cfffffffffffff3b7000000000002468400000000000024c800000000000034b1ffffffffffff108c);
        check_mat333_23mult(576'hffffff54fffffe2efffffe4ffffffeda00000185000001d100000108ffffff7efffffe86fffffe41000000f8000000dc00000142fffffe42ffffffcafffffed20000018e00000192, 576'h000000000000e0feffffffffffffe40efffffffffffd268a000000000001c616ffffffffffff10680000000000018b7cffffffffffff4d70ffffffffffff9690fffffffffffeacb8);
        check_mat333_23mult(576'h000000ecfffffffc000001e9fffffe54000000f2000000ea000001b80000018c0000011afffffff1fffffe56000001e2000000a0fffffe8afffffeb900000118000001ad0000017c, 576'h0000000000020684000000000001b0950000000000049750000000000001b044000000000002eecefffffffffffd00620000000000021228fffffffffffcb9da000000000002e534);
        check_mat333_23mult(576'hffffff20fffffef3fffffefd00000091ffffff82fffffe56ffffffb7ffffff6600000043ffffff83fffffe300000006c0000018100000045000000abffffffac0000003afffffe1c, 576'hffffffffffff2dcf00000000000112d1000000000000d77dffffffffffff877dfffffffffffe76b60000000000030e6affffffffffff260f00000000000069fcfffffffffffefbaa);
        // Only a0 and b0 are INT32_MIN. The first output must be +2^62.
        check_cl30_21mult({32'h80000000, 224'd0, 32'h80000000, 224'd0}, {64'h4000000000000000, 448'd0});
        check_cl20_7mult({32'h80000000, 96'd0, 32'h80000000, 96'd0}, {64'h4000000000000000, 192'd0});
        check_dual_quat_24mult({32'h80000000, 224'd0, 32'h80000000, 224'd0}, {64'h4000000000000000, 448'd0});
        check_sym2_matmul_6mult({32'h80000000, 64'd0, 32'h80000000, 64'd0}, {64'h4000000000000000, 192'd0});
        check_winograd_f23_4mult({32'h80000000, 64'd0, 32'h80000000, 96'd0}, {64'h4000000000000000, 64'd0});
        check_winograd_f33_5mult({32'h80000000, 64'd0, 32'h80000000, 128'd0}, {64'h4000000000000000, 128'd0});
        // Every input is INT32_MIN. Expected values use each kernel's output width.
        check_cl20_7mult({8{INT32_MIN}}, {4{64'h8000000000000000}});
        check_sym2_matmul_6mult({6{INT32_MIN}}, {4{64'h8000000000000000}});
        check_so3_cross_5mult({6{INT32_MIN}}, {3{64'd0}});
        check_winograd_f23_4mult({7{INT32_MIN}}, {2{64'hc000000000000000}});
        check_winograd_f33_5mult({8{INT32_MIN}}, {3{64'hc000000000000000}});
        check_rect232_matmul_11mult({12{INT32_MIN}}, {4{64'hc000000000000000}});
        check_sym3_matmul_18mult({12{INT32_MIN}}, {9{64'hc000000000000000}});
        check_cl30_21mult({16{INT32_MIN}}, {8{64'd0}});
        check_dual_quat_24mult({16{INT32_MIN}}, {{4{64'h8000000000000000}}, {4{64'd0}}});
        if (all_min_cmat2_21mult !== {4{69'd0, 69'h10000000000000000}}) begin
            $display("RTL_MISMATCH kernel=cmat2_21mult all-MIN got=%h", all_min_cmat2_21mult);
            $finish(1);
        end
        total_scalar_checks = total_scalar_checks + 8;
        if (all_min_quat_8mult !== {69'h1f8000000000000000, {3{69'h8000000000000000}}}) begin
            $display("RTL_MISMATCH kernel=quat_8mult all-MIN got=%h", all_min_quat_8mult);
            $finish(1);
        end
        total_scalar_checks = total_scalar_checks + 4;
        check_sym4_matmul_44mult({20{INT32_MIN}}, {16{64'd0}});
        check_mat333_23mult({18{INT32_MIN}}, {9{64'hc000000000000000}});
        $display("RTL_VERIFY_OK modules=13 total_scalar_checks=%0d", total_scalar_checks);
        $finish;
    end
endmodule
