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
  wire [0:0] PI_clk = clock;
  reg [0:0] PI_in_valid;
  reg [31:0] PI_x_lin;
  reg [0:0] PI_rst;
  reg [29:0] PI_y_word;
  eml_gate0_guard UUT (
    .clk(PI_clk),
    .in_valid(PI_in_valid),
    .x_lin(PI_x_lin),
    .rst(PI_rst),
    .y_word(PI_y_word)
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
    // UUT.$auto$async2sync.\cc:107:execute$456  = 1'b0;
    // UUT.$auto$async2sync.\cc:116:execute$460  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$466  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$472  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$478  = 1'b1;
    UUT._witness_.anyinit_procdff_350 = 1'b0;
    UUT._witness_.anyinit_procdff_351 = 1'b0;
    UUT._witness_.anyinit_procdff_352 = 1'b0;
    UUT._witness_.anyinit_procdff_353 = 1'b0;
    UUT._witness_.anyinit_procdff_354 = 1'b0;
    UUT._witness_.anyinit_procdff_355 = 1'b0;
    UUT._witness_.anyinit_procdff_356 = 1'b0;
    UUT._witness_.anyinit_procdff_357 = 1'b0;
    UUT._witness_.anyinit_procdff_358 = 1'b0;
    UUT.age = 3'b000;
    UUT.e2 = 30'b000000000000000000000000000000;
    UUT.exp_word = 30'b000000000000000100000000000000;
    UUT.gate0_trap = 1'b1;
    UUT.l1 = 28'b1001111110000000000010000000;
    UUT.ln2 = 28'b0000000000000000000000000000;
    UUT.ln_q20 = 28'b0000000000000000000000000000;
    UUT.nonpos1 = 1'b0;
    UUT.nonpos2 = 1'b0;
    UUT.out_valid = 1'b0;
    UUT.ov2 = 1'b0;
    UUT.overflow_flag = 1'b1;
    UUT.result_tag = 2'b00;
    UUT.un2 = 1'b0;
    UUT.underflow_flag = 1'b0;
    UUT.v1 = 1'b0;
    UUT.v2 = 1'b0;
    UUT.x1 = 32'b00000000000000000000000000000000;

    // state 0
    PI_in_valid = 1'b0;
    PI_x_lin = 32'b10001011101001100101000000001110;
    PI_rst = 1'b1;
    PI_y_word = 30'b000000000000000000000000000001;
  end
  always @(posedge clock) begin
    // state 1
    if (cycle == 0) begin
      PI_in_valid <= 1'b0;
      PI_x_lin <= 32'b10001011101001100101000000001110;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b010000000000000000000000000000;
    end

    // state 2
    if (cycle == 1) begin
      PI_in_valid <= 1'b1;
      PI_x_lin <= 32'b10010100010000110100100001001000;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b000000000000000000000000000000;
    end

    // state 3
    if (cycle == 2) begin
      PI_in_valid <= 1'b0;
      PI_x_lin <= 32'b00000110110000000000101000000000;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b100000000000000000000000000001;
    end

    // state 4
    if (cycle == 3) begin
      PI_in_valid <= 1'b0;
      PI_x_lin <= 32'b00000000110000011100000000000000;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b000000000000000000000000000001;
    end

    // state 5
    if (cycle == 4) begin
      PI_in_valid <= 1'b0;
      PI_x_lin <= 32'b00000000000000000000000000000001;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b000000000000000000000000000001;
    end

    // state 6
    if (cycle == 5) begin
      PI_in_valid <= 1'b0;
      PI_x_lin <= 32'b10001011101001100101000000001110;
      PI_rst <= 1'b0;
      PI_y_word <= 30'b000000000000000000000000000001;
    end

    genclock <= cycle < 6;
    cycle <= cycle + 1;
  end
endmodule
