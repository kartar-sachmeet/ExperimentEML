`timescale 1ns/1ps

// Self-checking testbench verifying R3 Pillar 5 SparseCore on 32 Zipf-skewed DeepSeek-V3 MoE tokens
// (256 experts/token, top-8 deterministic sort + overlapped descriptor emission + 16-chip EP binning).
module tb_sparsecore;
    localparam N_TOK = 32;
    localparam N_EXP = 256;
    localparam K     = 8;
    localparam CAP   = 20;

    reg clk = 0;
    always #5 clk = ~clk;

    reg               rst = 1, batch_clear = 0;
    reg [7:0]         chip_capacity = CAP;
    reg               tok_start = 0, score_valid = 0, commit_tok = 0;
    reg [7:0]         expert_id_in = 0, tok_id_in = 0;
    reg signed [15:0] score_in = 0;

    wire              desc_valid;
    wire [7:0]        desc_tok_id, desc_expert_id, desc_dense_slot, max_chip_load;
    wire [3:0]        desc_dst_chip;
    wire              desc_dropped;
    wire [16*8-1:0]   chip_hist_flat;

    r3_sparsecore dut (
        .clk(clk), .rst(rst), .batch_clear(batch_clear), .chip_capacity(chip_capacity),
        .tok_start(tok_start), .score_valid(score_valid),
        .expert_id_in(expert_id_in), .score_in(score_in),
        .commit_tok(commit_tok), .tok_id_in(tok_id_in),
        .desc_valid(desc_valid), .desc_tok_id(desc_tok_id),
        .desc_expert_id(desc_expert_id), .desc_dst_chip(desc_dst_chip),
        .desc_dense_slot(desc_dense_slot), .desc_dropped(desc_dropped),
        .max_chip_load(max_chip_load), .chip_hist_flat(chip_hist_flat)
    );

    reg [15:0] SCORES [0:N_TOK*N_EXP-1];
    reg [31:0] DESCS  [0:N_TOK*K-1];
    reg [7:0]  HIST   [0:16];

    integer tok, e, desc_cnt, errors, c;
    reg [31:0] got_word, exp_word;

    always @(posedge clk) begin
        #1;
        if (!rst && desc_valid) begin
            got_word = {3'd0, desc_dropped, desc_tok_id, desc_expert_id, desc_dst_chip, desc_dense_slot};
            exp_word = DESCS[desc_cnt];
            if (got_word !== exp_word) begin
                $display("FAIL desc #%0d got=%08x exp=%08x", desc_cnt, got_word, exp_word);
                errors = errors + 1;
            end
            desc_cnt = desc_cnt + 1;
        end
    end

    initial begin
        $readmemh("scores.hex", SCORES);
        $readmemh("descs_ref.hex", DESCS);
        $readmemh("hist_ref.hex", HIST);

        desc_cnt = 0;
        errors   = 0;

        @(negedge clk);
        @(negedge clk);
        rst = 0;

        // Stream all 32 tokens x 256 experts back-to-back!
        // Descriptor emission for token t overlaps the first 8 cycles of token t+1!
        for (tok = 0; tok < N_TOK; tok = tok + 1) begin
            @(negedge clk);
            tok_start   = 1'b1;
            score_valid = 1'b0;
            commit_tok  = 1'b0;
            @(posedge clk);

            for (e = 0; e < N_EXP; e = e + 1) begin
                @(negedge clk);
                tok_start    = 1'b0;
                score_valid  = 1'b1;
                commit_tok   = 1'b0;
                expert_id_in = e[7:0];
                score_in     = $signed(SCORES[tok * N_EXP + e]);
                @(posedge clk);
            end

            @(negedge clk);
            score_valid = 1'b0;
            commit_tok  = 1'b1;
            tok_id_in   = tok[7:0];
            @(posedge clk);
        end

        // Drain final 8 descriptors of token 31
        @(negedge clk);
        commit_tok = 1'b0;
        repeat (10) @(posedge clk);
        #1;

        for (c = 0; c < 16; c = c + 1) begin
            if (chip_hist_flat[c*8 +: 8] !== HIST[c]) begin
                $display("FAIL hist chip=%0d got=%0d exp=%0d", c, chip_hist_flat[c*8 +: 8], HIST[c]);
                errors = errors + 1;
            end
        end
        if (max_chip_load !== HIST[16]) begin
            $display("FAIL max_chip_load got=%0d exp=%0d", max_chip_load, HIST[16]);
            errors = errors + 1;
        end

        if (errors == 0 && desc_cnt == N_TOK * K)
            $display("PASS PILLAR5 SparseCore: checked=%0d MoE top-8 descriptors + 16-chip histogram + skew-guard (0 differing bits, max_load=%0d)", desc_cnt, max_chip_load);
        else begin
            $display("ERROR PILLAR5 errors=%0d desc_cnt=%0d", errors, desc_cnt);
            $fatal(1);
        end
        $finish;
    end
endmodule
