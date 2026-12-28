// Exhaustive dump of one unit: iverilog -DDUT=exp8 -DN=8 -DM=9
module tb;
  reg [`N-1:0] x;
  wire [`M-1:0] y;
  integer i;
  `DUT u(.x(x), .y(y));
  initial for (i = 0; i < (1 << `N); i = i + 1) begin x = i; #1 $display("%0d", y); end
endmodule
