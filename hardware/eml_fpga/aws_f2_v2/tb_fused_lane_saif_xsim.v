`timescale 1ns/1ps
// tb_fused_lane_saif_xsim.v -- Cycle-accurate Vivado xsim testbench for eml_fused_signed4_lane
// Streams 512 forward shifted-exp terms + 512 backward LogMuP/Signed4 gradient terms at 250 MHz
// (4.0 ns period) to generate real switching activity for Vivado SAIF-annotated pJ/op sign-off.

module tb_fused_lane_saif_xsim;
    reg clk = 1'b0;
    always #2.0 clk = ~clk; // 250.0 MHz

    reg         rst = 1'b1;
    reg         in_valid = 1'b0;
    reg  [1:0]  mode = 2'd0;
    reg         op_neg = 1'b0;
    reg         g_sign = 1'b0;
    reg         g_zero = 1'b0;
    reg         clear_acc = 1'b0;
    reg  signed [31:0] x_in = 32'sd0;
    reg  signed [31:0] w_in = 32'sd0;
    reg  signed [33:0] ref_lse = 34'sd0;
    reg  signed [31:0] ln_abs_g = 32'sd0;

    wire        out_valid;
    wire [1:0]  out_mode;
    wire        out_op_neg;
    wire signed [31:0] term_grad;
    wire signed [33:0] max_u;
    wire [35:0]        sum_acc;

    reg         ln_start = 1'b0;
    reg  [35:0] ln_acc_in = 36'd0;
    reg  signed [33:0] ln_max_in = 34'sd0;
    wire        ln_valid;
    wire signed [33:0] lse_out;
    reg         stall = 1'b0;
    wire        ln_domain_error;

    eml_fused_signed4_lane dut (
        .clk(clk),
        .rst(rst),
        .in_valid(in_valid),
        .mode(mode),
        .op_neg(op_neg),
        .g_sign(g_sign),
        .g_zero(g_zero),
        .clear_acc(clear_acc),
        .x_in(x_in),
        .w_in(w_in),
        .ref_lse(ref_lse),
        .ln_abs_g(ln_abs_g),
        .out_valid(out_valid),
        .out_mode(out_mode),
        .out_op_neg(out_op_neg),
        .term_grad(term_grad),
        .max_u(max_u),
        .sum_acc(sum_acc),
        .ln_start(ln_start),
        .ln_acc_in(ln_acc_in),
        .ln_max_in(ln_max_in),
        .ln_valid(ln_valid),
        .lse_out(lse_out),
        .stall(stall),
        .ln_domain_error(ln_domain_error)
    );

    integer k;
    integer valid_outputs = 0;
    integer fd;
    reg [31:0] lfsr = 32'hACE1_2026;

    always @(posedge clk) begin
        if (!rst && out_valid) begin
            valid_outputs <= valid_outputs + 1;
        end
    end

    initial begin
        repeat (6) @(posedge clk);
        rst <= 1'b0;
        clear_acc <= 1'b1;
        @(posedge clk);
        clear_acc <= 1'b0;

        // Phase 1: 512 Forward Shifted-Exp Accumulation Terms (CPI = 1.0)
        ref_lse <= 34'sd8388608; // +2.0 in Q12.22
        for (k = 0; k < 512; k = k + 1) begin
            lfsr = {lfsr[30:0], lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0]};
            in_valid <= 1'b1;
            mode     <= 2'd1;
            op_neg   <= k[0];
            // Bounded Q10.22 inputs: xt in (-1, 1), w in (-4, +1.5)
            x_in     <= $signed({{10{lfsr[21]}}, lfsr[21:0]});
            w_in     <= $signed({{9{lfsr[30]}}, lfsr[30:8]});
            @(posedge clk);
        end

        // Trigger LSE row finalizer
        in_valid  <= 1'b0;
        ln_acc_in <= sum_acc;
        ln_max_in <= ref_lse;
        ln_start  <= 1'b1;
        @(posedge clk);
        ln_start  <= 1'b0;
        repeat (8) @(posedge clk);

        // Phase 2: 512 Mode-2 Signed Exp / Adjoint Terms (LogMuP_Sinh2 / B1 Backward, CPI = 1.0)
        ref_lse  <= 34'sd0;
        ln_abs_g <= 32'sd0;
        for (k = 0; k < 512; k = k + 1) begin
            lfsr = {lfsr[30:0], lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0]};
            in_valid <= 1'b1;
            mode     <= 2'd2;
            op_neg   <= k[0];
            g_sign   <= k[1];
            g_zero   <= 1'b0;
            // Audited non-saturating Q10.22 bound: |w +- xt| < 4.30685
            x_in     <= $signed({{10{lfsr[21]}}, lfsr[21:0]});
            w_in     <= $signed({{10{lfsr[29]}}, lfsr[29:8]});
            @(posedge clk);
        end
        in_valid <= 1'b0;
        repeat (12) @(posedge clk);

        fd = $fopen("xsim_fused_lane_verification.json", "w");
        $fwrite(fd, "{\n");
        $fwrite(fd, "  \"testbench\": \"tb_fused_lane_saif_xsim\",\n");
        $fwrite(fd, "  \"streamed_terms\": 1024,\n");
        $fwrite(fd, "  \"valid_outputs\": %0d,\n", valid_outputs);
        $fwrite(fd, "  \"ln_domain_error\": %0d,\n", ln_domain_error);
        $fwrite(fd, "  \"last_lse_out_q12_22\": %0d,\n", lse_out);
        $fwrite(fd, "  \"last_term_grad_q8_24\": %0d\n", term_grad);
        $fwrite(fd, "}\n");
        $fclose(fd);
        $finish;
    end
endmodule
