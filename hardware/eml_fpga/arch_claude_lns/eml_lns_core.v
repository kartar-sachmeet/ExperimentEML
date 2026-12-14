// ARCH_CLAUDE_LNS_SB: multiplier-free signed-LNS EML wavefront core (Verilog-2005).
//
// Wire: [29] zero, [28] sign, [27:0] L = signed Q8.20 log2|value|.
// Gate: eml(l, r) = exp(l) - ln(r). 36-stage pipeline, one gate issued per cycle when there is no
// hazard (per-stage conflict vectors, no busy vector); RAW latency 37 cycles (hidden by interleaving independent samples in the slot file).
// Arithmetic: ROM lookups (value + 4 CSD slope digits, shift-only interpolation), CSD constant
// shift-add trees for ln2 and log2(e), leading-one normalizers, Gaussian-log add/sub.
// No '*' operator. Bit-exact against lns_model.py.
//
// Timing structure: every ROM is split into 1K-entry banks (no block-RAM depth cascade); bank
// outputs are registered twice (block-RAM read, then fabric register), then muxed in a registered stage, then interpolated in 5 stages; each
// remaining stage holds about one carry chain.

module eml_lns_bank #(parameter FILE = "") (
    input  wire        clk,
    input  wire [9:0]  addr,
    output reg  [53:0] dout
);
    reg [53:0] mem [0:1023];
    initial $readmemh(FILE, mem);
    always @(posedge clk) dout <= mem[addr];
endmodule

module eml_lns_bank2 #(parameter FILE = "") (
    input  wire        clk,
    input  wire [9:0]  addra,
    input  wire [9:0]  addrb,
    output reg  [53:0] douta,
    output reg  [53:0] doutb
);
    reg [53:0] mem [0:1023];
    initial $readmemh(FILE, mem);
    always @(posedge clk) begin
        douta <= mem[addra];
        doutb <= mem[addrb];
    end
endmodule

module eml_lns_dly #(parameter W = 1, parameter N = 1) (
    input  wire         clk,
    input  wire [W-1:0] d,
    output wire [W-1:0] q
);
    reg [W-1:0] r [0:N-1];
    integer i;
    always @(posedge clk) begin
        r[0] <= d;
        for (i = 1; i < N; i = i + 1) r[i] <= r[i-1];
    end
    assign q = r[N-1];
endmodule

// value + sum(+-(delta<<11)>>e_j) >>> 8 ; inputs registered by the caller, output 5 cycles later
module eml_lns_interp (
    input  wire               clk,
    input  wire        [53:0] q,
    input  wire        [10:0] delta,
    output reg  signed [31:0] out
);
    wire [31:0] w = {10'd0, delta, 11'd0};
    reg  [31:0] t0, t1, t2, t3;
    reg  [1:0]  m0, m1, m2, m3;
    reg  signed [31:0] u0, u1, u2, u3, a01, a23, c4;
    reg  signed [31:0] v1, v2, v3, v4;
    always @(posedge clk) begin
        t0 <= w >> q[30:26]; m0 <= q[32:31];
        t1 <= w >> q[37:33]; m1 <= q[39:38];
        t2 <= w >> q[44:40]; m2 <= q[46:45];
        t3 <= w >> q[51:47]; m3 <= q[53:52];
        v1 <= {{6{q[25]}}, q[25:0]};
        u0 <= (m0 == 2'b01) ? $signed(t0) : (m0 == 2'b11) ? -$signed(t0) : 32'sd0;
        u1 <= (m1 == 2'b01) ? $signed(t1) : (m1 == 2'b11) ? -$signed(t1) : 32'sd0;
        u2 <= (m2 == 2'b01) ? $signed(t2) : (m2 == 2'b11) ? -$signed(t2) : 32'sd0;
        u3 <= (m3 == 2'b01) ? $signed(t3) : (m3 == 2'b11) ? -$signed(t3) : 32'sd0;
        v2 <= v1;
        a01 <= u0 + u1; a23 <= u2 + u3; v3 <= v2;
        c4 <= (a01 + a23) >>> 8; v4 <= v3;
        out <= v4 + c4;
    end
