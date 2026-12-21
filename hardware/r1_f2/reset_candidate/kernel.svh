// Demonstrator boundary. Extra inputs cold and core_reset are independent
// of the native request and physical reset roots. See reset_candidate.md.
    wire cold_ref,cold_axi,cold_main,trip_ref,trip_axi,trip_main;
    wire flush_ref,flush_axi,unused_flush;
    r1_guard ref_guard(clk_hbm_ref,cold,core_reset,!rst_n,!hbm_axi_rst_n,
                       cold_ref,trip_ref,flush_ref);
    r1_guard axi_guard(clk_hbm_axi,cold,core_reset,!rst_n,!hbm_axi_rst_n,
                       cold_axi,trip_axi,flush_axi);
    r1_guard main_guard(clk,cold,core_reset,!rst_n,!hbm_axi_rst_n,
                        cold_main,trip_main,unused_flush);

    wire [31:0] ar_wbusy,ar_rbusy,r_wbusy,r_rbusy;
    logic ref_ok,axi_ok;
    always_ff @(posedge clk_hbm_ref or posedge cold_ref)
        if(cold_ref) ref_ok<=0;
        else ref_ok<=!flush_ref && !trip_ref && !(|ar_wbusy) && !(|r_rbusy);
    always_ff @(posedge clk_hbm_axi or posedge cold_axi)
        if(cold_axi) axi_ok<=0;
        else axi_ok<=!flush_axi && !trip_axi && !(|ar_rbusy) && !(|r_wbusy);

    wire ref_up,axi_up;
    r1_peer ref_join(clk_hbm_ref,ref_ok,clk,cold_main,ref_up);
    r1_peer axi_join(clk_hbm_axi,axi_ok,clk,cold_main,axi_up);
    logic joined;
    always_ff @(posedge clk or posedge cold_main)
        if(cold_main) joined<=0;
        else if(ref_up && axi_up && o_hbm_ready && !trip_main) joined<=1;
    wire ref_go,axi_go,owner;
    r1_peer ref_release(clk,joined,clk_hbm_ref,cold_ref,ref_go);
    r1_peer axi_release(clk,joined,clk_hbm_axi,cold_axi,axi_go);
    r1_peer claim(clk_hbm_ref,h_owner,clk_hbm_axi,cold_axi,owner);
    wire ref_ack,axi_ack;
    r1_peer ref_acknowledge(clk_hbm_ref,ref_go,clk,cold_main,ref_ack);
    r1_peer axi_acknowledge(clk_hbm_axi,axi_go,clk,cold_main,axi_ack);

    // Never return ownership to DMA just because the core reset.
    logic hbm_kern_enable;
    always_ff @(posedge clk_hbm_axi or posedge cold_axi)
        if(cold_axi) hbm_kern_enable<=0;
        else if(owner && axi_go && !trip_axi) hbm_kern_enable<=1;

    wire rst=cold_ref || trip_ref || !ref_go; // also reset the reader's client
    wire run_axi=axi_go && hbm_kern_enable && !trip_axi && !cold_axi;
    wire reset_fault=trip_main;
    // At the main-domain status reply boundary, even a queued PASS loses.
    wire [31:0] safe_status=(cold_main || trip_main) ? 32'h40 :
                            (!(joined && ref_ack && axi_ack) ? 32'b0 : raw_status);
    wire h_fault=trip_ref || reader_fault;

    // Only a reset shared with the AXI slave can cancel a stalled AR.
    // hbm_local is the archived physical reset synchronizer, NOT reset_hbm.
    wire bus_reset=cold_axi || hbm_local;
    for(genvar p=0;p<32;p++) begin: native_r1
        wire request,space,credit,returned;
        wire [37:0] next_ar;
        logic [37:0] payload;
        logic offered;
        wire load=run_axi && (!offered || hbm_kern_arready[p]);
        assign hack[p]=!rst && credit;
        r1_channel #(.W(38)) ar_fifo(
            .src(clk_hbm_ref),.rst(flush_ref),.dst(clk_hbm_axi),
            .din({ha[p],hl[p]}),.push(!rst && hv[p]),.ready(credit),
            .dout(next_ar),.valid(request),.pop(load),
            .wbusy(ar_wbusy[p]),.rbusy(ar_rbusy[p]));
        always_ff @(posedge clk_hbm_axi or posedge bus_reset)
            if(bus_reset) offered<=0;
            else if(load) offered<=request;
            else if(hbm_kern_arready[p]) offered<=0;
        always_ff @(posedge clk_hbm_axi)
            if(load && request) payload<=next_ar;
        assign {hbm_kern_araddr[p],hbm_kern_arlen[p]}=payload;
        assign hbm_kern_arvalid[p]=offered;
        assign hbm_kern_arburst[p]=2'b01;
        assign hbm_kern_arsize[p]=3'd5;
        assign hbm_kern_arid[p]='0;
        wire [1:0] response=(|hbm_kern_rid[p]) ? 2'b10 : hbm_kern_rresp[p];
        r1_channel #(.W(259)) r_fifo(
            .src(clk_hbm_axi),.rst(flush_axi),.dst(clk_hbm_ref),
            .din({hbm_kern_rdata[p],response,hbm_kern_rlast[p]}),
            .push(run_axi && hbm_kern_rvalid[p]),.ready(space),
            .dout({hd[p],he[p],hend[p]}),.valid(returned),.pop(!rst && hr[p]),
            .wbusy(r_wbusy[p]),.rbusy(r_rbusy[p]));
        assign hvdata[p]=!rst && returned;
        assign hbm_kern_rready[p]=run_axi && space;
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
    assign hbm_kern_cfg_bus.ack=hbm_kern_cfg_bus.wr || hbm_kern_cfg_bus.rd;
    assign hbm_kern_cfg_bus.rdata=32'h48424d32;
