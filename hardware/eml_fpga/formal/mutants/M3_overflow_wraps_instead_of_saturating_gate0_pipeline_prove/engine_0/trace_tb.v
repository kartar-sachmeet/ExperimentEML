`ifndef VERILATOR
module testbench;
  reg [4095:0] vcdfile;
  reg clock;
`else
module testbench(input clock, output reg genclock);
  initial genclock = 1;
`endif
  reg genclock = 1;
  reg [31:0] cycle = 0;
  reg [31:0] PI_x_lin;
  reg [29:0] PI_y_word;
  reg [0:0] PI_rst;
  reg [0:0] PI_in_valid;
  wire [0:0] PI_clk = clock;
  eml_gate0_guard UUT (
    .x_lin(PI_x_lin),
    .y_word(PI_y_word),
    .rst(PI_rst),
    .in_valid(PI_in_valid),
    .clk(PI_clk)
  );
`ifndef VERILATOR
  initial begin
    if ($value$plusargs("vcd=%s", vcdfile)) begin
      $dumpfile(vcdfile);
      $dumpvars(0, testbench);
    end
    #5 clock = 0;
    while (genclock) begin
      #5 clock = 0;
      #5 clock = 1;
    end
  end
`endif
  initial begin
`ifndef VERILATOR
    #1;
`endif
    // UUT.$auto$async2sync.\cc:107:execute$396  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$408  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$426  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$432  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$438  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$444  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$450  = 1'b0;
    // UUT.$auto$async2sync.\cc:116:execute$400  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$406  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$412  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$418  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$424  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$430  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$436  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$442  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$448  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$454  = 1'b1;
    UUT._witness_.anyinit_procdff_314 = 1'b0;
    UUT._witness_.anyinit_procdff_315 = 1'b0;
    UUT._witness_.anyinit_procdff_316 = 1'b0;
    UUT._witness_.anyinit_procdff_317 = 1'b0;
    UUT._witness_.anyinit_procdff_318 = 1'b0;
    UUT._witness_.anyinit_procdff_319 = 1'b0;
    UUT._witness_.anyinit_procdff_320 = 1'b1;
    UUT._witness_.anyinit_procdff_321 = 1'b1;
    UUT._witness_.anyinit_procdff_322 = 1'b0;
    UUT._witness_.anyinit_procdff_323 = 1'b0;
    UUT._witness_.anyinit_procdff_324 = 1'b0;
    UUT._witness_.anyinit_procdff_325 = 1'b0;
    UUT._witness_.anyinit_procdff_326 = 1'b1;
    UUT._witness_.anyinit_procdff_327 = 1'b1;
    UUT._witness_.anyinit_procdff_328 = 1'b1;
    UUT._witness_.anyinit_procdff_329 = 1'b0;
    UUT._witness_.anyinit_procdff_330 = 1'b0;
    UUT._witness_.anyinit_procdff_331 = 1'b0;
    UUT._witness_.anyinit_procdff_332 = 1'b1;
    UUT._witness_.anyinit_procdff_333 = 1'b1;
    UUT._witness_.anyinit_procdff_334 = 1'b1;
    UUT._witness_.anyinit_procdff_335 = 1'b1;
    UUT._witness_.anyinit_procdff_336 = 1'b1;
    UUT._witness_.anyinit_procdff_337 = 1'b1;
    UUT._witness_.anyinit_procdff_338 = 1'b0;
    UUT._witness_.anyinit_procdff_339 = 1'b0;
    UUT._witness_.anyinit_procdff_340 = 1'b0;
    UUT._witness_.anyinit_procdff_341 = 1'b0;
    UUT._witness_.anyinit_procdff_342 = 1'b0;
    UUT._witness_.anyinit_procdff_343 = 1'b0;
    UUT._witness_.anyinit_procdff_344 = 1'b0;
    UUT._witness_.anyinit_procdff_345 = 1'b0;
    UUT._witness_.anyinit_procdff_346 = 1'b0;
    UUT._witness_.anyinit_procdff_347 = 1'b0;
    UUT._witness_.anyinit_procdff_348 = 1'b0;
    UUT._witness_.anyinit_procdff_349 = 1'b0;
    UUT.age = 3'b000;
    UUT.e2 = 30'b000000000000000000000000000000;
    UUT.exp_word = 30'b010000000000000000000000000000;
    UUT.gate0_trap = 1'b0;
    UUT.l1 = 28'b0000000000000000000000000000;
    UUT.ln2 = 28'b0000000000000000000000000000;
    UUT.ln_q20 = 28'b0000000000000000000000000000;
    UUT.nonpos1 = 1'b1;
    UUT.nonpos2 = 1'b1;
    UUT.out_valid = 1'b1;
    UUT.ov2 = 1'b0;
    UUT.overflow_flag = 1'b0;
    UUT.result_tag = 2'b01;
    UUT.un2 = 1'b0;
    UUT.underflow_flag = 1'b0;
    UUT.v1 = 1'b0;
    UUT.v2 = 1'b0;
    UUT.x1 = 32'b00000000000000000000000000000000;

    // state 0
    PI_x_lin = 32'b11111101100010111001000011011001;
    PI_y_word = 30'b000000000000011111011100000000;
    PI_rst = 1'b1;
    PI_in_valid = 1'b0;
  end
  always @(posedge clock) begin
    // state 1
    if (cycle == 0) begin
      PI_x_lin <= 32'b01000000000000000000000000000000;
      PI_y_word <= 30'b100000000000011111011100000000;
      PI_rst <= 1'b0;
      PI_in_valid <= 1'b0;
    end

    // state 2
    if (cycle == 1) begin
      PI_x_lin <= 32'b00001000000000000000010000000000;
      PI_y_word <= 30'b010111100101010100000011101001;
      PI_rst <= 1'b0;
      PI_in_valid <= 1'b1;
    end

    // state 3
    if (cycle == 2) begin
      PI_x_lin <= 32'b10000000000000000000000000000000;
      PI_y_word <= 30'b100101100011010111111000100010;
      PI_rst <= 1'b0;
      PI_in_valid <= 1'b1;
    end

    // state 4
    if (cycle == 3) begin
      PI_x_lin <= 32'b10001110111000000000000000000000;
      PI_y_word <= 30'b000000000000000000000000000000;
      PI_rst <= 1'b0;
      PI_in_valid <= 1'b0;
    end

    // state 5
    if (cycle == 4) begin
      PI_x_lin <= 32'b00100000000000000000000000000000;
      PI_y_word <= 30'b001000000000000000000000000000;
      PI_rst <= 1'b0;
      PI_in_valid <= 1'b1;
    end

    // state 6
    if (cycle == 5) begin
      PI_x_lin <= 32'b11111101100010111001000011011001;
      PI_y_word <= 30'b000000000000011111011100000000;
      PI_rst <= 1'b0;
      PI_in_valid <= 1'b0;
    end

    genclock <= cycle < 6;
    cycle <= cycle + 1;
  end
endmodule
