// Q16.16, integer round-down shifts and divisions, saturated signed storage.
// One bit per clock for square, bias divisions, integer root and final step.
module shift_adam_lane(input clk,rst,start,input signed [31:0] w,m,v,g,
 input [30:0] bc1,bc2,output reg done,output reg [31:0] wn,mn,vn);
localparam IDLE=0,SQUARE=1,VSTORE=2,MSTART=3,MDIV=4,VSTART=5,VDIV=6,
           ROOT=7,DSTART=8,DDIV=9,FINISH=10;
reg [3:0] state;
reg [5:0] count;
reg [63:0] product,term,dividend,quotient,remainder;
reg [63:0] denominator,mhat;
reg [31:0] digits,root;
wire [31:0] abs_g=g[31]?(~g+1'b1):g;
wire [31:0] abs_m=mn[31]?(~mn+1'b1):mn;
wire [63:0] vwide={32'd0,v[31]?32'd0:v} - ({32'd0,v[31]?32'd0:v}>>6) + (product>>22);
wire [63:0] trial={remainder[62:0],dividend[63]};
wire fits=trial>=denominator;
wire [63:0] nextq={quotient[62:0],fits};
wire [63:0] root_trial={remainder[61:0],dividend[63:62]};
wire [63:0] odd={30'd0,root,2'b01};
wire root_bit=root_trial>=odd;
wire signed [63:0] step=$signed(quotient);
wire signed [63:0] wide_w={{32{w[31]}},w};
wire signed [63:0] updated=wide_w-(wide_w>>>10)+(mn[31]?step:-step);
always @(posedge clk) begin
 done<=0;
 if(rst) state<=IDLE;
 else case(state)
 IDLE:if(start) begin
  mn<=m-(m>>>3)+(g>>>3);
  term<={32'd0,abs_g};digits<=abs_g;product<=0;count<=31;state<=SQUARE;
 end
 SQUARE:begin
  if(digits[0]) product<=product+term;
  digits<=digits>>1;term<=term<<1;count<=count-1'b1;
  if(count==0) state<=VSTORE;
 end
 VSTORE:begin vn<=vwide>64'h7fffffff ? 32'h7fffffff:vwide[31:0];state<=MSTART;end
 MSTART,VSTART,DSTART:begin
  dividend<=state==MSTART?{2'b0,abs_m,30'd0}:state==VSTART?{2'b0,vn,30'd0}:(mhat<<12);
  denominator<=state==MSTART?bc1:state==VSTART?bc2:({32'd0,root}+1'b1);
  count<=63;quotient<=0;remainder<=0;state<=state+1'b1;
 end
 MDIV,VDIV,DDIV:begin
  dividend<=dividend<<1;remainder<=fits?trial-denominator:trial;quotient<=nextq;
  count<=count-1'b1;
  if(count==0) begin
   state<=state+1'b1;
   if(state==MDIV) mhat<=nextq;
   if(state==VDIV) begin dividend<=nextq<<16;root<=0;remainder<=0;count<=31;end
  end
 end
 ROOT:begin
  root<={root[30:0],root_bit};dividend<=dividend<<2;
  remainder<=root_bit?root_trial-odd:root_trial;count<=count-1'b1;
  if(count==0) state<=DSTART;
 end
 FINISH:begin
  wn<=updated>64'sh7fffffff ? 32'h7fffffff:updated < -64'sh80000000 ? 32'h80000000:updated[31:0];
  done<=1;state<=IDLE;
 end
 endcase
end
endmodule
