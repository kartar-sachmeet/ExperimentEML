// Single-shot R1 board test core. The shell must supply the AXI interconnect,
// register interface and clocks. Start only after both memories are ready.
module r1_f2_smoke #(
`ifdef R1_DIRECT32
    parameter integer PORTS=32
`else
    parameter integer PORTS=4
`endif
)(
    input wire clk, rst, start,
    output wire done, fault, passed,
    output logic [63:0] cycles, weight_beats,
    output logic [17:0] first_token, second_token,
    output wire [33:0] hbm_addr [0:PORTS-1],
    output wire [7:0] arlen [0:PORTS-1],
    output wire [2:0] arid [0:PORTS-1], arsize [0:PORTS-1],
    output wire [1:0] arburst [0:PORTS-1],
    output wire [PORTS-1:0] arvalid, input wire [PORTS-1:0] arready,
    input wire [255:0] rdata [0:PORTS-1], input wire [2:0] rid [0:PORTS-1],
    input wire [1:0] rresp [0:PORTS-1], input wire [PORTS-1:0] rlast,rvalid,
    output wire [PORTS-1:0] rready,
    output wire [33:0] awaddr,kv_araddr,
    output wire [7:0] awlen,kv_arlen,
    output wire [2:0] awsize,kv_arsize,awid,kv_arid,
    output wire [1:0] awburst,kv_arburst,
    output wire awvalid,kv_arvalid,wvalid,wlast,bready,kv_rready,
    output wire [255:0] wdata,output wire [31:0] wstrb,
    input wire awready,kv_arready,wready,bvalid,kv_rvalid,kv_rlast,
    input wire [2:0] bid,kv_rid,input wire [1:0] bresp,kv_rresp,
    input wire [255:0] kv_rdata,
    output wire [35:0] const_addr,output wire const_valid,input wire const_ready,
    input wire [511:0] const_data,input wire [1:0] const_resp,
    input wire const_rvalid,const_last,output wire const_rready
`ifdef R1_BATCH4
    // Contexts 1..3 read KV history and constants through their own arbiter lanes.
    // All 4 contexts share the KV write port one 4 KiB page at a time.
    ,output logic [17:0] peer_first [0:2], output logic [17:0] peer_second [0:2],
    output wire [33:0] peer_kv_araddr [0:2], output wire [7:0] peer_kv_arlen [0:2],
    output wire [2:0] peer_kv_arid [0:2], output wire [2:0] peer_kv_arvalid, peer_kv_rready,
    input wire [2:0] peer_kv_arready, peer_kv_rvalid, peer_kv_rlast,
    input wire [2:0] peer_kv_rid [0:2], input wire [1:0] peer_kv_rresp [0:2], input wire [255:0] peer_kv_rdata [0:2],
    output wire [35:0] peer_const_addr [0:2], output wire [2:0] peer_const_valid, input wire [2:0] peer_const_ready,
    input wire [511:0] peer_const_data [0:2], input wire [1:0] peer_const_resp [0:2],
    input wire [2:0] peer_const_rvalid, peer_const_last, output wire [2:0] peer_const_rready
`elsif R1_BATCH2
    // Context 1 reads KV history and constants through its own arbiter lanes.
    // Both contexts share the KV write port one 4 KiB page at a time.
    ,output logic [17:0] peer_first, peer_second,
    output wire [33:0] peer_kv_araddr, output wire [7:0] peer_kv_arlen,
    output wire [2:0] peer_kv_arid, output wire peer_kv_arvalid, peer_kv_rready,
    input wire peer_kv_arready, peer_kv_rvalid, peer_kv_rlast,
    input wire [2:0] peer_kv_rid, input wire [1:0] peer_kv_rresp, input wire [255:0] peer_kv_rdata,
    output wire [35:0] peer_const_addr, output wire peer_const_valid, input wire peer_const_ready,
    input wire [511:0] peer_const_data, input wire [1:0] peer_const_resp,
    input wire peer_const_rvalid, peer_const_last, output wire peer_const_rready
`endif
);
    wire [33:0] araddr [0:PORTS-1];
    // Legacy banks share two stripe windows. Direct32 supplies physical addresses.
    for(genvar i=0;i<PORTS;i++) begin: stripe
        assign hbm_addr[i] = PORTS==32 ? araddr[i] : araddr[i] + ((i%2)==1 ? 34'h080000000 : 34'd0);
    end
    wire rom_valid,rom_ready,rom_error,emit_valid;
    wire [31:0] rom_addr;
    wire [63:0] rom_data;
    wire [17:0] emit_token;
    logic launched;
    logic [1:0] count;
    wire launch = start && !launched && !rst;
    assign passed = done && !fault && count==2 && first_token==692 &&
                    second_token==151649 && weight_beats==169027168;
