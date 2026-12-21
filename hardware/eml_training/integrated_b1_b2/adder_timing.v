// Match the registered output of the original accumulate stage.
module trainer_add1(input clk, input [31:0] a, b, output reg [31:0] y);
    wire [31:0] sum;
    b1_add original(a, b, sum);
    always @(posedge clk) y <= sum;
endmodule

// Delay only the reference. Compare after both pipelines have filled.
module trainer_add_miter(input clk, input [31:0] a, b, output same);
    wire [31:0] original, candidate;
    reg [31:0] delayed;
    trainer_add1 reference(clk, a, b, original);
    always @(posedge clk) delayed <= original;
    b1i_add2 split(clk, a, b, candidate);
    assign same = delayed == candidate;
endmodule
