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
  reg [0:0] PI_rst;
  reg [29:0] PI_y_word;
  wire [0:0] PI_clk = clock;
  reg [0:0] PI_in_valid;
  eml_gate0_guard UUT (
    .x_lin(PI_x_lin),
    .rst(PI_rst),
    .y_word(PI_y_word),
    .clk(PI_clk),
    .in_valid(PI_in_valid)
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
    // UUT.$auto$async2sync.\cc:107:execute$395  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$407  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$425  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$431  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$437  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$443  = 1'b0;
    // UUT.$auto$async2sync.\cc:107:execute$449  = 1'b0;
    // UUT.$auto$async2sync.\cc:116:execute$399  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$405  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$411  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$417  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$423  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$429  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$435  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$441  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$447  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$453  = 1'b1;
    UUT._witness_.anyinit_procdff_313 = 1'b0;
    UUT._witness_.anyinit_procdff_314 = 1'b0;
    UUT._witness_.anyinit_procdff_315 = 1'b0;
    UUT._witness_.anyinit_procdff_316 = 1'b0;
    UUT._witness_.anyinit_procdff_317 = 1'b0;
    UUT._witness_.anyinit_procdff_318 = 1'b0;
    UUT._witness_.anyinit_procdff_319 = 1'b1;
    UUT._witness_.anyinit_procdff_320 = 1'b1;
    UUT._witness_.anyinit_procdff_321 = 1'b0;
    UUT._witness_.anyinit_procdff_322 = 1'b0;
    UUT._witness_.anyinit_procdff_323 = 1'b0;
    UUT._witness_.anyinit_procdff_324 = 1'b0;
    UUT._witness_.anyinit_procdff_325 = 1'b1;
    UUT._witness_.anyinit_procdff_326 = 1'b1;
    UUT._witness_.anyinit_procdff_327 = 1'b1;
    UUT._witness_.anyinit_procdff_328 = 1'b0;
    UUT._witness_.anyinit_procdff_329 = 1'b0;
    UUT._witness_.anyinit_procdff_330 = 1'b0;
    UUT._witness_.anyinit_procdff_331 = 1'b1;
    UUT._witness_.anyinit_procdff_332 = 1'b1;
    UUT._witness_.anyinit_procdff_333 = 1'b1;
    UUT._witness_.anyinit_procdff_334 = 1'b1;
    UUT._witness_.anyinit_procdff_335 = 1'b1;
    UUT._witness_.anyinit_procdff_336 = 1'b1;
    UUT._witness_.anyinit_procdff_337 = 1'b0;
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
    UUT.age = 3'b000;
    UUT.e2 = 30'b000000000000000000000000000000;
    UUT.exp_word = 30'b010000000000000000000000000000;
    UUT.gate0_trap = 1'b0;
    UUT.l1 = 28'b0000000000000000000000000000;
    UUT.ln2 = 28'b0000000000000000000000000000;
    UUT.ln_q20 = 28'b0000000000000000000000000000;
    UUT.nonpos1 = 1'b0;
    UUT.nonpos2 = 1'b0;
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
    PI_rst = 1'b1;
    PI_y_word = 30'b000000000000000000000000000000;
    PI_in_valid = 1'b0;
  end
  always @(posedge clock) begin
    // state 1
    if (cycle == 0) begin
      PI_x_lin <= 32'b00010000000000000000000000000000;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b100000000000000000000000000001;
      PI_in_valid <= 1'b0;
    end

    // state 2
    if (cycle == 1) begin
      PI_x_lin <= 32'b10111101111010111001101011011110;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b100000000000000000000000000001;
      PI_in_valid <= 1'b1;
    end

    // state 3
    if (cycle == 2) begin
      PI_x_lin <= 32'b00000000000000000000000000000000;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b000000000000000000000000000000;
      PI_in_valid <= 1'b0;
    end

    // state 4
    if (cycle == 3) begin
      PI_x_lin <= 32'b00000000111000000000000000000000;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b000000000000000000000000000000;
      PI_in_valid <= 1'b0;
    end

    // state 5
    if (cycle == 4) begin
      PI_x_lin <= 32'b00001111111111011100000000000011;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b000000000000000000000000000000;
      PI_in_valid <= 1'b0;
    end

    // state 6
    if (cycle == 5) begin
      PI_x_lin <= 32'b11111101100010111001000011011001;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b000000000000000000000000000000;
      PI_in_valid <= 1'b0;
    end

    genclock <= cycle < 6;
    cycle <= cycle + 1;
  end
endmodule
