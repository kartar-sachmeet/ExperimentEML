// Four round-robin dot contexts, or one for decode. Only valid terms
// advance the history. No scaling after accumulation until serialization.
module tile_bank(
 input wire clk,rst,quad,valid,first,last,
 input wire [33:0] activation,
 input wire [13:0] weight [0:31],
 input wire [6:0] fraction [0:31],
 output wire accept,done,fault,
 output wire [69:0] result [0:31]
);
 assign accept=valid;
 reg [5:0] v,beginning,ending;
 always @(posedge clk) begin
   v<=rst ? 6'd0 : {v[4:0],valid};
   beginning<={beginning[4:0],first};
   ending<={ending[4:0],last};
 end
 assign done=v[5] && ending[5];
 wire [31:0] errors;
 assign fault=|errors;
 wire [8:0] addr [0:31];
 reg [35:0] coeff [0:31];
 for(genvar p=0;p<32;p=p+2) begin : pairs
    // Two independent synchronous ports on one true dual-port BRAM.
    (* rom_style="block" *) reg [35:0] rom [0:511];
    initial $readmemh("hardware/qwen_hbm/exp36.hex",rom);
    always @(posedge clk) begin
       coeff[p]<=rom[addr[p]];
       coeff[p+1]<=rom[addr[p+1]];
    end
 end
 for(genvar i=0;i<32;i++) begin : lanes
    reg [17:0] lut [0:127];
    initial $readmemh("hardware/qwen_stream/mantissa.hex",lut);
    wire [5:0] e=weight[i][12:7];
    wire [13:0] integral={8'd0,e}-14'd33;
    wire [31:0] wl={integral,lut[weight[i][6:0]]};
    wire [32:0] total={wl[31],wl}+{activation[31],activation[31:0]};
    reg [8:0] address,r0,r1,r2;
    assign addr[i]=address;
    reg [3:0] negative,zero;
    reg [15:0] k0,k1,k2,k3;
    reg [5:0] f0,f1,f2,f3,f4,f5;
    wire [30:0] b={1'b1,coeff[i][29:0]};
    wire [21:0] plus={1'b0,b[30:10]}+{2'd0,b[30:11]}+{7'd0,b[30:16]}+{12'd0,b[30:21]};
    wire [21:0] minus={4'd0,b[30:13]}+{9'd0,b[30:18]};
    reg [30:0] base;
    reg [21:0] delta;
    wire [32:0] mantissa;
    qf_interp interp(.word({1'b0,base,10'd0,delta}),.rem(r2),.m(mantissa));
    reg [32:0] m;
    always @(posedge clk) begin
      address<=total[17:9];
      r0<=total[8:0];r1<=r0;r2<=r1;
      negative<={negative[2:0],weight[i][13]^activation[32]};
      zero<={zero[2:0],activation[33] || e==0};
      k0<={total[32],total[32:18]}+{9'd0,fraction[i]}-16'd30;
      k1<=k0;k2<=k1;k3<=k2;
      f0<=fraction[i][5:0];f1<=f0;f2<=f1;f3<=f2;f4<=f3;f5<=f4;
      base<=b;
      delta<=plus-minus+{16'd0,coeff[i][35:30]};
      m<=mantissa;
    end
    wire [62:0] mag;
    wire over;
`ifdef QWEN_FAST
    tile_align align(.mag(m),.k(k3),.out(mag),.ovf(over));
`else
    qf_mshift #(.W(33),.KW(16)) align(.mag(m),.k(k3),.out(mag),.ovf(over));
`endif
    reg [63:0] term,acc,h1,h2,h3;
`ifdef QWEN_WIDE
    // Each copy sees two alternating contexts rather than four.
    wire [63:0] delayed=h1;
`else
    wire [63:0] delayed=h3;
`endif
    wire [63:0] prev=beginning[4] ? 64'd0 : (quad ? delayed : acc);
    wire [64:0] sum={prev[63],prev}+{term[63],term};
    wire invalid=sum[64]!=sum[63] || sum[63:0]==64'h8000000000000000;
    reg bad;
    always @(posedge clk) begin
      term<=zero[3] ? 64'd0 : negative[3] ? -{1'b0,mag} : {1'b0,mag};
      if(v[4]) begin
        acc<=sum[63:0]; h1<=acc; h2<=h1; h3<=h2;
      end
      if(rst) bad<=0;
      else if((v[3] && !zero[3] && over) || (v[4] && invalid)) bad<=1;
    end
    assign errors[i]=bad;
    assign result[i]={f5,acc};
 end
endmodule

`ifdef QWEN_FAST
// Interpolated exp2 mantissas lie in [2^30,2^31). For negative k,
// shift by (-k-1) to preserve one guard bit for round-half-up.
module tile_align(input wire [32:0] mag, input wire [15:0] k,
                  output wire [62:0] out, output wire ovf);
    wire [30:0] guarded=mag[30:0] >> (~k[4:0]);
    wire [30:0] rounded={1'b0,guarded[30:1]}+guarded[0];
    wire [62:0] left={32'd0,mag[30:0]} << k[5:0];
    assign ovf=mag[32:30]!=3'b001 || (!k[15] && k>16'd32);
    assign out=ovf ? {63{1'b1}} : !k[15] ? left :
               (&k[15:5]) ? {32'd0,rounded} : 63'd0;
endmodule
`endif
