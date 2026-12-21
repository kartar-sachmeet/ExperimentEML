module eml_hbm2_b1_b2_trainer_top #(
    parameter AW = 34, parameter DW = 256, parameter IDW = 3, parameter NID = 8,
    parameter TB = 11, parameter ND = 6
)(
    input  wire              clk,
    input  wire              rst,
    input  wire              desc_we,
    input  wire [ND-1:0]     desc_idx,
    input  wire [AW-1:0]     desc_rd_addr,
    input  wire [TB:0]       desc_rd_beats,
    input  wire [AW-1:0]     desc_wr_addr,
    input  wire [TB:0]       desc_wr_beats,
    input  wire [1:0]        desc_mode,
    input  wire              desc_fence,
    input  wire              start,
    input  wire [ND:0]       n_tiles,
    input  wire [6:0]        cfg_max_len,
    input wire [4:0] lr_shift, wd_shift,
    output wire              done,
    output wire [IDW-1:0]    m_arid,
    output wire [AW-1:0]     m_araddr,
    output wire [7:0]        m_arlen,
    output wire [2:0]        m_arsize,
    output wire [1:0]        m_arburst,
    output wire              m_arvalid,
    input  wire              m_arready,
    input  wire [IDW-1:0]    m_rid,
    input  wire [DW-1:0]     m_rdata,
    input  wire [1:0]        m_rresp,
    input  wire              m_rlast,
    input  wire              m_rvalid,
    output wire              m_rready,
    output wire [IDW-1:0]    m_awid,
    output wire [AW-1:0]     m_awaddr,
    output wire [7:0]        m_awlen,
    output wire [2:0]        m_awsize,
    output wire [1:0]        m_awburst,
    output wire              m_awvalid,
    input  wire              m_awready,
    output wire [DW-1:0]     m_wdata,
    output wire [(DW>>3)-1:0] m_wstrb,
    output wire              m_wlast,
    output wire              m_wvalid,
    input  wire              m_wready,
    input  wire [IDW-1:0]    m_bid,
    input  wire [1:0]        m_bresp,
    input  wire              m_bvalid,
    output wire              m_bready,
    output wire [3:0] err,
    output wire [IDW:0] max_rd_out,
    output reg [31:0] compute_cycles, hbm_stall_cycles, adamw_cycles
);
    wire [ND-1:0] c_idx;
    wire [1:0]    c_mode, rb_full, wb_free;
    wire [TB:0]   c_rd_beats, c_wr_beats, c_ra, c_wa;
    wire          c_start, c_start_h, c_done, c_done_h, c_re, c_we, run, flushed;
    wire [DW-1:0] c_rd, c_wd;
    wire [ND:0]   tiles_done;

    // Retain the command's tile count until the next accepted start.
    reg [ND:0] command_tiles;
    wire launch = start && (!run || done);
    always @(posedge clk) if (launch) command_tiles <= n_tiles;
    eml_hbm2_pingpong_streamer #(.AW(AW), .DW(DW), .IDW(IDW), .NID(NID), .TB(TB), .ND(ND)) s (
        .clk(clk), .rst(rst), .desc_we(desc_we), .desc_idx(desc_idx), .desc_rd_addr(desc_rd_addr),
        .desc_rd_beats(desc_rd_beats), .desc_wr_addr(desc_wr_addr), .desc_wr_beats(desc_wr_beats),
        .desc_mode(desc_mode), .desc_fence(desc_fence), .start(launch), .n_tiles(command_tiles),
        .cfg_max_len(cfg_max_len), .run(run), .flushed(flushed),
        .c_idx(c_idx), .c_mode(c_mode), .c_rd_beats(c_rd_beats), .c_wr_beats(c_wr_beats),
        .rb_full(rb_full), .wb_free(wb_free), .c_start(c_start), .c_start_h(c_start_h),
        .c_done(c_done), .c_done_h(c_done_h), .c_re(c_re), .c_ra(c_ra), .c_rd(c_rd),
        .c_we(c_we), .c_wa(c_wa), .c_wd(c_wd),
        .m_arid(m_arid), .m_araddr(m_araddr), .m_arlen(m_arlen), .m_arsize(m_arsize),
        .m_arburst(m_arburst), .m_arvalid(m_arvalid), .m_arready(m_arready), .m_rid(m_rid),
        .m_rdata(m_rdata), .m_rresp(m_rresp), .m_rlast(m_rlast), .m_rvalid(m_rvalid),
        .m_rready(m_rready), .m_awid(m_awid), .m_awaddr(m_awaddr), .m_awlen(m_awlen),
        .m_awsize(m_awsize), .m_awburst(m_awburst), .m_awvalid(m_awvalid), .m_awready(m_awready),
        .m_wdata(m_wdata), .m_wstrb(m_wstrb), .m_wlast(m_wlast), .m_wvalid(m_wvalid),
        .m_wready(m_wready), .m_bid(m_bid), .m_bresp(m_bresp), .m_bvalid(m_bvalid),
        .m_bready(m_bready), .err(err), .max_rd_out(max_rd_out));

    // Each image describes 32 chained EML gates. Only one tile's program,
    // parameters and activation tape are resident in the compute lane.
    localparam WAIT_TILE=0, FETCH=1, LATENCY=2, UNPACK=3, FWD=4,
               SEED=5, LEFT=6, RIGHT=7, OPT_START=8, OPT_WAIT=9,
               PACK=10, RELEASE=11;
    reg [3:0] state;
    reg [ND:0] tile;
    reg [9:0] epoch;
    reg [5:0] beat, tick;
    reg [2:0] word_idx;
    reg [4:0] gate;
    reg seed_is_adjoint;
    reg [4:0] program_slot[0:31];
    reg [31:0] weight[0:31], moment[0:31], variance[0:31], gradient[0:31];
    reg [31:0] h[0:23], seed_value[0:23];
    wire adam = c_mode==2;
    wire resume_bwd = c_mode==3;
    wire backward = c_mode==1;
    wire [4:0] param_idx = program_slot[gate];
    wire [4:0] rec_beat = adam ? beat : beat-5;
    wire [4:0] rec_idx = {rec_beat[3:0],word_idx[2]};
    wire [5:0] vec_beat = beat >= 24 ? beat-24 : beat-21;
    wire [4:0] vector_slot = {vec_beat[1:0],word_idx};
    wire [31:0] word_in = c_rd[{word_idx,5'd0} +: 32];
    assign c_idx = tile[ND-1:0];
    assign tiles_done = tile;
    assign done = flushed && tile==command_tiles;
    assign c_start_h = tile[0];
    assign c_done_h = tile[0];
    assign c_start = run && tile<command_tiles && state==WAIT_TILE &&
                     rb_full[tile[0]] && wb_free[tile[0]];
    assign c_done = state==RELEASE;
    // The two-cycle URAM read issued at word 6 reaches c_rd just after
    // word 7 is consumed. Only the first beat needs FETCH and LATENCY.
    wire last_input = beat + 1'b1 == c_rd_beats;
    wire prefetch = state==UNPACK && word_idx==6 && !last_input;
    wire [5:0] read_beat = prefetch ? beat + 1'b1 : beat;
    assign c_re = state==FETCH || prefetch;
    assign c_ra = {tile[0],{(TB-6){1'b0}},read_beat};

    // Register the URAM read and matching operands before the six cell stages.
    wire sweep = state==FWD || state==LEFT || state==RIGHT;
    wire [4:0] read_ctx = tick<24 ? tick[4:0] : 0;
    reg [6:0] valid;
    reg [31:0] operand_a,operand_b;
    reg [1:0] operation;
    wire [31:0] result;
    wire [67:0] trace;
    reg [67:0] tape_q;
    (* ram_style="ultra" *) reg [67:0] tape[0:1023];
    wire [4:0] write_ctx = tick-7;
    always @(posedge clk) begin
        valid <= {valid[5:0],sweep && tick<24};
        if (rst) valid<=0;
        operand_a <= state==FWD ? weight[param_idx] : h[read_ctx];
        operand_b <= state==FWD ? h[read_ctx] : 0;
        operation <= state==FWD ? 0 : state==LEFT ? 1 : 2;
        tape_q <= tape[{gate,read_ctx}];
        if (state==FWD && valid[6]) tape[{gate,write_ctx}] <= trace;
    end
    champion_bwd_cell cell_pipe(clk,operation,operand_a,operand_b,tape_q,result,trace);
    wire grad_valid;
    wire [31:0] total_grad, accumulated_grad;
    b1_add add_shared_gradient(gradient[param_idx],total_grad,accumulated_grad);
    b1_reduce24 reduce(clk,rst,state==LEFT && valid[6],result,grad_valid,total_grad);
    wire [31:0] residual;
    b1_add subtract_target(h[read_ctx],seed_value[read_ctx]^32'h80000000,residual);
    wire [7:0] seed_exp=residual[30:23]-8'd4;
    wire [31:0] loss_seed=residual[30:23]<=4 ? 0 : {residual[31],seed_exp,residual[22:0]};

    wire opt_done;
    wire [31:0] wn,mn,vn;
    champion_adamw_unit optimizer(clk,rst,state==OPT_START,weight[gate],moment[gate],
        variance[gate],gradient[gate],epoch,lr_shift,wd_shift,opt_done,wn,mn,vn);

    // Assemble eight consecutive little-endian words per output beat.
    reg [223:0] partial;
    wire emit_vector = !adam && beat<3;
    wire [5:0] out_rec_beat = adam ? beat : beat-3;
    wire [4:0] out_idx = {out_rec_beat[3:0],word_idx[2]};
    wire [31:0] record_word = word_idx[1:0]==0 ? weight[out_idx] :
        word_idx[1:0]==1 ? moment[out_idx] : word_idx[1:0]==2 ? variance[out_idx] :
        adam ? 0 : gradient[out_idx];
    wire [31:0] output_word = emit_vector ? h[emit_vector ? {beat[1:0],word_idx} : 5'd0] : record_word;
    assign c_we = state==PACK && word_idx==7;
    assign c_wa = {tile[0],{(TB-6){1'b0}},beat};
    assign c_wd = {output_word,partial};
    always @(posedge clk) begin
        if (rst) begin
            epoch<=0; state<=WAIT_TILE; tile<=0;
        end else if (launch) begin
            epoch<=epoch+1'b1; state<=WAIT_TILE; tile<=0;
            compute_cycles<=0; hbm_stall_cycles<=0; adamw_cycles<=0;
        end else if (run && !done) begin
            if (state==WAIT_TILE) hbm_stall_cycles<=hbm_stall_cycles+1'b1;
            else if (adam) adamw_cycles<=adamw_cycles+1'b1;
            else compute_cycles<=compute_cycles+1'b1;
            if (grad_valid) gradient[param_idx]<=accumulated_grad;
            case (state)
            WAIT_TILE: if(c_start) begin beat<=0; word_idx<=0; state<=c_rd_beats==0 ? RELEASE : FETCH; end
            FETCH: state<=LATENCY;
            LATENCY: state<=UNPACK;
            UNPACK: begin
                // RESUME consumes only the seed. FWD left gate 31, h, program,
                // zeroed gradients, optimizer records and the whole tape intact.
                if (resume_bwd) seed_value[{beat[1:0],word_idx}]<=word_in;
                else if (!adam && beat==0 && word_idx==0) seed_is_adjoint<=word_in[8];
                else if (!adam && beat>=1 && beat<=4)
                    program_slot[{beat[1:0]-2'd1,word_idx}]<=word_in[4:0];
                else if (adam || (beat>=5 && beat<21)) case(word_idx[1:0])
                    0: weight[rec_idx]<=word_in;
                    1: moment[rec_idx]<=word_in;
                    2: variance[rec_idx]<=word_in;
                    3: gradient[rec_idx]<=adam ? word_in : 0;
                endcase
                else if (beat>=21 && beat<24) h[vector_slot]<=word_in;
                else if (beat>=24) seed_value[vector_slot]<=word_in;
                word_idx<=word_idx+1'b1;
                if (word_idx==7) begin
                    beat<=beat+1'b1;
                    if (last_input) begin
                        gate<=resume_bwd ? 31 : 0; tick<=0; beat<=0;
                        state<=resume_bwd ? SEED : adam ? OPT_START : FWD;
                    end
                end
            end
            FWD,LEFT,RIGHT: begin
                if (valid[6] && state!=LEFT) h[write_ctx]<=result;
                tick<=tick+1'b1;
                if (tick==30) begin
                    tick<=0;
                    if (state==FWD && gate!=31) gate<=gate+1'b1;
                    else if (state==FWD) state<=backward?SEED:PACK;
                    else if (state==LEFT) state<=RIGHT;
                    else if (gate!=0) begin gate<=gate-1'b1; state<=LEFT; end
                    else state<=PACK;
                end
            end
            SEED: begin
                h[read_ctx]<=seed_is_adjoint ? seed_value[read_ctx] : loss_seed;
                tick<=tick+1'b1;
                if (tick==23) begin tick<=0; state<=LEFT; end
            end
            OPT_START: state<=OPT_WAIT;
            OPT_WAIT: if(opt_done) begin
                weight[gate]<=wn; moment[gate]<=mn; variance[gate]<=vn;
                gate<=gate+1'b1; state<=gate==31?PACK:OPT_START;
            end
            PACK: begin
                partial<={output_word,partial[223:32]};
                word_idx<=word_idx+1'b1;
                if(word_idx==7) begin
                    beat<=beat+1'b1;
                    if(beat+1==c_wr_beats) state<=RELEASE;
                end
            end
            RELEASE: begin tile<=tile+1'b1; state<=WAIT_TILE; end
            endcase
        end
    end
endmodule
