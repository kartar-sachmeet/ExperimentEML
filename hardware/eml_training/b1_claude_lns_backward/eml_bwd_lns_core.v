// One SIMD lane of the B1 forward + tape + reverse-adjoint EML core (Claude, round 1).
// Verilog-2005, zero `*` and `/` operators. Bit-exact twin: lns_oracle.Machine.
//
// Barrel schedule: 24 contexts (micro-batch tokens) issue round-robin, one
// (instruction, context) pair per cycle. Every access that reads slot memory is
// on the URAM pins at issue+1, every write at issue+22. A context's next issue is
// 24 cycles later, so a write lands before the next read of that context
// (22 < 25), and the reader and writer on the pins in one cycle are 21 issues
// apart. 21 is odd, and contexts alternate parity, so they always use opposite
// parity banks: no port is ever asked for a read and a write in one cycle.
//
// Slot memory: 2 parity banks x 2 copies of a 4096 x 36 true dual-port URAM
// (index = 12*slot + ctx[4:1], slot <= 340). Forward reads 2 operands and writes
// 1 result; backward reads bar[dst], bar[left], bar[right] (3 reads from the two
// copies of the reading bank) and writes bar[left], bar[right] (2 writes to both
// copies of the writing bank). Slots hold forward values and then, in place,
// adjoints: the compiler's fl/fr flags mark the first reverse use of a node, which
// overwrites instead of accumulating, so no clearing pass is needed.
//
// Tape: NTB banks of 4096 x 65 simple dual-port URAM, index = 24*pc + ctx,
// word = {gate0, L_exp_x (Q8.24), L_y (Q8.24)}.
//
// Forward  z = exp(x) - ln(y): x -> Q.28 -> *log2(e) (shift-add) -> 2^E (table),
//          y -> log2 (table) -> *ln2 (shift-add) -> F36; one F36 subtract.
// Backward g_x = sign(g) 2^(log2|g| + L_exp_x), g_y = -sign(g) 2^(log2|g| - L_y),
//          then bar[left] += g_x, bar[right] += g_y: one log2, two 2^x, two adds.

module lns_tdp_ram #(parameter W = 36) (input clk,
 input wea, input [11:0] aa, input [W-1:0] da, output reg [W-1:0] qa,
 input web, input [11:0] ab, input [W-1:0] db, output reg [W-1:0] qb);
`ifdef SYNTH_ECP5
 // For ECP5-85F (DP16KD): two 1024x18 true dual-port $__DP16KD_ primitives (techmapped to DP16KD)
 wire [W-1:0] qa0, qb0;
 $__DP16KD_ #(.PORT_A_WIDTH(18), .PORT_B_WIDTH(18)) u_dp_lo (
  .PORT_A_CLK(clk), .PORT_A_CLK_EN(1'b1), .PORT_A_WR_EN(wea),
  .PORT_A_RD_SRST(1'b0), .PORT_A_RD_ARST(1'b0),
  .PORT_A_ADDR({aa[9:0], 4'd0}), .PORT_A_WR_BE(2'b11),
  .PORT_A_WR_DATA(da[17:0]), .PORT_A_RD_DATA(qa0[17:0]),
  .PORT_B_CLK(clk), .PORT_B_CLK_EN(1'b1), .PORT_B_WR_EN(web),
  .PORT_B_RD_SRST(1'b0), .PORT_B_RD_ARST(1'b0),
  .PORT_B_ADDR({ab[9:0], 4'd0}), .PORT_B_WR_BE(2'b11),
  .PORT_B_WR_DATA(db[17:0]), .PORT_B_RD_DATA(qb0[17:0])
 );
 $__DP16KD_ #(.PORT_A_WIDTH(18), .PORT_B_WIDTH(18)) u_dp_hi (
  .PORT_A_CLK(clk), .PORT_A_CLK_EN(1'b1), .PORT_A_WR_EN(wea),
  .PORT_A_RD_SRST(1'b0), .PORT_A_RD_ARST(1'b0),
  .PORT_A_ADDR({aa[9:0], 4'd0}), .PORT_A_WR_BE(2'b11),
  .PORT_A_WR_DATA(da[35:18]), .PORT_A_RD_DATA(qa0[35:18]),
  .PORT_B_CLK(clk), .PORT_B_CLK_EN(1'b1), .PORT_B_WR_EN(web),
  .PORT_B_RD_SRST(1'b0), .PORT_B_RD_ARST(1'b0),
  .PORT_B_ADDR({ab[9:0], 4'd0}), .PORT_B_WR_BE(2'b11),
  .PORT_B_WR_DATA(db[35:18]), .PORT_B_RD_DATA(qb0[35:18])
 );
 always @(posedge clk) begin
  qa <= qa0;
  qb <= qb0;
 end
`else
`ifdef ECP5
 reg [W-1:0] mem [0:4095];                       // no UltraRAM on ECP5: block RAM
`else
 (* ram_style = "ultra" *) reg [W-1:0] mem [0:4095];
