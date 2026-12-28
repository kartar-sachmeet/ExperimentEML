// 64 KiB Log8 cluster. weights is the write payload only.
// Hold depth_minus_one (0..511) stable from fill through drain.
module r2_tile_sram_top(
    input clk,rst,load_valid,x_valid,reuse,scale_valid,
    input [13:0] depth_minus_one, output load_ready,x_ready,
    output [1:0] we,re, output [13:0] wa,ra,
    input [511:0] weights,input [31:0] x,
    input [31:0] scale,input [63:0] base,
    output [1:0] ctx, output [4:0] pair, output out_valid,
    output done,output [1:0] overflow,output [63:0] y);
    r2_cluster_v2 #(.FORMAT(0),.SRAM(1)) cluster(.*);
endmodule
