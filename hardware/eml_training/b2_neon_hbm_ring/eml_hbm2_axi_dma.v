// =============================================================================
// eml_hbm2_axi_dma.v -- SLR0-Anchored 256-bit AXI4 HBM2 Burst Master DMA
//
// Features:
//   - 256-bit data bus (32 bytes/beat = 8 x 32-bit EML words per beat)
//   - Independent Read (AR/R) and Write (AW/W/B) burst engines
//   - Strict AXI4 4 KB (4096-byte) page-boundary splitter:
//       beats_to_4kb = 128 - addr[11:5]
//       burst_beats  = min(rem_beats, beats_to_4kb, MAX_BURST_BEATS)
//     Mathematically guarantees 0 AXI4 4 KB boundary crossings for ANY
//     32-byte-aligned base address and transfer length.
//   - Full backpressure support on ARREADY, RVALID, AWREADY, WREADY, BVALID.
//   - Hard Invariant: 0 hardware multipliers (`*`), 0 DSP48E2 primitives.
// =============================================================================
`timescale 1ns/1ps

module eml_hbm2_axi_dma #(
    parameter integer MAX_BURST_BEATS = 16
) (
    input  wire         clk,
    input  wire         rst,

    // Read command interface
    input  wire         rd_cmd_valid,
    output wire         rd_cmd_ready,
    input  wire [33:0]  rd_cmd_addr,   // 32-byte aligned HBM2 byte address
    input  wire [15:0]  rd_cmd_beats,  // total 32-byte beats to read (>= 1)
    output reg          rd_done, rd_error,

    // Read data stream out
    output wire         rd_stream_valid,
    input  wire         rd_stream_ready,
    output wire [255:0] rd_stream_data,
    output wire         rd_stream_last,

    // Write command interface
    input  wire         wr_cmd_valid,
    output wire         wr_cmd_ready,
    input  wire [33:0]  wr_cmd_addr,   // 32-byte aligned HBM2 byte address
    input  wire [15:0]  wr_cmd_beats,  // total 32-byte beats to write (>= 1)
    output reg          wr_done, wr_error,

    // Write data stream in
    input  wire         wr_stream_valid,
    output wire         wr_stream_ready,
    input  wire [255:0] wr_stream_data,

    // AXI4 Read Address Channel
    output reg  [33:0]  m_axi_araddr,
    output reg  [7:0]   m_axi_arlen,
    output wire [2:0]   m_axi_arsize,
    output wire [1:0]   m_axi_arburst,
    output reg          m_axi_arvalid,
    input  wire         m_axi_arready,

    // AXI4 Read Data Channel
    input  wire [255:0] m_axi_rdata,
    input  wire [1:0]   m_axi_rresp,
    input  wire         m_axi_rlast,
    input  wire         m_axi_rvalid,
    output wire         m_axi_rready,

    // AXI4 Write Address Channel
    output reg  [33:0]  m_axi_awaddr,
    output reg  [7:0]   m_axi_awlen,
    output wire [2:0]   m_axi_awsize,
    output wire [1:0]   m_axi_awburst,
    output reg          m_axi_awvalid,
    input  wire         m_axi_awready,

    // AXI4 Write Data Channel
    output wire [255:0] m_axi_wdata,
    output wire [31:0]  m_axi_wstrb,
    output wire         m_axi_wlast,
    output wire         m_axi_wvalid,
    input  wire         m_axi_wready,

    // AXI4 Write Response Channel
    input  wire [1:0]   m_axi_bresp,
    input  wire         m_axi_bvalid,
    output reg          m_axi_bready
);
    // 32 bytes/beat = 2^5 -> AWSIZE/ARSIZE = 3'b101, INCR = 2'b01
    assign m_axi_arsize  = 3'b101;
    assign m_axi_arburst = 2'b01;
    assign m_axi_awsize  = 3'b101;
    assign m_axi_awburst = 2'b01;
    assign m_axi_wstrb   = 32'hFFFF_FFFF;

    // -------------------------------------------------------------------------
    // Read Engine FSM (4 KB boundary-safe INCR bursts)
    // -------------------------------------------------------------------------
    localparam [1:0] RD_IDLE   = 2'd0;
    localparam [1:0] RD_ISSUE  = 2'd1;
    localparam [1:0] RD_ARWAIT = 2'd2;
    localparam [1:0] RD_DATA   = 2'd3;

    localparam RD_DRAIN=3'd4;
    reg [2:0] rd_state;
    reg [33:0] rd_cur_addr;
    reg [15:0] rd_rem_beats;
    reg [7:0]  rd_burst_rem;

    wire [7:0]  rd_to_4kb   = 8'd128 - {1'b0, rd_cur_addr[11:5]};
    wire [15:0] rd_cap_max  = (rd_rem_beats > MAX_BURST_BEATS[15:0]) ?
                              MAX_BURST_BEATS[15:0] : rd_rem_beats;
    wire [7:0]  rd_nb       = (rd_cap_max > {8'd0, rd_to_4kb}) ?
                              rd_to_4kb : rd_cap_max[7:0];

    wire [34:0] rd_end={1'b0,rd_cmd_addr}+{14'd0,rd_cmd_beats,5'd0};
    assign rd_cmd_ready    = (rd_state == RD_IDLE);
    assign rd_stream_valid = (rd_state == RD_DATA) && m_axi_rvalid;
    assign rd_stream_data  = m_axi_rdata;
    assign rd_stream_last  = (rd_state == RD_DATA) && (rd_rem_beats == 16'd1);
    assign m_axi_rready    = (rd_state == RD_DRAIN) || ((rd_state == RD_DATA) && rd_stream_ready);

    always @(posedge clk) begin
        rd_error <= 0;
        if (rst) begin
            rd_state      <= RD_IDLE;
            rd_cur_addr   <= 32'd0;
            rd_rem_beats  <= 16'd0;
            rd_burst_rem  <= 8'd0;
            rd_done       <= 1'b0;
            m_axi_araddr  <= 32'd0;
            m_axi_arlen   <= 8'd0;
            m_axi_arvalid <= 1'b0;
        end else begin
            rd_done <= 1'b0;

            case (rd_state)
                RD_IDLE: begin
                    if (rd_cmd_valid && (rd_cmd_beats==0 || |rd_cmd_addr[4:0] || rd_end > (35'd1<<34))) begin
                        rd_error<=1; rd_done<=1;
                    end else if (rd_cmd_valid) begin
                        rd_cur_addr  <= {rd_cmd_addr[33:5], 5'd0};
                        rd_rem_beats <= rd_cmd_beats;
                        rd_state     <= RD_ISSUE;
                    end
                end

                RD_ISSUE: begin
                    m_axi_araddr  <= rd_cur_addr;
                    m_axi_arlen   <= rd_nb - 8'd1;
                    m_axi_arvalid <= 1'b1;
                    rd_burst_rem  <= rd_nb;
                    rd_state      <= RD_ARWAIT;
                end

                RD_ARWAIT: begin
                    if (m_axi_arvalid && m_axi_arready) begin
                        m_axi_arvalid <= 1'b0;
                        rd_cur_addr   <= rd_cur_addr + {19'd0, rd_burst_rem, 5'd0};
                        rd_state      <= RD_DATA;
                    end
                end

                RD_DATA: begin
                    if (m_axi_rvalid && m_axi_rready) begin
                        rd_rem_beats <= rd_rem_beats - 16'd1;
                        if (m_axi_rresp!=0) rd_error<=1;
                        if (m_axi_rlast != (rd_burst_rem==1)) begin
                            rd_error<=1;
                            if(m_axi_rlast) begin rd_state<=RD_IDLE; rd_done<=1; end
                            else rd_state<=RD_DRAIN;
                        end else if (rd_burst_rem == 8'd1) begin
                            if (rd_rem_beats == 16'd1) begin
                                rd_done  <= 1'b1;
                                rd_state <= RD_IDLE;
                            end else begin
                                rd_state <= RD_ISSUE;
                            end
                        end else begin
                            rd_burst_rem <= rd_burst_rem - 8'd1;
                        end
                    end
                end

                RD_DRAIN: if(m_axi_rvalid && m_axi_rlast) begin rd_done<=1;rd_state<=RD_IDLE;end
                default: rd_state <= RD_IDLE;
            endcase
        end
    end

    // -------------------------------------------------------------------------
    // Write Engine FSM (4 KB boundary-safe INCR bursts)
    // -------------------------------------------------------------------------
    localparam [2:0] WR_IDLE   = 3'd0;
    localparam [2:0] WR_ISSUE  = 3'd1;
    localparam [2:0] WR_AWWAIT = 3'd2;
    localparam [2:0] WR_DATA   = 3'd3;
    localparam [2:0] WR_BWAIT  = 3'd4;

    reg [2:0]  wr_state;
    reg [33:0] wr_cur_addr;
    reg [15:0] wr_rem_beats;
    reg [7:0]  wr_burst_rem;

    wire [7:0]  wr_to_4kb   = 8'd128 - {1'b0, wr_cur_addr[11:5]};
    wire [15:0] wr_cap_max  = (wr_rem_beats > MAX_BURST_BEATS[15:0]) ?
                              MAX_BURST_BEATS[15:0] : wr_rem_beats;
    wire [7:0]  wr_nb       = (wr_cap_max > {8'd0, wr_to_4kb}) ?
                              wr_to_4kb : wr_cap_max[7:0];

    wire [34:0] wr_end={1'b0,wr_cmd_addr}+{14'd0,wr_cmd_beats,5'd0};
    assign wr_cmd_ready    = (wr_state == WR_IDLE);
    assign m_axi_wvalid    = (wr_state == WR_DATA) && wr_burst_rem!=0 && wr_stream_valid;
    assign m_axi_wdata     = wr_stream_data;
    assign m_axi_wlast     = (wr_state == WR_DATA) && (wr_burst_rem == 8'd1);
    assign wr_stream_ready = (wr_state == WR_DATA) && wr_burst_rem!=0 && m_axi_wready;

    always @(posedge clk) begin
        wr_error <= 0;
        if (rst) begin
            wr_state      <= WR_IDLE;
            wr_cur_addr   <= 32'd0;
            wr_rem_beats  <= 16'd0;
            wr_burst_rem  <= 8'd0;
            wr_done       <= 1'b0;
            m_axi_awaddr  <= 32'd0;
            m_axi_awlen   <= 8'd0;
            m_axi_awvalid <= 1'b0;
            m_axi_bready  <= 1'b0;
        end else begin
            wr_done <= 1'b0;

            case (wr_state)
                WR_IDLE: begin
                    if (wr_cmd_valid && (wr_cmd_beats==0 || |wr_cmd_addr[4:0] || wr_end > (35'd1<<34))) begin
                        wr_error<=1; wr_done<=1;
                    end else if (wr_cmd_valid) begin
                        wr_cur_addr  <= {wr_cmd_addr[33:5], 5'd0};
                        wr_rem_beats <= wr_cmd_beats;
                        wr_state     <= WR_ISSUE;
                    end
                end

                WR_ISSUE: begin
                    m_axi_awaddr  <= wr_cur_addr;
                    m_axi_awlen   <= wr_nb - 8'd1;
                    m_axi_awvalid <= 1'b1;
                    wr_burst_rem  <= wr_nb;
                    wr_cur_addr   <= wr_cur_addr + {19'd0,wr_nb,5'd0};
                    wr_state      <= WR_DATA;
                end

                WR_DATA: begin
                    // The subordinate may wait for WVALID before accepting AW.
                    if (m_axi_awvalid && m_axi_awready) m_axi_awvalid<=0;
                    if (m_axi_wvalid && m_axi_wready) begin
                        wr_rem_beats<=wr_rem_beats-1'b1;
                        wr_burst_rem<=wr_burst_rem-1'b1;
                    end
                    if ((!m_axi_awvalid || m_axi_awready) &&
                        (wr_burst_rem==0 || (m_axi_wvalid && m_axi_wready && m_axi_wlast))) begin
                        m_axi_bready<=1;
                        wr_state<=WR_BWAIT;
                    end
                end

                WR_BWAIT: begin
                    if (m_axi_bvalid && m_axi_bready) begin
                        m_axi_bready <= 1'b0;
                        wr_error <= m_axi_bresp!=0;
                        if (wr_rem_beats == 16'd0) begin
                            wr_done  <= 1'b1;
                            wr_state <= WR_IDLE;
                        end else begin
                            wr_state <= WR_ISSUE;
                        end
                    end
                end

                default: wr_state <= WR_IDLE;
            endcase
        end
    end
endmodule
