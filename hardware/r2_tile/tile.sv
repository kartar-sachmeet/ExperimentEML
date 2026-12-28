// Latch transparent during clock low. Enables must meet clock-gating checks.
module r2_icg #(parameter GATED=1)(input clk,en, output gclk);
    generate if (!GATED) assign gclk=clk;
    else begin
`ifdef MAP_ICG
        CLKGATE_X1 gate(.CK(clk),.E(en),.GCK(gclk));
`else
        reg held;
        always @* if (!clk) held <= en;
        assign gclk=clk & held;
`endif
    end endgenerate
endmodule

module r2_row #(parameter FORMAT=0, GATED=1, localparam W=FORMAT==2?16:8)(
    input clk,issue,first,capture, input [1:0] ctx,
    input [W-1:0] w, input [4*W-1:0] x, output [31:0] y);
    wire mac_clk, drain_clk;
    r2_icg #(GATED) mac(clk,issue,mac_clk);
    r2_icg #(GATED) drain(clk,capture,drain_clk);
    reg [31:0] saved [0:3];
    for(genvar b=0;b<4;b=b+1) begin: lane
        wire [W-1:0] a=issue ? x[b*W+:W] : 0;
        wire signed [31:0] sum;
        if(FORMAT==0) log8 pe(mac_clk,first,a,w,sum);
        else if(FORMAT==1) int8 pe(mac_clk,first,a,w,sum);
        else if(FORMAT==2) bf16 pe(mac_clk,first,a,w,sum);
        always @(posedge drain_clk) if(capture) saved[b]<=sum;
    end
    assign y=saved[ctx];
endmodule

// Two external SRAM banks, each up to 16384 words of 64 weights.
// Loader data goes directly to SRAM. Read data settles before issue edge.
// depth_minus_one stable across both banks. reuse repeats the current
// matrix for another quartet, sampled on its final activation.
module r2_tile #(parameter FORMAT=0,GATED=1,EARLY_RELOAD=1,
                 localparam W=FORMAT==2?16:8)(
    input clk,rst,load_valid,x_valid,out_ready,reuse,
    input [13:0] depth_minus_one,
    output load_ready,x_ready,out_valid,
    output [1:0] we,re, output reg [13:0] wa,ra,
    input [64*W-1:0] weights, input [4*W-1:0] x,
    output reg [1:0] ctx, output [2047:0] results);
    reg rd,wr,pending,occupied;
    reg [1:0] full;
    wire take=out_valid && out_ready;
    wire release_slot=take && ctx==3;
    wire capture=pending && (!occupied || release_slot);
    assign load_ready=!rst && !full[wr] && (EARLY_RELOAD || !(|full));
    assign x_ready=!rst && full[rd] && (!pending || capture);
    assign out_valid=!rst && occupied;
    wire write=load_ready && load_valid;
    wire issue=x_ready && x_valid;
    wire first=issue && ra==0;
    wire last=issue && ra==depth_minus_one;
    wire filled=write && wa==depth_minus_one;
    assign we=write ? (2'b01 << wr) : 0;
    assign re=issue ? (2'b01 << rd) : 0;

    wire wc,rc;
    r2_icg #(GATED) loader(clk,rst||write,wc);
    r2_icg #(GATED) reader(clk,rst||issue,rc);
    always @(posedge wc) if(rst || filled) wa<=0; else if(write) wa<=wa+1'b1;
    always @(posedge rc) if(rst || last) ra<=0; else if(issue) ra<=ra+1'b1;
    always @(posedge clk) begin
        if(rst) begin
            full<=0; rd<=0; wr<=0; pending<=0; occupied<=0; ctx<=0;
        end else begin
            if(filled) begin full[wr]<=1; wr<=~wr; end
            if(last && !reuse) begin full[rd]<=0; rd<=~rd; end
            if(last) pending<=1;
            else if(capture) pending<=0;
            if(capture) begin occupied<=1; ctx<=0; end
            else if(take) begin ctx<=ctx+1'b1; if(release_slot) occupied<=0; end
        end
    end
    for(genvar r=0;r<64;r=r+1) begin: row
        r2_row #(FORMAT,GATED) u(clk,issue,first,capture,ctx,
            weights[r*W+:W],x,results[r*32+:32]);
    end
endmodule
