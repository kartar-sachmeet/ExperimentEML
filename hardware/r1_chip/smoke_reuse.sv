// Replay the Python oracle's pin trace, including the original Log8 control.
module smoke_reuse #(parameter integer N_LANES=2, TERMS=4);
    logic clk=0, ena, rst_n;
    logic [7:0] ui_in, uio_in, expected;
    wire [7:0] uo_out, uio_out, uio_oe;
    wire [7:0] old_data, old_out, old_oe;
    tt_um_r1_log8_reuse #(.N_LANES(N_LANES), .TERMS(TERMS)) dut(.*);
    tt_um_r1_dot #(.WITH_INT8(0)) control(
        .uo_out(old_data), .uio_out(old_out), .uio_oe(old_oe), .*);
    integer fd, n, cycles;
    logic baseline;
    initial begin
        fd = $fopen("pins.txt","r");
        if (fd == 0) $fatal(1,"missing pins.txt");
        cycles = 0;
        while (!$feof(fd)) begin
            n = $fscanf(fd,"%h %h %h %h %h %h\n",baseline,ena,rst_n,ui_in,uio_in,expected);
            if (n != 6) $fatal(1,"bad stimulus");
            #5 clk=1;
            #1;
            if ({old_out,old_oe,uio_out,uio_oe} !== 32'b0 ||
                (baseline ? old_data : uo_out) !== expected)
                $fatal(1,"cycle %0d op=%h expected=%h got=%h",cycles,uio_in,
                       expected,baseline ? old_data : uo_out);
            cycles = cycles+1;
            #4 clk=0;
        end
        $display("PASS cycles=%0d",cycles);
        $finish;
    end
endmodule
