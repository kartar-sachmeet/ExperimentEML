`timescale 1ns/1ps
// The two unpipelined cores are the reference one edge ahead of the pair.
module test_pair;
    bit clk,rst,valid,first,last;
    logic [67:0] pair_q;
    logic [511:0] weights;
    wire signed [31:0] xpeak=0;
    wire signed [31:0] peaks [0:31];
    wire [69:0] result [0:31], lo [0:31], hi [0:31];
    wire complete;
    for(genvar j=0;j<32;j++) assign peaks[j]=j;
    r1_log8_pair dut(.*);
    r1_log8_core even_ref(.x(pair_q[33:0]),.weights(weights[255:0]),.complete(),.result(lo),.*);
    r1_log8_core odd_ref(.x(pair_q[67:34]),.weights(weights[511:256]),.complete(),.result(hi),.*);

    bit pending, initialized;
    reg [69:0] expected [0:31];
    task automatic tick(input bit v,f,l);
        valid=v; first=f; last=l;
        #1 clk=1; #1 clk=0;
        if(complete!==(!rst && pending) || dut.odd.complete!==complete)
            $fatal(1,"pair completion");
        if(!rst && initialized)
            for(int j=0;j<32;j++)
                if(result[j]!==expected[j] || ^result[j]===1'bx)
                    $fatal(1,"lane %0d expected %h got %h",j,expected[j],result[j]);
        pending=!rst && v && l;
        initialized=!rst && (initialized || (v && f));
        for(int j=0;j<32;j++)
            expected[j]={lo[j][69:32],lo[j][31:0]+hi[j][31:0]};
    endtask

    initial begin
        rst=1; tick(0,0,0); rst=0;
        weights={{32{8'd3}},{32{8'd1}}};
        pair_q={{2'b01,-32'd49152},{2'b00,-32'd16384}};
        tick(1,1,1);
        pair_q={{2'b00,-32'd4390913},{2'b00,-32'd4128768}};
        tick(1,1,1);
        tick(1,1,0);
        tick(1,0,1);
        rst=1; tick(1,1,1); rst=0; // Cancel a pending completion.
        tick(0,1,1);
        tick(1,1,0);
        repeat(1000) begin
            for(int k=0;k<16;k++) weights[k*32+:32]=$urandom;
            pair_q={{$urandom_range(3)==0,1'b1,-32'($urandom_range(4500000))},
                    {2'b00,-32'($urandom_range(100000))}};
            tick($urandom_range(3)!=0,$urandom_range(5)==0,$urandom_range(5)==0);
        end
        pair_q=0; weights={64{8'd1}};
        tick(1,1,0);
        repeat(17) tick(0,1,1);
        tick(1,0,1);
        // Nonzero payload and asserted tags while the sink stalls.
        repeat(128) tick(0,1,1);
        $display("PASS K2 pipeline");
        $finish;
    end
endmodule
