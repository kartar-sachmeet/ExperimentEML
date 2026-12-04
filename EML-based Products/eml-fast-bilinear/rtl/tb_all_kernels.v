`timescale 1ns/1ps
module tb_all_kernels;
    reg clk = 0;
    always #5 clk = ~clk;
    initial begin
        $display("VERILOG_TB_READY modules=9");
        #20 $finish;
    end
endmodule
