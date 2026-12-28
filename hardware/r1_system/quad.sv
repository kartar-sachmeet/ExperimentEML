// Shot 3 Prep: B=4 weight sharing (4 concurrent R1 contexts sharing 1x HBM2 weight sweep).
// Four complete R1 contexts (controller, executor with 78-URAM288 scratch, history reader,
// and KV port) share one 16-bank Direct32 projection engine (BATCH=4 in hbm_bank.sv & bank.sv).
// A projection starts only when all 4 contexts wait in START_BANK, so each of the 96,672,352
// HBM2 weight beats feeds 4 contexts simultaneously (8 decisions per weight sweep).
// VU47P URAM budget: ~312 scratch (4x78) + ~256 bank stores + ~20 overhead = ~588/960 (61%).
// Aperture constraint: 4 GiB per context => KV_CAP * 28 * 4 KiB <= 4 GiB => KV_CAP <= 37,449 (use 32768).
module r1_quad #(parameter integer CAP=131072, KV_CAP=32768, BANKS=16)(
    input wire clk,rst,start,
    input wire [17:0] prompt,decisions,
    input wire [31:0] prompt_base [0:3],
    input wire [33:0] base [0:3],
    output wire done,fault,lockstep_fault,
    output wire [3:0] emit_valid, input wire [3:0] emit_ready,
    output wire [17:0] emit_token [0:3],
    output wire [3:0] rom_valid, output wire [31:0] rom_addr [0:3],
    input wire [3:0] rom_ready,rom_error, input wire [63:0] rom_data [0:3],
    output wire [33:0] araddr [0:2*BANKS-1], output wire [7:0] arlen [0:2*BANKS-1],
    output wire [2:0] arid [0:2*BANKS-1], output wire [2:0] arsize [0:2*BANKS-1],
    output wire [1:0] arburst [0:2*BANKS-1],
    output wire [2*BANKS-1:0] arvalid,input wire [2*BANKS-1:0] arready,
    input wire [255:0] rdata [0:2*BANKS-1],input wire [2:0] rid [0:2*BANKS-1],
    input wire [1:0] rresp [0:2*BANKS-1],input wire [2*BANKS-1:0] rlast,rvalid,
    output wire [2*BANKS-1:0] rready,
    output wire [33:0] awaddr [0:3], kv_araddr [0:3],
    output wire [7:0] awlen [0:3], kv_arlen [0:3],
    output wire [2:0] awsize [0:3], kv_arsize [0:3], awid [0:3], kv_arid [0:3],
    output wire [1:0] awburst [0:3], kv_arburst [0:3],
    output wire [3:0] awvalid,kv_arvalid,wvalid,wlast,bready,kv_rready,
    output wire [255:0] wdata [0:3], output wire [31:0] wstrb [0:3],
    input wire [3:0] awready,kv_arready,wready,bvalid,kv_rvalid,kv_rlast,
    input wire [2:0] bid [0:3], kv_rid [0:3], input wire [1:0] bresp [0:3], kv_rresp [0:3],
    input wire [255:0] kv_rdata [0:3],
    output wire bank_start
`ifdef VERILATOR
    ,output wire [4:0] op [0:3], layer [0:3], output wire [17:0] step [0:3], batch_count [0:3],
    output wire [3:0] ready, valid, output wire [63:0] data [0:3],
    output wire [7:0] debug_state [0:3], output wire [3:0] debug_we,
    output wire [31:0] debug_addr [0:3], output wire [63:0] debug_word [0:3]
`endif
);
`ifndef R1_PAGED
    initial $fatal(1,"B=4 requires paged attention");
`endif
    initial if (KV_CAP > 37449) $fatal(1, "B=4 4 GiB context aperture requires KV_CAP <= 37449");
    wire [3:0] waiting,wide,reuse,act_valid,act_ready,finished;
    wire [31:0] tag [0:3];
    wire [33:0] offset [0:3], act [0:3];
    wire [4:0] groups [0:3];
    wire [3:0] control_fault;
    wire busy,bank_done,bank_fault,out_valid;
    wire [63:0] out_data;
    wire [63:0] extra_data [0:2];
    wire [8:0] out_row;

    // All 4 contexts must issue the exact same projection at the same wave.
    wire [2:0] ctx_mismatch;
    for (genvar m = 0; m < 3; m++) begin : g_chk
        assign ctx_mismatch[m] =
            wide[m+1]   != wide[0]   ||
            reuse[m+1]  != reuse[0]  ||
            tag[m+1]    != tag[0]    ||
            offset[m+1] != offset[0] ||
            groups[m+1] != groups[0];
    end
    wire mismatch = |ctx_mismatch;
    reg diverged;
    assign lockstep_fault = diverged;
    assign bank_start = (&waiting) && !diverged;
    always @(posedge clk)
        if (rst) diverged <= 1'b0;
        else if ((&waiting) && mismatch) diverged <= 1'b1;

    assign done = &finished;
    assign fault = (|control_fault) || diverged;

    wire [33:0] bank_base [0:1];
    assign bank_base[0] = offset[0];
    assign bank_base[1] = offset[0];
    wire [33:0] extra_act [0:2];
    assign extra_act[0] = act[1];
    assign extra_act[1] = act[2];
    assign extra_act[2] = act[3];

    r1_parallel #(.BANKS(BANKS),.BATCH(4)) projections(
        .groups(groups[0]),
        .extra_valid(act_valid[3:1]),
        .extra_ready(act_ready[3:1]),
        .extra_act,.extra_data,
        .clk,.rst,.start(bank_start),.wide(wide[0]),.reuse(reuse[0]),
        .act_tag(tag[0]),.base(bank_base),.act_valid(act_valid[0]),.act(act[0]),
        .act_ready(act_ready[0]),.busy,.done(bank_done),.fault(bank_fault),
        .araddr,.arlen,.arid,.arsize,.arburst,.arvalid,.arready,
        .rdata,.rid,.rresp,.rlast,.rvalid,.rready,
        .out_valid,.out_ready(1'b1),.out_data,.out_row);

    for (genvar c = 0; c < 4; c++) begin : ctx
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
        wire use_history = (op_c == 5'd10);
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
        assign kv_araddr[c]  = use_history ? hist_araddr  : row_addr;
        assign kv_arlen[c]   = use_history ? 8'd0         : row_len;
        assign kv_arvalid[c] = use_history ? hist_arvalid : row_valid;
        assign kv_rready[c]  = use_history ? hist_rready  : row_ready;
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
            .bank_out_data(c == 0 ? out_data : extra_data[c-1]),.bank_out_row(out_row));
    end
endmodule
