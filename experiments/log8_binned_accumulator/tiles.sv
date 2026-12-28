`timescale 1ps/1ps
// Residue-binned Log8 accumulation study. B = log2(#bins): B=0 is the shipping R2 PE.
module icg(input clk,en,output gclk);
`ifdef MAP_ICG
    CLKGATE_X1 gate(.CK(clk),.E(en),.GCK(gclk));
`else
    reg held; always @* if(!clk) held=en; assign gclk=clk&held;
`endif
endmodule

module product #(parameter B=0)(input [7:0] x,w, output [2:0] bin, output signed [15:0] term);
    wire [7:0] k={1'b0,x[6:0]}+{1'b0,w[6:0]}-8'd2;
    wire [2:0] r = B==0 ? k[2:0] : B==1 ? {1'b0,k[1:0]} : 3'd0;   // residue left for the table
    assign bin   = B==0 ? 3'd0   : B==1 ? {2'b0,k[2]}   : k[2:0];
    logic [14:0] c;
    always_comb case(r)
        0:c=16384; 1:c=15024; 2:c=13777; 3:c=12634; 4:c=11585; 5:c=10624; 6:c=9742; 7:c=8933; endcase
    wire nz=(|x[6:0])&&(|w[6:0])&&(k[7:3]<5'd16);
    wire [14:0] mag=nz ? (c>>k[7:3]) : 15'd0;
    assign term=(x[7]^w[7]) ? -$signed({1'b0,mag}) : $signed({1'b0,mag});
endmodule

// Temporal PE: one product per clock. Bins form a small register file with one adder.
module pe #(parameter B=0,AW=32)(input clk,rst,clear,acc_en,input [7:0] x,w,output [31:0] y);
    wire [2:0] bin; wire signed [15:0] t;
    product #(B) p(x,w,bin,t);
    localparam N=1<<B;
    generate if(B==0) begin
        reg signed [AW-1:0] s;
        always @(posedge clk) if(rst) s<=0; else if(acc_en) s<=clear?AW'(t):s+t; else if(clear) s<=0;
        assign y=32'(s);
    end else begin
        reg signed [AW-1:0] s[0:N-1];
        wire signed [AW-1:0] rd=s[bin[B-1:0]];
        wire signed [AW-1:0] nx=clear?AW'(t):rd+t;
        wire upd=|t;                       // zero products touch nothing
        for(genvar i=0;i<N;i=i+1) begin: g
            wire hit=bin==i; wire gc;
            icg u(clk,rst||clear||(acc_en&&hit&&upd),gc);
            always @(posedge gc) if(rst) s[i]<=0; else if(acc_en&&hit) s[i]<=nx; else if(clear) s[i]<=0;
        end
        logic [31:0] f; always_comb begin f=0; for(int i=0;i<N;i++) f^=32'(s[i]); end
        assign y=f;
    end endgenerate
endmodule

module temporal #(parameter B=0,AW=32)(input clk,rst,clear,acc_en,input [31:0] x_vec,w_vec,output [127:0] y_fold);
    reg c,e; reg [31:0] x,w;
    always @(posedge clk) if(rst) begin c<=0;e<=0;x<=0;w<=0; end else begin c<=clear;e<=acc_en;x<=x_vec;w<=w_vec; end
    for(genvar j=0;j<4;j=j+1) begin: col
        wire [31:0] y[0:3];
        for(genvar r=0;r<4;r=r+1) begin: row pe #(B,AW) u(clk,rst,c,e,x[j*8+:8],w[r*8+:8],y[r]); end
        assign y_fold[j*32+:32]=y[0]^y[1]^y[2]^y[3];
    end
endmodule

// Spatial: 16 products per clock into one output.
module spatial #(parameter B=0,AW=32)(input clk,rst,clear,acc_en,input [127:0] x_vec,w_vec,output [127:0] y_fold);
    localparam N=1<<B;
    reg c,e; reg [127:0] x,w;
    always @(posedge clk) if(rst) begin c<=0;e<=0;x<=0;w<=0; end else begin c<=clear;e<=acc_en;x<=x_vec;w<=w_vec; end
    wire [2:0] bin[0:15]; wire signed [15:0] t[0:15];
    for(genvar i=0;i<16;i=i+1) begin: lane product #(B) p(x[i*8+:8],w[i*8+:8],bin[i],t[i]); end
    wire [31:0] y[0:N-1];
    for(genvar b=0;b<N;b=b+1) begin: g
        logic signed [19:0] tot;
        always_comb begin tot=0; for(int i=0;i<16;i++) if(B==0||bin[i]==b) tot+=t[i]; end
        reg signed [AW-1:0] s;
        always @(posedge clk) if(rst) s<=0; else if(e) s<=c?AW'(tot):s+tot; else if(c) s<=0;
        assign y[b]=32'(s);
    end
    logic [31:0] f; always_comb begin f=0; for(int i=0;i<N;i++) f^=y[i]; end
    assign y_fold={96'd0,f};
endmodule

module t_base(input clk,rst,clear,acc_en,input [31:0] x_vec,w_vec,output [127:0] y_fold); temporal #(0,32) u(.*); endmodule
module t_base29(input clk,rst,clear,acc_en,input [31:0] x_vec,w_vec,output [127:0] y_fold); temporal #(0,29) u(.*); endmodule
module t_bin2(input clk,rst,clear,acc_en,input [31:0] x_vec,w_vec,output [127:0] y_fold); temporal #(1,29) u(.*); endmodule
module t_bin8(input clk,rst,clear,acc_en,input [31:0] x_vec,w_vec,output [127:0] y_fold); temporal #(3,29) u(.*); endmodule
module s_base(input clk,rst,clear,acc_en,input [127:0] x_vec,w_vec,output [127:0] y_fold); spatial #(0,32) u(.*); endmodule
module s_bin8(input clk,rst,clear,acc_en,input [127:0] x_vec,w_vec,output [127:0] y_fold); spatial #(3,29) u(.*); endmodule
