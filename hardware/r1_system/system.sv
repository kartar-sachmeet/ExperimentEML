`ifndef R1_BANKS
`define R1_BANKS 1
`endif
// Top-level composition. Two striped read ports per bank and a separate KV AXI port.
`ifdef R1_PAGED
module r1_system #(parameter integer CAP=131072, BANKS=`R1_BANKS)(
`else
module r1_system #(parameter integer CAP=8, BANKS=`R1_BANKS)(
`endif
    input wire clk,rst,start,
    input wire [17:0] prompt,decisions,
    output wire done,fault,emit_valid, input wire emit_ready,
    output wire [17:0] emit_token,
    output wire rom_valid,output wire [31:0] rom_addr,
    input wire rom_ready,rom_error,input wire [63:0] rom_data,
    output wire [33:0] araddr [0:2*BANKS-1], output wire [7:0] arlen [0:2*BANKS-1],
    output wire [2:0] arid [0:2*BANKS-1], output wire [2:0] arsize [0:2*BANKS-1],
    output wire [1:0] arburst [0:2*BANKS-1],
    output wire [2*BANKS-1:0] arvalid,input wire [2*BANKS-1:0] arready,
    input wire [255:0] rdata [0:2*BANKS-1],input wire [2:0] rid [0:2*BANKS-1],
    input wire [1:0] rresp [0:2*BANKS-1],input wire [2*BANKS-1:0] rlast,rvalid,
    output wire [2*BANKS-1:0] rready,
    input wire [33:0] base,
    output wire [33:0] awaddr,kv_araddr,
    output wire [7:0] awlen,kv_arlen,
    output wire [2:0] awsize,kv_arsize,awid,kv_arid,
    output wire [1:0] awburst,kv_arburst,
    output wire awvalid,kv_arvalid,wvalid,wlast,bready,kv_rready,
    output wire [255:0] wdata,output wire [31:0] wstrb,
    input wire awready,kv_arready,wready,bvalid,kv_rvalid,kv_rlast,
    input wire [2:0] bid,kv_rid,input wire [1:0] bresp,kv_rresp,
    input wire [255:0] kv_rdata
`ifdef VERILATOR
    ,output wire [4:0] op,layer, output wire [17:0] step,batch_count,
    output wire ready,valid,output wire [63:0] data,
    output wire [7:0] debug_state,output wire debug_we,
    output wire [31:0] debug_addr,output wire [63:0] debug_word
`endif
);
`ifndef VERILATOR
    wire [4:0] op,layer;
    wire [17:0] step,batch_count;
    wire ready,valid;
    wire [63:0] data;
`else
    assign debug_state=engine.state;
    assign debug_we=engine.we;
    assign debug_addr=32'(engine.wr);
    assign debug_word=engine.wd;
`endif
    wire [17:0] pos,length,word_index,token;
    wire [3:0] head;
    wire cache_valid,exec_error;
    wire [63:0] cache_data;
    wire [33:0] row_addr;
    wire [7:0] row_len;
    wire row_valid,row_ready;
`ifdef R1_PAGED
    wire [17:0] hist_pos;
    wire [8:0] hist_ch;
    wire [63:0] hist_value;
`ifdef R1_SHARED
    wire [255:0] hist_line;
`endif
    wire hist_request,hist_ready,hist_fault;
    wire hist_arvalid,hist_rready;
    wire [33:0] hist_araddr;
    wire use_history=op==10;
    r1_history history(.clk,.rst,.start(start && op==0),.base,.layer,
        .request(hist_request),.current(pos),.position(hist_pos),.channel(hist_ch),
`ifdef R1_SHARED
        .hist_line,
`endif
        .value(hist_value),.ready(hist_ready),.fault(hist_fault),
        .araddr(hist_araddr),.arvalid(hist_arvalid),.rready(hist_rready),
        .arready(kv_arready),.rvalid(kv_rvalid && use_history),.rlast(kv_rlast),
        .rdata(kv_rdata),.rid(kv_rid),.rresp(kv_rresp));
    assign kv_araddr=use_history ? hist_araddr : row_addr;
    assign kv_arlen=use_history ? 0 : row_len;
    assign kv_arvalid=use_history ? hist_arvalid : row_valid;
    assign kv_rready=use_history ? hist_rready : row_ready;
`else
    assign kv_araddr=row_addr;
    assign kv_arlen=row_len;
    assign kv_arvalid=row_valid;
    assign kv_rready=row_ready;
`endif
    r1_external_control #(.CAP(CAP)) controller(
        .araddr(row_addr),.arlen(row_len),.arid(kv_arid),.arsize(kv_arsize),
        .arburst(kv_arburst),.arvalid(row_valid),.arready(kv_arready),
        .rid(kv_rid),.rdata(kv_rdata),.rlast(kv_rlast),.rvalid(kv_rvalid),
        .rready(row_ready),.rresp(kv_rresp),.*);
`ifdef R1_PAGED
    r1_exec #(.CAP(CAP),.BANKS(BANKS)) engine(.*);
`else
    r1_exec #(.CAP(CAP),.BANKS(BANKS)) engine(.step(step[15:0]),.pos(pos[15:0]),
        .length(length[15:0]),.batch_count(batch_count[15:0]),.*);
`endif
endmodule
