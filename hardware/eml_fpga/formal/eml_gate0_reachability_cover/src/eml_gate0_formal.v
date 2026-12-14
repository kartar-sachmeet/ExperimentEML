// EML Gate-0 domain guard + exp/ln exponent front end, formal-verification target (Round 2, claude-1).
//
// eml(x, y) = exp(x) - ln(y). This module is the part of an LNS EML cell that decides the
// domain and the exponent ranges; the Gaussian-log subtraction that follows is out of scope.
//
//   x_lin  : signed Q11.20 linear value of the left operand (output of the POW2 linearisation)
//   y_word : 30-bit LNS word of the right operand, [29] zero flag, [28] sign, [27:0] L = signed
//            Q8.20 log2|y| (same word as hardware/eml_fpga/arch_claude_lns)
//
//   range    : exp(x) >= 2^128  <=>  x >= X_OV_MIN = ceil(2^47 / K_LOG2E) = 93032665 (88.7229 in Q.20)
//              exp(x) <  2^-128 <=>  x <= X_UN_MAX = -93032665. Both are decided by comparators on
//              the INPUT, so the flags never depend on datapath arithmetic and cannot wrap.
//   exp path : E = floor(x * K_LOG2E / 2^20), K_LOG2E = round(log2(e) * 2^20) = 1512775, as a
//              9-digit CSD shift-add tree on the in-range 28-bit x; E is the LNS exponent of exp(x).
//              overflow  -> overflow_flag,  exp_word = SAT_MAX (+2^128 - ulp, sign bit 0)
//              underflow -> underflow_flag, exp_word = ZERO word
//   ln path  : ln|y| = floor(L * K_LN2 / 2^20), K_LN2 = round(ln 2 * 2^20) = 726817, 8-digit CSD
//   Gate 0   : y zero or negative -> gate0_trap, result_tag = TRAP (no silent NaN / complex)
//
// Three pipeline stages, in_valid -> out_valid latency 3. No '*' operator outside `ifdef FORMAL.
`default_nettype none

module eml_exp_lns_comb (
    input  wire signed [31:0] x_lin,
    output wire        [29:0] exp_word,
    output wire               overflow,
    output wire               underflow
);
    localparam signed [31:0] X_OV_MIN =  32'sd93032665;
    localparam signed [31:0] X_UN_MAX = -32'sd93032665;
    assign overflow  = (x_lin >= X_OV_MIN);
    assign underflow = (x_lin <= X_UN_MAX);
    wire signed [27:0] e_q20;
    eml_exp_tree u_tree (.x(x_lin[27:0]), .e_q20(e_q20));
    assign exp_word  = overflow  ? {2'b00, 28'h7FFFFFF} :
                       underflow ? {2'b10, 28'h0000000} :
                                   {2'b00, e_q20};
endmodule

// E = floor(x * 1512775 / 2^20) for in-range x (|x| < 2^27); 1512775 =
// 2^21 - 2^19 - 2^16 + 2^12 + 2^10 + 2^8 + 2^6 + 2^3 - 2^0
module eml_exp_tree (
    input  wire signed [27:0] x,
    output wire signed [27:0] e_q20
);
    wire signed [49:0] xe = {{22{x[27]}}, x};
    wire signed [49:0] prod = (xe <<< 21) - (xe <<< 19) - (xe <<< 16) + (xe <<< 12)
                            + (xe <<< 10) + (xe <<< 8) + (xe <<< 6) + (xe <<< 3) - xe;
    assign e_q20 = prod[47:20];
endmodule

module eml_ln_lns_comb (
    input  wire signed [27:0] l_q20,
    output wire signed [27:0] ln_q20
);
    wire signed [49:0] le = {{22{l_q20[27]}}, l_q20};
    // 726817 = 2^20 - 2^18 - 2^16 + 2^13 - 2^11 - 2^8 + 2^5 + 2^0
    wire signed [49:0] prod = (le <<< 20) - (le <<< 18) - (le <<< 16) + (le <<< 13)
                            - (le <<< 11) - (le <<< 8) + (le <<< 5) + le;
    assign ln_q20 = prod[47:20];
endmodule

module eml_gate0_guard (
    input  wire               clk,
    input  wire               rst,
    input  wire               in_valid,
    input  wire signed [31:0] x_lin,
    input  wire        [29:0] y_word,
    output reg                out_valid,
    output reg         [29:0] exp_word,
    output reg  signed [27:0] ln_q20,
    output reg                gate0_trap,
    output reg                overflow_flag,
    output reg                underflow_flag,
    output reg         [1:0]  result_tag      // 0 = normal, 1 = overflow-saturated, 2 = underflow-zero, 3 = TRAP
);
    // ---- stage 1: register operands, decode the domain of y
    reg               v1;
    reg signed [31:0] x1;
    reg signed [27:0] l1;
    reg               nonpos1;
    always @(posedge clk) begin
        if (rst) begin
            v1 <= 1'b0; x1 <= 32'sd0; l1 <= 28'sd0; nonpos1 <= 1'b0;
        end else begin
            v1 <= in_valid;
            x1 <= x_lin;
            l1 <= y_word[27:0];
            nonpos1 <= y_word[29] | y_word[28];
        end
    end

    // ---- stage 2: shift-add exponent trees
    wire [29:0] e_w;
    wire        e_ov, e_un;
    wire signed [27:0] ln_w;
    eml_exp_lns_comb u_exp (.x_lin(x1), .exp_word(e_w), .overflow(e_ov), .underflow(e_un));
    eml_ln_lns_comb  u_ln  (.l_q20(l1), .ln_q20(ln_w));

    reg               v2, nonpos2, ov2, un2;
    reg        [29:0] e2;
    reg signed [27:0] ln2;
    always @(posedge clk) begin
        if (rst) begin
            v2 <= 1'b0; nonpos2 <= 1'b0; ov2 <= 1'b0; un2 <= 1'b0; e2 <= 30'd0; ln2 <= 28'sd0;
        end else begin
            v2 <= v1; nonpos2 <= nonpos1; ov2 <= e_ov; un2 <= e_un; e2 <= e_w; ln2 <= ln_w;
        end
    end

    // ---- stage 3: commit; the trap has priority over every numeric flag
    always @(posedge clk) begin
        if (rst) begin
            out_valid <= 1'b0; exp_word <= 30'd0; ln_q20 <= 28'sd0;
            gate0_trap <= 1'b0; overflow_flag <= 1'b0; underflow_flag <= 1'b0; result_tag <= 2'd0;
        end else begin
            out_valid      <= v2;
            exp_word       <= e2;
            ln_q20         <= ln2;
            gate0_trap     <= v2 & nonpos2;
            overflow_flag  <= v2 & ov2;
            underflow_flag <= v2 & un2;
            result_tag     <= !v2     ? 2'd0 :
                              nonpos2 ? 2'd3 :
                              ov2     ? 2'd1 :
                              un2     ? 2'd2 : 2'd0;
        end
    end

`ifdef FORMAL
    // ------------------------------------------------------------------ properties
    reg [2:0] age = 3'd0;                 // cycles since the last reset, saturating
    always @(posedge clk) age <= rst ? 3'd0 : (age == 3'd7 ? 3'd7 : age + 3'd1);
    initial assume (rst);

    // Specification from the real-number thresholds (computed offline: x*K >= 2^47 etc.).
    wire spec_ov = x_lin >  32'sd93032664;        // exp(x) >= 2^128
    wire spec_un = x_lin < -32'sd93032664;        // exp(x) <  2^-128
    wire spec_nonpos = y_word[29] | y_word[28];   // y == 0 or y < 0

    always @(posedge clk) begin
        // all inputs of the last three cycles were sampled after reset was released
        if (age >= 3'd4 && !rst && !$past(rst) && !$past(rst, 2) && !$past(rst, 3)) begin
            // out_valid follows in_valid by exactly three cycles
            assert (out_valid == $past(in_valid, 3));
            if ($past(in_valid, 3)) begin
                // THEOREM 1: Gate-0 soundness and completeness
                assert (gate0_trap == $past(spec_nonpos, 3));
                if ($past(spec_nonpos, 3)) assert (result_tag == 2'd3);
                // THEOREM 2: overflow saturation, no sign wrap, exact exponent otherwise
                assert (overflow_flag  == $past(spec_ov, 3));
                assert (underflow_flag == $past(spec_un, 3));
                if ($past(spec_ov, 3)) assert (exp_word == {2'b00, 28'h7FFFFFF});
                if ($past(spec_un, 3)) assert (exp_word == {2'b10, 28'h0000000});
                if (!$past(spec_ov, 3) && !$past(spec_un, 3))
                    assert (exp_word[29:28] == 2'b00);    // in range: a normal positive word
                assert (exp_word[28] == 1'b0);            // exp(x) is never negative
            end else begin
                assert (!gate0_trap && !overflow_flag && !underflow_flag && result_tag == 2'd0);
            end
        end
        // non-vacuity: every outcome is reachable under the same guard as the assertions
        if (age >= 3'd4 && !rst && !$past(rst) && !$past(rst, 2) && !$past(rst, 3) && $past(in_valid, 3)) begin
            cover (gate0_trap && overflow_flag);
            cover (underflow_flag && !gate0_trap && result_tag == 2'd2);
            cover (overflow_flag && !gate0_trap && result_tag == 2'd1);
            cover (result_tag == 2'd0 && exp_word[27:0] != 28'd0);
        end
    end
`endif
endmodule

// Exactness of the multiplier-free trees against '*' (formal-only spec), combinational.
module eml_tree_exact_check (
    input wire signed [27:0] x,
    input wire signed [27:0] l
);
    wire signed [27:0] e, lnv;
    eml_exp_tree    t (.x(x), .e_q20(e));
    eml_ln_lns_comb u (.l_q20(l), .ln_q20(lnv));
`ifdef FORMAL
    wire signed [49:0] spec_e = $signed(x) * 50'sd1512775;
    wire signed [49:0] spec_l = $signed(l) * 50'sd726817;
    always @* begin
        if (x < 28'sd93032665 && x > -28'sd93032665) assert (e == spec_e[47:20]);
        assert (lnv == spec_l[47:20]);
    end
`endif
endmodule
`default_nettype wire
