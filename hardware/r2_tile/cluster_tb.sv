module cluster_tb;
    reg clk=0,rst=1,load_valid=0,x_valid=0,out_ready=0,reuse=0;
    wire [13:0] depth_minus_one=0;
    wire load_ready,x_ready,out_valid;
    wire [1:0] we,re,ctx;
    wire [13:0] wa,ra;
    wire [511:0] weights={8'h81,{63{8'h01}}};
    wire [31:0] x={4{8'h01}};
    wire [2047:0] results;
    wire signed [31:0] y;
    reg bypass=0;
    reg [5:0] lane=0;
    reg [3:0] op=0;
    reg signed [31:0] a=0,b=0,c=0;
    r2_cluster dut(.*);
    task tick;
        begin #5 clk=1; #5 clk=0; #1; end
    endtask
    initial begin
        tick(); rst=0; load_valid=1; tick();
        load_valid=0; x_valid=1; tick();
        x_valid=0; tick();
        if(!out_valid) $fatal;
        bypass=1; op=6; tick();
        op=7; repeat(16) tick();
        op=14; tick();
        if(y!==65536) $fatal;
        lane=63; op=6; b=-512; tick();
        op=7; repeat(16) tick();
        op=15; tick();
        if(y!==32768 || !out_valid || ctx!==0) $fatal;
        $display("PASS direct Q14 drain");
    end
endmodule