endmodule

// banked ROM lookup with interpolation: addr/delta registered at cycle c, out valid at c+8
module eml_lns_lut #(parameter AW = 12, parameter NAME = "") (
    input  wire               clk,
    input  wire [AW-1:0]      addr,
    input  wire [10:0]        delta,
    output wire signed [31:0] out
);
    localparam NB = 1 << (AW - 10);
    wire [(64 << (AW - 10)) - 1:0] bq;          // banks on a 64-bit stride (offsets are shifts)
    genvar b;
    generate
        for (b = 0; b < NB; b = b + 1) begin : g_bank
            localparam [7:0] CH = 8'd97 + b;
            eml_lns_bank #(.FILE({NAME, "_", CH, ".hex"})) u_bank (
                .clk(clk), .addr(addr[9:0]), .dout(bq[(b << 6) +: 54]));
        end
    endgenerate
    reg [(64 << (AW - 10)) - 1:0] bqr;          // bank outputs registered before the bank mux
    reg [AW-11:0] sel1, sel2;
    reg [10:0]    d1, d2, d3;
    reg [53:0]    qm;
    always @(posedge clk) begin
        sel1 <= addr[AW-1:10]; d1 <= delta;
        bqr <= bq; sel2 <= sel1; d2 <= d1;
        qm <= bqr[{sel2, 6'd0} +: 54]; d3 <= d2;
    end
    eml_lns_interp u_interp (.clk(clk), .q(qm), .delta(d3), .out(out));
endmodule

module eml_lns_lut2 #(parameter AW = 12, parameter NAME = "") (
    input  wire               clk,
    input  wire [AW-1:0]      addra,
    input  wire [10:0]        deltaa,
    input  wire [AW-1:0]      addrb,
    input  wire [10:0]        deltab,
    output wire signed [31:0] outa,
    output wire signed [31:0] outb
);
    localparam NB = 1 << (AW - 10);
    wire [(64 << (AW - 10)) - 1:0] bqa, bqb;
    genvar b;
    generate
        for (b = 0; b < NB; b = b + 1) begin : g_bank
            localparam [7:0] CH = 8'd97 + b;
            eml_lns_bank2 #(.FILE({NAME, "_", CH, ".hex"})) u_bank (
                .clk(clk), .addra(addra[9:0]), .addrb(addrb[9:0]),
                .douta(bqa[(b << 6) +: 54]), .doutb(bqb[(b << 6) +: 54]));
        end
    endgenerate
    reg [(64 << (AW - 10)) - 1:0] bra, brb;
    reg [AW-11:0] sa1, sa2, sb1, sb2;
    reg [10:0]    da1, da2, da3, db1, db2, db3;
    reg [53:0]    qa, qb;
    always @(posedge clk) begin
        sa1 <= addra[AW-1:10]; da1 <= deltaa; bra <= bqa; sa2 <= sa1; da2 <= da1; qa <= bra[{sa2, 6'd0} +: 54]; da3 <= da2;
        sb1 <= addrb[AW-1:10]; db1 <= deltab; brb <= bqb; sb2 <= sb1; db2 <= db1; qb <= brb[{sb2, 6'd0} +: 54]; db3 <= db2;
    end
    eml_lns_interp u_ia (.clk(clk), .q(qa), .delta(da3), .out(outa));
    eml_lns_interp u_ib (.clk(clk), .q(qb), .delta(db3), .out(outb));
endmodule

module eml_lns_rf (
    input  wire        clk,
    input  wire        we,
    input  wire [8:0]  waddr,
    input  wire [29:0] wdata,
    input  wire [8:0]  raddr,
    output reg  [29:0] rdata
);
    reg [29:0] mem [0:511];
    always @(posedge clk) begin
        if (we) mem[waddr] <= wdata;
        rdata <= mem[raddr];
    end
endmodule

// Stage suffixes on register names (@n) predate the extra bank-output register in each lookup:
// every name from the POW2/LOG2A outputs onward is one stage later, and from the Gaussian
// lookups onward two stages later, than its suffix says. NST is the true write-back stage.
module eml_lns_core (
    input  wire        clk,
    input  wire        rst,
    // host slot-file access (load inputs before run, read outputs after)
    input  wire        host_we,
    input  wire [8:0]  host_waddr,
    input  wire [29:0] host_wdata,
    input  wire [8:0]  host_raddr,
    output wire [29:0] host_rdata,
    // instruction stream (valid/ready)
    input  wire        in_valid,
    input  wire [8:0]  in_dst,
    input  wire [8:0]  in_l,
    input  wire [8:0]  in_r,
    output wire        in_ready,
    // status
    output wire        pipe_busy,
    output reg  [31:0] trap_count,
    output reg  [31:0] ovf_count,
    output reg  [31:0] gate_count
);
    localparam NST = 36;                         // stage that writes the slot file
    localparam signed [31:0] LMAX32 = 32'sd134217727;
    localparam signed [31:0] LMIN32 = -32'sd134217728;
    localparam [31:0] XMAX = 32'h0fffffff;
    localparam RP = "hardware/eml_fpga/arch_claude_lns/rom_";

    function signed [63:0] ext24;                // sign-extend and pre-shift by CPRE = 24
        input signed [31:0] v;
        ext24 = $signed({{32{v[31]}}, v}) <<< 24;
    endfunction

    function [4:0] msb32;                        // index of the leading one (a != 0)
        input [31:0] a;
        integer k;
        begin
            msb32 = 5'd0;
            for (k = 0; k < 32; k = k + 1)
                if (a[k]) msb32 = k[4:0];
        end
    endfunction

    function [19:0] norm_frac;                   // fraction bits after the leading one, Q.20
        input [31:0] a;
        input [4:0] p;
        reg [63:0] t;
        begin
            if (p >= 5'd20) t = {32'd0, a} >> (p - 5'd20);
            else            t = {32'd0, a} << (5'd20 - p);
            norm_frac = t[19:0];
        end
    endfunction

    // ------------------------------------------------------------------ prefetch P, check C, conflict vectors
    // A gate may issue when none of its three slots is the destination of a gate in flight
    // (pipeline stages 1..NST; stage NST writes back at the end of its cycle). Each of P and C
    // carries a vector m[k] = "conflicts with the gate now in stage k"; the vectors shift with the
    // pipeline, so the slot comparisons happen once, when a gate enters P (against every stage)
    // and when the gate ahead of it issues. hazC is the registered OR of C's vector.
    reg          p_v, cur_v;
    reg  [8:0]   p_dst, p_l, p_r, cur_dst, cur_l, cur_r;
    reg  [NST:1] v, mP, mC;
    reg  [8:0]   dq [1:NST];
    reg          hazC;
    wire         issue = cur_v && !hazC && !rst;
    wire         c_load = !cur_v || issue;
    wire         p_load = !p_v || c_load;
    assign in_ready = !rst && p_load;

    wire         mPC = (p_l == cur_dst) || (p_r == cur_dst) || (p_dst == cur_dst);
    wire [NST:1] mPs = {mP[NST-1:1], issue & mPC};
    wire [NST:1] mCs = {mC[NST-1:1], 1'b0};
    wire [NST:1] mIn;                            // a new gate against stages 1..NST-1 (next cycle 2..NST)
    assign mIn[1] = issue && (in_l == cur_dst || in_r == cur_dst || in_dst == cur_dst);
    genvar gq;
    generate
        for (gq = 1; gq < NST; gq = gq + 1) begin : g_cmp
            assign mIn[gq+1] = v[gq] && (in_l == dq[gq] || in_r == dq[gq] || in_dst == dq[gq]);
        end
    endgenerate
    wire         hazC_next = c_load ? ((|mP[NST-1:1]) | (issue & mPC)) : (|mC[NST-1:1]);

    wire [8:0]   wb_dst = dq[NST];
    wire         wb_trap;
    assign pipe_busy = p_v | cur_v | (|v);

    wire         wb_en = v[NST];
    reg  [29:0]  wb_word;
    reg          wb_ovf;

    wire [29:0]  rf_l, rf_r;
    wire         rf_we = wb_en | host_we;
    wire [8:0]   rf_waddr = wb_en ? wb_dst : host_waddr;
    wire [29:0]  rf_wdata = wb_en ? wb_word : host_wdata;
    eml_lns_rf rfa (.clk(clk), .we(rf_we), .waddr(rf_waddr), .wdata(rf_wdata),
                    .raddr(cur_v ? cur_l : host_raddr), .rdata(rf_l));
    eml_lns_rf rfb (.clk(clk), .we(rf_we), .waddr(rf_waddr), .wdata(rf_wdata),
                    .raddr(cur_r), .rdata(rf_r));
    assign host_rdata = rf_l;

    // ------------------------------------------------------------------ @2: decode
    reg        zl2, sl2, zr2, sr2, trap3;
    reg signed [7:0] I2;
    reg [7:0]  dfr2;
    reg [11:0] pa2;
    reg signed [27:0] Lr2;
    always @(posedge clk) begin
        zl2 <= rf_l[29]; sl2 <= rf_l[28]; zr2 <= rf_r[29];
        sr2 <= rf_r[28];
        I2 <= rf_l[27:20]; pa2 <= rf_l[19:8]; dfr2 <= rf_l[7:0];
        Lr2 <= rf_r[27:0];
    end
    always @(posedge clk) trap3 <= v[2] & (zr2 | sr2);   // gate0_trap: ln of zero or of a negative
    eml_lns_dly #(.W(1), .N(NST - 3)) u_dtrap (.clk(clk), .d(trap3), .q(wb_trap));

    // ------------------------------------------------------------------ exp path: POW2 @2 -> @9
    wire signed [31:0] m9;
    eml_lns_lut #(.AW(12), .NAME({RP, "pow2"})) u_pow2 (
        .clk(clk), .addr(pa2), .delta({3'd0, dfr2}), .out(m9));
    wire        zl9, sl9;
    wire [7:0]  I9u;
    eml_lns_dly #(.W(10), .N(8)) u_dexp (.clk(clk), .d({zl2, sl2, I2}), .q({zl9, sl9, I9u}));
    wire signed [7:0] I9 = I9u;

    reg  [31:0] xs10;                            // @10: lin(l) before clamp
    reg         sl10, sl11;
    reg  [31:0] xm11;
    reg  signed [31:0] x12;
    always @(posedge clk) begin
        if (zl9)                  xs10 <= 32'd0;
        else if (I9 >= 8'sd8)     xs10 <= XMAX;
        else if (I9 < -8'sd21)    xs10 <= 32'd0;
        else if (I9 >= 8'sd0)     xs10 <= $unsigned(m9) << I9[2:0];
        else                      xs10 <= $unsigned(m9) >> (-I9);
        sl10 <= sl9;
        xm11 <= (xs10 > XMAX) ? XMAX : xs10; sl11 <= sl10;
        x12 <= sl11 ? -$signed(xm11) : $signed(xm11);
    end

    // log2(e) CSD tree: + <<1, >>8,10,12,14,17,26,28,31 ; - >>1,4,21,23      @13..@17
    wire signed [63:0] wx = ext24(x12);
    reg signed [63:0] Pa13, Pb13, Pc13, Pd13, Pe13, Na13, Nb13;
    reg signed [63:0] Pab14, Pcd14, Pe14, N14, Pabcd15, Pe15, N15, P16, N16, la17;
    always @(posedge clk) begin
        Pa13 <= (wx <<< 1) + (wx >>> 8);   Pb13 <= (wx >>> 10) + (wx >>> 12);
        Pc13 <= (wx >>> 14) + (wx >>> 17); Pd13 <= (wx >>> 26) + (wx >>> 28);
        Pe13 <= wx >>> 31;
        Na13 <= (wx >>> 1) + (wx >>> 4);   Nb13 <= (wx >>> 21) + (wx >>> 23);
        Pab14 <= Pa13 + Pb13; Pcd14 <= Pc13 + Pd13; Pe14 <= Pe13; N14 <= Na13 + Nb13;
        Pabcd15 <= Pab14 + Pcd14; Pe15 <= Pe14; N15 <= N14;
        P16 <= Pabcd15 + Pe15; N16 <= N15;
        la17 <= (P16 - N16) >>> 24;
    end

    // ------------------------------------------------------------------ ln path: ln2 tree @3..@6
    // + >>1,2,7,15,19 ; - >>4,9,12,21,29
    wire signed [63:0] wr = ext24({{4{Lr2[27]}}, Lr2});
    reg signed [63:0] P01_3, P23_3, P4_3, N01_3, N23_3, N4_3, P4, P4_4, N4, N4_4, P5, N5;
    reg signed [31:0] y6;
    always @(posedge clk) begin
        P01_3 <= (wr >>> 1) + (wr >>> 2);  P23_3 <= (wr >>> 7) + (wr >>> 15); P4_3 <= wr >>> 19;
        N01_3 <= (wr >>> 4) + (wr >>> 9);  N23_3 <= (wr >>> 12) + (wr >>> 21); N4_3 <= wr >>> 29;
        P4 <= P01_3 + P23_3; P4_4 <= P4_3; N4 <= N01_3 + N23_3; N4_4 <= N4_3;
        P5 <= P4 + P4_4; N5 <= N4 + N4_4;
        y6 <= (P5 - N5) >>> 24;
    end

    reg        ys7, yz7, ys8, yz8;
    reg [31:0] ya7, ya8;
    reg [4:0]  yp8;
    reg [19:0] ym9;
    reg signed [7:0] ye9;
    reg signed [31:0] lbe10;
    always @(posedge clk) begin
        ys7 <= y6[31]; yz7 <= (y6 == 32'sd0); ya7 <= y6[31] ? -y6 : y6;
        ys8 <= ys7; yz8 <= yz7; ya8 <= ya7; yp8 <= msb32(ya7);
        ym9 <= norm_frac(ya8, yp8); ye9 <= $signed({3'd0, yp8}) - 8'sd20;
        lbe10 <= $signed({{24{ye9[7]}}, ye9}) <<< 20;
    end

    // LOG2 port A @9 -> @16 ; port B (Gaussian cotransformation) @23 -> @30
    wire signed [31:0] lg16, lgB30;
    reg  [19:0] dn23;
    eml_lns_lut2 #(.AW(12), .NAME({RP, "log2"})) u_log2 (
        .clk(clk), .addra(ym9[19:8]), .deltaa({3'd0, ym9[7:0]}),
        .addrb(dn23[19:8]), .deltab({3'd0, dn23[7:0]}), .outa(lg16), .outb(lgB30));
    wire signed [31:0] lbe16;
    wire        ys16, yz16;
    eml_lns_dly #(.W(32), .N(7)) u_dlbe (.clk(clk), .d(lbe10), .q(lbe16));
    eml_lns_dly #(.W(2), .N(9)) u_dys (.clk(clk), .d({ys8, yz8}), .q({ys16, yz16}));
    wire        zr17;
    eml_lns_dly #(.W(1), .N(16)) u_dzr (.clk(clk), .d(zr2), .q(zr17));

    reg  signed [31:0] lb17;
    reg         zB17, sB17;
    always @(posedge clk) begin
        lb17 <= lbe16 + lg16; zB17 <= yz16; sB17 <= ys16;
    end

    // ------------------------------------------------------------------ @18 saturate A, @19 C = -B
    reg        zr18, zB18, sB18, zA18, ovf18;
    reg signed [31:0] LA18, lb18;
    always @(posedge clk) begin
        zr18 <= zr17; zB18 <= zB17; sB18 <= sB17; lb18 <= lb17;
        if (la17 > $signed({{32{1'b0}}, LMAX32}))      begin LA18 <= LMAX32; ovf18 <= 1'b1; zA18 <= 1'b0; end
        else if (la17 < $signed({{32{1'b1}}, LMIN32})) begin LA18 <= 32'sd0;  ovf18 <= 1'b0; zA18 <= 1'b1; end
        else                                           begin LA18 <= la17[31:0]; ovf18 <= 1'b0; zA18 <= 1'b0; end
    end
    reg        zA19, zC19, sC19, ovf19;
    reg signed [31:0] LA19, LC19;
    always @(posedge clk) begin
        zA19 <= zA18; ovf19 <= ovf18; LA19 <= LA18;
        zC19 <= zr18 ? 1'b0 : zB18;
        sC19 <= zr18 ? 1'b0 : ~sB18;             // -ln(0) = +2^128
        LC19 <= zr18 ? LMAX32 : lb18;
    end

    // ------------------------------------------------------------------ @20 dd, @21 |dd|, @22 range, @23 normalize
    reg        zA20, zC20, sC20, ovf20;
    reg signed [31:0] LA20, LC20, dd20;
    always @(posedge clk) begin
        zA20 <= zA19; zC20 <= zC19; sC20 <= sC19; ovf20 <= ovf19; LA20 <= LA19; LC20 <= LC19;
        dd20 <= LA19 - LC19;
    end
    reg        zA21, zC21, sC21, ovf21, agt21;
    reg signed [31:0] LA21, LC21, Lm21;
    reg [31:0] d21;
    always @(posedge clk) begin
        zA21 <= zA20; zC21 <= zC20; sC21 <= sC20; ovf21 <= ovf20; LA21 <= LA20; LC21 <= LC20;
        agt21 <= ~dd20[31] & (dd20 != 32'sd0);
        Lm21 <= dd20[31] ? LC20 : LA20;
        d21 <= dd20[31] ? -dd20 : dd20;
    end
    reg        dbig22, dmid22, dz22;
    reg [31:0] d22, dm22;
    reg [4:0]  dp22;
    always @(posedge clk) begin
        d22 <= d21; dm22 <= d21 - 32'd262144; dp22 <= msb32(d21);
        dbig22 <= (d21 >= 32'd33554432);         // d >= 32
        dmid22 <= (d21 >= 32'd262144);           // d >= 1/4
        dz22 <= (d21 == 32'd0);
    end
    reg [31:0] d23, dm23;
    reg signed [31:0] de23;
    always @(posedge clk) begin
        d23 <= d22; dm23 <= dm22;
        dn23 <= norm_frac(d22, dp22);
        de23 <= ($signed({27'd0, dp22}) - 32'sd20) <<< 20;
    end
    // sideband @21 -> @30
    wire        zA30, zC30, sC30, ovf30, agt30, dbig30, dmid30, dz30;
    wire signed [31:0] LA30, LC30, Lm30, de30;
    eml_lns_dly #(.W(101), .N(10)) u_dside (.clk(clk),
        .d({zA21, zC21, sC21, ovf21, agt21, LA21, LC21, Lm21}),
        .q({zA30, zC30, sC30, ovf30, agt30, LA30, LC30, Lm30}));
    eml_lns_dly #(.W(3), .N(9)) u_dflg (.clk(clk), .d({dbig22, dmid22, dz22}), .q({dbig30, dmid30, dz30}));
    eml_lns_dly #(.W(32), .N(8)) u_dde (.clk(clk), .d(de23), .q(de30));

    // ------------------------------------------------------------------ Gaussian logs @23 -> @30
    wire signed [31:0] pp30, pm30, ct30;
    eml_lns_lut #(.AW(14), .NAME({RP, "phip"})) u_phip (
        .clk(clk), .addr(d23[24:11]), .delta(d23[10:0]), .out(pp30));
    eml_lns_lut #(.AW(14), .NAME({RP, "phim"})) u_phim (
        .clk(clk), .addr(dm23[24:11]), .delta(dm23[10:0]), .out(pm30));
    eml_lns_lut #(.AW(12), .NAME({RP, "ct"})) u_ct (
        .clk(clk), .addr(d23[17:6]), .delta({5'd0, d23[5:0]}), .out(ct30));

    // ------------------------------------------------------------------ @31 partial, @32 select, @33 combine
    reg        zA31, zC31, sC31, ovf31, agt31, dbig31, dmid31, dz31;
    reg signed [31:0] LA31, LC31, Lm31, pp31, pm31, ct31, t31;
    always @(posedge clk) begin
        zA31 <= zA30; zC31 <= zC30; sC31 <= sC30; ovf31 <= ovf30; agt31 <= agt30;
        dbig31 <= dbig30; dmid31 <= dmid30; dz31 <= dz30;
        LA31 <= LA30; LC31 <= LC30; Lm31 <= Lm30;
        pp31 <= pp30; pm31 <= pm30; ct31 <= ct30; t31 <= de30 + lgB30;
    end
    reg        zA32, zC32, sC32, ovf32, agt32, dz32;
    reg signed [31:0] LA32, LC32, Lm32, phip32, phim32;
    always @(posedge clk) begin
        zA32 <= zA31; zC32 <= zC31; sC32 <= sC31; ovf32 <= ovf31; agt32 <= agt31; dz32 <= dz31;
        LA32 <= LA31; LC32 <= LC31; Lm32 <= Lm31;
        phip32 <= dbig31 ? 32'sd0 : pp31;
        phim32 <= dbig31 ? 32'sd0 : dmid31 ? pm31 : (t31 + ct31);
    end
    reg        z33, s33, ovf33;
    reg signed [31:0] L33;
    always @(posedge clk) begin
        ovf33 <= ovf32;
        if (zC32)          begin z33 <= zA32; s33 <= 1'b0;  L33 <= LA32; end
        else if (zA32)     begin z33 <= 1'b0; s33 <= sC32;  L33 <= LC32; end
        else if (!sC32)    begin z33 <= 1'b0; s33 <= 1'b0;  L33 <= Lm32 + phip32; end
        else if (dz32)     begin z33 <= 1'b1; s33 <= 1'b0;  L33 <= 32'sd0; end
        else               begin z33 <= 1'b0; s33 <= ~agt32; L33 <= Lm32 + phim32; end
    end

    // ------------------------------------------------------------------ @34 saturate -> write-back word
    wire       hi = !z33 && (L33 > LMAX32);
    wire       lo = !z33 && (L33 < LMIN32);
    wire       zf = z33 || lo;
    wire       ovff = hi;
    wire signed [31:0] Lf = zf ? 32'sd0 : hi ? LMAX32 : L33;
    always @(posedge clk) begin
        wb_word <= {zf, zf ? 1'b0 : s33, Lf[27:0]};
        wb_ovf <= ovf33 | ovff;
    end

    // ------------------------------------------------------------------ control
    integer j;
    always @(posedge clk) begin
        dq[1] <= cur_dst;
        for (j = 2; j <= NST; j = j + 1) dq[j] <= dq[j-1];
        if (rst) begin
            p_v <= 1'b0; cur_v <= 1'b0; v <= {NST{1'b0}}; hazC <= 1'b0;
            mP <= {NST{1'b0}}; mC <= {NST{1'b0}};
            trap_count <= 32'd0; ovf_count <= 32'd0; gate_count <= 32'd0;
        end else begin
            if (c_load) begin
                cur_v <= p_v; cur_dst <= p_dst; cur_l <= p_l; cur_r <= p_r;
            end
            if (p_load) begin
                p_v <= in_valid; p_dst <= in_dst; p_l <= in_l; p_r <= in_r;
            end
            mP <= p_load ? mIn : mPs;
            mC <= c_load ? mPs : mCs;
            hazC <= hazC_next;
            v <= {v[NST-1:1], issue};
            if (wb_en) begin
                gate_count <= gate_count + 32'd1;
                if (wb_trap) trap_count <= trap_count + 32'd1;
                if (wb_ovf) ovf_count <= ovf_count + 32'd1;
            end
        end
    end
endmodule
