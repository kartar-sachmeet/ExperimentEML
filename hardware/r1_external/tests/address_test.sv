// Exhaust the actual combinational page calculation independently of
// transaction sequencing. No cursor or other internal state is written.
module address_test;
    logic clk, rst, init;
    logic [33:0] base;
    logic [4:0] layer;
    logic [17:0] pos;
    // Only the configuration and address inputs participate in this test.
    /* verilator lint_off PINMISSING */
    r1_external_kv dut (
        .clk, .rst, .init, .base, .layer, .pos,
        .request(1'b0), .accept(1'b0), .store(1'b1), .word_idx(9'b0),
        .data(64'b0), .awready(1'b0), .wready(1'b0), .bvalid(1'b0),
        .bid(3'b0), .bresp(2'b0), .arready(1'b0), .rvalid(1'b0),
        .rid(3'b0), .rresp(2'b0), .rlast(1'b0), .rdata(256'b0)
    );
    /* verilator lint_on PINMISSING */
    logic [63:0] expected;
    initial begin
        clk=0;
        for (int b=0; b<2; b++) begin
            base = b==0 ? 0 : 34'h080000000;
            rst=1; init=0; #1; clk=1; #1; clk=0;
            rst=0; init=1; #1; clk=1; #1; clk=0; init=0;
            expected=64'(base);
            for (int p=0; p<131072; p++) begin
                for (int l=0; l<28; l++) begin
                    pos=18'(p); layer=5'(l); #1;
                    if (dut.fault || !dut.in_range || {30'd0,dut.target,12'd0}!=expected)
                        $fatal(1,"address mismatch base %h pos %d layer %d",base,p,l);
                    expected=expected+4096;
                end
            end
        end
        $display("Checked 3670016 rows at each of two bases");
        $finish;
    end
endmodule
