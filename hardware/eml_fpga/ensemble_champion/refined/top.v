// Odd writeback distance permits two independent reads from one parity bank
// while its sibling accepts a writeback. Host commands run only when idle.
module slotbank(input clk,input we,input [11:0] wa,ra,rb,input [31:0] wd,output reg [31:0] qa,qb);
reg [31:0] mem[0:2687];
wire [11:0] addr=we ? wa : ra;
always @(posedge clk) begin
 if(we) mem[addr]<=wd;
 qa<=mem[addr]; qb<=mem[rb];
end
endmodule

module ARCH_ENSEMBLE_BARREL_SIMD_EML #(parameter N_LANES=4)(
 input clk,reset,start,input [14:0] length,input iw,input [14:0] ia,input [26:0] ins,
 input load,input [2:0] lane,input [12:0] hostaddr,input [31:0] hostdata,
 output [31:0] hostout,output busy,commit,output [12:0] completed_addr,
 output [N_LANES-1:0] gate0,overflow,underflow,output reg [2:0] sticky);
reg [26:0] prog[0:18345];
reg [14:0] pc,run_length;
reg [3:0] phase,ctx;
reg [26:0] op0,op;
reg [3:0] ctx0;
reg running,en0,en;
reg [14:0] valid;
reg [12:0] dst[0:14];
assign busy=running || en0 || en || (|valid);
assign commit=valid[14];
assign completed_addr=dst[14];
integer i;
always @(posedge clk) begin
 if(iw && !busy) prog[ia]<=ins;
 op0<=prog[pc]; op<=op0; ctx0<=phase; ctx<=ctx0;
 en0<=running; en<=en0;
 dst[0]<={op[26:18],ctx};
 for(i=1;i<15;i=i+1) dst[i]<=dst[i-1];
 valid<={valid[13:0],en};
 if(reset) begin pc<=0; phase<=0; running<=0; en<=0; en0<=0; valid<=0; end
 else if(start && !busy && length!=0) begin pc<=0; phase<=0; running<=1; run_length<=length; end
 else if(running) begin
  if(phase==15) begin phase<=0; if(pc+1'b1==run_length) running<=0; else pc<=pc+1'b1; end
  else phase<=phase+1'b1;
 end
 if(reset || (start && !busy)) sticky<=0;
 else if(commit) sticky<=sticky | {|underflow,|overflow,|gate0};
end
wire [12:0] leftaddr=en ? {op[17:9],ctx} : hostaddr;
wire [12:0] rightaddr={op[8:0],ctx};
wire [12:0] writeaddr=busy ? completed_addr : hostaddr;
wire [31:0] readout[0:N_LANES-1];
genvar g,k;
generate for(g=0;g<N_LANES;g=g+1) begin:lanes
 wire [31:0] qa[0:1],qb[0:1],y;
 reg [31:0] wb;
 wire [2:0] rawflags;
 reg [2:0] status;
 wire writegate=commit || (!busy && load && lane==g);
 wire [31:0] wd=busy ? wb : hostdata;
 for(k=0;k<2;k=k+1) begin:banks
 slotbank bank(clk,writegate && writeaddr[0]==k,writeaddr[12:1],
   leftaddr[12:1],rightaddr[12:1],wd,qa[k],qb[k]);
 end
 reg parity;
 reg [31:0] a0,a1,b0,b1;
 always @(posedge clk) begin parity<=leftaddr[0]; a0<=qa[0]; a1<=qa[1]; b0<=qb[0]; b1<=qb[1]; end
 reg parity1;
 always @(posedge clk) parity1<=parity;
 assign readout[g]=parity ? qa[1] : qa[0];
 reg [31:0] a,b;
 always @(posedge clk) begin a<=parity1 ? a1 : a0; b<=parity1 ? b1 : b0; end
 eml_math math(clk,a,b,y,rawflags[0],rawflags[1],rawflags[2]);
 always @(posedge clk) begin wb<=y; status<=rawflags; end
 assign {underflow[g],overflow[g],gate0[g]}=status;
end endgenerate
assign hostout=readout[lane];
endmodule

// Shift 64 bits MSB first then latch. [63:61] opcode. Program (1):
// [41:27] PC and [26:0] instruction. Slot write (2) or read select (3):
// [47:45] lane, [44:32] slot/context, [31:0] binary32 data.
// Start (4) uses [14:0] length. Capture (5) returns flags then word.
module board #(parameter N_LANES=4)(input clk,rst_n,shift,latch,din,output dout,active);
reg [2:0] ss,ll;
reg [1:0] dd,rr;
reg [63:0] frame;
reg [15:0] selected;
wire reset=!rr[1];
wire cmd=ll[1] && !ll[2] && !active;
wire [2:0] code=frame[63:61];
wire wr=cmd && code==2;
wire [15:0] addr=wr ? frame[47:32] : selected;
wire [31:0] rd;
wire [2:0] flags;
always @(posedge clk) begin
 ss<={ss[1:0],shift}; ll<={ll[1:0],latch}; dd<={dd[0],din}; rr<={rr[0],rst_n};
 if(reset) begin frame<=0; selected<=0; end
 else begin
 if(ss[1] && !ss[2]) frame<={frame[62:0],dd[1]};
 if(cmd && code==3) selected<=frame[47:32];
 if(cmd && code==5) frame<={29'd0,flags,rd};
 end
end
assign dout=frame[63];
ARCH_ENSEMBLE_BARREL_SIMD_EML #(N_LANES) core(clk,reset,cmd && code==4,frame[14:0],
 cmd && code==1,frame[41:27],frame[26:0],wr,addr[15:13],addr[12:0],frame[31:0],rd,active,,,,,,flags);
endmodule
