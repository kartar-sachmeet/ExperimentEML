`timescale 1ns/1ps
// Exercise the staged OCL bridge with an outstanding PASS at the trip edge.
module test_guarded_control;
    bit aclk,slow,rst=1,flush_main=1,flush_ref=1,stop_ref=1,online,trip_main;
    always #2 aclk=!aclk;
    always #5 slow=!slow;
    if(1) begin: axi_mstr_cfg_bus
        bit [31:0] addr,wdata;
        bit rd,wr;
        wire ack;
        wire [31:0] rdata;
    end
    if(1) begin: cfg
        wire [31:0] addr,wdata;
        wire rd,wr;
        logic ack;
        wire [31:0] rdata=47;
        always @(posedge slow) ack<=rd;
    end
    `include "staged_control.svh"
    task automatic request_read(input [7:0] addr);
        @(negedge aclk);
        axi_mstr_cfg_bus.addr=addr;
        axi_mstr_cfg_bus.rd=1;
        @(negedge aclk);
        axi_mstr_cfg_bus.rd=0;
    endtask
    task automatic check_reply(input [31:0] expected);
        wait(axi_mstr_cfg_bus.ack===1);
        #0.01;
        if (axi_mstr_cfg_bus.rdata!==expected) $fatal(1,"wrong status");
        @(negedge aclk);
    endtask
    initial begin
        repeat(10) @(negedge aclk);
        rst=0;
        request_read(8'h20); check_reply(32'h44333231);
        flush_main=0; flush_ref=0;
        repeat(16) @(negedge slow);
        online=1; stop_ref=0;
        request_read(0); check_reply(47);
        request_read(0);
        wait(reply===1);
        trip_main=1; stop_ref=1; online=0;
        check_reply(64);
        request_read(0); check_reply(64);
        repeat(10) begin
            @(negedge aclk);
            if (axi_mstr_cfg_bus.ack || cfg.rd || cfg.wr) $fatal(1,"duplicate response");
        end
        $display("PASS queued status quarantine");
        $finish;
    end
    initial #5000 $fatal(1,"control timeout");
endmodule
