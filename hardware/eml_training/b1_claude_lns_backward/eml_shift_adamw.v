// Multiplier-free shift / LNS AdamW unit (Claude, B1 round 1). Verilog-2005,
// zero `*` and `/`. Bit-exact twin: lns_oracle.Machine.adamw. One weight per
// cycle (CPI 1), fully pipelined, no feedback between weights.
//
//   m' = m + (g - m) >> k1                   beta1 = 1 - 2^-k1 (exponent decrement)
//   v' = v + (g^2 - v) >> k2                 g^2 = 2^(2 log2|g|) (1-bit left shift in LOG)
//   s  = 2^((log2 v' >>> 1) + bc2h)          sqrt(v'/(1-beta2^t)) (arithmetic right shift)
//   den = s + eps
//   step = sign(m') 2^(log2|m'| + bc1 + log2 lr - log2 den)
//   w' = (w - w >> kwd) - step               decoupled weight decay lr*wd = 2^-kwd
// bc1 = -log2(1-beta1^t), bc2h = -0.5 log2(1-beta2^t) come from the step-indexed ROM in the
// top level; K = bc1 + log2(lr) is formed once per step.
//
// Timing (cycle 0 = g, m, v, w at the inputs): m' at 9, v' at 21, w' at 55.

module eml_shift_adamw(input clk,
 input [35:0] g, input [35:0] m, input [35:0] v, input [35:0] w,
 input [5:0] k1, input [5:0] k2, input [5:0] kwd, input wd_en,
 input signed [33:0] K, input signed [31:0] bc2h, input [35:0] eps,
 output [35:0] m_new, output [35:0] v_new, output [35:0] w_new);

 // m' = m + ((g - m) >> k1)
 wire [35:0] nm = m[34:27] == 8'd0 ? 36'd0 : {~m[35], m[34:0]};
 wire [35:0] d1;
 f36_add a_d1(clk, g, nm, d1);                                  // 0 -> 4
 wire [35:0] d1s;
 f36_shr s_d1(d1, k1, d1s);
 reg [35:0] d1s5;
 always @(posedge clk) d1s5 <= d1s;                             // 5
 wire [35:0] m5;
 lns_dly #(36, 5) dm5(clk, m, m5);
 f36_add a_m(clk, m5, d1s5, m_new);                             // 5 -> 9

 // g^2 via LOG doubling
 wire signed [31:0] Lg6, Lv27;
 wire sg6, zg6, sv27, zv27;
 wire [35:0] v2;
 lns_flog2x2 u_log1(clk, g, Lg6, sg6, zg6, v2, Lv27, sv27, zv27);   // g: 0->6 ; v': 21->27
 wire [35:0] g2_12, sq34;
 wire o1, u1, o2, u2;
 reg signed [35:0] sqarg28;
 lns_fexp2x2 u_exp1(clk, $signed({{3{Lg6[31]}}, Lg6, 1'b0}), g2_12, o1, u1, sqarg28, sq34, o2, u2);  // 6->12 ; 28->34
 wire zg12;
 lns_dly #(1, 6) dz12(clk, zg6, zg12);
 wire [35:0] g2m = zg12 ? 36'd0 : g2_12;
 wire [35:0] v12;
 lns_dly #(36, 12) dv12(clk, v, v12);
 wire [35:0] nv12 = v12[34:27] == 8'd0 ? 36'd0 : {~v12[35], v12[34:0]};
 wire [35:0] d2;
 f36_add a_d2(clk, g2m, nv12, d2);                              // 12 -> 16
 wire [35:0] d2s;
 f36_shr s_d2(d2, k2, d2s);
 reg [35:0] d2s17;
 always @(posedge clk) d2s17 <= d2s;                            // 17
 wire [35:0] v17;
 lns_dly #(36, 5) dv17(clk, v12, v17);
 f36_add a_v(clk, v17, d2s17, v2);                              // 17 -> 21
 assign v_new = v2;

 // den = sqrt(v'/(1-b2^t)) + eps
 always @(posedge clk) sqarg28 <= $signed({{5{Lv27[31]}}, Lv27[31:1]}) + $signed({{4{bc2h[31]}}, bc2h});   // 28
 wire zv34;
 lns_dly #(1, 7) dzv(clk, zv27, zv34);
 wire [35:0] sqm = zv34 ? 36'd0 : sq34;
 wire [35:0] den38;
 f36_add a_den(clk, sqm, eps, den38);                           // 34 -> 38

 // log2 den (38 -> 44), log2 |m'| (9 -> 15)
 wire signed [31:0] Lden44, Lm15;
 wire sd44, zd44, sm15, zm15;
 lns_flog2x2 u_log2(clk, den38, Lden44, sd44, zd44, m_new, Lm15, sm15, zm15);
 wire [33:0] lm44;
 lns_dly #(34, 29) dlm(clk, {sm15, zm15, Lm15}, lm44);
 wire sm44 = lm44[33], zm44 = lm44[32];
 wire signed [31:0] Lm44 = lm44[31:0];
 reg signed [35:0] arg45;
 always @(posedge clk) arg45 <= $signed({{4{Lm44[31]}}, Lm44}) + $signed({{2{K[33]}}, K}) - $signed({{4{Lden44[31]}}, Lden44});   // 45
 wire [35:0] st51, unused51;
 wire o3, u3, o4, u4;
 lns_fexp2x2 u_exp2(clk, arg45, st51, o3, u3, 36'sd0, unused51, o4, u4);   // 45 -> 51
 wire [1:0] sz51;
 lns_dly #(2, 7) dsz(clk, {sm44, zm44}, sz51);
 wire [35:0] stepn = (sz51[0] || st51 == 36'd0) ? 36'd0 : {~sz51[1], st51[34:0]};   // -step

 // decoupled weight decay (0 -> 5), then w' = wd - step (51 -> 55)
 wire [35:0] ws;
 f36_shr s_w(w, kwd, ws);
 reg [35:0] nws1;
 always @(posedge clk) nws1 <= ws[34:27] == 8'd0 ? 36'd0 : {~ws[35], ws[34:0]};   // 1
 wire [35:0] w1, wd5, w5;
 lns_dly #(36, 1) dw1(clk, w, w1);
 f36_add a_wd(clk, w1, nws1, wd5);                              // 1 -> 5
 lns_dly #(36, 4) dw5(clk, w1, w5);
 wire [35:0] wsel = wd_en ? wd5 : w5;
 wire [35:0] wd51;
 lns_dly #(36, 46) dwd(clk, wsel, wd51);
 f36_add a_w(clk, wd51, stepn, w_new);                          // 51 -> 55
endmodule
