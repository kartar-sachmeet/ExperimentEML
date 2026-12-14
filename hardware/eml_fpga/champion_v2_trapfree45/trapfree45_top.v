// trapfree45_top.v -- ARCH_CHAMPION_V2_TRAPFREE45
// 24-context barrel, one shared host-loaded program, N_LANES SIMD lanes.
// Each lane stores 336 slots x 24 contexts of 45-bit words in two parity banks
// of 168 x 24 = 4032 words, one URAM288 (4096 x 72) per bank.
//
// Timing contract (cycle 0 = slot read address presented):
//   1 bank read, 2 output register, 3 parity mux (cell input), 4..22 cell S1..S19,
//   23 writeback register -> commit. Read-to-writeback distance D = 23:
//   odd (the cycle-23 write goes to the bank the cycle-23 reads do not use) and
//   < NCTX = 24 (the context's next instruction reads at cycle 24).
// Slot address inside a bank = slot*12 + ctx[4:1]; bank = ctx[0].
// Host slot address = {slot[8:0], ctx[4:0]}.

module slotbank45(input clk, input we, input [11:0] wa, ra, rb, input [44:0] wd,
                  output reg [44:0] qa, qb);
(* ram_style = "ultra" *) reg [44:0] mem [0:4031];
wire [11:0] addr = we ? wa : ra;
// NO_CHANGE port A: qa holds during a write. The barrel never consumes qa of a
// bank in its write cycle (parity), and the host writes only while idle.
always @(posedge clk) begin
 if (we) mem[addr] <= wd;
 else    qa <= mem[addr];
end
always @(posedge clk) qb <= mem[rb];
endmodule

// E1: Five explicitly independent 4096 x 27 NO_CHANGE URAM288 banks (depth <= 4096,
// cascade_height = 1, no array reset) to guarantee zero BRAM/URAM cascade hold risk.
module progbank45(input clk, input we, input [11:0] wa, ra, input [26:0] wd,
                  output reg [26:0] q);
(* ram_style = "ultra", cascade_height = 1 *) reg [26:0] mem [0:4095];
wire [11:0] addr = we ? wa : ra;
always @(posedge clk) begin
 if (we) mem[addr] <= wd;
 else    q <= mem[addr];
end
endmodule

module ARCH_CHAMPION_V2_TRAPFREE45 #(parameter N_LANES = 2) (
 input clk, reset, start, input [14:0] length,
 input iw, input [14:0] ia, input [26:0] ins,
 input load, input [5:0] lane, input [13:0] hostaddr, input [44:0] hostdata,
 output [44:0] hostout, output busy, commit, output [13:0] completed_addr,
 output [N_LANES-1:0] gate0, overflow, underflow, output reg [2:0] sticky);

localparam NCTX = 24;
localparam D = 23;

// 5 independent 4096x27 URAM288 banks cover PC 0..18345 without cascade
reg [14:0] pc, run_length;
reg [4:0]  phase;
reg running;
// sequencer -> program read -> bank mux register -> address scaling
reg [2:0]  pbank0;
wire [26:0] pbank_q [0:4];
genvar pb;
generate for (pb = 0; pb < 5; pb = pb + 1) begin : prog_banks
 progbank45 u_pbank(clk, iw && !busy && (ia < 15'd18346) && (ia[14:12] == pb[2:0]),
                    ia[11:0], pc[11:0], ins, pbank_q[pb]);
end endgenerate
reg [26:0] op1;
reg [4:0]  ctx0, ctx1;
reg en0, en1, en;
reg [11:0] la, ra, da;
reg [13:0] tag;
reg par;
reg [D-1:0] valid;
reg [26:0] wq [0:D-1];          // {tag[13:0], parity, bank address[11:0]}
assign busy = running | en0 | en1 | en | (|valid);
assign commit = valid[D-1];
assign completed_addr = wq[D-1][26:13];
wire [11:0] wslot = wq[D-1][11:0];
wire        wpar  = wq[D-1][12];

function [11:0] times12; input [8:0] s; begin times12 = ({3'd0, s} << 3) + ({3'd0, s} << 2); end endfunction

integer i;
always @(posedge clk) begin
 pbank0 <= pc[14:12];
 op1 <= pbank_q[pbank0]; ctx0 <= phase; ctx1 <= ctx0; en0 <= running; en1 <= en0; en <= en1;
 la <= times12(op1[17:9])  + {8'd0, ctx1[4:1]};
 ra <= times12(op1[8:0])   + {8'd0, ctx1[4:1]};
 da <= times12(op1[26:18]) + {8'd0, ctx1[4:1]};
 tag <= {op1[26:18], ctx1}; par <= ctx1[0];
 wq[0] <= {tag, par, da};
 for (i = 1; i < D; i = i + 1) wq[i] <= wq[i-1];
 valid <= {valid[D-2:0], en};
 if (reset) begin pc <= 0; phase <= 0; running <= 0; en0 <= 0; en1 <= 0; en <= 0; valid <= 0; end
 else if (start && !busy && length != 0) begin pc <= 0; phase <= 0; running <= 1; run_length <= length; end
 else if (running) begin
  if (phase == NCTX - 1) begin phase <= 0; if (pc + 1'b1 == run_length) running <= 0; else pc <= pc + 1'b1; end
  else phase <= phase + 1'b1;
 end
 if (reset || (start && !busy)) sticky <= 0;
 else if (commit) sticky <= sticky | {|underflow, |overflow, |gate0};
end

wire [11:0] haddr = times12(hostaddr[13:5]) + {8'd0, hostaddr[4:1]};
wire        hpar  = hostaddr[0];
wire [11:0] leftaddr  = en ? la : haddr;
wire        leftpar   = en ? par : hpar;
wire [11:0] writeaddr = busy ? wslot : haddr;
wire        writepar  = busy ? wpar : hpar;
wire [44:0] readout [0:N_LANES-1];

genvar g, k;
generate for (g = 0; g < N_LANES; g = g + 1) begin : lanes
 wire [44:0] qa [0:1], qb [0:1], y;
 wire g0, ov, un;
 reg  [44:0] wb;
 reg  [2:0]  status;
 wire writegate = commit || (!busy && load && lane == g);
 wire [44:0] wd = busy ? wb : hostdata;
 for (k = 0; k < 2; k = k + 1) begin : banks
  slotbank45 bank(clk, writegate && writepar == k, writeaddr, leftaddr, ra, wd, qa[k], qb[k]);
 end
 reg pA, pB;
 reg [44:0] a0, a1, b0, b1, a, b;
 always @(posedge clk) begin
  pA <= leftpar; pB <= pA;
  a0 <= qa[0]; a1 <= qa[1]; b0 <= qb[0]; b1 <= qb[1];     // URAM OREG stage
  a <= pB ? a1 : a0; b <= pB ? b1 : b0;
 end
 assign readout[g] = pB ? a1 : a0;                         // host read: 2 cycles after address
 eml45_cell u_cell(clk, a, b, y, g0, ov, un);
 always @(posedge clk) begin wb <= y; status <= {un, ov, g0}; end
 assign {underflow[g], overflow[g], gate0[g]} = status;
end endgenerate
assign hostout = readout[lane];
endmodule
