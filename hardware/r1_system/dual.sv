// B=2 weight sharing. Two complete R1 contexts (controller, executor with
// its own scratch and vector unit, history reader and KV port) share one
// 16-bank Direct32 projection engine. A projection starts only when both
// contexts wait in START_BANK, so each HBM weight beat feeds both contexts.
// Context c reads its one-token prompt from ROM word prompt_base[c] and owns
// the KV aperture at base[c]. All shared bank arguments must match at start.
// Executors keep the staged scratch geometry (CAP=131072). Each controller
// reserves KV_CAP positions, so bases 0 and 2^33 give disjoint apertures.
module r1_dual #(parameter integer CAP=131072, KV_CAP=65536, BANKS=16)(
    input wire clk,rst,start,
    input wire [17:0] prompt,decisions,
    input wire [31:0] prompt_base [0:1],
    input wire [33:0] base [0:1],
    output wire done,fault,lockstep_fault,
    output wire [1:0] emit_valid, input wire [1:0] emit_ready,
    output wire [17:0] emit_token [0:1],
    output wire [1:0] rom_valid, output wire [31:0] rom_addr [0:1],
    input wire [1:0] rom_ready,rom_error, input wire [63:0] rom_data [0:1],
    output wire [33:0] araddr [0:2*BANKS-1], output wire [7:0] arlen [0:2*BANKS-1],
    output wire [2:0] arid [0:2*BANKS-1], output wire [2:0] arsize [0:2*BANKS-1],
    output wire [1:0] arburst [0:2*BANKS-1],
    output wire [2*BANKS-1:0] arvalid,input wire [2*BANKS-1:0] arready,
    input wire [255:0] rdata [0:2*BANKS-1],input wire [2:0] rid [0:2*BANKS-1],
    input wire [1:0] rresp [0:2*BANKS-1],input wire [2*BANKS-1:0] rlast,rvalid,
    output wire [2*BANKS-1:0] rready,
    output wire [33:0] awaddr [0:1], kv_araddr [0:1],
    output wire [7:0] awlen [0:1], kv_arlen [0:1],
    output wire [2:0] awsize [0:1], kv_arsize [0:1], awid [0:1], kv_arid [0:1],
    output wire [1:0] awburst [0:1], kv_arburst [0:1],
    output wire [1:0] awvalid,kv_arvalid,wvalid,wlast,bready,kv_rready,
    output wire [255:0] wdata [0:1], output wire [31:0] wstrb [0:1],
    input wire [1:0] awready,kv_arready,wready,bvalid,kv_rvalid,kv_rlast,
    input wire [2:0] bid [0:1], kv_rid [0:1], input wire [1:0] bresp [0:1], kv_rresp [0:1],
    input wire [255:0] kv_rdata [0:1],
    output wire bank_start
