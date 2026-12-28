`timescale 1ns/1ps
// Compile the staged channel with vendor XPM or the local adapter below.
// One-sided cases characterize hazards. See cdc_review.md for model setup.
`ifdef R1_MODEL_CDC
// Reuse test_native's ideal queue renamed to model_queue. Busy delays here
// exercise wrapper gating only. No model of pointer synchronization or MTBF.
module xpm_fifo_async #(
    parameter FIFO_MEMORY_TYPE="", FIFO_WRITE_DEPTH=16, WRITE_DATA_WIDTH=32,
    READ_DATA_WIDTH=32, READ_MODE="", FIFO_READ_LATENCY=0, CDC_SYNC_STAGES=2,
    RELATED_CLOCKS=0, USE_ADV_FEATURES="", SIM_ASSERT_CHK=1
)(
    input wire rst,wr_clk,rd_clk,wr_en,rd_en,sleep,injectsbiterr,injectdbiterr,
    input wire [WRITE_DATA_WIDTH-1:0] din,
    output wire [READ_DATA_WIDTH-1:0] dout,
    output wire full,empty,wr_rst_busy,rd_rst_busy
);
    initial if (FIFO_MEMORY_TYPE!="distributed" || FIFO_WRITE_DEPTH!=16 ||
        WRITE_DATA_WIDTH!=READ_DATA_WIDTH || READ_MODE!="fwft" || FIFO_READ_LATENCY!=0 ||
        CDC_SYNC_STAGES!=2 || RELATED_CLOCKS!=0 || USE_ADV_FEATURES!="0000" || SIM_ASSERT_CHK!=1)
        $fatal(1,"unexpected XPM FIFO configuration");
    wire ready,valid;
    model_queue #(WRITE_DATA_WIDTH) q(wr_clk,rst,rd_clk,din,wr_en,ready,dout,valid,rd_en);
    assign full=!ready;
    assign empty=!valid;
    xpm_cdc_async_rst #(.DEST_SYNC_FF(5)) wb(rst,wr_clk,wr_rst_busy);
    xpm_cdc_async_rst #(.DEST_SYNC_FF(7)) rb(rst,rd_clk,rd_rst_busy);
    always @(posedge wr_clk) if(wr_en && (full || wr_rst_busy)) $fatal(1,"bad push");
    always @(posedge rd_clk) if(rd_en && (empty || rd_rst_busy)) $fatal(1,"bad pop");
endmodule
`endif
module test_direct32_cdc_reset;
    bit clk, clk_hbm_axi, clk_hbm_ref, rst_n, hbm_axi_rst_n, h_owner;
    always #2 clk=~clk;
    initial begin #0.5; forever #2 clk_hbm_axi=~clk_hbm_axi; end
    always #5 clk_hbm_ref=~clk_hbm_ref;
    wire rst;
    xpm_cdc_async_rst #(.DEST_SYNC_FF(8),.RST_ACTIVE_HIGH(1)) core_reset(
        .src_arst(!rst_n),.dest_clk(clk_hbm_ref),.dest_arst(rst));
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
    wire h_fault;
    for(genvar p=0;p<32;p++) begin
        assign hbm_addr[p]={p[4:0],29'd32};
        assign arlen[p]=0;
        assign arid[p]=3;
        assign hbm_kern_rid[p]=0;
        assign hbm_kern_rdata[p]=256'hcafe;
        assign hbm_kern_rresp[p]=0;
        assign hbm_kern_rlast[p]=1;
    end
    r1_direct32 stripes(.clk(clk_hbm_ref),.*);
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
    `include "hbm32_kernel.svh"

    task automatic restart;
        @(negedge clk_hbm_ref);
        rst_n=0; hbm_axi_rst_n=0; h_owner=0; rready=0;
        repeat(64) @(negedge clk_hbm_ref);
        rst_n=1; hbm_axi_rst_n=1;
        repeat(64) @(negedge clk_hbm_ref);
        if(o_hbm_ready!==1 || h_fault!==0 || hvdata!==0 || beats[0]!==0)
            $fatal(1,"restart");
        h_owner=1;
        repeat(8) @(negedge clk_hbm_ref);
    endtask
    task automatic queue_request;
        arvalid=1;
        do @(posedge clk_hbm_ref); while(arready[0]!==1);
        @(negedge clk_hbm_ref); arvalid=0;
        wait(hbm_kern_arvalid[0]===1);
        repeat(8) @(negedge clk_hbm_axi);
        if(hbm_kern_araddr[0]!==32 || hbm_kern_arvalid!==1) $fatal(1,"AR stall");
    endtask
    task automatic stall_return;
        queue_request();
        hbm_kern_arready=1;
        @(posedge clk_hbm_axi);
        if(hbm_kern_arvalid!==1) $fatal(1,"AR lost");
        @(negedge clk_hbm_axi); hbm_kern_arready=0; hbm_kern_rvalid=1;
        do @(posedge clk_hbm_axi); while(hbm_kern_rready[0]!==1);
        @(negedge clk_hbm_axi); hbm_kern_rvalid=0;
        wait(rvalid[0]===1);
        repeat(8) begin
            @(negedge clk_hbm_ref);
            if(rvalid!==1 || rdata[0]!==256'hcafe || rid[0]!==3 ||
               rlast[0]!==1 || rresp[0]!==0 || beats[0]!==0 || h_fault!==0)
                $fatal(1,"R stall");
        end
    endtask
    initial begin
        restart();
        queue_request();
        hbm_axi_rst_n=0;
        repeat(32) @(negedge clk_hbm_axi);
        if(o_hbm_ready!==0 || hbm_kern_arvalid!==1 || hbm_kern_enable!==1)
            $fatal(1,"expected live AR at kernel boundary");
        $display("OBS HBM reset: kernel ARVALID and owner high with ready low");

        restart();
        stall_return();
        hbm_axi_rst_n=0;
        repeat(64) @(negedge clk_hbm_ref);
        hbm_axi_rst_n=1; rready=1;
        repeat(64) @(negedge clk_hbm_ref);
        if(o_hbm_ready!==1 || rvalid!==0 || beats[0]!==0 || h_fault!==0 ||
           stripes.reader[0].used!==1) $fatal(1,"expected stranded descriptor");
        $display("OBS HBM reset: stalled R lost, used=1 beats=0 fault=0");

        restart();
        stall_return();
        rst_n=0; h_owner=0;
        repeat(64) @(negedge clk_hbm_ref);
        rst_n=1;
        repeat(64) @(negedge clk_hbm_ref);
        if(hvdata!==1 || h_fault!==1 || beats[0]!==0) $fatal(1,"expected stale return");
        $display("OBS core+request reset: stale R, fault=1");

        restart();
        stall_return();
        restart();
        stall_return();
        rready=1;
        repeat(32) @(negedge clk_hbm_ref);
        if(beats[0]!==1 || h_fault!==0 || rvalid!==0 || stripes.reader[0].used!==0)
            $fatal(1,"joint restart");
        $display("PASS joint flush and fresh transfer");
        $finish;
    end
    initial #50000 $fatal(1,"timeout");
endmodule
