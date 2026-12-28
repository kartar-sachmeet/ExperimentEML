// Extended Hamming(22,16) SEC-DED ECC for FP16 Block Scale Protection
// Synthesizable Verilog-2005 (compatible with Icarus Verilog 13.0 and Yosys 0.69).
//
// Codeword layout cw[21:0]:
//   1-based pos 1..21 -> cw[0..20] (standard Hamming(21,16) with parity at powers of 2)
//   1-based pos 22    -> cw[21]    (overall even parity bit covering cw[20:0])
//
// Guarantees:
//   - Corrects 22/22 (100%) single-bit upsets (single_err=1, double_err=0, data_out exact)
//   - Detects  231/231 (100%) double-bit upsets (single_err=0, double_err=1)
//   - Fail-safe: whenever double_err=1 the word is uncorrectable and data_out is forced to 0,
//     so a tile multiplies by scale 0.0 instead of by a corrupted FP16 scale.
//   - Odd-weight (>=3) upsets whose syndrome (22..31) names no codeword bit are also reported
//     uncorrectable. Other >=3-bit upsets can still miscorrect, as in any SEC-DED code.
`timescale 1ns/1ps

module hamming22_16_enc (
    input  wire [15:0] d,
    output wire [21:0] cw
);
    wire p0 = d[0] ^ d[1] ^ d[3] ^ d[4] ^ d[6] ^ d[8] ^ d[10] ^ d[11] ^ d[13] ^ d[15];
    wire p1 = d[0] ^ d[2] ^ d[3] ^ d[5] ^ d[6] ^ d[9] ^ d[10] ^ d[12] ^ d[13];
    wire p2 = d[1] ^ d[2] ^ d[3] ^ d[7] ^ d[8] ^ d[9] ^ d[10] ^ d[14] ^ d[15];
    wire p3 = d[4] ^ d[5] ^ d[6] ^ d[7] ^ d[8] ^ d[9] ^ d[10];
    wire p4 = d[11] ^ d[12] ^ d[13] ^ d[14] ^ d[15];

    wire [20:0] h21 = {
        d[15], d[14], d[13], d[12], d[11], p4,
        d[10], d[9],  d[8],  d[7],  d[6],  d[5], d[4], p3,
        d[3],  d[2],  d[1],  p2,
        d[0],  p1,    p0
    };
    wire p_all = ^h21;
    assign cw = {p_all, h21};
endmodule

module hamming22_16_dec (
    input  wire [21:0] cw,
    output wire [15:0] data_out,
    output wire        single_err,
    output wire        double_err
);
    wire [4:0] syn;
    assign syn[0] = cw[0] ^ cw[2] ^ cw[4] ^ cw[6] ^ cw[8] ^ cw[10] ^ cw[12] ^ cw[14] ^ cw[16] ^ cw[18] ^ cw[20];
    assign syn[1] = cw[1] ^ cw[2] ^ cw[5] ^ cw[6] ^ cw[9] ^ cw[10] ^ cw[13] ^ cw[14] ^ cw[17] ^ cw[18];
    assign syn[2] = cw[3] ^ cw[4] ^ cw[5] ^ cw[6] ^ cw[11] ^ cw[12] ^ cw[13] ^ cw[14] ^ cw[19] ^ cw[20];
    assign syn[3] = cw[7] ^ cw[8] ^ cw[9] ^ cw[10] ^ cw[11] ^ cw[12] ^ cw[13] ^ cw[14];
    assign syn[4] = cw[15] ^ cw[16] ^ cw[17] ^ cw[18] ^ cw[19] ^ cw[20];

    wire p_err = ^cw;
    wire syn_nz = |syn;

    wire syn_valid = (syn <= 5'd21);
    assign single_err = p_err & syn_valid;
    assign double_err = p_err ? ~syn_valid : syn_nz;

    wire do_fix = single_err & syn_nz;
    reg [20:0] fix_mask;
    always @(*) begin
        fix_mask = 21'd0;
        if (do_fix) begin
            fix_mask = (21'd1 << (syn - 5'd1));
        end
    end

    wire [20:0] cw_corr = cw[20:0] ^ fix_mask;

    assign data_out = {16{~double_err}} & {
        cw_corr[20], cw_corr[19], cw_corr[18], cw_corr[17], cw_corr[16],
        cw_corr[14], cw_corr[13], cw_corr[12], cw_corr[11], cw_corr[10], cw_corr[9], cw_corr[8],
        cw_corr[6],  cw_corr[5],  cw_corr[4],
        cw_corr[2]
    };
endmodule

// Standalone registered Hamming(22,16) unit for isolated IHP SG13G2 area/power/delay characterization.
module hamming22_16_unit (
    input  wire        clk,
    input  wire        rst,
    input  wire        we,
    input  wire [15:0] scale_in,
    output wire [15:0] scale_out,
    output wire        ecc_single_err,
    output wire        ecc_double_err
);
    wire [21:0] cw_in;
    reg  [21:0] scale_ecc_reg;

    hamming22_16_enc u_enc (.d(scale_in), .cw(cw_in));

    always @(posedge clk) begin
        if (rst) scale_ecc_reg <= 22'd0;
        else if (we) scale_ecc_reg <= cw_in;
    end

    hamming22_16_dec u_dec (
        .cw(scale_ecc_reg),
        .data_out(scale_out),
        .single_err(ecc_single_err),
        .double_err(ecc_double_err)
    );
endmodule
