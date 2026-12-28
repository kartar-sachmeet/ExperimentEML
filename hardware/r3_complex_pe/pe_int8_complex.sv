// Matched 4-Multiplier Cartesian INT8x2 Complex / Dual-Real Processing Element.
//
// Matched 1:1 to pe_r3_unified.sv in clock, synchronous reset, REG_INPUTS boundary,
// pipeline depth, control semantics (clear / acc_en / mode / op_sel), and dual
// ACC_WIDTH-bit signed accumulators (acc_re, acc_im):
//
//   mode == 2'd0 (Mode 0 - Dual Real Signed INT8 MAC):
//     Executes 2 independent signed 8x8 -> ACC_WIDTH real MACs/cycle reusing 2 of
//     the 4 multipliers directly (with operand isolation gating the other 2 off):
//       Lane 0: signed(a[7:0])  * signed(b[7:0])  -> acc_re
//       Lane 1: signed(a[15:8]) * signed(b[15:8]) -> acc_im
//
//   mode == 2'd1 (Mode 1 - 4-Multiplier Complex Cartesian INT8x2 MAC):
//     a = {a_re[7:0], a_im[7:0]}, b = {b_re[7:0], b_im[7:0]} (signed two's complement)
//     op_sel[0] == 0 (a * b):
//       term_re = a_re*b_re - a_im*b_im
//       term_im = a_re*b_im + a_im*b_re
//     op_sel[0] == 1 (a * conj(b)):
//       term_re = a_re*b_re + a_im*b_im
//       term_im = a_im*b_re - a_re*b_im

module pe_int8_complex #(
    parameter int ACC_WIDTH  = 24,
    parameter bit REG_INPUTS = 1'b1
) (
    input  wire                         clk,
    input  wire                         rst,
    input  wire                         clear,
    input  wire                         acc_en,
    input  wire [1:0]                   mode,
    input  wire [1:0]                   op_sel,
    input  wire [15:0]                  a,
    input  wire [15:0]                  b,
    output logic signed [ACC_WIDTH-1:0] acc_re,
    output logic signed [ACC_WIDTH-1:0] acc_im
);

    // -------------------------------------------------------------------------
    // Optional Stage-0 Input Registers (matched 1:1 with pe_r3_unified)
    // -------------------------------------------------------------------------
    logic        clear_s;
    logic        acc_en_s;
    logic [1:0]  mode_s;
    logic [1:0]  op_sel_s;
    logic [15:0] a_s;
    logic [15:0] b_s;

    generate
        if (REG_INPUTS) begin : gen_input_regs
            always_ff @(posedge clk) begin
                if (rst) begin
                    clear_s  <= 1'b0;
                    acc_en_s <= 1'b0;
                    mode_s   <= 2'd0;
                    op_sel_s <= 2'd0;
                    a_s      <= 16'd0;
                    b_s      <= 16'd0;
                end else begin
                    clear_s  <= clear;
                    acc_en_s <= acc_en;
                    mode_s   <= mode;
                    op_sel_s <= op_sel;
                    a_s      <= a;
                    b_s      <= b;
                end
            end
        end else begin : gen_direct_inputs
            assign clear_s  = clear;
            assign acc_en_s = acc_en;
            assign mode_s   = mode;
            assign op_sel_s = op_sel;
            assign a_s      = a;
            assign b_s      = b;
        end
    endgenerate

    wire is_mode0 = (mode_s == 2'd0);
    wire is_mode1 = (mode_s == 2'd1);
    wire conj_m1  = op_sel_s[0];

    // Direct signed slices:
    //   Mode 1: a_hi = a_re, a_lo = a_im, b_hi = b_re, b_lo = b_im
    //   Mode 0: a_lo * b_lo = Lane 0 (acc_re), a_hi * b_hi = Lane 1 (acc_im)
    wire signed [7:0] a_hi = signed'(a_s[15:8]);
    wire signed [7:0] a_lo = signed'(a_s[7:0]);
    wire signed [7:0] b_hi = signed'(b_s[15:8]);
    wire signed [7:0] b_lo = signed'(b_s[7:0]);

    // Operand-isolate cross multipliers in Mode 0 so pe_int8_complex does not waste
    // switching energy on unused cross products during Dual-Real Mode 0 workloads.
    wire signed [7:0] cross_a_hi = is_mode1 ? a_hi : 8'sd0;
    wire signed [7:0] cross_a_lo = is_mode1 ? a_lo : 8'sd0;
    wire signed [7:0] cross_b_hi = is_mode1 ? b_hi : 8'sd0;
    wire signed [7:0] cross_b_lo = is_mode1 ? b_lo : 8'sd0;

    // 4 real 8x8 signed multipliers:
    wire signed [15:0] p_ll = a_lo * b_lo;             // Mode 0 Lane 0 OR Mode 1 a_im*b_im
    wire signed [15:0] p_hh = a_hi * b_hi;             // Mode 0 Lane 1 OR Mode 1 a_re*b_re
    wire signed [15:0] p_hl = cross_a_hi * cross_b_lo; // Mode 1 a_re*b_im
    wire signed [15:0] p_lh = cross_a_lo * cross_b_hi; // Mode 1 a_im*b_re

    // Single add/sub cross-combiners + single-carry-chain accumulators (matched optimization):
    wire               sub_ll  = ~conj_m1;
    wire [16:0]        hh_ext  = unsigned'(17'(p_hh));
    wire [16:0]        ll_ext  = unsigned'(17'(p_ll)) ^ {17{sub_ll}};
    wire signed [16:0] cplx_re = signed'(hh_ext + ll_ext + 17'(sub_ll));

    wire [16:0]        lh_ext  = unsigned'(17'(p_lh));
    wire [16:0]        hl_ext  = unsigned'(17'(p_hl)) ^ {17{conj_m1}};
    wire signed [16:0] cplx_im = signed'(lh_ext + hl_ext + 17'(conj_m1));

    wire signed [16:0] raw_re  = is_mode0 ? 17'(p_ll) : (is_mode1 ? cplx_re : 17'sd0);
    wire signed [16:0] raw_im  = is_mode0 ? 17'(p_hh) : (is_mode1 ? cplx_im : 17'sd0);

    wire signed [ACC_WIDTH-1:0] term_re  = {{(ACC_WIDTH - 17){raw_re[16]}}, raw_re};
    wire signed [ACC_WIDTH-1:0] term_im  = {{(ACC_WIDTH - 17){raw_im[16]}}, raw_im};
    wire signed [ACC_WIDTH-1:0] base_re  = clear_s ? '0 : acc_re;
    wire signed [ACC_WIDTH-1:0] base_im  = clear_s ? '0 : acc_im;
    wire signed [ACC_WIDTH-1:0] next_re  = base_re + term_re;
    wire signed [ACC_WIDTH-1:0] next_im  = base_im + term_im;

    wire mac_active = acc_en_s && (is_mode0 || is_mode1);

    always_ff @(posedge clk) begin
        if (rst) begin
            acc_re <= '0;
            acc_im <= '0;
        end else if (mac_active) begin
            acc_re <= next_re;
            acc_im <= next_im;
        end else if (clear_s) begin
            acc_re <= '0;
            acc_im <= '0;
        end
    end

endmodule
