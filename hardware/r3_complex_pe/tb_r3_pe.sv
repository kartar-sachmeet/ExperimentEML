`timescale 1ps/1ps

// Self-checking RTL & Post-Route Gate-Level Testbench for pe_r3_unified and pe_int8_complex.
//
// Supports:
//   - Behavioral RTL verification (FRAC_BITS=10 or 14)
//   - Post-route extracted gate-level verification + exact 512-cycle VCD capture
//     for OpenSTA SPEF+VCD power analysis (0 unannotated pins).
//
// Compile flags:
//   -DDUT_INT8       : test pe_int8_complex (default: pe_r3_unified)
//   -DGATE_LEVEL     : instantiate post-route flat netlist (no SV parameters)
//   -DFRAC_BITS=10   : Q10 (24b acc) or Q14 (32b acc) in RTL mode
//   -DCLK_HALF_PS=3333 : half clock period in ps (default 3333 ps -> 6666 ps / ~150 MHz,
//                        or pass -DCLK_HALF_PS=2500 for 5000 ps / 200 MHz)

module tb_r3_pe;

`ifndef FRAC_BITS
    `define FRAC_BITS 10
`endif
`ifndef CLK_HALF_PS
    `define CLK_HALF_PS 3333
`endif

    localparam int FRAC_B = `FRAC_BITS;
    localparam int ACC_W  = (FRAC_B == 10) ? 24 : 32;
    localparam int HALF_T = `CLK_HALF_PS;

    reg                     clk;
    reg                     rst;
    reg                     clear;
    reg                     acc_en;
    reg  [1:0]              mode;
    reg  [1:0]              op_sel;
    reg  [15:0]             a;
    reg  [15:0]             b;
    wire signed [ACC_W-1:0] acc_re;
    wire signed [ACC_W-1:0] acc_im;

`ifndef DUT_INT8
    wire [15:0]             sheet_out;
    wire signed [7:0]       sheet_floor_out;

    `ifdef GATE_LEVEL
        pe_r3_unified dut (
            .clk(clk),
            .rst(rst),
            .clear(clear),
            .acc_en(acc_en),
            .mode(mode),
            .op_sel(op_sel),
            .a(a),
            .b(b),
            .acc_re(acc_re),
            .acc_im(acc_im),
            .sheet_out(sheet_out),
            .sheet_floor_out(sheet_floor_out)
        );
    `else
        pe_r3_unified #(
            .FRAC_BITS(FRAC_B),
            .ACC_WIDTH(ACC_W),
            .REG_INPUTS(1'b1)
        ) dut (
            .clk(clk),
            .rst(rst),
            .clear(clear),
            .acc_en(acc_en),
            .mode(mode),
            .op_sel(op_sel),
            .a(a),
            .b(b),
            .acc_re(acc_re),
            .acc_im(acc_im),
            .sheet_out(sheet_out),
            .sheet_floor_out(sheet_floor_out)
        );
    `endif
`else
    `ifdef GATE_LEVEL
        pe_int8_complex dut (
            .clk(clk),
            .rst(rst),
            .clear(clear),
            .acc_en(acc_en),
            .mode(mode),
            .op_sel(op_sel),
            .a(a),
            .b(b),
            .acc_re(acc_re),
            .acc_im(acc_im)
        );
    `else
        pe_int8_complex #(
            .ACC_WIDTH(ACC_W),
            .REG_INPUTS(1'b1)
        ) dut (
            .clk(clk),
            .rst(rst),
            .clear(clear),
            .acc_en(acc_en),
            .mode(mode),
            .op_sel(op_sel),
            .a(a),
            .b(b),
            .acc_re(acc_re),
            .acc_im(acc_im)
        );
    `endif
`endif

    string  vec_path;
    string  vcd_path;
    integer fd;
    integer rc;
    integer cycle_idx;
    integer vcd_cycles;
    bit     vcd_enabled;
    bit     vcd_started;

    integer           v_active, v_rst, v_clear, v_acc_en, v_mode, v_op_sel;
    reg [15:0]        v_a, v_b;
    reg [ACC_W-1:0]   exp_re, exp_im;
    reg [15:0]        exp_sheet;
    reg [7:0]         exp_fl;

    initial begin
        clk         = 1'b0;
        rst         = 1'b1;
        clear       = 1'b0;
        acc_en      = 1'b0;
        mode        = 2'd0;
        op_sel      = 2'd0;
        a           = 16'd0;
        b           = 16'd0;
        cycle_idx   = 0;
        vcd_cycles  = 0;
        vcd_started = 1'b0;

        if (!$value$plusargs("vec=%s", vec_path)) begin
            $display("ERROR: missing +vec=<path>");
            $fatal(1);
        end
        vcd_enabled = ($value$plusargs("vcd=%s", vcd_path) != 0);

        fd = $fopen(vec_path, "r");
        if (fd == 0) begin
            $display("ERROR: failed to open vector file %s", vec_path);
            $fatal(1);
        end

        while (!$feof(fd)) begin
`ifndef DUT_INT8
            rc = $fscanf(fd, "%d %d %d %d %d %d %h %h %h %h %h %h\n",
                         v_active, v_rst, v_clear, v_acc_en, v_mode, v_op_sel,
                         v_a, v_b, exp_re, exp_im, exp_sheet, exp_fl);
            if (rc == 12) begin
`else
            rc = $fscanf(fd, "%d %d %d %d %d %d %h %h %h %h\n",
                         v_active, v_rst, v_clear, v_acc_en, v_mode, v_op_sel,
                         v_a, v_b, exp_re, exp_im);
            if (rc == 10) begin
`endif
                // Apply inputs on clock-low phase
                rst    = v_rst[0];
                clear  = v_clear[0];
                acc_en = v_acc_en[0];
                mode   = v_mode[1:0];
                op_sel = v_op_sel[1:0];
                a      = v_a;
                b      = v_b;

                // Start VCD capture exactly at the beginning of the 512-cycle active window
                if (vcd_enabled && v_active != 0 && !vcd_started) begin
                    $dumpfile(vcd_path);
                    $dumpvars(0, tb_r3_pe.dut);
                    vcd_started = 1'b1;
                end

                #(HALF_T);
                clk = 1'b1;
                #(HALF_T);
                clk = 1'b0;

                if (v_active != 0) begin
                    vcd_cycles = vcd_cycles + 1;
                end

                // Bit-exact 4-state check (!== catches any X/Z leakage in gate-level sim!)
                if (!v_rst[0]) begin
                    if (acc_re !== signed'(exp_re) || acc_im !== signed'(exp_im)) begin
                        $display("FAIL cycle=%0d vec=%s acc_re=%h (exp %h) acc_im=%h (exp %h)",
                                 cycle_idx, vec_path, acc_re, exp_re, acc_im, exp_im);
                        $fatal(1);
                    end
`ifndef DUT_INT8
                    if (sheet_out !== exp_sheet || sheet_floor_out !== signed'(exp_fl)) begin
                        $display("FAIL cycle=%0d vec=%s sheet_out=%h (exp %h) floor=%h (exp %h)",
                                 cycle_idx, vec_path, sheet_out, exp_sheet, sheet_floor_out, exp_fl);
                        $fatal(1);
                    end
`endif
                end
                cycle_idx = cycle_idx + 1;
            end
        end

        if (vcd_started) begin
            $dumpoff;
        end
        $fclose(fd);
        $display("PASS vec=%s total_cycles=%0d vcd_cycles=%0d", vec_path, cycle_idx, vcd_cycles);
        $finish;
    end

endmodule
