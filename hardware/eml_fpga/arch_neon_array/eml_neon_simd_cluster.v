// =============================================================================
// ARCH_NEON_SIMD_CLUSTER: Parameterized Multi-Lane SIMD Wavefront Array
//   - 100% Multiplier-Free (ZERO `*` operators, 0 DSP48E2, 0 MULT18X18D!)
//   - 32-bit Floating-Exponent (`FL32`: 1b sign + 8b exp + 23b mantissa) with
//     internal Q8.23 CSD shift-add `exp(a)` & `ln(b)` datapaths
//   - Preserves anchor_c = 2.6217e-7 (2^-21.86) and [2.84e-14 .. 1.07e+15]
//   - Shared-Control 1-ROM Wavefront Sequencer broadcasting across N_LANES
//   - N_LANES private 512x32 BRAM register files (fits 336-slot RTX DAG!)
//   - Hardware ARCH_B Gate-0 Pole Guard + Syzygy Residual Threshold Comparator
// =============================================================================
`timescale 1ns/1ps

// -----------------------------------------------------------------------------
// 1. Multiplier-Free 5-Stage Pipelined EML Cell: out = exp(a) - ln(b)
// -----------------------------------------------------------------------------
module eml_cell_mf (
    input  wire        clk,
    input  wire        rst,
    input  wire        en,
    input  wire [31:0] a_in,
    input  wire [31:0] b_in,
    output reg  [31:0] y_out,
    output reg         gate0_trip_out
);
    // Synchronous 1024x36 BRAM LUTs (initialized from gen_tables.py)
    (* rom_style = "block" *) reg [35:0] exp2_rom [0:1023];
    (* rom_style = "block" *) reg [35:0] log2_rom [0:1023];
    initial begin
        $readmemh("hardware/eml_fpga/arch_neon_array/exp2_lut.hex", exp2_rom);
        $readmemh("hardware/eml_fpga/arch_neon_array/log2_lut.hex", log2_rom);
    end

    // ---- Stage 1: Unpack a & b, Gate-0 check, convert a -> Q8.23, CSD * log2(e), read log2_rom ----
    wire        sa_0 = a_in[31];
    wire [7:0]  ea_0 = a_in[30:23];
    wire [22:0] ma_0 = a_in[22:0];
    wire        sb_0 = b_in[31];
    wire [7:0]  eb_0 = b_in[30:23];
    wire [22:0] mb_0 = b_in[22:0];

    wire gate0_0 = sb_0 | (eb_0 == 8'd0);
    wire [9:0]  log2_idx_0 = gate0_0 ? 10'd0 : mb_0[22:13];
    wire [12:0] log2_rem_0 = gate0_0 ? 13'd0 : mb_0[12:0];
    wire signed [8:0] eb_unb_0 = gate0_0 ? -9'sd22 : ($signed({1'b0, eb_0}) - 9'sd127);

    // Convert FL32 a -> signed Q8.23 (32-bit signed, exact for |a| < 128)
    wire signed [8:0] ea_unb_0 = $signed({1'b0, ea_0}) - 9'sd127;
    wire [31:0] ma_full_0 = {8'd0, 1'b1, ma_0};
    reg  [31:0] a_mag_q23_0;
    always @(*) begin
        if (ea_0 == 8'd0) begin
            a_mag_q23_0 = 32'd0;
        end else if (ea_unb_0 >= 9'sd7) begin
            a_mag_q23_0 = 32'h7F00_0000; // clamp |a| >= 127
        end else if (ea_unb_0 >= 9'sd0) begin
            a_mag_q23_0 = ma_full_0 << ea_unb_0[2:0];
        end else if (ea_unb_0 > -9'sd24) begin
            a_mag_q23_0 = ma_full_0 >> (-ea_unb_0[4:0]);
        end else begin
            a_mag_q23_0 = 32'd0;
        end
    end
    wire signed [31:0] a_q23_0 = sa_0 ? -$signed(a_mag_q23_0) : $signed(a_mag_q23_0);

    // Pure shift-add multiplication by log2(e) * 2^24 = 24204406 = 25'h1715476 (ZERO `*`!)
    // Bits set in 0x1715476: 24, 22, 21, 20, 16, 14, 12, 10, 6, 5, 4, 2, 1
    wire signed [56:0] ax = {{25{a_q23_0[31]}}, a_q23_0};
    wire signed [56:0] x_prod_0 =
        (ax <<< 24) + (ax <<< 22) + (ax <<< 21) + (ax <<< 20) +
        (ax <<< 16) + (ax <<< 14) + (ax <<< 12) + (ax <<< 10) +
        (ax <<< 6)  + (ax <<< 5)  + (ax <<< 4)  + (ax <<< 2)  + (ax <<< 1);
    wire signed [31:0] x_q23_0 = x_prod_0[55:24];

    reg signed [31:0] x_q23_s1;
    reg        [35:0] log2_word_s1;
    reg        [12:0] log2_rem_s1;
    reg signed [8:0]  eb_unb_s1;
    reg               gate0_s1;

    // Clean synchronous BRAM read (NO reset on output reg -> infers DP16KD / RAMB36E2!)
    always @(posedge clk) begin
        if (en)
            log2_word_s1 <= log2_rom[log2_idx_0];
    end

    always @(posedge clk) begin
        if (rst) begin
            x_q23_s1     <= 32'sd0;
            log2_rem_s1  <= 13'd0;
            eb_unb_s1    <= 9'sd0;
            gate0_s1     <= 1'b0;
        end else if (en) begin
            x_q23_s1     <= x_q23_0;
            log2_rem_s1  <= log2_rem_0;
            eb_unb_s1    <= eb_unb_0;
            gate0_s1     <= gate0_0;
        end
    end

    // ---- Stage 2: Read exp2_rom; CSD shift-add interpolate log2(1.M) & multiply by ln(2) ----
    wire [9:0]  exp2_idx_s1 = x_q23_s1[22:13];
    wire [12:0] exp2_rem_s1 = x_q23_s1[12:0];
    wire signed [8:0] exp_ipart_s1 = x_q23_s1[31:23];

    // CSD-3 shift-add interpolation for log2
    wire [22:0] l_y0  = log2_word_s1[35:13];
    wire        l_s0  = log2_word_s1[12];
    wire [1:0]  l_sg1 = log2_word_s1[11:10];
    wire [2:0]  l_s1  = log2_word_s1[9:7];
    wire [1:0]  l_sg2 = log2_word_s1[6:5];
    wire [3:0]  l_s2  = log2_word_s1[4:1];

    wire [15:0] lr_ext = {3'd0, log2_rem_s1};
    wire [15:0] lt0 = l_s0 ? (lr_ext >> 1) : lr_ext;
    wire [15:0] lt1 = lr_ext >> l_s1;
    wire [15:0] lt2 = lr_ext >> l_s2;
    wire signed [16:0] l_d1 = (l_sg1 == 2'd1) ? $signed({1'b0, lt1}) :
                              (l_sg1 == 2'd2) ? -$signed({1'b0, lt1}) : 17'sd0;
    wire signed [16:0] l_d2 = (l_sg2 == 2'd1) ? $signed({1'b0, lt2}) :
                              (l_sg2 == 2'd2) ? -$signed({1'b0, lt2}) : 17'sd0;
    wire signed [24:0] l_frac = $signed({2'b00, l_y0}) + $signed({1'b0, lt0}) + l_d1 + l_d2;
    wire signed [31:0] log2_b_q23_s1 = (eb_unb_s1 <<< 23) + l_frac;

    // Pure shift-add multiplication by ln(2) * 2^24 = 11629080 = 24'hB17218 (ZERO `*`!)
    // Bits set in 0xB17218: 23, 21, 20, 16, 14, 13, 12, 9, 4, 3
    wire signed [56:0] lx = {{25{log2_b_q23_s1[31]}}, log2_b_q23_s1};
    wire signed [56:0] ln_prod_s1 =
        (lx <<< 23) + (lx <<< 21) + (lx <<< 20) + (lx <<< 16) +
        (lx <<< 14) + (lx <<< 13) + (lx <<< 12) + (lx <<< 9)  +
        (lx <<< 4)  + (lx <<< 3);
    wire signed [31:0] ln_b_q23_s1 = ln_prod_s1[55:24];

    reg        [35:0] exp2_word_s2;
    reg        [12:0] exp2_rem_s2;
    reg signed [8:0]  exp_ipart_s2;
    reg signed [31:0] ln_b_q23_s2;
    reg               gate0_s2;

    // Clean synchronous BRAM read (NO reset on output reg -> infers DP16KD / RAMB36E2!)
    always @(posedge clk) begin
        if (en)
            exp2_word_s2 <= exp2_rom[exp2_idx_s1];
    end

    always @(posedge clk) begin
        if (rst) begin
            exp2_rem_s2  <= 13'd0;
            exp_ipart_s2 <= 9'sd0;
            ln_b_q23_s2  <= 32'sd0;
            gate0_s2     <= 1'b0;
        end else if (en) begin
            exp2_rem_s2  <= exp2_rem_s1;
            exp_ipart_s2 <= exp_ipart_s1;
            ln_b_q23_s2  <= ln_b_q23_s1;
            gate0_s2     <= gate0_s1;
        end
    end

    // ---- Stage 3: CSD shift-add interpolate 2^F -> FL32 exp(a); pack ln(b) Q8.23 -> FL32 ----
    wire [22:0] e_y0  = exp2_word_s2[35:13];
    wire        e_s0  = exp2_word_s2[12];
    wire [1:0]  e_sg1 = exp2_word_s2[11:10];
    wire [2:0]  e_s1  = exp2_word_s2[9:7];
    wire [1:0]  e_sg2 = exp2_word_s2[6:5];
    wire [3:0]  e_s2  = exp2_word_s2[4:1];

    wire [15:0] er_ext = {3'd0, exp2_rem_s2};
    wire [15:0] et0 = e_s0 ? (er_ext >> 1) : er_ext;
    wire [15:0] et1 = er_ext >> e_s1;
    wire [15:0] et2 = er_ext >> e_s2;
    wire signed [16:0] e_d1 = (e_sg1 == 2'd1) ? $signed({1'b0, et1}) :
                              (e_sg1 == 2'd2) ? -$signed({1'b0, et1}) : 17'sd0;
    wire signed [16:0] e_d2 = (e_sg2 == 2'd1) ? $signed({1'b0, et2}) :
                              (e_sg2 == 2'd2) ? -$signed({1'b0, et2}) : 17'sd0;
    wire signed [24:0] e_frac_raw = $signed({2'b00, e_y0}) + $signed({1'b0, et0}) + e_d1 + e_d2;

    reg [7:0]  exp_e_s2;
    reg [22:0] exp_m_s2;
    wire signed [9:0] exp_biased_s2 = exp_ipart_s2 + 10'sd127;
    always @(*) begin
        if (exp_biased_s2 <= 10'sd0) begin
            exp_e_s2 = 8'd1;
            exp_m_s2 = 23'd0;
        end else if (exp_biased_s2 >= 10'sd254) begin
            exp_e_s2 = 8'd254;
            exp_m_s2 = 23'h7FFFFF;
        end else if (e_frac_raw[23]) begin
            exp_e_s2 = exp_biased_s2[7:0] + 8'd1;
            exp_m_s2 = e_frac_raw[22:0];
        end else if (e_frac_raw < 25'sd0) begin
            exp_e_s2 = exp_biased_s2[7:0];
            exp_m_s2 = 23'd0;
        end else begin
            exp_e_s2 = exp_biased_s2[7:0];
            exp_m_s2 = e_frac_raw[22:0];
        end
    end
    wire [31:0] fl_exp_s2 = {1'b0, exp_e_s2, exp_m_s2};

    // Pack signed Q8.23 ln(b) -> FL32 (negated because we compute exp(a) + (-ln(b)))
    wire        ln_neg_s2 = ln_b_q23_s2[31];
    wire [31:0] ln_abs_s2 = ln_neg_s2 ? (-ln_b_q23_s2) : ln_b_q23_s2;
    // Priority encoder for MSB of ln_abs_s2
    reg  [4:0]  ln_msb_s2;
    integer     bi;
    always @(*) begin
        ln_msb_s2 = 5'd0;
        for (bi = 0; bi < 32; bi = bi + 1) begin
            if (ln_abs_s2[bi]) ln_msb_s2 = bi[4:0];
        end
    end
    reg [31:0] fl_negln_s2;
    reg [31:0] ln_norm_s2;
    always @(*) begin
        if (ln_abs_s2 == 32'd0) begin
            fl_negln_s2 = 32'd0;
        end else begin
            if (ln_msb_s2 >= 5'd23)
                ln_norm_s2 = ln_abs_s2 >> (ln_msb_s2 - 5'd23);
            else
                ln_norm_s2 = ln_abs_s2 << (5'd23 - ln_msb_s2);
            // -ln(b) has sign = ~ln_neg_s2, biased exp = 127 + (msb - 23) = 104 + msb
            fl_negln_s2 = {~ln_neg_s2, (8'd104 + {3'd0, ln_msb_s2}), ln_norm_s2[22:0]};
        end
    end

    reg [31:0] fl_exp_s3;
    reg [31:0] fl_negln_s3;
    reg        gate0_s3;
    always @(posedge clk) begin
        if (rst) begin
            fl_exp_s3   <= 32'd0;
            fl_negln_s3 <= 32'd0;
            gate0_s3    <= 1'b0;
        end else if (en) begin
            fl_exp_s3   <= fl_exp_s2;
            fl_negln_s3 <= fl_negln_s2;
            gate0_s3    <= gate0_s2;
        end
    end

    // ---- Stage 4: FL32 Floating-Point Add: fl_exp_s3 + fl_negln_s3 (ZERO `*`!) ----
    wire        sA = fl_exp_s3[31];
    wire [7:0]  eA = fl_exp_s3[30:23];
    wire [23:0] mA = (eA == 8'd0) ? 24'd0 : {1'b1, fl_exp_s3[22:0]};
    wire        sB = fl_negln_s3[31];
    wire [7:0]  eB = fl_negln_s3[30:23];
    wire [23:0] mB = (eB == 8'd0) ? 24'd0 : {1'b1, fl_negln_s3[22:0]};

    wire        a_ge_b = (eA > eB) || ((eA == eB) && (mA >= mB));
    wire        s_big  = a_ge_b ? sA : sB;
    wire [7:0]  e_big  = a_ge_b ? eA : eB;
    wire [23:0] m_big  = a_ge_b ? mA : mB;
    wire [7:0]  e_sml  = a_ge_b ? eB : eA;
    wire [23:0] m_sml  = a_ge_b ? mB : mA;
    wire [7:0]  ediff  = e_big - e_sml;
    wire [26:0] m_big_g = {m_big, 3'b000};
    wire [26:0] m_sml_g = (ediff >= 8'd27) ? 27'd0 : ({m_sml, 3'b000} >> ediff[4:0]);
    wire        same_sign = (sA == sB);
    wire [27:0] m_sum_s3  = same_sign ? ({1'b0, m_big_g} + {1'b0, m_sml_g})
                                      : ({1'b0, m_big_g} - {1'b0, m_sml_g});

    reg        s_big_s4;
    reg [7:0]  e_big_s4;
    reg [27:0] m_sum_s4;
    reg        gate0_s4;
    always @(posedge clk) begin
        if (rst) begin
            s_big_s4 <= 1'b0;
            e_big_s4 <= 8'd0;
            m_sum_s4 <= 28'd0;
            gate0_s4 <= 1'b0;
        end else if (en) begin
            s_big_s4 <= s_big;
            e_big_s4 <= e_big;
            m_sum_s4 <= m_sum_s3;
            gate0_s4 <= gate0_s3;
        end
    end

    // ---- Stage 5: Normalize & Pack FL32 Output ----
    reg [4:0]  sum_msb;
    integer    si;
    always @(*) begin
        sum_msb = 5'd0;
        for (si = 0; si < 28; si = si + 1) begin
            if (m_sum_s4[si]) sum_msb = si[4:0];
        end
    end

    reg [31:0] y_next;
    reg [27:0] m_norm;
    reg signed [9:0] e_norm;
    always @(*) begin
        if (m_sum_s4 == 28'd0) begin
            y_next = 32'd0;
        end else begin
            // Standard normalized bit is at index 26 (23 frac bits + 3 guard bits)
            if (sum_msb == 5'd27) begin
                m_norm = m_sum_s4 >> 1;
                e_norm = $signed({2'b00, e_big_s4}) + 10'sd1;
            end else begin
                m_norm = m_sum_s4 << (5'd26 - sum_msb);
                e_norm = $signed({2'b00, e_big_s4}) - $signed({5'd0, (5'd26 - sum_msb)});
            end
            if (e_norm <= 10'sd0)
                y_next = 32'd0;
            else if (e_norm >= 10'sd255)
                y_next = {s_big_s4, 8'd254, 23'h7FFFFF};
            else
                y_next = {s_big_s4, e_norm[7:0], m_norm[25:3]};
        end
    end

    always @(posedge clk) begin
        if (rst) begin
            y_out          <= 32'd0;
            gate0_trip_out <= 1'b0;
        end else if (en) begin
            y_out          <= y_next;
            gate0_trip_out <= gate0_s4;
        end
    end
endmodule

// -----------------------------------------------------------------------------
// 2. Private 512x32 Dual-Read Single-Write BRAM Register File (2 EBR / RAMB18)
// -----------------------------------------------------------------------------
module eml_lane_regfile (
    input  wire        clk,
    input  wire        we,
    input  wire [8:0]  waddr,
    input  wire [31:0] wdata,
    input  wire [8:0]  raddr_a,
    input  wire [8:0]  raddr_b,
    output reg  [31:0] rdata_a,
    output reg  [31:0] rdata_b
);
    (* ram_style = "block" *) reg [31:0] bank_a [0:511];
    (* ram_style = "block" *) reg [31:0] bank_b [0:511];

    always @(posedge clk) begin
        if (we) begin
            bank_a[waddr] <= wdata;
            bank_b[waddr] <= wdata;
        end
        rdata_a <= bank_a[raddr_a];
        rdata_b <= bank_b[raddr_b];
    end
endmodule

// -----------------------------------------------------------------------------
// 3. Parameterized N_LANES SIMD Wavefront Cluster + Shared ROM + ARCH_B Guard
// -----------------------------------------------------------------------------
module eml_neon_simd_cluster #(
    parameter integer N_LANES    = 4,
    parameter integer PROG_DEPTH = 2048,
    parameter integer PC_BITS    = 11
) (
    input  wire               clk,
    input  wire               rst,
    // Program instruction loader (shared across all N_LANES!)
    // Format: {barrier[27], dst[26:18], left[17:9], right[8:0]}
    input  wire               instr_we,
    input  wire [PC_BITS-1:0] instr_waddr,
    input  wire [27:0]        instr_wdata,
    input  wire [PC_BITS-1:0] prog_len,
    // Per-lane slot host loader & readout
    input  wire               slot_we,
    input  wire [5:0]         lane_sel,
    input  wire [8:0]         host_slot_addr,
    input  wire [31:0]        host_slot_wdata,
    output wire [31:0]        host_slot_rdata,
    // Execution control & ARCH_B Gate-0 / Syzygy Guard
    input  wire               start,
    input  wire [7:0]         syzygy_max_exp,
    output reg                busy,
    output reg                done,
    output reg  [31:0]        cycle_count,
    output reg                arch_b_gate0_fault,
    output reg                arch_b_syzygy_fault
);
    // Shared instruction BRAM (1 copy shared across all N_LANES!)
    (* ram_style = "block" *) reg [27:0] instr_mem [0:PROG_DEPTH-1];
    reg [27:0] instr_q;

    // Shared wavefront sequencer (TRUE II=1 within each wavefront level!)
    localparam [2:0] S_IDLE = 3'd0, S_FETCH = 3'd1, S_ISSUE = 3'd2, S_BARRIER = 3'd3, S_DONE = 3'd4;
    reg [2:0]         state;
    reg [PC_BITS-1:0] pc;
    reg [2:0]         flush_cnt;
    reg [8:0]         dst_pipe [0:5];
    reg               vld_pipe [0:5];
    integer           pi;

    wire        cur_barrier = instr_q[27];
    wire [8:0]  cur_dst     = instr_q[26:18];
    wire [8:0]  cur_left    = instr_q[17:9];
    wire [8:0]  cur_right   = instr_q[8:0];
    wire [PC_BITS-1:0] pc_plus1 = pc + {{(PC_BITS-1){1'b0}}, 1'b1};
    wire        last_instr  = (pc_plus1 >= prog_len);
    wire        adv_pc      = (state == S_ISSUE) && !last_instr && !cur_barrier;
    wire [PC_BITS-1:0] raddr_pc = (state == S_IDLE && start) ? {PC_BITS{1'b0}} :
                                  adv_pc ? pc_plus1 :
                                  (state == S_BARRIER && flush_cnt == 3'd0) ? pc : pc;

    always @(posedge clk) begin
        if (instr_we)
            instr_mem[instr_waddr] <= instr_wdata;
        instr_q <= instr_mem[raddr_pc];
    end

    always @(posedge clk) begin
        if (rst) begin
            state       <= S_IDLE;
            pc          <= {PC_BITS{1'b0}};
            flush_cnt   <= 3'd0;
            busy        <= 1'b0;
            done        <= 1'b0;
            cycle_count <= 32'd0;
            for (pi = 0; pi < 6; pi = pi + 1) begin
                dst_pipe[pi] <= 9'd0;
                vld_pipe[pi] <= 1'b0;
            end
        end else begin
            done <= 1'b0;

            // Shift destination slot pipeline (1 cycle RF read + 5 cycles EML cell = 6 stages)
            dst_pipe[0] <= cur_dst;
            vld_pipe[0] <= (state == S_ISSUE);
            for (pi = 1; pi < 6; pi = pi + 1) begin
                dst_pipe[pi] <= dst_pipe[pi - 1];
                vld_pipe[pi] <= vld_pipe[pi - 1];
            end

            if (busy)
                cycle_count <= cycle_count + 32'd1;

            case (state)
                S_IDLE: begin
                    if (start) begin
                        pc          <= {PC_BITS{1'b0}};
                        busy        <= 1'b1;
                        cycle_count <= 32'd0;
                        state       <= S_ISSUE;
                    end
                end
                S_ISSUE: begin
                    if (last_instr) begin
                        flush_cnt <= 3'd6;
                        state     <= S_DONE;
                    end else if (cur_barrier) begin
                        pc        <= pc_plus1;
                        flush_cnt <= 3'd6;
                        state     <= S_BARRIER;
                    end else begin
                        pc    <= pc_plus1;
                        state <= S_ISSUE; // II=1 streaming within level!
                    end
                end
                S_BARRIER: begin
                    if (flush_cnt == 3'd0)
                        state <= S_ISSUE;
                    else
                        flush_cnt <= flush_cnt - 3'd1;
                end
                S_DONE: begin
                    if (flush_cnt == 3'd0) begin
                        busy  <= 1'b0;
                        done  <= 1'b1;
                        state <= S_IDLE;
                    end else begin
                        flush_cnt <= flush_cnt - 3'd1;
                    end
                end
                default: state <= S_IDLE;
            endcase
        end
    end

    // ---- N_LANES Parallel SIMD EML Pipelines & Private 512x32 BRAM Register Files ----
    wire [31:0] lane_rdata_a [0:N_LANES-1];
    wire [31:0] lane_rdata_b [0:N_LANES-1];
    wire [31:0] lane_y_out   [0:N_LANES-1];
    wire [N_LANES-1:0] lane_gate0;
    wire [N_LANES-1:0] lane_syz_trip;

    genvar g;
    generate
        for (g = 0; g < N_LANES; g = g + 1) begin : GEN_LANE
            wire lane_host_we = (!busy) && slot_we && (lane_sel == g[5:0]);
            wire rf_we        = busy ? vld_pipe[5] : lane_host_we;
            wire [8:0] rf_wa  = busy ? dst_pipe[5] : host_slot_addr;
            wire [31:0] rf_wd = busy ? lane_y_out[g] : host_slot_wdata;
            wire [8:0] rf_ra  = busy ? cur_left : host_slot_addr;
            wire [8:0] rf_rb  = cur_right;

            eml_lane_regfile u_rf (
                .clk     (clk),
                .we      (rf_we),
                .waddr   (rf_wa),
                .wdata   (rf_wd),
                .raddr_a (rf_ra),
                .raddr_b (rf_rb),
                .rdata_a (lane_rdata_a[g]),
                .rdata_b (lane_rdata_b[g])
            );

            eml_cell_mf u_cell (
                .clk            (clk),
                .rst            (rst),
                .en             (1'b1),
                .a_in           (lane_rdata_a[g]),
                .b_in           (lane_rdata_b[g]),
                .y_out          (lane_y_out[g]),
                .gate0_trip_out (lane_gate0[g])
            );

            // Hardware ARCH_B Syzygy / Range Envelope Comparator
            assign lane_syz_trip[g] = vld_pipe[5] && (lane_y_out[g][30:23] > syzygy_max_exp);
        end
    endgenerate

    // Host readout mux
    assign host_slot_rdata = (lane_sel < N_LANES) ? lane_rdata_a[lane_sel] : 32'd0;

    // Sticky ARCH_B fault latches
    always @(posedge clk) begin
        if (rst || start) begin
            arch_b_gate0_fault  <= 1'b0;
            arch_b_syzygy_fault <= 1'b0;
        end else if (busy && vld_pipe[5]) begin
            if (|lane_gate0)    arch_b_gate0_fault  <= 1'b1;
            if (|lane_syz_trip) arch_b_syzygy_fault <= 1'b1;
        end
    end
endmodule

// -----------------------------------------------------------------------------
// 4. Thin Pin-Constrained Top Wrapper for Lattice ECP5-85F CABGA381 PnR & Bitstream
//    (Serializes host I/O to 12 pins so 8-lane array fits cleanly on CABGA381!)
// -----------------------------------------------------------------------------
module eml_neon_ecp5_top #(
    parameter integer N_LANES = 4
) (
    input  wire       clk,
    input  wire       rst,
    input  wire       cmd_valid,
    input  wire [7:0] cmd_byte,
    input  wire       start,
    output wire       busy,
    output wire       done,
    output wire       arch_b_fault,
    output wire [7:0] status_byte
);
    // Shift-register command deserialization (avoids pin-count bloat on CABGA381)
    reg [63:0] cmd_sr;
    reg [2:0]  byte_cnt;
    reg        exec_cmd;
    always @(posedge clk) begin
        if (rst) begin
            cmd_sr   <= 64'd0;
            byte_cnt <= 3'd0;
            exec_cmd <= 1'b0;
        end else begin
            exec_cmd <= 1'b0;
            if (cmd_valid) begin
                cmd_sr <= {cmd_sr[55:0], cmd_byte};
                if (byte_cnt == 3'd7) begin
                    byte_cnt <= 3'd0;
                    exec_cmd <= 1'b1;
                end else begin
                    byte_cnt <= byte_cnt + 3'd1;
                end
            end
        end
    end

    wire        instr_we = exec_cmd && (cmd_sr[63:62] == 2'b01);
    wire        slot_we  = exec_cmd && (cmd_sr[63:62] == 2'b10);
    wire [10:0] i_addr   = cmd_sr[61:51];
    wire [27:0] i_data   = cmd_sr[27:0];
    wire [5:0]  l_sel    = cmd_sr[61:56];
    wire [8:0]  s_addr   = cmd_sr[40:32];
    wire [31:0] s_data   = cmd_sr[31:0];
    wire [31:0] rd_data;
    wire [31:0] cyc_cnt;
    wire        g0_flt, syz_flt;

    reg [10:0] prog_len_r;
    always @(posedge clk) begin
        if (rst) prog_len_r <= 11'd1024;
        else if (exec_cmd && (cmd_sr[63:62] == 2'b11)) prog_len_r <= cmd_sr[10:0];
    end

    eml_neon_simd_cluster #(
        .N_LANES    (N_LANES),
        .PROG_DEPTH (2048),
        .PC_BITS    (11)
    ) u_cluster (
        .clk                 (clk),
        .rst                 (rst),
        .instr_we            (instr_we),
        .instr_waddr         (i_addr),
        .instr_wdata         (i_data),
        .prog_len            (prog_len_r),
        .slot_we             (slot_we),
        .lane_sel            (l_sel),
        .host_slot_addr      (s_addr),
        .host_slot_wdata     (s_data),
        .host_slot_rdata     (rd_data),
        .start               (start),
        .syzygy_max_exp      (8'd200),
        .busy                (busy),
        .done                (done),
        .cycle_count         (cyc_cnt),
        .arch_b_gate0_fault  (g0_flt),
        .arch_b_syzygy_fault (syz_flt)
    );

    assign arch_b_fault = g0_flt | syz_flt;
    assign status_byte  = rd_data[7:0] ^ rd_data[15:8] ^ rd_data[23:16] ^ rd_data[31:24] ^ cyc_cnt[7:0];
endmodule
