`timescale 1ns/1ps
// Exercise the actual generated kernel wiring and the pinned host mux.
// Local behavioral models check payload and handshakes only. Use Xsim
// with -L xpm and without R1_MODEL_CDC to test the vendor primitives.
`ifdef R1_MODEL_CDC
module xpm_cdc_single #(parameter DEST_SYNC_FF=4,SRC_INPUT_REG=0)(
    input wire src_clk,src_in,dest_clk,output wire dest_out);
    logic [DEST_SYNC_FF-1:0] pipe=0;
    always @(posedge dest_clk) pipe<={pipe[DEST_SYNC_FF-2:0],src_in};
    assign dest_out=pipe[DEST_SYNC_FF-1];
endmodule
module xpm_cdc_async_rst #(parameter DEST_SYNC_FF=8,RST_ACTIVE_HIGH=1)(
    input wire src_arst,dest_clk,output wire dest_arst);
    logic [DEST_SYNC_FF-1:0] pipe='1;
    always @(posedge dest_clk or posedge src_arst)
        if(src_arst) pipe<='1; else pipe<={pipe[DEST_SYNC_FF-2:0],1'b0};
    assign dest_arst=pipe[DEST_SYNC_FF-1];
endmodule
module r1_channel #(parameter W=32)(
    input wire src,rst,dst,input wire [W-1:0] din,input wire push,output wire ready,
    output wire [W-1:0] dout,output wire valid,input wire pop
`ifdef R1_GUARDED
    ,output wire wbusy,rbusy
`endif
);
`ifdef R1_GUARDED
    xpm_cdc_async_rst #(.DEST_SYNC_FF(5)) wb(rst,src,wbusy);
    xpm_cdc_async_rst #(.DEST_SYNC_FF(7)) rb(rst,dst,rbusy);
`endif
    logic [W-1:0] memory [0:15];
    logic [4:0] head=0,tail=0;
    assign ready=!rst && (tail-head)!=5'd16;
    assign valid=!rst && head!=tail;
    assign dout=memory[head[3:0]];
    always @(posedge src) if(rst) tail<=0; else if(push && ready) begin
        memory[tail[3:0]]<=din;
        tail<=tail+1'b1;
    end
    always @(posedge dst) if(rst) head<=0; else if(valid && pop) head<=head+1'b1;
endmodule
`endif

module test_native;
    bit clk_hbm_ref=0,clk_hbm_axi=0,rst_n=0,hbm_axi_rst_n=0,h_owner=0;
    always #5 clk_hbm_ref=~clk_hbm_ref;
    bit clk=0, axi_running=1;
    always #2 clk=~clk;
    always #2 if(axi_running) clk_hbm_axi=~clk_hbm_axi;
    wire o_hbm_ready;
    cfg_bus_t hbm_kern_cfg_bus();
    wire [33:0] ha [0:31];
    wire [3:0] hl [0:31];
    wire [31:0] hv,hr,hack,hvdata,hend;
    wire [255:0] hd [0:31];
    wire [1:0] he [0:31];
`ifdef R1_GUARDED
    wire core_reset=!rst_n;
    wire r1_ready_ref,r1_stop,r1_trip_main,r1_online,r1_flush_main,r1_flush_ref;
