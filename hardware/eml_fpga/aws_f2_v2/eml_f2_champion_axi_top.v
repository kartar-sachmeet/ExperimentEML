// =============================================================================
// eml_f2_champion_axi_top.v -- 3-SLR AWS EC2 F2 v2 Barrel-SIMD Champion
//                              AXI4-Lite Shell + Laguna SLL Slices (E5) +
//                              Lossless Hardware Gate-0 Replay FIFO (E7)
//
// Default configuration:
//   N_CLUSTERS = 3 (SLR0, SLR1, SLR2), N_LANES = 4 per cluster
//   -> 12 lanes x 16 barrel contexts = 192 concurrent streams in flight.
//   Scalable via parameters up to N_CLUSTERS = 18, N_LANES = 16.
//
// Architecture:
//   - Central AXI4-Lite OCL BAR0 slave resides in SLR1.
//   - Each SLR cluster has its own local pc/phase/prog sequencer.
//   - Every cross-SLR signal passes through 2-stage registered Laguna SLL
//     pipeline slices on BOTH forward (SLR1 -> SLR_c) and reverse
//     (SLR_c -> SLR1) paths. Zero combinational cross-SLR nets.
//   - Lossless 512-deep synchronous BRAM Replay FIFO stores 64-bit records:
//       [63:48] epoch_id[15:0]
//       [47:40] cluster_id[7:0]
//       [39:32] ctx_id[7:0]
//       [31:24] lane_id[7:0]
//       [23:21] fault_flags[2:0]  ({underflow, overflow, gate0})
//       [20:15] 6'd0
//       [14:0]  first_fault_pc[14:0]
//     with coherent latched REPLAY_PEEK_LO (0x3C) / REPLAY_PEEK_HI (0x40)
//     stable until explicit REPLAY_POP (0x44), plus FIFO_FULL admission
//     backpressure and sticky replay_overflow_err.
//
// BAR0 Register Map (byte offsets 0x00..0x58):
//   0x58 Full cluster fault mask including clusters 16 and 17.
//   For batches larger than 512 records the host must drain while busy.
//   0x00 CTRL               [0]=start (pulse), [1]=soft_rst,
//                           [2]=replay_fifo_clear (pulse), [3]=broadcast_prog (default 1)
//   0x04 STATUS             [0]=busy, [1]=done_sticky, [2]=gate0_trap_sticky,
//                           [3]=ovf_unf_sticky, [4]=replay_nonempty,
//                           [5]=replay_full, [6]=replay_overflow_err,
//                           [7]=replay_admission_stall,
//                           [15:8]=N_LANES, [23:16]=N_CLUSTERS, [31:24]=0x21 (v2.1)
//   0x08 CYCLE_COUNT_LO     32-bit hardware cycle counter low
//   0x0C CYCLE_COUNT_HI     32-bit hardware cycle counter high
//   0x10 PROG_LEN           [14:0] instruction count
//   0x14 INSTR_LOAD_ADDR    [14:0] instruction write address (auto-inc on 0x1C)
//   0x18 INSTR_LOAD_HI      reserved metadata
//   0x1C INSTR_LOAD_LO      [26:0] {dst[8:0], left[8:0], right[8:0]} write trigger
//   0x20 SLOT_IO_LANE       [7:0] lane selector
//   0x24 SLOT_IO_ADDR       [8:0] physical slot address (auto-inc on 0x28)
//   0x28 SLOT_IO_WDATA      32-bit binary32 slot write trigger
//   0x2C SLOT_IO_RDATA      32-bit binary32 slot readback (waits for SLL return)
//   0x30 SLOT_IO_CTX        [3:0] barrel context selector (0..15)
//   0x34 SLOT_IO_CLUSTER    [7:0] SLR cluster selector (0..N_CLUSTERS-1)
//   0x38 REPLAY_FIFO_COUNT  [9:0]=count (0..512), [30]=overflow_err, [31]=full
//   0x3C REPLAY_PEEK_LO     latched head record [31:0]
//   0x40 REPLAY_PEEK_HI     latched head record [63:32]
//   0x44 REPLAY_POP         write any value to pop head record & advance peek
//   0x48 EPOCH_ID           [15:0] RW epoch_id tagged into replay records;
//                           [31:16] RO batch counter
//   0x4C REPLAY_FIFO_STATUS [9:0]=count, [10]=empty, [11]=full, [12]=ovf_err,
//                           [13]=admission_stall, [14]=peek_valid,
//                           [31:16]=total_pushed
//   0x50 CLUSTER_BUSY_MASK  [N_CLUSTERS-1:0] per-cluster busy flags
//   0x54 CLUSTER_FAULT_MASK [15:0] first 16 cluster sticky fault flags,
//                           [31:16]=512 (FIFO capacity)
// =============================================================================
`timescale 1ns/1ps

module replay_fifo_bram_512x64 (
    input  wire        clk,
    input  wire        we,
    input  wire [8:0]  waddr,
    input  wire [63:0] wdata,
    input  wire [8:0]  raddr,
    output reg  [63:0] rdata
);
    // Synchronous BRAM (reset-free output register for clean RAMB36E2 inference)
    (* ram_style = "block" *) reg [63:0] mem [0:511];
    always @(posedge clk) begin
        if (we) begin
            mem[waddr] <= wdata;
        end
        rdata <= mem[raddr];
    end
endmodule

module eml_f2_champion_axi_top #(
    parameter integer N_CLUSTERS = 3,
    parameter integer N_LANES    = 4,
    parameter integer PROG_DEPTH = 18346
) (
    input  wire        aclk,
    input  wire        aresetn,
    // AXI4-Lite Write Address Channel
    input  wire [7:0]  s_axi_awaddr,
    input  wire        s_axi_awvalid,
    output reg         s_axi_awready,
    // AXI4-Lite Write Data Channel
    input  wire [31:0] s_axi_wdata,
    input  wire [3:0]  s_axi_wstrb,
    input  wire        s_axi_wvalid,
    output reg         s_axi_wready,
    // AXI4-Lite Write Response Channel
    output reg  [1:0]  s_axi_bresp,
    output reg         s_axi_bvalid,
    input  wire        s_axi_bready,
    // AXI4-Lite Read Address Channel
    input  wire [7:0]  s_axi_araddr,
    input  wire        s_axi_arvalid,
    output reg         s_axi_arready,
    // AXI4-Lite Read Data Channel
    output reg  [31:0] s_axi_rdata,
    output reg  [1:0]  s_axi_rresp,
    output reg         s_axi_rvalid,
    input  wire        s_axi_rready
);
    localparam integer FIFO_DEPTH = 512;
    localparam integer MAX_BATCH_RECORDS = (N_CLUSTERS * N_LANES * 16);

    // -------------------------------------------------------------------------
    // Central SLR1 Control / Configuration Registers
    // -------------------------------------------------------------------------
    reg        soft_rst_r;
    reg        start_req_r;
    reg        replay_clear_r;
    reg        broadcast_prog_r;
    reg [14:0] prog_len_r;
    reg [14:0] instr_addr_r;
    reg [31:0] instr_hi_r;
    reg        instr_we_r;
    reg [26:0] instr_wdata_r;
    reg [7:0]  slot_lane_r;
    reg [8:0]  slot_addr_r;
    reg [3:0]  slot_ctx_r;
    reg [7:0]  slot_cluster_r;
    reg        slot_we_r;
    reg [31:0] slot_wdata_r;
    reg [15:0] epoch_id_r, active_epoch;
    reg [15:0] batch_count_r;
    reg        replay_pop_req_r;

    wire core_rst = (~aresetn) | soft_rst_r;

    // -------------------------------------------------------------------------
    // E7 Replay FIFO (512 x 64-bit synchronous BRAM) + Coherent Peek Latch
    // -------------------------------------------------------------------------
    reg [8:0]  fifo_wr_ptr;
    reg [8:0]  fifo_rd_ptr;
    reg [9:0]  fifo_count;
    reg        replay_overflow_err_r;
    reg [15:0] replay_total_pushed_r;

    wire       fifo_empty = (fifo_count == 10'd0);
    wire       fifo_full  = (fifo_count == FIFO_DEPTH[9:0]);
    wire [9:0] fifo_free  = FIFO_DEPTH[9:0] - fifo_count;
    // Admission backpressure: refuse start if FIFO cannot absorb a full batch
    // Oversized batches start with an empty FIFO; each grant reserves one cluster.
    wire [9:0] min_needed = (MAX_BATCH_RECORDS < FIFO_DEPTH) ?
                            MAX_BATCH_RECORDS[9:0] : FIFO_DEPTH[9:0];
    wire       replay_admission_stall = fifo_full || (fifo_free < min_needed);

    // Coherent head peek registers (frozen until explicit REPLAY_POP)
    reg [63:0] peek_word_r;
    reg        peek_valid_r;
    reg        peek_prefetch_d; // 1-cycle BRAM read latency tracker

    // Collector-to-FIFO push signals
    wire        fifo_push_req;
    wire [63:0] fifo_push_data;
    wire        fifo_do_push = fifo_push_req && !fifo_full;
    wire        fifo_do_pop  = replay_pop_req_r && !fifo_empty;

    wire [8:0]  bram_raddr = fifo_do_pop ? (fifo_rd_ptr + 9'd1) : fifo_rd_ptr;
    wire [63:0] bram_rdata;

    replay_fifo_bram_512x64 u_replay_bram (
        .clk   (aclk),
        .we    (fifo_do_push),
        .waddr (fifo_wr_ptr),
        .wdata (fifo_push_data),
        .raddr (bram_raddr),
        .rdata (bram_rdata)
    );

    // Track whether a newly pushed entry into an empty FIFO should bypass BRAM
    reg        bypass_peek_r;
    reg [63:0] bypass_word_r;

    always @(posedge aclk) begin
        if (core_rst || replay_clear_r) begin
            fifo_wr_ptr           <= 9'd0;
            fifo_rd_ptr           <= 9'd0;
            fifo_count            <= 10'd0;
            replay_overflow_err_r <= 1'b0;
            replay_total_pushed_r <= 16'd0;
            peek_word_r           <= 64'd0;
            peek_valid_r          <= 1'b0;
            peek_prefetch_d       <= 1'b0;
            bypass_peek_r         <= 1'b0;
            bypass_word_r         <= 64'd0;
        end else begin
            peek_prefetch_d <= 1'b0;
            bypass_peek_r   <= 1'b0;

            if (fifo_push_req && fifo_full) begin
                replay_overflow_err_r <= 1'b1;
            end

            if (fifo_do_push) begin
                fifo_wr_ptr           <= fifo_wr_ptr + 9'd1;
                replay_total_pushed_r <= replay_total_pushed_r + 16'd1;
            end
            if (fifo_do_pop) begin
                fifo_rd_ptr <= fifo_rd_ptr + 9'd1;
            end

            case ({fifo_do_push, fifo_do_pop})
                2'b10: fifo_count <= fifo_count + 10'd1;
                2'b01: fifo_count <= fifo_count - 10'd1;
                default: fifo_count <= fifo_count;
            endcase

            // Coherent peek latch management:
            // 1. On explicit POP: invalidate peek and trigger BRAM prefetch of new head
            if (fifo_do_pop) begin
                if ((fifo_count == 10'd1) && !fifo_do_push) begin
                    // FIFO becoming empty
                    peek_valid_r <= 1'b0;
                    peek_word_r  <= 64'd0;
                end else if ((fifo_count == 10'd1) && fifo_do_push) begin
                    // Simultaneous pop of last item + push of new item -> bypass
                    peek_valid_r <= 1'b1;
                    peek_word_r  <= fifo_push_data;
                end else begin
                    // More items remain in BRAM; bram_raddr already points to rd_ptr+1
                    peek_valid_r    <= 1'b0;
                    peek_prefetch_d <= 1'b1;
                end
            end else if (fifo_do_push && fifo_empty) begin
                // Push into empty FIFO -> latch directly into coherent peek registers
                peek_valid_r <= 1'b1;
                peek_word_r  <= fifo_push_data;
            end else if (peek_prefetch_d) begin
                peek_valid_r <= 1'b1;
                peek_word_r  <= bram_rdata;
            end
        end
    end

    // -------------------------------------------------------------------------
    // Batch Execution & Deterministic Per-SLR Replay Drain Controller
    // -------------------------------------------------------------------------
    localparam [2:0] ST_IDLE         = 3'd0;
    localparam [2:0] ST_LAUNCH_WAIT  = 3'd1;
    localparam [2:0] ST_COMPUTE      = 3'd2;
    localparam [2:0] ST_DRAIN_GRANT  = 3'd3;
    localparam [2:0] ST_DRAIN_WAIT   = 3'd4;

    reg [2:0]  batch_state;
    reg [3:0]  launch_cnt;
    reg [7:0]  drain_cluster_idx;
    reg [N_CLUSTERS-1:0] drain_start_vec;
    reg        start_broadcast_r;
    reg        done_sticky_r;
    reg [63:0] cycle_count_r;
    reg [N_CLUSTERS-1:0] cluster_fault_sticky_r;
    reg        gate0_sticky_r;
    reg        ovf_unf_sticky_r;

    wire [N_CLUSTERS-1:0] sll_rev_busy;
    wire [N_CLUSTERS-1:0] sll_rev_drain_done;
    wire [31:0]           sll_rev_hostout [0:N_CLUSTERS-1];
    wire [2:0]            sll_rev_sticky  [0:N_CLUSTERS-1];
    wire [N_CLUSTERS-1:0] sll_rev_rep_valid;
    wire [29:0]           sll_rev_rep_pay [0:N_CLUSTERS-1]; // {ctx[3:0], lane[7:0], flags[2:0], pc[14:0]}

    wire any_cluster_busy = |sll_rev_busy;
    wire top_busy         = (batch_state != ST_IDLE) || any_cluster_busy;

    // Replay push mux from the currently draining cluster (zero contention)
    wire        cur_rep_valid = (batch_state == ST_DRAIN_WAIT) ?
                                sll_rev_rep_valid[drain_cluster_idx] : 1'b0;
    wire [29:0] cur_rep_pay   = sll_rev_rep_pay[drain_cluster_idx];
    wire [3:0]  cur_rep_ctx   = cur_rep_pay[29:26];
    wire [7:0]  cur_rep_lane  = cur_rep_pay[25:18];
    wire [2:0]  cur_rep_flags = cur_rep_pay[17:15];
    wire [14:0] cur_rep_pc    = cur_rep_pay[14:0];

    assign fifo_push_req  = cur_rep_valid;
    assign fifo_push_data = {
        active_epoch,               // [63:48] 16 bits
        drain_cluster_idx,        // [47:40] 8 bits
        4'd0, cur_rep_ctx,        // [39:32] 8 bits
        cur_rep_lane,             // [31:24] 8 bits
        cur_rep_flags,            // [23:21] 3 bits ({underflow, overflow, gate0})
        6'd0,                     // [20:15] 6 bits
        cur_rep_pc                // [14:0]  15 bits
    };

    integer ci;
    always @(posedge aclk) begin
        if (core_rst) begin
            batch_state            <= ST_IDLE;
            launch_cnt             <= 4'd0;
            drain_cluster_idx      <= 8'd0;
            drain_start_vec        <= {N_CLUSTERS{1'b0}};
            start_broadcast_r      <= 1'b0;
            done_sticky_r          <= 1'b0;
            cycle_count_r          <= 64'd0;
            batch_count_r          <= 16'd0;
            active_epoch           <= 16'd0;
            cluster_fault_sticky_r <= {N_CLUSTERS{1'b0}};
            gate0_sticky_r         <= 1'b0;
            ovf_unf_sticky_r       <= 1'b0;
        end else begin
            start_broadcast_r <= 1'b0;
            drain_start_vec   <= {N_CLUSTERS{1'b0}};

            if (batch_state != ST_IDLE) begin
                cycle_count_r <= cycle_count_r + 64'd1;
            end

            // Accumulate sticky fault flags from all clusters
            if (batch_state == ST_COMPUTE) for (ci = 0; ci < N_CLUSTERS; ci = ci + 1) begin
                if (|sll_rev_sticky[ci]) begin
                    cluster_fault_sticky_r[ci] <= 1'b1;
                end
                if (sll_rev_sticky[ci][0]) begin
                    gate0_sticky_r <= 1'b1;
                end
                if (sll_rev_sticky[ci][1] || sll_rev_sticky[ci][2]) begin
                    ovf_unf_sticky_r <= 1'b1;
                end
            end

            case (batch_state)
                ST_IDLE: begin
                    if (start_req_r && !any_cluster_busy && !replay_admission_stall && (prog_len_r != 15'd0)) begin
                        start_broadcast_r      <= 1'b1;
                        active_epoch           <= epoch_id_r;
                        done_sticky_r          <= 1'b0;
                        cycle_count_r          <= 64'd0;
                        batch_count_r          <= batch_count_r + 16'd1;
                        cluster_fault_sticky_r <= {N_CLUSTERS{1'b0}};
                        gate0_sticky_r         <= 1'b0;
                        ovf_unf_sticky_r       <= 1'b0;
                        launch_cnt             <= 4'd0;
                        batch_state            <= ST_LAUNCH_WAIT;
                    end
                end

                ST_LAUNCH_WAIT: begin
                    // Wait 6 cycles for start pulse to cross 2-stage forward SLL,
                    // assert cluster busy, and return across 2-stage reverse SLL.
                    if (launch_cnt == 4'd6) begin
                        batch_state <= ST_COMPUTE;
                    end else begin
                        launch_cnt <= launch_cnt + 4'd1;
                    end
                end

                ST_COMPUTE: begin
                    if (!any_cluster_busy) begin
                        drain_cluster_idx <= 8'd0;
                        batch_state       <= ST_DRAIN_GRANT;
                    end
                end

                ST_DRAIN_GRANT: if (fifo_free >= (N_LANES << 4)) begin
                    drain_start_vec[drain_cluster_idx] <= 1'b1;
                    batch_state                        <= ST_DRAIN_WAIT;
                end

                ST_DRAIN_WAIT: begin
                    if (sll_rev_drain_done[drain_cluster_idx]) begin
                        if (drain_cluster_idx + 8'd1 == N_CLUSTERS[7:0]) begin
                            done_sticky_r <= 1'b1;
                            batch_state   <= ST_IDLE;
                        end else begin
                            drain_cluster_idx <= drain_cluster_idx + 8'd1;
                            batch_state       <= ST_DRAIN_GRANT;
                        end
                    end
                end

                default: batch_state <= ST_IDLE;
            endcase
        end
    end

    // -------------------------------------------------------------------------
    // E5: N_CLUSTERS SLR Clusters with 2-Stage Registered Laguna SLL Slices
    //     on BOTH Forward (SLR1 -> SLR_c) and Reverse (SLR_c -> SLR1) Buses
    // -------------------------------------------------------------------------
    genvar c;
    generate
        for (c = 0; c < N_CLUSTERS; c = c + 1) begin : slr_cluster
            // Forward SLL pipeline stages (SLR1 -> SLR_c)
            (* shreg_extract = "no" *) reg        fwd_s1_rst,   fwd_s2_rst;
            (* shreg_extract = "no" *) reg        fwd_s1_start, fwd_s2_start;
            (* shreg_extract = "no" *) reg        fwd_s1_drain, fwd_s2_drain;
            (* shreg_extract = "no" *) reg [14:0] fwd_s1_len,   fwd_s2_len;
            (* shreg_extract = "no" *) reg        fwd_s1_iw,    fwd_s2_iw;
            (* shreg_extract = "no" *) reg [14:0] fwd_s1_ia,    fwd_s2_ia;
            (* shreg_extract = "no" *) reg [26:0] fwd_s1_ins,   fwd_s2_ins;
            (* shreg_extract = "no" *) reg        fwd_s1_load,  fwd_s2_load;
            (* shreg_extract = "no" *) reg [7:0]  fwd_s1_lane,  fwd_s2_lane;
            (* shreg_extract = "no" *) reg [12:0] fwd_s1_haddr, fwd_s2_haddr;
            (* shreg_extract = "no" *) reg [31:0] fwd_s1_hdata, fwd_s2_hdata;

            wire iw_this   = instr_we_r && (broadcast_prog_r || (slot_cluster_r == c[7:0]));
            wire load_this = slot_we_r  && (slot_cluster_r == c[7:0]);

            always @(posedge aclk) begin
                // Stage 1 (SLR1 exit Laguna register)
                fwd_s1_rst   <= core_rst;
                fwd_s1_start <= start_broadcast_r;
                fwd_s1_drain <= drain_start_vec[c];
                fwd_s1_len   <= prog_len_r;
                fwd_s1_iw    <= iw_this;
                fwd_s1_ia    <= instr_addr_r;
                fwd_s1_ins   <= instr_wdata_r;
                fwd_s1_load  <= load_this;
                fwd_s1_lane  <= slot_lane_r;
                fwd_s1_haddr <= {slot_addr_r, slot_ctx_r};
                fwd_s1_hdata <= slot_wdata_r;

                // Stage 2 (SLR_c entry Laguna register)
                fwd_s2_rst   <= fwd_s1_rst;
                fwd_s2_start <= fwd_s1_start;
                fwd_s2_drain <= fwd_s1_drain;
                fwd_s2_len   <= fwd_s1_len;
                fwd_s2_iw    <= fwd_s1_iw;
                fwd_s2_ia    <= fwd_s1_ia;
                fwd_s2_ins   <= fwd_s1_ins;
                fwd_s2_load  <= fwd_s1_load;
                fwd_s2_lane  <= fwd_s1_lane;
                fwd_s2_haddr <= fwd_s1_haddr;
                fwd_s2_hdata <= fwd_s1_hdata;
            end

            wire        c_busy, c_compute_done, c_drain_busy, c_drain_done;
            wire [31:0] c_hostout;
            wire [2:0]  c_sticky;
            wire        c_rep_valid;
            wire [3:0]  c_rep_ctx;
            wire [7:0]  c_rep_lane;
            wire [2:0]  c_rep_flags;
            wire [14:0] c_rep_pc;

            champion_cluster_slr #(
                .N_LANES    (N_LANES),
                .PROG_DEPTH (PROG_DEPTH)
            ) u_cluster (
                .clk          (aclk),
                .reset        (fwd_s2_rst),
                .start        (fwd_s2_start),
                .length       (fwd_s2_len),
                .iw           (fwd_s2_iw),
                .ia           (fwd_s2_ia),
                .ins          (fwd_s2_ins),
                .load         (fwd_s2_load),
                .lane         (fwd_s2_lane),
                .hostaddr     (fwd_s2_haddr),
                .hostdata     (fwd_s2_hdata),
                .hostout      (c_hostout),
                .busy         (c_busy),
                .compute_done (c_compute_done),
                .sticky       (c_sticky),
                .drain_start  (fwd_s2_drain),
                .drain_busy   (c_drain_busy),
                .drain_done   (c_drain_done),
                .rep_valid    (c_rep_valid),
                .rep_ctx      (c_rep_ctx),
                .rep_lane     (c_rep_lane),
                .rep_flags    (c_rep_flags),
                .rep_first_pc (c_rep_pc)
            );

            // Reverse SLL pipeline stages (SLR_c -> SLR1)
            (* shreg_extract = "no" *) reg        rev_s1_busy,  rev_s2_busy;
            (* shreg_extract = "no" *) reg        rev_s1_ddone, rev_s2_ddone;
            (* shreg_extract = "no" *) reg [31:0] rev_s1_hout,  rev_s2_hout;
            (* shreg_extract = "no" *) reg [2:0]  rev_s1_stky,  rev_s2_stky;
            (* shreg_extract = "no" *) reg        rev_s1_rval,  rev_s2_rval;
            (* shreg_extract = "no" *) reg [29:0] rev_s1_rpay,  rev_s2_rpay;

            always @(posedge aclk) begin
                // Stage 1 (SLR_c exit Laguna register)
                rev_s1_busy  <= c_busy;
                rev_s1_ddone <= c_drain_done;
                rev_s1_hout  <= c_hostout;
                rev_s1_stky  <= c_sticky;
                rev_s1_rval  <= c_rep_valid;
                rev_s1_rpay  <= {c_rep_ctx, c_rep_lane, c_rep_flags, c_rep_pc};

                // Stage 2 (SLR1 entry Laguna register)
                rev_s2_busy  <= rev_s1_busy;
                rev_s2_ddone <= rev_s1_ddone;
                rev_s2_hout  <= rev_s1_hout;
                rev_s2_stky  <= rev_s1_stky;
                rev_s2_rval  <= rev_s1_rval;
                rev_s2_rpay  <= rev_s1_rpay;
            end

            assign sll_rev_busy[c]       = rev_s2_busy;
            assign sll_rev_drain_done[c] = rev_s2_ddone;
            assign sll_rev_hostout[c]    = rev_s2_hout;
            assign sll_rev_sticky[c]     = rev_s2_stky;
            assign sll_rev_rep_valid[c]  = rev_s2_rval;
            assign sll_rev_rep_pay[c]    = rev_s2_rpay;
        end
    endgenerate

    // -------------------------------------------------------------------------
    // AXI4-Lite Write FSM (accepts simultaneous or staggered AW + W)
    // -------------------------------------------------------------------------
    reg       rd_pending;
    reg [5:0] rd_addr_latched;
    reg [3:0] rd_wait_cnt;
    wire slot_read = (rd_pending && rd_addr_latched == 6'h0b) ||
                     (s_axi_arvalid && s_axi_arready && s_axi_araddr[7:2] == 6'h0b);
    reg [3:0] strb_latched;
    reg        aw_seen, w_seen;
    reg [7:0]  aw_latched;
    reg [31:0] w_latched;

    wire        do_write = (aw_seen || (s_axi_awvalid && s_axi_awready)) &&
                           (w_seen  || (s_axi_wvalid  && s_axi_wready));
    wire [7:0]  wr_addr  = aw_seen ? aw_latched : s_axi_awaddr;
    wire [31:0] wr_data  = w_seen  ? w_latched  : s_axi_wdata;

    wire [3:0] strb = w_seen ? strb_latched : s_axi_wstrb;
    wire [31:0] mask = {{8{strb[3]}}, {8{strb[2]}}, {8{strb[1]}}, {8{strb[0]}}};
    wire invalid_start = top_busy || replay_admission_stall ||
                         prog_len_r == 0 || prog_len_r > PROG_DEPTH;

    always @(posedge aclk) begin
        if (!aresetn) begin
            s_axi_awready    <= 1'b1;
            s_axi_wready     <= 1'b1;
            s_axi_bvalid     <= 1'b0;
            s_axi_bresp      <= 2'b00;
            aw_seen          <= 1'b0;
            w_seen           <= 1'b0;
            aw_latched       <= 8'd0;
            w_latched        <= 32'd0;
            soft_rst_r       <= 1'b0;
            start_req_r      <= 1'b0;
            replay_clear_r   <= 1'b0;
            broadcast_prog_r <= 1'b1;
            prog_len_r       <= 15'd0;
            instr_addr_r     <= 15'd0;
            instr_hi_r       <= 32'd0;
            instr_we_r       <= 1'b0;
            instr_wdata_r    <= 27'd0;
            slot_lane_r      <= 8'd0;
            slot_addr_r      <= 9'd0;
            slot_ctx_r       <= 4'd0;
            slot_cluster_r   <= 8'd0;
            slot_we_r        <= 1'b0;
            slot_wdata_r     <= 32'd0;
            epoch_id_r       <= 16'd0;
            replay_pop_req_r <= 1'b0;
        end else begin
            // Clear 1-cycle strobes
            start_req_r      <= 1'b0;
            replay_clear_r   <= 1'b0;
            instr_we_r       <= 1'b0;
            slot_we_r        <= 1'b0;
            replay_pop_req_r <= 1'b0;

            // Auto-increment addresses one cycle after write strobe commits
            if (instr_we_r) begin
                instr_addr_r <= instr_addr_r + 15'd1;
            end
            if (slot_we_r) begin
                slot_addr_r <= slot_addr_r + 9'd1;
            end

            if (s_axi_bvalid && s_axi_bready) begin
                s_axi_bvalid  <= 1'b0;
                s_axi_awready <= 1'b1;
                s_axi_wready  <= 1'b1;
            end

            if (s_axi_awvalid && s_axi_awready) begin
                aw_seen       <= 1'b1;
                aw_latched    <= s_axi_awaddr;
                s_axi_awready <= 1'b0;
            end
            if (s_axi_wvalid && s_axi_wready) begin
                w_seen       <= 1'b1;
                w_latched    <= s_axi_wdata;
                strb_latched <= s_axi_wstrb;
                s_axi_wready <= 1'b0;
            end

            if (do_write && !s_axi_bvalid && !slot_read) begin
                aw_seen      <= 1'b0;
                w_seen       <= 1'b0;
                s_axi_bvalid <= 1'b1;
                s_axi_bresp  <= 2'b00; // OKAY

                if (|strb) case (wr_addr[7:2])
                    6'h00: if (strb[0]) begin // 0x00 CTRL
                        if ((wr_data[0] && (invalid_start || wr_data[2:1] != 0 || soft_rst_r)) ||
                            (wr_data[2] && top_busy)) s_axi_bresp <= 2'b10;
                        else begin
                            start_req_r      <= wr_data[0];
                            soft_rst_r       <= wr_data[1];
                            replay_clear_r   <= wr_data[2];
                            broadcast_prog_r <= wr_data[3];
                        end
                    end
                    6'h04: prog_len_r     <= (prog_len_r & ~mask) | (wr_data & mask); // 0x10 PROG_LEN
                    6'h05: instr_addr_r   <= (instr_addr_r & ~mask) | (wr_data & mask); // 0x14 INSTR_LOAD_ADDR
                    6'h06: instr_hi_r     <= (instr_hi_r & ~mask) | (wr_data & mask);       // 0x18 INSTR_LOAD_HI
                    6'h07: begin                            // 0x1C INSTR_LOAD_LO
                        if (strb != 4'hf || top_busy || instr_addr_r >= PROG_DEPTH) s_axi_bresp <= 2'b10;
                        else begin
                            instr_wdata_r <= wr_data[26:0];
                            instr_we_r    <= 1'b1;
                        end
                    end
                    6'h08: slot_lane_r    <= (slot_lane_r & ~mask) | (wr_data & mask);  // 0x20 SLOT_IO_LANE
                    6'h09: slot_addr_r    <= (slot_addr_r & ~mask) | (wr_data & mask);  // 0x24 SLOT_IO_ADDR
                    6'h0A: begin                            // 0x28 SLOT_IO_WDATA
                        if (strb != 4'hf || top_busy || slot_lane_r >= N_LANES || slot_cluster_r >= N_CLUSTERS || slot_addr_r >= 336) s_axi_bresp <= 2'b10;
                        else begin
                            slot_wdata_r <= wr_data;
                            slot_we_r    <= 1'b1;
                        end
                    end
                    6'h0C: slot_ctx_r     <= (slot_ctx_r & ~mask) | (wr_data & mask);  // 0x30 SLOT_IO_CTX
                    6'h0D: slot_cluster_r <= (slot_cluster_r & ~mask) | (wr_data & mask);  // 0x34 SLOT_IO_CLUSTER
                    6'h11: replay_pop_req_r <= 1'b1;        // 0x44 REPLAY_POP
                    6'h12: epoch_id_r     <= (epoch_id_r & ~mask) | (wr_data & mask); // 0x48 EPOCH_ID
                    default: begin end
                endcase
            end
        end
    end

    // -------------------------------------------------------------------------
    // AXI4-Lite Read FSM (with automatic SLL round-trip wait on 0x2C readback
    // and coherent peek prefetch wait on 0x3C/0x40)
    // -------------------------------------------------------------------------


    wire [31:0] selected_hostout = (slot_cluster_r < N_CLUSTERS[7:0]) ?
                                   sll_rev_hostout[slot_cluster_r] : 32'd0;

    wire [31:0] status_word = {
        8'h21,                    // [31:24] v2.1 capability ID
        N_CLUSTERS[7:0],          // [23:16]
        N_LANES[7:0],             // [15:8]
        replay_admission_stall,   // [7]
        replay_overflow_err_r,    // [6]
        fifo_full,                // [5]
        ~fifo_empty,              // [4]
        ovf_unf_sticky_r,         // [3]
        gate0_sticky_r,           // [2]
        done_sticky_r,            // [1]
        top_busy                  // [0]
    };

    wire [31:0] cluster_busy_ext  = {{(32-N_CLUSTERS){1'b0}}, sll_rev_busy};
    wire [15:0] low_cluster_faults = cluster_fault_sticky_r;
    wire [31:0] cluster_fault_ext = {FIFO_DEPTH[15:0], low_cluster_faults};

    always @(posedge aclk) begin
        if (!aresetn) begin
            s_axi_arready   <= 1'b1;
            s_axi_rvalid    <= 1'b0;
            s_axi_rresp     <= 2'b00;
            s_axi_rdata     <= 32'd0;
            rd_pending      <= 1'b0;
            rd_addr_latched <= 6'd0;
            rd_wait_cnt     <= 4'd0;
        end else begin
            if (s_axi_rvalid && s_axi_rready) begin
                s_axi_rvalid  <= 1'b0;
                s_axi_arready <= 1'b1;
            end else if (s_axi_arvalid && s_axi_arready) begin
                s_axi_arready   <= 1'b0;
                rd_addr_latched <= s_axi_araddr[7:2];
                // 0x2C (SLOT_IO_RDATA) returns SLVERR while top_busy, or waits 8
                // cycles for 2-stage fwd SLL + slotbank URAM + OREG + hostout_r + 2-stage rev SLL.
                // 0x3C/0x40 wait 2 cycles if a POP prefetch is in flight.
                if (s_axi_araddr[7:2] == 6'h0B && top_busy) begin
                    rd_pending   <= 1'b0;
                    s_axi_rvalid <= 1'b1;
                    s_axi_rresp  <= 2'b10; // SLVERR while compute/drain busy
                    s_axi_rdata  <= 32'd0;
                end else if (s_axi_araddr[7:2] == 6'h0B) begin
                    rd_pending  <= 1'b1;
                    rd_wait_cnt <= 4'd8;
                end else if ((s_axi_araddr[7:2] == 6'h0F || s_axi_araddr[7:2] == 6'h10) &&
                             (peek_prefetch_d || replay_pop_req_r)) begin
                    rd_pending  <= 1'b1;
                    rd_wait_cnt <= 4'd2;
                end else begin
                    rd_pending   <= 1'b0;
                    s_axi_rvalid <= 1'b1;
                    s_axi_rresp  <= 2'b00;
                    case (s_axi_araddr[7:2])
                        6'h00: s_axi_rdata <= {28'd0, broadcast_prog_r, 1'b0, soft_rst_r, 1'b0};
                        6'h01: s_axi_rdata <= status_word;
                        6'h02: s_axi_rdata <= cycle_count_r[31:0];
                        6'h03: s_axi_rdata <= cycle_count_r[63:32];
                        6'h04: s_axi_rdata <= {17'd0, prog_len_r};
                        6'h05: s_axi_rdata <= {17'd0, instr_addr_r};
                        6'h06: s_axi_rdata <= instr_hi_r;
                        6'h08: s_axi_rdata <= {24'd0, slot_lane_r};
                        6'h09: s_axi_rdata <= {23'd0, slot_addr_r};
                        6'h0C: s_axi_rdata <= {28'd0, slot_ctx_r};
                        6'h0D: s_axi_rdata <= {24'd0, slot_cluster_r};
                        6'h0E: s_axi_rdata <= {fifo_full, replay_overflow_err_r, 20'd0, fifo_count};
                        6'h0F: s_axi_rdata <= peek_valid_r ? peek_word_r[31:0]  : 32'd0;
                        6'h10: s_axi_rdata <= peek_valid_r ? peek_word_r[63:32] : 32'd0;
                        6'h12: s_axi_rdata <= {batch_count_r, epoch_id_r};
                        6'h13: s_axi_rdata <= {replay_total_pushed_r, 1'b0, peek_valid_r,
                                               replay_admission_stall, replay_overflow_err_r,
                                               fifo_full, fifo_empty, fifo_count};
                        6'h14: s_axi_rdata <= cluster_busy_ext;
                        6'h15: s_axi_rdata <= cluster_fault_ext;
                        6'h16: s_axi_rdata <= cluster_fault_sticky_r; // extended fault mask
                        default: s_axi_rdata <= 32'd0;
                    endcase
                end
            end else if (rd_pending) begin
                if (rd_wait_cnt == 4'd0) begin
                    rd_pending   <= 1'b0;
                    s_axi_rvalid <= 1'b1;
                    s_axi_rresp  <= 2'b00;
                    case (rd_addr_latched)
                        6'h0B: s_axi_rdata <= selected_hostout;
                        6'h0F: s_axi_rdata <= peek_valid_r ? peek_word_r[31:0]  : 32'd0;
                        6'h10: s_axi_rdata <= peek_valid_r ? peek_word_r[63:32] : 32'd0;
                        default: s_axi_rdata <= 32'd0;
                    endcase
                end else begin
                    rd_wait_cnt <= rd_wait_cnt - 4'd1;
                end
            end
        end
    end
endmodule
