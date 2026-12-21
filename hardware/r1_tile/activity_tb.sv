`timescale 1ps/1ps
module tb;
    reg clk=0, rst, req_valid, run, minus=0, rsp_ready=1;
    reg [1:0] op;
    reg [3:0] index;
    reg [31:0] x, w;
    wire req_ready, rsp_valid, error;
    wire signed [33:0] result;
    r1_tile dut(.*);
    integer fd, count, replies=0, measured=0;
    integer trace_on, idle, response;
    reg next_rst, next_valid, next_run;
    reg [3:0] next_index;
    reg [31:0] next_x, next_w;
    reg [1:0] next_op;
    reg signed [33:0] expected;
    initial begin
        fd = $fopen("cycles.txt", "r");
        if (!fd) $fatal(1, "Cannot read cycles");
        // 5 ns period. Change requests 200 ps after the falling edge.
        while (!$feof(fd)) begin
            count = $fscanf(fd, "%d %d %d %d %d %d %d %d %d %d %d\n",
                trace_on, next_rst, next_valid, next_run, next_index, next_x, next_w, next_op, idle, response, expected);
            if (count != 11) $fatal(1, "Malformed cycle");
            if (trace_on && measured==0) begin
                $dumpfile("gate.vcd");
                $dumpvars(0, dut);
            end
            #200;
            rst=next_rst; req_valid=next_valid; run=next_run;
            index=next_index; x=next_x; w=next_w; op=next_op;
            #2300 clk=1;
            #200;
            if (req_ready !== idle[0] || rsp_valid !== response[0] ||
                (response && (error !== 0 || result !== expected)))
                $fatal(1, "cycle %d ready %b valid %b error %b result %d expected %d",
                       measured, req_ready, rsp_valid, error, result, expected);
            if (trace_on) begin
                measured = measured+1;
                if (response) replies = replies+1;
            end
            #2300 clk=0;
        end
        $display("PASS %0d cycles %0d replies", measured, replies);
        $finish;
    end
endmodule