`ifdef R1_BATCH4
    wire [2:0] peer_rom_valid, peer_rom_ready, peer_rom_error, peer_emit;
    wire [31:0] peer_rom_addr [0:2];
    wire [63:0] peer_rom_data [0:2];
    wire [17:0] peer_token [0:2];
    logic [1:0] peer_count [0:2];
    for (genvar p = 0; p < 3; p++) begin : g_peer
        always_ff @(posedge clk) begin
            if (rst) begin peer_count[p] <= 0; peer_first[p] <= 0; peer_second[p] <= 0; end
            else if (peer_emit[p]) begin
                if (peer_count[p] == 0) peer_first[p] <= peer_token[p];
                else peer_second[p] <= peer_token[p];
                if (peer_count[p] != 3) peer_count[p] <= peer_count[p] + 1;
            end
        end
        r1_f2_rom peer_constants(
            .rom_valid(peer_rom_valid[p]), .rom_addr(peer_rom_addr[p]),
            .rom_ready(peer_rom_ready[p]), .rom_error(peer_rom_error[p]), .rom_data(peer_rom_data[p]),
            .araddr(peer_const_addr[p]), .arvalid(peer_const_valid[p]), .arready(peer_const_ready[p]),
            .rdata(peer_const_data[p]), .rresp(peer_const_resp[p]), .rvalid(peer_const_rvalid[p]),
            .rlast(peer_const_last[p]), .rready(peer_const_rready[p]), .clk, .rst);
    end
`elsif R1_BATCH2
    wire peer_rom_valid,peer_rom_ready,peer_rom_error,peer_emit;
    wire [31:0] peer_rom_addr;
    wire [63:0] peer_rom_data;
    wire [17:0] peer_token;
    logic [1:0] peer_count;
    always_ff @(posedge clk) begin
        if(rst) begin peer_count<=0; peer_first<=0; peer_second<=0; end
        else if(peer_emit) begin
            if(peer_count==0) peer_first<=peer_token;
            else peer_second<=peer_token;
            if(peer_count!=3) peer_count<=peer_count+1;
        end
    end
    r1_f2_rom peer_constants(.rom_valid(peer_rom_valid),.rom_addr(peer_rom_addr),
        .rom_ready(peer_rom_ready),.rom_error(peer_rom_error),.rom_data(peer_rom_data),
        .araddr(peer_const_addr),.arvalid(peer_const_valid),.arready(peer_const_ready),
        .rdata(peer_const_data),.rresp(peer_const_resp),.rvalid(peer_const_rvalid),
        .rlast(peer_const_last),.rready(peer_const_rready),.clk,.rst);
