// eml_hbm2_pingpong_streamer.v -- Track B2 (Claude): descriptor-driven HBM2 AXI4 tile
// streamer with ping-pong URAM288 tile buffers, for EML-LM weight / checkpoint / optimizer
// state traffic. Verilog-2005, no '*' operator, reset-free buffers.
//
// One channel = one AXI4 master (one HBM2 pseudo-channel port) + two ping-pong buffer
// pairs:
//   RBUF: HBM -> compute. Tile t is prefetched into half t[0] while compute consumes the
//         other half.
//   WBUF: compute -> HBM. Compute writes tile t into half t[0] while the write engine
//         drains the other half.
// Each buffer is DW/64 columns of b2_uram_sdp (4096 x 64, one URAM288 each). Address
// {half, beat[TB-1:0]}, so a tile is at most 2^TB beats (2048 x 32 B = 64 KiB at TB = 11).
//
// Read engine: bursts never cross a 4 KiB boundary (len = min(remaining, cfg_max_len + 1,
// beats to the next 4 KiB line)). Up to NID reads are outstanding, each with its own ARID.
// The destination of every beat is reserved when the AR is issued (per-ID half/offset
// pointer), so RREADY is tied high. Out-of-order completion and beat interleaving across
// IDs are absorbed without a reorder buffer.
//
// Write engine: AWVALID and WVALID never wait for the slave's AWREADY or WREADY (AXI
// A3.3.1). A W beat may precede its AW handshake. All writes use AWID 0, so B responses
// return in order and a counter tracks durability. At most MAXW writes are outstanding.
//
// Fence: a descriptor with fence = 1 does not start its reads until every earlier tile's
// writes have been acknowledged (B). Use it before reading back spilled checkpoints.
//
// Descriptor modes (interpreted by the compute side):
//   0 FWD: retain the tape and operands through the next descriptor.
//   1 BWD: reload the full image and recompute the tape.
//   2 STEP: optimizer-state update in place.
//   3 RESUME: backward from the preceding FWD, reading only the seed vector.
`default_nettype none

module b2_uram_sdp #(parameter W = 64, parameter AB = 12) (
    input  wire          clk,
    input  wire          we,
    input  wire [AB-1:0] wa,
    input  wire [W-1:0]  wd,
    input  wire          re,
    input  wire [AB-1:0] ra,
    output wire [W-1:0]  rd
);
`ifdef B2_NATIVE_URAM
    // Pin the registered read port for builds where inference leaves its flop in fabric.
    wire [71:0] read_word;
    assign rd = read_word[W-1:0];
    URAM288 #(.OREG_B("TRUE"), .USE_EXT_CE_B("TRUE"),
              .BWE_MODE_A("PARITY_INDEPENDENT"), .BWE_MODE_B("PARITY_INDEPENDENT"))
    u_uram (.CLK(clk), .EN_A(we), .RDB_WR_A(1'b1), .ADDR_A({{(23-AB){1'b0}},wa}),
            .DIN_A({{(72-W){1'b0}},wd}), .BWE_A(9'h1ff), .RST_A(1'b0),
            .EN_B(re), .RDB_WR_B(1'b0), .ADDR_B({{(23-AB){1'b0}},ra}),
            .DIN_B(72'b0), .BWE_B(9'b0), .DOUT_B(read_word), .RST_B(1'b0),
            .SLEEP(1'b0), .OREG_CE_A(1'b0), .OREG_CE_B(1'b1),
            .OREG_ECC_CE_A(1'b0), .OREG_ECC_CE_B(1'b0),
            .INJECT_SBITERR_A(1'b0), .INJECT_DBITERR_A(1'b0),
            .INJECT_SBITERR_B(1'b0), .INJECT_DBITERR_B(1'b0));
`else
    reg [W-1:0] rd_pipe;
    assign rd = rd_pipe;
    (* ram_style = "ultra", cascade_height = 1 *) reg [W-1:0] mem [0:(1<<AB)-1];
    reg [W-1:0] q;
    always @(posedge clk) begin
        if (we) mem[wa] <= wd;      // port A: write only (no read-during-write output)
        if (re) q <= mem[ra];       // port B: read only
        rd_pipe <= q;                    // output register (OREG); read latency 2
    end
`endif
endmodule

module b2_pingpong_buf #(parameter DW = 256, parameter AB = 12) (
    input  wire          clk,
    input  wire          we,
    input  wire [AB-1:0] wa,
    input  wire [DW-1:0] wd,
    input  wire          re,
    input  wire [AB-1:0] ra,
    output wire [DW-1:0] rd
);
    genvar c;
    generate for (c = 0; c < (DW>>6); c = c + 1) begin : col
        b2_uram_sdp #(.W(64), .AB(AB)) u (.clk(clk), .we(we), .wa(wa), .wd(wd[(c<<6) +: 64]),
                                          .re(re), .ra(ra), .rd(rd[(c<<6) +: 64]));
    end endgenerate
