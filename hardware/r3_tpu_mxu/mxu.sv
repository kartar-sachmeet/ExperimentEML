// R3 Pillar 1: TPU-Style 2D Weight-Stationary Zero-Multiplier Log8 Systolic Array (MXU)
//
// Architectural improvements over R2 broadcast tile (hardware/r2_tile/tile.sv):
//   1. Nearest-neighbor systolic dataflow (fanout = 1 on all activation and partial-sum
//      datapaths; eliminates R2's 64-way global activation broadcast tree).
//   2. Ping-pong double-buffered stationary weights (`w_bank0` / `w_bank1`, selected by
//      systolic `w_sel` token travelling with `a_in`) enabling ZERO-BUBBLE back-to-back
//      tile execution whenever B >= N (load W1 into bank1 while computing Tile 0 on bank0).
//   3. Bit-exact Log8 Q14 product matching hardware/r1_local/pe.sv with ZERO inferred
//      multipliers or MACC cells (verified by Yosys `select -assert-none t:$mul t:$macc`).

module r3_mxu_pe #(
    parameter FORMAT = 0, // 0=Log8 (zero-mul), 1=INT8, 2=BF16, 3=OCP FP8 E4M3
    localparam W = (FORMAT == 2) ? 16 : 8
)(
    input  wire                clk,
    input  wire                rst,
    // Ping-pong double-buffered weight shift chains (North -> South)
    input  wire                w_shift0,
    input  wire                w_shift1,
    input  wire [W-1:0]        w0_in,
    input  wire [W-1:0]        w1_in,
    output reg  [W-1:0]        w0_out,
    output reg  [W-1:0]        w1_out,
    // Systolic activation + active bank select wavefront (West -> East)
    input  wire                w_sel_in,
    input  wire [W-1:0]        a_in,
    output reg                 w_sel_out,
    output reg  [W-1:0]        a_out,
    // Systolic exact 32-bit signed Q14 partial sum (North -> South)
    input  wire signed [31:0]  psum_in,
    output reg  signed [31:0]  psum_out
);
    wire [W-1:0] w_use = w_sel_in ? w1_out : w0_out;

    // Combinational product matching hardware/r1_local/pe.sv bit-for-bit
    wire signed [31:0] term;
    generate
        if (FORMAT == 0) begin : gen_log8
            wire [7:0] k = {1'b0, a_in[6:0]} + {1'b0, w_use[6:0]} - 8'd2;
            reg [14:0] coeff;
            always @* case (k[2:0])
                3'd0: coeff = 15'd16384;
                3'd1: coeff = 15'd15024;
                3'd2: coeff = 15'd13777;
                3'd3: coeff = 15'd12634;
                3'd4: coeff = 15'd11585;
                3'd5: coeff = 15'd10624;
                3'd6: coeff = 15'd9742;
                3'd7: coeff = 15'd8933;
            endcase
            wire [31:0] mag = (a_in[6:0] == 7'd0 || w_use[6:0] == 7'd0)
                ? 32'd0 : ({17'd0, coeff} >> k[7:3]);
            assign term = (a_in[7] ^ w_use[7]) ? -$signed(mag) : $signed(mag);
        end else if (FORMAT == 1) begin : gen_int8
            wire signed [15:0] p = $signed(a_in) * $signed(w_use);
            assign term = {{16{p[15]}}, p};
        end else if (FORMAT == 2) begin : gen_bf16
            wire [15:0] p = {1'b1, a_in[6:0]} * {1'b1, w_use[6:0]};
            wire [7:0]  k = 8'd254 - a_in[14:7] - w_use[14:7];
            wire [31:0] mag = (a_in[14:7] == 8'd0 || w_use[14:7] == 8'd0)
                ? 32'd0 : ({16'd0, p} >> k);
            assign term = (a_in[15] ^ w_use[15]) ? -$signed(mag) : $signed(mag);
        end else begin : gen_fp8_e4m3
            // Real OCP FP8 E4M3 (1s, 4e bias=7, 3m; full normal + subnormal support)
            // Exact Q14 product: p = ma * mw (4x4->8b), value = p * 2^(esum - 20)
            // In Q14 (scale 2^14): shift = esum - 6 (right-shift if esum < 6, left-shift if >= 6).
            wire [3:0] ea = a_in[6:3];
            wire [3:0] ew = w_use[6:3];
            wire [3:0] ma = (ea == 4'd0) ? {1'b0, a_in[2:0]}  : {1'b1, a_in[2:0]};
            wire [3:0] mw = (ew == 4'd0) ? {1'b0, w_use[2:0]} : {1'b1, w_use[2:0]};
            wire [7:0] p  = ma * mw;
            wire [3:0] ea_eff = (ea == 4'd0) ? 4'd1 : ea;
            wire [3:0] ew_eff = (ew == 4'd0) ? 4'd1 : ew;
            wire [4:0] esum   = {1'b0, ea_eff} + {1'b0, ew_eff}; // 2..30
            wire [31:0] mag = (esum < 5'd6)
                ? ({24'd0, p} >> (5'd6 - esum))
                : ({24'd0, p} << (esum - 5'd6));
            assign term = (a_in[7] ^ w_use[7]) ? -$signed(mag) : $signed(mag);
        end
    endgenerate

    always @(posedge clk) begin
        if (rst) begin
            w0_out    <= {W{1'b0}};
            w1_out    <= {W{1'b0}};
            a_out     <= {W{1'b0}};
            w_sel_out <= 1'b0;
            psum_out  <= 32'sd0;
        end else begin
            if (w_shift0) w0_out <= w0_in;
            if (w_shift1) w1_out <= w1_in;
            a_out     <= a_in;
            w_sel_out <= w_sel_in;
            psum_out  <= psum_in + term;
        end
    end
endmodule

// Parameterized ROWS x COLS Weight-Stationary Ping-Pong Systolic MXU.
// Default 16x16 = 256 PEs for apples-to-apples comparison vs R2's 64x4 = 256-PE tile.
module r3_mxu #(
    parameter FORMAT = 0,
    parameter ROWS   = 16,
    parameter COLS   = 16,
    localparam W     = (FORMAT == 2) ? 16 : 8
)(
    input  wire                   clk,
    input  wire                   rst,
    // Ping-pong bank shift enables & North-edge weight data
    input  wire                   w_shift0,
    input  wire                   w_shift1,
    input  wire [COLS*W-1:0]      w_in_north,
    // West-edge skewed activations & bank-select wavefront
    input  wire [ROWS-1:0]        w_sel_west,
    input  wire [ROWS*W-1:0]      a_in_west,
    // Optional North-edge partial-sum cascade (0 for standalone tile, or chain MXUs)
    input  wire [COLS*32-1:0]     psum_in_north,
    // South-edge skewed 32-bit exact Q14 matrix-multiply outputs
    output wire [COLS*32-1:0]     psum_out_south
);
    wire [W-1:0]       a_bus     [0:ROWS-1][0:COLS];
    wire               sel_bus   [0:ROWS-1][0:COLS];
    wire [W-1:0]       w0_bus    [0:ROWS][0:COLS-1];
    wire [W-1:0]       w1_bus    [0:ROWS][0:COLS-1];
    wire signed [31:0] p_bus     [0:ROWS][0:COLS-1];

    genvar r, c;
    generate
        for (r = 0; r < ROWS; r = r + 1) begin : gen_west
            assign a_bus[r][0]   = a_in_west[r*W +: W];
            assign sel_bus[r][0] = w_sel_west[r];
        end
        for (c = 0; c < COLS; c = c + 1) begin : gen_north_south
            assign w0_bus[0][c] = w_in_north[c*W +: W];
            assign w1_bus[0][c] = w_in_north[c*W +: W];
            assign p_bus[0][c]  = $signed(psum_in_north[c*32 +: 32]);
            assign psum_out_south[c*32 +: 32] = p_bus[ROWS][c];
        end
        for (r = 0; r < ROWS; r = r + 1) begin : gen_row
            for (c = 0; c < COLS; c = c + 1) begin : gen_col
                r3_mxu_pe #(
                    .FORMAT(FORMAT)
                ) u_pe (
                    .clk       (clk),
                    .rst       (rst),
                    .w_shift0  (w_shift0),
                    .w_shift1  (w_shift1),
                    .w0_in     (w0_bus[r][c]),
                    .w1_in     (w1_bus[r][c]),
                    .w0_out    (w0_bus[r+1][c]),
                    .w1_out    (w1_bus[r+1][c]),
                    .w_sel_in  (sel_bus[r][c]),
                    .a_in      (a_bus[r][c]),
                    .w_sel_out (sel_bus[r][c+1]),
                    .a_out     (a_bus[r][c+1]),
                    .psum_in   (p_bus[r][c]),
                    .psum_out  (p_bus[r+1][c])
                );
            end
        end
    endgenerate
endmodule