`endif
    always_ff @(posedge clk) begin
        if(rst) begin
            launched<=0; count<=0; cycles<=0; weight_beats<=0;
            first_token<=0; second_token<=0;
        end else begin
            if(launch) launched<=1;
            if((launch || launched) && !done && !fault) cycles<=cycles+1;
            weight_beats<=weight_beats+64'($countones(rvalid & rready));
            if(emit_valid) begin
                if(count==0) first_token<=emit_token;
                else second_token<=emit_token;
                if(count!=3) count<=count+1;
            end
        end
    end
    r1_f2_rom constants(.araddr(const_addr),.arvalid(const_valid),.arready(const_ready),
        .rdata(const_data),.rresp(const_resp),.rvalid(const_rvalid),.rlast(const_last),
        .rready(const_rready),.*);
`ifdef R1_BATCH4
    // Contexts 0..3 run ROM prompt words 0, 1, 2, 3 with disjoint 4 GiB KV apertures.
    wire [31:0] prompt_base [0:3];
    wire [33:0] kv_base [0:3];
    assign prompt_base[0]=32'd0; assign prompt_base[1]=32'd1;
    assign prompt_base[2]=32'd2; assign prompt_base[3]=32'd3;
    assign kv_base[0]=34'h000000000; assign kv_base[1]=34'h100000000;
    assign kv_base[2]=34'h200000000; assign kv_base[3]=34'h300000000;
    wire [33:0] c_awaddr [0:3], c_kv_araddr [0:3];
    wire [7:0] c_awlen [0:3], c_kv_arlen [0:3];
    wire [2:0] c_awsize [0:3], c_kv_arsize [0:3], c_awid [0:3], c_kv_arid [0:3];
    wire [1:0] c_awburst [0:3], c_kv_arburst [0:3];
    wire [3:0] c_awvalid,c_wvalid,c_wlast,c_bready,c_kv_arvalid,c_kv_rready;
    wire [3:0] c_awready,c_wready,c_bvalid;
    wire [255:0] c_wdata [0:3];
    wire [31:0] c_wstrb [0:3];
    wire [2:0] c_bid [0:3], c_kv_rid [0:3];
    wire [1:0] c_bresp [0:3], c_kv_rresp [0:3];
    wire [255:0] c_kv_rdata [0:3];
    wire [17:0] tokens [0:3];
    wire [3:0] emits,c_rom_valid;
    wire [31:0] c_rom_addr [0:3];
    wire [63:0] c_rom_data [0:3];
    assign emit_valid=emits[0]; assign emit_token=tokens[0];
    assign rom_valid=c_rom_valid[0]; assign rom_addr=c_rom_addr[0]; assign c_rom_data[0]=rom_data;
    assign kv_araddr=c_kv_araddr[0]; assign kv_arlen=c_kv_arlen[0]; assign kv_arsize=c_kv_arsize[0];
    assign kv_arid=c_kv_arid[0]; assign kv_arburst=c_kv_arburst[0];
    assign kv_arvalid=c_kv_arvalid[0]; assign kv_rready=c_kv_rready[0];
    assign c_kv_rdata[0]=kv_rdata; assign c_kv_rid[0]=kv_rid; assign c_kv_rresp[0]=kv_rresp;
    for (genvar p = 0; p < 3; p++) begin : g_wire_peer
        assign peer_emit[p]      = emits[p+1];
        assign peer_token[p]     = tokens[p+1];
        assign peer_rom_valid[p] = c_rom_valid[p+1];
        assign peer_rom_addr[p]  = c_rom_addr[p+1];
        assign c_rom_data[p+1]   = peer_rom_data[p];
        assign peer_kv_araddr[p] = c_kv_araddr[p+1];
        assign peer_kv_arlen[p]  = c_kv_arlen[p+1];
        assign peer_kv_arid[p]   = c_kv_arid[p+1];
        assign peer_kv_arvalid[p]= c_kv_arvalid[p+1];
        assign peer_kv_rready[p] = c_kv_rready[p+1];
        assign c_kv_rdata[p+1]   = peer_kv_rdata[p];
        assign c_kv_rid[p+1]     = peer_kv_rid[p];
        assign c_kv_rresp[p+1]   = peer_kv_rresp[p];
    end
    r1_f2_write_mux #(.N(4)) writes(.clk,.rst,.awaddr(c_awaddr),.awlen(c_awlen),.awsize(c_awsize),
        .awid(c_awid),.awburst(c_awburst),.awvalid(c_awvalid),.awready(c_awready),
        .wdata(c_wdata),.wstrb(c_wstrb),.wvalid(c_wvalid),.wlast(c_wlast),.wready(c_wready),
        .bid(c_bid),.bresp(c_bresp),.bvalid(c_bvalid),.bready(c_bready),
        .m_awaddr(awaddr),.m_awlen(awlen),.m_awsize(awsize),.m_awid(awid),.m_awburst(awburst),
        .m_awvalid(awvalid),.m_awready(awready),.m_wdata(wdata),.m_wstrb(wstrb),
        .m_wvalid(wvalid),.m_wlast(wlast),.m_wready(wready),
        .m_bid(bid),.m_bresp(bresp),.m_bvalid(bvalid),.m_bready(bready));
    r1_quad #(.BANKS(PORTS/2)) core(.clk,.rst,.start(launch),.prompt(18'd1),.decisions(18'd2),
        .prompt_base,.base(kv_base),.done,.fault,.lockstep_fault(),.bank_start(),
        .emit_valid(emits),.emit_ready(4'b1111),.emit_token(tokens),
        .rom_valid(c_rom_valid),.rom_addr(c_rom_addr),.rom_ready({peer_rom_ready,rom_ready}),
        .rom_error({peer_rom_error,rom_error}),.rom_data(c_rom_data),
        .araddr,.arlen,.arid,.arsize,.arburst,.arvalid,.arready,.rdata,.rid,.rresp,.rlast,.rvalid,.rready,
        .awaddr(c_awaddr),.kv_araddr(c_kv_araddr),.awlen(c_awlen),.kv_arlen(c_kv_arlen),
        .awsize(c_awsize),.kv_arsize(c_kv_arsize),.awid(c_awid),.kv_arid(c_kv_arid),
        .awburst(c_awburst),.kv_arburst(c_kv_arburst),.awvalid(c_awvalid),.kv_arvalid(c_kv_arvalid),
        .wvalid(c_wvalid),.wlast(c_wlast),.bready(c_bready),.kv_rready(c_kv_rready),
        .wdata(c_wdata),.wstrb(c_wstrb),.awready(c_awready),
        .kv_arready({peer_kv_arready,kv_arready}),.wready(c_wready),.bvalid(c_bvalid),
        .kv_rvalid({peer_kv_rvalid,kv_rvalid}),.kv_rlast({peer_kv_rlast,kv_rlast}),
        .bid(c_bid),.kv_rid(c_kv_rid),.bresp(c_bresp),.kv_rresp(c_kv_rresp),.kv_rdata(c_kv_rdata)
`ifdef VERILATOR
        ,.op(),.layer(),.step(),.batch_count(),.ready(),.valid(),.data(),
        .debug_state(),.debug_we(),.debug_addr(),.debug_word()
`endif
    );
