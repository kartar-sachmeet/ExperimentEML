/* Auto-generated exact Verilog-2001 RTL: quat_8mult (multipliers=8, div=2) */
module quat_8mult #(parameter W = 16) (
    input signed [W-1:0] a0,
    input signed [W-1:0] a1,
    input signed [W-1:0] a2,
    input signed [W-1:0] a3,
    input signed [W-1:0] b0,
    input signed [W-1:0] b1,
    input signed [W-1:0] b2,
    input signed [W-1:0] b3,
    output signed [2*W+4:0] out0,
    output signed [2*W+4:0] out1,
    output signed [2*W+4:0] out2,
    output signed [2*W+4:0] out3
);
    wire signed [2*W+4:0] m0 = (-a0 + a1) * (-b1 + b2);
    wire signed [2*W+4:0] m1 = (a0 + a1) * (b0 - b3);
    wire signed [2*W+4:0] m2 = (-a2 + a3) * (b1 + b2);
    wire signed [2*W+4:0] m3 = (-a1 + a2) * (b0 + b1);
    wire signed [2*W+4:0] m4 = (a2 + a3) * (b0 + b3);
    wire signed [2*W+4:0] m5 = (-a1 - a2) * (b2 - b3);
    wire signed [2*W+4:0] m6 = (a0 - a3) * (-b2 - b3);
    wire signed [2*W+4:0] m7 = (a0 + a3) * (-b0 + b1);
    assign out0 = (m0 + m1 + m2 + m3 - m4 + m5 - m6 - m7) >>> 1;
    assign out1 = (m0 + m1 - m2 - m3 + m4 + m5 - m6 + m7) >>> 1;
    assign out2 = (-m0 + m1 + m2 + m3 + m4 - m5 - m6 + m7) >>> 1;
    assign out3 = (m0 - m1 + m2 - m3 + m4 - m5 - m6 - m7) >>> 1;
endmodule
