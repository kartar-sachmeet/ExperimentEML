// =============================================================================
// champion_cluster_slr.v -- Self-Contained 16-Context Barrel-SIMD Champion
//                           SLR Cluster (E1 + E2 + E5 + E7)
//
// Incorporates Round-3 Post-Vivado consensus upgrades:
//   - E1: Non-cascaded (* ram_style = "ultra", cascade_height = 1 *) prog[0:18345]
//         to eliminate the 9 BRAM cascade hold violations (-0.022 ns WHS).
//   - E2: NO_CHANGE Port-A (* ram_style = "ultra" *) slotbank to lift BRAM
//         capacity 3x (2 URAM288/lane instead of 16 eq-RAMB18/lane), with
//         registered hostout from a0/a1 for URAM OREG absorption.
//   - E5: Self-contained local pc/phase/prog sequencer per SLR cluster so zero
//         datapath or instruction-bus nets cross SLR boundaries.
//   - E7: Per-(ctx, lane) sticky fault tracker + first_fault_pc[14:0] capture
//         and deterministic drain streamer for lossless hardware Replay FIFO.
//
// Hard Invariant: 0 hardware multipliers (`*`), 0 DSP48E2 primitives.
// =============================================================================
`timescale 1ns/1ps

module champion_v2_slotbank_ultra (
    input  wire        clk,
    input  wire        we,
    input  wire [11:0] wa,
    input  wire [11:0] ra,
    input  wire [11:0] rb,
    input  wire [31:0] wd,
    output reg  [31:0] qa,
    output reg  [31:0] qb
);
    // E2: UltraRAM NO_CHANGE Port A + read-only Port B, no array reset.
    // 336 slots * 12 ctx pairs (24 contexts) = 4032 words <= 4096 URAM288 depth.
    (* ram_style = "ultra" *) reg [31:0] mem [0:4031];
    wire [11:0] addr = we ? wa : ra;

    always @(posedge clk) begin
        if (we) begin
            mem[addr] <= wd;
        end else begin
            qa <= mem[addr];
        end
        qb <= mem[rb];
    end
endmodule

// E1: Independent 4096x27 UltraRAM program bank with array latch + OREG (F3)
module champion_v2_progbank_ultra (
    input  wire        clk,
    input  wire        we,
    input  wire [11:0] wa,
    input  wire [11:0] ra,
    input  wire [26:0] wd,
    output reg  [26:0] q
);
    (* ram_style = "ultra", cascade_height = 1 *) reg [26:0] mem [0:4095];
    reg [26:0] q0;
    always @(posedge clk) begin
        if (we) begin
            mem[wa] <= wd;
        end
        q0 <= mem[ra];
        q  <= q0;
    end
endmodule

// E3: 2-Stage Split Shift-Add Interpolator (0 hardware multipliers, 4 LUT levels/stage)
module champion_v2_slr_interp (
    input  wire        clk,
    input  wire [52:0] word_in,
    input  wire [12:0] remn,
    input  wire signed [8:0] correction,
    output wire [31:0] value
);
    function [25:0] group4;
        input [21:0] slope;
        input [3:0]  digit;
        reg   [25:0] x;
        begin
            x = {4'b0, slope};
            group4 = ((digit[0] ? x : 26'd0) + (digit[1] ? (x << 1) : 26'd0))
                   + ((digit[2] ? (x << 2) : 26'd0) + (digit[3] ? (x << 3) : 26'd0));
        end
    endfunction

    reg [25:0] g0, g1, g2;
    reg [34:0] high;
    reg [30:0] anchor;

    always @(posedge clk) begin
        g0     <= group4(word_in[21:0], remn[3:0]);
        g1     <= group4(word_in[21:0], remn[7:4]);
        g2     <= group4(word_in[21:0], remn[11:8]);
        high   <= (remn[12] ? {1'b0, word_in[21:0], 12'd0} : 35'd0)
                + ((remn == 13'd0) ? 35'd4096 : {{13{correction[8]}}, correction, 13'd4096});
        anchor <= word_in[52:22];
    end

    wire [34:0] acc = (high + {g2, 8'd0}) + ({g1, 4'd0} + {9'd0, g0});
    assign value = {1'b0, anchor} + {10'd0, acc[34:13]};
endmodule

module champion_v2_eml_math (
    input  wire        clk,
    input  wire [31:0] a,
    input  wire [31:0] b,
    output wire [31:0] result,
    output reg         domain,
    output wire        overflow,
    output wire        underflow
);
    // Convert binary32 input a to signed Q8.24 fixed-point
    wire [7:0]  ae   = a[30:23];
    wire [31:0] mant = {8'd0, 1'b1, a[22:0]};
    wire [31:0] mag  = (ae > 8'd133) ? 32'h60000000 :
                       (ae >= 8'd126) ? (mant << (ae - 8'd126)) :
                       (ae < 8'd104)  ? 32'd0 : (mant >> (8'd126 - ae));

    reg [31:0] magnitude, bdel;
    reg        minus;
    always @(posedge clk) begin
        magnitude <= mag;
        minus     <= a[31];
        bdel      <= b;
    end

    reg [31:0]        fixeda;
    reg [35:0]        convert0 [0:255];
    reg [35:0]        convert1 [0:255];
    reg [35:0]        convert2 [0:255];
    reg [35:0]        convert3 [0:255];
    reg signed [38:0] exponent [0:255];
    reg [52:0]        logtab   [0:1023];
    reg [52:0]        exptab   [0:1023];
    reg signed [8:0]  logbias  [0:511];
    reg signed [8:0]  expbias  [0:511];
    reg signed [8:0]  lb0, lb1, xb0, xb1;

    initial begin
        $readmemh("hardware/eml_fpga/ensemble_champion/refined/logbias.hex", logbias);
        $readmemh("hardware/eml_fpga/ensemble_champion/refined/expbias.hex", expbias);
        $readmemh("hardware/eml_fpga/ensemble_champion/convert0.hex", convert0);
        $readmemh("hardware/eml_fpga/ensemble_champion/convert1.hex", convert1);
        $readmemh("hardware/eml_fpga/ensemble_champion/convert2.hex", convert2);
        $readmemh("hardware/eml_fpga/ensemble_champion/convert3.hex", convert3);
        $readmemh("hardware/eml_fpga/ensemble_champion/exponent.hex", exponent);
        $readmemh("hardware/eml_fpga/ensemble_champion/log.hex", logtab);
        $readmemh("hardware/eml_fpga/ensemble_champion/exp.hex", exptab);
    end

    reg [52:0]        lg0, lg1, ex0, ex1;
    reg signed [38:0] eb0, eb1;
    reg [12:0]        lr0, lr1;
    reg [35:0]        c0, c1, c2, c3, d0, d1, d2, d3;
    reg [10:0]        flags;

    wire b_bad = bdel[31] || (bdel[30:23] == 8'd0);

    always @(posedge clk) begin
        fixeda <= minus ? -magnitude : magnitude;
        lg0    <= logtab[b_bad ? 10'd0 : bdel[22:13]];
        eb0    <= exponent[b_bad ? 8'd105 : bdel[30:23]];
        lr0    <= b_bad ? 13'd0 : bdel[12:0];
        lb0    <= logbias[{bdel[22:19], bdel[12:8]}];
        lb1    <= lb0;
        lg1    <= lg0;
        eb1    <= eb0;
        lr1    <= lr0;
        c0     <= convert0[fixeda[7:0]];
        c1     <= convert1[fixeda[15:8]];
        c2     <= convert2[fixeda[23:16]];
        c3     <= convert3[fixeda[31:24]];
        d0     <= c0;
        d1     <= c1;
        d2     <= c2;
        d3     <= c3;
        flags  <= {flags[9:0], b_bad};
    end

    wire [31:0] log_value, exp_value;
    champion_v2_slr_interp u_log_interp (
        .clk        (clk),
        .word_in    (lg1),
        .remn       (lr1),
        .correction (lb1),
        .value      (log_value)
    );

    reg [31:0]        logmant;
    reg signed [38:0] lexp_delay, lexp, ln0;
    reg signed [35:0] z_delay, z;

    always @(posedge clk) begin
        lexp_delay <= eb1;
        lexp       <= lexp_delay;
        logmant    <= log_value;
        ln0        <= lexp + $signed({1'b0, logmant});
        z_delay    <= (d0 + d1) + (d2 + d3);
        z          <= z_delay;
    end

    function [5:0] leading;
        input [38:0] v;
        reg   [63:0] u;
        begin
            u = {25'b0, v};
            leading[5] = |u[63:32]; if (leading[5]) u = u >> 32;
            leading[4] = |u[31:16]; if (leading[4]) u = u >> 16;
            leading[3] = |u[15:8];  if (leading[3]) u = u >> 8;
            leading[2] = |u[7:4];   if (leading[2]) u = u >> 4;
            leading[1] = |u[3:2];   if (leading[1]) u = u >> 2;
            leading[0] = u[1];
        end
    endfunction

    reg [12:0]        er0, er1;
    reg signed [9:0]  ze0, ze1, ze_delay;
    reg [38:0]        absln;
    reg               sign0, sign1;
    wire [5:0]        lp = leading(absln);
    reg [38:0]        ln_stage;
    reg [5:0]         pos_stage;
    wire [38:0]       normalized = ln_stage << (6'd38 - pos_stage);
    reg [31:0]        lm0, lm1;
    reg [7:0]         le0, le_delay, le1;
    reg               adds0, adds;

    champion_v2_slr_interp u_exp_interp (
        .clk        (clk),
        .word_in    (ex1),
        .remn       (er1),
        .correction (xb1),
        .value      (exp_value)
    );

    always @(posedge clk) begin
        xb0       <= expbias[{z[25:22], z[15:11]}];
        xb1       <= xb0;
        ex0       <= exptab[z[25:16]];
        er0       <= z[15:3];
        ze0       <= z[35:26];
        absln     <= ln0[38] ? -ln0 : ln0;
        sign0     <= ln0[38];
        ex1       <= ex0;
        er1       <= er0;
        ze1       <= ze0;
        ln_stage  <= absln;
        pos_stage <= lp;
        le0       <= (absln == 39'd0) ? 8'd0 : (8'd96 + {2'b00, lp});
        sign1     <= sign0;
    end

    reg [31:0] xm;
    reg [7:0]  xe;
    reg [2:0]  ov, un;

    always @(posedge clk) begin
        ze_delay <= ze1;
        lm0      <= normalized[38:7];
        le_delay <= le0;
        adds0    <= sign1;
        xm       <= (ze_delay < -10'sd126) ? 32'd0 : (32'h80000000 + exp_value);
        xe       <= (ze_delay < -10'sd126) ? 8'd0 : (ze_delay > 10'sd127) ? 8'd254 : (ze_delay[7:0] + 8'd127);
        lm1      <= lm0;
        le1      <= le_delay;
        adds     <= adds0;
        ov       <= {ov[1:0], ze_delay > 10'sd127};
        un       <= {un[1:0], ze_delay < -10'sd126};
    end

    wire        rb      = (le1 > xe) || ((le1 == xe) && (lm1 > xm));
    wire [7:0]  diff    = rb ? (le1 - xe) : (xe - le1);
    wire [31:0] smaller = rb ? xm : lm1;

    reg [31:0] major, minor;
    reg        plus, neg, neg2;
    reg [7:0]  base, base2;
    reg [32:0] total;

    always @(posedge clk) begin
        major <= rb ? lm1 : xm;
        minor <= (diff > 8'd31) ? 32'd0 : (smaller >> diff[4:0]);
        base  <= rb ? le1 : xe;
        neg   <= rb && !adds;
        plus  <= adds;
        total <= plus ? ({1'b0, major} + {1'b0, minor}) : ({1'b0, major} - {1'b0, minor});
        base2 <= base;
        neg2  <= neg;
    end

    wire [5:0]  pos  = leading({6'd0, total});
    wire [32:0] norm = total << (6'd32 - pos);

    reg [32:0]       aligned;
    reg signed [9:0] bias0;
    reg              zero, negative, expov, expun;

    always @(posedge clk) begin
        aligned  <= norm;
        bias0    <= $signed({2'b0, base2}) + $signed({4'b0, pos}) - 10'sd31;
        zero     <= (total == 33'd0);
        negative <= neg2;
        domain   <= flags[10];
        expov    <= ov[2];
        expun    <= un[2];
    end

    wire              round_up = aligned[8] && ((|aligned[7:0]) || aligned[9]);
    wire [23:0]       frac     = aligned[32:9] + {23'd0, round_up};
    wire              carry    = (&aligned[32:9]) && round_up;
    wire signed [9:0] bias     = bias0 + $signed({9'b0, carry});

    // F1/CA-4: expov forces monotone +FLT_MAX saturation instead of wrapping mantissa.
    assign result    = (zero || (bias <= 10'sd0)) ? 32'd0 :
                       ((bias > 10'sd254) || expov) ? {negative, 8'hfe, 23'h7fffff} :
                                                      {negative, bias[7:0], frac[22:0]};
    assign overflow  = expov || (bias > 10'sd254);
    assign underflow = expun || (!zero && (bias <= 10'sd0));
endmodule

module champion_cluster_slr #(
    parameter integer N_LANES      = 4,
    parameter integer PROG_DEPTH   = 18346,
    parameter integer ACTIVE_CTX   = 16
) (
    input  wire        clk,
    input  wire        reset,
    // Batch execution control
    input  wire        start,
    input  wire [14:0] length,
    // Instruction load port (local per-SLR program store)
    input  wire        iw,
    input  wire [14:0] ia,
    input  wire [26:0] ins,
    // Host slot I/O port (active when idle)
    input  wire        load,
    input  wire [7:0]  lane,
    input  wire [12:0] hostaddr,   // {slot[8:0], ctx[3:0]}
    input  wire [31:0] hostdata,
    output wire [31:0] hostout,
    // Status
    output wire        busy,
    output wire        compute_done,
    output reg  [2:0]  sticky,     // {underflow, overflow, gate0}
    // E7 Replay Drain Streamer interface
    input  wire        drain_start,
    output reg         drain_busy,
    output reg         drain_done,
    output reg         rep_valid,
    output reg  [3:0]  rep_ctx,
    output reg  [7:0]  rep_lane,
    output reg  [2:0]  rep_flags,
    output reg  [14:0] rep_first_pc
);
    // E4: 24 barrel slots with odd read-to-writeback distance D = 17 < 24.
    // Slots 0..(ACTIVE_CTX-1) execute active rays; slots ACTIVE_CTX..23 act as
    // odd-parity guard slots (writeback masked off) so existing 16-context BAR0
    // host software works unchanged while closing 250 MHz timing via E3!
    localparam integer BARREL_NCTX = 24;
    localparam integer DISTANCE    = 17;

    // E1/F3: 5 explicitly independent 4096x27 NO_CHANGE URAM288 banks with OREG
    wire [26:0] prog_q [0:4];
    genvar pb;
    generate
        for (pb = 0; pb < 5; pb = pb + 1) begin : prog_banks
            champion_v2_progbank_ultra u_pbank (
                .clk (clk),
                .we  (iw && !core_busy && (ia[14:12] == pb[2:0])),
                .wa  (ia[11:0]),
                .ra  (pc[11:0]),
                .wd  (ins),
                .q   (prog_q[pb])
            );
        end
    endgenerate

    function [11:0] slot_bank_addr;
        input [8:0] slot_idx;
        input [4:0] ctx_idx;
        reg  [11:0] s_ext;
        begin
            s_ext = {3'd0, slot_idx};
            slot_bank_addr = (s_ext << 3) + (s_ext << 2) + {8'd0, ctx_idx[4:1]};
        end
    endfunction

    reg [14:0] pc, run_length;
    reg [4:0]  phase, ctxf, ctx0, ctx;
    reg [14:0] pcf, pc0, pc1;
    reg [2:0]  bank_self, bank_sel0;
    reg [26:0] op;
    reg        running, enf, en0, en;
    reg [DISTANCE-1:0] valid;
    reg [DISTANCE-1:0] active_pipe;
    reg [DISTANCE-1:0] dest_ok_pipe;
    reg [11:0] dst_addr [0:DISTANCE-1];
    reg [4:0]  dst_ctx  [0:DISTANCE-1];
    reg [14:0] pc_pipe  [0:DISTANCE-1];

    wire core_busy = running || enf || en0 || en || (|valid);
    assign busy = core_busy || drain_busy;

    reg core_busy_d;
    assign compute_done = core_busy_d && !core_busy;

    wire        commit         = valid[DISTANCE-1] && active_pipe[DISTANCE-1];
    wire        commit_we      = commit && dest_ok_pipe[DISTANCE-1];
    wire [11:0] completed_bank = dst_addr[DISTANCE-1];
    wire [4:0]  completed_ctx5 = dst_ctx[DISTANCE-1];
    wire [3:0]  completed_ctx  = completed_ctx5[3:0];
    wire [14:0] completed_pc   = pc_pipe[DISTANCE-1];

    wire [N_LANES-1:0] gate0, overflow, underflow;
    wire [N_LANES-1:0] any_fault_lane = gate0 | overflow | underflow;

    wire [26:0] fetched_op = (bank_sel0 < 3'd5) ? prog_q[bank_sel0] : 27'd0;

    integer i;
    always @(posedge clk) begin
        pcf             <= pc;
        pc0             <= pcf;
        pc1             <= pc0;
        bank_self       <= pc[14:12];
        bank_sel0       <= bank_self;
        ctxf            <= phase;
        ctx0            <= ctxf;
        ctx             <= ctx0;
        enf             <= running;
        en0             <= enf;
        en              <= en0;
        op              <= fetched_op;

        dst_addr[0]     <= slot_bank_addr(op[26:18], ctx);
        dst_ctx[0]      <= ctx;
        pc_pipe[0]      <= pc1;
        for (i = 1; i < DISTANCE; i = i + 1) begin
            dst_addr[i] <= dst_addr[i-1];
            dst_ctx[i]  <= dst_ctx[i-1];
            pc_pipe[i]  <= pc_pipe[i-1];
        end
        valid           <= {valid[DISTANCE-2:0], en};
        active_pipe     <= {active_pipe[DISTANCE-2:0], (ctx < ACTIVE_CTX[4:0])};
        dest_ok_pipe    <= {dest_ok_pipe[DISTANCE-2:0], (op[26:18] < 9'd336)};
        core_busy_d     <= core_busy;

        if (reset) begin
            pc           <= 15'd0;
            run_length   <= 15'd0;
            phase        <= 5'd0;
            running      <= 1'b0;
            enf          <= 1'b0;
            en0          <= 1'b0;
            en           <= 1'b0;
            valid        <= {DISTANCE{1'b0}};
            active_pipe  <= {DISTANCE{1'b0}};
            dest_ok_pipe <= {DISTANCE{1'b0}};
            core_busy_d  <= 1'b0;
            sticky       <= 3'd0;
        end else begin
            if (start && !core_busy && !drain_busy && (length != 15'd0)) begin
                pc         <= 15'd0;
                phase      <= 5'd0;
                running    <= 1'b1;
                run_length <= length;
                sticky     <= 3'd0;
            end else if (running) begin
                if (phase == (BARREL_NCTX - 1)) begin
                    phase <= 5'd0;
                    if (pc + 15'd1 == run_length) begin
                        running <= 1'b0;
                    end else begin
                        pc <= pc + 15'd1;
                    end
                end else begin
                    phase <= phase + 5'd1;
                end
            end
            if (commit) begin
                sticky <= sticky | {|underflow, |overflow, |gate0};
            end
        end
    end

    wire [11:0] host_bank_addr = slot_bank_addr(hostaddr[12:4], {1'b0, hostaddr[3:0]});
    wire [11:0] left_bank_addr = en ? slot_bank_addr(op[17:9], ctx) : host_bank_addr;
    wire        left_parity    = en ? ctx[0] : hostaddr[0];
    wire [11:0] right_bank_addr = slot_bank_addr(op[8:0], ctx);
    // F4: Select write address/data using flopped commit_we instead of combinational core_busy OR-tree
    wire [11:0] write_bank_addr = commit_we ? completed_bank : host_bank_addr;
    wire        write_parity    = commit_we ? completed_ctx5[0] : hostaddr[0];

    wire [31:0] readout [0:N_LANES-1];

    // E7 Per-(ctx, lane) fault tracking tables:
    //   fault_seen[lane][ctx]   (1 bit)
    //   fault_flags[lane][ctx]  (3 bits: {underflow, overflow, gate0})
    //   fault_pc[lane][ctx]     (15 bits: first offending PC)
    wire [15:0]      lane_fault_seen  [0:N_LANES-1];
    wire [16*3-1:0]  lane_fault_flags [0:N_LANES-1];
    wire [16*15-1:0] lane_fault_pc    [0:N_LANES-1];

    genvar g, k;
    generate
        for (g = 0; g < N_LANES; g = g + 1) begin : lanes
            wire [31:0] qa [0:1];
            wire [31:0] qb [0:1];
            wire [31:0] y;
            reg  [31:0] wb;
            wire [2:0]  rawflags;
            reg  [2:0]  status;

            wire        host_load_ok = !core_busy && load && (lane == g[7:0]) && (hostaddr[12:4] < 9'd336);
            wire        writegate    = commit_we || host_load_ok;
            wire [31:0] wd           = commit_we ? wb : hostdata;

            for (k = 0; k < 2; k = k + 1) begin : banks
                champion_v2_slotbank_ultra bank (
                    .clk (clk),
                    .we  (writegate && (write_parity == k[0])),
                    .wa  (write_bank_addr),
                    .ra  (left_bank_addr),
                    .rb  (right_bank_addr),
                    .wd  (wd),
                    .qa  (qa[k]),
                    .qb  (qb[k])
                );
            end

            reg        parity, parity1;
            reg [31:0] a0, a1, b0, b1;
            always @(posedge clk) begin
                parity  <= left_parity;
                parity1 <= parity;
                a0      <= qa[0];
                a1      <= qa[1];
                b0      <= qb[0];
                b1      <= qb[1];
            end

            // E2: Host readback taps registered a0/a1 so URAM OREG is absorbed.
            assign readout[g] = parity1 ? a1 : a0;

            reg [31:0] a, b;
            always @(posedge clk) begin
                a <= parity1 ? a1 : a0;
                b <= parity1 ? b1 : b0;
            end

            champion_v2_eml_math math (
                .clk       (clk),
                .a         (a),
                .b         (b),
                .result    (y),
                .domain    (rawflags[0]),
                .overflow  (rawflags[1]),
                .underflow (rawflags[2])
            );

            always @(posedge clk) begin
                wb     <= y;
                status <= rawflags;
            end

            assign {underflow[g], overflow[g], gate0[g]} = status;

            // E7 Per-lane 16-context fault tracker
            reg [15:0] f_seen;
            reg [2:0]  f_flags [0:15];
            reg [14:0] f_pc    [0:15];
            integer c_idx;

            always @(posedge clk) begin
                if (reset || (start && !core_busy && !drain_busy)) begin
                    f_seen <= 16'd0;
                    for (c_idx = 0; c_idx < 16; c_idx = c_idx + 1) begin
                        f_flags[c_idx] <= 3'd0;
                        f_pc[c_idx]    <= 15'd0;
                    end
                end else if (commit && any_fault_lane[g]) begin
                    if (!f_seen[completed_ctx]) begin
                        f_seen[completed_ctx]  <= 1'b1;
                        f_pc[completed_ctx]    <= completed_pc;
                        f_flags[completed_ctx] <= status;
                    end else begin
                        f_flags[completed_ctx] <= f_flags[completed_ctx] | status;
                    end
                end
            end

            assign lane_fault_seen[g] = f_seen;
            genvar c_g;
            for (c_g = 0; c_g < 16; c_g = c_g + 1) begin : pack_faults
                assign lane_fault_flags[g][c_g*3 +: 3]   = f_flags[c_g];
                assign lane_fault_pc[g][c_g*15 +: 15]    = f_pc[c_g];
            end
        end
    endgenerate

    // Registered lane mux for hostout
    reg [31:0] hostout_r;
    always @(posedge clk) begin
        if (lane < N_LANES[7:0]) begin
            hostout_r <= readout[lane];
        end else begin
            hostout_r <= 32'd0;
        end
    end
    assign hostout = hostout_r;

    // E7 Deterministic Replay Drain Scanner:
    // Scans ctx = 0..15, lane = 0..N_LANES-1 when granted by central SLR1 shell.
    reg [3:0] scan_ctx;
    reg [7:0] scan_lane;

    wire [5:0]  scan_ctx_x3  = ({2'b0, scan_ctx} << 1) + {2'b0, scan_ctx};
    wire [7:0]  scan_ctx_x15 = ({4'b0, scan_ctx} << 4) - {4'b0, scan_ctx};
    wire        cur_seen  = lane_fault_seen[scan_lane][scan_ctx];
    wire [2:0]  cur_flags = lane_fault_flags[scan_lane][scan_ctx_x3 +: 3];
    wire [14:0] cur_pc    = lane_fault_pc[scan_lane][scan_ctx_x15 +: 15];

    always @(posedge clk) begin
        if (reset) begin
            drain_busy   <= 1'b0;
            drain_done   <= 1'b0;
            rep_valid    <= 1'b0;
            rep_ctx      <= 4'd0;
            rep_lane     <= 8'd0;
            rep_flags    <= 3'd0;
            rep_first_pc <= 15'd0;
            scan_ctx     <= 4'd0;
            scan_lane    <= 8'd0;
        end else begin
            drain_done <= 1'b0;
            rep_valid  <= 1'b0;

            if (drain_start && !drain_busy && !core_busy) begin
                drain_busy <= 1'b1;
                scan_ctx   <= 4'd0;
                scan_lane  <= 8'd0;
            end else if (drain_busy) begin
                if (cur_seen) begin
                    rep_valid    <= 1'b1;
                    rep_ctx      <= scan_ctx;
                    rep_lane     <= scan_lane;
                    rep_flags    <= cur_flags;
                    rep_first_pc <= cur_pc;
                end

                if (scan_lane + 8'd1 == N_LANES[7:0]) begin
                    scan_lane <= 8'd0;
                    if (scan_ctx == 4'd15) begin
                        drain_busy <= 1'b0;
                        drain_done <= 1'b1;
                    end else begin
                        scan_ctx <= scan_ctx + 4'd1;
                    end
                end else begin
                    scan_lane <= scan_lane + 8'd1;
                end
            end
        end
    end
endmodule
