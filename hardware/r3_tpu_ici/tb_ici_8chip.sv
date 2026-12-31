`timescale 1ns/1ps

// Self-checking 8-chip hardware torus ring testbench verifying:
//   Test 1: Exact 8-chip bit-exact Q14 AllReduce (ALL 8 chips receive exact unsharded 512-bit sum!)
//   Test 2: Exact 8-chip hardware Log8 Peak-Max Reduction (ALL 8 chips receive exact 16-lane max!)
//   Test 3: Exact 7-of-8 Fault-Bypass AllReduce (Chip 3 in bypass_mask; all 7 healthy chips match!)
module tb_ici_8chip;
    localparam LANES = 16;
    localparam W512  = LANES * 32;

    reg clk = 0;
    always #5 clk = ~clk;

    reg                  rst = 1;
    reg  [7:0]           inject_valid = 0;
    reg  [7:0]           bypass_mask  = 0;
    reg  [15:0]          op_chip      = 0;
    reg  [8*W512-1:0]    local_in_chip = 0;
    wire [7:0]           local_valid_chip;
    wire [8*W512-1:0]    local_out_chip;
    wire [7:0]           ovf_chip;

    r3_ici_ring8 #(.LANES(LANES)) dut (
        .clk(clk), .rst(rst),
        .inject_valid(inject_valid), .bypass_mask(bypass_mask),
        .op_chip(op_chip), .local_in_chip(local_in_chip),
        .local_valid_chip(local_valid_chip), .local_out_chip(local_out_chip),
        .ovf_chip(ovf_chip)
    );

    reg [W512-1:0] SHARDS [0:7];
    reg [W512-1:0] PEAKS  [0:7];
    reg [W512-1:0] Y_REF  [0:0];
    reg [W512-1:0] Y_BYP3 [0:0];
    reg [W512-1:0] P_REF  [0:0];

    integer p, cyc, errors;
    reg [7:0] captured;

    // Helper task: run a full 8-chip ring AllReduce (8 reduce hops + 8 gather-broadcast hops = 16 cycles!)
    //   Cycle 0: Chip 0 injects (link_in=0, op=REDUCE_ADD/PEAK_MAX) -> chip 0 adds shard[0]
    //   Cycles 1..7: Token advances around chips 1..7 accumulating shard[1..7]
    //   Cycles 8..15: Token advances around chips 0..7 with op=GATHER_FWD so ALL 8 chips capture the exact final result!
    task run_ring_collective(
        input [1:0]      reduce_op,
        input [7:0]      byp,
        input [W512-1:0] expected_vec,
        input [8*24-1:0] label
    );
        begin
            @(negedge clk);
            rst = 1;
            inject_valid = 0;
            bypass_mask = byp;
            op_chip = 0;
            @(posedge clk);
            @(negedge clk);
            rst = 0;
            captured = 8'd0;

            for (cyc = 0; cyc < 16; cyc = cyc + 1) begin
                @(negedge clk);
                inject_valid = (cyc == 0) ? 8'b0000_0001 : 8'd0;
                for (p = 0; p < 8; p = p + 1) begin
                    if (cyc < 8)
                        op_chip[p*2 +: 2] = reduce_op;
                    else
                        op_chip[p*2 +: 2] = 2'd3; // ICI_GATHER_FWD
                end
                @(posedge clk);
                #1;
                if (ovf_chip !== 8'd0) begin
                    $display("FAIL %0s unexpected overflow=%02x at cyc=%0d", label, ovf_chip, cyc);
                    errors = errors + 1;
                end
                for (p = 0; p < 8; p = p + 1) begin
                    if (local_valid_chip[p]) begin
                        captured[p] = 1'b1;
                        if (local_out_chip[p*W512 +: W512] !== expected_vec) begin
                            $display("FAIL %0s chip=%0d mismatch!", label, p);
                            errors = errors + 1;
                        end
                    end
                end
            end

            // Verify every non-bypassed chip captured the exact result!
            for (p = 0; p < 8; p = p + 1) begin
                if (!byp[p] && !captured[p]) begin
                    $display("FAIL %0s chip=%0d did not capture!", label, p);
                    errors = errors + 1;
                end
            end
        end
    endtask

    initial begin
        $readmemh("shards.hex", SHARDS);
        $readmemh("peaks.hex", PEAKS);
        $readmemh("y_ref.hex", Y_REF);
        $readmemh("y_bypass3.hex", Y_BYP3);
        $readmemh("peak_ref.hex", P_REF);

        errors = 0;

        // Test 1: Full 8-chip Bit-Exact Q14 AllReduce (16 lanes x 32 bits = 512 bits/chip!)
        for (p = 0; p < 8; p = p + 1)
            local_in_chip[p*W512 +: W512] = SHARDS[p];
        run_ring_collective(2'd1, 8'b0000_0000, Y_REF[0], "ALLREDUCE_8CHIP");

        // Test 2: Full 8-chip Hardware Log8 Peak-Max Reduction
        for (p = 0; p < 8; p = p + 1)
            local_in_chip[p*W512 +: W512] = PEAKS[p];
        run_ring_collective(2'd2, 8'b0000_0000, P_REF[0], "PEAK_MAX_8CHIP");

        // Test 3: Degraded 7-of-8 Fault-Bypass AllReduce (Chip 3 bypassed!)
        for (p = 0; p < 8; p = p + 1)
            local_in_chip[p*W512 +: W512] = SHARDS[p];
        run_ring_collective(2'd1, 8'b0000_1000, Y_BYP3[0], "FAULT_BYPASS_CHIP3");

        if (errors == 0)
            $display("PASS PILLAR4 8-chip ICI torus: AllReduce(8/8) + PeakMax(8/8) + FaultBypass(7/8) verified (0 differing bits, 16-cycle latency)");
        else begin
            $display("ERROR PILLAR4 errors=%0d", errors);
            $fatal(1);
        end
        $finish;
    end
endmodule
