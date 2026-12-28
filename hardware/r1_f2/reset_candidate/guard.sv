`timescale 1ns/1ps
// cold is a separate, supervised reset shared with the physical peer.
// Keep cold asserted with clocks running through release of all other
// requests. A request still active at the end of cold inhibits startup.
module r1_trip(input wire clk, cold_local, asserted, output logic fault);
    always_ff @(posedge clk or posedge asserted)
        if(asserted) fault<=1;
        else if(cold_local) fault<=0;
endmodule

// Inputs are already captured in this clock domain. Share converter
// captures, never combine independent requests before synchronization.
module r1_guard(input wire clk,cold,core_reset,request_reset,physical_reset,
                output wire cold_local,fault,output logic fifo_reset);
    xpm_cdc_async_rst #(.DEST_SYNC_FF(8),.RST_ACTIVE_HIGH(1)) power_reset(
        .src_arst(cold),.dest_clk(clk),.dest_arst(cold_local));
    wire a,b,c;
    r1_trip core(clk,cold_local,core_reset,a);
    r1_trip req(clk,cold_local,request_reset,b);
    r1_trip phy(clk,cold_local,physical_reset,c);
    assign fault=a || b || c;
    // FIFO rst is synchronous to its write clock. Never flush one queue
    // in response to a local trip. Stop all enables before cold flush.
    logic delay_reset;
    always_ff @(posedge clk) begin
        delay_reset<=cold_local;
        fifo_reset<=delay_reset;
    end
endmodule

// Each input must be a registered level in its source domain. Clear the
// local history on cold so an old synchronized high cannot open the gate.
module r1_peer(input wire src,level,dst,cold_local,output logic seen);
    wire synced;
    xpm_cdc_single #(.DEST_SYNC_FF(4),.SRC_INPUT_REG(0)) sync(
        .src_clk(src),.src_in(level),.dest_clk(dst),.dest_out(synced));
    logic [3:0] age;
    always_ff @(posedge dst or posedge cold_local)
        if(cold_local) begin age<=0; seen<=0; end
        else begin age<={age[2:0],1'b1}; seen<=age[3] && synced; end
endmodule

// Configuration initializes the supervisor exactly once. No local request,
// including simultaneous requests, can re-arm it. External supervision must
// reset the peer and isolate DMA before loading a fresh configuration.
module r1_startup(input wire refclk, main_clk, ready, output logic cold=1,
                  output wire ready_ref);
    xpm_cdc_single #(.DEST_SYNC_FF(4),.SRC_INPUT_REG(0)) sync_ready(
        .src_clk(main_clk),.src_in(ready),.dest_clk(refclk),.dest_out(ready_ref));
    logic [5:0] age=0;
    always_ff @(posedge refclk)
        if (!ready_ref) age<=0;
        else if (&age) cold<=0;
        else age<=age+1'b1;
endmodule
