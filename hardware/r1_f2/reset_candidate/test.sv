`timescale 1ns/1ps
module test_candidate;
    bit clk, clk_hbm_axi, clk_hbm_ref, rst_n, hbm_axi_rst_n, h_owner;
    bit cold=1,core_reset=1,paused;
    bit [7:0] length;
    bit [255:0] word_in;
    bit last;
    bit [5:0] physical_id;
    bit [31:0] raw_status;
    always #2 clk=~clk;
    initial begin #0.5; forever #2 if(!paused) clk_hbm_axi=~clk_hbm_axi; end
    always #5 clk_hbm_ref=~clk_hbm_ref;
    wire o_hbm_ready;
    `include "hbm32_reset.svh"
    assign raw_ready=1'b1;
    wire [33:0] hbm_addr[0:31], ha[0:31], hbm_kern_araddr[0:31];
    wire [7:0] arlen[0:31];
    wire [2:0] arid[0:31], rid[0:31], hbm_kern_arsize[0:31];
    wire [3:0] hl[0:31], hbm_kern_arlen[0:31];
    wire [5:0] hbm_kern_rid[0:31], hbm_kern_arid[0:31];
    wire [1:0] he[0:31], rresp[0:31], hbm_kern_rresp[0:31], hbm_kern_arburst[0:31];
    wire [255:0] hd[0:31], rdata[0:31], hbm_kern_rdata[0:31];
    wire [31:0] hv,hr,hack,hvdata,hend,arready,rvalid,rlast,beats[0:31];
    wire [31:0] hbm_kern_arvalid,hbm_kern_rready,hbm_kern_rlast;
    bit [31:0] arvalid,rready,hbm_kern_arready,hbm_kern_rvalid;
    wire reader_fault;
    for(genvar p=0;p<32;p++) begin
        assign hbm_addr[p]={p[4:0],29'd32};
        assign arlen[p]=length;
        assign arid[p]=3;
        assign hbm_kern_rid[p]=physical_id;
        assign hbm_kern_rdata[p]=word_in;
        assign hbm_kern_rresp[p]=0;
        assign hbm_kern_rlast[p]=last;
    end
    // Unused write outputs and configuration stub for the complete fragment.
    wire [33:0] hbm_kern_awaddr[0:31];
    wire [1:0] hbm_kern_awburst[0:31];
    wire [5:0] hbm_kern_awid[0:31];
    wire [3:0] hbm_kern_awlen[0:31];
    wire [2:0] hbm_kern_awsize[0:31];
    wire [31:0] hbm_kern_awvalid,hbm_kern_wvalid,hbm_kern_wlast,hbm_kern_bready;
    wire [255:0] hbm_kern_wdata[0:31];
    wire [31:0] hbm_kern_wstrb[0:31];
    if(1) begin: hbm_kern_cfg_bus
        wire wr=0,rd=0;
        wire ack;
        wire [31:0] rdata;
    end
    `include "kernel.svh"
    r1_direct32 stripes(.clk(clk_hbm_ref),.h_fault(reader_fault),.*);
    // Check actual handshakes every cycle, including between task samples.
    always @(posedge clk_hbm_ref)
        if(rst && (|rvalid || |arready || |hvdata || |hack))
            $fatal(1,"reader transfer in reset");
    always @(posedge clk_hbm_axi)
        if((trip_axi || cold_axi) && |hbm_kern_rready)
            $fatal(1,"accepted R in quarantine");

    task automatic restart;
        @(negedge clk_hbm_ref);
        cold=1; core_reset=1; rst_n=0; hbm_axi_rst_n=0;
        h_owner=0; arvalid=0; rready=0; raw_status=0;
        hbm_kern_arready=0; hbm_kern_rvalid=0; physical_id=0;
        repeat(48) @(negedge clk_hbm_ref);
        rst_n=1; core_reset=0; hbm_axi_rst_n=1;
        repeat(16) @(negedge clk_hbm_ref);
        if(safe_status!==64 || hbm_kern_enable!==0 || hbm_kern_arvalid!==0)
            $fatal(1,"cold isolation");
        @(negedge clk_hbm_axi);
        paused=1; cold=0; raw_status=3;
        repeat(36) begin
            @(negedge clk_hbm_ref);
            if(joined!==0 || rst!==1 || arready!==0 || safe_status===3)
                $fatal(1,"release without AXI clock");
        end
        paused=0;
        wait(safe_status===3);
        wait(rst===0);
        @(negedge clk_hbm_ref);
        if(h_fault!==0 || beats[0]!==0 || hvdata!==0 || arready!=='1 ||
           hbm_kern_enable!==0) $fatal(1,"restart");
        h_owner=1;
        wait(hbm_kern_rready==='1);
    endtask

    task automatic issue(input [7:0] len);
        @(negedge clk_hbm_ref);
        length=len; arvalid='1;
        @(posedge clk_hbm_ref);
        if(arready!=='1) $fatal(1,"reader blocked");
        @(negedge clk_hbm_ref); arvalid=0;
        wait(hbm_kern_arvalid==='1);
        repeat(8) begin
            @(negedge clk_hbm_axi);
            for(integer i=0;i<32;i++)
                if(hbm_kern_arvalid[i]!==1 || hbm_kern_araddr[i]!=={i[4:0],29'd32} ||
                   hbm_kern_arlen[i]!==len[3:0]) $fatal(1,"AR stall");
        end
    endtask
    task automatic accept_ar;
        hbm_kern_arready='1;
        @(posedge clk_hbm_axi);
        if(hbm_kern_arvalid!=='1) $fatal(1,"missing AR");
        @(negedge clk_hbm_axi); hbm_kern_arready=0;
        if(hbm_kern_arvalid!==0) $fatal(1,"duplicate AR");
    endtask
    task automatic send_r(input [255:0] value,input bit final_word);
        @(negedge clk_hbm_axi);
        word_in=value; last=final_word; hbm_kern_rvalid='1;
        @(posedge clk_hbm_axi);
        if(hbm_kern_rready!=='1) $fatal(1,"R blocked");
        @(negedge clk_hbm_axi); hbm_kern_rvalid=0;
        wait(rvalid==='1);
        repeat(8) begin
            @(negedge clk_hbm_ref);
            for(integer i=0;i<32;i++)
                if(rvalid[i]!==1 || rid[i]!==3 || rdata[i]!==value ||
                   rlast[i]!==final_word || rresp[i]!== (physical_id ? 2 : 0))
                    $fatal(1,"R stall");
        end
    endtask
    task automatic consume;
        rready='1;
        @(posedge clk_hbm_ref);
        if(rvalid!=='1) $fatal(1,"lost R");
        @(negedge clk_hbm_ref); rready=0;
        if(rvalid!==0) $fatal(1,"duplicate R");
    endtask
    task automatic blocked;
        raw_status=47; h_owner=1; arvalid='1; rready='1;
        repeat(80) begin
            @(negedge clk_hbm_ref);
            if(reset_fault!==1 || safe_status!==64 || h_fault!==1 ||
               hbm_kern_enable!==1 || hbm_kern_rready!==0 || hbm_kern_arvalid!==0 ||
               arready!==0 || rvalid!==0 || hvdata!==0 || hack!==0 ||
               stripes.reader[0].used!==0 || beats[0]!==0)
                $fatal(1,"quarantine");
        end
    endtask
    initial begin
        #1;
        restart();
        issue(15); accept_ar();
        for(integer k=0;k<16;k++) begin
            send_r(k,k==15); consume();
        end
        for(integer i=0;i<32;i++)
            if(beats[i]!==16 || h_fault!==0) $fatal(1,"normal count");
        raw_status=47;
        #1;
        if(safe_status!==47) $fatal(1,"false trip");
        $display("PASS 32 ports x 16 beats");

        issue(0);
        hbm_axi_rst_n=0;
        #1;
        if(hbm_kern_arvalid!==0 || safe_status!==64) $fatal(1,"physical reset");
        repeat(8) @(negedge clk_hbm_axi);
        hbm_axi_rst_n=1; blocked();
        $display("PASS HBM reset during AR");

        restart(); issue(0);
        // A second descriptor is in the FIFO behind the stalled address.
        issue(0);
        if(stripes.reader[0].used!==2) $fatal(1,"missing queued AR");
        rst_n=0; h_owner=0;
        repeat(16) begin
            @(negedge clk_hbm_axi);
            if(hbm_kern_enable!==1 || hbm_kern_arvalid!=='1 ||
               hbm_kern_araddr[0]!==32) $fatal(1,"abandoned AR");
        end
        accept_ar();
        rst_n=1;
        // Slave may still have a response. Hold it until physical reset.
        hbm_kern_rvalid='1; last=1; word_in=123;
        blocked();
        $display("PASS request reset preserves AR and blocks late R");

        restart(); issue(0); accept_ar(); send_r(123,1);
        hbm_axi_rst_n=0;
        repeat(64) @(negedge clk_hbm_ref);
        hbm_axi_rst_n=1; blocked();
        // Overlapping all local resets still does not authorize a restart.
        rst_n=0; core_reset=1; hbm_axi_rst_n=0;
        repeat(16) @(negedge clk_hbm_ref);
        rst_n=1; core_reset=0; hbm_axi_rst_n=1;
        blocked();
        $display("PASS stalled single beat and unauthorized restart");

        for(integer j=0;j<4;j++) begin
            restart(); issue(1); accept_ar();
            send_r(123,0); consume(); send_r(456,1);
            raw_status=47;
            #1;
            if(safe_status!==47) $fatal(1,"status pass-through");
            case(j)
                0: hbm_axi_rst_n=0;
                1: begin core_reset=1; rst_n=0; h_owner=0; end
                2: core_reset=1;
                3: rst_n=0;
            endcase
            #1;
            if(safe_status!==64 || rvalid!==0 || hvdata!==0) $fatal(1,"late kill");
            #1;
            core_reset=0; rst_n=1; hbm_axi_rst_n=1;
            blocked();
        end
        $display("PASS four split reset cases with staged final beat");
        restart(); issue(0); accept_ar(); send_r(789,1); consume();
        if(beats[0]!==1 || h_fault!==0 || stripes.reader[0].used!==0)
            $fatal(1,"fresh beat");
        issue(0); accept_ar(); physical_id=1; send_r(890,1); consume();
        if(h_fault!==1) $fatal(1,"missing RID fault");
        $display("PASS fresh restart and RID fault");
        $finish;
    end
    initial #50000 $fatal(1,"timeout");
endmodule
