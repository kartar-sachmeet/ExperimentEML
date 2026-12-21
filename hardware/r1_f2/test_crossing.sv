`timescale 1ns/1ps
// Exercise every payload width with independent deterministic pauses.
module check_stream #(parameter int W=32)(
    input wire src,rst,dst,output wire done
);
    int unsigned sent=0, received=0, s=0, d=0;
    logic [W-1:0] item=0;
    logic offer=0;
    wire [W-1:0] result;
    wire ready,valid;
    wire consume=d%47>17 && d%5!=0;
    assign done = received==2048;
    function automatic logic [W-1:0] pattern(input int unsigned n);
        for(int k=0;k<W;k++) pattern[k]=n[k%11] ^ ((k*7+n)%13<5);
    endfunction
    r1_channel #(W) dut(src,rst,dst,item,offer,ready,result,valid,consume);
    always @(posedge src) begin
        if(!rst) begin
            s<=s+1;
            if(offer && ready) begin
                sent<=sent+1;
                offer<=0;
            end else if(!offer && sent<2048 && s%7!=0) begin
                item<=pattern(sent);
                offer<=1;
            end
        end
    end
    always @(posedge dst) begin
        if(!rst) begin
            d<=d+1;
            if(valid && consume) begin
                if(result!==pattern(received) || received>=2048)
                    $fatal(1,"W=%0d index=%0d",W,received);
                received<=received+1;
            end
        end
    end
endmodule
module test_crossing;
    bit fast=0,rst=1;
    always #2 fast=~fast;
    wire slow,srst;
    BUFGCE_DIV #(.BUFGCE_DIVIDE(3),.SIM_DEVICE("ULTRASCALE_PLUS"))
        div(.I(fast),.O(slow),.CE(1'b1),.CLR(1'b0));
    xpm_cdc_async_rst #(.DEST_SYNC_FF(8),.RST_ACTIVE_HIGH(1))
        sync_reset(.src_arst(rst),.dest_clk(slow),.dest_arst(srst));
    wire [6:0] done;
    check_stream #(65) cmd(fast,rst,slow,done[0]);
    check_stream #(32) reply(slow,srst,fast,done[1]);
    check_stream #(45) ar(slow,srst,fast,done[2]);
    check_stream #(45) aw(slow,srst,fast,done[3]);
    check_stream #(577) w(slow,srst,fast,done[4]);
    check_stream #(515) r(fast,rst,slow,done[5]);
    check_stream #(2) b(fast,rst,slow,done[6]);
    initial begin
        repeat(64) @(negedge fast);
        rst=0;
        wait(&done);
        repeat(128) @(negedge fast);
        $display("PASS 7 streams of 2048 transfers");
        $finish;
    end
    initial #1000000 $fatal(1,"timeout");
endmodule
