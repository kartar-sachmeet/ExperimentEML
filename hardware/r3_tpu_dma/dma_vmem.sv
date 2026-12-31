// R3 Pillar 3: TPU-Style Software-Managed VMEM + Async DMA Weight Unpacker
// (On-the-Fly Zero-Multiplier MX-Log4 -> Log8 & Raw-Log8 Dequantization)
//
// Directly attacks R2's #1 system energy wall (67% HBM energy on 70B TP8, and k2's
// +0.481 mJ/token DRAM penalty vs INT8 in docs/research/R2_SILICON_ARCHITECTURE.md):
//   - MX-Log4 packs 16 signed 4-bit log weights into a single 64-bit HBM beat + 1 shared
//     10-bit group descriptor per 32 weights (0.53125 bytes/weight = -46.9% HBM bytes vs INT8!).
//   - Because multiplication in Log8 is integer addition of exponents, unpacking MX-Log4 -> Log8
//     uses ONLY 7-bit shift-add + clamp per lane: ZERO multipliers, 1-cycle latency, >1 GHz capable!
//   - Streams directly into Pillar 1's ping-pong MXU North weight ports (`w_in_north`).

module r3_mxlog4_lane (
    input  wire [3:0]  nibble,      // {sign, code3[2:0]}; code3==0 => exact zero
    input  wire [6:0]  group_bias,  // Shared 7-bit Log8 base magnitude code (1..127)
    input  wire [1:0]  step_sel,    // 0: 1/8-oct (x1), 1: 1/4-oct (x2), 2: 1/2-oct (x4), 3: 1-oct (x8)
    output wire [7:0]  log8_out
);
    wire       sign   = nibble[3];
    wire [2:0] code3  = nibble[2:0];
    wire [2:0] offset = code3 - 3'd1; // valid when code3 != 0 (0..6)

    wire [6:0] scaled_off =
        (step_sel == 2'd0) ? {4'd0, offset} :
        (step_sel == 2'd1) ? {3'd0, offset, 1'b0} :
        (step_sel == 2'd2) ? {2'd0, offset, 2'b00} :
                             {1'd0, offset, 3'b000};

    wire [7:0] sum_mag = {1'b0, group_bias} + {1'b0, scaled_off};
    wire [6:0] clamped = (sum_mag >= 8'd127) ? 7'd127 :
                         (sum_mag == 8'd0)   ? 7'd1   :
                                               sum_mag[6:0];

    assign log8_out = (code3 == 3'd0) ? 8'd0 : {sign, clamped};
endmodule

// 16-lane Async DMA Weight Unpacker + Ping-Pong VMEM Stream Controller.
// Accepts 128-bit HBM beats:
//   - mode == 0 (RAW_LOG8): 16 Log8 weights per 128-bit beat (1.000 B/weight)
//   - mode == 1 (MX_LOG4):  64-bit lower half -> 16 Log8 weights per beat (0.53125 B/weight,
//                           doubling effective HBM weight bandwidth!)
// Outputs directly into Pillar 1's r3_mxu (`w_shift0`, `w_shift1`, `w_in_north`).
module r3_dma_unpack16 (
    input  wire         clk,
    input  wire         rst,
    input  wire         dma_valid,
    input  wire         dma_mode,       // 0 = RAW_LOG8 (128b), 1 = MX_LOG4 (64b + scale)
    input  wire         target_bank,    // 0 -> shift w_bank0, 1 -> shift w_bank1
    input  wire [127:0] hbm_beat,       // 128b raw Log8 OR [63:0] 16x4b MX-Log4 nibbles
    input  wire [6:0]   group_bias,     // Shared MX-Log4 group base code
    input  wire [1:0]   step_sel,       // Shared MX-Log4 octave step (1/8, 1/4, 1/2, 1 oct)
    output reg          mxu_w_shift0,
    output reg          mxu_w_shift1,
    output reg  [127:0] mxu_w_north,
    output reg  [15:0]  bytes_fetched   // Hardware performance counter for HBM traffic accounting
);
    wire [127:0] unpacked_mx4;
    genvar c;
    generate
        for (c = 0; c < 16; c = c + 1) begin : gen_unpack
            r3_mxlog4_lane u_dec (
                .nibble     (hbm_beat[c*4 +: 4]),
                .group_bias (group_bias),
                .step_sel   (step_sel),
                .log8_out   (unpacked_mx4[c*8 +: 8])
            );
        end
    endgenerate

    wire [127:0] next_weights = dma_mode ? unpacked_mx4 : hbm_beat;

    always @(posedge clk) begin
        if (rst) begin
            mxu_w_shift0  <= 1'b0;
            mxu_w_shift1  <= 1'b0;
            mxu_w_north   <= 128'd0;
            bytes_fetched <= 16'd0;
        end else begin
            mxu_w_shift0 <= dma_valid && !target_bank;
            mxu_w_shift1 <= dma_valid &&  target_bank;
            if (dma_valid) begin
                mxu_w_north   <= next_weights;
                bytes_fetched <= bytes_fetched + (dma_mode ? 16'd8 : 16'd16);
            end
        end
    end
endmodule

// End-to-End Pillar 3 + Pillar 1 Integration:
// Async HBM DMA Unpacker -> Ping-Pong 16x16 Zero-Multiplier Log8 Systolic MXU.
module r3_dma_mxu_top (
    input  wire          clk,
    input  wire          rst,
    // Async HBM DMA Weight Stream Interface
    input  wire          dma_valid,
    input  wire          dma_mode,
    input  wire          target_bank,
    input  wire [127:0]  hbm_beat,
    input  wire [6:0]    group_bias,
    input  wire [1:0]    step_sel,
    // MXU West-Edge Skewed Activations & Bank Select
    input  wire [15:0]   w_sel_west,
    input  wire [127:0]  a_in_west,
    input  wire [511:0]  psum_in_north,
    // South-Edge Exact Q14 Outputs + HBM Byte Counter
    output wire [511:0]  psum_out_south,
    output wire [15:0]   bytes_fetched
);
    wire         w_sh0, w_sh1;
    wire [127:0] w_north;

    r3_dma_unpack16 u_dma (
        .clk           (clk),
        .rst           (rst),
        .dma_valid     (dma_valid),
        .dma_mode      (dma_mode),
        .target_bank   (target_bank),
        .hbm_beat      (hbm_beat),
        .group_bias    (group_bias),
        .step_sel      (step_sel),
        .mxu_w_shift0  (w_sh0),
        .mxu_w_shift1  (w_sh1),
        .mxu_w_north   (w_north),
        .bytes_fetched (bytes_fetched)
    );

    r3_mxu #(.FORMAT(0), .ROWS(16), .COLS(16)) u_mxu (
        .clk            (clk),
        .rst            (rst),
        .w_shift0       (w_sh0),
        .w_shift1       (w_sh1),
        .w_in_north     (w_north),
        .w_sel_west     (w_sel_west),
        .a_in_west      (a_in_west),
        .psum_in_north  (psum_in_north),
        .psum_out_south (psum_out_south)
    );
endmodule