`elsif R1_BATCH2
    // Context 0 runs ROM word 0 (151646). Context 1 runs ROM word 1 (17).
    wire [31:0] prompt_base [0:1];
    wire [33:0] kv_base [0:1];
    assign prompt_base[0]=0; assign prompt_base[1]=1;
    assign kv_base[0]=0; assign kv_base[1]=34'h200000000;
    wire [33:0] c_awaddr [0:1], c_kv_araddr [0:1];
    wire [7:0] c_awlen [0:1], c_kv_arlen [0:1];
    wire [2:0] c_awsize [0:1], c_kv_arsize [0:1], c_awid [0:1], c_kv_arid [0:1];
    wire [1:0] c_awburst [0:1], c_kv_arburst [0:1];
    wire [1:0] c_awvalid,c_wvalid,c_wlast,c_bready,c_kv_arvalid,c_kv_rready;
    wire [1:0] c_awready,c_wready,c_bvalid;
    wire [255:0] c_wdata [0:1];
    wire [31:0] c_wstrb [0:1];
    wire [2:0] c_bid [0:1], c_kv_rid [0:1];
    wire [1:0] c_bresp [0:1], c_kv_rresp [0:1];
    wire [255:0] c_kv_rdata [0:1];
    wire [17:0] tokens [0:1];
    wire [1:0] emits,c_rom_valid;
    wire [31:0] c_rom_addr [0:1];
    wire [63:0] c_rom_data [0:1];
    assign emit_valid=emits[0]; assign peer_emit=emits[1];
    assign emit_token=tokens[0]; assign peer_token=tokens[1];
    assign rom_valid=c_rom_valid[0]; assign peer_rom_valid=c_rom_valid[1];
    assign rom_addr=c_rom_addr[0]; assign peer_rom_addr=c_rom_addr[1];
    assign c_rom_data[0]=rom_data; assign c_rom_data[1]=peer_rom_data;
    assign kv_araddr=c_kv_araddr[0]; assign kv_arlen=c_kv_arlen[0]; assign kv_arsize=c_kv_arsize[0];
    assign kv_arid=c_kv_arid[0]; assign kv_arburst=c_kv_arburst[0];
    assign kv_arvalid=c_kv_arvalid[0]; assign kv_rready=c_kv_rready[0];
    assign peer_kv_araddr=c_kv_araddr[1]; assign peer_kv_arlen=c_kv_arlen[1];
    assign peer_kv_arid=c_kv_arid[1];
    assign peer_kv_arvalid=c_kv_arvalid[1]; assign peer_kv_rready=c_kv_rready[1];
    assign c_kv_rdata[0]=kv_rdata; assign c_kv_rdata[1]=peer_kv_rdata;
    assign c_kv_rid[0]=kv_rid; assign c_kv_rid[1]=peer_kv_rid;
    assign c_kv_rresp[0]=kv_rresp; assign c_kv_rresp[1]=peer_kv_rresp;
    r1_f2_write_mux writes(.clk,.rst,.awaddr(c_awaddr),.awlen(c_awlen),.awsize(c_awsize),
        .awid(c_awid),.awburst(c_awburst),.awvalid(c_awvalid),.awready(c_awready),
        .wdata(c_wdata),.wstrb(c_wstrb),.wvalid(c_wvalid),.wlast(c_wlast),.wready(c_wready),
        .bid(c_bid),.bresp(c_bresp),.bvalid(c_bvalid),.bready(c_bready),
        .m_awaddr(awaddr),.m_awlen(awlen),.m_awsize(awsize),.m_awid(awid),.m_awburst(awburst),
        .m_awvalid(awvalid),.m_awready(awready),.m_wdata(wdata),.m_wstrb(wstrb),
        .m_wvalid(wvalid),.m_wlast(wlast),.m_wready(wready),
        .m_bid(bid),.m_bresp(bresp),.m_bvalid(bvalid),.m_bready(bready));
    r1_dual #(.BANKS(PORTS/2)) core(.clk,.rst,.start(launch),.prompt(18'd1),.decisions(18'd2),
        .prompt_base,.base(kv_base),.done,.fault,.lockstep_fault(),.bank_start(),
        .emit_valid(emits),.emit_ready(2'b11),.emit_token(tokens),
        .rom_valid(c_rom_valid),.rom_addr(c_rom_addr),.rom_ready({peer_rom_ready,rom_ready}),
        .rom_error({peer_rom_error,rom_error}),.rom_data(c_rom_data),
        .araddr,.arlen,.arid,.arsize,.arburst,.arvalid,.arready,.rdata,.rid,.rresp,.rlast,.rvalid,.rready,
        .awaddr(c_awaddr),.kv_araddr(c_kv_araddr),.awlen(c_awlen),.kv_arlen(c_kv_arlen),
        .awsize(c_awsize),.kv_arsize(c_kv_arsize),.awid(c_awid),.kv_arid(c_kv_arid),
        .awburst(c_awburst),.kv_arburst(c_kv_arburst),.awvalid(c_awvalid),.kv_arvalid(c_kv_arvalid),
        .wvalid(c_wvalid),.wlast(c_wlast),.bready(c_bready),.kv_rready(c_kv_rready),
        .wdata(c_wdata),.wstrb(c_wstrb),.awready(c_awready),
        .kv_arready({peer_kv_arready,kv_arready}),.wready(c_wready),.bvalid(c_bvalid),
        .kv_rvalid({peer_kv_rvalid,kv_rvalid}),.kv_rlast({peer_kv_rlast,kv_rlast}),
        .bid(c_bid),.kv_rid(c_kv_rid),.bresp(c_bresp),.kv_rresp(c_kv_rresp),.kv_rdata(c_kv_rdata)
`ifdef VERILATOR
        ,.op(),.layer(),.step(),.batch_count(),.ready(),.valid(),.data(),
        .debug_state(),.debug_we(),.debug_addr(),.debug_word()
