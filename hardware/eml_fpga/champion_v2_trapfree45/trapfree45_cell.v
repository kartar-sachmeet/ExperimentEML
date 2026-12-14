// trapfree45_cell.v -- eml(a, b) = exp(a) - ln(b) on 45-bit words
// Word: [44] sign, [43:36] excess-127 exponent (0 = zero), [35:0] fraction.
// Verilog-2005, no '*' operator: every product is an explicit sum of shifted
// partial products, split so that one stage adds at most 13 of them.
// 19 register stages from the a/b input registers to result/flags.
// Bit-exact reference: model45.py (exp_part, ln_part, eml45).

module eml45_cell(input clk, input [44:0] a, b,
                  output reg [44:0] result, output reg gate0, overflow, underflow);

// ---------------------------------------------------------------- ROMs
reg [55:0] nltab [0:255];   // round(k ln2 2^48)
reg [46:0] t1tab [0:1023];  // round(exp(i/1024 - 1/2) 2^46)
reg [46:0] t2tab [0:1023];  // round((exp(j 2^-20) - 1) 2^56)
reg [67:0] rom1  [0:255];   // {C1[10:0], L1[56:0] signed, Q.56}
reg [71:0] rom2  [0:511];   // {D2[13:0] signed, L2[57:0] signed, Q.64}
initial begin
 $readmemh("hardware/eml_fpga/champion_v2_trapfree45/nl.hex",   nltab);
 $readmemh("hardware/eml_fpga/champion_v2_trapfree45/t1.hex",   t1tab);
 $readmemh("hardware/eml_fpga/champion_v2_trapfree45/t2.hex",   t2tab);
 $readmemh("hardware/eml_fpga/champion_v2_trapfree45/rom1.hex", rom1);
 $readmemh("hardware/eml_fpga/champion_v2_trapfree45/rom2.hex", rom2);
end

