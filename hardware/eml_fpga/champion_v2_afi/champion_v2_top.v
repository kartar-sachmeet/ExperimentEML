// Host address: nine-bit slot concatenated with five-bit context.
// Host reads have two rising edges of latency. Slot writes require idle.
module champion_v2_slotbank(input clk,we,input [11:0] wa,ra,rb,input [31:0] wd,
 output reg [31:0] qa_r,qb_r);
`ifndef ECP5
(* ram_style="ultra", cascade_height=1 *)
`endif
reg [31:0] mem[0:4031];
reg [31:0] qa,qb;
wire [11:0] port_a_addr=we ? wa : ra;
always @(posedge clk) begin
 if(we) mem[port_a_addr]<=wd;
 else qa<=mem[port_a_addr];
 qb<=mem[rb];
 qa_r<=qa; qb_r<=qb;
end
endmodule

module champion_v2_rom_pair #(parameter FILE="hardware/eml_fpga/ensemble_champion/log.hex")(input clk,input [9:0] a,b,
 output reg [52:0] qa,qb);
(* ram_style="block", rom_style="block" *) reg [52:0] rom[0:1023];
initial $readmemh(FILE,rom);
always @(posedge clk) begin qa<=rom[a]; qb<=rom[b]; end
endmodule

// Two read registers: the URAM288 array latch and its OREG. Without the second
// one the URAM clock-to-out sits in front of the 5:1 bank mux and bank_addr.
module champion_v2_program_bank(input clk,we,input [11:0] wa,ra,
 input [26:0] wd,output reg [26:0] q);
`ifndef ECP5
(* ram_style="ultra", cascade_height=1 *)
`endif
reg [26:0] prog[0:4095];
reg [26:0] q0;
always @(posedge clk) begin
 if(we) prog[wa]<=wd;
 q0<=prog[ra];
 q<=q0;
end
endmodule

module ARCH_CHAMPION_V2_BINARY32_URAM #(parameter N_LANES=4)(
 input clk,reset,start,input [14:0] length,input iw,input [14:0] ia,input [26:0] ins,
 input load,input [3:0] lane,input [13:0] hostaddr,input [31:0] hostdata,
 output [31:0] hostout,output busy,commit_valid,output [4:0] commit_ctx,
 output [14:0] commit_pc,output [13:0] completed_addr,
 output [N_LANES-1:0] lane_gate0,lane_ovf,lane_udf,output reg [2:0] sticky);
