`default_nettype none
`timescale 1ns / 1ps

/* This testbench just instantiates the module and makes some convenient wires
   that can be driven / tested by the cocotb test.py.
*/
module tb ();

  // Dump the signals to a FST file. You can view it with gtkwave or surfer.
  initial begin
    $dumpfile("tb.fst");
    $dumpvars(0, tb);
    #1;
  end

  // Wire up the inputs and outputs:
  reg clk;
  reg rst_n;
  reg ena;
  reg [7:0] ui_in;
  reg [7:0] uio_in;
  wire [7:0] uo_out;
  wire [7:0] uio_out;
  wire [7:0] uio_oe;
`ifdef GL_TEST
  wire VPWR = 1'b1;
  wire VGND = 1'b0;
`endif

  tt_um_r1_log8_reuse user_project (

      // Include power ports for the Gate Level test:
`ifdef GL_TEST
      .VPWR(VPWR),
      .VGND(VGND),
`endif

      .ui_in  (ui_in),    // Dedicated inputs
      .uo_out (uo_out),   // Dedicated outputs
      .uio_in (uio_in),   // IOs: Input path
      .uio_out(uio_out),  // IOs: Output path
      .uio_oe (uio_oe),   // IOs: Enable path (active high: 0=input, 1=output)
      .ena    (ena),      // enable - goes high when design is selected
      .clk    (clk),      // clock
      .rst_n  (rst_n)     // not reset
  );

`ifdef SMOKE
  initial begin
    clk = 0; ena = 1; rst_n = 0; ui_in = 0; uio_in = 0;
    #10 clk = 1; #10 clk = 0; rst_n = 1;
    for (integer i = 0; i < 16; i++) begin
      uio_in = i < 8 ? 3 : i == 8 ? 1 : i < 13 ? 2 : i == 13 ? 0 : i == 14 ? 6 : 22;
      ui_in = i == 8 ? 0 : i >= 4 && i < 8 ? 129 : 1;
      #10 clk = 1; #9;
      if ({uio_oe,uio_out} !== 0 || uo_out !== (i < 13 ? 0 : i == 13 ? 179 : i == 14 ? 1 : 255))
        $fatal(1, "cycle %0d got %h", i, uo_out);
      #1 clk = 0;
    end
    $display("PASS signed endpoints");
    $finish;
  end
`endif
endmodule
