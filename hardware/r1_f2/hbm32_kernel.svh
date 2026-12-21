// Injected inside the pinned CL_MEM_PERF HBM generate block. Host DMA
// owns MAP_PORT until the single launch, then R1 owns all ports until reset.
    wire hbm_kern_enable;
    wire r1_req_rst;
    xpm_cdc_async_rst #(.DEST_SYNC_FF(8),.RST_ACTIVE_HIGH(1)) req_reset(
        .src_arst(!rst_n),.dest_clk(clk_hbm_ref),.dest_arst(r1_req_rst));
    xpm_cdc_single #(.DEST_SYNC_FF(4),.SRC_INPUT_REG(0)) owner_sync(
        .src_clk(clk_hbm_ref),.src_in(h_owner),
        .dest_clk(clk_hbm_axi),.dest_out(hbm_kern_enable));
    assign hbm_kern_cfg_bus.ack=hbm_kern_cfg_bus.wr || hbm_kern_cfg_bus.rd;
    assign hbm_kern_cfg_bus.rdata=32'h48424d32;

    for(genvar p=0;p<32;p++) begin: native_r1
        wire request,space;
        wire [1:0] response=(|hbm_kern_rid[p]) ? 2'b10 : hbm_kern_rresp[p];
        r1_channel #(.W(38)) ar_fifo(
            .src(clk_hbm_ref),.rst(r1_req_rst),.dst(clk_hbm_axi),
            .din({ha[p],hl[p]}),.push(hv[p]),.ready(hack[p]),
            .dout({hbm_kern_araddr[p],hbm_kern_arlen[p]}),
            .valid(request),.pop(hbm_kern_enable && hbm_kern_arready[p]));
        assign hbm_kern_arvalid[p]=hbm_kern_enable && request;
        assign hbm_kern_arburst[p]=2'b01;
        assign hbm_kern_arsize[p]=3'd5;
        assign hbm_kern_arid[p]='0;
        r1_channel #(.W(259)) r_fifo(
            .src(clk_hbm_axi),.rst(!hbm_axi_rst_n),.dst(clk_hbm_ref),
            .din({hbm_kern_rdata[p],response,hbm_kern_rlast[p]}),
            .push(hbm_kern_enable && hbm_kern_rvalid[p]),.ready(space),
            .dout({hd[p],he[p],hend[p]}),.valid(hvdata[p]),.pop(hr[p]));
        assign hbm_kern_rready[p]=hbm_kern_enable && space;
        assign hbm_kern_awaddr[p]='0;
        assign hbm_kern_awburst[p]='0;
        assign hbm_kern_awid[p]='0;
        assign hbm_kern_awlen[p]='0;
        assign hbm_kern_awsize[p]='0;
        assign hbm_kern_awvalid[p]=0;
        assign hbm_kern_wvalid[p]=0;
        assign hbm_kern_wlast[p]=0;
        assign hbm_kern_wdata[p]='0;
        assign hbm_kern_wstrb[p]='0;
        assign hbm_kern_bready[p]=0;
    end
