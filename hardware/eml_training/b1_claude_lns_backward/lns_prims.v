// Signed-LNS / F36 primitives for the B1 backward EML core (Claude, round 1).
// Verilog-2005, no `*` or `/` operators anywhere. Bit-exact twin: lns_oracle.py.
//
// F36: [35] sign, [34:27] biased exponent (0 = zero, no subnormals), [26:0] fraction.
// LOG: signed Q8.24 log2 magnitude.

// ---------------------------------------------------------------------------
// F36 adder, latency 4. Round half up on magnitude (ties away), saturating.
// ---------------------------------------------------------------------------
module f36_add(input clk, input [35:0] a, input [35:0] b, output reg [35:0] s);
 // stage 1: order by magnitude
 wire sw = b[34:0] > a[34:0];
 wire [35:0] x = sw ? b : a;
 wire [35:0] y = sw ? a : b;
 reg s1, sub1, z1, z2;
 reg [7:0] e1, dd;
 reg [27:0] m1, m2;
 always @(posedge clk) begin
  s1 <= x[35];
  sub1 <= x[35] ^ y[35];
  e1 <= x[34:27];
  dd <= x[34:27] - y[34:27];
  m1 <= {1'b1, x[26:0]};
  m2 <= {1'b1, y[26:0]};
  z1 <= x[34:27] == 8'd0;
  z2 <= y[34:27] == 8'd0;
 end
 // stage 2: align with sticky, add/sub
 wire [30:0] t2 = {m2, 3'b000};
 wire [30:0] sh = dd >= 8'd31 ? 31'd0 : (t2 >> dd);
 wire [61:0] lost = dd >= 8'd31 ? 62'd0 : ({t2, 31'd0} >> dd);
 wire stk = |lost[30:0];
 wire [30:0] m2x = z2 ? 31'd0 : (dd >= 8'd31 ? 31'd1 : (sh | {30'd0, stk}));
 wire [31:0] m1x = {1'b0, m1, 3'b000};
 reg [31:0] S;
 reg s2, zz2;
 reg [7:0] e2;
 always @(posedge clk) begin
  S <= sub1 ? m1x - {1'b0, m2x} : m1x + {1'b0, m2x};
  s2 <= s1;
  e2 <= e1;
  zz2 <= z1;
 end
 // stage 3: leading-one detect and normalise to bit 30
 reg [5:0] lz;
 integer i;
 always @* begin
  lz = 6'd32;
  for (i = 0; i < 32; i = i + 1)
   if (S[i]) lz = 6'd31 - i[5:0];
 end
 reg [31:0] Sn;
 reg signed [9:0] En;
 reg s3, z3;
 always @(posedge clk) begin
  Sn <= lz == 6'd0 ? {1'b0, S[31:1]} : (S << (lz - 6'd1));
  En <= lz == 6'd0 ? $signed({2'b00, e2}) + 10'sd1 : $signed({2'b00, e2}) - $signed({4'd0, lz}) + 10'sd1;
  s3 <= s2;
  z3 <= zz2 || (S == 32'd0);
 end
 // stage 4: round, pack, saturate
 wire [28:0] mr = {1'b0, Sn[30:3]} + {28'd0, Sn[2]};
 wire cy = mr[28];
 wire [26:0] fr = cy ? mr[27:1] : mr[26:0];
 wire signed [9:0] Er = En + {9'd0, cy};
 always @(posedge clk) begin
  if (z3 || Er < 10'sd1) s <= 36'd0;
  else if (Er > 10'sd254) s <= {s3, 8'd254, 27'h7ffffff};
  else s <= {s3, Er[7:0], fr};
 end
endmodule

// ---------------------------------------------------------------------------
// Two independent log2 lookups sharing one dual-port 2048 x 46 ROM. Latency 6.
// out L = (E-127)<<24 + ((A' + floor(D*r/2^16)) >> 4); A', D from log_rom.hex.
// The slope*remainder product is a 16-term gated shift-add sum.
// ---------------------------------------------------------------------------
module lns_flog2x2(input clk,
 input [35:0] xa, output signed [31:0] la, output sa, output za,
 input [35:0] xb, output signed [31:0] lb, output sb, output zb);
 (* rom_style = "block" *) reg [45:0] rom [0:2047];
 initial $readmemh("hardware/eml_training/b1_claude_lns_backward/log_rom.hex", rom);
 reg [45:0] qa0, qa1, qb0, qb1;
 always @(posedge clk) begin
  qa0 <= rom[xa[26:16]]; qa1 <= qa0;
  qb0 <= rom[xb[26:16]]; qb1 <= qb0;
 end
 lns_log_tail ta(clk, qa1, xa, la, sa, za);
 lns_log_tail tb(clk, qb1, xb, lb, sb, zb);
endmodule

module lns_log_tail(input clk, input [45:0] q, input [35:0] x,
 output reg signed [31:0] L, output reg s, output reg z);
 reg [15:0] r1, r2;
 reg [7:0] e1, e2, e3, e4;
 reg [3:0] sz;
 reg [3:0] zz;
 always @(posedge clk) begin
  r1 <= x[15:0]; r2 <= r1;
  e1 <= x[34:27]; e2 <= e1; e3 <= e2; e4 <= e3;
  sz <= {sz[2:0], x[35]};
  zz <= {zz[2:0], x[34:27] == 8'd0};
 end
 wire [17:0] D = q[17:0];
 reg [27:0] A3, A4;
 reg [33:0] p0, p1, p2, p3, s01, s23;
 function [33:0] grp4(input [17:0] d, input [3:0] rb, input [4:0] base);
  begin
   grp4 = ({34{rb[0]}} & ({16'd0, d} << base)) + ({34{rb[1]}} & ({16'd0, d} << (base + 1)))
        + ({34{rb[2]}} & ({16'd0, d} << (base + 2))) + ({34{rb[3]}} & ({16'd0, d} << (base + 3)));
  end
 endfunction
 always @(posedge clk) begin
  // stage 3: four 4-term groups
  p0 <= grp4(D, r2[3:0], 5'd0);
  p1 <= grp4(D, r2[7:4], 5'd4);
  p2 <= grp4(D, r2[11:8], 5'd8);
  p3 <= grp4(D, r2[15:12], 5'd12);
  A3 <= q[45:18];
  // stage 4
  s01 <= p0 + p1; s23 <= p2 + p3; A4 <= A3;
 end
 wire [33:0] prod = s01 + s23;
 wire [28:0] T = {1'b0, A4} + {11'd0, prod[33:16]};
 reg [24:0] frac;
 reg [7:0] e5;
 reg s5, z5;
 wire [32:0] Lw = {1'b0, e5, 24'd0} - {1'b0, 8'd127, 24'd0} + {8'd0, frac};
 always @(posedge clk) begin
  frac <= T[28:4];               // stage 5
  e5 <= e4; s5 <= sz[3]; z5 <= zz[3];
  L <= (!Lw[32] && Lw[31]) ? 32'h7fffffff : Lw[31:0];   // stage 6, saturate at 2^31-1
  s <= s5; z <= z5;
 end
endmodule

// ---------------------------------------------------------------------------
// Two independent 2^x lookups sharing one dual-port 2048 x 50 ROM. Latency 6.
// Input LOG word is 36-bit signed Q12.24. Output F36 (positive), ovf/udf flags.
// ---------------------------------------------------------------------------
module lns_fexp2x2(input clk,
 input signed [35:0] la, output [35:0] ya, output oa, output ua,
 input signed [35:0] lb, output [35:0] yb, output ob, output ub);
 (* rom_style = "block" *) reg [49:0] rom [0:2047];
 initial $readmemh("hardware/eml_training/b1_claude_lns_backward/exp_rom.hex", rom);
 reg [49:0] qa0, qa1, qb0, qb1;
 always @(posedge clk) begin
  qa0 <= rom[la[23:13]]; qa1 <= qa0;
  qb0 <= rom[lb[23:13]]; qb1 <= qb0;
 end
 lns_exp_tail ta(clk, qa1, la, ya, oa, ua);
 lns_exp_tail tb(clk, qb1, lb, yb, ob, ub);
endmodule

module lns_exp_tail(input clk, input [49:0] q, input signed [35:0] l,
 output reg [35:0] y, output reg ovf, output reg udf);
 reg [12:0] r1, r2;
 reg signed [11:0] n1, n2, n3, n4, n5;
 always @(posedge clk) begin
  r1 <= l[12:0]; r2 <= r1;
  n1 <= l[35:24]; n2 <= n1; n3 <= n2; n4 <= n3; n5 <= n4;
 end
 wire [19:0] D = q[19:0];
 reg [29:0] A3, A4;
 reg [32:0] p0, p1, p2, p3, s01, s23;
 function [32:0] grp(input [19:0] d, input [3:0] rb, input [3:0] base);
  begin
   grp = ({33{rb[0]}} & ({13'd0, d} << base)) + ({33{rb[1]}} & ({13'd0, d} << (base + 1)))
       + ({33{rb[2]}} & ({13'd0, d} << (base + 2))) + ({33{rb[3]}} & ({13'd0, d} << (base + 3)));
  end
 endfunction
 always @(posedge clk) begin
  p0 <= grp(D, r2[3:0], 4'd0);
  p1 <= grp(D, r2[7:4], 4'd4);
  p2 <= grp(D, r2[11:8], 4'd8);
  p3 <= {33{r2[12]}} & ({13'd0, D} << 12);
  A3 <= q[49:20];
  s01 <= p0 + p1; s23 <= p2 + p3; A4 <= A3;
 end
 wire [32:0] prod = s01 + s23;
 wire [30:0] T = {1'b0, A4} + {11'd0, prod[32:13]};
 reg [26:0] F5;
 always @(posedge clk) F5 <= T[30] ? 27'h7ffffff : T[29:3];     // stage 5 (clamp)
 wire signed [12:0] E = {n5[11], n5} + 13'sd127;
 always @(posedge clk) begin                                        // stage 6
  ovf <= E > 13'sd254;
  udf <= E < 13'sd1;
  if (E > 13'sd254) y <= {1'b0, 8'd254, 27'h7ffffff};
  else if (E < 13'sd1) y <= 36'd0;
  else y <= {1'b0, E[7:0], F5};
 end
endmodule

// ---------------------------------------------------------------------------
// Signed fixed point (units 2^-26, 34 bits) to F36, round half up. Latency 2.
// ---------------------------------------------------------------------------
module lns_fix26_to_f36(input clk, input signed [33:0] q, output reg [35:0] y);
 wire [33:0] m = q[33] ? -q : q;
 reg [5:0] p;
 integer i;
 always @* begin
  p = 6'd63;
  for (i = 0; i < 34; i = i + 1)
   if (m[i]) p = i[5:0];
 end
 reg [33:0] m1;
 reg [5:0] p1;
 reg s1, z1;
 always @(posedge clk) begin
  m1 <= m; p1 <= p; s1 <= q[33]; z1 <= m == 34'd0;
 end
 // p1 in 0..33: sh = p1 - 27
 wire [33:0] t = p1 > 6'd27 ? (m1 >> (p1 - 6'd28)) : 34'd0;    // keep one extra bit
 wire [28:0] up = t[29:0] + 30'd1 >> 1;
 wire [28:0] mant = p1 > 6'd27 ? up : (m1[28:0] << (6'd27 - p1));
 wire cy = mant[28];
 wire [7:0] E = 8'd101 + {2'b00, p1} + {7'd0, cy};
 wire [26:0] F = cy ? mant[27:1] : mant[26:0];
 always @(posedge clk) y <= z1 ? 36'd0 : {s1, E, F};
endmodule

// ---------------------------------------------------------------------------
// F36 times 2^-k (exponent decrement with flush to zero); combinational.
// ---------------------------------------------------------------------------
module f36_shr(input [35:0] x, input [5:0] k, output [35:0] y);
 wire [8:0] e = {1'b0, x[34:27]} - {3'd0, k};
 assign y = (x[34:27] == 8'd0 || e[8] || e == 9'd0) ? 36'd0 : {x[35], e[7:0], x[26:0]};
endmodule