`endif
    );
`else
    r1_system #(.BANKS(PORTS/2)) core(.start(launch),.prompt(18'd1),.decisions(18'd2),
        .base(34'd0),.emit_ready(1'b1),
`ifdef VERILATOR
        .op(),.layer(),.step(),.batch_count(),.ready(),.valid(),.data(),
        .debug_state(),.debug_we(),.debug_addr(),.debug_word(),
`endif
        .*);
`endif
endmodule

`ifdef R1_BATCH2
// Grant the single KV write channel to one context from its AW handshake
// through its B response. kv.sv issues AW for every page it writes. W passes
// only between the page's AW and WLAST, so early W of the next page waits.
module r1_f2_write_mux #(parameter integer N=2)(
    input wire clk,rst,
    input wire [33:0] awaddr [0:N-1], input wire [7:0] awlen [0:N-1],
    input wire [2:0] awsize [0:N-1], awid [0:N-1], input wire [1:0] awburst [0:N-1],
    input wire [N-1:0] awvalid,wvalid,wlast,bready, output wire [N-1:0] awready,wready,bvalid,
    input wire [255:0] wdata [0:N-1], input wire [31:0] wstrb [0:N-1],
    output wire [2:0] bid [0:N-1], output wire [1:0] bresp [0:N-1],
    output wire [33:0] m_awaddr, output wire [7:0] m_awlen, output wire [2:0] m_awsize,m_awid,
    output wire [1:0] m_awburst, output wire m_awvalid,m_wvalid,m_wlast,m_bready,
    output wire [255:0] m_wdata, output wire [31:0] m_wstrb,
    input wire m_awready,m_wready,m_bvalid, input wire [2:0] m_bid, input wire [1:0] m_bresp
);
    localparam integer OW = $clog2(N);
    logic owned, addressed, written;
    logic [OW-1:0] owner, rr_ptr;
    wire [N-1:0] mine = owned ? ({{(N-1){1'b0}}, 1'b1} << owner) : '0;
    assign m_awaddr=awaddr[owner]; assign m_awlen=awlen[owner]; assign m_awsize=awsize[owner];
    assign m_awid=awid[owner]; assign m_awburst=awburst[owner];
    assign m_awvalid=owned && !addressed && awvalid[owner];
    assign awready=mine & {N{m_awready && !addressed}};
    assign m_wdata=wdata[owner]; assign m_wstrb=wstrb[owner];
    wire open=owned && addressed && !written;
    assign m_wvalid=open && wvalid[owner]; assign m_wlast=wlast[owner];
    assign wready=mine & {N{m_wready && open}};
    assign bvalid=mine & {N{m_bvalid}};
    assign m_bready=owned && bready[owner];
    for(genvar c=0;c<N;c++) begin: response
        assign bid[c]=m_bid; assign bresp[c]=m_bresp;
    end
    logic [OW-1:0] pick;
    logic found;
    integer k;
    always_comb begin
        pick = rr_ptr;
        found = 1'b0;
        for (k = 0; k < N; k = k + 1) begin
            if (!found && awvalid[(int'(rr_ptr) + k) % N]) begin
                pick = OW'((int'(rr_ptr) + k) % N);
                found = 1'b1;
            end
        end
    end
    always_ff @(posedge clk) begin
        if(rst) begin owned<=0; owner<=0; rr_ptr<=0; addressed<=0; written<=0; end
        else if(!owned) begin
            if(found) begin owned<=1; owner<=pick; rr_ptr<=pick+1'b1; addressed<=0; written<=0; end
        end else begin
            if(m_awvalid && m_awready) addressed<=1;
            if(m_wvalid && m_wready && m_wlast) written<=1;
            if(m_bvalid && m_bready) owned<=0;
        end
    end
endmodule
`endif
