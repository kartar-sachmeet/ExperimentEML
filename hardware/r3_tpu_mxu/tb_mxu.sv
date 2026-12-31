`timescale 1ns/1ps

// Self-checking testbench verifying ZERO-BUBBLE ping-pong double-buffered 16x16 systolic MXU
// across Log8 (FORMAT=0), INT8 (FORMAT=1), and BF16 (FORMAT=2).
module tb_mxu #(parameter FORMAT = 0);
    localparam N = 16;
    localparam B = 16;
    localparam W = (FORMAT == 2) ? 16 : 8;

    reg clk = 0;
    always #5 clk = ~clk;

    reg rst = 1;
    reg            w_shift0 = 0;
    reg            w_shift1 = 0;
    reg [N*W-1:0]  w_in_north = 0;
    reg [N-1:0]    w_sel_west = 0;
    reg [N*W-1:0]  a_in_west = 0;
    reg [N*32-1:0] psum_in_north = 0;
    wire [N*32-1:0] psum_out_south;

    r3_mxu #(.FORMAT(FORMAT), .ROWS(N), .COLS(N)) dut (
        .clk(clk), .rst(rst),
        .w_shift0(w_shift0), .w_shift1(w_shift1), .w_in_north(w_in_north),
        .w_sel_west(w_sel_west), .a_in_west(a_in_west),
        .psum_in_north(psum_in_north), .psum_out_south(psum_out_south)
    );

    reg [W-1:0]  W0 [0:N*N-1];
    reg [W-1:0]  W1 [0:N*N-1];
    reg [W-1:0]  A0 [0:B*N-1];
    reg [W-1:0]  A1 [0:B*N-1];
    reg [31:0]   Y0 [0:B*N-1];
    reg [31:0]   Y1 [0:B*N-1];

    integer t, r, c, b, errors, checked;
    reg signed [31:0] got, exp_val;

    initial begin
        if (FORMAT == 0) begin
            $readmemh("log8_w0.hex", W0); $readmemh("log8_w1.hex", W1);
            $readmemh("log8_a0.hex", A0); $readmemh("log8_a1.hex", A1);
            $readmemh("log8_y0.hex", Y0); $readmemh("log8_y1.hex", Y1);
        end else if (FORMAT == 1) begin
            $readmemh("int8_w0.hex", W0); $readmemh("int8_w1.hex", W1);
            $readmemh("int8_a0.hex", A0); $readmemh("int8_a1.hex", A1);
            $readmemh("int8_y0.hex", Y0); $readmemh("int8_y1.hex", Y1);
        end else if (FORMAT == 2) begin
            $readmemh("bf16_w0.hex", W0); $readmemh("bf16_w1.hex", W1);
            $readmemh("bf16_a0.hex", A0); $readmemh("bf16_a1.hex", A1);
            $readmemh("bf16_y0.hex", Y0); $readmemh("bf16_y1.hex", Y1);
        end else begin
            $readmemh("fp8_w0.hex", W0); $readmemh("fp8_w1.hex", W1);
            $readmemh("fp8_a0.hex", A0); $readmemh("fp8_a1.hex", A1);
            $readmemh("fp8_y0.hex", Y0); $readmemh("fp8_y1.hex", Y1);
        end

        errors = 0;
        checked = 0;
        @(negedge clk);
        @(negedge clk);
        rst = 0;

        // Phase 0: Cold-load W0 into bank 0 (N = 16 cycles, bottom row first: N-1 down to 0)
        for (t = 0; t < N; t = t + 1) begin
            @(negedge clk);
            w_shift0 = 1'b1;
            for (c = 0; c < N; c = c + 1)
                w_in_north[c*W +: W] = W0[(N - 1 - t) * N + c];
            @(posedge clk);
        end

        // Phase 1+2: ZERO-BUBBLE stream of Tile 0 (bank 0, b=0..15) immediately followed by
        //            Tile 1 (bank 1, b=0..15), while W1 loads into bank 1 during cycles t = 0..15!
        for (t = 0; t < 2 * B + 2 * N; t = t + 1) begin
            @(negedge clk);
            w_shift0   = 1'b0;
            w_shift1   = 1'b0;
            w_in_north = 0;
            w_sel_west = 0;
            a_in_west  = 0;

            // 1. Background weight load of W1 into bank 1 during t = 0..N-1 (completely hidden!)
            if (t < N) begin
                w_shift1 = 1'b1;
                for (c = 0; c < N; c = c + 1)
                    w_in_north[c*W +: W] = W1[(N - 1 - t) * N + c];
            end

            // 2. Skewed West-edge activations & bank select (ZERO bubbles between Tile 0 and Tile 1!)
            for (r = 0; r < N; r = r + 1) begin
                if (t >= r && t < r + B) begin
                    a_in_west[r*W +: W] = A0[(t - r) * N + r];
                    w_sel_west[r]       = 1'b0;
                end else if (t >= r + B && t < r + 2 * B) begin
                    a_in_west[r*W +: W] = A1[(t - r - B) * N + r];
                    w_sel_west[r]       = 1'b1;
                end
            end

            @(posedge clk);
            #1;
            // 3. Check South-edge outputs: Y[b, c] appears after posedge of t = b + c + (N - 1)
            for (c = 0; c < N; c = c + 1) begin
                if (t >= c + N - 1 && t < c + N - 1 + B) begin
                    b = t - (c + N - 1);
                    got = $signed(psum_out_south[c*32 +: 32]);
                    exp_val = $signed(Y0[b * N + c]);
                    checked = checked + 1;
                    if (got !== exp_val) begin
                        $display("FAIL FMT=%0d Tile0 b=%0d c=%0d got=%0d exp=%0d", FORMAT, b, c, got, exp_val);
                        errors = errors + 1;
                    end
                end else if (t >= c + N - 1 + B && t < c + N - 1 + 2 * B) begin
                    b = t - (c + N - 1 + B);
                    got = $signed(psum_out_south[c*32 +: 32]);
                    exp_val = $signed(Y1[b * N + c]);
                    checked = checked + 1;
                    if (got !== exp_val) begin
                        $display("FAIL FMT=%0d Tile1 b=%0d c=%0d got=%0d exp=%0d", FORMAT, b, c, got, exp_val);
                        errors = errors + 1;
                    end
                end
            end
        end

        if (errors == 0 && checked == 2 * B * N)
            $display("PASS FMT=%0d checked=%0d zero-bubble outputs (0 differing bits)", FORMAT, checked);
        else begin
            $display("ERROR FMT=%0d errors=%0d checked=%0d", FORMAT, errors, checked);
            $fatal(1);
        end
        $finish;
    end
endmodule
