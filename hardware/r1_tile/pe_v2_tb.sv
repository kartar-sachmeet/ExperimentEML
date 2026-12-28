`timescale 1ns/1ps
module pe_v2_tb;
    reg clk=0, first=0, capture=0;
    reg [7:0] a, b;
    wire signed [19:0] results [0:6];
    function integer cutoff(input integer i);
        cutoff = i==0 ? 112 : 104-8*i;
    endfunction
    for (genvar i=0; i<7; i=i+1) begin : variants
        pe_v2 #(.CUTOFF(cutoff(i))) dut(
            .clk(clk), .first(first), .capture(capture), .x_live(|a[6:0]),
            .x_sign(a[7]), .x_exp(a[6:0]-7'd1), .w(b), .result(results[i]));
    end
    integer pair, j, k, mag, expected;
    task tick;
        begin #1; clk=1; #1; clk=0; end
    endtask
    initial begin
        for (pair=0; pair<65536; pair=pair+1) begin
            {a,b}=pair[15:0];
            k = integer'(a[6:0])+integer'(b[6:0])-2;
            mag = 0;
            if (a[6:0]!=0 && b[6:0]!=0)
                mag = $rtoi(16384.0 * (2.0 ** (-(k%8)/8.0)) + 0.5) >> (k/8);
            if (a[7]^b[7]) mag=-mag;
            first=1; capture=0; tick();
            first=0; capture=1; tick();
            for (j=0; j<7; j=j+1) begin
                expected = k>cutoff(j) ? 0 : mag;
                if ($signed(results[j]) !== expected)
                    $fatal(1,"pair=%h cutoff=%d got=%d expected=%d",pair,cutoff(j),results[j],expected);
            end
        end
        $display("PASS 65536 pairs x 7 cutoffs");
    end
endmodule
