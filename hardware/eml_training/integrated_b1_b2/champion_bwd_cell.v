// Normal binary32 arithmetic, round to nearest/even, flush to zero, saturate on overflow.
// Shared log-domain functions use signed Q10.24. Table interpolation uses explicit partial sums.
module b1_add(input [31:0] a,b,output [31:0] y);
wire swap = a[30:0]<b[30:0];
wire [31:0] hi=swap?b:a, lo=swap?a:b;
wire [7:0] d=hi[30:23]-lo[30:23];
wire [26:0] big={|hi[30:23],hi[22:0],3'd0};
wire [26:0] small_m=lo[30:23]==0?0:{1'b1,lo[22:0],3'd0};
wire [26:0] shifted=small_m>>d;
wire [26:0] discarded_mask = ~(27'h7ffffff << d);
wire sticky = |(small_m & discarded_mask);
wire [26:0] aligned=shifted|sticky;
wire [27:0] sum=(hi[31]==lo[31])?{1'b0,big}+aligned:{1'b0,big}-aligned;
wire [31:0] u={4'b0,sum};
wire s16=|u[31:16]; wire [15:0] u16=s16?u[31:16]:u[15:0];
wire s8=|u16[15:8]; wire [7:0] u8=s8?u16[15:8]:u16[7:0];
wire s4=|u8[7:4]; wire [3:0] u4=s4?u8[7:4]:u8[3:0];
wire s2=|u4[3:2]; wire [1:0] u2=s2?u4[3:2]:u4[1:0];
wire [4:0] pos={s16,s8,s4,s2,u2[1]};
wire [31:0] norm=u<<(31-pos);
// Rounding carries into the exponent only when every retained bit is one
// and the guard bit is set. Compute both exponent outcomes during normalization.
wire inc = norm[7] && ((|norm[6:0]) || norm[8]);
wire [22:0] fraction = norm[30:8] + inc;
wire carry = &norm[31:7];
wire [8:0] biased = {1'b0, hi[30:23]} + {4'b0, pos};
wire [8:0] exp0 = biased - 9'd26;
wire [8:0] exp1 = biased - 9'd25;
wire [7:0] exponent = carry ? exp1[7:0] : exp0[7:0];
wire underflow = carry ? biased <= 9'd25 : biased <= 9'd26;
wire overflow = carry ? biased >= 9'd280 : biased >= 9'd281;
assign y = (sum == 0 || underflow) ? 32'd0 : overflow ? {hi[31], 31'h7f7fffff} : {hi[31], exponent, fraction};
endmodule

module b1_interp #(parameter FILE="hardware/eml_training/b1_gpt_barrel_backward/log.hex")(input [9:0] idx,input [11:0] remn,output [24:0] value);
reg [40:0] lut[0:1023];
initial $readmemh(FILE,lut);
wire [40:0] word=lut[idx];
wire [28:0] slope={12'b0,word[16:0]};
wire [28:0] v[0:11];
genvar k;
generate for(k=0;k<12;k=k+1) begin:term
 assign v[k]=remn[k]?(slope<<k):0;
end endgenerate
wire [28:0] total=((v[0]+v[1])+(v[2]+v[3]))+((v[4]+v[5])+(v[6]+v[7]))+((v[8]+v[9])+(v[10]+v[11]))+2048;
assign value={1'b0,word[40:17]}+(total>>12);
endmodule

module b1_log(input [31:0] a,output signed [33:0] q);
wire [24:0] frac;
b1_interp #(.FILE("hardware/eml_training/b1_gpt_barrel_backward/log.hex")) i(a[22:13],a[12:1],frac);
assign q=($signed({2'b0,a[30:23],24'b0})-(34'sd127<<<24))+$signed({9'b0,frac});
endmodule
module b1_exp(input signed [33:0] q,input sign_bit,zero,output [31:0] y);
wire [24:0] frac;
b1_interp #(.FILE("hardware/eml_training/b1_gpt_barrel_backward/exp.hex")) i(q[23:14],q[13:2],frac);
wire [24:0] mant={1'b0,frac[24:1]}+(frac[0]&&frac[1]);
wire signed [10:0] e=$signed(q[33:24])+11'sd127+$signed({10'd0,mant[23]});
assign y=zero||e<=0?0:e>=255?{sign_bit,31'h7f7fffff}:{sign_bit,e[7:0],mant[22:0]};
endmodule
module b1_loge(input [33:0] a,output [33:0] q);
reg [33:0] t0[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/loge0.hex",t0);
wire [33:0] p0=t0[a[7:0]];
reg [33:0] t1[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/loge1.hex",t1);
wire [33:0] p1=t1[a[15:8]];
reg [33:0] t2[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/loge2.hex",t2);
wire [33:0] p2=t2[a[23:16]];
reg [33:0] t3[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/loge3.hex",t3);
wire [33:0] p3=t3[a[31:24]];
reg [33:0] t4[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/loge4.hex",t4);
wire [33:0] p4=t4[a[33:32]];
assign q=((p0+p1)+(p2+p3))+p4;
endmodule
module b1_ln2(input [33:0] a,output [33:0] q);
reg [33:0] t0[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/ln20.hex",t0);
wire [33:0] p0=t0[a[7:0]];
reg [33:0] t1[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/ln21.hex",t1);
wire [33:0] p1=t1[a[15:8]];
reg [33:0] t2[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/ln22.hex",t2);
wire [33:0] p2=t2[a[23:16]];
reg [33:0] t3[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/ln23.hex",t3);
wire [33:0] p3=t3[a[31:24]];
reg [33:0] t4[0:255]; initial $readmemh("hardware/eml_training/b1_gpt_barrel_backward/ln24.hex",t4);
wire [33:0] p4=t4[a[33:32]];
assign q=((p0+p1)+(p2+p3))+p4;
endmodule
module b1_fixed(input [31:0] a,output [33:0] q);
// Inputs outside the exponential working range saturate before conversion.
wire [7:0] e=a[30:23];
wire [33:0] m={10'b0,1'b1,a[22:0]};
wire [33:0] mag=e>134 ? (34'd256<<24): e>=126 ? m<<(e-126): m>>(126-e);
assign q=a[31]?-mag:mag;
endmodule
module b1_float(input signed [33:0] q,output [31:0] y);
wire [33:0] mag=q[33]?-q:q;
wire [63:0] u={30'd0,mag};
wire b32=|u[63:32];wire [31:0] a=b32?u[63:32]:u[31:0];
wire b16=|a[31:16];wire [15:0] b=b16?a[31:16]:a[15:0];
wire b8=|b[15:8];wire [7:0] c=b8?b[15:8]:b[7:0];
wire b4=|c[7:4];wire [3:0] d=b4?c[7:4]:c[3:0];
wire b2=|d[3:2];wire [1:0] h=b2?d[3:2]:d[1:0];
wire [5:0] pos={b32,b16,b8,b4,b2,h[1]};
wire [33:0] norm=mag<<(33-pos);
wire [24:0] mant={1'b0,norm[33:10]}+(norm[9]&&(norm[10]||(|norm[8:0])));
wire [7:0] e=103+pos+mant[24];
assign y=q==0?0:{q[33],e,mant[22:0]};
endmodule
// Pure combinational shift-add interpolation helper (ROM read separated in caller)
module b1_interp_calc(input [40:0] word,input [11:0] remn,output [24:0] value);
wire [28:0] slope={12'b0,word[16:0]};
wire [28:0] v[0:11];
genvar k;
generate for(k=0;k<12;k=k+1) begin:term
 assign v[k]=remn[k]?(slope<<k):0;
end endgenerate
wire [28:0] total=((v[0]+v[1])+(v[2]+v[3]))+((v[4]+v[5])+(v[6]+v[7]))+((v[8]+v[9])+(v[10]+v[11]))+2048;
assign value={1'b0,word[40:17]}+(total>>12);
endmodule

// 6-stage pipelined cell (D = 7 odd-parity barrel distance with b1_lane read):
//   S1: b1_fixed(a) + sync log.hex ROM read
//   S2: b1_loge(fx) + log 12-term shift-add interpolation
//   S3: b1_ln2(lg) + log-domain adjoint add/sub -> logarg
//   S4: b1_float(lnq) -> addend + sync exp.hex ROM read
//   S5: exp 12-term shift-add interpolation + pack -> delta
//   S6: b1_add(delta, addend) -> y
// Bit-for-bit identical to oracle.py with 0 '*' operators.
module champion_bwd_cell(input clk,input [1:0] op,input [31:0] a,b,input [67:0] tape,
 output reg [31:0] y,output reg [67:0] trace);
// Synchronous ROMs for log.hex and exp.hex (clean BRAM/ROM inference)
reg [40:0] log_lut[0:1023];
reg [40:0] exp_lut[0:1023];
initial begin
 $readmemh("hardware/eml_training/b1_gpt_barrel_backward/log.hex",log_lut);
 $readmemh("hardware/eml_training/b1_gpt_barrel_backward/exp.hex",exp_lut);
end

// S1: b1_fixed(a) + synchronous log.hex read
wire [33:0] fixed_x_w;
b1_fixed fixed_input(a,fixed_x_w);
wire [31:0] log_in = (op==2'd0) ? b : a;
reg [33:0] fx_s1;
reg [40:0] log_word_s1;
reg [11:0] log_remn_s1;
reg [7:0]  log_exp_s1;
reg [1:0]  op_s1;
reg [31:0] a_s1,b_s1;
reg [67:0] tape_s1;
always @(posedge clk) begin
 fx_s1       <= fixed_x_w;
 log_word_s1 <= log_lut[log_in[22:13]];
 log_remn_s1 <= log_in[12:1];
 log_exp_s1  <= log_in[30:23];
 op_s1       <= op;
 a_s1        <= a;
 b_s1        <= b;
 tape_s1     <= tape;
end

// S2: b1_loge(fx_s1) + log shift-add interpolation
wire [33:0] xe_w;
b1_loge scaled_input(fx_s1,xe_w);
wire [24:0] log_frac_w;
b1_interp_calc log_calc(log_word_s1,log_remn_s1,log_frac_w);
wire signed [33:0] lg_w = ($signed({2'b0,log_exp_s1,24'b0})-(34'sd127<<<24))+$signed({9'b0,log_frac_w});
reg [33:0] xe_s2,lg_s2;
reg [1:0]  op_s2;
reg [31:0] a_s2,b_s2;
reg [67:0] tape_s2;
always @(posedge clk) begin
 xe_s2   <= xe_w;
 lg_s2   <= lg_w;
 op_s2   <= op_s1;
 a_s2    <= a_s1;
 b_s2    <= b_s1;
 tape_s2 <= tape_s1;
end

// S3: b1_ln2(lg_s2) + log-domain adjoint combine -> logarg
wire [33:0] lnq_w;
b1_ln2 natural_log(lg_s2,lnq_w);
wire [33:0] arg_w = (op_s2==2'd0) ? xe_s2 :
                    (op_s2==2'd1) ? (lg_s2 + tape_s2[67:34]) :
                                    (lg_s2 - tape_s2[33:0]);
reg [33:0] lnq_s3;
reg signed [33:0] logarg_s3;
reg        sign_s3,zero_s3;
reg [1:0]  op_s3;
reg [31:0] b_s3;
reg [67:0] trace_s3;
always @(posedge clk) begin
 lnq_s3    <= lnq_w;
 logarg_s3 <= arg_w;
 sign_s3   <= (op_s2==2'd0) ? 1'b0 : (a_s2[31] ^ (op_s2==2'd2));
 zero_s3   <= (op_s2!=2'd0) && (a_s2[30:23]==8'd0);
 op_s3     <= op_s2;
 b_s3      <= b_s2;
 trace_s3  <= {xe_s2,lg_s2};
end

// S4: b1_float(lnq_s3) -> addend + synchronous exp.hex read
wire [31:0] ln_w;
b1_float pack_ln(lnq_s3,ln_w);
reg [31:0] addend_s4;
reg [40:0] exp_word_s4;
reg [11:0] exp_remn_s4;
reg signed [9:0] exp_qint_s4;
reg        sign_s4,zero_s4;
reg [67:0] trace_s4;
always @(posedge clk) begin
 addend_s4   <= (op_s3==2'd0) ? {~ln_w[31],ln_w[30:0]} : b_s3;
 exp_word_s4 <= exp_lut[logarg_s3[23:14]];
 exp_remn_s4 <= logarg_s3[13:2];
 exp_qint_s4 <= logarg_s3[33:24];
 sign_s4     <= sign_s3;
 zero_s4     <= zero_s3;
 trace_s4    <= trace_s3;
end

// S5: exp shift-add interpolation + mantissa pack -> delta
wire [24:0] exp_frac_w;
b1_interp_calc exp_calc(exp_word_s4,exp_remn_s4,exp_frac_w);
wire [24:0] exp_mant_w = {1'b0,exp_frac_w[24:1]}+(exp_frac_w[0]&&exp_frac_w[1]);
wire signed [10:0] exp_e_w = $signed(exp_qint_s4)+11'sd127+$signed({10'd0,exp_mant_w[23]});
wire [31:0] delta_w = (zero_s4 || exp_e_w<=0) ? 32'd0 :
                      (exp_e_w>=255) ? {sign_s4,31'h7f7fffff} :
                                       {sign_s4,exp_e_w[7:0],exp_mant_w[22:0]};
reg [31:0] delta_s5,addend_s5;
reg [67:0] trace_s5;
always @(posedge clk) begin
 delta_s5  <= delta_w;
 addend_s5 <= addend_s4;
 trace_s5  <= trace_s4;
end

// S6: binary32 accumulation -> y
wire [31:0] total_w;
b1_add accumulate(delta_s5,addend_s5,total_w);
always @(posedge clk) begin
 y     <= total_w;
 trace <= trace_s5;
end
endmodule
