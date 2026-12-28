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
`ifdef R1_BATCH4
    wire [17:0] peer_first [0:2], peer_second [0:2];
    wire [33:0] peer_kv_araddr [0:2];
    wire [7:0] peer_kv_arlen [0:2];
    wire [2:0] peer_kv_arid [0:2];
    wire [2:0] peer_kv_arvalid, peer_kv_rready, peer_const_valid, peer_const_rready;
    wire [35:0] peer_const_addr [0:2];
`elsif R1_BATCH2
    wire [17:0] peer_first,peer_second;
    wire [33:0] peer_kv_araddr;
    wire [7:0] peer_kv_arlen;
    wire [2:0] peer_kv_arid;
    wire peer_kv_arvalid,peer_kv_rready,peer_const_valid,peer_const_rready;
    wire [35:0] peer_const_addr;
`endif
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
`ifdef R1_BATCH4
                32: cfg_rdata<=PORTS==32 ? 32'h4c384434 : 32'h48424d32;
                40: cfg_rdata<={14'd0,peer_first[0]};
                44: cfg_rdata<={14'd0,peer_second[0]};
                48: cfg_rdata<={14'd0,peer_first[1]};
                52: cfg_rdata<={14'd0,peer_second[1]};
                56: cfg_rdata<={14'd0,peer_first[2]};
                60: cfg_rdata<={14'd0,peer_second[2]};
`elsif R1_BATCH2
                32: cfg_rdata<=PORTS==32 ? 32'h4c384433 : 32'h48424d32;
                40: cfg_rdata<={14'd0,peer_first};
                44: cfg_rdata<={14'd0,peer_second};
`elsif R1_LOG8_V2
                32: cfg_rdata<=PORTS==32 ? 32'h4c384432 : 32'h48424d32;
`elsif R1_LOG8
                32: cfg_rdata<=PORTS==32 ? 32'h4c384431 : 32'h48424d32;
`else
                32: cfg_rdata<=PORTS==32 ? 32'h44333231 : 32'h48424d32;
`endif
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
`ifdef R1_BATCH4
    localparam integer RD_LANES = 8;
`else
    localparam integer RD_LANES = 6;
`endif
    wire [36:0] addr[0:RD_LANES-1];
    wire [7:0] len[0:RD_LANES-1];
    wire [2:0] id[0:RD_LANES-1],tag;
    wire [RD_LANES-1:0] grant,valid;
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
`ifdef R1_BATCH4
    // 8 read lanes: even lanes (0,2,4,6) = ctx 0..3 KV; odd lanes (1,3,5,7) = ctx 0..3 ROM.
    assign addr[0]={3'b0,kv_araddr};        assign len[0]=kv_arlen;        assign id[0]=kv_arid;
    assign addr[1]={1'b0,const_addr};       assign len[1]=0;               assign id[1]=0;
    assign addr[2]={3'b0,peer_kv_araddr[0]};assign len[2]=peer_kv_arlen[0];assign id[2]=peer_kv_arid[0];
    assign addr[3]={1'b0,peer_const_addr[0]};assign len[3]=0;              assign id[3]=0;
    assign addr[4]={3'b0,peer_kv_araddr[1]};assign len[4]=peer_kv_arlen[1];assign id[4]=peer_kv_arid[1];
    assign addr[5]={1'b0,peer_const_addr[1]};assign len[5]=0;              assign id[5]=0;
    assign addr[6]={3'b0,peer_kv_araddr[2]};assign len[6]=peer_kv_arlen[2];assign id[6]=peer_kv_arid[2];
    assign addr[7]={1'b0,peer_const_addr[2]};assign len[7]=0;              assign id[7]=0;
    r1_f2_read #(.LANES(8)) reads(
        .req({peer_const_valid[2],peer_kv_arvalid[2],peer_const_valid[1],peer_kv_arvalid[1],
              peer_const_valid[0],peer_kv_arvalid[0],const_valid,kv_arvalid}),
        .ready({peer_const_rready[2],peer_kv_rready[2],peer_const_rready[1],peer_kv_rready[1],
                peer_const_rready[0],peer_kv_rready[0],const_rready,kv_rready}),
        .protocol_fault(ddr_fault),.*);
`elsif R1_BATCH2
    // Lanes 2 and 3 are unused by HBM32. Context 1 takes them for KV and ROM.
    for(genvar j=0;j<2;j++) begin
        assign addr[j]=0;
        assign len[j]=0;
        assign id[j]=0;
    end
    assign addr[2]={3'b0,peer_kv_araddr};
    assign len[2]=peer_kv_arlen;
    assign id[2]=peer_kv_arid;
    assign addr[3]={1'b0,peer_const_addr};
    assign len[3]=0;
    assign id[3]=0;
    r1_f2_read reads(.req({const_valid,kv_arvalid,peer_const_valid,peer_kv_arvalid,2'b0}),
        .ready({const_rready,kv_rready,peer_const_rready,peer_kv_rready,2'b0}),.protocol_fault(ddr_fault),.*);
`else
    for(genvar j=0;j<4;j++) begin
        assign addr[j]=0;
        assign len[j]=0;
        assign id[j]=0;
    end
    r1_f2_read reads(.req({const_valid,kv_arvalid,4'b0}),
        .ready({const_rready,kv_rready,4'b0}),.protocol_fault(ddr_fault),.*);
`endif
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
`ifndef R1_BATCH4
    assign addr[4]={3'b0,kv_araddr};
    assign len[4]=kv_arlen;
    assign id[4]=kv_arid;
    assign addr[5]={1'b0,const_addr};
    assign len[5]=0;
    assign id[5]=0;
`endif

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
`ifdef R1_BATCH4
    // All 4 contexts decide twice (8 decisions on 1x 96,672,352 HBM2 weight beats).
    assign passed=done && !fault && first_token==692 && second_token==151649 &&
                  peer_first[0]==92 && peer_second[0]==609 &&
                  peer_first[1]==16 && peer_second[1]==8 &&
                  peer_first[2]==13 && peer_second[2]==16 && weight_beats==96672352;
`elsif R1_BATCH2
    // Both contexts decide twice. One weight stream serves all four decisions.
    assign passed=done && !fault && first_token==692 && second_token==151649 &&
                  peer_first==92 && peer_second==609 && weight_beats==96672352;
`elsif R1_LOG8
    // The archived smoke core's pass bit is specific to the 14-bit image.
    assign passed=done && !fault && first_token==692 && second_token==151649 &&
                  weight_beats==96672352;
`endif
    r1_f2_smoke core(
`ifdef R1_LOG8
        .passed(),
`endif
        .awready(m_awready),.bvalid(m_bvalid),.bresp(m_bresp),.bid(3'd0),
`ifdef R1_BATCH4
        .kv_arready(grant[0]),.kv_rvalid(valid[0]),.kv_rid(tag),.kv_rresp(response),
        .kv_rdata(data[255:0]),.kv_rlast(last),.const_ready(grant[1]),
        .const_rvalid(valid[1]),.const_resp(response),.const_data(data),.const_last(last),
        .peer_first,.peer_second,.peer_kv_araddr,.peer_kv_arlen,.peer_kv_arid,
        .peer_kv_arvalid,.peer_kv_rready,
        .peer_kv_arready({grant[6],grant[4],grant[2]}),
        .peer_kv_rvalid({valid[6],valid[4],valid[2]}),
        .peer_kv_rlast({last,last,last}),
        .peer_kv_rid('{tag,tag,tag}),
        .peer_kv_rresp('{response,response,response}),
        .peer_kv_rdata('{data[255:0],data[255:0],data[255:0]}),
        .peer_const_addr,.peer_const_valid,
        .peer_const_ready({grant[7],grant[5],grant[3]}),
        .peer_const_data('{data,data,data}),
        .peer_const_resp('{response,response,response}),
        .peer_const_rvalid({valid[7],valid[5],valid[3]}),
        .peer_const_last({last,last,last}),
        .peer_const_rready,
`else
        .kv_arready(grant[4]),.kv_rvalid(valid[4]),.kv_rid(tag),.kv_rresp(response),
        .kv_rdata(data[255:0]),.kv_rlast(last),.const_ready(grant[5]),
        .const_rvalid(valid[5]),.const_resp(response),.const_data(data),.const_last(last),
`ifdef R1_BATCH2
        .peer_first,.peer_second,.peer_kv_araddr,.peer_kv_arlen,.peer_kv_arid,
        .peer_kv_arvalid,.peer_kv_rready,.peer_kv_arready(grant[2]),.peer_kv_rvalid(valid[2]),
        .peer_kv_rlast(last),.peer_kv_rid(tag),.peer_kv_rresp(response),.peer_kv_rdata(data[255:0]),
        .peer_const_addr,.peer_const_valid,.peer_const_ready(grant[3]),.peer_const_data(data),
        .peer_const_resp(response),.peer_const_rvalid(valid[3]),.peer_const_last(last),
        .peer_const_rready,
`endif
`endif
        .*);
endmodule
