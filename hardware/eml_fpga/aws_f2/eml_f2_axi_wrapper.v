// =============================================================================
// eml_f2_axi_wrapper.v -- 32-bit AXI4-Lite Slave Wrapper for AWS EC2 F2 (VU47P)
//
// Wraps `eml_neon_simd_cluster` (0 hardware multipliers, 0 DSP48E2) behind a
// standard 32-bit AXI4-Lite register map matching AWS F2 OCL BAR0 (`sh_cl_ocl_*`)
// and standalone Vivado OOC / xsim / CXXRTL verification.
//
// Register Map (byte offsets):
//   0x00 CTRL            [0]=start (pulse), [1]=soft_rst, [15:8]=syzygy_max_exp
//   0x04 STATUS          [0]=busy, [1]=done_sticky, [2]=gate0_trap, [3]=syzygy_fault, [15:8]=N_LANES
//   0x08 CYCLE_COUNT_LO  32-bit hardware cycle counter low
//   0x0C CYCLE_COUNT_HI  32-bit hardware cycle counter high
//   0x10 PROG_LEN        number of instructions in shared wavefront ROM
//   0x14 INSTR_LOAD_ADDR instruction write address (auto-increments on 0x1C write)
//   0x18 INSTR_LOAD_HI   upper instruction metadata (reserved)
//   0x1C INSTR_LOAD_LO   28-bit instruction word write trigger {barrier, dst, left, right}
//   0x20 SLOT_IO_LANE    active SIMD lane selector [5:0]
//   0x24 SLOT_IO_ADDR    active physical slot address [8:0] (auto-increments on 0x28 write)
//   0x28 SLOT_IO_WDATA   32-bit FL32 slot write trigger
//   0x2C SLOT_IO_RDATA   32-bit FL32 slot readback
// =============================================================================
`timescale 1ns/1ps

module eml_f2_axi_wrapper #(
    parameter integer N_LANES    = 4,
    parameter integer PROG_DEPTH = 2048,
    parameter integer PC_BITS    = 11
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
    // Internal control registers
    reg                soft_rst_r;
    reg                start_pulse_r;
    reg  [7:0]         syzygy_max_exp_r;
    reg                done_sticky_r;
    reg  [PC_BITS-1:0] prog_len_r;
    reg  [PC_BITS-1:0] instr_addr_r;
    reg  [31:0]        instr_hi_r;
    reg                instr_we_r;
    reg  [27:0]        instr_wdata_r;
    reg  [5:0]         slot_lane_r;
    reg  [8:0]         slot_addr_r;
    reg                slot_we_r;
    reg  [31:0]        slot_wdata_r;
    reg  [31:0]        cycle_hi_r;
    reg  [31:0]        prev_cycle_lo_r;

    // Core wires
    wire        core_rst = (~aresetn) | soft_rst_r;
    wire        core_busy;
    wire        core_done;
    wire [31:0] core_cycle_lo;
    wire        core_gate0_fault;
    wire        core_syzygy_fault;
    wire [31:0] core_slot_rdata;

    eml_neon_simd_cluster #(
        .N_LANES    (N_LANES),
        .PROG_DEPTH (PROG_DEPTH),
        .PC_BITS    (PC_BITS)
    ) u_core (
        .clk                 (aclk),
        .rst                 (core_rst),
        .instr_we            (instr_we_r),
        .instr_waddr         (instr_addr_r),
        .instr_wdata         (instr_wdata_r),
        .prog_len            (prog_len_r),
        .slot_we             (slot_we_r),
        .lane_sel            (slot_lane_r),
        .host_slot_addr      (slot_addr_r),
        .host_slot_wdata     (slot_wdata_r),
        .host_slot_rdata     (core_slot_rdata),
        .start               (start_pulse_r),
        .syzygy_max_exp      (syzygy_max_exp_r),
        .busy                (core_busy),
        .done                (core_done),
        .cycle_count         (core_cycle_lo),
        .arch_b_gate0_fault  (core_gate0_fault),
        .arch_b_syzygy_fault (core_syzygy_fault)
    );

    // Track 64-bit cycle counter high word and sticky done bit
    always @(posedge aclk) begin
        if (core_rst) begin
            done_sticky_r   <= 1'b0;
            cycle_hi_r      <= 32'd0;
            prev_cycle_lo_r <= 32'd0;
        end else begin
            prev_cycle_lo_r <= core_cycle_lo;
            if (start_pulse_r) begin
                done_sticky_r <= 1'b0;
                cycle_hi_r    <= 32'd0;
            end else begin
                if (core_done)
                    done_sticky_r <= 1'b1;
                if (core_busy && (core_cycle_lo < prev_cycle_lo_r))
                    cycle_hi_r <= cycle_hi_r + 32'd1;
            end
        end
    end

    // AXI4-Lite Write FSM (accepts simultaneous or staggered AW + W)
    reg        aw_seen;
    reg        w_seen;
    reg [7:0]  aw_latched;
    reg [31:0] w_latched;

    wire do_write = (aw_seen || (s_axi_awvalid && s_axi_awready)) &&
                    (w_seen  || (s_axi_wvalid  && s_axi_wready));
    wire [7:0]  wr_addr = aw_seen ? aw_latched : s_axi_awaddr;
    wire [31:0] wr_data = w_seen  ? w_latched  : s_axi_wdata;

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
            start_pulse_r    <= 1'b0;
            syzygy_max_exp_r <= 8'd220;
            prog_len_r       <= {PC_BITS{1'b0}};
            instr_addr_r     <= {PC_BITS{1'b0}};
            instr_hi_r       <= 32'd0;
            instr_we_r       <= 1'b0;
            instr_wdata_r    <= 28'd0;
            slot_lane_r      <= 6'd0;
            slot_addr_r      <= 9'd0;
            slot_we_r        <= 1'b0;
            slot_wdata_r     <= 32'd0;
        end else begin
            // Clear 1-cycle strobes
            start_pulse_r <= 1'b0;
            instr_we_r    <= 1'b0;
            slot_we_r     <= 1'b0;

            // Auto-increment addresses one cycle after write pulse commits
            if (instr_we_r)
                instr_addr_r <= instr_addr_r + {{(PC_BITS-1){1'b0}}, 1'b1};
            if (slot_we_r)
                slot_addr_r <= slot_addr_r + 9'd1;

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
                s_axi_wready <= 1'b0;
            end

            if (do_write && !s_axi_bvalid) begin
                aw_seen      <= 1'b0;
                w_seen       <= 1'b0;
                s_axi_bvalid <= 1'b1;
                s_axi_bresp  <= 2'b00; // OKAY

                case (wr_addr[5:2])
                    4'h0: begin // 0x00 CTRL
                        start_pulse_r <= wr_data[0];
                        soft_rst_r    <= wr_data[1];
                        if (wr_data[15:8] != 8'd0)
                            syzygy_max_exp_r <= wr_data[15:8];
                    end
                    4'h4: prog_len_r    <= wr_data[PC_BITS-1:0]; // 0x10 PROG_LEN
                    4'h5: instr_addr_r  <= wr_data[PC_BITS-1:0]; // 0x14 INSTR_LOAD_ADDR
                    4'h6: instr_hi_r    <= wr_data;              // 0x18 INSTR_LOAD_HI
                    4'h7: begin                                  // 0x1C INSTR_LOAD_LO
                        instr_wdata_r <= wr_data[27:0];
                        instr_we_r    <= 1'b1;
                    end
                    4'h8: slot_lane_r   <= wr_data[5:0];         // 0x20 SLOT_IO_LANE
                    4'h9: slot_addr_r   <= wr_data[8:0];         // 0x24 SLOT_IO_ADDR
                    4'hA: begin                                  // 0x28 SLOT_IO_WDATA
                        slot_wdata_r <= wr_data;
                        slot_we_r    <= 1'b1;
                    end
                    default: begin end
                endcase
            end
        end
    end

    // AXI4-Lite Read FSM
    always @(posedge aclk) begin
        if (!aresetn) begin
            s_axi_arready <= 1'b1;
            s_axi_rvalid  <= 1'b0;
            s_axi_rresp   <= 2'b00;
            s_axi_rdata   <= 32'd0;
        end else begin
            if (s_axi_rvalid && s_axi_rready) begin
                s_axi_rvalid  <= 1'b0;
                s_axi_arready <= 1'b1;
            end else if (s_axi_arvalid && s_axi_arready) begin
                s_axi_arready <= 1'b0;
                s_axi_rvalid  <= 1'b1;
                s_axi_rresp   <= 2'b00; // OKAY
                case (s_axi_araddr[5:2])
                    4'h0: s_axi_rdata <= {16'd0, syzygy_max_exp_r, 6'd0, soft_rst_r, 1'b0};
                    4'h1: s_axi_rdata <= {16'd0, N_LANES[7:0], 4'd0, core_syzygy_fault, core_gate0_fault, done_sticky_r, core_busy};
                    4'h2: s_axi_rdata <= core_cycle_lo;
                    4'h3: s_axi_rdata <= cycle_hi_r;
                    4'h4: s_axi_rdata <= {{(32-PC_BITS){1'b0}}, prog_len_r};
                    4'h5: s_axi_rdata <= {{(32-PC_BITS){1'b0}}, instr_addr_r};
                    4'h6: s_axi_rdata <= instr_hi_r;
                    4'h8: s_axi_rdata <= {26'd0, slot_lane_r};
                    4'h9: s_axi_rdata <= {23'd0, slot_addr_r};
                    4'hB: s_axi_rdata <= core_slot_rdata; // 0x2C SLOT_IO_RDATA
                    default: s_axi_rdata <= 32'h0000_0000;
                endcase
            end
        end
    end
endmodule
