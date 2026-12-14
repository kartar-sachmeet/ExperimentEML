// eml_b2_channel.v -- streamer + stand-in compute consumer (one HBM2 pseudo-channel), and an
// N_CH replication for synthesis. Verilog-2005, no '*' operator.
//
// The consumer stands in for the EML training cluster. Per beat it spends cfg_cpb cycles,
// modelling compute intensity: an EML-LM forward weight beat on a 16-lane x 24-context
// cluster needs thousands of cycles, an optimizer beat a few. Its arithmetic is
// shift/add only and is mirrored bit-exactly by bench_hbm2_cxxrtl.cc and b2_model.py:
//   SPILL (checkpoint): o = (x ^ (x >> 3)) + 0x9E3779B9 per 32-bit word.
//   STEP (optimizer):   per 128-bit record {g, v, m, w} (w in the low word), 32-bit two's
//                       complement:
//                         m' = m + ((g - m) >>> 3)
//                         v' = v + ((|g| - v) >>> 4)
//                         w' = w - (m' >>> 6) - (w >>> 12)
//                         g' = 0
//                       This exercises the 16 B/param read and write traffic of AdamW. It does
//                       not divide by sqrt(v); that division belongs to the B1 LNS unit.
`default_nettype none

module eml_tile_consumer_standin #(
    parameter DW = 256, parameter TB = 11, parameter ND = 6
)(
    input  wire          clk,
    input  wire          rst,
    input  wire          start,
    input  wire [ND:0]   n_tiles,
    input  wire [9:0]    cfg_cpb,
    output wire [ND-1:0] c_idx,
    input  wire [1:0]    c_mode,
    input  wire [TB:0]   c_rd_beats,
    input  wire [TB:0]   c_wr_beats,
    input  wire [1:0]    rb_full,
    input  wire [1:0]    wb_free,
    output reg           c_start,
    output reg           c_start_h,
    output reg           c_done,
    output reg           c_done_h,
    output wire          c_re,
    output wire [TB:0]   c_ra,
    input  wire [DW-1:0] c_rd,
    output reg           c_we,
    output reg  [TB:0]   c_wa,
    output reg  [DW-1:0] c_wd,
    output reg           obs_valid,
    output reg  [ND-1:0] obs_tile,
    output reg  [TB-1:0] obs_beat,
    output reg  [DW-1:0] obs_data,
    output reg  [ND:0]   tiles_done,
    output reg  [31:0]   n_busy,       // cycles with a tile in flight (issuing or computing)
    output reg  [31:0]   n_switch,     // tile-start cycles (consumer FSM, not memory)
    output reg  [31:0]   n_stall_r,    // after tile 0: waiting for a full read half
    output reg  [31:0]   n_stall_w,    // after tile 0: waiting for a free write half
    output reg  [31:0]   n_warmup      // before tile 0 starts
);
    reg          running, act, h, warm;
    reg [ND:0]   t;
    reg [ND-1:0] ti;
    reg [TB:0]   k, n;
    reg [1:0]    md;
    reg [9:0]    cc;
    // pipeline tags: issue -> p1 -> p2 (data valid in c_rd)
    reg          p1, p2, h1, h2, z1, z2;
    reg [1:0]    m1, m2;
    reg [TB-1:0] k1, k2;
    reg [ND-1:0] t1, t2;

    assign c_idx = t[ND-1:0];
    wire   th    = t[0];
    wire   can   = running && !act && (t < n_tiles) && rb_full[th] && wb_free[th]
                 && ((c_rd_beats != 0) || (!p1 && !p2 && !c_done));
    wire   empty = (c_rd_beats == 0);
    assign c_re  = act && (cc == 0) && (k < n);
    assign c_ra  = {h, k[TB-1:0]};

    function [31:0] sra;
        input [31:0] x; input [4:0] s;
        sra = $signed(x) >>> s;
    endfunction
    function [DW-1:0] f_spill;
        input [DW-1:0] x;
        integer j;
        begin
            for (j = 0; j < (DW>>5); j = j + 1)
                f_spill[(j<<5) +: 32] = (x[(j<<5) +: 32] ^ (x[(j<<5) +: 32] >> 3)) + 32'h9E3779B9;
        end
    endfunction
    function [DW-1:0] f_step;
        input [DW-1:0] x;
        integer j;
        reg [31:0] w, m, v, g, ag, m1_, v1_, w1_;
        begin
            for (j = 0; j < (DW>>7); j = j + 1) begin
                w = x[(j<<7) +: 32]; m = x[(j<<7)+32 +: 32]; v = x[(j<<7)+64 +: 32]; g = x[(j<<7)+96 +: 32];
                ag  = g[31] ? (32'd0 - g) : g;
                m1_ = m + sra(g - m, 3);
                v1_ = v + sra(ag - v, 4);
                w1_ = w - sra(m1_, 6) - sra(w, 12);
                f_step[(j<<7) +: 128] = {32'd0, v1_, m1_, w1_};
            end
        end
    endfunction

    always @(posedge clk) begin
        c_start <= 1'b0; c_done <= 1'b0; c_we <= 1'b0; obs_valid <= 1'b0;
        if (rst || start) begin
            running <= start && !rst; act <= 1'b0; warm <= 1'b0; t <= 0; p1 <= 1'b0; p2 <= 1'b0;
            tiles_done <= 0; n_busy <= 0; n_switch <= 0; n_stall_r <= 0; n_stall_w <= 0; n_warmup <= 0;
        end else begin
            // accounting
            if (act) n_busy <= n_busy + 1;
            else if (running && t < n_tiles) begin
                if (can) n_switch <= n_switch + 1;
                else if (!warm) n_warmup <= n_warmup + 1;
                else if (!rb_full[th]) n_stall_r <= n_stall_r + 1;
                else n_stall_w <= n_stall_w + 1;
            end
            // tile start
            if (can) begin
                warm <= 1'b1;
                c_start <= 1'b1; c_start_h <= th;
                t <= t + 1'b1;
                if (empty) begin
                    c_done <= 1'b1; c_done_h <= th; tiles_done <= tiles_done + 1'b1;
                end else begin
                    act <= 1'b1; h <= th; ti <= t[ND-1:0]; k <= 0; n <= c_rd_beats; md <= c_mode; cc <= 0;
                end
            end
            // issue one beat every cfg_cpb cycles
            if (act) begin
                if (cc != 0) cc <= cc - 1'b1;
                else begin
                    k  <= k + 1'b1;
                    cc <= cfg_cpb - 1'b1;
                    if (k + 1'b1 == n) act <= 1'b0;
                end
            end
            p1 <= c_re; h1 <= h; z1 <= (k + 1'b1 == n); m1 <= md; k1 <= k[TB-1:0]; t1 <= ti;
            p2 <= p1;   h2 <= h1; z2 <= z1; m2 <= m1; k2 <= k1; t2 <= t1;
            if (p2) begin
                obs_valid <= 1'b1; obs_tile <= t2; obs_beat <= k2; obs_data <= c_rd;
                if (m2 != 2'd0) begin
                    c_we <= 1'b1; c_wa <= {h2, k2};
                    c_wd <= (m2 == 2'd1) ? f_spill(c_rd) : f_step(c_rd);
                end
                if (z2) begin c_done <= 1'b1; c_done_h <= h2; tiles_done <= tiles_done + 1'b1; end
            end
        end
    end
endmodule

module eml_b2_channel #(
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
    input  wire [9:0]        cfg_cpb,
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
    output wire              obs_valid,
    output wire [ND-1:0]     obs_tile,
    output wire [TB-1:0]     obs_beat,
    output wire [DW-1:0]     obs_data,
    output wire [3:0]        err,
    output wire [IDW:0]      max_rd_out,
    output wire [31:0]       n_busy,
    output wire [31:0]       n_switch,
    output wire [31:0]       n_stall_r,
    output wire [31:0]       n_stall_w,
    output wire [31:0]       n_warmup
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

    eml_tile_consumer_standin #(.DW(DW), .TB(TB), .ND(ND)) c (
        .clk(clk), .rst(rst), .start(launch), .n_tiles(command_tiles), .cfg_cpb(cfg_cpb),
        .c_idx(c_idx), .c_mode(c_mode), .c_rd_beats(c_rd_beats), .c_wr_beats(c_wr_beats),
        .rb_full(rb_full), .wb_free(wb_free), .c_start(c_start), .c_start_h(c_start_h),
        .c_done(c_done), .c_done_h(c_done_h), .c_re(c_re), .c_ra(c_ra), .c_rd(c_rd),
        .c_we(c_we), .c_wa(c_wa), .c_wd(c_wd), .obs_valid(obs_valid), .obs_tile(obs_tile),
        .obs_beat(obs_beat), .obs_data(obs_data), .tiles_done(tiles_done), .n_busy(n_busy),
        .n_switch(n_switch), .n_stall_r(n_stall_r), .n_stall_w(n_stall_w), .n_warmup(n_warmup));

    assign done = flushed && (tiles_done == command_tiles);
endmodule

// N_CH independent channels (one per HBM2 pseudo-channel) sharing the descriptor program.
// Used for synthesis scaling only; the bench drives eml_b2_channel.
module eml_b2_array #(
    parameter N_CH = 4, parameter AW = 34, parameter DW = 256, parameter IDW = 3
)(
    input  wire                 clk,
    input  wire                 rst,
    input  wire                 desc_we,
    input  wire [5:0]           desc_idx,
    input  wire [AW-1:0]        desc_rd_addr,
    input  wire [11:0]          desc_rd_beats,
    input  wire [AW-1:0]        desc_wr_addr,
    input  wire [11:0]          desc_wr_beats,
    input  wire [1:0]           desc_mode,
    input  wire                 desc_fence,
    input  wire                 start,
    input  wire [6:0]           n_tiles,
    input  wire [6:0]           cfg_max_len,
    input  wire [9:0]           cfg_cpb,
    output wire [N_CH-1:0]      done,
    output wire [cm(N_CH,IDW)-1:0]  m_arid,
    output wire [cm(N_CH,AW)-1:0]   m_araddr,
    output wire [(N_CH<<3)-1:0]    m_arlen,
    output wire [N_CH-1:0]      m_arvalid,
    input  wire [N_CH-1:0]      m_arready,
    input  wire [cm(N_CH,IDW)-1:0]  m_rid,
    input  wire [cm(N_CH,DW)-1:0]   m_rdata,
    input  wire [(N_CH<<1)-1:0]    m_rresp,
    input  wire [N_CH-1:0]      m_rlast,
    input  wire [N_CH-1:0]      m_rvalid,
    output wire [cm(N_CH,AW)-1:0]   m_awaddr,
    output wire [(N_CH<<3)-1:0]    m_awlen,
    output wire [N_CH-1:0]      m_awvalid,
    input  wire [N_CH-1:0]      m_awready,
    output wire [cm(N_CH,DW)-1:0]   m_wdata,
    output wire [N_CH-1:0]      m_wlast,
    output wire [N_CH-1:0]      m_wvalid,
    input  wire [N_CH-1:0]      m_wready,
    input  wire [cm(N_CH,IDW)-1:0]  m_bid,
    input  wire [(N_CH<<1)-1:0]    m_bresp,
    input  wire [N_CH-1:0]      m_bvalid,
    output wire [(N_CH<<2)-1:0] err
);
    // constant product by repeated addition (elaboration only; keeps the source free of '*')
    function integer cm;
        input integer a, b;
        integer q;
        begin cm = 0; for (q = 0; q < a; q = q + 1) cm = cm + b; end
    endfunction
    genvar c;
    generate for (c = 0; c < N_CH; c = c + 1) begin : ch
        wire [2:0] arsize, awsize; wire [1:0] arburst, awburst; wire [IDW-1:0] awid;
        wire [(DW>>3)-1:0] wstrb; wire rready, bready, ov; wire [5:0] ot; wire [10:0] ob;
        wire [DW-1:0] od; wire [IDW:0] mro; wire [31:0] c0, c1, c2, c3, c4;
        eml_b2_channel #(.AW(AW), .DW(DW), .IDW(IDW)) u (
            .clk(clk), .rst(rst), .desc_we(desc_we), .desc_idx(desc_idx),
            .desc_rd_addr(desc_rd_addr), .desc_rd_beats(desc_rd_beats),
            .desc_wr_addr(desc_wr_addr), .desc_wr_beats(desc_wr_beats), .desc_mode(desc_mode),
            .desc_fence(desc_fence), .start(start), .n_tiles(n_tiles), .cfg_max_len(cfg_max_len),
            .cfg_cpb(cfg_cpb), .done(done[c]),
            .m_arid(m_arid[cm(c,IDW) +: IDW]), .m_araddr(m_araddr[cm(c,AW) +: AW]), .m_arlen(m_arlen[(c<<3) +: 8]),
            .m_arsize(arsize), .m_arburst(arburst), .m_arvalid(m_arvalid[c]), .m_arready(m_arready[c]),
            .m_rid(m_rid[cm(c,IDW) +: IDW]), .m_rdata(m_rdata[cm(c,DW) +: DW]), .m_rresp(m_rresp[(c<<1) +: 2]),
            .m_rlast(m_rlast[c]), .m_rvalid(m_rvalid[c]), .m_rready(rready),
            .m_awid(awid), .m_awaddr(m_awaddr[cm(c,AW) +: AW]), .m_awlen(m_awlen[(c<<3) +: 8]),
            .m_awsize(awsize), .m_awburst(awburst), .m_awvalid(m_awvalid[c]), .m_awready(m_awready[c]),
            .m_wdata(m_wdata[cm(c,DW) +: DW]), .m_wstrb(wstrb), .m_wlast(m_wlast[c]),
            .m_wvalid(m_wvalid[c]), .m_wready(m_wready[c]), .m_bid(m_bid[cm(c,IDW) +: IDW]),
            .m_bresp(m_bresp[(c<<1) +: 2]), .m_bvalid(m_bvalid[c]), .m_bready(bready),
            .obs_valid(ov), .obs_tile(ot), .obs_beat(ob), .obs_data(od), .err(err[(c<<2) +: 4]),
            .max_rd_out(mro), .n_busy(c0), .n_switch(c1), .n_stall_r(c2), .n_stall_w(c3), .n_warmup(c4));
    end endgenerate
endmodule
