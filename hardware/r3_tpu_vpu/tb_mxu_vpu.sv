`timescale 1ns/1ps

// Self-checking testbench verifying ZERO-BUBBLE fused R3 Log8 16x16 MXU + 16-lane VPU Epilogue:
//   Tile 0: Log8 MXU -> Q14->Q16 Rescale + Residual Add (op=0) + direct Log8 re-encode
//   Tile 1: Log8 MXU -> Q14->Q16 Rescale + Center8 Anchor Sub (op=1) + direct Log8 re-encode
module tb_mxu_vpu;
    localparam N = 16;
    localparam B = 16;

    reg clk = 0;
    always #5 clk = ~clk;

    reg rst = 1;
    reg               w_shift0 = 0, w_shift1 = 0;
    reg [N*8-1:0]     w_in_north = 0;
    reg [N-1:0]       w_sel_west = 0;
    reg [N*8-1:0]     a_in_west = 0;
    reg [N*32-1:0]    psum_in_north = 0;
    reg [N-1:0]       vpu_valid_col = 0;
    reg [N*2-1:0]     vpu_op_col = 0;
    reg [N*16-1:0]    vpu_scale_col = 0;
    reg [N*32-1:0]    vpu_aux_col = 0;

    wire [N-1:0]      out_valid_col;
    wire [N*32-1:0]   out_q16_col;
    wire [N*8-1:0]    out_log8_col;
    wire [N-1:0]      out_ovf_col;

    r3_mxu_vpu_core #(.ROWS(N), .COLS(N)) dut (
        .clk(clk), .rst(rst),
        .w_shift0(w_shift0), .w_shift1(w_shift1), .w_in_north(w_in_north),
        .w_sel_west(w_sel_west), .a_in_west(a_in_west), .psum_in_north(psum_in_north),
        .vpu_valid_col(vpu_valid_col), .vpu_op_col(vpu_op_col),
        .vpu_scale_col(vpu_scale_col), .vpu_aux_col(vpu_aux_col),
        .out_valid_col(out_valid_col), .out_q16_col(out_q16_col),
        .out_log8_col(out_log8_col), .out_ovf_col(out_ovf_col)
    );

    reg [7:0]  W0 [0:N*N-1], W1 [0:N*N-1], A0 [0:B*N-1], A1 [0:B*N-1];
    reg [15:0] S0 [0:B*N-1], S1 [0:B*N-1];
    reg [31:0] AUX0 [0:B*N-1], AUX1 [0:B*N-1];
    reg [31:0] Q0 [0:B*N-1], Q1 [0:B*N-1];
    reg [7:0]  L0 [0:B*N-1], L1 [0:B*N-1];

    integer t, r, c, b, errors, checked;
    integer col_cnt [0:N-1];
    reg signed [31:0] got_q, exp_q;
    reg [7:0] got_l, exp_l;

    initial begin
        $readmemh("w0.hex", W0); $readmemh("w1.hex", W1);
        $readmemh("a0.hex", A0); $readmemh("a1.hex", A1);
        $readmemh("s0.hex", S0); $readmemh("s1.hex", S1);
        $readmemh("aux0.hex", AUX0); $readmemh("aux1.hex", AUX1);
        $readmemh("q0.hex", Q0); $readmemh("q1.hex", Q1);
        $readmemh("l0.hex", L0); $readmemh("l1.hex", L1);

        errors = 0;
        checked = 0;
        for (c = 0; c < N; c = c + 1) col_cnt[c] = 0;

        @(negedge clk);
        @(negedge clk);
        rst = 0;

        // Cold-load W0 into bank 0 (16 cycles)
        for (t = 0; t < N; t = t + 1) begin
            @(negedge clk);
            w_shift0 = 1'b1;
            for (c = 0; c < N; c = c + 1)
                w_in_north[c*8 +: 8] = W0[(N - 1 - t) * N + c];
            @(posedge clk);
        end

        // Stream Tile 0 (op=0 RESCALE_ADD) + Tile 1 (op=1 CENTER8) back-to-back with ZERO bubbles!
        // Note: MXU output Y[b, c] appears on mxu_south AFTER posedge of cycle t_mxu = b + c + (N - 1),
        //       so it is sampled by VPU lane c on the VERY NEXT posedge t_vpu = b + c + N!
        for (t = 0; t < 2 * B + 2 * N + 12; t = t + 1) begin
            @(negedge clk);
            w_shift0 = 1'b0;
            w_shift1 = 1'b0;
            w_in_north = 0;
            w_sel_west = 0;
            a_in_west = 0;
            vpu_valid_col = 0;
            vpu_op_col = 0;
            vpu_scale_col = 0;
            vpu_aux_col = 0;

            if (t < N) begin
                w_shift1 = 1'b1;
                for (c = 0; c < N; c = c + 1)
                    w_in_north[c*8 +: 8] = W1[(N - 1 - t) * N + c];
            end

            for (r = 0; r < N; r = r + 1) begin
                if (t >= r && t < r + B) begin
                    a_in_west[r*8 +: 8] = A0[(t - r) * N + r];
                    w_sel_west[r] = 1'b0;
                end else if (t >= r + B && t < r + 2 * B) begin
                    a_in_west[r*8 +: 8] = A1[(t - r - B) * N + r];
                    w_sel_west[r] = 1'b1;
                end
            end

            // Drive streaming VLIW VPU controls aligned to MXU South exit (t = b + c + N)
            for (c = 0; c < N; c = c + 1) begin
                if (t >= c + N && t < c + N + B) begin
                    b = t - (c + N);
                    vpu_valid_col[c] = 1'b1;
                    vpu_op_col[c*2 +: 2] = 2'd0; // RESCALE_ADD
                    vpu_scale_col[c*16 +: 16] = S0[b * N + c];
                    vpu_aux_col[c*32 +: 32] = AUX0[b * N + c];
                end else if (t >= c + N + B && t < c + N + 2 * B) begin
                    b = t - (c + N + B);
                    vpu_valid_col[c] = 1'b1;
                    vpu_op_col[c*2 +: 2] = 2'd1; // CENTER8
                    vpu_scale_col[c*16 +: 16] = S1[b * N + c];
                    vpu_aux_col[c*32 +: 32] = AUX1[b * N + c];
                end
            end

            @(posedge clk);
            #1;
            for (c = 0; c < N; c = c + 1) begin
                if (out_valid_col[c]) begin
                    b = col_cnt[c];
                    col_cnt[c] = col_cnt[c] + 1;
                    got_q = $signed(out_q16_col[c*32 +: 32]);
                    got_l = out_log8_col[c*8 +: 8];
                    if (b < B) begin
                        exp_q = $signed(Q0[b * N + c]);
                        exp_l = L0[b * N + c];
                    end else begin
                        exp_q = $signed(Q1[(b - B) * N + c]);
                        exp_l = L1[(b - B) * N + c];
                    end
                    checked = checked + 1;
                    if (got_q !== exp_q || got_l !== exp_l) begin
                        $display("FAIL c=%0d beat=%0d got_q=%0d exp_q=%0d got_l=%02x exp_l=%02x",
                                 c, b, got_q, exp_q, got_l, exp_l);
                        errors = errors + 1;
                    end
                end
            end
        end

        if (errors == 0 && checked == 2 * B * N)
            $display("PASS PILLAR2 checked=%0d fused MXU+VPU Q16+Log8 outputs (0 differing bits)", checked);
        else begin
            $display("ERROR PILLAR2 errors=%0d checked=%0d", errors, checked);
            $fatal(1);
        end
        $finish;
    end
endmodule
