module champion_v2_math(input clk,input [31:0] a,b,output [31:0] result,
 output reg domain,output overflow,underflow,
 output [9:0] log_addr,exp_addr,input [52:0] log_word,exp_word);
// After the slot output register: convert binary32 to signed Q8.24.
wire [7:0] ae=a[30:23];
wire [31:0] mant={8'd0,1'b1,a[22:0]};
wire [31:0] mag=ae>133 ? 32'h60000000 : ae>=126 ? mant<<(ae-8'd126) :
 ae<104 ? 0 : mant>>(8'd126-ae);
reg [31:0] magnitude,bdel;
reg minus;
always @(posedge clk) begin magnitude<=mag; minus<=a[31]; bdel<=b; end
reg [31:0] fixeda;
reg [35:0] convert0[0:255],convert1[0:255],convert2[0:255],convert3[0:255];
reg signed [38:0] exponent[0:255];

reg signed [8:0] logbias[0:511],expbias[0:511];
reg signed [8:0] lb0,lb1,xb0,xb1;
initial begin
 $readmemh("hardware/eml_fpga/ensemble_champion/refined/logbias.hex",logbias);
 $readmemh("hardware/eml_fpga/ensemble_champion/refined/expbias.hex",expbias);
 $readmemh("hardware/eml_fpga/ensemble_champion/convert0.hex",convert0);
 $readmemh("hardware/eml_fpga/ensemble_champion/convert1.hex",convert1);
 $readmemh("hardware/eml_fpga/ensemble_champion/convert2.hex",convert2);
 $readmemh("hardware/eml_fpga/ensemble_champion/convert3.hex",convert3);
 $readmemh("hardware/eml_fpga/ensemble_champion/exponent.hex",exponent);
end
// Each ROM output feeds a dedicated register before arithmetic.
reg [52:0] lg1,ex1;
reg signed [38:0] eb0,eb1;
reg [12:0] lr0,lr1;
reg [35:0] c0,c1,c2,c3,d0,d1,d2,d3;
reg [10:0] flags;
always @(posedge clk) begin
 fixeda<=minus ? -magnitude : magnitude;
 eb0<=exponent[bdel[31] || bdel[30:23]==0 ? 8'd105 : bdel[30:23]];
 lr0<=bdel[31] || bdel[30:23]==0 ? 0 : bdel[12:0];
 lb0<=logbias[{bdel[22:19],bdel[12:8]}]; lb1<=lb0;
 lg1<=log_word; eb1<=eb0; lr1<=lr0;
 c0<=convert0[fixeda[7:0]]; c1<=convert1[fixeda[15:8]];
 c2<=convert2[fixeda[23:16]]; c3<=convert3[fixeda[31:24]];
 d0<=c0; d1<=c1; d2<=c2; d3<=c3;
 flags<={flags[9:0],bdel[31] || bdel[30:23]==0};
end
assign log_addr=bdel[31] || bdel[30:23]==0 ? 10'd0 : bdel[22:13];
wire [31:0] log_value,exp_value;
champion_v2_interp log_i(clk,lg1,lr1,lb1,log_value);
reg [31:0] logmant;
reg signed [38:0] lexp_delay,lexp,ln0;
reg signed [35:0] z_delay,z;
always @(posedge clk) begin
 lexp_delay<=eb1; lexp<=lexp_delay; logmant<=log_value;
 ln0<=lexp+$signed({1'b0,logmant});
 z_delay<=(d0+d1)+(d2+d3); z<=z_delay;
end
assign exp_addr=z[25:16];
function [5:0] leading;
 input [38:0] v;
 reg [63:0] u;
 begin
 u={25'b0,v};
 leading[5]=|u[63:32]; if(leading[5]) u=u>>32;
 leading[4]=|u[31:16]; if(leading[4]) u=u>>16;
 leading[3]=|u[15:8]; if(leading[3]) u=u>>8;
 leading[2]=|u[7:4]; if(leading[2]) u=u>>4;
 leading[1]=|u[3:2]; if(leading[1]) u=u>>2;
 leading[0]=u[1];
 end
endfunction
reg [12:0] er0,er1;
reg signed [9:0] ze0,ze1;
reg [38:0] absln;
reg sign0,sign1;
wire [5:0] lp=leading(absln);
reg [38:0] ln_stage;
reg [5:0] pos_stage;
wire [38:0] normalized=ln_stage<<(6'd38-pos_stage);
reg [31:0] lm0,lm1;
reg [7:0] le0,le1;
reg adds,adds0;
reg [7:0] le_delay;
reg signed [9:0] ze_delay;
champion_v2_interp exp_i(clk,ex1,er1,xb1,exp_value);
always @(posedge clk) begin
 xb0<=expbias[{z[25:22],z[15:11]}]; xb1<=xb0;
 er0<=z[15:3]; ze0<=z[35:26];
 absln<=ln0[38] ? -ln0 : ln0; sign0<=ln0[38];
 ex1<=exp_word; er1<=er0; ze1<=ze0;
 ln_stage<=absln; pos_stage<=lp; le0<=absln==0 ? 0 : 8'd96+lp; sign1<=sign0;
end
reg [31:0] xm;
reg [7:0] xe;
reg [2:0] ov,un;
always @(posedge clk) begin
 ze_delay<=ze1;
 lm0<=normalized[38:7]; le_delay<=le0; adds0<=sign1;
 xm<=ze_delay < -126 ? 0 : 32'h80000000+exp_value;
 xe<=ze_delay < -126 ? 0 : ze_delay>127 ? 254 : ze_delay+127;
 lm1<=lm0; le1<=le_delay; adds<=adds0;
 ov<={ov[1:0],ze_delay>127}; un<={un[1:0],ze_delay < -126};
end
wire rb=le1>xe || (le1==xe && lm1>xm);
wire [7:0] diff=rb ? le1-xe : xe-le1;
wire [31:0] smaller=rb ? xm : lm1;
reg [31:0] major,minor;
reg plus,neg,neg2;
reg [7:0] base,base2;
reg [32:0] total;
always @(posedge clk) begin
 major<=rb ? lm1 : xm; minor<=diff>31 ? 0 : smaller>>diff[4:0];
 base<=rb ? le1 : xe; neg<=rb && !adds; plus<=adds;
 total<=plus ? {1'b0,major}+minor : {1'b0,major}-minor;
 base2<=base; neg2<=neg;
end
wire [5:0] pos=leading({6'd0,total});
wire [32:0] norm=total<<(6'd32-pos);
// Retiming boundary between leading-bit normalization and final rounding.
reg [32:0] aligned;
reg signed [9:0] bias0;
reg zero,negative,expov,expun;
always @(posedge clk) begin
 aligned<=norm;
 bias0<=$signed({2'b0,base2})+$signed({4'b0,pos})-10'sd31;
 zero<=total==0; negative<=neg2;
 domain<=flags[10]; expov<=ov[2]; expun<=un[2];
end
wire round_up=aligned[8] && ((|aligned[7:0]) || aligned[9]);
wire [23:0] frac=aligned[32:9]+round_up;
wire carry=(&aligned[32:9]) && round_up;
wire signed [9:0] bias=bias0+$signed({9'b0,carry});
// exp(a) >= 2^128 (expov) returns +FLT_MAX. xm keeps only the fraction of
// exp(a), so without the override the output would fall back into
// [1.70e38, 3.40e38] and be non-monotone in a. negative is 0 here: le1 <= 134
// cannot exceed xe = 254.
assign result=zero || bias<=0 ? 0 : (bias>254 || expov) ? {negative,8'hfe,23'h7fffff} : {negative,bias[7:0],frac[22:0]};
assign overflow=expov || bias>254;
assign underflow=expun || (!zero && bias<=0);
endmodule

// Four independent short shift-add groups. Keep all 35 accumulator bits across
// the boundary, including the signed curvature bias and the rounding offset.
module champion_v2_interp(input clk,input [52:0] word_in,input [12:0] remn,
 input signed [8:0] correction,output [31:0] value);
function [25:0] group4;
 input [21:0] slope;
 input [3:0] digit;
 reg [25:0] x;
 begin
 x={4'b0,slope};
 group4=((digit[0]?x:0)+(digit[1]?(x<<1):0))
       +((digit[2]?(x<<2):0)+(digit[3]?(x<<3):0));
 end
endfunction
reg [25:0] g0,g1,g2;
reg [34:0] high;
reg [30:0] anchor;
always @(posedge clk) begin
 g0<=group4(word_in[21:0],remn[3:0]);
 g1<=group4(word_in[21:0],remn[7:4]);
 g2<=group4(word_in[21:0],remn[11:8]);
 high<=(remn[12]?{1'b0,word_in[21:0],12'd0}:35'd0)
      +(remn==0 ? 35'd4096 : {{13{correction[8]}},correction,13'd4096});
 anchor<=word_in[52:22];
end
wire [34:0] acc=(high+{g2,8'd0})+({g1,4'd0}+{9'd0,g0});
assign value={1'b0,anchor}+acc[34:13];
endmodule
