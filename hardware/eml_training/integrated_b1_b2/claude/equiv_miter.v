// Miter for the CA-4 fix: GPT's b1_add against b1i_add_round(b1i_add_align(.)) on all operand pairs.
module b1i_add_miter(input wire [31:0] a, input wire [31:0] b, output wire same);
    wire [31:0] y0, y1;
    b1_add gold(a, b, y0);
    b1i_add_comb gate(a, b, y1);
    assign same = (y0 == y1);
endmodule
