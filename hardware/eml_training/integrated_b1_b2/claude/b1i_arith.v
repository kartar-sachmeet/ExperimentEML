// b1i_arith.v -- arithmetic for the integrated B1+B2 trainer (Claude), Verilog-2005, no '*'.
//
// Reuses GPT's B1 leaf modules unmodified from b1_gpt_barrel_backward/champion_bwd_cell.v
// (b1_fixed, b1_loge, b1_ln2, b1_float, b1_interp_calc, b1_log, b1_exp). It replaces only the
// binary32 adder, which Neon's CA-4 identified as the critical path:
//   b1i_add_align  swap, align, parallel sticky mask, add or subtract   (stage A)
//   b1i_add_round  leading-one detect, normalise, round to nearest even (stage B)
//   b1i_add2       A | register | B | register: latency 2, one result per cycle
// round(align(a, b)) equals b1_add(a, b) bit for bit. The only change is that the sticky bit is
// |(small_m & ~(ones << d)), formed in parallel with the alignment shift, where b1_add used a
// second, serial shift ((small_m >> d) << d) != small_m. The equivalence is SAT-proved in
// run.sh (equiv).
`default_nettype none

module b1i_add_align(input wire [31:0] a, input wire [31:0] b, output wire [27:0] sum, output wire [31:0] hi);
    wire swap = a[30:0] < b[30:0];
    assign hi = swap ? b : a;
    wire [31:0] lo = swap ? a : b;
    wire [7:0]  d = hi[30:23] - lo[30:23];
    wire [26:0] big = {|hi[30:23], hi[22:0], 3'd0};
    wire [26:0] small_m = (lo[30:23] == 0) ? 27'd0 : {1'b1, lo[22:0], 3'd0};
    wire [26:0] shifted = small_m >> d;
    wire [26:0] mask = ~(27'h7ffffff << d);          // bits shifted out; all ones when d >= 27
    wire        sticky = |(small_m & mask);
    wire [26:0] aligned = shifted | {26'd0, sticky};
    assign sum = (hi[31] == lo[31]) ? {1'b0, big} + {1'b0, aligned} : {1'b0, big} - {1'b0, aligned};
endmodule

module b1i_add_round(input wire [27:0] sum, input wire [31:0] hi, output wire [31:0] y);
    wire [31:0] u = {4'b0, sum};
    wire s16 = |u[31:16]; wire [15:0] u16 = s16 ? u[31:16] : u[15:0];
    wire s8  = |u16[15:8]; wire [7:0] u8 = s8 ? u16[15:8] : u16[7:0];
    wire s4  = |u8[7:4];   wire [3:0] u4 = s4 ? u8[7:4] : u8[3:0];
    wire s2  = |u4[3:2];   wire [1:0] u2 = s2 ? u4[3:2] : u4[1:0];
    wire [4:0]  pos = {s16, s8, s4, s2, u2[1]};
    wire [31:0] norm = u << (5'd31 - pos);
    wire [24:0] rnd = {1'b0, norm[31:8]} + (norm[7] && ((|norm[6:0]) || norm[8]));
    wire signed [10:0] e = $signed({3'b0, hi[30:23]}) + $signed({6'b0, pos}) - 11'sd26 + $signed({10'd0, rnd[24]});
    assign y = (sum == 0 || e <= 0) ? 32'd0 : (e >= 255) ? {hi[31], 31'h7f7fffff} : {hi[31], e[7:0], rnd[22:0]};
endmodule

module b1i_add_comb(input wire [31:0] a, input wire [31:0] b, output wire [31:0] y);
    wire [27:0] s; wire [31:0] h;
    b1i_add_align al(a, b, s, h);
    b1i_add_round rd(s, h, y);
endmodule

module b1i_add2(input wire clk, input wire [31:0] a, input wire [31:0] b, output reg [31:0] y);
    wire [27:0] s; wire [31:0] h, r;
    reg  [27:0] s_q; reg [31:0] h_q;
    b1i_add_align al(a, b, s, h);
    b1i_add_round rd(s_q, h_q, r);
    always @(posedge clk) begin s_q <= s; h_q <= h; y <= r; end
endmodule

// Pair adjacent arrivals (GPT's b1_pair order) through the pipelined adder.
module b1i_pair(input wire clk, input wire rst, input wire valid, input wire [31:0] x,
                output wire ready, output wire [31:0] y);
    reg pending, v1, v2;
    reg [31:0] first;
    wire go = valid && pending;
    b1i_add2 add(clk, first, x, y);
    always @(posedge clk) begin
        v1 <= go; v2 <= v1;
        if (rst) begin pending <= 1'b0; v1 <= 1'b0; v2 <= 1'b0; end
        else if (valid) begin pending <= !pending; if (!pending) first <= x; end
    end
    assign ready = v2;
endmodule

// 24 -> 1 in oracle.reduce24 order: three pairwise levels, then (r0 + r1) + r2.
module b1i_reduce24(input wire clk, input wire rst, input wire valid, input wire [31:0] x,
                    output reg ready, output reg [31:0] g);
    wire [31:0] p, q, r, s;
    wire vp, vq, vr;
    b1i_pair pair2(clk, rst, valid, x, vp, p);
    b1i_pair pair4(clk, rst, vp, p, vq, q);
    b1i_pair pair8(clk, rst, vq, q, vr, r);
    reg [1:0]  gc;
    reg [31:0] sub;
    reg        f1, f2, last1, last2;
    b1i_add2 fin(clk, sub, r, s);
    always @(posedge clk) begin
        ready <= 1'b0;
        f1 <= vr && gc != 0; last1 <= (gc == 2); f2 <= f1; last2 <= last1;
        if (rst) begin gc <= 0; f1 <= 1'b0; f2 <= 1'b0; end
        else begin
            if (vr) begin
                if (gc == 0) sub <= r;
                gc <= (gc == 2) ? 2'd0 : gc + 1'b1;
            end
            if (f2) begin
                if (last2) begin g <= s; ready <= 1'b1; end else sub <= s;
            end
        end
    end
endmodule

// GPT's 6-stage cell with stage 6 split in two (latency 7). Ops: 0 forward eml(a, b) with
// trace {loge(a), log2(b)}; 1 b + a * exp(a_fwd); 2 b - a / b_fwd (tape supplies the logs).
module b1i_cell(input wire clk, input wire [1:0] op, input wire [31:0] a, input wire [31:0] b,
                input wire [67:0] tape, output wire [31:0] y, output reg [67:0] trace);
    reg [40:0] log_lut [0:1023];
    reg [40:0] exp_lut [0:1023];
    initial begin
        $readmemh("hardware/eml_training/b1_gpt_barrel_backward/log.hex", log_lut);
        $readmemh("hardware/eml_training/b1_gpt_barrel_backward/exp.hex", exp_lut);
    end
    // S1
    wire [33:0] fx_w; b1_fixed fixed_input(a, fx_w);
    wire [31:0] log_in = (op == 2'd0) ? b : a;
    reg [33:0] fx1; reg [40:0] lw1; reg [11:0] lr1; reg [7:0] le1; reg [1:0] op1; reg [31:0] a1, b1; reg [67:0] t1;
    always @(posedge clk) begin
        fx1 <= fx_w; lw1 <= log_lut[log_in[22:13]]; lr1 <= log_in[12:1]; le1 <= log_in[30:23];
        op1 <= op; a1 <= a; b1 <= b; t1 <= tape;
    end
    // S2
    wire [33:0] xe_w; b1_loge scaled_input(fx1, xe_w);
    wire [24:0] lf_w; b1_interp_calc log_calc(lw1, lr1, lf_w);
    wire signed [33:0] lg_w = ($signed({2'b0, le1, 24'b0}) - (34'sd127 <<< 24)) + $signed({9'b0, lf_w});
    reg [33:0] xe2, lg2; reg [1:0] op2; reg [31:0] a2, b2; reg [67:0] t2;
    always @(posedge clk) begin xe2 <= xe_w; lg2 <= lg_w; op2 <= op1; a2 <= a1; b2 <= b1; t2 <= t1; end
    // S3
    wire [33:0] lnq_w; b1_ln2 natural_log(lg2, lnq_w);
    wire [33:0] arg_w = (op2 == 2'd0) ? xe2 : (op2 == 2'd1) ? (lg2 + t2[67:34]) : (lg2 - t2[33:0]);
    reg [33:0] lnq3; reg signed [33:0] arg3; reg sg3, z3; reg [1:0] op3; reg [31:0] b3; reg [67:0] tr3;
    always @(posedge clk) begin
        lnq3 <= lnq_w; arg3 <= arg_w;
        sg3 <= (op2 == 2'd0) ? 1'b0 : (a2[31] ^ (op2 == 2'd2));
        z3 <= (op2 != 2'd0) && (a2[30:23] == 8'd0);
        op3 <= op2; b3 <= b2; tr3 <= {xe2, lg2};
    end
    // S4
    wire [31:0] ln_w; b1_float pack_ln(lnq3, ln_w);
    reg [31:0] ad4; reg [40:0] ew4; reg [11:0] er4; reg signed [9:0] eq4; reg sg4, z4; reg [67:0] tr4;
    always @(posedge clk) begin
        ad4 <= (op3 == 2'd0) ? {~ln_w[31], ln_w[30:0]} : b3;
        ew4 <= exp_lut[arg3[23:14]]; er4 <= arg3[13:2]; eq4 <= arg3[33:24];
        sg4 <= sg3; z4 <= z3; tr4 <= tr3;
    end
    // S5
    wire [24:0] ef_w; b1_interp_calc exp_calc(ew4, er4, ef_w);
    wire [24:0] em_w = {1'b0, ef_w[24:1]} + (ef_w[0] && ef_w[1]);
    wire signed [10:0] ee_w = $signed(eq4) + 11'sd127 + $signed({10'd0, em_w[23]});
    wire [31:0] dl_w = (z4 || ee_w <= 0) ? 32'd0 : (ee_w >= 255) ? {sg4, 31'h7f7fffff} : {sg4, ee_w[7:0], em_w[22:0]};
    reg [31:0] dl5, ad5; reg [67:0] tr5, tr6;
    always @(posedge clk) begin dl5 <= dl_w; ad5 <= ad4; tr5 <= tr4; tr6 <= tr5; trace <= tr6; end
    // S6a / S6b: pipelined binary32 accumulate (CA-4)
    b1i_add2 accumulate(clk, dl5, ad5, y);
endmodule

// GPT's dyadic AdamW sequence (champion_adamw_unit) with every addition on b1i_add2.
// Same operations and order as oracle.optimizer; an addition takes two cycles.
module b1i_adamw(input wire clk, input wire rst, input wire start, input wire [31:0] w, m, v, g,
                 input wire [9:0] step_index, input wire [4:0] lr_shift, wd_shift,
                 output reg done, output reg [31:0] wn, mn, vn);
    reg [4:0] st;
    reg       wait_add;
    reg [31:0] tmp, sq, denom, upd;
    reg signed [33:0] arg, logm;
    reg [31:0] bias1 [0:1023], bias2 [0:1023];
    initial begin
        $readmemh("hardware/eml_training/b1_gpt_barrel_backward/bias1.hex", bias1);
        $readmemh("hardware/eml_training/b1_gpt_barrel_backward/bias2.hex", bias2);
    end
    function [31:0] scale;
        input [31:0] x; input [4:0] n;
        reg [7:0] e;
        begin e = x[30:23] - n; scale = (x[30:23] <= n) ? 32'd0 : {x[31], e, x[22:0]}; end
    endfunction
    wire [31:0] log_src = (st == 1) ? g : (st == 7) ? vn : (st == 10) ? mn : denom;
    wire signed [33:0] lg;
    b1_log logarithm(log_src, lg);
    wire [31:0] ex;
    b1_exp power(arg, st == 12 && mn[31], (st == 2) ? g[30:23] == 0 : (st == 8) ? vn[30:23] == 0 : mn[30:23] == 0, ex);
    reg [31:0] aa, bb;
    always @* begin
        case (st)
            3:  begin aa = m;   bb = scale(m, 3) ^ 32'h80000000; end
            4:  begin aa = tmp; bb = scale(g, 3); end
            5:  begin aa = v;   bb = scale(v, 5) ^ 32'h80000000; end
            6:  begin aa = tmp; bb = scale(sq, 5); end
            9:  begin aa = tmp; bb = 32'h33800000; end
            13: begin aa = w;   bb = scale(w, wd_shift) ^ 32'h80000000; end
            default: begin aa = tmp; bb = upd ^ 32'h80000000; end
        endcase
    end
    wire [31:0] sum;
    b1i_add2 adder(clk, aa, bb, sum);
    wire is_add = (st == 3 || st == 4 || st == 5 || st == 6 || st == 9 || st == 13 || st == 14);
    reg [1:0] aw;   // add wait counter
    always @(posedge clk) begin
        done <= 1'b0;
        if (rst) begin st <= 0; aw <= 0; end
        else if (st == 0) begin if (start) st <= 1; end
        else if (is_add && aw != 2'd2) aw <= aw + 1'b1;      // operands held two cycles: sum valid on the third
        else begin
            aw <= 0;
            st <= st + 1'b1;
            case (st)
                1:  arg <= lg <<< 1;
                2:  sq <= ex;
                3, 5, 9, 13: begin tmp <= sum; if (st == 9) denom <= sum; end
                4:  mn <= sum;
                6:  vn <= sum;
                7:  arg <= (lg + $signed(bias2[step_index])) >>> 1;
                8:  tmp <= ex;
                10: logm <= lg + $signed(bias1[step_index]);
                11: arg <= logm - lg - $signed({5'd0, lr_shift, 24'd0});
                12: upd <= ex;
                14: begin wn <= sum; done <= 1'b1; st <= 0; end
            endcase
        end
    end
endmodule
