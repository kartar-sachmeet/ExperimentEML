// Extended Q8.20: sign, excess-127 binary exponent, twenty fractional
// significand bits. Exponent zero encodes zero. No denormals or NaNs.
module core(input clk,input reset,input start,input [14:0] length,
  input iw,input [14:0] ia,input [26:0] ins,
  input load,input [11:0] hostaddr,input [28:0] hostdata,
  output [28:0] hostout,output busy,output commit,output trap,
  output [11:0] completed_addr,output [28:0] completed_data);
reg [26:0] prog [0:18345];
reg [28:0] leftbank [0:2687],rightbank [0:2687];
reg [14:0] pc,run_length;
reg [2:0] phase,ctx;
reg running;
reg [26:0] op;
reg enabled;
reg [6:0] valid;
reg [11:0] dst0,dst1,dst2,dst3,dst4,dst5,dst6;
assign busy = running | enabled | (|valid);
always @(posedge clk) begin
 if(iw) prog[ia]<=ins;
 op<=prog[pc]; ctx<=phase;
 enabled<=running;
 if(reset) begin pc<=0; phase<=0; running<=0; enabled<=0; end
 else if(start && !busy && length!=0) begin pc<=0;phase<=0;running<=1;run_length<=length;end
 else if(running) begin
   phase<=phase+1'b1;
   if(phase==7) begin
     if(pc+1'b1==run_length) running<=0;
     else pc<=pc+1'b1;
   end
 end
end
reg [28:0] a,b;
wire [11:0] ra=enabled ? {op[17:9],ctx} : hostaddr;
wire [11:0] wa=load ? hostaddr : dst6;
wire [28:0] wd=load ? hostdata : completed_data;
always @(posedge clk) begin
 a<=leftbank[ra]; b<=rightbank[{op[8:0],ctx}];
 if(load || commit) begin leftbank[wa]<=wd; rightbank[wa]<=wd; end
 dst0<={op[26:18],ctx}; dst1<=dst0; dst2<=dst1; dst3<=dst2; dst4<=dst3; dst5<=dst4; dst6<=dst5;
 if(reset) valid<=0; else valid<={valid[5:0],enabled};
end
assign hostout=a;
assign commit=valid[6];
assign completed_addr=dst6;

// Convert left operand to saturated signed Q8.20 for exponential range reduction.
wire [7:0] ae=a[27:20],be=b[27:20];
wire [27:0] am={7'd0,1'b1,a[19:0]};
wire [27:0] mag=ae>133 ? 28'd100663296 :
  ae>=127 ? am << (ae-8'd127) : ae<107 ? 28'd0 : am >> (8'd127-ae);
wire [27:0] fixed_l=a[28] ? -mag : mag;
reg signed [29:0] itab[0:255];
reg [20:0] htab[0:1023];
reg [10:0] ltab[0:1023];
reg signed [34:0] etab[0:255];
reg [26:0] mtab[0:1023];
reg [17:0] ctab[0:16383];
reg [24:0] xtab[0:1023];
reg [14:0] ytab[0:16383];
initial begin
 $readmemh("hardware/eml_fpga/arch_gpt_hybrid/intconv.hex",itab);
 $readmemh("hardware/eml_fpga/arch_gpt_hybrid/hiconv.hex",htab);
 $readmemh("hardware/eml_fpga/arch_gpt_hybrid/loconv.hex",ltab);
 $readmemh("hardware/eml_fpga/arch_gpt_hybrid/logexp.hex",etab);
 $readmemh("hardware/eml_fpga/arch_gpt_hybrid/logbase.hex",mtab);
 $readmemh("hardware/eml_fpga/arch_gpt_hybrid/logcorr.hex",ctab);
 $readmemh("hardware/eml_fpga/arch_gpt_hybrid/expbase.hex",xtab);
 $readmemh("hardware/eml_fpga/arch_gpt_hybrid/expcorr.hex",ytab);
end
reg signed [29:0] ii;
reg [20:0] hh;
reg [10:0] ll;
reg signed [34:0] le;
reg [26:0] lm;
reg [17:0] lc;
reg [5:0] bad;
always @(posedge clk) begin
 ii<=itab[fixed_l[27:20]]; hh<=htab[fixed_l[19:10]]; ll<=ltab[fixed_l[9:0]];
 le<=etab[be]; lm<=mtab[b[19:10]]; lc<=ctab[{b[19:14],b[9:2]}];
 bad[0]<=b[28] || be==0; bad[1]<=bad[0];
end
reg signed [29:0] z;
reg signed [34:0] ln;
always @(posedge clk) begin
 z<=ii+$signed({1'b0,hh})+$signed({1'b0,ll});
 ln<=le+$signed({1'b0,lm})+$signed({1'b0,lc});
end
function [5:0] msb35;
 input [34:0] value;
 reg [63:0] u;
 begin
 u={29'd0,value};
 msb35[5]=|u[63:32]; if(msb35[5]) u=u>>32;
 msb35[4]=|u[31:16]; if(msb35[4]) u=u>>16;
 msb35[3]=|u[15:8]; if(msb35[3]) u=u>>8;
 msb35[2]=|u[7:4]; if(msb35[2]) u=u>>4;
 msb35[1]=|u[3:2]; if(msb35[1]) u=u>>2;
 msb35[0]=u[1];
 end
endfunction
wire [34:0] labs=ln[34] ? -ln : ln;
wire [5:0] lpos=msb35(labs);
wire [34:0] lnorm=labs << (6'd34-lpos);
reg [24:0] xb;
reg [14:0] xc;
reg [7:0] xe,re;
reg [23:0] rm;
reg add;
wire signed [9:0] ze=z[29:20];
always @(posedge clk) begin
 xb<=xtab[z[19:10]]; xc<=ytab[{z[19:14],z[9:2]}];
 xe<=ze < -126 ? 0 : ze>126 ? 253 : ze+127;
 re<=labs==0 ? 0 : 8'd100+lpos; rm<=labs==0 ? 0 : lnorm[34:11];
 add<=ln[34]; bad[2]<=bad[1] || ze>126 || ze < -126;
end
reg [24:0] xm;
reg [23:0] rm_align;
reg [7:0] xe_align,re_align;
reg add_align;
always @(posedge clk) begin
 xm<=xe==0 ? 0 : xb+xc;
 rm_align<=rm; xe_align<=xe; re_align<=re; add_align<=add; bad[3]<=bad[2];
end
wire right_big=re_align>xe_align || (re_align==xe_align && rm_align>xm);
wire [7:0] distance=right_big ? re_align-xe_align : xe_align-re_align;
wire [24:0] major=right_big ? {1'b0,rm_align} : xm;
wire [24:0] minor=right_big ? xm : {1'b0,rm_align};
reg [25:0] big,small_m;
reg plus,neg;
reg [7:0] base;
always @(posedge clk) begin
 big<=major; small_m<=distance>24 ? 0 : minor>>distance;
 plus<=add_align; neg<=right_big && !add_align; base<=right_big ? re_align : xe_align; bad[4]<=bad[3];
end
reg [25:0] result;
reg result_neg;
reg [7:0] result_base;
always @(posedge clk) begin
 result<=plus ? big+small_m : big-small_m;
 result_neg<=neg; result_base<=base; bad[5]<=bad[4];
end
wire [5:0] pos=msb35({9'b0,result});
wire [25:0] norm=result << (6'd25-pos);
wire [21:0] rounded={1'b0,norm[25:5]}+ (norm[4] && ((|norm[3:0]) || norm[5]));
wire signed [9:0] exponent=$signed({2'b00,result_base})+$signed({4'b0000,pos})-10'sd23+$signed({9'd0,rounded[21]});
assign completed_data=result==0 || exponent<=0 ? 29'd0 :
 exponent>253 ? {result_neg,8'd253,20'hfffff} : {result_neg,exponent[7:0],rounded[19:0]};
assign trap=commit && (bad[5] || (result!=0 && (exponent<=0 || exponent>253)));
endmodule

// ULX3S synchronous command bridge. Shift 50 bits MSB first, then pulse latch.
// Frame [49:47] opcode; 1 program ([41:27] address, [26:0] instruction),
// 2 slot write ([40:29] address, [28:0] word), 3 set read address [11:0],
// 4 start ([14:0] length), 5 capture selected slot and sticky status.
// Pulse shift/latch high and low for at least four 25-MHz board clocks each.
module board(input clk,input rst_n,input shift,input latch,input din,output dout,output active);
reg [2:0] ss,ll;
reg [1:0] dd,rr;
reg [49:0] frame;
reg [11:0] read_addr;
reg sticky;
wire reset=!rr[1];
wire command=ll[1] && !ll[2];
wire send=ss[1] && !ss[2];
wire [2:0] code=frame[49:47];
wire idle_cmd=command && !active;
wire [28:0] rd;
wire alarm;
always @(posedge clk) begin
 ss<={ss[1:0],shift}; ll<={ll[1:0],latch}; dd<={dd[0],din}; rr<={rr[0],rst_n};
 if(reset) begin frame<=0; read_addr<=0; sticky<=0; end
 else begin
 if(idle_cmd && code==4) sticky<=0;
 if(alarm) sticky<=1;
 if(send) frame<={frame[48:0],dd[1]};
 if(idle_cmd && code==3) read_addr<=frame[11:0];
 if(command && code==5) frame<={sticky,active,19'd0,rd};
 end
end
assign dout=frame[49];
core engine(.clk(clk),.reset(reset),.start(idle_cmd && code==4),.length(frame[14:0]),
 .iw(idle_cmd && code==1),.ia(frame[41:27]),.ins(frame[26:0]),.load(idle_cmd && code==2),
 .hostaddr(idle_cmd && code==2 ? frame[40:29] : read_addr),.hostdata(frame[28:0]),.hostout(rd),
 .busy(active),.commit(),.trap(alarm),.completed_addr(),.completed_data());
endmodule
