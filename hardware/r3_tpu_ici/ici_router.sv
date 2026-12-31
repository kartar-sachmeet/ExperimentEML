// R3 Pillar 4: TPU-Style Direct-Connect 2D/3D Torus ICI Router with Hardware In-Link
// Bit-Exact 32-bit Fixed-Point AllReduce & Log8 Peak-Max Reduction (Zero Multipliers)
//
// Directly solves R2's collective startup latency wall (docs/research/R2_MULTI_CHIP_FABRIC.md):
//   - R2 NVLink4 switched ring (alpha = 1500 ns) gained only +0.01 tok/s when doubling BW.
//   - R3 ICI replaces switched collectives with 1-cycle cut-through direct torus links
//     supporting 16 parallel 32-bit lanes (512 bits/cycle = 256 GB/s @ 500 MHz per port!):
//       op 0 = ICI_BYPASS     : 1-cycle cut-through pass-through (OCS/fault bypass or P2P)
//       op 1 = ICI_REDUCE_ADD : in-link exact signed 32-bit associative Q10/Q14 addition
//       op 2 = ICI_PEAK_MAX   : in-link 32-bit peak max for Log8 shard scale agreement
//       op 3 = ICI_GATHER_FWD : capture reduced chunk locally AND forward to next neighbor
//   - Bit-exact associativity (within 32-bit range) guarantees ZERO differing bits across
//     TP = 1, 2, 4, 8, 16 regardless of ring/torus reduction order.

module r3_ici_router #(
    parameter LANES = 16  // 16 x 32-bit = 512 bits/cycle matching Pillar 1/2 MXU columns!
)(
    input  wire                  clk,
    input  wire                  rst,
    input  wire                  valid_in,
    input  wire [1:0]            op_in,         // 0=BYPASS, 1=REDUCE_ADD, 2=PEAK_MAX, 3=GATHER_FWD
    input  wire [LANES*32-1:0]   link_in,       // Incoming beat from upstream torus neighbor
    input  wire [LANES*32-1:0]   local_in,      // Local chip MXU partial-sum or peak vector
    output reg                   valid_out,
    output reg  [LANES*32-1:0]   link_out,      // Outgoing beat to downstream torus neighbor
    output reg                   local_valid,
    output reg  [LANES*32-1:0]   local_out,     // Captured reduced beat for local VMEM/VPU
    output reg                   overflow_out   // Sticky/per-beat 32-bit signed overflow detect
);
    wire [LANES*32-1:0] comb_out;
    wire [LANES-1:0]    lane_ovf;

    genvar i;
    generate
        for (i = 0; i < LANES; i = i + 1) begin : gen_ici_lane
            wire signed [31:0] a = $signed(link_in[i*32 +: 32]);
            wire signed [31:0] b = $signed(local_in[i*32 +: 32]);
            wire signed [32:0] sum33 = {a[31], a} + {b[31], b};
            wire               ovf_i = (sum33[32] != sum33[31]);
            wire signed [31:0] max_ab = (a >= b) ? a : b;

            wire signed [31:0] res =
                (op_in == 2'd1) ? sum33[31:0] :
                (op_in == 2'd2) ? max_ab      :
                                  a; // BYPASS (0) or GATHER_FWD (3) forwards link_in

            assign comb_out[i*32 +: 32] = res;
            assign lane_ovf[i] = (op_in == 2'd1) ? ovf_i : 1'b0;
        end
    endgenerate

    always @(posedge clk) begin
        if (rst) begin
            valid_out    <= 1'b0;
            link_out     <= {(LANES*32){1'b0}};
            local_valid  <= 1'b0;
            local_out    <= {(LANES*32){1'b0}};
            overflow_out <= 1'b0;
        end else begin
            valid_out    <= valid_in;
            local_valid  <= valid_in && (op_in == 2'd3);
            overflow_out <= valid_in && (|lane_ovf);
            if (valid_in) begin
                link_out <= comb_out;
                if (op_in == 2'd3)
                    local_out <= comb_out;
            end
        end
    end
endmodule

// 8-Chip Direct-Connect Hardware Torus Ring instantiating 8 full r3_ici_router nodes
// wired point-to-point: chip[p].link_out -> chip[(p+1)%8].link_in (1-cycle hop!).
module r3_ici_ring8 #(
    parameter LANES = 16
)(
    input  wire                     clk,
    input  wire                     rst,
    input  wire [7:0]               inject_valid,  // Chip p injects its local chunk directly on link_in
    input  wire [7:0]               bypass_mask,   // Chip p in fault-bypass mode (OCS/degraded ring)
    input  wire [8*2-1:0]           op_chip,
    input  wire [8*LANES*32-1:0]    local_in_chip,
    output wire [7:0]               local_valid_chip,
    output wire [8*LANES*32-1:0]    local_out_chip,
    output wire [7:0]               ovf_chip
);
    wire [7:0]          ring_vld;
    wire [LANES*32-1:0] ring_data [0:7];

    genvar p;
    generate
        for (p = 0; p < 8; p = p + 1) begin : gen_chip
            localparam PREV = (p + 7) % 8;
            wire [1:0]          eff_op    = bypass_mask[p] ? 2'd0 : op_chip[p*2 +: 2];
            wire                eff_vld   = inject_valid[p] ? 1'b1 : ring_vld[PREV];
            wire [LANES*32-1:0] eff_link  = inject_valid[p] ? {(LANES*32){1'b0}} : ring_data[PREV];

            r3_ici_router #(.LANES(LANES)) u_router (
                .clk          (clk),
                .rst          (rst),
                .valid_in     (eff_vld),
                .op_in        (eff_op),
                .link_in      (eff_link),
                .local_in     (local_in_chip[p*LANES*32 +: LANES*32]),
                .valid_out    (ring_vld[p]),
                .link_out     (ring_data[p]),
                .local_valid  (local_valid_chip[p]),
                .local_out    (local_out_chip[p*LANES*32 +: LANES*32]),
                .overflow_out (ovf_chip[p])
            );
        end
    endgenerate
endmodule
