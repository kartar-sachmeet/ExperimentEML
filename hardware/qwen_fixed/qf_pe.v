// Multiplier-free signed-log processing element for the Qwen integer model.
//
// Linear values are signed 64-bit Q32.32. A log code is {L, s, z}: L is a
// signed 32-bit log2 of the magnitude in Q18, s is the sign and z the zero flag.
// Linear results are confined to [-(2^63-1), 2^63-1]; outside that they saturate
// and raise ovf (never wrap). Bit-exact reference: model.py. Format: FORMAT.md.
//
// Ops (in_op), one per cycle, fixed latency 6 cycles, results in issue order:
//   0 LOG   in_a raw          -> out_l/out_s/out_z
//   1 EXP   in_la/sa/za       -> out_raw (Q32.32), out_ovf
//   2 DOT   in_la/sa/za, in_lb/sb/zb one term per cycle. in_first clears the
//           accumulator and latches in_f (0..100; >100 sets ovf); out_valid only
//           for the term with in_last, carrying the dot result in Q32.32.
//   3 ADD   in_a + in_b       -> out_raw, out_ovf
//   4 SHIFT in_a by signed in_k (left, or right with half-up rounding on magnitude)
// Terms of one dot need not be consecutive; other ops may be interleaved, but
// dots may not be interleaved with each other.
`default_nettype none

// Shift a magnitude by a signed amount k: k >= 0 gives mag << k, k < 0 gives
// (mag + 2^(-k-1)) >> -k. Results above 2^63-1 saturate and raise ovf. W <= 64.
module qf_mshift #(parameter W = 64, parameter KW = 16) (
    input  wire [W-1:0]  mag,
    input  wire [KW-1:0] k,
    output wire [62:0]   out,
    output wire          ovf
);
    wire neg = k[KW-1];
    wire lbig = ~neg & (|k[KW-1:6]);
    wire [W+63:0] lw = {{64{1'b0}}, mag} << k[5:0];
    wire lovf = lbig ? (|mag) : (|lw[W+63:63]);

    wire [KW:0] r = {(KW+1){1'b0}} - {k[KW-1], k};
    wire rzero = r > W;
    wire [6:0] r7 = r[6:0];
    wire [W:0] half = {{W{1'b0}}, 1'b1} << (r7 - 7'd1);
    wire [W:0] rsum = {1'b0, mag} + half;
    wire [W:0] rres = rsum >> r7;
    wire [64:0] rres65 = rres;
    wire rovf = ~rzero & (|rres65[64:63]);

    assign ovf = neg ? rovf : lovf;
    assign out = ovf ? {63{1'b1}} : neg ? (rzero ? 63'd0 : rres65[62:0]) : lw[62:0];
endmodule

// m = base + ((delta * rem + 256) >> 9), with the product built from shifts and adds.
module qf_interp (
    input  wire [63:0] word,
    input  wire [8:0]  rem,
    output wire [32:0] m
);
    wire [31:0] base = word[63:32];
    wire [31:0] delta = word[31:0];
`ifdef QF_CSA
    // Optional carry-save tree. Include base and round before the final add.
    // The full sum fits 42 bits even for maximal 32-bit base and delta.
    function [83:0] compress3;
        input [41:0] a, b, c;
        begin
            compress3 = {((a & b) | (b & c) | (a & c)) << 1, a ^ b ^ c};
        end
    endfunction
    wire [41:0] pp [0:8];
    wire [41:0] u [0:5];
    wire [41:0] v [0:3];
    genvar j;
    generate
        for (j = 0; j < 9; j = j + 1) begin : g_pp
            assign pp[j] = rem[j] ? ({10'd0, delta} << j) : 42'd0;
        end
    endgenerate
    assign {u[1],u[0]} = compress3(pp[0],pp[1],pp[2]);
    assign {u[3],u[2]} = compress3(pp[3],pp[4],pp[5]);
    assign {u[5],u[4]} = compress3(pp[6],pp[7],pp[8]);
    assign {v[1],v[0]} = compress3(u[0],u[1],u[2]);
    assign {v[3],v[2]} = compress3(u[3],u[4],u[5]);
    wire [41:0] a, b, c, d, e, f;
    assign {a,b} = compress3(v[0],v[1],v[2]);
    assign {c,d} = compress3(a,v[3],{1'b0,base,9'd256});
    assign {e,f} = compress3(b,c,d);
    wire [41:0] combined = e + f;
    assign m = combined[41:9];
`else
    wire [40:0] part [0:9];
    assign part[0] = 41'd256;
    genvar j;
    generate
        for (j = 0; j < 9; j = j + 1) begin : g_pp
            assign part[j+1] = part[j] + (rem[j] ? ({9'd0, delta} << j) : 41'd0);
        end
    endgenerate
    assign m = {1'b0, base} + {1'b0, part[9][40:9]};
`endif
endmodule

module qf_pe #(
    parameter EXP_ROM = "exp.hex",
    parameter LOG_ROM = "log.hex"
) (
    input  wire        clk,
    input  wire        rst,
    input  wire        in_valid,
    input  wire [2:0]  in_op,
    input  wire        in_first,
    input  wire        in_last,
    input  wire [6:0]  in_f,
    input  wire [63:0] in_a,
    input  wire [63:0] in_b,
    input  wire [7:0]  in_k,
    input  wire [31:0] in_la,
    input  wire        in_sa,
    input  wire        in_za,
    input  wire [31:0] in_lb,
    input  wire        in_sb,
    input  wire        in_zb,
    output reg         out_valid,
    output reg  [2:0]  out_op,
    output reg  [63:0] out_raw,
    output reg         out_ovf,
    output reg  [31:0] out_l,
    output reg         out_s,
    output reg         out_z
);
    localparam [2:0] OP_LOG = 3'd0, OP_EXP = 3'd1, OP_DOT = 3'd2, OP_ADD = 3'd3, OP_SHIFT = 3'd4;
    localparam [63:0] MAXV = 64'h7fff_ffff_ffff_ffff;

    reg [63:0] exp_rom [0:511];
    reg [63:0] log_rom [0:511];
    initial begin
        $readmemh(EXP_ROM, exp_rom);
        $readmemh(LOG_ROM, log_rom);
    end

    // ---------------- stage 1: decode, normalise, ADD, SHIFT ----------------
    reg [6:0] f_reg;
    wire is_dot = in_op == OP_DOT;
    wire is_log = in_op == OP_LOG;
    wire [6:0] f_cur = is_dot ? (in_first ? in_f : f_reg) : 7'd32;

    wire [63:0] amag = in_a[63] ? (64'd0 - in_a) : in_a;
`ifdef R1_VECTOR
    // Find the highest nonempty byte and its local leading bit in parallel.
    // An all-zero input still maps to position zero. Sign and zero travel
    // separately through the unchanged six-stage PE.
    function [2:0] high_bit8;
        input [7:0] v;
        begin
            high_bit8 = v[7] ? 3'd7 : v[6] ? 3'd6 : v[5] ? 3'd5 :
                        v[4] ? 3'd4 : v[3] ? 3'd3 : v[2] ? 3'd2 :
                        v[1] ? 3'd1 : 3'd0;
        end
    endfunction
    wire [7:0] present;
    wire [2:0] positions [0:7];
    genvar byte_idx;
    generate for (byte_idx=0; byte_idx<8; byte_idx=byte_idx+1) begin : leading
        wire [7:0] octet = amag[8*byte_idx +: 8];
        assign present[byte_idx] = |octet;
        assign positions[byte_idx] = high_bit8(octet);
    end endgenerate
    wire [2:0] highest = high_bit8(present);
    wire [5:0] p = {highest, positions[highest]};
`else
    reg [5:0] p;
    integer i;
    always @* begin
        p = 6'd0;
        for (i = 0; i < 64; i = i + 1)
            if (amag[i]) p = i[5:0];
    end
`endif
    wire [63:0] norm = amag << (6'd63 - p);

    wire [32:0] lsum = is_dot ? ({in_la[31], in_la} + {in_lb[31], in_lb}) : {in_la[31], in_la};
    wire [15:0] kexp = {lsum[32], lsum[32:18]} + {9'd0, f_cur} - 16'd30;

    wire [17:0] frac = is_log ? norm[62:45] : lsum[17:0];

    // ADD: 65-bit sum, symmetric saturation.
    wire [64:0] asum = {in_a[63], in_a} + {in_b[63], in_b};
    wire add_hi = ~asum[64] & (asum[63:0] > MAXV);
    wire add_lo = asum[64] & (asum[63:0] < (64'd0 - MAXV));
    wire [63:0] add_res = add_hi ? MAXV : add_lo ? (64'd0 - MAXV) : asum[63:0];

    // SHIFT: magnitude shift, sign restored.
    wire [62:0] sh_mag;
    wire sh_ovf;
    qf_mshift #(.W(64), .KW(8)) u_shift (.mag(amag), .k(in_k), .out(sh_mag), .ovf(sh_ovf));
    wire [63:0] sh_res = in_a[63] ? (64'd0 - {1'b0, sh_mag}) : {1'b0, sh_mag};

    reg        s1_v, s1_first, s1_last, s1_s, s1_z, s1_ovf;
    reg [2:0]  s1_op;
    reg [6:0]  s1_f;
    reg [8:0]  s1_addr, s1_rem;
    reg [5:0]  s1_p;
    reg [15:0] s1_k;
    reg [63:0] s1_res;

    always @(posedge clk) begin
        if (rst) begin
            s1_v <= 1'b0;
            f_reg <= 7'd32;
        end else begin
            s1_v <= in_valid;
            if (in_valid && is_dot && in_first) f_reg <= in_f;
        end
        s1_op <= in_op;
        s1_first <= in_first;
        s1_last <= in_last;
        s1_f <= f_cur;
        s1_addr <= frac[17:9];
        s1_rem <= frac[8:0];
        s1_p <= p;
        s1_k <= kexp;
        case (in_op)
            OP_LOG:   begin s1_s <= in_a[63]; s1_z <= in_a == 64'd0; end
            OP_DOT:   begin s1_s <= in_sa ^ in_sb; s1_z <= in_za | in_zb; end
            default:  begin s1_s <= in_sa; s1_z <= in_za; end
        endcase
        s1_res <= in_op == OP_ADD ? add_res : sh_res;
        s1_ovf <= in_op == OP_ADD ? (add_hi | add_lo) : in_op == OP_SHIFT ? sh_ovf
                : (is_dot && f_cur > 7'd100);
    end

    // ---------------- stage 2: synchronous ROM read ----------------
    reg [63:0] exp_q, log_q;
    always @(posedge clk) begin
        exp_q <= exp_rom[s1_addr];
        log_q <= log_rom[s1_addr];
    end

    reg        s2_v, s2_first, s2_last, s2_s, s2_z, s2_ovf;
    reg [2:0]  s2_op;
    reg [6:0]  s2_f;
    reg [8:0]  s2_rem;
    reg [5:0]  s2_p;
    reg [15:0] s2_k;
    reg [63:0] s2_res;
    always @(posedge clk) begin
        s2_v <= rst ? 1'b0 : s1_v;
        {s2_op, s2_first, s2_last, s2_s, s2_z, s2_ovf} <= {s1_op, s1_first, s1_last, s1_s, s1_z, s1_ovf};
        {s2_f, s2_rem, s2_p, s2_k, s2_res} <= {s1_f, s1_rem, s1_p, s1_k, s1_res};
    end

    // ---------------- stage 3: interpolation ----------------
    wire [32:0] m;
    qf_interp u_interp (.word(s2_op == OP_LOG ? log_q : exp_q), .rem(s2_rem), .m(m));

    reg        s3_v, s3_first, s3_last, s3_s, s3_z, s3_ovf;
    reg [2:0]  s3_op;
    reg [6:0]  s3_f;
    reg [5:0]  s3_p;
    reg [15:0] s3_k;
    reg [32:0] s3_m;
    reg [63:0] s3_res;
    always @(posedge clk) begin
        s3_v <= rst ? 1'b0 : s2_v;
        {s3_op, s3_first, s3_last, s3_s, s3_z, s3_ovf} <= {s2_op, s2_first, s2_last, s2_s, s2_z, s2_ovf};
        {s3_f, s3_p, s3_k, s3_res} <= {s2_f, s2_p, s2_k, s2_res};
        s3_m <= m;
    end

    // ---------------- stage 4: log assembly / exp shift ----------------
    wire [21:0] q18 = (s3_m + 33'd2048) >> 12;
    wire [31:0] lval = {10'd0, q18} + ({26'd0, s3_p} << 18) - (32'd32 << 18);

    wire [62:0] e_mag;
    wire e_ovf;
    qf_mshift #(.W(33), .KW(16)) u_exp (.mag(s3_m), .k(s3_k), .out(e_mag), .ovf(e_ovf));
    wire [63:0] term = s3_z ? 64'd0 : s3_s ? (64'd0 - {1'b0, e_mag}) : {1'b0, e_mag};
    wire term_ovf = ~s3_z & e_ovf;

    reg        s4_v, s4_first, s4_last, s4_s, s4_z, s4_ovf;
    reg [2:0]  s4_op;
    reg [6:0]  s4_f;
    reg [31:0] s4_l;
    reg [63:0] s4_res;
    always @(posedge clk) begin
        s4_v <= rst ? 1'b0 : s3_v;
        {s4_op, s4_first, s4_last, s4_s, s4_z, s4_f} <= {s3_op, s3_first, s3_last, s3_s, s3_z, s3_f};
        s4_l <= s3_z ? 32'd0 : lval;
        case (s3_op)
            OP_EXP, OP_DOT: begin s4_res <= term; s4_ovf <= s3_ovf | term_ovf; end
            default:        begin s4_res <= s3_res; s4_ovf <= s3_ovf; end
        endcase
    end

    // ---------------- stage 5: accumulator ----------------
    reg [63:0] acc;
    reg        acc_ovf;
    wire [63:0] acc_base = s4_first ? 64'd0 : acc;
    wire [64:0] csum = {acc_base[63], acc_base} + {s4_res[63], s4_res};
    wire c_hi = ~csum[64] & (csum[63:0] > MAXV);
    wire c_lo = csum[64] & (csum[63:0] < (64'd0 - MAXV));
    wire [63:0] acc_next = c_hi ? MAXV : c_lo ? (64'd0 - MAXV) : csum[63:0];
    wire acc_ovf_next = (~s4_first & acc_ovf) | s4_ovf | c_hi | c_lo;
    wire s4_dot = s4_v && s4_op == OP_DOT;

    reg        s5_v, s5_s, s5_z, s5_ovf;
    reg [2:0]  s5_op;
    reg [6:0]  s5_f;
    reg [31:0] s5_l;
    reg [63:0] s5_res;
    always @(posedge clk) begin
        if (rst) begin
            acc <= 64'd0;
            acc_ovf <= 1'b0;
            s5_v <= 1'b0;
        end else begin
            if (s4_dot) begin
                acc <= acc_next;
                acc_ovf <= acc_ovf_next;
            end
            s5_v <= s4_v && (s4_op != OP_DOT || s4_last);
        end
        {s5_op, s5_s, s5_z, s5_f, s5_l} <= {s4_op, s4_s, s4_z, s4_f, s4_l};
        s5_res <= s4_op == OP_DOT ? acc_next : s4_res;
        s5_ovf <= s4_op == OP_DOT ? acc_ovf_next : s4_ovf;
    end

    // ---------------- stage 6: dot rescale to Q32.32, output ----------------
    wire [62:0] d_mag;
    wire d_ovf;
    wire [62:0] acc_mag = s5_res[63] ? (63'd0 - s5_res[62:0]) : s5_res[62:0];
    wire [7:0] dk = 8'd32 - {1'b0, s5_f};
    qf_mshift #(.W(63), .KW(8)) u_dot (.mag(acc_mag), .k(dk), .out(d_mag), .ovf(d_ovf));
    wire [63:0] dot_res = s5_res[63] ? (64'd0 - {1'b0, d_mag}) : {1'b0, d_mag};

    always @(posedge clk) begin
        out_valid <= rst ? 1'b0 : s5_v;
        out_op <= s5_op;
        out_raw <= s5_op == OP_DOT ? dot_res : s5_res;
        out_ovf <= s5_op == OP_DOT ? (s5_ovf | d_ovf) : s5_ovf;
        out_l <= s5_l;
        out_s <= s5_s;
        out_z <= s5_z;
    end
endmodule

`default_nettype wire
