`timescale 1ns/1ps

module smoke;
    logic       clk = 1'b0;
    always #5 clk = ~clk;

    // Instance 1: paired Log8 + INT8 (WITH_INT8=1)
    logic [7:0] ui1, uio_in1;
    wire  [7:0] uo1, uio_out1, uio_oe1;
    logic       ena1, rst_n1;

    tt_um_r1_dot #(.WITH_INT8(1)) dut1 (
        .ui_in   (ui1),
        .uo_out  (uo1),
        .uio_in  (uio_in1),
        .uio_out (uio_out1),
        .uio_oe  (uio_oe1),
        .ena     (ena1),
        .clk     (clk),
        .rst_n   (rst_n1)
    );

    // Instance 2: Log8-only area-comparison configuration (WITH_INT8=0)
    logic [7:0] ui0, uio_in0;
    wire  [7:0] uo0, uio_out0, uio_oe0;
    logic       ena0, rst_n0;

    tt_um_r1_dot #(.WITH_INT8(0)) dut0 (
        .ui_in   (ui0),
        .uo_out  (uo0),
        .uio_in  (uio_in0),
        .uio_out (uio_out0),
        .uio_oe  (uio_oe0),
        .ena     (ena0),
        .clk     (clk),
        .rst_n   (rst_n0)
    );

    integer errors = 0;

    function automatic logic signed [31:0] ref_log8_prod(input logic [7:0] x, input logic [7:0] w);
        logic [7:0]  k;
        logic [14:0] coeff;
        logic [31:0] mag;
        begin
            k = {1'b0, x[6:0]} + {1'b0, w[6:0]} - 8'd2;
            case (k[2:0])
                3'd0: coeff = 15'd16384;
                3'd1: coeff = 15'd15024;
                3'd2: coeff = 15'd13777;
                3'd3: coeff = 15'd12634;
                3'd4: coeff = 15'd11585;
                3'd5: coeff = 15'd10624;
                3'd6: coeff = 15'd9742;
                3'd7: coeff = 15'd8933;
            endcase
            mag = (x[6:0] == 7'd0 || w[6:0] == 7'd0) ? 32'd0 : ({17'd0, coeff} >> k[7:3]);
            ref_log8_prod = (x[7] ^ w[7]) ? -$signed(mag) : $signed(mag);
        end
    endfunction

    function automatic logic signed [31:0] ref_int8_prod(input logic [7:0] x, input logic [7:0] w);
        logic signed [15:0] p;
        begin
            p = $signed(x) * $signed(w);
            ref_int8_prod = {{16{p[15]}}, p};
        end
    endfunction

    task automatic check_eq(input string label, input logic [31:0] got, input logic [31:0] exp);
        begin
            if (got !== exp) begin
                $display("FAIL [%s]: got=0x%08x (%0d) exp=0x%08x (%0d)", label, got, $signed(got), exp, $signed(exp));
                errors = errors + 1;
            end
        end
    endtask

    task automatic tick;
        begin
            @(posedge clk);
            #1;
            check_eq("dut1 uio_out", {24'd0, uio_out1}, 32'd0);
            check_eq("dut1 uio_oe",  {24'd0, uio_oe1},  32'd0);
            check_eq("dut0 uio_out", {24'd0, uio_out0}, 32'd0);
            check_eq("dut0 uio_oe",  {24'd0, uio_oe0},  32'd0);
        end
    endtask

    task automatic step1(input logic [7:0] op_byte, input logic [7:0] data_byte);
        begin
            uio_in1 = op_byte;
            ui1     = data_byte;
            #1;
            tick();
        end
    endtask

    task automatic step0(input logic [7:0] op_byte, input logic [7:0] data_byte);
        begin
            uio_in0 = op_byte;
            ui0     = data_byte;
            #1;
            tick();
        end
    endtask

    task automatic read_sum1(output logic signed [31:0] val);
        logic [7:0] b0, b1, b2, b3;
        begin
            uio_in1 = 8'hA4; #1; b0 = uo1;
            uio_in1 = 8'h55; #1; b1 = uo1;
            uio_in1 = 8'hF6; #1; b2 = uo1;
            uio_in1 = 8'h37; #1; b3 = uo1;
            val = $signed({b3, b2, b1, b0});
        end
    endtask

    task automatic read_sum0(output logic signed [31:0] val);
        logic [7:0] b0, b1, b2, b3;
        begin
            uio_in0 = 8'h14; #1; b0 = uo0;
            uio_in0 = 8'h25; #1; b1 = uo0;
            uio_in0 = 8'h36; #1; b2 = uo0;
            uio_in0 = 8'h47; #1; b3 = uo0;
            val = $signed({b3, b2, b1, b0});
        end
    endtask

    logic [7:0] lx [0:15];
    logic [7:0] lw [0:15];
    logic [7:0] ix [0:15];
    logic [7:0] iw [0:15];
    logic signed [31:0] exp_sum, got_sum;
    integer i;

    initial begin
        // Directed Log8 vectors: negative early first product, zeros (+0/-0),
        // max mag, all k[2:0] 0..7, large shift -> 0, mixed signs.
        lx[0]  = 8'h81; lw[0]  = 8'h01; // -16384 (early negative first product)
        lx[1]  = 8'h00; lw[1]  = 8'h01; // 0 (+0)
        lx[2]  = 8'h80; lw[2]  = 8'h81; // 0 (-0)
        lx[3]  = 8'h01; lw[3]  = 8'h02; // k=1 (+15024)
        lx[4]  = 8'h02; lw[4]  = 8'h02; // k=2 (+13777)
        lx[5]  = 8'h82; lw[5]  = 8'h03; // k=3 (-12634)
        lx[6]  = 8'h03; lw[6]  = 8'h03; // k=4 (+11585)
        lx[7]  = 8'h83; lw[7]  = 8'h84; // k=5 (+10624)
        lx[8]  = 8'h04; lw[8]  = 8'h84; // k=6 (-9742)
        lx[9]  = 8'h84; lw[9]  = 8'h05; // k=7 (-8933)
        lx[10] = 8'h09; lw[10] = 8'h01; // k=8 (+8192)
        lx[11] = 8'h11; lw[11] = 8'h89; // k=24 (-2048)
        lx[12] = 8'h40; lw[12] = 8'h40; // k=126 -> shift >= 15 -> 0
        lx[13] = 8'h7f; lw[13] = 8'h7f; // max codes -> 0
        lx[14] = 8'h81; lw[14] = 8'h01; // -16384
        lx[15] = 8'h85; lw[15] = 8'h06; // k=9 (-7512) -> net negative sum

        // Directed INT8 vectors: signed extremes, zeros, net negative sum.
        ix[0]  = 8'h80; iw[0]  = 8'h7f; // -128 *  127 = -16256 (early negative first)
        ix[1]  = 8'h80; iw[1]  = 8'h80; // -128 * -128 = +16384
        ix[2]  = 8'h7f; iw[2]  = 8'h7f; //  127 *  127 = +16129
        ix[3]  = 8'h00; iw[3]  = 8'h80; //    0 * -128 = 0
        ix[4]  = 8'hff; iw[4]  = 8'h01; //   -1 *    1 = -1
        ix[5]  = 8'h81; iw[5]  = 8'h7f; // -127 *  127 = -16129
        ix[6]  = 8'h80; iw[6]  = 8'h7f; // -128 *  127 = -16256
        ix[7]  = 8'hc0; iw[7]  = 8'h40; //  -64 *   64 = -4096
        ix[8]  = 8'h12; iw[8]  = 8'h34; //   18 *   52 = +936
        ix[9]  = 8'hed; iw[9]  = 8'h23; //  -19 *   35 = -665
        ix[10] = 8'h80; iw[10] = 8'h01; // -128 *    1 = -128
        ix[11] = 8'h7f; iw[11] = 8'h80; //  127 * -128 = -16256
        ix[12] = 8'h01; iw[12] = 8'hff; //    1 *   -1 = -1
        ix[13] = 8'h55; iw[13] = 8'haa; //   85 *  -86 = -7310
        ix[14] = 8'h80; iw[14] = 8'h7e; // -128 *  126 = -16128
        ix[15] = 8'hfe; iw[15] = 8'h03; //   -2 *    3 = -6

        // -----------------------------------------------------------------
        // 1. Synchronous reset while disabled (ena=0) on both DUTs
        // -----------------------------------------------------------------
        ena1 = 1'b0; rst_n1 = 1'b0; ui1 = 8'hFF; uio_in1 = 8'hFF;
        ena0 = 1'b0; rst_n0 = 1'b0; ui0 = 8'hFF; uio_in0 = 8'hFF;
        tick();
        check_eq("dut1 uo_out while ena=0", {24'd0, uo1}, 32'h00);
        check_eq("dut0 uo_out while ena=0", {24'd0, uo0}, 32'h00);

        rst_n1 = 1'b1; ena1 = 1'b1; uio_in1 = 8'hF0; ui1 = 8'h00;
        rst_n0 = 1'b1; ena0 = 1'b1; uio_in0 = 8'hE0; ui0 = 8'h00;
        #1;
        check_eq("dut1 status post-reset", {24'd0, uo1}, 32'hA0);
        check_eq("dut0 status post-reset", {24'd0, uo0}, 32'hA0);
        uio_in1 = 8'h88; #1; check_eq("dut1 count post-reset", {24'd0, uo1}, 32'd0);
        read_sum1(got_sum); check_eq("dut1 sum before done", got_sum, 32'd0);

        // Verify opcodes 9..15 output 0
        for (i = 9; i <= 15; i = i + 1) begin
            uio_in1 = 8'h50 | i[7:0];
            #1;
            check_eq("dut1 op 9..15 zero", {24'd0, uo1}, 32'd0);
        end

        // -----------------------------------------------------------------
        // 2. Pre-start data commands ignored
        // -----------------------------------------------------------------
        step1(8'h32, 8'h81); // load before start -> ignored
        step1(8'h43, 8'h01); // commit before start -> ignored
        uio_in1 = 8'h00; #1; check_eq("dut1 status after pre-start ops", {24'd0, uo1}, 32'hA0);
        uio_in1 = 8'h08; #1; check_eq("dut1 count after pre-start ops",  {24'd0, uo1}, 32'd0);

        // -----------------------------------------------------------------
        // 3. Full 16-term Log8 dot on dut1 with edge cases
        // -----------------------------------------------------------------
        // Start Log8 with non-zero upper nibble and non-zero ui_in[7:1]
        step1(8'hF1, 8'hFE);
        uio_in1 = 8'hC0; #1; check_eq("dut1 status after Log8 start", {24'd0, uo1}, 32'hA0);

        // Early first product right after start (consecutive load -> commit)
        exp_sum = 32'sd0;
        step1(8'hA2, lx[0]);
        uio_in1 = 8'h00; #1; check_eq("dut1 loaded=1", {24'd0, uo1}, 32'hA2);
        // Check idle gating while loaded (not committing)
        check_eq("idle log8_x zero", {24'd0, dut1.u_log8.x}, 32'd0);
        check_eq("idle int8_x zero", {24'd0, dut1.gen_int8.u_int8.x}, 32'd0);

        // Commit pair 0 and check unused INT8 lane inputs are zeroed during Log8 commit
        uio_in1 = 8'hB3; ui1 = lw[0];
        #1;
        check_eq("log8 commit x", {24'd0, dut1.u_log8.x}, {24'd0, lx[0]});
        check_eq("log8 commit w", {24'd0, dut1.u_log8.w}, {24'd0, lw[0]});
        check_eq("unused int8 x zero during log8", {24'd0, dut1.gen_int8.u_int8.x}, 32'd0);
        check_eq("unused int8 w zero during log8", {24'd0, dut1.gen_int8.u_int8.w}, 32'd0);
        tick();
        exp_sum = exp_sum + ref_log8_prod(lx[0], lw[0]);

        // Commit without load must be ignored
        step1(8'h03, 8'h01);
        uio_in1 = 8'h08; #1; check_eq("count unchanged on unloaded commit", {24'd0, uo1}, 32'd1);

        // Overwrite pending x (load dummy then load real lx[1])
        step1(8'h02, 8'h01);
        step1(8'h02, lx[1]);
        // Mid-dot ena=0 freeze while loaded=1
        ena1 = 1'b0;
        uio_in1 = 8'h01; ui1 = 8'h01; #1; check_eq("ena=0 uo_out zero mid-dot", {24'd0, uo1}, 32'h00);
        tick();
        uio_in1 = 8'h03; ui1 = 8'h01; #1; check_eq("ena=0 uo_out zero commit attempt", {24'd0, uo1}, 32'h00);
        tick();
        ena1 = 1'b1;
        uio_in1 = 8'h00; #1; check_eq("status preserved after ena=0", {24'd0, uo1}, 32'hA2);
        uio_in1 = 8'h08; #1; check_eq("count preserved after ena=0",  {24'd0, uo1}, 32'd1);

        // Now commit pair 1 (uses overwritten lx[1])
        step1(8'h03, lw[1]);
        exp_sum = exp_sum + ref_log8_prod(lx[1], lw[1]);

        // Mid-dot reads (4..7 must be 0 before done; clocking reads leaves state intact)
        read_sum1(got_sum); check_eq("sum zero mid-dot", got_sum, 32'd0);
        step1(8'h04, 8'hFF);
        step1(8'h08, 8'hFF);
        step1(8'h09, 8'hFF);
        uio_in1 = 8'h08; #1; check_eq("count after read clocks", {24'd0, uo1}, 32'd2);

        // Remaining pairs 2..14, then pause ena=0 right before 16th commit
        for (i = 2; i < 15; i = i + 1) begin
            step1(8'h02, lx[i]);
            step1(8'h03, lw[i]);
            exp_sum = exp_sum + ref_log8_prod(lx[i], lw[i]);
        end
        step1(8'h02, lx[15]);
        ena1 = 1'b0; uio_in1 = 8'h03; ui1 = lw[15];
        #1; check_eq("ena=0 before 16th commit zeros uo_out", {24'd0, uo1}, 32'h00);
        tick(); // disabled commit must not fire
        ena1 = 1'b1;
        uio_in1 = 8'h00; #1; check_eq("still not done after disabled 16th", {24'd0, uo1}, 32'hA2);
        uio_in1 = 8'h08; #1; check_eq("count still 15 after disabled 16th", {24'd0, uo1}, 32'd15);
        step1(8'h03, lw[15]);
        exp_sum = exp_sum + ref_log8_prod(lx[15], lw[15]);

        // Immediately after 16th commit (no extra clock): done=1, count=16, exact sum
        uio_in1 = 8'h00; #1; check_eq("log8 done status", {24'd0, uo1}, 32'hA1);
        uio_in1 = 8'h08; #1; check_eq("log8 done count",  {24'd0, uo1}, 32'd16);
        read_sum1(got_sum); check_eq("log8 exact 16-term sum", got_sum, exp_sum);

        // Post-done data commands ignored; done sticky
        step1(8'h02, 8'h01);
        step1(8'h03, 8'h01);
        uio_in1 = 8'h00; #1; check_eq("log8 done sticky status", {24'd0, uo1}, 32'hA1);
        uio_in1 = 8'h08; #1; check_eq("log8 done sticky count",  {24'd0, uo1}, 32'd16);
        read_sum1(got_sum); check_eq("log8 sum intact after post-done ops", got_sum, exp_sum);

        // Post-done ena=0 freeze & zero outputs
        ena1 = 1'b0; uio_in1 = 8'h04; #1; check_eq("ena=0 zeros read", {24'd0, uo1}, 32'h00);
        tick();
        ena1 = 1'b1;
        read_sum1(got_sum); check_eq("log8 sum intact after ena=0", got_sum, exp_sum);

        // -----------------------------------------------------------------
        // 4. Full 16-term INT8 dot on dut1 (started directly from done=1)
        // -----------------------------------------------------------------
        step1(8'hD1, 8'hFF); // ui_in[0]=1 -> INT8
        uio_in1 = 8'h00; #1; check_eq("int8 start status", {24'd0, uo1}, 32'hA4);
        uio_in1 = 8'h08; #1; check_eq("int8 start count",  {24'd0, uo1}, 32'd0);
        read_sum1(got_sum); check_eq("int8 sum zero after start", got_sum, 32'd0);

        exp_sum = 32'sd0;
        for (i = 0; i < 16; i = i + 1) begin
            step1(8'h02, ix[i]);
            uio_in1 = 8'h03; ui1 = iw[i];
            #1;
            check_eq("unused log8 x zero during int8", {24'd0, dut1.u_log8.x}, 32'd0);
            check_eq("unused log8 w zero during int8", {24'd0, dut1.u_log8.w}, 32'd0);
            tick();
            exp_sum = exp_sum + ref_int8_prod(ix[i], iw[i]);
        end

        uio_in1 = 8'h00; #1; check_eq("int8 done status", {24'd0, uo1}, 32'hA5);
        uio_in1 = 8'h08; #1; check_eq("int8 done count",  {24'd0, uo1}, 32'd16);
        read_sum1(got_sum); check_eq("int8 exact 16-term sum", got_sum, exp_sum);

        // -----------------------------------------------------------------
        // 5. Mid-dot abort/restart clears partial state (no contamination)
        // -----------------------------------------------------------------
        step1(8'h01, 8'h00); // Log8
        for (i = 0; i < 5; i = i + 1) begin
            step1(8'h02, 8'h01);
            step1(8'h03, 8'h01);
        end
        step1(8'h02, 8'h81); // pending x left loaded
        step1(8'h01, 8'h01); // abort & restart fresh INT8
        uio_in1 = 8'h00; #1; check_eq("abort restart status", {24'd0, uo1}, 32'hA4);
        uio_in1 = 8'h08; #1; check_eq("abort restart count",  {24'd0, uo1}, 32'd0);
        // Commit without load must be ignored after abort
        step1(8'h03, 8'h7f);
        uio_in1 = 8'h08; #1; check_eq("abort cleared loaded", {24'd0, uo1}, 32'd0);
        // Complete 16 pairs of (+1 * +2 = +2) -> +32
        for (i = 0; i < 16; i = i + 1) begin
            step1(8'h02, 8'h01);
            step1(8'h03, 8'h02);
        end
        read_sum1(got_sum); check_eq("post-abort clean int8 sum", got_sum, 32'sd32);

        // -----------------------------------------------------------------
        // 6. Reset safety: reset while committing (ena=1) and while disabled (ena=0)
        // -----------------------------------------------------------------
        step1(8'h01, 8'h01);
        step1(8'h02, 8'h7f);
        // Assert rst_n=0 while op=3 (commit) with ena=1
        rst_n1 = 1'b0; uio_in1 = 8'h03; ui1 = 8'h7f;
        tick();
        rst_n1 = 1'b1; uio_in1 = 8'h00; #1;
        check_eq("reset during commit status", {24'd0, uo1}, 32'hA0);
        check_eq("reset during commit log8_sum", dut1.log8_sum, 32'd0);
        check_eq("reset during commit int8_sum", dut1.gen_int8.int8_sum, 32'd0);

        // Run a partial dot then reset while ena=0
        step1(8'h01, 8'h01);
        step1(8'h02, 8'h7f);
        step1(8'h03, 8'h7f);
        ena1 = 1'b0; rst_n1 = 1'b0; uio_in1 = 8'h00;
        tick();
        rst_n1 = 1'b1; ena1 = 1'b1; uio_in1 = 8'h00; #1;
        check_eq("reset while ena=0 status", {24'd0, uo1}, 32'hA0);
        uio_in1 = 8'h08; #1; check_eq("reset while ena=0 count", {24'd0, uo1}, 32'd0);
        check_eq("reset while ena=0 int8_sum", dut1.gen_int8.int8_sum, 32'd0);

        // -----------------------------------------------------------------
        // 7. WITH_INT8=0 configuration checks on dut0
        // -----------------------------------------------------------------
        // Command 1 selecting INT8 before start is ignored entirely
        step0(8'h01, 8'h01);
        step0(8'h02, 8'h01);
        step0(8'h03, 8'h01);
        uio_in0 = 8'h00; #1; check_eq("dut0 pre-start INT8 ignored status", {24'd0, uo0}, 32'hA0);
        uio_in0 = 8'h08; #1; check_eq("dut0 pre-start INT8 ignored count",  {24'd0, uo0}, 32'd0);

        // Start Log8 on dut0, do 4 pairs, load 5th x, then try INT8 start mid-dot
        step0(8'h01, 8'h00);
        exp_sum = 32'sd0;
        for (i = 0; i < 4; i = i + 1) begin
            step0(8'h02, lx[i]);
            step0(8'h03, lw[i]);
            exp_sum = exp_sum + ref_log8_prod(lx[i], lw[i]);
        end
        step0(8'h02, lx[4]);
        step0(8'h01, 8'h01); // MUST be ignored completely!
        uio_in0 = 8'h00; #1; check_eq("dut0 mid-dot INT8 ignored status", {24'd0, uo0}, 32'hA2);
        uio_in0 = 8'h08; #1; check_eq("dut0 mid-dot INT8 ignored count",  {24'd0, uo0}, 32'd4);
        // Commit 5th pair using preserved lx[4], then remaining 5..15
        step0(8'h03, lw[4]);
        exp_sum = exp_sum + ref_log8_prod(lx[4], lw[4]);
        for (i = 5; i < 16; i = i + 1) begin
            step0(8'h02, lx[i]);
            step0(8'h03, lw[i]);
            exp_sum = exp_sum + ref_log8_prod(lx[i], lw[i]);
        end
        uio_in0 = 8'h00; #1; check_eq("dut0 log8 done status", {24'd0, uo0}, 32'hA1);
        read_sum0(got_sum); check_eq("dut0 log8 exact sum", got_sum, exp_sum);

        // Command 1 selecting INT8 after done is also ignored entirely
        step0(8'h01, 8'hFF);
        uio_in0 = 8'h00; #1; check_eq("dut0 post-done INT8 ignored status", {24'd0, uo0}, 32'hA1);
        uio_in0 = 8'h08; #1; check_eq("dut0 post-done INT8 ignored count",  {24'd0, uo0}, 32'd16);
        read_sum0(got_sum); check_eq("dut0 sum intact after ignored INT8 start", got_sum, exp_sum);

        if (errors == 0) begin
            $display("PASS: tt_um_r1_dot smoke bench (WITH_INT8=1 and WITH_INT8=0)");
        end else begin
            $display("FAIL: %0d error(s)", errors);
            $fatal(1);
        end
        $finish;
    end
endmodule
