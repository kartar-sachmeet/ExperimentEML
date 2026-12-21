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
    r1_system #(.BANKS(PORTS/2)) core(.start(launch),.prompt(18'd1),.decisions(18'd2),
        .base(34'd0),.emit_ready(1'b1),
`ifdef VERILATOR
        .op(),.layer(),.step(),.batch_count(),.ready(),.valid(),.data(),
        .debug_state(),.debug_we(),.debug_addr(),.debug_word(),
`endif
        .*);
endmodule
