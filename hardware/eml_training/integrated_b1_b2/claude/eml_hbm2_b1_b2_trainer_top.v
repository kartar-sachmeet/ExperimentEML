// eml_hbm2_b1_b2_trainer_top.v -- integrated B1+B2 training core (Claude, t4k). Verilog-2005, no '*'.
//
// B2: eml_hbm2_pingpong_streamer, read unmodified from ../../b2_claude_hbm_streamer/ (the audited
//     file; its descriptor checks are kept: mode 0 writes nothing, modes 1 and 2 write as many
//     beats as they read).
// B1: b1i_engine (b1i_engine.v, b1i_arith.v) built from GPT's b1_gpt_barrel_backward leaf
//     modules (log/exp tables, fixed/float conversion), with the binary32 adder replaced by the
//     two-stage b1i_add2 (CA-4).
// All parameters (w, m, v), tile programs, inputs, targets, checkpoints and gradients live in
// HBM; the host writes ten descriptors once and pulses start once per training step.
`default_nettype none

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
    input  wire [9:0]        step_index,
    input  wire [4:0]        lr_shift,
    input  wire [4:0]        wd_shift,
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
    output wire [3:0]        err,
    output wire              fault,
    output wire [IDW:0]      max_rd_out,
    output wire [ND:0]       tiles_done,
    output wire [31:0]       n_compute,
    output wire [31:0]       n_adam,
    output wire [31:0]       n_emit,
    output wire [31:0]       n_wait
);
    wire [ND-1:0] c_idx;
    wire [1:0]    c_mode, rb_full, wb_free;
    wire [TB:0]   c_rd_beats, c_wr_beats, c_ra, c_wa;
    wire          c_start, c_start_h, c_done, c_done_h, c_re, c_we, run, flushed;
    wire [DW-1:0] c_rd, c_wd;

    eml_hbm2_pingpong_streamer #(.AW(AW), .DW(DW), .IDW(IDW), .NID(NID), .TB(TB), .ND(ND)) s (
        .clk(clk), .rst(rst),
        .desc_we(desc_we), .desc_idx(desc_idx), .desc_rd_addr(desc_rd_addr), .desc_rd_beats(desc_rd_beats),
        .desc_wr_addr(desc_wr_addr), .desc_wr_beats(desc_wr_beats), .desc_mode(desc_mode), .desc_fence(desc_fence),
        .start(start), .n_tiles(n_tiles), .cfg_max_len(cfg_max_len), .run(run), .flushed(flushed),
        .c_idx(c_idx), .c_mode(c_mode), .c_rd_beats(c_rd_beats), .c_wr_beats(c_wr_beats),
        .rb_full(rb_full), .wb_free(wb_free), .c_start(c_start), .c_start_h(c_start_h),
        .c_done(c_done), .c_done_h(c_done_h), .c_re(c_re), .c_ra(c_ra), .c_rd(c_rd),
        .c_we(c_we), .c_wa(c_wa), .c_wd(c_wd),
        .m_arid(m_arid), .m_araddr(m_araddr), .m_arlen(m_arlen), .m_arsize(m_arsize), .m_arburst(m_arburst),
        .m_arvalid(m_arvalid), .m_arready(m_arready), .m_rid(m_rid), .m_rdata(m_rdata), .m_rresp(m_rresp),
        .m_rlast(m_rlast), .m_rvalid(m_rvalid), .m_rready(m_rready),
        .m_awid(m_awid), .m_awaddr(m_awaddr), .m_awlen(m_awlen), .m_awsize(m_awsize), .m_awburst(m_awburst),
        .m_awvalid(m_awvalid), .m_awready(m_awready), .m_wdata(m_wdata), .m_wstrb(m_wstrb), .m_wlast(m_wlast),
        .m_wvalid(m_wvalid), .m_wready(m_wready), .m_bid(m_bid), .m_bresp(m_bresp), .m_bvalid(m_bvalid),
        .m_bready(m_bready), .err(err), .max_rd_out(max_rd_out));

    b1i_engine #(.DW(DW), .TB(TB), .ND(ND)) e (
        .clk(clk), .rst(rst), .start(start), .n_tiles(n_tiles), .step_index(step_index),
        .lr_shift(lr_shift), .wd_shift(wd_shift),
        .c_idx(c_idx), .c_mode(c_mode), .c_rd_beats(c_rd_beats), .c_wr_beats(c_wr_beats),
        .rb_full(rb_full), .wb_free(wb_free), .c_start(c_start), .c_start_h(c_start_h),
        .c_done(c_done), .c_done_h(c_done_h), .c_re(c_re), .c_ra(c_ra), .c_rd(c_rd),
        .c_we(c_we), .c_wa(c_wa), .c_wd(c_wd), .tiles_done(tiles_done), .fault(fault),
        .n_compute(n_compute), .n_adam(n_adam), .n_emit(n_emit), .n_wait(n_wait));

    assign done = flushed;
endmodule
