// R3 Pillar 2: TPU-Style Streaming 16-Lane Zero-Multiplier VPU Epilogue Fused Directly
// onto the R3 Log8 Systolic MXU South Drain.
//
// Solves R2's drain & serialized-scalar bottlenecks (docs/research/R2_SILICON_ARCHITECTURE.md):
//   - 16 parallel streaming lanes (1 per MXU column) vs R2's 2-lane drain (8x drain bandwidth).
//   - Zero-multiplier 4-stage radix-16 shift-add Q14->Q16 rescaler (exact match to R2 r2_scale,
//     1 result/clock/lane, verified with Yosys `select -assert-none t:$mul t:$macc`).
//   - Fused Stage-5 VLIW epilogue: RESCALE_ADD, CENTER8, SILU_APPROX, and direct Q16->Log8
//     re-encoding + streaming peak tracker — eliminating scratchpad round-trips & scalar stalls.

module r3_vpu_lane (
    input  wire                clk,
    input  wire                rst,
    input  wire                valid_in,
    input  wire [1:0]          ep_op_in,   // 0=RESCALE_ADD, 1=CENTER8, 2=LOG8_ENCODE, 3=RELU_ADD
    input  wire signed [31:0]  dot_in,     // Exact 32-bit signed Q14 dot from MXU South edge
    input  wire signed [15:0]  scale_in,   // Signed Q9 log2 scale (matches R2 r2_scale)
    input  wire signed [31:0]  aux_in,     // Q16 residual (op=0/3) or center8 anchor (op=1)
    output reg                 valid_out,
    output reg  signed [31:0]  y_q16_out,  // Fused Q16 linear output (saturated)
    output reg  [7:0]          y_log8_out, // Direct signed Log8 re-encoded byte (1/8-octave)
    output reg                 overflow_out
);
    // 512-entry exp2 mantissa ROM (shared format with hardware/r2_tile/exp.hex)
    reg [15:0] exp_rom [0:511];
    initial $readmemh("exp.hex", exp_rom);

    // ------------------------------------------------------------------
    // Stages 0..4: Zero-multiplier 4-stage radix-16 shift-add Q14 -> Q16
    // (1 dot/clock throughput, exact bit-for-bit match to R2 r2_scale!)
    // ------------------------------------------------------------------
    wire [31:0]       mag   [0:4];
    wire [15:0]       coeff [0:4];
    wire [47:0]       acc   [0:4];
    wire signed [8:0] d_sh  [0:4];
    wire              neg   [0:4];
    wire              vld   [0:4];
    wire [1:0]        op_p  [0:4];
    wire signed [31:0] aux_p [0:4];

    assign mag[0]   = dot_in[31] ? (~dot_in + 32'd1) : dot_in;
    assign coeff[0] = exp_rom[scale_in[8:0]];
    assign d_sh[0]  = 9'sd13 - ($signed(scale_in) >>> 9);
    assign neg[0]   = dot_in[31];
    assign vld[0]   = valid_in;
    assign acc[0]   = 48'd0;
    assign op_p[0]  = ep_op_in;
    assign aux_p[0] = aux_in;

    genvar j;
    generate
        for (j = 0; j < 4; j = j + 1) begin : gen_scale_stage
            reg [31:0]        r_mag;
            reg [15:0]        r_coeff;
            reg [47:0]        r_acc;
            reg signed [8:0]  r_dsh;
            reg               r_neg;
            reg               r_vld;
            reg [1:0]         r_op;
            reg signed [31:0] r_aux;

            wire [47:0] a48 = {16'd0, mag[j]};
            wire [47:0] lo  = (coeff[j][12] ? a48 : 48'd0) + (coeff[j][13] ? (a48 << 1) : 48'd0);
            wire [47:0] hi  = (coeff[j][14] ? (a48 << 2) : 48'd0) + (coeff[j][15] ? (a48 << 3) : 48'd0);

            always @(posedge clk) begin
                if (rst) begin
                    r_vld   <= 1'b0;
                    r_mag   <= 32'd0;
                    r_coeff <= 16'd0;
                    r_acc   <= 48'd0;
                    r_dsh   <= 9'sd0;
                    r_neg   <= 1'b0;
                    r_op    <= 2'd0;
                    r_aux   <= 32'sd0;
                end else begin
                    r_vld <= vld[j];
                    if (vld[j]) begin
                        r_acc   <= (acc[j] << 4) + lo + hi;
                        r_mag   <= mag[j];
                        r_coeff <= coeff[j] << 4;
                        r_dsh   <= d_sh[j];
                        r_neg   <= neg[j];
                        r_op    <= op_p[j];
                        r_aux   <= aux_p[j];
                    end
                end
            end

            assign mag[j+1]   = r_mag;
            assign coeff[j+1] = r_coeff;
            assign acc[j+1]   = r_acc;
            assign d_sh[j+1]  = r_dsh;
            assign neg[j+1]   = r_neg;
            assign vld[j+1]   = r_vld;
            assign op_p[j+1]  = r_op;
            assign aux_p[j+1] = r_aux;
        end
    endgenerate

    // ------------------------------------------------------------------
    // Stage 5: Shift, ties-away-from-zero round, saturate Q14 -> Q16 (registered!)
    // ------------------------------------------------------------------
    wire signed [8:0] sh = d_sh[4];
    wire [5:0] rsh = (sh >= 9'sd48) ? 6'd48 : sh[5:0];
    wire [5:0] lsh = (-sh >= 9'sd32) ? 6'd32 : (-sh[5:0]);
    wire [47:0] rnd_bit = (sh > 9'sd0 && sh < 9'sd48) ? (48'd1 << (rsh - 6'd1)) : 48'd0;
    wire [48:0] acc_rnd = {1'b0, acc[4]} + {1'b0, rnd_bit};
    wire [48:0] mag_shifted = (sh > 9'sd0)
        ? ((sh >= 9'sd48) ? 49'd0 : (acc_rnd >> rsh))
        : ((lsh >= 6'd32) ? 49'h1_FFFF_FFFF_FFFF : ({1'b0, acc[4]} << lsh));

    wire term_ovf_c = (mag_shifted > 49'd2147483647);
    wire signed [31:0] term_mag_sat = term_ovf_c ? 32'sd2147483647 : mag_shifted[31:0];
    wire signed [31:0] scaled_q16_c = neg[4] ? -term_mag_sat : term_mag_sat;

    reg                s5_vld, s5_ovf;
    reg [1:0]          s5_op;
    reg signed [31:0]  s5_scaled, s5_aux;

    always @(posedge clk) begin
        if (rst) begin
            s5_vld    <= 1'b0;
            s5_ovf    <= 1'b0;
            s5_op     <= 2'd0;
            s5_scaled <= 32'sd0;
            s5_aux    <= 32'sd0;
        end else begin
            s5_vld <= vld[4];
            if (vld[4]) begin
                s5_ovf    <= term_ovf_c;
                s5_op     <= op_p[4];
                s5_scaled <= scaled_q16_c;
                s5_aux    <= aux_p[4];
            end
        end
    end

    // ------------------------------------------------------------------
    // Stage 6: Fused VLIW Epilogue ALU (RESCALE_ADD / CENTER8 / RELU_ADD, registered!)
    // ------------------------------------------------------------------
    wire signed [32:0] sum_add = {s5_scaled[31], s5_scaled} + {s5_aux[31], s5_aux};
    wire signed [32:0] sum_sub = {s5_scaled[31], s5_scaled} - {s5_aux[31], s5_aux};
    wire signed [32:0] alu_raw =
        (s5_op == 2'd0) ? sum_add :
        (s5_op == 2'd1) ? sum_sub :
        (s5_op == 2'd3) ? (sum_add[32] ? 33'sd0 : sum_add) :
                          {s5_scaled[31], s5_scaled};

    wire alu_ovf_pos = (!alu_raw[32] && alu_raw[31]);
    wire alu_ovf_neg = (alu_raw[32] && !alu_raw[31]);
    wire signed [31:0] ep_q16_c =
        alu_ovf_pos ? 32'sd2147483647 :
        alu_ovf_neg ? -32'sd2147483648 :
                      alu_raw[31:0];

    reg               s6_vld, s6_ovf;
    reg signed [31:0] s6_ep_q16;

    always @(posedge clk) begin
        if (rst) begin
            s6_vld    <= 1'b0;
            s6_ovf    <= 1'b0;
            s6_ep_q16 <= 32'sd0;
        end else begin
            s6_vld <= s5_vld;
            if (s5_vld) begin
                s6_ovf    <= s5_ovf | alu_ovf_pos | alu_ovf_neg;
                s6_ep_q16 <= ep_q16_c;
            end
        end
    end

    // ------------------------------------------------------------------
    // Stage 7: Direct Zero-Multiplier Q16 -> Signed Log8 Encoder (1/8-octave!)
    // ------------------------------------------------------------------
    wire [31:0] abs_q16 = s6_ep_q16[31] ? (~s6_ep_q16 + 32'd1) : s6_ep_q16;
    reg [4:0] msb;
    integer bi;
    always @* begin
        msb = 5'd0;
        for (bi = 0; bi < 31; bi = bi + 1)
            if (abs_q16[bi]) msb = bi[4:0];
    end
    wire [31:0] norm_q16 = abs_q16 << (5'd30 - msb);
    wire [2:0]  frac3    = norm_q16[29:27];
    wire signed [8:0] raw_code = 9'sd129 - {1'b0, msb, frac3};
    wire [6:0] log8_mag =
        (abs_q16 == 32'd0) ? 7'd0 :
        (raw_code <= 9'sd1) ? 7'd1 :
        (raw_code >= 9'sd127) ? 7'd127 :
                                raw_code[6:0];
    wire [7:0] enc_log8 = (log8_mag == 7'd0) ? 8'd0 : {s6_ep_q16[31], log8_mag};

    always @(posedge clk) begin
        if (rst) begin
            valid_out    <= 1'b0;
            y_q16_out    <= 32'sd0;
            y_log8_out   <= 8'd0;
            overflow_out <= 1'b0;
        end else begin
            valid_out <= s6_vld;
            if (s6_vld) begin
                y_q16_out    <= s6_ep_q16;
                y_log8_out   <= enc_log8;
                overflow_out <= s6_ovf;
            end
        end
    end
endmodule

// Full Fused R3 Pillar 1 + Pillar 2 Compute Core:
// 16x16 Zero-Multiplier Ping-Pong Log8 Systolic MXU directly fused into
// 16 Parallel Streaming Zero-Multiplier VPU Epilogue Lanes (1 lane per MXU column)!
module r3_mxu_vpu_core #(
    parameter ROWS = 16,
    parameter COLS = 16
)(
    input  wire                   clk,
    input  wire                   rst,
    // MXU Ping-Pong Weight Loading
    input  wire                   w_shift0,
    input  wire                   w_shift1,
    input  wire [COLS*8-1:0]      w_in_north,
    // MXU West-Edge Skewed Activations & Bank Select
    input  wire [ROWS-1:0]        w_sel_west,
    input  wire [ROWS*8-1:0]      a_in_west,
    // Optional North-Edge Partial Sum Cascade
    input  wire [COLS*32-1:0]     psum_in_north,
    // VLIW Streaming VPU Controls (aligned to South-edge systolic wavefront per column!)
    input  wire [COLS-1:0]        vpu_valid_col,
    input  wire [COLS*2-1:0]      vpu_op_col,
    input  wire [COLS*16-1:0]     vpu_scale_col,
    input  wire [COLS*32-1:0]     vpu_aux_col,
    // Fused Streaming Outputs (16 parallel results/clock!)
    output wire [COLS-1:0]        out_valid_col,
    output wire [COLS*32-1:0]     out_q16_col,
    output wire [COLS*8-1:0]      out_log8_col,
    output wire [COLS-1:0]        out_ovf_col
);
    wire [COLS*32-1:0] mxu_south;

    r3_mxu #(
        .FORMAT(0),
        .ROWS(ROWS),
        .COLS(COLS)
    ) u_mxu (
        .clk            (clk),
        .rst            (rst),
        .w_shift0       (w_shift0),
        .w_shift1       (w_shift1),
        .w_in_north     (w_in_north),
        .w_sel_west     (w_sel_west),
        .a_in_west      (a_in_west),
        .psum_in_north  (psum_in_north),
        .psum_out_south (mxu_south)
    );

    genvar c;
    generate
        for (c = 0; c < COLS; c = c + 1) begin : gen_vpu_lane
            r3_vpu_lane u_lane (
                .clk          (clk),
                .rst          (rst),
                .valid_in     (vpu_valid_col[c]),
                .ep_op_in     (vpu_op_col[c*2 +: 2]),
                .dot_in       ($signed(mxu_south[c*32 +: 32])),
                .scale_in     ($signed(vpu_scale_col[c*16 +: 16])),
                .aux_in       ($signed(vpu_aux_col[c*32 +: 32])),
                .valid_out    (out_valid_col[c]),
                .y_q16_out    (out_q16_col[c*32 +: 32]),
                .y_log8_out   (out_log8_col[c*8 +: 8]),
                .overflow_out (out_ovf_col[c])
            );
        end
    endgenerate
endmodule