endmodule

module eml_hbm2_pingpong_streamer #(
    parameter AW   = 34,   // 16 GiB HBM2 per VU47P
    parameter DW   = 256,  // native HBM2 AXI port width
    parameter BBL  = 5,    // log2(DW/8)
    parameter IDW  = 3,
    parameter NID  = 8,    // outstanding reads
    parameter TB   = 11,   // log2(max beats per tile)
    parameter ND   = 6,    // log2(descriptor slots)
    parameter WQL  = 3,    // log2(write-burst queue depth)
    parameter MAXW = 32    // outstanding writes
)(
    input  wire              clk,
    input  wire              rst,
    // host: descriptors and control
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
    input  wire [6:0]        cfg_max_len,      // burst beats - 1 cap (15 = AXI3 HBM port, 127 = 4 KiB)
    output reg               run,
    output wire              flushed,
    // compute side
    input  wire [ND-1:0]     c_idx,
    output wire [1:0]        c_mode,
    output wire [TB:0]       c_rd_beats,
    output wire [TB:0]       c_wr_beats,
    output wire [1:0]        rb_full,
    output wire [1:0]        wb_free,
    input  wire              c_start,
    input  wire              c_start_h,
    input  wire              c_done,
    input  wire              c_done_h,
    input  wire              c_re,
    input  wire [TB:0]       c_ra,
    output wire [DW-1:0]     c_rd,
    input  wire              c_we,
    input  wire [TB:0]       c_wa,
    input  wire [DW-1:0]     c_wd,
    // AXI4 master: read
    output reg  [IDW-1:0]    m_arid,
    output reg  [AW-1:0]     m_araddr,
    output reg  [7:0]        m_arlen,
    output wire [2:0]        m_arsize,
    output wire [1:0]        m_arburst,
    output reg               m_arvalid,
    input  wire              m_arready,
    input  wire [IDW-1:0]    m_rid,
    input  wire [DW-1:0]     m_rdata,
    input  wire [1:0]        m_rresp,
    input  wire              m_rlast,
    input  wire              m_rvalid,
    output wire              m_rready,
    // AXI4 master: write
    output wire [IDW-1:0]    m_awid,
    output reg  [AW-1:0]     m_awaddr,
    output reg  [7:0]        m_awlen,
    output wire [2:0]        m_awsize,
    output wire [1:0]        m_awburst,
    output reg               m_awvalid,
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
    // status
    output wire [3:0]        err,              // {bad BID, BRESP, unexpected RID, RRESP}
    output reg  [IDW:0]      max_rd_out
);
    localparam P4K = 12 - BBL;                 // log2(beats per 4 KiB)
    localparam NDS = 1 << ND;
    localparam WQD = 1 << WQL;
    localparam AB  = TB + 1;
    reg [1:0] err_r, err_w;
    assign err = {err_w, err_r};

    assign m_arsize  = BBL[2:0];
    assign m_arburst = 2'b01;
    assign m_awsize  = BBL[2:0];
    assign m_awburst = 2'b01;
    assign m_awid    = {IDW{1'b0}};
    assign m_wstrb   = {(DW>>3){1'b1}};
    assign m_rready  = 1'b1;
    assign m_bready  = 1'b1;

    // ---------------- descriptor table (LUTRAM, written by the host while idle)
    reg [AW-1:0] d_ra [0:NDS-1];
    reg [TB:0]   d_rn [0:NDS-1];
    reg [AW-1:0] d_wa [0:NDS-1];
    reg [TB:0]   d_wn [0:NDS-1];
    reg [1:0]    d_md [0:NDS-1];
    reg          d_fe [0:NDS-1];
    // Descriptors express complete bus words: partial lanes cannot be represented by WSTRB.
    reg          d_bad [0:NDS-1];
    // Index by successor so reprogramming descriptors in any order is safe.
    // Descriptor zero cannot resume across command boundaries.
    reg follows_forward [0:NDS-1];
    wire [ND-1:0] successor = desc_idx + 1'b1;
    wire [AW:0] read_end = {1'b0,desc_rd_addr} + ({{(AW-TB){1'b0}},desc_rd_beats} << BBL);
    wire [AW:0] write_end = {1'b0,desc_wr_addr} + ({{(AW-TB){1'b0}},desc_wr_beats} << BBL);
    wire invalid_desc = (read_end[AW] && (|read_end[AW-1:0]))
                     || (write_end[AW] && (|write_end[AW-1:0])) || ((desc_rd_beats != 0) && (|desc_rd_addr[BBL-1:0]))
                     || ((desc_wr_beats != 0) && (|desc_wr_addr[BBL-1:0]))
                     || (desc_rd_beats > (1 << TB)) || (desc_wr_beats > (1 << TB))
                     || (desc_mode == 3 && (desc_idx == 0 || desc_rd_beats != 3 || desc_wr_beats != 19))
                     || (desc_mode == 0 && (desc_rd_beats != 24 || desc_wr_beats != 3))
                     || (desc_mode == 1 && (desc_rd_beats != 27 || desc_wr_beats != 19))
                     || (desc_mode == 2 && (desc_rd_beats != 16 || desc_wr_beats != 16));
    always @(posedge clk) if (desc_we) begin
        d_ra[desc_idx] <= desc_rd_addr;  d_rn[desc_idx] <= invalid_desc ? 0 : desc_rd_beats;
        d_wa[desc_idx] <= desc_wr_addr;  d_wn[desc_idx] <= invalid_desc ? 0 : desc_wr_beats;
        d_bad[desc_idx] <= invalid_desc;
        follows_forward[successor] <= !invalid_desc && desc_mode == 0;
        d_md[desc_idx] <= desc_mode;     d_fe[desc_idx] <= desc_fence;
    end
    assign c_mode     = d_md[c_idx];
    function invalid_resume;
        input [ND-1:0] idx;
        begin invalid_resume = d_md[idx] == 3 && !follows_forward[idx]; end
    endfunction
    assign c_rd_beats = invalid_resume(c_idx) ? 0 : d_rn[c_idx];
    assign c_wr_beats = d_wn[c_idx];

    // ---------------- buffers
    reg           rw_we;
    reg  [AB-1:0] rw_wa;
    reg  [DW-1:0] rw_wd;
    b2_pingpong_buf #(.DW(DW), .AB(AB)) rbuf (.clk(clk), .we(rw_we), .wa(rw_wa), .wd(rw_wd),
                                             .re(c_re), .ra(c_ra), .rd(c_rd));
    wire          wb_re;
    wire [AB-1:0] wb_ra;
    wire [DW-1:0] wb_rd;
    b2_pingpong_buf #(.DW(DW), .AB(AB)) wbuf (.clk(clk), .we(c_we), .wa(c_wa), .wd(c_wd),
                                             .re(wb_re), .ra(wb_ra), .rd(wb_rd));

    // ---------------- burst length: min(remaining, cap, beats to the next 4 KiB line)
    wire [7:0] cap = {1'b0, cfg_max_len} + 8'd1;
    function [7:0] blen;
        input [TB:0] rem;
        input [P4K-1:0] line_beat;
        input [7:0] mx;
        reg [7:0] a, b;
        begin
            a = (rem > {{(TB-7){1'b0}}, mx}) ? mx : rem[7:0];
            b = (9'd1 << P4K) - {{(9-P4K){1'b0}}, line_beat};
            blen = (a > b) ? b : a;
        end
    endfunction

    // ================= read engine =================
    reg [ND:0]    r_tile;
    reg           r_act, r_h;
    reg [AW-1:0]  r_addr;
    reg [TB:0]    r_rem;
    reg [TB-1:0]  r_off;
    reg [3:0]     rbs;                         // per half: 0 FREE, 1 FILL, 2 FULL
    reg [AB-1:0]  rneed [0:1];
    reg [AB-1:0]  rgot  [0:1];
    reg [NID-1:0] idbusy;
    reg [NID-1:0] idh;
    reg [TB-1:0]  idoff [0:NID-1];

    // write-side state used by the fence
    reg [ND:0]    w_tile;
    reg           w_act;
    reg [15:0]    aw_cnt, b_cnt, aw_accepted, wlast_accepted;

    wire [ND-1:0] rti = r_tile[ND-1:0];
    wire [TB:0] read_count = invalid_resume(rti) ? 0 : d_rn[rti];
    wire          rhn = r_tile[0];
    wire          fence_ok = !w_act && (w_tile == r_tile) && (aw_cnt == b_cnt);
    wire          r_start = run && !r_act && (r_tile < n_tiles) && (rbs[{rhn, 1'b0} +: 2] == 2'd0)
                            && (!d_fe[rti] || fence_ok);
    wire [7:0]    rlen = blen(r_rem, r_addr[11:BBL], cap);

    reg [IDW-1:0] fid;
    reg           fany;
    reg [IDW:0]   nbusy;
    integer i, iq, ir, iw;
    always @* begin
        fany = 1'b0; fid = {IDW{1'b0}}; nbusy = 0;
        for (i = NID - 1; i >= 0; i = i - 1)
            if (!idbusy[i]) begin fany = 1'b1; fid = i; end
        for (i = 0; i < NID; i = i + 1) nbusy = nbusy + idbusy[i];
    end
    wire r_issue = r_act && !m_arvalid && (r_rem != 0) && fany;
    wire valid_rid = idbusy[m_rid] && !(m_arvalid && m_arid == m_rid);
    reg [7:0] beats_left [0:NID-1];
    // R beat destination
    reg           rh;
    reg [TB-1:0]  roff;
    always @* begin
        rh = 1'b0; roff = {TB{1'b0}};
        for (iq = 0; iq < NID; iq = iq + 1)
            if (m_rid == iq) begin rh = idh[iq]; roff = idoff[iq]; end
    end

    always @(posedge clk) begin
        rw_we <= 1'b0;
        if (rst) begin
            r_tile <= 0; r_act <= 1'b0; m_arvalid <= 1'b0; idbusy <= 0; rbs <= 0;
            err_r <= 2'b00; max_rd_out <= 0;
        end else begin
            if (start) begin err_r <= 0; max_rd_out <= 0; r_tile <= 0; r_act <= 1'b0; rbs <= 0; end
            if (nbusy > max_rd_out) max_rd_out <= nbusy;
            if (m_arvalid && m_arready) m_arvalid <= 1'b0;
            if (r_start) begin
                if (d_bad[rti] || invalid_resume(rti)) err_r[1] <= 1'b1;
                r_act <= 1'b1; r_h <= rhn; r_addr <= d_ra[rti]; r_rem <= read_count; r_off <= 0;
                r_tile <= r_tile + 1'b1;
            end else if (r_act && !m_arvalid && (r_rem == 0)) begin
                r_act <= 1'b0;
            end else if (r_issue) begin
                m_arvalid <= 1'b1; m_araddr <= r_addr; m_arlen <= rlen - 8'd1; m_arid <= fid;
                r_addr <= r_addr + ({{(AW-8){1'b0}}, rlen} << BBL);
                r_off  <= r_off + rlen;
                r_rem  <= r_rem - rlen;
            end
            // per-ID pointers: allocate on issue, advance per beat, free on RLAST
            for (ir = 0; ir < NID; ir = ir + 1) begin
                if (r_issue && fid == ir) begin
                    beats_left[ir] <= rlen; idbusy[ir] <= 1'b1; idh[ir] <= r_h; idoff[ir] <= r_off;
                end else if (m_rvalid && valid_rid && m_rid == ir) begin
                    idoff[ir] <= idoff[ir] + 1'b1;
                    beats_left[ir] <= beats_left[ir] - 1'b1;
                    if (beats_left[ir] == 1) idbusy[ir] <= 1'b0;
                end
            end
            if (m_rvalid) begin
                rw_we <= valid_rid; rw_wa <= {rh, roff}; rw_wd <= m_rdata;
                if (m_rresp != 2'b00) err_r[0] <= 1'b1;
                if (!valid_rid || (m_rlast != (beats_left[m_rid] == 1))) err_r[1] <= 1'b1;
            end
            // half state: FREE -> FILL (r_start) -> FULL (all beats in) -> FREE (compute done)
            for (ir = 0; ir < 2; ir = ir + 1) begin
                if (r_start && rhn == ir) begin
                    rbs[(ir<<1) +: 2] <= 2'd1; rneed[ir] <= read_count; rgot[ir] <= 0;
                end else begin
                    if (m_rvalid && valid_rid && rh == ir) rgot[ir] <= rgot[ir] + 1'b1;
                    if (rbs[(ir<<1) +: 2] == 2'd1 && rgot[ir] == rneed[ir])
                        rbs[(ir<<1) +: 2] <= 2'd2;
                    else if (c_done && c_done_h == ir)
                        rbs[(ir<<1) +: 2] <= 2'd0;
                end
            end
        end
    end
    assign rb_full = {rbs[3:2] == 2'd2, rbs[1:0] == 2'd2};

    // ================= write engine =================
    reg           w_h;
    reg [AW-1:0]  w_addr;
    reg [TB:0]    w_rem;
    reg [TB-1:0]  w_off;
    reg [3:0]     wbs;                         // per half: 0 FREE, 1 BUSY, 2 FULL, 3 DRAIN
    // burst queue {tile_last, half, off, len}
    localparam QW = 1 + 1 + TB + 8;
    reg [QW-1:0]  wq [0:WQD-1];
    reg [WQL-1:0] wq_wp, wq_rp;
    reg [WQL:0]   wq_n;
    // W reader
    reg [7:0]     cl;
    reg [TB-1:0]  coff;
    reg           ch, ctl;
    reg           v1, v2, l1, l2;
    // W data FIFO {last, data}
    reg [DW:0]    wf [0:7];
    reg [2:0]     wf_wp, wf_rp;
    reg [3:0]     wf_n;

    wire [ND-1:0] wti = w_tile[ND-1:0];
    wire [TB:0] write_count = invalid_resume(wti) ? 0 : d_wn[wti];
    wire          whn = w_tile[0];
    wire          w_start = run && !w_act && (w_tile < n_tiles) && (wbs[{whn, 1'b0} +: 2] == 2'd2);
    wire [7:0]    wlen = blen(w_rem, w_addr[11:BBL], cap);
    wire [15:0]   w_out = aw_cnt - b_cnt;
    wire          w_issue = w_act && !m_awvalid && (w_rem != 0) && (wq_n != WQD) && (w_out < MAXW);
    wire          wq_pop = (cl == 0) && (wq_n != 0);
    assign        wb_re = (cl != 0) && ({1'b0, wf_n} + v1 + v2 < 5'd8);
    assign        wb_ra = {ch, coff};
    wire          wf_pop = m_wvalid && m_wready;
    wire [QW-1:0] wq_head = wq[wq_rp];

    always @(posedge clk) begin
        if (rst) begin
            w_tile <= 0; w_act <= 1'b0; m_awvalid <= 1'b0; aw_cnt <= 0; b_cnt <= 0; aw_accepted <= 0; wlast_accepted <= 0;
            wq_wp <= 0; wq_rp <= 0; wq_n <= 0; cl <= 0; v1 <= 1'b0; v2 <= 1'b0;
            wf_wp <= 0; wf_rp <= 0; wf_n <= 0; wbs <= 0; err_w <= 2'b00; run <= 1'b0;
        end else begin
            if (start) begin err_w <= 0; run <= 1'b1; w_tile <= 0; w_act <= 1'b0; wbs <= 0; end
            if (m_awvalid && m_awready) begin
                m_awvalid <= 1'b0;
                aw_accepted <= aw_accepted + 1'b1;
            end
            if (wf_pop && m_wlast) wlast_accepted <= wlast_accepted + 1'b1;
            if (w_start) begin
                w_tile <= w_tile + 1'b1;
                if (write_count != 0) begin
                    w_act <= 1'b1; w_h <= whn; w_addr <= d_wa[wti]; w_rem <= write_count; w_off <= 0;
                end
            end else if (w_act && !m_awvalid && (w_rem == 0)) begin
                w_act <= 1'b0;
            end else if (w_issue) begin
                m_awvalid <= 1'b1; m_awaddr <= w_addr; m_awlen <= wlen - 8'd1;
                wq[wq_wp] <= {(w_rem == {{(TB-7){1'b0}}, wlen}), w_h, w_off, wlen};
                wq_wp <= wq_wp + 1'b1;
                w_addr <= w_addr + ({{(AW-8){1'b0}}, wlen} << BBL);
                w_off  <= w_off + wlen;
                w_rem  <= w_rem - wlen;
                aw_cnt <= aw_cnt + 1'b1;
            end
            wq_n <= wq_n + w_issue - wq_pop;
            // W reader: one URAM read per cycle while the data FIFO has room
            if (wq_pop) begin
                {ctl, ch, coff, cl} <= wq_head;
                wq_rp <= wq_rp + 1'b1;
            end else if (wb_re) begin
                coff <= coff + 1'b1;
                cl   <= cl - 8'd1;
            end
            v1 <= wb_re; l1 <= (cl == 8'd1);
            v2 <= v1;    l2 <= l1;
            if (v2) begin wf[wf_wp] <= {l2, wb_rd}; wf_wp <= wf_wp + 1'b1; end
            if (wf_pop) wf_rp <= wf_rp + 1'b1;
            wf_n <= wf_n + v2 - wf_pop;
            if (m_bvalid) begin
                if ((m_bid == 0) && (b_cnt != aw_accepted) && (b_cnt != wlast_accepted))
                    b_cnt <= b_cnt + 1'b1;
                else err_w[1] <= 1'b1;
                if (m_bresp != 2'b00) err_w[0] <= 1'b1;
                if (m_bid != 0) err_w[1] <= 1'b1;
            end
            // half state: FREE -> BUSY (compute start) -> FULL (compute done) -> DRAIN -> FREE
            for (iw = 0; iw < 2; iw = iw + 1) begin
                if (c_done && c_done_h == iw)
                    wbs[(iw<<1) +: 2] <= 2'd2;
                else if (c_start && c_start_h == iw)
                    wbs[(iw<<1) +: 2] <= 2'd1;
                else if (w_start && whn == iw)
                    wbs[(iw<<1) +: 2] <= (write_count != 0) ? 2'd3 : 2'd0;
                else if (wb_re && cl == 8'd1 && ctl && ch == iw)
                    wbs[(iw<<1) +: 2] <= 2'd0;      // last beat of the tile has left the URAM
            end
        end
    end
    wire [DW:0] wf_head = wf[wf_rp];
    assign m_wvalid = (wf_n != 0);
    assign m_wdata  = wf_head[DW-1:0];
    assign m_wlast  = wf_head[DW];
    assign wb_free  = {wbs[3:2] == 2'd0, wbs[1:0] == 2'd0};

    assign flushed = run && (r_tile == n_tiles) && !r_act && (w_tile == n_tiles) && !w_act
                     && (aw_cnt == b_cnt) && (wq_n == 0) && (cl == 0) && (wf_n == 0)
                     && !v1 && !v2 && (idbusy == 0) && !m_arvalid && !m_awvalid;
endmodule