`ifdef VERILATOR
    ,output wire [4:0] op [0:1], layer [0:1], output wire [17:0] step [0:1], batch_count [0:1],
    output wire [1:0] ready, valid, output wire [63:0] data [0:1],
    output wire [7:0] debug_state [0:1], output wire [1:0] debug_we,
    output wire [31:0] debug_addr [0:1], output wire [63:0] debug_word [0:1]
`endif
);
`ifndef R1_PAGED
    initial $fatal(1,"B=2 requires paged attention");
`endif
    wire [1:0] waiting,wide,reuse,act_valid,act_ready,finished;
    wire [31:0] tag [0:1];
    wire [33:0] offset [0:1], act [0:1];
    wire [4:0] groups [0:1];
    wire [1:0] control_fault;
    wire busy,bank_done,bank_fault,out_valid;
    wire [63:0] out_data;
    wire [63:0] extra_data [0:0];
    wire [8:0] out_row;
    // Both contexts must issue the same projection at the same wave.
    wire mismatch=wide[0]!=wide[1] || reuse[0]!=reuse[1] || tag[0]!=tag[1] ||
                  offset[0]!=offset[1] || groups[0]!=groups[1];
    reg diverged;
    assign lockstep_fault=diverged;
    assign bank_start=&waiting && !diverged;
    always @(posedge clk)
        if(rst) diverged<=0;
        else if(&waiting && mismatch) diverged<=1;
    assign done=&finished;
    assign fault=|control_fault || diverged;
    wire [33:0] bank_base [0:1];
    assign bank_base[0]=offset[0];
    assign bank_base[1]=offset[0];
    wire [33:0] extra_act [0:0];
    assign extra_act[0]=act[1];
    r1_parallel #(.BANKS(BANKS),.BATCH(2)) projections(
        .groups(groups[0]),.extra_valid(act_valid[1]),.extra_ready(act_ready[1]),
        .extra_act,.extra_data,
        .clk,.rst,.start(bank_start),.wide(wide[0]),.reuse(reuse[0]),
        .act_tag(tag[0]),.base(bank_base),.act_valid(act_valid[0]),.act(act[0]),
        .act_ready(act_ready[0]),.busy,.done(bank_done),.fault(bank_fault),
        .araddr,.arlen,.arid,.arsize,.arburst,.arvalid,.arready,
        .rdata,.rid,.rresp,.rlast,.rvalid,.rready,
        .out_valid,.out_ready(1'b1),.out_data,.out_row);

    for(genvar c=0;c<2;c++) begin: ctx
        wire [4:0] op_c,layer_c;
        wire [17:0] step_c,batch_c,pos,length,word_index,token;
        wire [3:0] head;
        wire ready_c,valid_c,cache_valid,exec_error;
        wire [63:0] data_c,cache_data;
        wire [33:0] row_addr;
        wire [7:0] row_len;
        wire row_valid,row_ready;
        wire [17:0] hist_pos;
        wire [8:0] hist_ch;
        wire [63:0] hist_value;
        wire [255:0] hist_line;
        wire hist_request,hist_ready,hist_fault,hist_arvalid,hist_rready;
        wire [33:0] hist_araddr;
        wire use_history=op_c==10;
`ifdef VERILATOR
        assign op[c]=op_c; assign layer[c]=layer_c; assign step[c]=step_c;
        assign batch_count[c]=batch_c; assign ready[c]=ready_c; assign valid[c]=valid_c;
        assign data[c]=data_c;
        assign debug_state[c]=engine.state;
        assign debug_we[c]=engine.we;
        assign debug_addr[c]=32'(engine.wr);
        assign debug_word[c]=engine.wd;
`endif
        r1_history history(.clk,.rst,.start(start && op_c==0),.base(base[c]),.layer(layer_c),
            .request(hist_request),.current(pos),.position(hist_pos),.channel(hist_ch),
            .hist_line,.value(hist_value),.ready(hist_ready),.fault(hist_fault),
            .araddr(hist_araddr),.arvalid(hist_arvalid),.rready(hist_rready),
            .arready(kv_arready[c]),.rvalid(kv_rvalid[c] && use_history),.rlast(kv_rlast[c]),
            .rdata(kv_rdata[c]),.rid(kv_rid[c]),.rresp(kv_rresp[c]));
        assign kv_araddr[c]=use_history ? hist_araddr : row_addr;
        assign kv_arlen[c]=use_history ? 0 : row_len;
        assign kv_arvalid[c]=use_history ? hist_arvalid : row_valid;
        assign kv_rready[c]=use_history ? hist_rready : row_ready;
        r1_external_control #(.CAP(KV_CAP)) controller(
            .base(base[c]),.awaddr(awaddr[c]),.araddr(row_addr),.awlen(awlen[c]),.arlen(row_len),
            .awsize(awsize[c]),.arsize(kv_arsize[c]),.awid(awid[c]),.arid(kv_arid[c]),
            .awburst(awburst[c]),.arburst(kv_arburst[c]),.awvalid(awvalid[c]),.arvalid(row_valid),
            .wvalid(wvalid[c]),.wlast(wlast[c]),.bready(bready[c]),.rready(row_ready),
            .wdata(wdata[c]),.wstrb(wstrb[c]),.awready(awready[c]),.arready(kv_arready[c]),
            .wready(wready[c]),.bvalid(bvalid[c]),.rvalid(kv_rvalid[c]),.rlast(kv_rlast[c]),
            .bid(bid[c]),.rid(kv_rid[c]),.bresp(bresp[c]),.rresp(kv_rresp[c]),.rdata(kv_rdata[c]),
            .clk,.rst,.start,.ready(ready_c),.exec_error,.prompt,.decisions,.data(data_c),
            .valid(valid_c),.done(finished[c]),.fault(control_fault[c]),.cache_valid,.cache_data,
            .op(op_c),.layer(layer_c),.head,.step(step_c),.pos,.length,.batch_count(batch_c),
            .word_index,.token);
        r1_exec #(.CAP(CAP),.BANKS(BANKS)) engine(
            .clk,.rst,.valid(valid_c),.cache_valid,.cache_data,.op(op_c),.layer(layer_c),.head,
            .step(step_c),.pos,.length,.batch_count(batch_c),
            .hist_request,.hist_pos,.hist_ch,.hist_ready,.hist_fault,.hist_value,.hist_line,
            .word_index,.token,.ready(ready_c),.exec_error,.data(data_c),
            .emit_valid(emit_valid[c]),.emit_ready(emit_ready[c]),.emit_token(emit_token[c]),
            .rom_valid(rom_valid[c]),.rom_addr(rom_addr[c]),.rom_ready(rom_ready[c]),
            .rom_error(rom_error[c]),.rom_data(rom_data[c]),
            .prompt_base(prompt_base[c]),.bank_go(bank_start),.bank_wait(waiting[c]),
            .bank_wide(wide[c]),.bank_reuse(reuse[c]),.bank_act_valid(act_valid[c]),
            .bank_tag(tag[c]),.bank_offset(offset[c]),.bank_groups(groups[c]),.bank_act(act[c]),
            .bank_act_ready(act_ready[c]),.bank_busy(busy),.bank_finished(bank_done),
            .bank_error(bank_fault || diverged),.bank_out_valid(out_valid),
            .bank_out_data(c==0 ? out_data : extra_data[0]),.bank_out_row(out_row));
    end
endmodule
