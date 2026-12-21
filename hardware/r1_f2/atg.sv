// Replacement for the secondary master in AWS CL_MEM_PERF. All AXI IDs on
// the shell side are zero. DDR starts at 0, HBM starts at byte 2^36.
module r1_f2_atg #(
`ifdef R1_DIRECT32
    parameter integer PORTS=32
`else
    parameter integer PORTS=4
`endif
)(
`ifdef R1_HBM32
    output wire [33:0] ha [0:31],
    output wire [3:0] hl [0:31],
    output wire [31:0] hv,hr,
    input wire [31:0] hack,hvdata,hend,
    input wire [255:0] hd [0:31],
    input wire [1:0] he [0:31],
    output wire h_owner,
`endif
`ifdef VERILATOR
    output wire [PORTS-1:0] weight_accept,
`endif
    input wire clk,rst,ddr_ready,hbm_ready,
    input wire [31:0] cfg_addr,cfg_wdata, input wire cfg_wr,cfg_rd,
    output logic cfg_ack, output logic [31:0] cfg_rdata,
    output wire [36:0] m_araddr,m_awaddr,
    output wire [7:0] m_arlen,m_awlen,
    output wire m_arvalid,m_awvalid,m_wvalid,m_wlast,m_bready,m_rready,
    input wire m_arready,m_awready,m_wready,m_bvalid,m_rvalid,m_rlast,
    input wire [1:0] m_bresp,m_rresp,
    input wire [511:0] m_rdata,output wire [511:0] m_wdata,
    output wire [63:0] m_wstrb
);
    logic launched, denied;
    logic [1:0] ready_meta, ready_sync;
    wire start=cfg_wr && cfg_addr[7:0]==0 && cfg_wdata==1 &&
               &ready_sync && !launched && !rst;
    wire done,fault,passed,protocol_fault;
    wire [63:0] cycles,weight_beats;
    wire [17:0] first_token,second_token;
`ifdef R1_HBM32
    wire [31:0] beats [0:31];
    wire [31:0] used;
    for(genvar p=0;p<32;p++) assign used[p]=|beats[p];
    assign h_owner=launched;