`endif
 reg [W-1:0] qa0, qb0;
 // Single-clock sequential Port-A-then-Port-B NO_CHANGE template for Xilinx URAM288 (UG573)
 always @(posedge clk) begin
  if (wea) mem[aa] <= da;
  else qa0 <= (web && (aa == ab)) ? db : mem[aa];
  if (web) mem[ab] <= db;
  else qb0 <= mem[ab];
  qa <= qa0;
  qb <= qb0;
 end
`endif
endmodule

module lns_sdp_ram #(parameter W = 65) (input clk,
 input we, input [11:0] wa, input [W-1:0] wd, input [11:0] ra, output reg [W-1:0] q);
`ifdef SYNTH_ECP5
 reg [W-1:0] mem [0:4095];
`else
`ifdef ECP5
 reg [W-1:0] mem [0:4095];                       // no UltraRAM on ECP5: block RAM
`else
 (* ram_style = "ultra" *) reg [W-1:0] mem [0:4095];
`endif
`endif
 reg [W-1:0] q0;
 always @(posedge clk) begin
  if (we) mem[wa] <= wd;
  q0 <= mem[ra];
  q <= q0;
 end
endmodule

module lns_dly #(parameter W = 1, parameter N = 1) (input clk, input [W-1:0] d, output [W-1:0] q);
 reg [W-1:0] r [0:N-1];
 integer i;
 always @(posedge clk) begin
  r[0] <= d;
  for (i = 1; i < N; i = i + 1) r[i] <= r[i-1];
 end
 assign q = r[N-1];
endmodule