`endif
    `include "native_extract.svh"

    bit initialized=1;
    assign raw_ready=initialized;

    // Bypass only the two vendor register slices after the shared mux.
    assign hbm_arvalid[MAP_PORT]=axi3_256b_hbm_mux.arvalid;
    assign hbm_araddr[MAP_PORT]=axi3_256b_hbm_mux.araddr;
    assign hbm_arlen[MAP_PORT]=axi3_256b_hbm_mux.arlen;
    assign hbm_arsize[MAP_PORT]=axi3_256b_hbm_mux.arsize;
    assign hbm_arburst[MAP_PORT]=axi3_256b_hbm_mux.arburst;
    assign hbm_arid[MAP_PORT]=axi3_256b_hbm_mux.arid;
    assign axi3_256b_hbm_mux.arready=hbm_arready[MAP_PORT];
    assign axi3_256b_hbm_mux.rvalid=hbm_rvalid[MAP_PORT];
    assign axi3_256b_hbm_mux.rdata=hbm_rdata[MAP_PORT];
    assign axi3_256b_hbm_mux.rid=hbm_rid[MAP_PORT];
    assign axi3_256b_hbm_mux.rresp=hbm_rresp[MAP_PORT];
    assign axi3_256b_hbm_mux.rlast=hbm_rlast[MAP_PORT];
    assign hbm_rready[MAP_PORT]=axi3_256b_hbm_mux.rready;
    wire [31:0] done;
    for(genvar p=0;p<32;p++) begin: model
        int sent=0,received=0,requests=0,responses=0;
        int slow=0,fast=0;
        assign ha[p]={p[4:0],sent[19:0],9'd0};
        assign hl[p]=15;
        assign hv[p]=sent<8 && h_owner;
        assign hr[p]=slow>96 && (slow+p)%7!=3;
        assign done[p]=received==128;
        assign hbm_arready[p]=hbm_kern_enable && (fast+p)%3!=0;
        assign hbm_rvalid[p]=responses<16*requests;
        assign hbm_rdata[p]={4{p[31:0],responses}};
        assign hbm_rlast[p]=responses%16==15;
        assign hbm_rid[p]=responses==36 ? 6'd1 : 6'd0;
        assign hbm_rresp[p]=responses==50 ? 2'b11 : 2'b00;
        always @(posedge clk_hbm_axi) begin
            fast<=fast+1;
            if(hbm_arvalid[p] && hbm_arready[p]) begin
                if(!h_owner || hbm_araddr[p]!=={p[4:0],requests[19:0],9'd0} ||
                   hbm_arlen[p]!==15 || hbm_arburst[p]!==1 ||
                   hbm_arsize[p]!==5 || hbm_arid[p]!==0) $fatal(1,"bad AR port %d",p);
                requests<=requests+1;
            end
            if(hbm_rvalid[p] && hbm_rready[p]) responses<=responses+1;
        end
        always @(posedge clk_hbm_ref) begin
            slow<=slow+1;
            if(hv[p] && hack[p]) sent<=sent+1;
            if(hvdata[p] && hr[p]) begin
                if(hd[p]!=={4{p[31:0],received}} || hend[p]!== (received%16==15) ||
                   he[p]!== (received==36 ? 2'd2 : received==50 ? 2'd3 : 2'd0))
                    $fatal(1,"bad return port %d beat %d",p,received);
                received<=received+1;
            end
        end
    end
    initial begin
        axi3_256b_bus.arvalid=0;
        axi3_256b_bus.araddr=34'h12340;
        repeat(32) @(negedge clk_hbm_ref);
        @(negedge clk_hbm_axi);
        axi_running=0;
        rst_n=1;
        repeat(48) @(negedge clk);
        if(o_hbm_ready!==0) $fatal(1,"ready during HBM reset");
        hbm_axi_rst_n=1;
        repeat(48) @(negedge clk);
        if(o_hbm_ready!==0) $fatal(1,"ready without HBM clock");
        axi_running=1;
        repeat(32) begin
            @(negedge clk_hbm_axi);
            if(o_hbm_ready!==0) $fatal(1,"early converter release");
        end
        repeat(16) @(negedge clk);
        if(o_hbm_ready!==1) $fatal(1,"converter stuck in reset");
        hbm_axi_rst_n=0;
        #1;
        if(o_hbm_ready!==0) $fatal(1,"reset reassertion failed");
        repeat(32) @(negedge clk_hbm_ref);
        hbm_axi_rst_n=1;
        repeat(32) @(negedge clk_hbm_ref);
        if(o_hbm_ready!==1) $fatal(1,"converter restart failed");
        @(negedge clk);
        initialized=0;
        #1;
        if(o_hbm_ready!==1) $fatal(1,"combinational ready path");
        @(negedge clk);
        if(o_hbm_ready!==0) $fatal(1,"ready stuck high");
        initialized=1;
        @(negedge clk);
        if(o_hbm_ready!==1) $fatal(1,"ready stuck low");
        rst_n=0;
        #1;
        if(o_hbm_ready!==0) $fatal(1,"main reset reassertion failed");
        repeat(8) @(negedge clk);
        rst_n=1;
        repeat(32) begin
            @(negedge clk);
            if(o_hbm_ready!==0) $fatal(1,"early restart after main reset");
        end
        repeat(16) @(negedge clk);
        if(o_hbm_ready!==1) $fatal(1,"main reset restart failed");
        if(hbm_kern_enable!==0 || hbm_araddr[MAP_PORT]!==34'h12340)
            $fatal(1,"host mux before launch");
        h_owner=1;
        wait(&done);
        if(axi3_256b_bus.arready!==0 || axi3_256b_bus.rvalid!==0)
            $fatal(1,"DMA isolation");
`ifdef R1_GUARDED
        // No warm restart even after converter ready returns.
        @(negedge clk);
        rst_n=0;
        h_owner=0;
        repeat(8) @(negedge clk);
        rst_n=1;
        repeat(128) @(negedge clk_hbm_ref);
        if (!r1_trip_main || r1_online || !r1_stop || !hbm_kern_enable ||
            (|hack) || (|hvdata))
            $fatal(1,"split reset escaped quarantine");
        for (int port=0;port<32;port++)
            if (hbm_kern_rready[port]!==0) $fatal(1,"return during quarantine");
        $display("PASS mux quarantine");
`endif
        $display("PASS mux=%0d ports=32 bursts=256 beats=4096",MAP_PORT);
        $finish;
    end
    initial #100000 $fatal(1,"timeout");
endmodule