`endif
    always_ff @(posedge clk) begin
        if(rst) begin
            cfg_ack<=0; cfg_rdata<=0; launched<=0; denied<=0;
            ready_meta<=0; ready_sync<=0;
        end else begin
            ready_meta<={ddr_ready,hbm_ready}; ready_sync<=ready_meta;
            cfg_ack<=cfg_wr || cfg_rd;
            if(start) launched<=1;
            if(cfg_wr) denied<=!start;
            case(cfg_addr[7:0])
                0: cfg_rdata<={24'd0,denied,protocol_fault,passed && !protocol_fault,
                               fault,done,launched,ready_sync};
                4: cfg_rdata<={14'd0,first_token};
                8: cfg_rdata<={14'd0,second_token};
                12: cfg_rdata<=cycles[31:0];
                16: cfg_rdata<=cycles[63:32];
                20: cfg_rdata<=weight_beats[31:0];
                24: cfg_rdata<=weight_beats[63:32];
                28: cfg_rdata<=32'h52313634; // R164
`ifdef R1_HBM32
                32: cfg_rdata<=PORTS==32 ? 32'h44333231 : 32'h48424d32;
                36: cfg_rdata<=used;
                default: cfg_rdata<=cfg_addr[7:0]>=64 && cfg_addr[7:0]<192
                    ? beats[cfg_addr[6:2]-5'd16] : 0;
`else
                default: cfg_rdata<=0;
`endif
            endcase
        end
    end

    wire [33:0] hbm_addr [0:PORTS-1];
    wire [7:0] arlen [0:PORTS-1];
    wire [2:0] arid [0:PORTS-1],arsize [0:PORTS-1],rid [0:PORTS-1];
    wire [1:0] arburst [0:PORTS-1],rresp [0:PORTS-1];
    wire [PORTS-1:0] arvalid,arready,rvalid,rlast,rready;
`ifdef VERILATOR
    assign weight_accept=rvalid & rready;
`endif
    wire [255:0] rdata [0:PORTS-1];
    wire [33:0] awaddr,kv_araddr;
    wire [7:0] awlen,kv_arlen;
    wire [2:0] awsize,kv_arsize,awid,kv_arid;
    wire [1:0] awburst,kv_arburst;
    wire awvalid,kv_arvalid,wvalid,wlast,bready,kv_rready;
    wire [255:0] wdata;
    wire [31:0] wstrb;
    wire [35:0] const_addr;
    wire const_valid,const_rready;
    wire [36:0] addr[0:5];
    wire [7:0] len[0:5];
    wire [2:0] id[0:5],tag;
    wire [5:0] grant,valid;
    wire [511:0] data;
    wire [1:0] response;
    wire last;
`ifdef R1_HBM32
    wire h_fault,ddr_fault;
    assign protocol_fault=h_fault || ddr_fault;
`ifdef R1_DIRECT32
    r1_direct32 stripes(.*);
`else
    r1_hbm32 stripes(.*);
`endif
    for(genvar j=0;j<4;j++) begin
        assign addr[j]=0;
        assign len[j]=0;
        assign id[j]=0;
    end
    r1_f2_read reads(.req({const_valid,kv_arvalid,4'b0}),
        .ready({const_rready,kv_rready,4'b0}),.protocol_fault(ddr_fault),.*);
`else
`ifdef R1_BUFFERED
    wire pair_line;
    wire [3:0] line_ready;
`else
    wire [3:0] line_ready=rready;
    assign rvalid=valid[3:0];
`endif
    for(genvar j=0;j<4;j++) begin
        assign addr[j]={3'b100,hbm_addr[j]};
        assign len[j]=arlen[j];
        assign id[j]=arid[j];
`ifdef R1_BUFFERED
        r1_line_queue queue(.clk,.rst,.push(valid[j]),.accept(line_ready[j]),
            .data,.tag,.response,.last,.pair_line,.pop(rready[j]),
            .present(rvalid[j]),.word(rdata[j]),.rid(rid[j]),
            .rresp(rresp[j]),.rlast(rlast[j]));
`else
        assign rid[j]=tag;
        assign rdata[j]=data[255:0];
        assign rresp[j]=response;
        assign rlast[j]=last;
`endif
    end
    assign arready=grant[3:0];
    r1_f2_read reads(.req({const_valid,kv_arvalid,arvalid}),
        .ready({const_rready,kv_rready,line_ready}),.*);
`endif
    assign addr[4]={3'b0,kv_araddr};
    assign len[4]=kv_arlen;
    assign id[4]=kv_arid;
    assign addr[5]={1'b0,const_addr};
    assign len[5]=0;
    assign id[5]=0;

    // KV writes are always aligned 4 KiB pages. W and AW remain independent.
    logic half_full;
    logic [255:0] lower;
    logic [31:0] mask;
    wire wready=!half_full || m_wready;
    assign m_awaddr={3'b0,awaddr};
    assign m_awlen=awlen>>1;
    assign m_awvalid=awvalid;
    assign m_wvalid=half_full && wvalid;
    assign m_wlast=wlast;
    assign m_wdata={wdata,lower};
    assign m_wstrb={wstrb,mask};
    assign m_bready=bready;
    always_ff @(posedge clk) begin
        if(rst) half_full<=0;
        else if(wvalid && wready) begin
            half_full<=!half_full;
            if(!half_full) begin lower<=wdata; mask<=wstrb; end
        end
    end
    r1_f2_smoke core(.awready(m_awready),.bvalid(m_bvalid),.bresp(m_bresp),.bid(3'd0),
        .kv_arready(grant[4]),.kv_rvalid(valid[4]),.kv_rid(tag),.kv_rresp(response),
        .kv_rdata(data[255:0]),.kv_rlast(last),.const_ready(grant[5]),
        .const_rvalid(valid[5]),.const_resp(response),.const_data(data),.const_last(last),.*);
endmodule