module eml_bwd_lns_core #(parameter NTB = 8) (
 input clk, input rst,
 // issue bundle (stage I)
 input iv, input bwd, input [33:0] instr, input [4:0] ictx, input [14:0] tidx,
 input [35:0] seed,
 // auxiliary port (host / reduce / broadcast; only while no instruction is in flight)
 input aux_re, input aux_we, input [11:0] aux_idx, input aux_par, input [35:0] aux_wd,
 output [35:0] aux_rd,
 // per-context loss capture (forward value of the SEED slot, read at backward start)
 input [4:0] loss_ctx, output [35:0] loss_rd,
 input flag_clr,
 output reg fwd_gate0, output reg fwd_ovf, output reg bwd_gate0, output reg bwd_ovf);

 localparam W = 24;                     // write stage (issue + 24, < 25, odd offset 23 -> opposite parity bank)

 // ---------------- stage I: decode and slot indices ----------------
 wire [1:0] op = instr[33:32];
 wire gz = instr[31], fl = instr[30], fr = instr[29], wl = instr[28], wr = instr[27];
 wire [8:0] sd = instr[26:18], sl = instr[17:9], sr = instr[8:0];
 wire [11:0] idx_d = {sd, 3'b000} + {1'b0, sd, 2'b00} + {8'd0, ictx[4:1]};
 wire [11:0] idx_l = {sl, 3'b000} + {1'b0, sl, 2'b00} + {8'd0, ictx[4:1]};
 wire [11:0] idx_r = {sr, 3'b000} + {1'b0, sr, 2'b00} + {8'd0, ictx[4:1]};
 wire is_eml = op == 2'd0, is_seed = op == 2'd1;

 // stage 1 registers (read addresses on the pins during cycle 1)
 reg [11:0] ra0, rb0, ra1;
 reg rv1, rpar1;
 reg [11:0] taddr1;
 reg [2:0] tbank1;
 always @(posedge clk) begin
  ra0 <= bwd ? idx_d : idx_l;
  rb0 <= bwd ? idx_l : idx_r;
  ra1 <= idx_r;
  rv1 <= iv;
  rpar1 <= ictx[0];
  taddr1 <= tidx[11:0];
  tbank1 <= tidx[14:12];
 end

 // metadata pipeline to the write stage
 // {iv, bwd, is_eml, is_seed, gz, fl, fr, wl, wr, ctx[4:0], waddr_l[11:0], waddr_r[11:0]}
 wire [11:0] wal = bwd ? idx_l : idx_d;
 wire [37:0] meta0 = {iv, bwd, is_eml, is_seed, gz, fl, fr, wl, wr, ictx, wal, idx_r};
 wire [37:0] meta3, meta9, meta16, meta21, meta22, metaW;
 lns_dly #(38, 3) d_m3(clk, meta0, meta3);
 lns_dly #(38, 6) d_m9(clk, meta3, meta9);
 lns_dly #(38, 7) d_m16(clk, meta9, meta16);
 lns_dly #(38, 5) d_m21(clk, meta16, meta21);
 lns_dly #(38, 1) d_m22(clk, meta21, meta22);
 lns_dly #(38, 2) d_mW(clk, meta22, metaW);
 wire v3 = meta3[37], b3 = meta3[36], gz3 = meta3[33];
 wire v9 = meta9[37], b9 = meta9[36], e9 = meta9[35];
 wire v16 = meta16[37], b16 = meta16[36], e16 = meta16[35];
 wire v21 = meta21[37], b21 = meta21[36], e21 = meta21[35], s21 = meta21[34], fl21 = meta21[32], fr21 = meta21[31];
 wire vW = metaW[37], bW = metaW[36], eW = metaW[35], sW = metaW[34], flW = metaW[32], wlW = metaW[30], wrW = metaW[29];
 wire parW = metaW[24];
 wire [11:0] walW = metaW[23:12], warW = metaW[11:0];

 // ---------------- write stage (cycle 24) ----------------
 reg [35:0] wdl22, wdr22;                // normal write data at cycle 22
 wire [71:0] wd24_norm;
 lns_dly #(72, 2) d_wd24(clk, {wdl22, wdr22}, wd24_norm);
 wire same_lrW = bW && eW && wlW && wrW && (walW == warW);
 wire [35:0] dlr24, sum_alias24;
 wire [35:0] wdl = same_lrW ? (flW ? dlr24 : sum_alias24) : wd24_norm[71:36];
 wire [35:0] wdr = wd24_norm[35:0];
 wire wen_l = vW && (bW ? (sW || (eW && wlW)) : eW);
 wire wen_r = vW && bW && eW && wrW && !same_lrW;

 // aux port registered
 reg ax_re, ax_we, ax_par;
 reg [11:0] ax_idx;
 reg [35:0] ax_wd;
 always @(posedge clk) begin
  ax_re <= aux_re; ax_we <= aux_we; ax_par <= aux_par; ax_idx <= aux_idx; ax_wd <= aux_wd;
 end

 // ---------------- slot memory: [parity][copy] ----------------
 wire [71:0] q0a, q0b, q1a, q1b;            // {parity1, parity0}
 genvar p;
 generate for (p = 0; p < 2; p = p + 1) begin : bank
  wire isw = vW && (parW == p);
  wire axw = ax_we && (ax_par == p);
  wire [11:0] a0 = isw ? walW : (ax_re || ax_we) ? ax_idx : ra0;
  wire [11:0] b0 = isw ? warW : rb0;
  wire [11:0] a1 = isw ? walW : (ax_re || ax_we) ? ax_idx : ra1;
  wire [11:0] b1 = isw ? warW : 12'd0;
  wire wa = (isw && wen_l) || axw;
  wire wb = isw && wen_r;
  wire [35:0] da = isw ? wdl : ax_wd;
  lns_tdp_ram #(36) c0(clk, wa, a0, da, q0a[(p<<5)+(p<<2) +: 36], wb, b0, wdr, q0b[(p<<5)+(p<<2) +: 36]);
  lns_tdp_ram #(36) c1(clk, wa, a1, da, q1a[(p<<5)+(p<<2) +: 36], wb, b1, wdr, q1b[(p<<5)+(p<<2) +: 36]);
 end endgenerate

 // read data at cycle 3, selected by the reading context's parity
 reg rpar2, rpar3, xpar2, xpar3;
 always @(posedge clk) begin rpar2 <= rpar1; rpar3 <= rpar2; xpar2 <= ax_par; xpar3 <= xpar2; end
 wire [35:0] X0A = rpar3 ? q0a[71:36] : q0a[35:0];
 wire [35:0] X0B = rpar3 ? q0b[71:36] : q0b[35:0];
 wire [35:0] X1A = rpar3 ? q1a[71:36] : q1a[35:0];
 assign aux_rd = xpar3 ? q0a[71:36] : q0a[35:0];

 // ---------------- tape ----------------
 wire [(NTB<<6)+NTB-1:0] tq;
 reg [2:0] tbank2, tbank3;
 always @(posedge clk) begin tbank2 <= tbank1; tbank3 <= tbank2; end
 wire [14:0] tidx10;
 lns_dly #(15, 10) d_t(clk, tidx, tidx10);
 reg [64:0] twd;
 wire twe;
 genvar t;
 generate for (t = 0; t < NTB; t = t + 1) begin : tape
  lns_sdp_ram #(65) m(clk, twe && tidx10[14:12] == t, tidx10[11:0], twd, taddr1, tq[(t<<6)+t +: 65]);
 end endgenerate
 reg [64:0] TQ;                         // cycle 3
 integer k;
 always @* begin
  TQ = 65'd0;
  for (k = 0; k < NTB; k = k + 1) if (tbank3 == k) TQ = tq[(k<<6)+k +: 65];
 end

 // ---------------- datapath ----------------
 // cycle 3: operands
 wire [35:0] gin = gz3 ? 36'd0 : X0A;
 wire [35:0] lg_in = b3 ? gin : X0B;    // forward log2(y), backward log2|g|
 wire signed [31:0] Lg9, Lunused;
 wire sg9, zg9, su, zu;
 lns_flog2x2 u_log(clk, lg_in, Lg9, sg9, zg9, 36'd0, Lunused, su, zu);

 // forward x path: x -> Q7.28 (cycle 4) -> *log2(e) (cycle 6) -> saturate (cycle 7)
 wire [35:0] xx = X0A;
 wire [27:0] xm = {1'b1, xx[26:0]};
 wire [7:0] xe = xx[34:27];
 wire [35:0] xmag = xe == 8'd0 ? 36'd0 : xe >= 8'd126 ? ({8'd0, xm} << (xe - 8'd126)) : ({8'd0, xm} >> (8'd126 - xe));
 reg signed [35:0] X4;
 reg sat4, sx4;
 always @(posedge clk) begin
  X4 <= xx[35] ? -$signed(xmag) : $signed(xmag);
  sat4 <= xe >= 8'd134;
  sx4 <= xx[35];
 end
 wire signed [33:0] Eq6;
 lns_cmul_log2e u_cm1(clk, X4, Eq6);
 reg sat5, sat6, sx5, sx6;
 always @(posedge clk) begin sat5 <= sat4; sat6 <= sat5; sx5 <= sx4; sx6 <= sx5; end
 reg signed [33:0] Eq7;
 always @(posedge clk) Eq7 <= sat6 ? (sx6 ? -34'sh200000000 : 34'sh1ffffffff) : Eq6;
 wire signed [33:0] Eq10;
 lns_dly #(34, 3) d_eq(clk, Eq7, Eq10);
 wire [31:0] Lexp7 = Eq7 > 34'sh7fffffff ? 32'h7fffffff : Eq7 < -34'sh80000000 ? 32'h80000000 : Eq7[31:0];

 // tape read side (backward): cycle 3 -> cycle 9
 wire [64:0] TQ9;
 lns_dly #(65, 6) d_tq(clk, TQ, TQ9);
 wire g0t9 = TQ9[64];
 wire signed [31:0] Lexp9 = TQ9[63:32], Ly9t = TQ9[31:0];

 // forward y path: Ly at cycle 9
 wire signed [31:0] Ly9 = zg9 ? 32'sh80000000 : Lg9;
 wire g0f9 = sg9 || zg9;
 wire signed [33:0] lnq11;
 lns_cmul_ln2 u_cm2(clk, Ly9, lnq11);
 wire [35:0] lny13;
 lns_fix26_to_f36 u_fx(clk, lnq11, lny13);
 wire [35:0] lny17;
 lns_dly #(36, 4) d_lny(clk, lny13, lny17);

 // tape write (forward) at cycle 10
 wire [31:0] Lexp10;
 lns_dly #(32, 3) d_le(clk, Lexp7, Lexp10);
 reg [31:0] Ly10;
 reg g0f10, v10, b10, e10;
 always @(posedge clk) begin
  Ly10 <= Ly9; g0f10 <= g0f9; v10 <= v9; b10 <= b9; e10 <= e9;
 end
 assign twe = v10 && !b10 && e10;
 always @* twd = {g0f10, Lexp10, Ly10};

 // backward: log-domain products at cycle 10
 reg signed [35:0] sl10, sr10;
 always @(posedge clk) begin
  sl10 <= $signed({{4{Lg9[31]}}, Lg9}) + $signed({{4{Lexp9[31]}}, Lexp9});
  sr10 <= $signed({{4{Lg9[31]}}, Lg9}) - $signed({{4{Ly9t[31]}}, Ly9t});
 end
 wire signed [35:0] ex_a = b10 ? sl10 : $signed({{2{Eq10[33]}}, Eq10});
 wire [35:0] ea16, er16;
 wire oa16, ua16, or16, ur16;
 lns_fexp2x2 u_exp(clk, ex_a, ea16, oa16, ua16, sr10, er16, or16, ur16);

 // sign / zero / gate0 at cycle 16
 wire [6:0] side16;
 lns_dly #(7, 7) d_side(clk, {sg9, zg9, g0t9, 4'd0}, side16);
 wire sg16 = side16[6], zg16 = side16[5], g0t16 = side16[4];
 wire [35:0] dl16 = (zg16 || ea16 == 36'd0) ? 36'd0 : {sg16, ea16[34:0]};
 wire [35:0] dr16 = (zg16 || g0t16 || er16 == 36'd0) ? 36'd0 : {~sg16, er16[34:0]};
 // Aliased operand path (sl == sr): dl16 + dr16 (cycle 16->20), then + bar[left] (cycle 20->24)
 wire [35:0] dlr20;
 f36_add u_add_lr(clk, dl16, dr16, dlr20);
 lns_dly #(36, 4) d_dlr24(clk, dlr20, dlr24);
 wire [35:0] barl20;
 lns_dly #(36, 17) d_barl20(clk, X0B, barl20);
 f36_add u_add_alias(clk, barl20, dlr20, sum_alias24);

 reg [35:0] dl17, dr17, expx17;
 always @(posedge clk) begin
  dl17 <= dl16;
  dr17 <= dr16;
  expx17 <= ea16;
 end

 // operands for the adds, cycle 3 -> cycle 17
 wire [71:0] bars17;
 lns_dly #(72, 14) d_bar(clk, {X0B, X1A}, bars17);
 wire [35:0] barl17 = bars17[71:36], barr17 = bars17[35:0];
 wire b17;
 lns_dly #(1, 1) d_b17(clk, b16, b17);
 wire [35:0] nlny17 = lny17[34:27] == 8'd0 ? 36'd0 : {~lny17[35], lny17[34:0]};
 wire [35:0] add1a = b17 ? barl17 : expx17;
 wire [35:0] add1b = b17 ? dl17 : nlny17;
 wire [35:0] sum1, sum2;
 f36_add u_add1(clk, add1a, add1b, sum1);
 f36_add u_add2(clk, barr17, dr17, sum2);
 wire [71:0] d21;
 lns_dly #(72, 4) d_d21(clk, {dl17, dr17}, d21);
 wire [35:0] dl21 = d21[71:36], dr21 = d21[35:0];

 // cycle 21 -> normal write registers (cycle 22, delayed to cycle 24)
 always @(posedge clk) begin
  wdl22 <= !b21 ? sum1 : s21 ? seed : fl21 ? dl21 : sum1;
  wdr22 <= fr21 ? dr21 : sum2;
 end

 // ---------------- loss capture: forward value of the SEED slot at backward ----------------
 reg [35:0] lossm [0:23];
 wire s3 = meta3[34];
 wire [4:0] c3 = meta3[28:24];
 always @(posedge clk) if (v3 && b3 && s3) lossm[c3] <= X0A;
 assign loss_rd = lossm[loss_ctx];

 // ---------------- sticky flags ----------------
 reg TQ10g0;
 always @(posedge clk) TQ10g0 <= g0t9;
 wire z_sat21 = sum1[34:0] == {8'd254, 27'h7ffffff};
 always @(posedge clk) begin
  if (rst || flag_clr) begin
   fwd_gate0 <= 1'b0; fwd_ovf <= 1'b0; bwd_gate0 <= 1'b0; bwd_ovf <= 1'b0;
  end else begin
   if (v10 && !b10 && e10 && g0f10) fwd_gate0 <= 1'b1;
   if (v16 && !b16 && e16 && oa16) fwd_ovf <= 1'b1;
   if (v21 && !b21 && e21 && z_sat21) fwd_ovf <= 1'b1;
   if (v10 && b10 && e10 && TQ10g0) bwd_gate0 <= 1'b1;
   if (v16 && b16 && e16 && !zg16 && (oa16 || (or16 && !g0t16))) bwd_ovf <= 1'b1;
  end
 end
endmodule
