// B1 on-chip training top (Claude, round 1): N_LANES barrel lanes x 24 contexts,
// forward + tape + reverse adjoint, cross-context / cross-lane gradient reduction,
// shift-only LNS AdamW, weight broadcast. Verilog-2005, zero `*` and `/`.
//
// Commands (start + cmd): 1 FWD, 2 BWD, 3 RED, 4 ADAM, 5 BCAST,
//   6 STEP = FWD, BWD, RED, ADAM, BCAST (one full training step, no host action),
//   7 TAIL = BWD, RED, ADAM, BCAST.
// Weights live in slots 0..nw-1 of every context; W/M/V/G are nw-entry RAMs.

module eml_lns_train_top #(parameter LOG2NL = 1, parameter NTB = 8) (
 input clk, input rst,
 input start, input [2:0] cmd, output busy, output [2:0] phase_o, output reg [15:0] step_t,
 // configuration (static while busy)
 input [11:0] cfg_len, input [6:0] cfg_nw, input [5:0] cfg_k1, input [5:0] cfg_k2,
 input [5:0] cfg_kwd, input cfg_wd_en, input signed [31:0] cfg_llr,
 input [35:0] cfg_eps, input [35:0] cfg_seed,
 // program memory
 input h_prog_we, input [10:0] h_prog_a, input [33:0] h_prog_d,
 // slot memory (idle only): write to one lane, read from one lane (valid 4 cycles after h_slot_re)
 input h_slot_we, input h_slot_re, input [3:0] h_lane, input [4:0] h_ctx, input [8:0] h_slot,
 input [35:0] h_slot_d, output reg [35:0] h_slot_q,
 // optimizer state (idle only): sel 0 W, 1 M, 2 V, 3 G (read only); read valid 2 cycles after address
 input h_st_we, input [1:0] h_st_sel, input [5:0] h_st_a, input [35:0] h_st_d, output [35:0] h_st_q,
 // captured per-context loss
 input [3:0] h_loss_lane, input [4:0] h_loss_ctx, output [35:0] h_loss_q,
 input flag_clr, output [3:0] flags);

 localparam NL = 1 << LOG2NL;
 localparam NLW = (NL << 5) + (NL << 2);                       // 36 * NL
 localparam NTR = (NL << 1) - 1;                               // heap nodes
 localparam TRW = (NTR << 5) + (NTR << 2);                     // 36 * NTR
 localparam TRL = ((NL - 1) << 5) + ((NL - 1) << 2);           // first leaf bit
 localparam P_IDLE = 3'd0, P_FWD = 3'd1, P_BWD = 3'd2, P_RED = 3'd3, P_ADAM = 3'd4, P_BC = 3'd5;

 // ---------------- program memory ----------------
 (* ram_style = "block" *) reg [33:0] prog [0:2047];
 reg [33:0] pq0, pq;
 reg [10:0] pc;
 always @(posedge clk) begin
  if (h_prog_we) prog[h_prog_a] <= h_prog_d;
  pq0 <= prog[pc];
  pq <= pq0;
 end

 // ---------------- sequencer ----------------
 reg [2:0] phase;
 reg [4:0] plan;            // remaining phases after the current one: {BC, ADAM, RED, BWD, FWD}
 reg issuing;
 reg [6:0] drain;
 reg [4:0] ctx;
 reg [14:0] base;
 reg [6:0] wi;              // reduce / adam / bcast element index
 reg [3:0] pro;             // adam prologue counter
 assign phase_o = phase;
 assign busy = phase != P_IDLE;
 wire [6:0] nwp = cfg_nw < 7'd8 ? 7'd8 : cfg_nw;
 wire [11:0] lenm1 = cfg_len - 12'd1;
 wire [14:0] last_base = {lenm1, 4'd0} + {1'b0, lenm1, 3'd0};      // 24*(len-1)

 function [2:0] first_phase(input [4:0] pl);
  begin
   first_phase = pl[0] ? P_FWD : pl[1] ? P_BWD : pl[2] ? P_RED : pl[3] ? P_ADAM : pl[4] ? P_BC : P_IDLE;
  end
 endfunction
 function [4:0] drop_first(input [4:0] pl);
  begin
   drop_first = pl[0] ? {pl[4:1], 1'b0} : pl[1] ? {pl[4:2], 2'b0} : pl[2] ? {pl[4:3], 3'b0} : pl[3] ? {pl[4], 4'b0} : 5'd0;
  end
 endfunction

 wire [4:0] cmd_plan = cmd == 3'd1 ? 5'b00001 : cmd == 3'd2 ? 5'b00010 : cmd == 3'd3 ? 5'b00100 :
                       cmd == 3'd4 ? 5'b01000 : cmd == 3'd5 ? 5'b10000 : cmd == 3'd6 ? 5'b11111 :
                       cmd == 3'd7 ? 5'b11110 : 5'b00000;
 reg [2:0] nphase;
 reg [4:0] nplan;
 always @* begin nphase = first_phase(plan); nplan = drop_first(plan); end

 // per-phase issue strobes (stage S, registered outputs feed the datapaths)
 reg iss_fb, iss_red, iss_adam, iss_bc;
 wire last_ctx = ctx == 5'd23;
 always @(posedge clk) begin
  iss_fb <= 1'b0; iss_red <= 1'b0; iss_adam <= 1'b0; iss_bc <= 1'b0;
  if (rst) begin
   phase <= P_IDLE; plan <= 5'd0; issuing <= 1'b0; step_t <= 16'd0;
  end else if (phase == P_IDLE) begin
   if (start && cmd_plan != 5'd0) begin
    phase <= first_phase(cmd_plan); plan <= drop_first(cmd_plan);
    issuing <= 1'b1; drain <= 7'd0; ctx <= 5'd0; wi <= 7'd0; pro <= 4'd0;
    pc <= cmd_plan[0] ? 11'd0 : lenm1[10:0];
    base <= cmd_plan[0] ? 15'd0 : last_base;
   end
  end else if (issuing) begin
   case (phase)
    P_FWD, P_BWD: begin
     iss_fb <= 1'b1;
     ctx <= last_ctx ? 5'd0 : ctx + 5'd1;
     if (last_ctx) begin
      if (phase == P_FWD ? pc == lenm1[10:0] : pc == 11'd0) issuing <= 1'b0;
      else begin
       pc <= phase == P_FWD ? pc + 11'd1 : pc - 11'd1;
       base <= phase == P_FWD ? base + 15'd24 : base - 15'd24;
      end
     end
    end
    P_RED, P_BC: begin
     if (phase == P_RED) iss_red <= 1'b1; else iss_bc <= 1'b1;
     if (wi == (phase == P_RED ? nwp : cfg_nw) - 7'd1) begin
      wi <= 7'd0;
      if (last_ctx) issuing <= 1'b0; else ctx <= ctx + 5'd1;
     end else wi <= wi + 7'd1;
    end
    P_ADAM: begin
     if (pro != 4'd4) pro <= pro + 4'd1;
     else begin
      iss_adam <= 1'b1;
      if (wi == cfg_nw - 7'd1) issuing <= 1'b0; else wi <= wi + 7'd1;
     end
     if (pro == 4'd0) step_t <= step_t + 16'd1;
    end
    default: issuing <= 1'b0;
   endcase
  end else begin
   drain <= drain + 7'd1;
   if (drain == 7'd72) begin
    phase <= nphase; plan <= nplan;
    issuing <= nphase != P_IDLE; drain <= 7'd0; ctx <= 5'd0; wi <= 7'd0; pro <= 4'd0;
    pc <= nphase == P_FWD ? 11'd0 : lenm1[10:0];
    base <= nphase == P_FWD ? 15'd0 : last_base;
   end
  end
 end

 // forward/backward issue bundle: counters are stage -2, instruction arrives at stage 0
 reg v_m1, v_0, b_m1, b_0;
 reg [4:0] c_m1, c_0;
 reg [14:0] t_m1, t_0;
 always @(posedge clk) begin
  v_m1 <= issuing && (phase == P_FWD || phase == P_BWD);
  b_m1 <= phase == P_BWD;
  c_m1 <= ctx; t_m1 <= base + {10'd0, ctx};
  v_0 <= v_m1; b_0 <= b_m1; c_0 <= c_m1; t_0 <= t_m1;
 end

 // ---------------- aux port driver (host, reduce, broadcast) ----------------
 // reduce / broadcast element index and context, stage S (issued at the cycle after the counters)
 reg [6:0] ri;
 reg [4:0] rc;
 always @(posedge clk) begin ri <= wi; rc <= ctx; end
 wire [8:0] a_slot = busy ? {2'b00, ri} : h_slot;
 wire [4:0] a_ctx = busy ? rc : h_ctx;
 wire [11:0] a_idx = {a_slot, 3'b000} + {1'b0, a_slot, 2'b00} + {8'd0, a_ctx[4:1]};
 // broadcast: W read (2 cycles) then lane write
 wire [11:0] bc_idx;
 wire bc_par, bc_v;
 lns_dly #(14, 2) d_bc(clk, {iss_bc, a_ctx[0], a_idx}, {bc_v, bc_par, bc_idx});
 wire [35:0] wq;            // W RAM read data
 wire aux_re = busy ? iss_red : h_slot_re;
 wire [11:0] aux_idx = bc_v ? bc_idx : a_idx;
 wire aux_par = bc_v ? bc_par : a_ctx[0];
 wire [35:0] aux_wd = bc_v ? wq : h_slot_d;

 // ---------------- lanes ----------------
 wire [NLW-1:0] lane_rd, lane_loss;
 wire [(NL<<2)-1:0] lane_flags;
 genvar l;
 generate for (l = 0; l < NL; l = l + 1) begin : lane
  wire awe = bc_v || (!busy && h_slot_we && h_lane == l);
  eml_bwd_lns_core #(NTB) core(clk, rst, v_0, b_0, pq, c_0, t_0, cfg_seed,
   aux_re, awe, aux_idx, aux_par, aux_wd, lane_rd[(l<<5)+(l<<2) +: 36],
   h_loss_ctx, lane_loss[(l<<5)+(l<<2) +: 36], flag_clr,
   lane_flags[(l<<2)], lane_flags[(l<<2)+1], lane_flags[(l<<2)+2], lane_flags[(l<<2)+3]);
 end endgenerate

 reg [3:0] fl_or;
 integer q;
 always @* begin
  fl_or = 4'd0;
  for (q = 0; q < NL; q = q + 1) fl_or = fl_or | lane_flags[(q<<2) +: 4];
 end
 assign flags = fl_or;           // {bwd_ovf, bwd_gate0, fwd_ovf, fwd_gate0}

 // host slot read: lane mux, valid 4 cycles after h_slot_re
 wire [3:0] hl3;
 lns_dly #(4, 3) d_hl(clk, h_lane, hl3);
 reg [35:0] hsq;
 integer u;
 always @* begin
  hsq = 36'd0;
  for (u = 0; u < NL; u = u + 1) if (hl3 == u) hsq = lane_rd[(u<<5)+(u<<2) +: 36];
 end
 always @(posedge clk) h_slot_q <= hsq;
 reg [35:0] hlq;
 integer uu;
 always @* begin
  hlq = 36'd0;
  for (uu = 0; uu < NL; uu = uu + 1) if (h_loss_lane == uu) hlq = lane_loss[(uu<<5)+(uu<<2) +: 36];
 end
 assign h_loss_q = hlq;

 // ---------------- cross-lane reduction tree (heap order, NL leaves) ----------------
 // leaves at cycle S+3, root at S+3+4*LOG2NL
 wire [TRW-1:0] tr;
 assign tr[TRW-1:TRL] = lane_rd;
 genvar k;
 generate for (k = 0; k < NL - 1; k = k + 1) begin : tree
  f36_add a(clk, tr[(((k<<1)+1)<<5)+(((k<<1)+1)<<2) +: 36], tr[(((k<<1)+2)<<5)+(((k<<1)+2)<<2) +: 36], tr[(k<<5)+(k<<2) +: 36]);
 end endgenerate
 wire [35:0] root = tr[35:0];
 localparam TR = 3 + (LOG2NL << 2);
 // reduce metadata: {valid, first(ctx==0), pad(i>=nw), i}
 wire red_pad = ri >= cfg_nw;
 wire [9:0] rmeta0 = {iss_red, rc == 5'd0, red_pad, ri};
 wire [9:0] rmetaT, rmetaW, rmetaTm2;
 lns_dly #(10, TR - 2) d_rm(clk, rmeta0, rmetaTm2);
 lns_dly #(10, 2) d_rm2(clk, rmetaTm2, rmetaT);
 lns_dly #(10, 4) d_rm3(clk, rmetaT, rmetaW);
 wire [35:0] root_d4;
 lns_dly #(36, 4) d_root(clk, root, root_d4);

 // ---------------- optimizer state RAMs ----------------
 // read port address
 wire [5:0] adam_a = ri[5:0];       // element issued this cycle (stage S)
 reg [5:0] st_ra;
 always @* begin
  case (phase)
   P_RED: st_ra = rmetaTm2[5:0];
   P_ADAM: st_ra = adam_a;
   P_BC: st_ra = ri[5:0];
   default: st_ra = h_st_a;
  endcase
 end
 reg [35:0] Wm [0:63], Mm [0:63], Vm [0:63], Gm [0:63];
 reg [35:0] wq0, wq1, mq0, mq1, vq0, vq1, gq0, gq1;
 assign wq = wq1;
 // adam output writes
 wire [6:0] am_meta9, am_meta21, am_meta55, a_in;
 lns_dly #(7, 2) d_ain(clk, {iss_adam, adam_a}, a_in);    // adam unit input stage
 lns_dly #(7, 9) d_a9(clk, a_in, am_meta9);
 lns_dly #(7, 12) d_a21(clk, am_meta9, am_meta21);
 lns_dly #(7, 34) d_a55(clk, am_meta21, am_meta55);
 wire [35:0] m_new, v_new, w_new;
 wire [35:0] gsum;
 f36_add a_g(clk, gq1, root, gsum);                       // reduce: G[i] + root, cycle T -> T+4
 wire g_we = rmetaW[9] && !rmetaW[7];
 wire [35:0] g_wd = rmetaW[8] ? root_d4 : gsum;
 always @(posedge clk) begin
  if (am_meta55[6]) Wm[am_meta55[5:0]] <= w_new;
  else if (!busy && h_st_we && h_st_sel == 2'd0) Wm[h_st_a] <= h_st_d;
  if (am_meta9[6]) Mm[am_meta9[5:0]] <= m_new;
  else if (!busy && h_st_we && h_st_sel == 2'd1) Mm[h_st_a] <= h_st_d;
  if (am_meta21[6]) Vm[am_meta21[5:0]] <= v_new;
  else if (!busy && h_st_we && h_st_sel == 2'd2) Vm[h_st_a] <= h_st_d;
  if (g_we) Gm[rmetaW[5:0]] <= g_wd;
  wq0 <= Wm[st_ra]; wq1 <= wq0;
  mq0 <= Mm[st_ra]; mq1 <= mq0;
  vq0 <= Vm[st_ra]; vq1 <= vq0;
  gq0 <= Gm[st_ra]; gq1 <= gq0;
 end
 reg [1:0] hsel1, hsel2;
 always @(posedge clk) begin hsel1 <= h_st_sel; hsel2 <= hsel1; end
 assign h_st_q = hsel2 == 2'd0 ? wq1 : hsel2 == 2'd1 ? mq1 : hsel2 == 2'd2 ? vq1 : gq1;

 // ---------------- bias-correction ROM and AdamW ----------------
 (* rom_style = "block" *) reg [63:0] bc_rom [0:4095];
 initial $readmemh("hardware/eml_training/b1_claude_lns_backward/bc_rom.hex", bc_rom);
 reg [63:0] bcq0, bcq;
 wire [11:0] bc_a = step_t > 16'd4096 ? 12'd4095 : step_t[11:0] - 12'd1;
 reg signed [33:0] Kr;
 reg signed [31:0] bc2h_r;
 always @(posedge clk) begin
  bcq0 <= bc_rom[bc_a]; bcq <= bcq0;
  if (phase == P_ADAM && pro == 4'd4 && issuing && wi == 7'd0) begin
   Kr <= $signed({{2{bcq[63]}}, bcq[63:32]}) + $signed({{2{cfg_llr[31]}}, cfg_llr});
   bc2h_r <= bcq[31:0];
  end
 end
 eml_shift_adamw u_adam(clk, gq1, mq1, vq1, wq1, cfg_k1, cfg_k2, cfg_kwd, cfg_wd_en,
  Kr, bc2h_r, cfg_eps, m_new, v_new, w_new);
endmodule
