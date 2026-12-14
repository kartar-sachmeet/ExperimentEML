// Pair adjacent arrivals at each stage. Enable follows the registered result.
module b1_pair(input clk,reset,valid,input [31:0] x,output reg ready,output reg [31:0] y);
reg pending;
reg [31:0] first;
wire [31:0] sum;
b1_add add(first,x,sum);
always @(posedge clk) begin
 ready<=0;
 if(reset) pending<=0;
 else if(valid) begin
  pending<=!pending;
  if(pending) begin y<=sum;ready<=1;end else first<=x;
 end
end
endmodule
module b1_reduce24(input clk,reset,valid,input [31:0] x,output reg ready,output reg [31:0] g);
wire [31:0] p,q,r;
wire vp,vq,vr;
b1_pair pair2(clk,reset,valid,x,vp,p);
b1_pair pair4(clk,reset,vp,p,vq,q);
b1_pair pair8(clk,reset,vq,q,vr,r);
reg [1:0] group_count;
reg [31:0] subtotal;
wire [31:0] sum;
b1_add finish(subtotal,r,sum);
always @(posedge clk) begin
 ready<=0;
 if(reset) group_count<=0;
 else if(vr) begin
  if(group_count==0) subtotal<=r;
  else if(group_count==1) subtotal<=sum;
  else begin g<=sum;ready<=1;end
  group_count<=group_count==2?0:group_count+1'b1;
 end
end
endmodule

module champion_adamw_unit(input clk,reset,start,input [31:0] w,m,v,g,
 input [9:0] step_index,input [4:0] lr_shift,wd_shift,output reg done,
 output reg [31:0] wn,mn,vn);
reg [4:0] state;
reg [31:0] tmp, square_g,denom,update;
reg signed [33:0] arg,logm;
reg [31:0] bias1[0:1023],bias2[0:1023];
initial begin
 $readmemh("hardware/eml_training/b1_gpt_barrel_backward/bias1.hex",bias1);
 $readmemh("hardware/eml_training/b1_gpt_barrel_backward/bias2.hex",bias2);
end
function [31:0] scale;
 input [31:0] x; input [4:0] n;
 reg [7:0] e;
 begin e=x[30:23]-n;scale=x[30:23]<=n?0:{x[31],e,x[22:0]};end
endfunction
wire [31:0] log_src=state==1?g:state==7?vn:state==10?mn:denom;
wire signed [33:0] lg;
b1_log logarithm(log_src,lg);
wire [31:0] ex;
b1_exp power(arg,state==12 && mn[31],state==2?g[30:23]==0:state==8?vn[30:23]==0:mn[30:23]==0,ex);
reg [31:0] aa,bb;
always @(state or m or g or v or square_g or tmp or w or wd_shift or update) begin
 case(state)
  3:begin aa=m;bb=scale(m,3)^32'h80000000;end
  4:begin aa=tmp;bb=scale(g,3);end
  5:begin aa=v;bb=scale(v,5)^32'h80000000;end
  6:begin aa=tmp;bb=scale(square_g,5);end
  9:begin aa=tmp;bb=32'h33800000;end
  13:begin aa=w;bb=scale(w,wd_shift)^32'h80000000;end
  default:begin aa=tmp;bb=update^32'h80000000;end
 endcase
end
wire [31:0] sum;
b1_add adder(aa,bb,sum);
always @(posedge clk) begin
 done<=0;
 if(reset) state<=0;
 else if(state==0) begin if(start) state<=1; end
 else begin
  state<=state+1'b1;
  case(state)
   1:arg<=lg<<<1;
   2:square_g<=ex;
   3,5,9,13:begin tmp<=sum;if(state==9) denom<=sum;end
   4:mn<=sum;
   6:vn<=sum;
   7:arg<=(lg+$signed(bias2[step_index]))>>>1;
   8:tmp<=ex;
   10:logm<=lg+$signed(bias1[step_index]);
   11:arg<=logm-lg-$signed({5'd0,lr_shift,24'd0});
   12:update<=ex;
   14:begin wn<=sum;done<=1;state<=0;end
  endcase
 end
end
endmodule
