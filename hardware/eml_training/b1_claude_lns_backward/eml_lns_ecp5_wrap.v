// Thin serial I/O pin-wrapper for out-of-context ECP5-85F CABGA381 place-and-route timing closure.
// Preserves the entire eml_lns_train_top (LOG2NL=0, NTB=1) datapath without trimming any logic.
module eml_lns_ecp5_wrap (
 input clk, input rst, input ser_in, output reg ser_out
);
 reg [303:0] in_sr;
 always @(posedge clk) in_sr <= {in_sr[302:0], ser_in};

 wire busy;
 wire [2:0] phase_o;
 wire [15:0] step_t;
 wire [35:0] h_slot_q, h_st_q, h_loss_q;
 wire [3:0] flags;

 eml_lns_train_top #(.LOG2NL(0), .NTB(1)) u_top (
  .clk(clk), .rst(rst),
  .start(in_sr[0]), .cmd(in_sr[3:1]), .busy(busy), .phase_o(phase_o), .step_t(step_t),
  .cfg_len(in_sr[15:4]), .cfg_nw(in_sr[22:16]), .cfg_k1(in_sr[28:23]), .cfg_k2(in_sr[34:29]),
  .cfg_kwd(in_sr[40:35]), .cfg_wd_en(in_sr[41]), .cfg_llr(in_sr[73:42]),
  .cfg_eps(in_sr[109:74]), .cfg_seed(in_sr[145:110]),
  .h_prog_we(in_sr[146]), .h_prog_a(in_sr[157:147]), .h_prog_d(in_sr[191:158]),
  .h_slot_we(in_sr[192]), .h_slot_re(in_sr[193]), .h_lane(in_sr[197:194]),
  .h_ctx(in_sr[202:198]), .h_slot(in_sr[211:203]), .h_slot_d(in_sr[247:212]), .h_slot_q(h_slot_q),
  .h_st_we(in_sr[248]), .h_st_sel(in_sr[250:249]), .h_st_a(in_sr[256:251]),
  .h_st_d(in_sr[292:257]), .h_st_q(h_st_q),
  .h_loss_lane(in_sr[296:293]), .h_loss_ctx(in_sr[301:297]), .h_loss_q(h_loss_q),
  .flag_clr(in_sr[302]), .flags(flags)
 );

 always @(posedge clk) ser_out <= ^{busy, phase_o, step_t, h_slot_q, h_st_q, h_loss_q, flags};
endmodule
