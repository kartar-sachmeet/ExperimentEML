module compare_lanes(input clk, input [34:0] a,b, output [34:0] stock,poly, output [7:0] ls,lp);
eml_real_lane base(clk,a,b,stock,ls);
poly_lane test(clk,a,b,poly,lp);
endmodule
