`timescale 1ns/1ps

// Self-checking testbench verifying end-to-end Pillar 3 Async HBM DMA -> Pillar 1 Log8 MXU:
//   - Tile 0 fetched over HBM in MX-Log4 mode (64 bits/beat -> 128 bytes total for 256 weights!)
//   - Tile 1 fetched over HBM in RAW-Log8 mode (128 bits/beat -> 256 bytes total for 256 weights!)
//     simultaneously hidden during Tile 0 compute (ZERO BUBBLES!), total HBM bytes = 384!
module tb_dma_mxu;
    localparam N = 16;
    localparam B = 16;

    reg clk = 0;
    always #5 clk = ~clk;

    reg          rst = 1;
    reg          dma_valid = 0, dma_mode = 0, target_bank = 0;
    reg [127:0]  hbm_beat = 0;
    reg [6:0]    group_bias = 0;
    reg [1:0]    step_sel = 0;
    reg [15:0]   w_sel_west = 0;
    reg [127:0]  a_in_west = 0;
    reg [511:0]  psum_in_north = 0;
    wire [511:0] psum_out_south;
    wire [15:0]  bytes_fetched;

    r3_dma_mxu_top dut (
        .clk(clk), .rst(rst),
        .dma_valid(dma_valid), .dma_mode(dma_mode), .target_bank(target_bank),
        .hbm_beat(hbm_beat), .group_bias(group_bias), .step_sel(step_sel),
        .w_sel_west(w_sel_west), .a_in_west(a_in_west), .psum_in_north(psum_in_north),
        .psum_out_south(psum_out_south), .bytes_fetched(bytes_fetched)
    );

    reg [63:0]  W0_MX4  [0:N-1];
    reg [7:0]   W0_BIAS [0:N-1];
    reg [3:0]   W0_STEP [0:N-1];
    reg [127:0] W1_RAW  [0:N-1];
    reg [7:0]   A0 [0:B*N-1], A1 [0:B*N-1];
    reg [31:0]  Y0 [0:B*N-1], Y1 [0:B*N-1];

    integer t, r, c, b, errors, checked;
    reg signed [31:0] got, exp_val;

    initial begin
        $readmemh("w0_mx4_rows.hex", W0_MX4);
        $readmemh("w0_bias.hex", W0_BIAS);
        $readmemh("w0_step.hex", W0_STEP);
        $readmemh("w1_raw_rows.hex", W1_RAW);
        $readmemh("a0.hex", A0);
        $readmemh("a1.hex", A1);
        $readmemh("y0.hex", Y0);
        $readmemh("y1.hex", Y1);

        errors = 0;
        checked = 0;
        @(negedge clk);
        @(negedge clk);
        rst = 0;

        // Phase 0: Cold-load Tile 0 over DMA in MX-Log4 mode (16 beats -> 128 bytes HBM!)
        // Note: r3_dma_unpack16 adds 1 register stage before mxu_w_shift0, so 16 valid beats + 1 drain cycle.
        for (t = 0; t < N; t = t + 1) begin
            @(negedge clk);
            dma_valid   = 1'b1;
            dma_mode    = 1'b1; // MX_LOG4!
            target_bank = 1'b0;
            hbm_beat    = {64'd0, W0_MX4[N - 1 - t]};
            group_bias  = W0_BIAS[N - 1 - t][6:0];
            step_sel    = W0_STEP[N - 1 - t][1:0];
            @(posedge clk);
        end
        // 1 cycle for final unpacked beat to shift into MXU row 0; simultaneously begin Tile 1 DMA on t=0!
        @(negedge clk);
        dma_valid = 1'b0;
        @(posedge clk);

        // Phase 1+2: ZERO-BUBBLE compute of Tile 0 (MX-Log4 unpacked!) + Tile 1 (RAW-Log8!),
        // while DMA streams Tile 1 into bank 1 at t = 0..14 (and t = -1 -> let's stream t = 0..15
        // and verify bank 1 is ready by t = 17? Wait: DMA has 1-cycle latency, so start Tile 1 DMA
        // right on the drain cycle above -> or simply issue Tile 1 DMA at t = 0..15 while B = 16
        // means row 0 finishes shifting on posedge 16, wait: PE(0,0) needs bank 1 at posedge 16!
        // Let's launch Tile 1 beat 0 on the drain cycle above so ALL 16 beats land by posedge 15!
        // Wait: let's check -> in the loop below, if we start Tile 1 beat 0 BEFORE t=0, we overlap
        // the 1-cycle DMA latency cleanly with ZERO bubbles!)
        // Let's reset and do that exact overlap cleanly!
        rst = 1;
        @(negedge clk); @(posedge clk);
        @(negedge clk); rst = 0;

        // Cold-load Tile 0 (beats 0..15), then immediately launch Tile 1 beat 0 on cycle 16 (while
        // Tile 0 beat 15 shifts into MXU row 0!) -> ZERO BUBBLES AT B = 16!
        for (t = 0; t < N; t = t + 1) begin
            @(negedge clk);
            dma_valid   = 1'b1;
            dma_mode    = 1'b1; // MX_LOG4
            target_bank = 1'b0;
            hbm_beat    = {64'd0, W0_MX4[N - 1 - t]};
            group_bias  = W0_BIAS[N - 1 - t][6:0];
            step_sel    = W0_STEP[N - 1 - t][1:0];
            @(posedge clk);
        end
        // Cycle N: Tile 0 beat 15 shifts into MXU bank0; DMA simultaneously accepts Tile 1 beat 0!
        @(negedge clk);
        dma_valid   = 1'b1;
        dma_mode    = 1'b0; // RAW_LOG8
        target_bank = 1'b1;
        hbm_beat    = W1_RAW[N - 1];
        group_bias  = 7'd0;
        step_sel    = 2'd0;
        @(posedge clk);

        // Compute loop t = 0 .. 2*B + 2*N - 1:
        // DMA delivers Tile 1 beats 1..15 at t = 0..14 -> lands in MXU bank1 by posedge t = 15!
        for (t = 0; t < 2 * B + 2 * N; t = t + 1) begin
            @(negedge clk);
            dma_valid   = 1'b0;
            dma_mode    = 1'b0;
            target_bank = 1'b1;
            hbm_beat    = 128'd0;
            w_sel_west  = 16'd0;
            a_in_west   = 128'd0;

            if (t < N - 1) begin
                dma_valid   = 1'b1;
                dma_mode    = 1'b0;
                target_bank = 1'b1;
                hbm_beat    = W1_RAW[N - 2 - t];
            end

            for (r = 0; r < N; r = r + 1) begin
                if (t >= r && t < r + B) begin
                    a_in_west[r*8 +: 8] = A0[(t - r) * N + r];
                    w_sel_west[r]       = 1'b0;
                end else if (t >= r + B && t < r + 2 * B) begin
                    a_in_west[r*8 +: 8] = A1[(t - r - B) * N + r];
                    w_sel_west[r]       = 1'b1;
                end
            end

            @(posedge clk);
            #1;
            for (c = 0; c < N; c = c + 1) begin
                if (t >= c + N - 1 && t < c + N - 1 + B) begin
                    b = t - (c + N - 1);
                    got = $signed(psum_out_south[c*32 +: 32]);
                    exp_val = $signed(Y0[b * N + c]);
                    checked = checked + 1;
                    if (got !== exp_val) begin
                        $display("FAIL DMA Tile0(MX4) b=%0d c=%0d got=%0d exp=%0d", b, c, got, exp_val);
                        errors = errors + 1;
                    end
                end else if (t >= c + N - 1 + B && t < c + N - 1 + 2 * B) begin
                    b = t - (c + N - 1 + B);
                    got = $signed(psum_out_south[c*32 +: 32]);
                    exp_val = $signed(Y1[b * N + c]);
                    checked = checked + 1;
                    if (got !== exp_val) begin
                        $display("FAIL DMA Tile1(RAW8) b=%0d c=%0d got=%0d exp=%0d", b, c, got, exp_val);
                        errors = errors + 1;
                    end
                end
            end
        end

        if (errors == 0 && checked == 2 * B * N && bytes_fetched == 16'd384)
            $display("PASS PILLAR3 checked=%0d zero-bubble DMA->MXU outputs (MX4=128B + RAW8=256B = %0dB, 0 differing bits)", checked, bytes_fetched);
        else begin
            $display("ERROR PILLAR3 errors=%0d checked=%0d bytes=%0d", errors, checked, bytes_fetched);
            $fatal(1);
        end
        $finish;
    end
endmodule
