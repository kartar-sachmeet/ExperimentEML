// Direct dot bypass for serial projection and attention drains. Hold
// out_ready low through the last selected DOT on each 64-row output.
// Alternatively stream whole beats to scratch and use external a.
module r2_cluster #(parameter FORMAT=0,GATED=1,localparam W=FORMAT==2?16:8)(
    input clk,rst,load_valid,x_valid,out_ready,reuse,
    input [13:0] depth_minus_one, output load_ready,x_ready,out_valid,
    output [1:0] we,re, output [13:0] wa,ra,
    input [64*W-1:0] weights,input [4*W-1:0] x,
    output [1:0] ctx,output [2047:0] results,
    input bypass,input [5:0] lane,input [3:0] op,
    input signed [31:0] a,b,c,output signed [31:0] y);
    r2_tile #(FORMAT,GATED) array(.*);
    wire signed [31:0] operand=bypass ? results[lane*32+:32] : a;
    r2_vector unit(.a(operand),.*);
endmodule

// Two consecutive rows per clock. The tile's 4x64 saved registers are
// independent of its accumulators. Scratch accepts every valid output.
// scale is aligned to take, base to take delayed four clocks.
module r2_cluster_v2 #(parameter FORMAT=0,localparam W=FORMAT==2?16:8)(
    input clk,rst,load_valid,x_valid,reuse,scale_valid,
    input [13:0] depth_minus_one, output load_ready,x_ready,
    output [1:0] we,re, output [13:0] wa,ra,
    input [64*W-1:0] weights,input [4*W-1:0] x,
    input [31:0] scale,input [63:0] base,
    output [1:0] ctx, output reg [4:0] pair, output out_valid,
    output done,output [1:0] overflow,output [63:0] y);
    wire [2047:0] results;
    wire take=out_valid && scale_valid;
    wire out_ready=take && &pair;
    r2_tile #(FORMAT,1) array(.*);
    always @(posedge clk)
        if(rst) pair<=0;
        else if(take) pair<=pair+1'b1;
    wire [63:0] selected=results[pair*64+:64];
    wire [1:0] ready;
    for(genvar j=0;j<2;j=j+1) begin: lane
        r2_scale unit(clk,rst,take,selected[j*32+:32],scale[j*16+:16],
                      base[j*32+:32],y[j*32+:32],overflow[j],ready[j]);
    end
    assign done=ready[0];
endmodule
