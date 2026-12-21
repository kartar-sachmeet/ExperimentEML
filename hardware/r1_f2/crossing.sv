// Transfer an entire ready/valid beat as one word. The two clocks share
// a source. Neither the shell nor the core may reset mid-transaction.
module r1_channel #(parameter integer W=32)(
    input wire src, rst, dst,
    input wire [W-1:0] din, input wire push, output wire ready,
    output wire [W-1:0] dout, output wire valid, input wire pop
);
    wire full, empty, wbusy, rbusy;
    assign ready = !rst && !wbusy && !full;
    assign valid = !rbusy && !empty;
    xpm_fifo_async #(
        .FIFO_MEMORY_TYPE("distributed"), .FIFO_WRITE_DEPTH(16),
        .WRITE_DATA_WIDTH(W), .READ_DATA_WIDTH(W), .READ_MODE("fwft"),
        .FIFO_READ_LATENCY(0), .CDC_SYNC_STAGES(2), .RELATED_CLOCKS(1),
        .USE_ADV_FEATURES("0000"), .SIM_ASSERT_CHK(1)
    ) fifo (
        .rst(rst), .wr_clk(src), .rd_clk(dst),
        .wr_en(push && ready), .rd_en(valid && pop),
        .din(din), .dout(dout), .full(full), .empty(empty),
        .wr_rst_busy(wbusy), .rd_rst_busy(rbusy),
        .sleep(1'b0), .injectsbiterr(1'b0), .injectdbiterr(1'b0)
    );
endmodule

module r1_shell(
`ifdef R1_HBM32
    output wire [33:0] ha [0:31],
    output wire [3:0] hl [0:31],
    output wire [31:0] hv,hr,
    input wire [31:0] hack,hvdata,hend,
    input wire [255:0] hd [0:31],
    input wire [1:0] he [0:31],
    output wire h_owner,
`endif
    input wire aclk,aresetn,ddr_ready,hbm_ready,
    axi_bus_t.slave cl_axi_mstr_bus,
    cfg_bus_t.slave axi_mstr_cfg_bus
);
    wire slow, slow_rst;
    wire rst = !aresetn;
    BUFGCE_DIV #(.BUFGCE_DIVIDE(3), .SIM_DEVICE("ULTRASCALE_PLUS"))
        divider(.I(aclk),.O(slow),.CE(1'b1),.CLR(1'b0));
    xpm_cdc_async_rst #(.DEST_SYNC_FF(8),.RST_ACTIVE_HIGH(1))
        sync_reset(.src_arst(rst),.dest_clk(slow),.dest_arst(slow_rst));

    axi_bus_t bus();
    cfg_bus_t cfg();
    r1_f2_hdk core(
`ifdef R1_HBM32
        .ha,.hl,.hv,.hr,.hack,.hvdata,.hend,.hd,.he,.h_owner,
`endif
        .aclk(slow),.aresetn(!slow_rst),.ddr_ready,.hbm_ready,
                    .cl_axi_mstr_bus(bus),.axi_mstr_cfg_bus(cfg));
    // The HDK decoder can hold a request high on consecutive cycles
    // while registering slv_did_req. One OCL transaction is outstanding
    // until its reply. Capture the assertion edge and retain it through
    // FIFO reset/backpressure, even when the strobe outlasts acceptance.
    wire strobe = axi_mstr_cfg_bus.wr || axi_mstr_cfg_bus.rd;
    logic pending, held;
    logic [64:0] request;
    wire accepted, take, write_cmd, response_ready;
    always_ff @(posedge aclk) begin
        if (rst) begin
            pending <= 0;
            held <= 0;
        end else begin
            held <= strobe;
            if (strobe && !held) begin
                pending <= 1;
                request <= {axi_mstr_cfg_bus.wr,axi_mstr_cfg_bus.addr,axi_mstr_cfg_bus.wdata};
            end else if (accepted) pending <= 0;
        end
    end
    r1_channel #(65) commands(aclk,rst,slow,request,pending,accepted,
        {write_cmd,cfg.addr,cfg.wdata},take,response_ready && !slow_rst);
    assign cfg.wr = take && write_cmd && response_ready && !slow_rst;
    assign cfg.rd = take && !write_cmd && response_ready && !slow_rst;
    r1_channel #(32) replies(slow,slow_rst,aclk,cfg.rdata,cfg.ack,response_ready,
        axi_mstr_cfg_bus.rdata,axi_mstr_cfg_bus.ack,1'b1);

    assign cl_axi_mstr_bus.arid=0;
    assign cl_axi_mstr_bus.awid=0;
    assign cl_axi_mstr_bus.wid=0;
    assign cl_axi_mstr_bus.arsize=6;
    assign cl_axi_mstr_bus.awsize=6;
    assign cl_axi_mstr_bus.arburst=1;
    assign cl_axi_mstr_bus.awburst=1;
    assign cl_axi_mstr_bus.araddr[63:37]=0;
    assign cl_axi_mstr_bus.awaddr[63:37]=0;
    r1_channel #(45) ar(slow,slow_rst,aclk,{bus.araddr[36:0],bus.arlen},bus.arvalid,bus.arready,
        {cl_axi_mstr_bus.araddr[36:0],cl_axi_mstr_bus.arlen},cl_axi_mstr_bus.arvalid,cl_axi_mstr_bus.arready);
    r1_channel #(45) aw(slow,slow_rst,aclk,{bus.awaddr[36:0],bus.awlen},bus.awvalid,bus.awready,
        {cl_axi_mstr_bus.awaddr[36:0],cl_axi_mstr_bus.awlen},cl_axi_mstr_bus.awvalid,cl_axi_mstr_bus.awready);
    r1_channel #(577) w(slow,slow_rst,aclk,{bus.wdata,bus.wstrb,bus.wlast},bus.wvalid,bus.wready,
        {cl_axi_mstr_bus.wdata,cl_axi_mstr_bus.wstrb,cl_axi_mstr_bus.wlast},
        cl_axi_mstr_bus.wvalid,cl_axi_mstr_bus.wready);
    assign bus.rid=0;
    assign bus.bid=0;
    r1_channel #(515) r(aclk,rst,slow,
        {cl_axi_mstr_bus.rdata,cl_axi_mstr_bus.rlast,(|cl_axi_mstr_bus.rid)?2'b10:cl_axi_mstr_bus.rresp},
        cl_axi_mstr_bus.rvalid,cl_axi_mstr_bus.rready,{bus.rdata,bus.rlast,bus.rresp},bus.rvalid,bus.rready);
    r1_channel #(2) b(aclk,rst,slow,(|cl_axi_mstr_bus.bid)?2'b10:cl_axi_mstr_bus.bresp,
        cl_axi_mstr_bus.bvalid,cl_axi_mstr_bus.bready,bus.bresp,bus.bvalid,bus.bready);
endmodule
