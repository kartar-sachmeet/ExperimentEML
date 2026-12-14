// =============================================================================
// eml_fused_signed4_lane.v -- 1-Cycle-Per-Term Pipelined Multiplier-Free
//                             Fused Signed4 Tropical-LSE Forward + Backward Unit
//
// Format: Signed Q10.22 fixed-point (32-bit two's complement, 2^-22 LSB).
//
// Operations (CPI = 1.000, 1 (x_i, W_{o,i}) term accepted every clock cycle):
//   - Forward Max Scan (`mode = 2'd0`):
//       u = op_neg ? (w - x) : (w + x)
//       tracks running max_u (1 cycle/term, 0 multipliers)
//   - Forward Shifted-Exp Sum (`mode = 2'd1`):
//       u = op_neg ? (w - x) : (w + x)
//       z = u - ref_lse   (the caller supplies the completed max scan)
//       computes exp(z) in Q10.22 via 5-stage multiplier-free pipeline and
//       accumulates into 46-bit UQ14.32 state, exposed in UQ14.22 at sum_acc (1 cycle/term)
//   - Backward Softmax-Weight Adjoint (`mode = 2'd2`):
//       u = op_neg ? (w - x) : (w + x)
//       z = ln_abs_g + u - ref_lse   (ref_lse = saved L^+ or L^-)
//       outputs a rounded and saturating signed term gradient:
//         term_grad = sign_eff ? -exp(z) : +exp(z)   (1 cycle/term, 0 multipliers!)
//   - End-of-Row Finalizer (`ln_start` pulse):
//       computes lse_out = ref_lse + ln(sum_acc) using balanced 5-stage CLZ +
//       synchronous 1024-entry ln_tab.hex ROM + 12-bit shift-add (0 multipliers!)
//
// Hard Invariant: 0 hardware multipliers (`*`), DSP48E2 == 0, MULT18X18D == 0.
// =============================================================================
`timescale 1ns/1ps

module eml_fused_signed4_lane (
    input  wire        clk,
    input  wire        rst,

    // Streaming term interface (1 term accepted every cycle, CPI = 1.000)
    input  wire        in_valid,
    input  wire [1:0]  mode,         // 0=fwd_max, 1=fwd_exp_acc, 2=bwd_grad
    input  wire        op_neg,       // 0: u = w + x (A,C); 1: u = w - x (B,D)
    input  wire        g_sign,       // sign of effective upstream g (for mode=2)
    input  wire        g_zero,       // 1 if upstream g == 0 (for mode=2)
    input  wire        clear_acc,    // 1-cycle pulse to reset max_u / sum_acc
    input  wire signed [31:0] x_in,       // Q10.22
    input  wire signed [31:0] w_in,       // Q10.22
    input  wire signed [33:0] ref_lse,    // Q12.22 (max_u in fwd, L+/L- in bwd)
    input  wire signed [31:0] ln_abs_g,   // Q10.22 (ln|g| in bwd)

    // Streaming term outputs (5-cycle pipeline latency, 1 output/cycle)
    output reg         out_valid,
    output reg  [1:0]  out_mode,
    output reg         out_op_neg,
    output reg  signed [31:0] term_grad,  // Q8.24 signed gradient (mode=2) or exp(z) (mode=1)

    // Running forward accumulators
    output reg  signed [33:0] max_u,
    output wire [35:0]        sum_acc,    // UQ14.22 sum of exp(u - max_u)

    // End-of-row LSE finalizer: computes lse_out = ref_lse + ln(sum_acc)
    input  wire               ln_start,
    input  wire [35:0]        ln_acc_in,
    input  wire signed [33:0] ln_max_in,
    output reg                ln_valid,
    output reg  signed [33:0] lse_out,
    input wire stall,  // Hold every stage and both output ports. Transfer only when low.
    output reg ln_domain_error
);
    // -------------------------------------------------------------------------
    // Synchronous ROMs (0 `*` operators, clean BRAM/ROM inference)
    // -------------------------------------------------------------------------
    reg [31:0] loge0 [0:255];
    reg [31:0] loge1 [0:255];
    reg [31:0] loge2 [0:255];
    reg [31:0] loge3 [0:255];
    reg [37:0] exp2_rom [0:1023]; // {base[23:0] Q1.23, slope[13:0]}
    reg [35:0] ln_rom   [0:1023]; // {base[22:0] Q0.22, slope[12:0]}

    initial begin
        $readmemh("hardware/eml_training/fused_lse_unit/loge0.hex", loge0);
        $readmemh("hardware/eml_training/fused_lse_unit/loge1.hex", loge1);
        $readmemh("hardware/eml_training/fused_lse_unit/loge2.hex", loge2);
        $readmemh("hardware/eml_training/fused_lse_unit/loge3.hex", loge3);
        $readmemh("hardware/eml_training/fused_lse_unit/exp2.hex",  exp2_rom);
        $readmemh("hardware/eml_training/fused_lse_unit/ln_tab.hex", ln_rom);
    end

    // Shift-add 6-bit partial product helpers (0 `*` operators)
    function [19:0] mul14x6;
        input [13:0] s;
        input [5:0]  r;
        begin
            mul14x6 = ((r[0] ? {6'd0, s} : 20'd0) + (r[1] ? ({5'd0, s, 1'b0}) : 20'd0))
                    + ((r[2] ? ({4'd0, s, 2'b0}) : 20'd0) + (r[3] ? ({3'd0, s, 3'b0}) : 20'd0))
                    + ((r[4] ? ({2'd0, s, 4'b0}) : 20'd0) + (r[5] ? ({1'd0, s, 5'b0}) : 20'd0));
        end
    endfunction

    function [18:0] mul13x6;
        input [12:0] s;
        input [5:0]  r;
        begin
            mul13x6 = ((r[0] ? {6'd0, s} : 19'd0) + (r[1] ? ({5'd0, s, 1'b0}) : 19'd0))
                    + ((r[2] ? ({4'd0, s, 2'b0}) : 19'd0) + (r[3] ? ({3'd0, s, 3'b0}) : 19'd0))
                    + ((r[4] ? ({2'd0, s, 4'b0}) : 19'd0) + (r[5] ? ({1'd0, s, 5'b0}) : 19'd0));
        end
    endfunction

    // Balanced 5-stage binary-search CLZ helper for the low word
    function [4:0] msb32;
        input [31:0] v;
        reg   [31:0] u;
        begin
            u = v;
            msb32[4] = |u[31:16]; if (msb32[4]) u = u >> 16;
            msb32[3] = |u[15:8];  if (msb32[3]) u = u >> 8;
            msb32[2] = |u[7:4];   if (msb32[2]) u = u >> 4;
            msb32[1] = |u[3:2];   if (msb32[1]) u = u >> 2;
            msb32[0] = u[1];
        end
    endfunction

    // -------------------------------------------------------------------------
    // S1: u = w +- x, z = (bwd ? ln_abs_g : 0) + u - ref_lse, max_u update
    // -------------------------------------------------------------------------
    wire signed [33:0] u_comb = op_neg ? (w_in - x_in) : (w_in + x_in);
    wire signed [35:0] z_comb = (mode == 2'd2) ? (ln_abs_g + u_comb - ref_lse)
                                               : (u_comb - ref_lse);

    // Outside these bounds exp always quantizes to zero or saturates in both output formats.
    // Clamp before narrowing or converting to log2, so a distant negative term cannot wrap.
    wire signed [31:0] bounded_z = z_comb < -36'sd134217728 ? -32'sd134217728 :
                                    z_comb > 36'sd33554432 ? 32'sd33554432 : z_comb[31:0];
    reg [3:0] clear_pipe;
    always @(posedge clk)
        if (rst) clear_pipe <= 0;
        else if (!stall) clear_pipe <= {clear_pipe[2:0],clear_acc};

    reg               v_s1;
    reg [1:0]         m_s1;
    reg               neg_s1, gs_s1, gz_s1;
    reg signed [31:0] z_s1;

    always @(posedge clk) begin
        if (rst) begin
            v_s1   <= 1'b0;
            m_s1   <= 2'd0;
            neg_s1 <= 1'b0;
            gs_s1  <= 1'b0;
            gz_s1  <= 1'b0;
            z_s1   <= 32'sd0;
            max_u  <= 34'sh200000000;
        end else if (!stall) begin
            v_s1   <= in_valid && (mode != 2'd0);
            m_s1   <= mode;
            neg_s1 <= op_neg;
            gs_s1  <= g_sign;
            gz_s1  <= (mode == 2'd2) && g_zero;
            z_s1   <= bounded_z;

            if (clear_acc) begin
                max_u <= (in_valid && mode == 0) ? u_comb : 34'sh200000000;
            end else if (in_valid && (mode == 2'd0)) begin
                if (u_comb > max_u) begin
                    max_u <= u_comb;
                end
            end
        end
    end

    // -------------------------------------------------------------------------
    // S2: Byte-slice log2(e) lookup -> t = z * log2(e) in Q10.22
    // -------------------------------------------------------------------------
    wire [31:0] le0 = loge0[z_s1[7:0]];
    wire [31:0] le1 = loge1[z_s1[15:8]];
    wire [31:0] le2 = loge2[z_s1[23:16]];
    wire [31:0] le3 = loge3[z_s1[31:24]];
    wire signed [31:0] t_comb = (le0 + le1) + (le2 + le3);

    reg               v_s2;
    reg [1:0]         m_s2;
    reg               neg_s2, gs_s2, gz_s2;
    reg signed [9:0]  k_s2;
    reg [21:0]        f_s2;

    always @(posedge clk) begin
        if (rst) begin
            v_s2 <= 1'b0;
        end else if (!stall) begin
            v_s2   <= v_s1;
            m_s2   <= m_s1;
            neg_s2 <= neg_s1;
            gs_s2  <= gs_s1;
            gz_s2  <= gz_s1;
            k_s2   <= t_comb[31:22];
            f_s2   <= t_comb[21:0];
        end
    end

    // -------------------------------------------------------------------------
    // S3: Synchronous exp2 ROM read (reset-free output register for BRAM)
    // -------------------------------------------------------------------------
    reg [37:0] exp_word_s3;
    always @(posedge clk) begin
        if (!stall) exp_word_s3 <= exp2_rom[f_s2[21:12]];
    end

    reg               v_s3;
    reg [1:0]         m_s3;
    reg               neg_s3, gs_s3, gz_s3;
    reg signed [9:0]  k_s3;
    reg [11:0]        rem_s3;

    always @(posedge clk) begin
        if (rst) begin
            v_s3 <= 1'b0;
        end else if (!stall) begin
            v_s3   <= v_s2;
            m_s3   <= m_s2;
            neg_s3 <= neg_s2;
            gs_s3  <= gs_s2;
            gz_s3  <= gz_s2;
            k_s3   <= k_s2;
            rem_s3 <= f_s2[11:0];
        end
    end

    // -------------------------------------------------------------------------
    // S4: Split 12-bit shift-add interpolation (6 + 6 terms, 0 multipliers)
    // -------------------------------------------------------------------------
    reg               v_s4;
    reg [1:0]         m_s4;
    reg               neg_s4, gs_s4, gz_s4;
    wire signed [10:0] shift_s3 = ((m_s3 == 2'd2) ? 11'sd8 : 11'sd0)
                                  - $signed({k_s3[9],k_s3});
    reg [5:0] shift_s4;
    reg [33:0] round_s4;
    reg tiny_s4, saturate_s4;
    reg [23:0]        base_s4;
    reg [19:0]        plo_s4, phi_s4;

    always @(posedge clk) begin
        if (rst) begin
            v_s4 <= 1'b0;
        end else if (!stall) begin
            v_s4    <= v_s3;
            m_s4    <= m_s3;
            neg_s4  <= neg_s3;
            gs_s4   <= gs_s3;
            gz_s4   <= gz_s3;
            shift_s4 <= shift_s3 <= 0 ? 0 : shift_s3[5:0];
            round_s4 <= shift_s3 <= 0 ? 0 : 34'd1 << (shift_s3[5:0]-1'b1);
            tiny_s4 <= shift_s3 > 33;
            saturate_s4 <= m_s3 == 2'd2 && k_s3 >= 7;
            base_s4 <= exp_word_s3[37:14];
            plo_s4  <= mul14x6(exp_word_s3[13:0], rem_s3[5:0]);
            phi_s4  <= mul14x6(exp_word_s3[13:0], rem_s3[11:6]);
        end
    end

    // -------------------------------------------------------------------------
    // S5: Combine mantissa + barrel shift by k_s4 -> Q10.22 exp_val & output
    // -------------------------------------------------------------------------
    wire [25:0] interp_sum = {6'd0, plo_s4} + {phi_s4, 6'd0} + 26'd2048;
    wire [24:0] mant_q1_23 = {1'b0, base_s4} + {11'd0, interp_sum[25:12]};
    // Use ten guard bits for the forward reduction; thousands of terms can
    // contribute significant mass even when each is below half a Q22 LSB.
    wire backward = m_s4 == 2'd2;
    wire [33:0] base_q32 = {mant_q1_23,9'b0};
    wire [33:0] rounded = (base_q32 + round_s4) >> shift_s4;
    wire [32:0] magnitude = (gz_s4 || tiny_s4) ? 0 :
                            saturate_s4 ? (gs_s4 ? 33'h080000000 : 33'h07fffffff) :
                            rounded[32:0];
    wire [31:0] exp_shifted = backward ? magnitude[31:0] :
                              ({1'b0,magnitude} + 34'd512) >> 10;
    reg [45:0] sum_full;
    assign sum_acc = sum_full[45:10] + sum_full[9];

    wire signed [31:0] signed_out = (m_s4 == 2'd2 && gs_s4) ? -$signed(exp_shifted)
                                                            :  $signed(exp_shifted);

    always @(posedge clk) begin
        if (rst) begin
            out_valid  <= 1'b0;
            out_mode   <= 2'd0;
            out_op_neg <= 1'b0;
            term_grad  <= 32'sd0;
            sum_full   <= 46'd0;
        end else if (!stall) begin
            out_valid  <= v_s4;
            out_mode   <= m_s4;
            out_op_neg <= neg_s4;
            term_grad  <= signed_out;

            if (clear_pipe[3]) begin
                sum_full <= (v_s4 && m_s4 == 2'd1) ? {13'd0,magnitude} : 46'd0;
            end else if (v_s4 && (m_s4 == 2'd1)) begin
                sum_full <= sum_full + magnitude;
            end
        end
    end

    // -------------------------------------------------------------------------
    // End-of-Row LSE Finalizer: lse_out = ln_max_in + ln(ln_acc_in)
    //   Pipelined 4 stages, 0 multipliers, uses ln_rom (1024 x 36)
    // -------------------------------------------------------------------------
    // ln(2) in Q10.22 = round(0.6931471805599453 * 2^22) = 2907270
    localparam signed [31:0] LN2_Q22 = 32'sd2907270;

    reg               ln_v1, ln_v2, ln_v3;
    reg [5:0]         ln_p1;
    reg [2:0] ln_bad;
    reg [31:0]        ln_norm1;
    reg signed [33:0] ln_max1, ln_max2, ln_max3;
    reg signed [5:0]  ln_exp2, ln_exp3;
    reg [11:0]        ln_rem2;
    reg [35:0]        ln_word2;
    reg [22:0]        ln_base3;
    reg [18:0]        ln_plo3, ln_phi3;

    wire high_bits = |ln_acc_in[35:32];
    wire [5:0] p_w = high_bits ? 6'd32 + msb32({28'd0,ln_acc_in[35:32]})
                               : {1'b0,msb32(ln_acc_in[31:0])};
    wire [35:0] normalized = ln_acc_in << (6'd35 - p_w);
    wire [31:0] norm_w = normalized[35:4];

    // Reset-free ROM read for ln_rom
    always @(posedge clk) begin
        if (!stall) ln_word2 <= ln_rom[ln_norm1[30:21]];
    end

    // Shift-add signed k * LN2_Q22 for k in [-22, +13] (6-bit signed shift-add, 0 `*`)
    function signed [31:0] mul_k_ln2;
        input signed [5:0] k_in;
        reg [5:0] ka;
        reg [31:0] acc_k;
        begin
            ka = k_in[5] ? -k_in : k_in;
            acc_k = (ka[0] ? LN2_Q22 : 32'd0)
                  + (ka[1] ? (LN2_Q22 << 1) : 32'd0)
                  + (ka[2] ? (LN2_Q22 << 2) : 32'd0)
                  + (ka[3] ? (LN2_Q22 << 3) : 32'd0)
                  + (ka[4] ? (LN2_Q22 << 4) : 32'd0);
            mul_k_ln2 = k_in[5] ? -$signed(acc_k) : $signed(acc_k);
        end
    endfunction

    wire [24:0] ln_isum = {6'd0, ln_plo3} + {ln_phi3, 6'd0} + 25'd2048;
    wire [23:0] ln_frac = {1'b0, ln_base3} + {11'd0, ln_isum[24:12]};

    always @(posedge clk) begin
        if (rst) begin
            ln_bad <= 0; ln_domain_error <= 0;
            ln_v1    <= 1'b0;
            ln_v2    <= 1'b0;
            ln_v3    <= 1'b0;
            ln_valid <= 1'b0;
            lse_out  <= 32'sd0;
        end else if (!stall) begin
            // Stage 1: CLZ + normalize
            ln_v1    <= ln_start && (ln_acc_in != 0);
            ln_bad <= {ln_bad[1:0],(ln_start && ln_acc_in == 0)};
            ln_domain_error <= ln_bad[2];
            ln_p1    <= p_w;
            ln_norm1 <= norm_w;
            ln_max1  <= ln_max_in;

            // Stage 2: ROM read latched in ln_word2
            ln_v2    <= ln_v1;
            ln_exp2  <= $signed({1'b0, ln_p1}) - 6'sd22;
            ln_rem2  <= ln_norm1[20:9];
            ln_max2  <= ln_max1;

            // Stage 3: 6+6 shift-add partial products
            ln_v3    <= ln_v2;
            ln_exp3  <= ln_exp2;
            ln_base3 <= ln_word2[35:13];
            ln_plo3  <= mul13x6(ln_word2[12:0], ln_rem2[5:0]);
            ln_phi3  <= mul13x6(ln_word2[12:0], ln_rem2[11:6]);
            ln_max3  <= ln_max2;

            // Stage 4: Final lse_out = ln_max3 + k*ln(2) + ln(1+f)
            ln_valid <= ln_v3;
            lse_out  <= ln_max3 + mul_k_ln2(ln_exp3) + $signed({8'd0, ln_frac});
        end
    end
endmodule