// ---------------------------------------------------------------- shift-add products
function [43:0] mul38x6;  input [37:0] x; input [5:0]  y; integer i;
 begin mul38x6 = 0;  for (i = 0; i < 6;  i = i + 1) if (y[i]) mul38x6  = mul38x6  + ({6'd0, x} << i); end endfunction
function [42:0] mul38x5;  input [37:0] x; input [4:0]  y; integer i;
 begin mul38x5 = 0;  for (i = 0; i < 5;  i = i + 1) if (y[i]) mul38x5  = mul38x5  + ({5'd0, x} << i); end endfunction
function [19:0] mul10x10; input [9:0]  x; input [9:0]  y; integer i;
 begin mul10x10 = 0; for (i = 0; i < 10; i = i + 1) if (y[i]) mul10x10 = mul10x10 + ({10'd0, x} << i); end endfunction
function [30:0] mul21x10; input [20:0] x; input [9:0]  y; integer i;
 begin mul21x10 = 0; for (i = 0; i < 10; i = i + 1) if (y[i]) mul21x10 = mul21x10 + ({10'd0, x} << i); end endfunction
function [49:0] mul37x13; input [36:0] x; input [12:0] y; integer i;
 begin mul37x13 = 0; for (i = 0; i < 13; i = i + 1) if (y[i]) mul37x13 = mul37x13 + ({13'd0, x} << i); end endfunction
function [48:0] mul37x12; input [36:0] x; input [11:0] y; integer i;
 begin mul37x12 = 0; for (i = 0; i < 12; i = i + 1) if (y[i]) mul37x12 = mul37x12 + ({12'd0, x} << i); end endfunction
// two's-complement products mod 2^W: x is pre-sign-extended to W bits and the
// multiplier's sign bit enters with negative weight.
function [54:0] smul_lo;  input [54:0] x; input [13:0] y; integer i;          // y[6:0]
 begin smul_lo = 0;  for (i = 0; i < 7;  i = i + 1) if (y[i]) smul_lo = smul_lo + (x << i); end endfunction
function [54:0] smul_hi;  input [54:0] x; input [13:0] y; integer i;          // y[12:7] - y[13] 2^13
 begin smul_hi = 0;  for (i = 7; i < 13; i = i + 1) if (y[i]) smul_hi = smul_hi + (x << i);
       if (y[13]) smul_hi = smul_hi - (x << 13); end endfunction
function [55:0] ssq_part; input [55:0] x; input [27:0] y; input integer lo, hi; integer i;
 begin ssq_part = 0;
  for (i = 0; i < 28; i = i + 1)
   if (i >= lo && i <= hi && y[i]) ssq_part = (i == 27) ? ssq_part - (x << 27) : ssq_part + (x << i);
 end endfunction
function [29:0] ssq15;    input [29:0] x; input [14:0] y; integer i;
 begin ssq15 = 0; for (i = 0; i < 14; i = i + 1) if (y[i]) ssq15 = ssq15 + (x << i);
       if (y[14]) ssq15 = ssq15 - (x << 14); end endfunction
function [43:0] h2xh;     input [43:0] x; input [14:0] y; integer i;          // unsigned h2 x signed H
 begin h2xh = 0; for (i = 0; i < 14; i = i + 1) if (y[i]) h2xh = h2xh + (x << i);
       if (y[14]) h2xh = h2xh - (x << 14); end endfunction
// Balanced 7-stage binary-search CLZ (replaces 90-step linear priority chain)
function [6:0] msb90; input [89:0] v; reg [127:0] u;
 begin
  u = {38'd0, v};
  msb90[6] = |u[127:64]; if (msb90[6]) u = u >> 64;
  msb90[5] = |u[63:32];  if (msb90[5]) u = u >> 32;
  msb90[4] = |u[31:16];  if (msb90[4]) u = u >> 16;
  msb90[3] = |u[15:8];   if (msb90[3]) u = u >> 8;
  msb90[2] = |u[7:4];    if (msb90[2]) u = u >> 4;
  msb90[1] = |u[3:2];    if (msb90[1]) u = u >> 2;
  msb90[0] = u[1];
 end endfunction

// ================================================================= EXP path
// S1: unpack a, fixed |a| in Q.48 (55 bits; |a| < 128)
wire        sa = a[44];
wire [7:0]  ea = a[43:36];
wire [36:0] ma = {1'b1, a[35:0]};
wire        abig = ea >= 8'd134;
wire [54:0] xl = {18'd0, ma} << (ea - 8'd115);
wire [7:0]  rsh = 8'd115 - ea;
wire [54:0] xr = rsh >= 8'd55 ? 55'd0 : ({18'd0, ma} >> rsh);
reg  [54:0] x1; reg sa1, big1;
always @(posedge clk) begin
 x1  <= (ea == 8'd0 || abig) ? 55'd0 : (ea >= 8'd115 ? xl : xr);
 sa1 <= sa; big1 <= abig;
end
// S2: n_abs = round(|a|_Q.6 x 1477 / 2^10)
wire [12:0] xh = x1[54:42];
wire [25:0] tq = ({13'd0, xh} << 10) + ({13'd0, xh} << 9) + ({13'd0, xh} << 2) + {13'd0, xh} - ({13'd0, xh} << 6);
reg  [7:0]  nabs2; reg [54:0] x2; reg sa2, big2;
always @(posedge clk) begin nabs2 <= (tq + 26'd32768) >> 16; x2 <= x1; sa2 <= sa1; big2 <= big1; end
// S3: n ln2 from ROM
reg [55:0] nlx3; reg [54:0] x3; reg [7:0] nabs3; reg sa3, big3;
always @(posedge clk) begin nlx3 <= nltab[nabs2]; x3 <= x2; nabs3 <= nabs2; sa3 <= sa2; big3 <= big2; end
// S4: r = a - n ln2 (Q.48, |r| < 0.39); v = r + 1/2 in [0, 1)
wire [56:0] rr = sa3 ? ({1'b0, nlx3} - {2'b0, x3}) : ({2'b0, x3} - {1'b0, nlx3});
reg  [47:0] v4; reg [9:0] n4; reg sa4, big4;
always @(posedge clk) begin
 v4 <= {~rr[47], rr[46:0]};
 n4 <= sa3 ? -{2'b0, nabs3} : {2'b0, nabs3};
 sa4 <= sa3; big4 <= big3;
end
// S5: table reads; sigma = low 28 bits (Q.48, < 2^-20)
reg [46:0] t1_5, t2_5; reg [27:0] sig5; reg [9:0] n5; reg sa5, big5;
always @(posedge clk) begin
 t1_5 <= t1tab[v4[47:38]]; t2_5 <= t2tab[v4[37:28]]; sig5 <= v4[27:0];
 n5 <= n4; sa5 <= sa4; big5 <= big4;
end
// S6: sigma^2/2 and tau*sigma partial products
reg [14:0] sq6; reg [30:0] tsa6, tsb6; reg [46:0] t1_6, t2_6; reg [27:0] sig6; reg [9:0] n6; reg sa6, big6;
always @(posedge clk) begin
 sq6  <= mul10x10(sig5[27:18], sig5[27:18]) >> 5;
 tsa6 <= mul21x10(t2_5[46:26], sig5[27:18]);
 tsb6 <= mul21x10(t2_5[46:26], sig5[17:8]);
 t1_6 <= t1_5; t2_6 <= t2_5; sig6 <= sig5; n6 <= n5; sa6 <= sa5; big6 <= big5;
end
// S7: W partial sums (Q.56)
reg [47:0] wp7; reg [26:0] ts7; reg [46:0] t1_7; reg [9:0] n7; reg sa7, big7;
wire [40:0] tsum = ({10'd0, tsa6} << 10) + {10'd0, tsb6};
always @(posedge clk) begin
 wp7 <= {1'b0, t2_6} + {12'd0, sig6, 8'd0} + {33'd0, sq6};
 ts7 <= tsum >> 14;
 t1_7 <= t1_6; n7 <= n6; sa7 <= sa6; big7 <= big6;
end
// S8: W = exp(rho) - 1 in Q.56
reg [47:0] w8; reg [46:0] t1_8; reg [9:0] n8; reg sa8, big8;
always @(posedge clk) begin w8 <= wp7 + {21'd0, ts7}; t1_8 <= t1_7; n8 <= n7; sa8 <= sa7; big8 <= big7; end
// S9: T1 x W partial products (37 x 37 split 13/12/12)
reg [49:0] pa9; reg [48:0] pb9, pc9; reg [46:0] t1_9; reg [9:0] n9; reg sa9, big9;
always @(posedge clk) begin
 pa9 <= mul37x13(t1_8[46:10], w8[46:34]);
 pb9 <= mul37x12(t1_8[46:10], w8[33:22]);
 pc9 <= mul37x12(t1_8[46:10], w8[21:10]);
 t1_9 <= t1_8; n9 <= n8; sa9 <= sa8; big9 <= big8;
end
// S10: E mantissa = T1 + T1 W (Q.46)
wire [83:0] esum = ({37'd0, t1_9} << 36) + ({34'd0, pa9} << 24) + ({35'd0, pb9} << 12) + {35'd0, pc9};
reg [46:0] em10; reg [9:0] n10; reg sa10, big10;
always @(posedge clk) begin em10 <= esum[82:36]; n10 <= n9; sa10 <= sa9; big10 <= big9; end
// S11: normalise E to [2^46, 2^47)
reg [46:0] me11; reg [9:0] ee11; reg ezero11, eover11;
always @(posedge clk) begin
 me11 <= em10[46] ? em10 : {em10[45:0], 1'b0};
 ee11 <= em10[46] ? n10 : n10 - 10'd1;
 ezero11 <= big10 & sa10; eover11 <= big10 & ~sa10;
end

// ================================================================= LN path
// S1: unpack b; y in [0.75, 1.5) as Q.37; step-1 index round(256 y) - 192
wire        sb = b[44];
wire [7:0]  eb0 = b[43:36];
wire        bdom = sb | (eb0 == 8'd0);
wire [7:0]  eb = eb0 == 8'd0 ? 8'd1 : eb0;
wire [35:0] fb = eb0 == 8'd0 ? 36'd0 : b[35:0];
wire        hi = fb[35];
wire [37:0] yq = hi ? {2'b01, fb} : {1'b1, fb, 1'b0};
wire [9:0]  idx1 = ({yq[37:28]} + 10'd1) >> 1;
reg  [37:0] y1; reg [9:0] ep1; reg [7:0] a1_1; reg dom1, lz1;
always @(posedge clk) begin
 y1 <= yq;
 ep1 <= {2'b0, eb} - 10'd127 + {9'd0, hi};
 a1_1 <= idx1 - 10'd192;
 dom1 <= bdom;
 lz1 <= (eb0 == 8'd127) & (b[35:0] == 36'd0);   // |b| == 1: ln|b| == 0
end
// S2: step-1 ROM and E' ln2
wire [9:0] epabs = ep1[9] ? -ep1 : ep1;
reg [67:0] r1q2; reg [55:0] nll2; reg [37:0] y2; reg epneg2, dom2, lz2;
always @(posedge clk) begin
 r1q2 <= rom1[a1_1]; nll2 <= nltab[epabs[7:0]];
 y2 <= y1; epneg2 <= ep1[9]; dom2 <= dom1; lz2 <= lz1;
end
// S3: y x C1 partial products; signed E' ln2 in Q.80
reg [43:0] pya3; reg [42:0] pyb3; reg [56:0] l1_3; reg [88:0] nls3; reg dom3, lz3;
always @(posedge clk) begin
 pya3 <= mul38x6(y2, r1q2[67:62]);
 pyb3 <= mul38x5(y2, r1q2[61:57]);
 l1_3 <= r1q2[56:0];
 nls3 <= epneg2 ? -{1'b0, nll2, 32'd0} : {1'b0, nll2, 32'd0};
 dom3 <= dom2; lz3 <= lz2;
end
// S4: R1 = y C1 - 2^47 (Q.47, signed)
wire [49:0] ycp = ({6'd0, pya3} << 5) + {7'd0, pyb3};
reg [40:0] r1_4; reg [56:0] l1_4; reg [88:0] nls4; reg dom4, lz4;
// y C1 - 2^47 taken mod 2^41: 2^47 = 0 mod 2^41 and |R1| < 2^39
always @(posedge clk) begin r1_4 <= ycp[40:0]; l1_4 <= l1_3; nls4 <= nls3; dom4 <= dom3; lz4 <= lz3; end
// S5: step-2 ROM at round(r1 2^16)
wire signed [40:0] r1s = r1_4;
wire signed [10:0] ix2 = (r1s >>> 30) + 11'sd1;
wire [8:0] idx2 = ix2[9:1];
reg [71:0] r2q5; reg [40:0] r1_5; reg [56:0] l1_5; reg [88:0] nls5; reg dom5, lz5;
always @(posedge clk) begin r2q5 <= rom2[idx2]; r1_5 <= r1_4; l1_5 <= l1_4; nls5 <= nls4; dom5 <= dom4; lz5 <= lz4; end
// S6: R1 x D2 partial products (signed, mod 2^55)
wire [54:0] r1x = {{14{r1_5[40]}}, r1_5};
reg [54:0] pda6, pdb6; reg [40:0] r1_6; reg [13:0] d2_6; reg [57:0] l2_6; reg [56:0] l1_6; reg [88:0] nls6; reg dom6, lz6;
always @(posedge clk) begin
 pda6 <= smul_lo(r1x, r2q5[71:58]); pdb6 <= smul_hi(r1x, r2q5[71:58]);
 r1_6 <= r1_5; d2_6 <= r2q5[71:58]; l2_6 <= r2q5[57:0]; l1_6 <= l1_5; nls6 <= nls5; dom6 <= dom5; lz6 <= lz5;
end
// S7: R1 D2
reg [54:0] rd7; reg [40:0] r1_7; reg [13:0] d2_7; reg [57:0] l2_7; reg [56:0] l1_7; reg [88:0] nls7; reg dom7, lz7;
always @(posedge clk) begin rd7 <= pda6 + pdb6; r1_7 <= r1_6; d2_7 <= d2_6; l2_7 <= l2_6; l1_7 <= l1_6; nls7 <= nls6; dom7 <= dom6; lz7 <= lz6; end
// S8: R2 = R1 2^20 - D2 2^47 - R1 D2 (Q.67, |r2| < 2^-16.9)
wire [63:0] r2w = {{3{r1_7[40]}}, r1_7, 20'd0} - {{3{d2_7[13]}}, d2_7, 47'd0} - {{9{rd7[54]}}, rd7};
reg [51:0] r2_8; reg [57:0] l2_8; reg [56:0] l1_8; reg [88:0] nls8; reg dom8, lz8;
always @(posedge clk) begin r2_8 <= r2w[51:0]; l2_8 <= l2_7; l1_8 <= l1_7; nls8 <= nls7; dom8 <= dom7; lz8 <= lz7; end
// S9: r2^2 partial products (rt = R2 >>> 24) and H^2 (H = R2 >>> 37)
wire [27:0] rt = r2_8[51:24];
wire [55:0] rtx = {{28{rt[27]}}, rt};
wire [14:0] hh = r2_8[51:37];
reg [55:0] sqa9, sqb9, sqc9; reg [29:0] h2_9; reg [14:0] h_9; reg [51:0] r2_9; reg [57:0] l2_9; reg [56:0] l1_9; reg [88:0] nls9; reg dom9, lz9;
always @(posedge clk) begin
 sqa9 <= ssq_part(rtx, rt, 0, 8); sqb9 <= ssq_part(rtx, rt, 9, 17); sqc9 <= ssq_part(rtx, rt, 18, 27);
 h2_9 <= ssq15({{15{hh[14]}}, hh}, hh); h_9 <= hh;
 r2_9 <= r2_8; l2_9 <= l2_8; l1_9 <= l1_8; nls9 <= nls8; dom9 <= dom8; lz9 <= lz8;
end
// S10: r2^2 and H^3
reg [55:0] sq10; reg [43:0] h3_10; reg [51:0] r2_10; reg [57:0] l2_10; reg [56:0] l1_10; reg [88:0] nls10; reg dom10, lz10;
always @(posedge clk) begin
 sq10 <= sqa9 + sqb9 + sqc9;
 h3_10 <= h2xh({14'd0, h2_9}, h_9);
 r2_10 <= r2_9; l2_10 <= l2_9; l1_10 <= l1_9; nls10 <= nls9; dom10 <= dom9; lz10 <= lz9;
end
// S11: H^3 x 0x5555 >>> 26 (~ r2^3/3, Q.80); table + r2 terms
wire [57:0] h3x  = {{14{h3_10[43]}}, h3_10};
wire [57:0] h3x5 = h3x + (h3x << 2);
wire [57:0] h3x55 = h3x5 + (h3x5 << 4);
wire [57:0] h3xk = h3x55 + (h3x55 << 8);
wire signed [57:0] h3xks = h3xk;
wire signed [31:0] c3w = h3xks >>> 26;
wire [83:0] lsum = {{3{l1_10[56]}}, l1_10, 24'd0} + {{10{l2_10[57]}}, l2_10, 16'd0} + {{19{r2_10[51]}}, r2_10, 13'd0};
reg [83:0] lsum11; reg [55:0] sq11; reg [31:0] c3_11; reg [88:0] nls11; reg dom11, lz11;
always @(posedge clk) begin lsum11 <= lsum; sq11 <= sq10; c3_11 <= c3w; nls11 <= nls10; dom11 <= dom10; lz11 <= lz10; end
// S12: ln(y) in Q.80
reg [83:0] lny12; reg [88:0] nls12; reg dom12, lz12;
always @(posedge clk) begin
 lny12 <= lsum11 - {35'd0, sq11[55:7]} + {{52{c3_11[31]}}, c3_11};
 nls12 <= nls11; dom12 <= dom11; lz12 <= lz11;
end

// ================================================================= combine
// S12 (exp side): window parameters
wire signed [9:0] ee11s = ee11;
wire        usehi = lz11 | (ee11s >= 10'sd7);
wire signed [9:0] se = ee11s + 10'sd34;
wire signed [9:0] slraw = ee11s - 10'sd7;
reg [46:0] me12; reg [5:0] eshl12; reg [6:0] eshr12; reg [6:0] sl12; reg [9:0] lsb12; reg ezero12, eover12;
always @(posedge clk) begin
 me12 <= me11; ezero12 <= ezero11; eover12 <= eover11;
 if (ezero11) begin eshl12 <= 0; eshr12 <= 7'd127; sl12 <= 0; lsb12 <= -10'sd80; end
 else if (usehi) begin
  eshl12 <= 6'd41; eshr12 <= 0; lsb12 <= ee11s - 10'sd87;
  sl12 <= (slraw <= 0) ? 7'd0 : (slraw >= 10'sd127 ? 7'd127 : slraw[6:0]);
 end else begin
  sl12 <= 0; lsb12 <= -10'sd80;
  if (se >= 0) begin eshl12 <= se[5:0]; eshr12 <= 0; end
  else begin eshl12 <= 0; eshr12 <= (se <= -10'sd127) ? 7'd127 : -se; end
 end
end
// S13: place E, E' ln2 and ln(y) on the common grid
wire signed [89:0] nlsx = {nls12[88], nls12};
wire signed [89:0] lnyx = {{6{lny12[83]}}, lny12};
reg [89:0] ew13, nlw13, lnyw13; reg [9:0] lsb13; reg dom13, lz13, ez13, eo13;
always @(posedge clk) begin
 ew13 <= ezero12 ? 90'd0 : (eshr12 != 0 ? ({43'd0, me12} >> eshr12) : ({43'd0, me12} << eshl12));
 nlw13 <= nlsx >>> sl12; lnyw13 <= lnyx >>> sl12;
 lsb13 <= lsb12; dom13 <= dom12; lz13 <= lz12; ez13 <= ezero12; eo13 <= eover12;
end
// S14: carry-save E - NL - LNY  (= E + ~NL + ~LNY + 2)
wire [91:0] cx = {2'b0, ew13}, cy = ~{{2{nlw13[89]}}, nlw13}, cz = ~{{2{lnyw13[89]}}, lnyw13};
reg [91:0] cs14, cc14; reg [9:0] lsb14; reg dom14, lz14, ez14, eo14;
always @(posedge clk) begin
 cs14 <= cx ^ cy ^ cz; cc14 <= ((cx & cy) | (cx & cz) | (cy & cz)) << 1;
 lsb14 <= lsb13; dom14 <= dom13; lz14 <= lz13; ez14 <= ez13; eo14 <= eo13;
end
// S15: carry-propagate
reg [91:0] r15; reg [9:0] lsb15; reg dom15, lz15, ez15, eo15;
always @(posedge clk) begin r15 <= cs14 + cc14 + 92'd2; lsb15 <= lsb14; dom15 <= dom14; lz15 <= lz14; ez15 <= ez14; eo15 <= eo14; end
// S16: magnitude and sign
wire [91:0] rneg = -r15;
reg [89:0] mr16; reg neg16; reg [9:0] lsb16; reg dom16, lz16, ez16, eo16;
always @(posedge clk) begin
 neg16 <= r15[91]; mr16 <= r15[91] ? rneg[89:0] : r15[89:0];
 lsb16 <= lsb15; dom16 <= dom15; lz16 <= lz15; ez16 <= ez15; eo16 <= eo15;
end
// S17: leading-one position
reg [6:0] p17; reg [89:0] mr17; reg zero17, neg17; reg [9:0] lsb17; reg dom17, lz17, ez17, eo17;
always @(posedge clk) begin
 p17 <= msb90(mr16); zero17 <= mr16 == 90'd0; mr17 <= mr16; neg17 <= neg16;
 lsb17 <= lsb16; dom17 <= dom16; lz17 <= lz16; ez17 <= ez16; eo17 <= eo16;
end
// S18: normalise so the leading one sits at bit 89
reg [89:0] nrm18; reg signed [11:0] be18; reg zero18, neg18, dom18, un18, eo18;
always @(posedge clk) begin
 nrm18 <= mr17 << (7'd89 - p17);
 be18 <= $signed({5'd0, p17}) + $signed({{2{lsb17[9]}}, lsb17}) + 12'sd127;
 zero18 <= zero17; neg18 <= neg17; dom18 <= dom17; un18 <= ez17 & lz17; eo18 <= eo17;
end
// S19: round to nearest even, pack, flags
wire [36:0] q    = nrm18[89:53];
wire        rup  = nrm18[52] & ((|nrm18[51:0]) | q[0]);
wire [37:0] q1   = {1'b0, q} + {37'd0, rup};
wire signed [11:0] be19 = be18 + (q1[37] ? 12'sd1 : 12'sd0);
wire [35:0] frac = q1[37] ? q1[36:1] : q1[35:0];
always @(posedge clk) begin
 gate0 <= dom18;
 if (eo18)                  begin result <= {1'b0, 8'hFE, {36{1'b1}}}; overflow <= 1; underflow <= 0; end
 else if (zero18)           begin result <= 45'd0; overflow <= 0; underflow <= un18; end
 else if (be19 >= 12'sd255) begin result <= {neg18, 8'hFE, {36{1'b1}}}; overflow <= 1; underflow <= 0; end
 else if (be19 <= 12'sd0)   begin result <= 45'd0; overflow <= 0; underflow <= 1; end
 else                       begin result <= {neg18, be19[7:0], frac}; overflow <= 0; underflow <= 0; end
end
endmodule
