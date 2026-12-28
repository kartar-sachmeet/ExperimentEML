// Worst-case positive sum, reuse while the previous drain is stalled,
// then swap to the opposite-sign bank loaded during the first pass.
module depth_tb;
    localparam D=8960;
    reg clk=0,rst=1,load_valid=0,x_valid=0,out_ready=0,reuse=0;
    wire [13:0] depth_minus_one=D-1;
    wire load_ready,x_ready,out_valid;
    wire [1:0] we,re,ctx;
    wire [13:0] wa,ra;
    wire [2047:0] results;
    wire [511:0] weights={64{re[1]?8'h81:8'h01}};
    wire [31:0] x={4{8'h01}};
    r2_tile dut(.*);
    task tick;
        begin #5 clk=1; #5 clk=0; #1; end
    endtask
    task check_drain(input integer expected);
        begin
            if(!out_valid || ctx!==expected[1:0] ||
               results!=={64{expected<8 ? 32'd146800640 : -32'd146800640}})
                $fatal(1,"bad drain %d",expected);
        end
    endtask
    integer i;
    initial begin
        tick(); rst=0; load_valid=1; x_valid=1;
        for(i=0;i<D;i=i+1) begin
            #1; if(re!==0 || we!==1 || wa!==i) $fatal;
            tick();
        end
        reuse=1;
        for(i=0;i<D;i=i+1) begin
            #1; if(re!==1 || we!==2 || ra!==i || wa!==i) $fatal;
            tick();
        end
        reuse=0; load_valid=0;
        for(i=0;i<D;i=i+1) begin
            #1; if(re!==1 || ra!==i) $fatal;
            if(i>0) check_drain(0);
            tick();
        end
        repeat(9) begin
            #1; if(x_ready) $fatal;
            check_drain(0); tick();
        end
        out_ready=1;
        for(i=0;i<3;i=i+1) begin check_drain(i); tick(); end
        for(i=0;i<D;i=i+1) begin
            #1; if(re!==2 || ra!==i) $fatal;
            if(i<5) check_drain(i+3);
            tick();
        end
        tick();
        for(i=8;i<12;i=i+1) begin check_drain(i); tick(); end
        if(out_valid || x_ready) $fatal;
        $display("PASS depth=8960 dots=768");
    end
endmodule