localparam NCTX=24, DISTANCE=17;
function [11:0] bank_addr;
 input [8:0] slot;
 input [4:0] context_id;
 reg [11:0] s;
 begin s={3'b0,slot}; bank_addr=(s<<3)+(s<<2)+context_id[4:1]; end
endfunction
reg [14:0] pc,run_length,pcf,pc0,issue_pc;
reg [4:0] phase,phasef,ctx0,ctx;
reg running,enf,en0,en;
reg [2:0] bank_self,bank_sel;
wire [26:0] program_q[0:4];
genvar k,g;
generate for(k=0;k<5;k=k+1) begin:instruction_store
 champion_v2_program_bank bank(clk,iw && !busy && ia<18346 && ia[14:12]==k,
  ia[11:0],pc[11:0],ins,program_q[k]);
end endgenerate
wire [26:0] op0=program_q[bank_sel];
reg [11:0] left_addr,right_addr,dest_addr;
reg [8:0] dest_slot;
reg [DISTANCE-1:0] valid;
// Slot fields are 9 bits but only 0..335 exist. A destination >= 342 would
// wrap the 12-bit bank index into another context's slots, so writeback is
// suppressed for any destination >= 336. The commit tuple still reports it.
reg [DISTANCE-1:0] dest_ok;
reg [40:0] tags[0:DISTANCE-1];
wire [11:0] write_addr;
assign {commit_pc,completed_addr,write_addr}=tags[DISTANCE-1];
assign commit_ctx=completed_addr[4:0];
assign commit_valid=valid[DISTANCE-1];
// busy is a flop holding exactly the old combinational OR of running, enf,
// en0, en and valid: it is computed from their next-state values, so its
// high fanout (host_we, slotbank port A selects) starts at a register.
reg busy_r;
assign busy=busy_r;
wire start_ok=start && !busy && length!=0 && length<=18346;
wire running_next=start_ok ? 1'b1 :
 (running && phase==NCTX-1 && pc+1'b1==run_length) ? 1'b0 : running;
wire busy_next=!reset && (running_next || running || enf || en0 || en || (|valid[DISTANCE-2:0]));
integer i;
always @(posedge clk) begin
 bank_self<=pc[14:12]; bank_sel<=bank_self;
 pcf<=pc; pc0<=pcf; issue_pc<=pc0;
 phasef<=phase; ctx0<=phasef; ctx<=ctx0;
 left_addr<=bank_addr(op0[17:9],ctx0); right_addr<=bank_addr(op0[8:0],ctx0);
 dest_addr<=bank_addr(op0[26:18],ctx0); dest_slot<=op0[26:18];
 enf<=running; en0<=enf; en<=en0;
 tags[0]<={issue_pc,dest_slot,ctx,dest_addr};
 for(i=1;i<DISTANCE;i=i+1) tags[i]<=tags[i-1];
 valid<={valid[DISTANCE-2:0],en};
 dest_ok<={dest_ok[DISTANCE-2:0],dest_slot<9'd336};
 busy_r<=busy_next;
 if(reset) begin pc<=0; phase<=0; running<=0; enf<=0; en0<=0; en<=0; valid<=0; end
 else if(start_ok) begin
  pc<=0; phase<=0; run_length<=length; running<=1;
 end else if(running) begin
  if(phase==NCTX-1) begin
   phase<=0;
   if(pc+1'b1==run_length) begin running<=0; pc<=0; end
   else pc<=pc+1'b1;
  end else phase<=phase+1'b1;
 end
 if(reset || (start && !busy)) sticky<=0;
 else if(commit_valid) sticky<=sticky | {|lane_udf,|lane_ovf,|lane_gate0};
end
wire [11:0] host_index=bank_addr(hostaddr[13:5],hostaddr[4:0]);
wire [11:0] ra=en ? left_addr : host_index;
reg parity,parity_r;
always @(posedge clk) begin parity<=en ? ctx[0] : hostaddr[0]; parity_r<=parity; end
wire [31:0] readout[0:N_LANES-1];
wire [9:0] log_addr[0:N_LANES-1],exp_addr[0:N_LANES-1];
wire [52:0] log_word[0:N_LANES-1],exp_word[0:N_LANES-1];
generate for(g=0;g<N_LANES;g=g+2) begin:pair
 champion_v2_rom_pair #("hardware/eml_fpga/ensemble_champion/log.hex") logs
  (clk,log_addr[g],log_addr[g+1],log_word[g],log_word[g+1]);
 champion_v2_rom_pair #("hardware/eml_fpga/ensemble_champion/exp.hex") exps
  (clk,exp_addr[g],exp_addr[g+1],exp_word[g],exp_word[g+1]);
end
for(g=0;g<N_LANES;g=g+1) begin:lanes
 wire [31:0] qa[0:1],qb[0:1],y;
 reg [31:0] a,b,wb;
 wire [2:0] rawflags;
 reg [2:0] status;
 wire host_we=!busy && load && lane==g && hostaddr[13:5]<336 && hostaddr[4:0]<NCTX;
 for(k=0;k<2;k=k+1) begin:banks
  wire we=(commit_valid && dest_ok[DISTANCE-1] && commit_ctx[0]==k) || (host_we && hostaddr[0]==k);
  champion_v2_slotbank bank(clk,we,commit_valid ? write_addr : host_index,ra,right_addr,
     commit_valid ? wb : hostdata,qa[k],qb[k]);
 end
 assign readout[g]=qa[parity_r];
 always @(posedge clk) begin a<=qa[parity_r]; b<=qb[parity_r]; wb<=y; status<=rawflags; end
 champion_v2_math math(clk,a,b,y,rawflags[0],rawflags[1],rawflags[2],
   log_addr[g],exp_addr[g],log_word[g],exp_word[g]);
 assign {lane_udf[g],lane_ovf[g],lane_gate0[g]}=commit_valid ? status : 3'b0;
end endgenerate
assign hostout=readout[lane];
endmodule
