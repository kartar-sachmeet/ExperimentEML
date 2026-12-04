/* Auto-generated exact Verilog-2001 RTL: cmat2_21mult (multipliers=21, div=1) */
module cmat2_21mult #(parameter W = 16) (
    input signed [W-1:0] a0,
    input signed [W-1:0] a1,
    input signed [W-1:0] a2,
    input signed [W-1:0] a3,
    input signed [W-1:0] a4,
    input signed [W-1:0] a5,
    input signed [W-1:0] a6,
    input signed [W-1:0] a7,
    input signed [W-1:0] b0,
    input signed [W-1:0] b1,
    input signed [W-1:0] b2,
    input signed [W-1:0] b3,
    input signed [W-1:0] b4,
    input signed [W-1:0] b5,
    input signed [W-1:0] b6,
    input signed [W-1:0] b7,
    output signed [2*W+4:0] out0,
    output signed [2*W+4:0] out1,
    output signed [2*W+4:0] out2,
    output signed [2*W+4:0] out3,
    output signed [2*W+4:0] out4,
    output signed [2*W+4:0] out5,
    output signed [2*W+4:0] out6,
    output signed [2*W+4:0] out7
);
    wire signed [2*W+4:0] m0 = (a0 + a6) * (b0 + b6);
    wire signed [2*W+4:0] m1 = (a1 + a7) * (b1 + b7);
    wire signed [2*W+4:0] m2 = (a0 + a1 + a6 + a7) * (b0 + b1 + b6 + b7);
    wire signed [2*W+4:0] m3 = (a4 + a6) * (b0);
    wire signed [2*W+4:0] m4 = (a5 + a7) * (b1);
    wire signed [2*W+4:0] m5 = (a4 + a5 + a6 + a7) * (b0 + b1);
    wire signed [2*W+4:0] m6 = (a0) * (b2 - b6);
    wire signed [2*W+4:0] m7 = (a1) * (b3 - b7);
    wire signed [2*W+4:0] m8 = (a0 + a1) * (b2 + b3 - b6 - b7);
    wire signed [2*W+4:0] m9 = (a6) * (-b0 + b4);
    wire signed [2*W+4:0] m10 = (a7) * (-b1 + b5);
    wire signed [2*W+4:0] m11 = (a6 + a7) * (-b0 - b1 + b4 + b5);
    wire signed [2*W+4:0] m12 = (a0 + a2) * (b6);
    wire signed [2*W+4:0] m13 = (a1 + a3) * (b7);
    wire signed [2*W+4:0] m14 = (a0 + a1 + a2 + a3) * (b6 + b7);
    wire signed [2*W+4:0] m15 = (-a0 + a4) * (b0 + b2);
    wire signed [2*W+4:0] m16 = (-a1 + a5) * (b1 + b3);
    wire signed [2*W+4:0] m17 = (-a0 - a1 + a4 + a5) * (b0 + b1 + b2 + b3);
    wire signed [2*W+4:0] m18 = (a2 - a6) * (b4 + b6);
    wire signed [2*W+4:0] m19 = (a3 - a7) * (b5 + b7);
    wire signed [2*W+4:0] m20 = (a2 + a3 - a6 - a7) * (b4 + b5 + b6 + b7);
    assign out0 = m0 - m1 + m9 - m10 - m12 + m13 + m18 - m19;
    assign out1 = -m0 - m1 + m2 - m9 - m10 + m11 + m12 + m13 - m14 - m18 - m19 + m20;
    assign out2 = m6 - m7 + m12 - m13;
    assign out3 = -m6 - m7 + m8 - m12 - m13 + m14;
    assign out4 = m3 - m4 + m9 - m10;
    assign out5 = -m3 - m4 + m5 - m9 - m10 + m11;
    assign out6 = m0 - m1 - m3 + m4 + m6 - m7 + m15 - m16;
    assign out7 = -m0 - m1 + m2 + m3 + m4 - m5 - m6 - m7 + m8 - m15 - m16 + m17;
endmodule
