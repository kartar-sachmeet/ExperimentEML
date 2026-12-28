// Fixed-point reciprocal: r = floor(2^34 / s). Specified (and proved) for 2^16 <= s <= 2^19.
module recip20(input wire [19:0] x, output wire [18:0] y);
  wire [34:0] q = 35'h400000000 / {15'd0, x};
  assign y = q[18:0];
endmodule
