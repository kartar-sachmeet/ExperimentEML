// Pin-compatible replacement for CL_MEM_PERF's secondary AXI master.
// AWS names the driving modport of axi_bus_t "slave".
module r1_f2_hdk(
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
    wire [36:0] ar,aw;
    assign cl_axi_mstr_bus.araddr={27'b0,ar};
    assign cl_axi_mstr_bus.awaddr={27'b0,aw};
    assign cl_axi_mstr_bus.arid=0;
    assign cl_axi_mstr_bus.awid=0;
    assign cl_axi_mstr_bus.wid=0;
    assign cl_axi_mstr_bus.arsize=6;
    assign cl_axi_mstr_bus.awsize=6;
    assign cl_axi_mstr_bus.arburst=1;
    assign cl_axi_mstr_bus.awburst=1;
    r1_f2_atg atg(
`ifdef R1_HBM32
        .ha,.hl,.hv,.hr,.hack,.hvdata,.hend,.hd,.he,.h_owner,
`endif

        .clk(aclk),.rst(!aresetn),.ddr_ready,.hbm_ready,
        .cfg_wr(axi_mstr_cfg_bus.wr),.cfg_rd(axi_mstr_cfg_bus.rd),
        .cfg_addr(axi_mstr_cfg_bus.addr),.cfg_wdata(axi_mstr_cfg_bus.wdata),
        .cfg_ack(axi_mstr_cfg_bus.ack),.cfg_rdata(axi_mstr_cfg_bus.rdata),
        .m_araddr(ar),.m_arlen(cl_axi_mstr_bus.arlen),
        .m_arvalid(cl_axi_mstr_bus.arvalid),.m_arready(cl_axi_mstr_bus.arready),
        .m_rdata(cl_axi_mstr_bus.rdata),.m_rlast(cl_axi_mstr_bus.rlast),
        .m_rvalid(cl_axi_mstr_bus.rvalid),.m_rready(cl_axi_mstr_bus.rready),
        .m_rresp((|cl_axi_mstr_bus.rid) ? 2'b10 : cl_axi_mstr_bus.rresp),
        .m_awaddr(aw),.m_awlen(cl_axi_mstr_bus.awlen),
        .m_awvalid(cl_axi_mstr_bus.awvalid),.m_awready(cl_axi_mstr_bus.awready),
        .m_wlast(cl_axi_mstr_bus.wlast),.m_wstrb(cl_axi_mstr_bus.wstrb),
        .m_wvalid(cl_axi_mstr_bus.wvalid),.m_wready(cl_axi_mstr_bus.wready),
        .m_wdata(cl_axi_mstr_bus.wdata),.m_bready(cl_axi_mstr_bus.bready),
        .m_bresp((|cl_axi_mstr_bus.bid) ? 2'b10 : cl_axi_mstr_bus.bresp),
        .m_bvalid(cl_axi_mstr_bus.bvalid)
    );
endmodule
