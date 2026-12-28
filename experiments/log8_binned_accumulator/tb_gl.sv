`timescale 1ps/1ps
module tb_r3_pe;
    reg clk=0,rst=1,clear=0,acc_en=0; reg [`VW-1:0] x_vec=0,w_vec=0; wire [127:0] y_fold;
    reg [127:0] xm[0:511], wm[0:511];
    `DUT dut(.clk(clk),.rst(rst),.clear(clear),.acc_en(acc_en),.x_vec(x_vec),.w_vec(w_vec),.y_fold(y_fold));
    reg [127:0] h=0; always #2500 clk=~clk; integer cyc;
    initial begin
        $readmemh("/work/vec/x16.hex",xm); $readmemh("/work/vec/w16.hex",wm);
        $dumpfile("mode1_complex.vcd"); $dumpvars(0,dut);
        repeat(4) @(negedge clk); rst=0;
        for(cyc=0;cyc<512;cyc=cyc+1) begin
            @(negedge clk); acc_en=1; clear=(cyc&31)==0; x_vec=xm[cyc][`VW-1:0]; w_vec=wm[cyc][`VW-1:0];
            if((cyc&31)==31) begin @(posedge clk); #1; h={h[126:0],h[127]}^y_fold; end
        end
        @(negedge clk); acc_en=0; repeat(4) @(negedge clk); h=h^y_fold; $display("FINAL_HASH %h",h); $finish;
    end
endmodule
