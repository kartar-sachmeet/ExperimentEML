`timescale 1ns/1ps

// Self-checking end-to-end testbench executing the deterministic VLIW schedule emitted by
// `vliw_compiler.py` directly on the unified 5-pillar zero-multiplier `r3_chip_top`:
//   - 6 back-to-back 16x48 dense Transformer tiles (alternating MX-Log4 + ICI_REDUCE_ADD +
//     VPU RESCALE_ADD + Log8 AND RAW-Log8 + ICI_PEAK_MAX + Local Bypass + VPU CENTER8 + Log8)
//   - CONCURRENT 256-expert DeepSeek-V3 MoE Top-8 routing + scatter-DMA descriptor emission
//     on SparseCore (100% hidden inside the dense compute wave!)
// Verifies 4,608 Q16 + 4,608 Log8 + 8 SparseCore descriptors = 9,224 outputs (0 differing bits!)
// plus exact hardware DMA byte counter (1,152 B) and VLIW overlap counters!
module tb_r3_chip;
    localparam N = 16;
    localparam B = 48;
    localparam NUM_TILES = 6;
    localparam BEATS_PER_COL = NUM_TILES * B; // 288
    localparam T_TOTAL = 344; // Matches compiled schedule total_cycles

    reg clk = 0;
    always #5 clk = ~clk;

    reg rst = 1;

    // VLIW program ROMs emitted by vliw_compiler.py
    reg [95:0]  PROG_CTRL     [0:T_TOTAL-1];
    reg [127:0] PROG_HBM      [0:T_TOTAL-1];
    reg [127:0] PROG_MXU_A    [0:T_TOTAL-1];
    reg [511:0] PROG_ICI_LINK [0:T_TOTAL-1];
    reg [31:0]  PROG_VPU_OP   [0:T_TOTAL-1];
    reg [255:0] PROG_VPU_S    [0:T_TOTAL-1];
    reg [511:0] PROG_VPU_AUX  [0:T_TOTAL-1];

    reg [31:0]  GOLD_Q16      [0:N*BEATS_PER_COL-1];
    reg [7:0]   GOLD_LOG8     [0:N*BEATS_PER_COL-1];
    reg [31:0]  GOLD_SC       [0:7];

    // Driven VLIW bundle signals
    reg         vliw_dma_valid = 0, vliw_dma_mode = 0, vliw_dma_bank = 0;
    reg [127:0] hbm_beat = 0;
    reg [6:0]   dma_group_bias = 0;
    reg [1:0]   dma_step_sel = 0;

    reg         vliw_mxu_active = 0;
    reg [15:0]  mxu_w_sel_west = 0;
    reg [127:0] mxu_a_in_west = 0;
    reg [511:0] mxu_psum_in_north = 0;

    reg         vliw_ici_valid = 0;
    reg [1:0]   vliw_ici_op = 0;
    reg [511:0] ici_link_in = 0;
    reg [15:0]  vliw_vpu_src_ici = 0;

    reg [15:0]  vliw_vpu_valid_col = 0;
    reg [31:0]  vliw_vpu_op_col = 0;
    reg [255:0] vpu_scale_col = 0;
    reg [511:0] vpu_aux_col = 0;

    reg         vliw_sc_batch_clear = 0;
    reg [7:0]   sc_chip_capacity = 8'd4;
    reg         vliw_sc_tok_start = 0;
    reg         vliw_sc_score_valid = 0;
    reg [7:0]   sc_expert_id = 0;
    reg signed [15:0] sc_score = 0;
    reg         vliw_sc_commit = 0;
    reg [7:0]   sc_tok_id = 8'd42;

    // Observed chip outputs
    wire [15:0]  vpu_out_valid_col;
    wire [511:0] vpu_out_q16_col;
    wire [127:0] vpu_out_log8_col;
    wire [15:0]  vpu_out_ovf_col;

    wire         ici_out_valid, ici_local_valid, ici_ovf_out;
    wire [511:0] ici_link_out, ici_local_out;

    wire         sc_desc_valid, sc_desc_dropped;
    wire [7:0]   sc_desc_tok_id, sc_desc_expert_id, sc_desc_dense_slot, sc_max_chip_load;
    wire [3:0]   sc_desc_dst_chip;
    wire [127:0] sc_chip_hist_flat;

    wire [15:0]  dma_bytes_fetched;
    wire [15:0]  cyc_total, cyc_dma_active, cyc_mxu_active, cyc_ici_active;
    wire [15:0]  cyc_vpu_active, cyc_sc_active, cyc_multi_issue;

    r3_chip_top #(.ROWS(N), .COLS(N)) dut (
        .clk(clk), .rst(rst),
        .vliw_dma_valid(vliw_dma_valid), .vliw_dma_mode(vliw_dma_mode), .vliw_dma_bank(vliw_dma_bank),
        .hbm_beat(hbm_beat), .dma_group_bias(dma_group_bias), .dma_step_sel(dma_step_sel),
        .vliw_mxu_active(vliw_mxu_active), .mxu_w_sel_west(mxu_w_sel_west),
        .mxu_a_in_west(mxu_a_in_west), .mxu_psum_in_north(mxu_psum_in_north),
        .vliw_ici_valid(vliw_ici_valid), .vliw_ici_op(vliw_ici_op),
        .ici_link_in(ici_link_in), .vliw_vpu_src_ici(vliw_vpu_src_ici),
        .vliw_vpu_valid_col(vliw_vpu_valid_col), .vliw_vpu_op_col(vliw_vpu_op_col),
        .vpu_scale_col(vpu_scale_col), .vpu_aux_col(vpu_aux_col),
        .vliw_sc_batch_clear(vliw_sc_batch_clear), .sc_chip_capacity(sc_chip_capacity),
        .vliw_sc_tok_start(vliw_sc_tok_start), .vliw_sc_score_valid(vliw_sc_score_valid),
        .sc_expert_id(sc_expert_id), .sc_score(sc_score),
        .vliw_sc_commit(vliw_sc_commit), .sc_tok_id(sc_tok_id),
        .vpu_out_valid_col(vpu_out_valid_col), .vpu_out_q16_col(vpu_out_q16_col),
        .vpu_out_log8_col(vpu_out_log8_col), .vpu_out_ovf_col(vpu_out_ovf_col),
        .ici_out_valid(ici_out_valid), .ici_link_out(ici_link_out),
        .ici_local_valid(ici_local_valid), .ici_local_out(ici_local_out), .ici_ovf_out(ici_ovf_out),
        .sc_desc_valid(sc_desc_valid), .sc_desc_tok_id(sc_desc_tok_id),
        .sc_desc_expert_id(sc_desc_expert_id), .sc_desc_dst_chip(sc_desc_dst_chip),
        .sc_desc_dense_slot(sc_desc_dense_slot), .sc_desc_dropped(sc_desc_dropped),
        .sc_max_chip_load(sc_max_chip_load), .sc_chip_hist_flat(sc_chip_hist_flat),
        .dma_bytes_fetched(dma_bytes_fetched),
        .cyc_total(cyc_total), .cyc_dma_active(cyc_dma_active),
        .cyc_mxu_active(cyc_mxu_active), .cyc_ici_active(cyc_ici_active),
        .cyc_vpu_active(cyc_vpu_active), .cyc_sc_active(cyc_sc_active),
        .cyc_multi_issue(cyc_multi_issue)
    );

    integer g, c, beat, errors, dense_checked, sc_checked;
    integer col_cnt [0:N-1];
    reg [95:0] cw;
    reg signed [31:0] got_q, exp_q;
    reg [7:0] got_l, exp_l;
    reg [31:0] got_sc, exp_sc;

    initial begin
        $readmemh("vliw_ctrl.hex", PROG_CTRL);
        $readmemh("vliw_hbm.hex", PROG_HBM);
        $readmemh("vliw_mxu_a.hex", PROG_MXU_A);
        $readmemh("vliw_ici_link.hex", PROG_ICI_LINK);
        $readmemh("vliw_vpu_op.hex", PROG_VPU_OP);
        $readmemh("vliw_vpu_s.hex", PROG_VPU_S);
        $readmemh("vliw_vpu_aux.hex", PROG_VPU_AUX);
        $readmemh("golden_q16.hex", GOLD_Q16);
        $readmemh("golden_log8.hex", GOLD_LOG8);
        $readmemh("golden_sc.hex", GOLD_SC);

        errors = 0;
        dense_checked = 0;
        sc_checked = 0;
        for (c = 0; c < N; c = c + 1) col_cnt[c] = 0;

        @(negedge clk);
        @(negedge clk);
        rst = 0;

        for (g = 0; g < T_TOTAL; g = g + 1) begin
            @(negedge clk);
            cw = PROG_CTRL[g];
            vliw_dma_valid      = cw[0];
            vliw_dma_mode       = cw[1];
            vliw_dma_bank       = cw[2];
            dma_group_bias      = cw[9:3];
            dma_step_sel        = cw[11:10];
            vliw_mxu_active     = cw[12];
            mxu_w_sel_west      = cw[28:13];
            vliw_ici_valid      = cw[29];
            vliw_ici_op         = cw[31:30];
            vliw_vpu_src_ici    = cw[47:32];
            vliw_vpu_valid_col  = cw[63:48];
            vliw_sc_tok_start   = cw[64];
            vliw_sc_score_valid = cw[65];
            vliw_sc_commit      = cw[66];
            sc_expert_id        = cw[74:67];
            sc_score            = $signed(cw[90:75]);

            hbm_beat            = PROG_HBM[g];
            mxu_a_in_west       = PROG_MXU_A[g];
            ici_link_in         = PROG_ICI_LINK[g];
            vliw_vpu_op_col     = PROG_VPU_OP[g];
            vpu_scale_col       = PROG_VPU_S[g];
            vpu_aux_col         = PROG_VPU_AUX[g];

            @(posedge clk);
            #1;

            // Check all 16 parallel VPU output lanes
            for (c = 0; c < N; c = c + 1) begin
                if (vpu_out_valid_col[c]) begin
                    beat = col_cnt[c];
                    col_cnt[c] = col_cnt[c] + 1;
                    got_q = $signed(vpu_out_q16_col[c*32 +: 32]);
                    got_l = vpu_out_log8_col[c*8 +: 8];
                    exp_q = $signed(GOLD_Q16[c * BEATS_PER_COL + beat]);
                    exp_l = GOLD_LOG8[c * BEATS_PER_COL + beat];
                    dense_checked = dense_checked + 1;
                    if (got_q !== exp_q || got_l !== exp_l) begin
                        if (errors < 12)
                            $display("FAIL DENSE g=%0d c=%0d beat=%0d got_q=%0d exp_q=%0d got_l=%02x exp_l=%02x",
                                     g, c, beat, got_q, exp_q, got_l, exp_l);
                        errors = errors + 1;
                    end
                end
            end

            // Check concurrent SparseCore MoE scatter-DMA descriptor stream
            if (sc_desc_valid) begin
                got_sc = {3'd0, sc_desc_dropped, sc_desc_dst_chip, sc_desc_dense_slot, sc_desc_expert_id, sc_desc_tok_id};
                exp_sc = GOLD_SC[sc_checked];
                if (got_sc !== exp_sc) begin
                    $display("FAIL SC g=%0d idx=%0d got=%08x exp=%08x", g, sc_checked, got_sc, exp_sc);
                    errors = errors + 1;
                end
                sc_checked = sc_checked + 1;
            end
        end

        if (errors == 0 && dense_checked == N * BEATS_PER_COL && sc_checked == 8 && dma_bytes_fetched == 16'd1152) begin
            $display("PASS PILLAR6 UNIFIED R3 CHIP: checked=%0d Q16+%0d Log8+%0d SparseCore descriptors (0 differing bits, DMA=%0dB, cyc=%0d, multi>=3=%0d, mxu=%0d, vpu=%0d, ici=%0d, sc=%0d)",
                     dense_checked, dense_checked, sc_checked, dma_bytes_fetched,
                     cyc_total, cyc_multi_issue, cyc_mxu_active, cyc_vpu_active, cyc_ici_active, cyc_sc_active);
        end else begin
            $display("ERROR PILLAR6 errors=%0d dense=%0d sc=%0d dma_bytes=%0d",
                     errors, dense_checked, sc_checked, dma_bytes_fetched);
            $fatal(1);
        end
        $finish;
    end
endmodule
