// b1i_engine.v -- B1 compute tile behind the B2 streamer's consumer port (Claude). Verilog-2005,
// no '*' operator.
//
// One tile of at most KMAX = 32 gates over NC = 24 contexts. Descriptor modes, within the audited
// B2 contract (mode 0: write 0 beats; modes 1 and 2: write beats == read beats):
//   0 LOAD+COMPUTE  image = [header | program | records | input (3 beats) | seed (3 beats)]
//                   header word 0 = {seed_mode[8], K[7:0]}. A load that stops before the seed slot
//                   runs the forward pass; a load that includes it runs forward recompute (tape to
//                   URAM), seeds the adjoint, and runs the reverse sweep with per-gate gradient
//                   reduction over the 24 contexts.
//   1 EMIT          writes what the last compute holds: forward -> output vector (3 beats);
//                   backward -> input adjoint (3 beats) then records {w, m, v, g} (K/2 beats).
//                   Its read beats (the slot it overwrites) are not used.
//   2 ADAMW         read records {w, m, v, g}, run b1i_adamw per parameter, write {w', m', v', 0}.
// seed_mode 0: seed_c = (y_c - target_c) / 16 (dL/dy for L = sum (y - t)^2 / 32); 1: seed slot is
// the adjoint itself.
`default_nettype none

module b1i_uram #(parameter W = 68, parameter AB = 10) (
    input wire clk, input wire we, input wire [AB-1:0] wa, input wire [W-1:0] wd,
    input wire re, input wire [AB-1:0] ra, output reg [W-1:0] rd);
    (* ram_style = "ultra" *) reg [W-1:0] mem [0:(1<<AB)-1];
    reg [W-1:0] q;
    always @(posedge clk) begin
        if (we) mem[wa] <= wd;
        if (re) q <= mem[ra];
        rd <= q;
    end
endmodule

module b1i_engine #(parameter DW = 256, parameter TB = 11, parameter ND = 6)(
    input  wire          clk,
    input  wire          rst,
    input  wire          start,
    input  wire [ND:0]   n_tiles,
    input  wire [9:0]    step_index,
    input  wire [4:0]    lr_shift,
    input  wire [4:0]    wd_shift,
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
    output reg  [ND:0]   tiles_done,
    output reg           fault,
    output reg  [31:0]   n_compute,    // cycles serving LOAD+COMPUTE descriptors
    output reg  [31:0]   n_adam,       // cycles serving ADAMW descriptors
    output reg  [31:0]   n_emit,       // cycles serving EMIT descriptors
    output reg  [31:0]   n_wait        // cycles waiting for a tile (HBM latency or write drain)
);
    localparam NC = 24;
    localparam S_IDLE = 4'd0, S_LOAD = 4'd1, S_FWD = 4'd2, S_DRAIN = 4'd3, S_SEED = 4'd4, S_REV = 4'd5,
               S_RDRAIN = 4'd6, S_EMIT = 4'd7, S_OPT = 4'd8, S_OPTW = 4'd9, S_FIN = 4'd10;

    reg [3:0]    st;
    reg          running, hf, bwd, smode, pend_bwd;
    reg [1:0]    md;
    reg [ND:0]   t;
    reg [TB:0]   rd_n, wr_n, li, la, eb;
    reg [5:0]    K;

    // ---------------- local tile state
    reg [4:0]  prog [0:31];
    reg [31:0] h [0:NC-1];          // activations, then adjoints
    reg [31:0] sd [0:NC-1];         // seed slot (targets or adjoint)
    reg [31:0] wE [0:15], wO [0:15], mE [0:15], mO [0:15], vE [0:15], vO [0:15], gE [0:15], gO [0:15];

    // image offsets from K
    wire [5:0] PB = (K + 6'd7) >> 3;
    wire [5:0] RB = (K + 6'd1) >> 1;
    wire [6:0] o_rec = 7'd1 + PB;
    wire [6:0] o_inp = o_rec + RB;
    wire [6:0] o_sd  = o_inp + 7'd3;
    wire [6:0] o_end = o_sd + 7'd3;

    // ---------------- read port (LOAD): one beat per cycle, data two cycles later
    wire   loading = (st == S_LOAD) && (li < rd_n);
    assign c_re = loading;
    assign c_ra = {hf, li[TB-1:0]};
    reg        lv1, lv2;
    reg [TB:0] lx1, lx2;

    // ---------------- token sweep (forward / reverse)
    reg        sw;               // sweep active
    reg        sw_rev, sub;
    reg [5:0]  sk;
    reg [4:0]  sc;
    wire [1:0] tok_op = sw_rev ? (sub ? 2'd2 : 2'd1) : 2'd0;
    wire [9:0] tok_ta = ({4'd0, sk} << 4) + ({4'd0, sk} << 3) + {5'd0, sc};   // k * 24 + c
    // tags P1..P9
    reg [8:0]  tv;
    reg [1:0]  top [1:9];
    reg [5:0]  tk  [1:9];
    reg [4:0]  tcx [1:9];
    reg [9:0]  tta [1:9];
    integer i, j, ia, ib, ic, jc;

    wire [67:0] tape_q;
    wire [67:0] trace;
    wire [31:0] cell_y;
    reg  [31:0] ca, cb;
    always @* begin
        ca = 32'd0; cb = 32'd0;
        if (top[2] == 2'd0) begin
            for (ia = 0; ia < 16; ia = ia + 1) if (prog[tk[2]][4:1] == ia) ca = prog[tk[2]][0] ? wO[ia] : wE[ia];
            for (ia = 0; ia < NC; ia = ia + 1) if (tcx[2] == ia) cb = h[ia];
        end else begin
            for (ia = 0; ia < NC; ia = ia + 1) if (tcx[2] == ia) ca = h[ia];
        end
    end
    b1i_cell cell(clk, top[2], ca, cb, tape_q, cell_y, trace);
    b1i_uram #(.W(68), .AB(10)) tape(clk, tv[8] && top[9] == 2'd0, tta[9], trace, sw, tok_ta, tape_q);

    // gradient reduction over contexts
    wire        gr_ready;
    wire [31:0] gr;
    b1i_reduce24 red(clk, rst, tv[8] && top[9] == 2'd1, cell_y, gr_ready, gr);
    reg  [5:0]  kg, ng;

    // seed adder: (y - target) then exponent - 4
    reg  [4:0]  sdc;
    reg         sdv, sd1, sd2;
    reg  [4:0]  sdc1, sdc2;
    reg  [31:0] sa, sb;
    wire [31:0] sres;
    b1i_add2 seed_add(clk, sa, sb, sres);
    always @* begin
        sa = 32'd0; sb = 32'd0;
        for (ib = 0; ib < NC; ib = ib + 1) if (sdc == ib) begin sa = h[ib]; sb = sd[ib] ^ 32'h80000000; end
    end
    wire [31:0] sres4 = (sres[30:23] <= 8'd4) ? 32'd0 : {sres[31], sres[30:23] - 8'd4, sres[22:0]};

    // optimizer
    reg  [5:0]  op_p;
    reg         ad_go;
    reg  [31:0] aw_, am_, av_, ag_;
    wire        ad_done;
    wire [31:0] wn, mn, vn;
    b1i_adamw adam(clk, rst, ad_go, aw_, am_, av_, ag_, step_index, lr_shift, wd_shift, ad_done, wn, mn, vn);

    assign c_idx = t[ND-1:0];
    wire th  = t[0];
    wire can = running && (st == S_IDLE) && (t < n_tiles) && rb_full[th] && wb_free[th];

    // emit beat contents
    reg [DW-1:0] ebeat;
    reg [TB:0]   er;
    always @* begin
        ebeat = {DW{1'b0}};
        er = eb - 3'd3;
        if (md == 2'd2) begin
            for (ic = 0; ic < 16; ic = ic + 1) if (eb[3:0] == ic && eb[TB:4] == 0)
                ebeat = {32'd0, vO[ic], mO[ic], wO[ic], 32'd0, vE[ic], mE[ic], wE[ic]};
        end else if (eb < 3) begin
            for (ic = 0; ic < 8; ic = ic + 1) for (jc = 0; jc < NC; jc = jc + 1)
                if (jc == ({3'd0, eb[1:0]} << 3) + ic) ebeat[(ic<<5) +: 32] = h[jc];
        end else begin
            for (ic = 0; ic < 16; ic = ic + 1) if (er[3:0] == ic && er[TB:4] == 0)
                ebeat = {gO[ic], vO[ic], mO[ic], wO[ic], gE[ic], vE[ic], mE[ic], wE[ic]};
        end
    end

    // ---------------- control
    always @(posedge clk) begin
        c_start <= 1'b0; c_done <= 1'b0; c_we <= 1'b0; ad_go <= 1'b0;
        if (rst) begin
            st <= S_IDLE; running <= 1'b0; t <= 0; tiles_done <= 0; fault <= 1'b0; sw <= 1'b0; tv <= 0;
            lv1 <= 1'b0; lv2 <= 1'b0; sdv <= 1'b0; sd1 <= 1'b0; sd2 <= 1'b0; pend_bwd <= 1'b0;
            n_compute <= 0; n_adam <= 0; n_emit <= 0; n_wait <= 0;
        end else begin
            if (start) begin running <= 1'b1; t <= 0; tiles_done <= 0; end
            // accounting
            if (st != S_IDLE) begin
                if (md == 2'd0) n_compute <= n_compute + 1;
                else if (md == 2'd1) n_emit <= n_emit + 1;
                else n_adam <= n_adam + 1;
            end else if (running && t < n_tiles && !can) n_wait <= n_wait + 1;

            // tag pipeline
            tv <= {tv[7:0], sw};
            top[1] <= tok_op; tk[1] <= sk; tcx[1] <= sc; tta[1] <= tok_ta;
            for (i = 2; i <= 9; i = i + 1) begin top[i] <= top[i-1]; tk[i] <= tk[i-1]; tcx[i] <= tcx[i-1]; tta[i] <= tta[i-1]; end
            if (tv[1] && top[2] == 2'd0 && (cb[31] || cb[30:23] == 8'd0)) fault <= 1'b1;   // ln of a non-positive value

            // load pipeline
            lv1 <= loading; lx1 <= li; lv2 <= lv1; lx2 <= lx1;
            if (loading) li <= li + 1'b1;
            if (lv2) begin
                la <= la + 1'b1;
                if (md == 2'd2) begin
                    for (i = 0; i < 16; i = i + 1) if (lx2[3:0] == i && lx2[TB:4] == 0) begin
                        wE[i] <= c_rd[31:0];    mE[i] <= c_rd[63:32];   vE[i] <= c_rd[95:64];   gE[i] <= c_rd[127:96];
                        wO[i] <= c_rd[159:128]; mO[i] <= c_rd[191:160]; vO[i] <= c_rd[223:192]; gO[i] <= c_rd[255:224];
                    end
                end else if (lx2 == 0) begin
                    K <= c_rd[5:0]; smode <= c_rd[8];
                    if (c_rd[7:0] == 0 || c_rd[7:0] > 8'd32) fault <= 1'b1;
                end else if (lx2 < o_rec) begin
                    for (i = 0; i < 8; i = i + 1) for (j = 0; j < 32; j = j + 1)
                        if (j == ((lx2 - 1'b1) << 3) + i) prog[j] <= c_rd[(i<<5) +: 5];
                end else if (lx2 < o_inp) begin
                    for (i = 0; i < 16; i = i + 1) if (lx2 - o_rec == i) begin
                        wE[i] <= c_rd[31:0];    mE[i] <= c_rd[63:32];   vE[i] <= c_rd[95:64];   gE[i] <= c_rd[127:96];
                        wO[i] <= c_rd[159:128]; mO[i] <= c_rd[191:160]; vO[i] <= c_rd[223:192]; gO[i] <= c_rd[255:224];
                    end
                end else if (lx2 < o_sd) begin
                    for (i = 0; i < 8; i = i + 1) for (j = 0; j < NC; j = j + 1)
                        if (j == ((lx2 - o_inp) << 3) + i) h[j] <= c_rd[(i<<5) +: 32];
                end else begin
                    for (i = 0; i < 8; i = i + 1) for (j = 0; j < NC; j = j + 1)
                        if (j == ((lx2 - o_sd) << 3) + i) sd[j] <= c_rd[(i<<5) +: 32];
                end
            end

            // sweep counters
            if (sw) begin
                if (!sw_rev) begin
                    if (sc == NC - 1) begin
                        sc <= 0;
                        if (sk == K - 1'b1) sw <= 1'b0; else sk <= sk + 1'b1;
                    end else sc <= sc + 1'b1;
                end else begin
                    sub <= !sub;
                    if (sub) begin
                        if (sc == NC - 1) begin
                            sc <= 0;
                            if (sk == 0) sw <= 1'b0; else sk <= sk - 1'b1;
                        end else sc <= sc + 1'b1;
                    end
                end
            end
            // cell results
            if (tv[8]) begin
                for (i = 0; i < NC; i = i + 1)
                    if (tcx[9] == i && top[9] != 2'd1) h[i] <= cell_y;
            end
            if (gr_ready) begin
                for (i = 0; i < 32; i = i + 1) if (prog[kg] == i) begin
                    if (i[0]) gO[i>>1] <= gr; else gE[i>>1] <= gr;
                end
                kg <= kg - 1'b1; ng <= ng + 1'b1;
            end
            // seed adder pipeline
            sd1 <= sdv; sdc1 <= sdc; sd2 <= sd1; sdc2 <= sdc1;
            if (sdv) begin if (sdc == NC - 1) sdv <= 1'b0; else sdc <= sdc + 1'b1; end
            if (sd2) for (i = 0; i < NC; i = i + 1) if (sdc2 == i) h[i] <= sres4;

            case (st)
                S_IDLE: if (can) begin
                    c_start <= 1'b1; c_start_h <= th; t <= t + 1'b1;
                    hf <= th; md <= c_mode; rd_n <= c_rd_beats; wr_n <= c_wr_beats; li <= 0; la <= 0; eb <= 0;
                    st <= (c_mode == 2'd1) ? S_EMIT : S_LOAD;
                end
                S_LOAD: if (la == rd_n && !lv1 && !lv2) begin
                    if (md == 2'd2) begin
                        K <= rd_n[4:0] << 1; op_p <= 0; st <= S_OPT;
                    end else begin
                        bwd <= (rd_n == {{(TB-6){1'b0}}, o_end});
                        if (rd_n != {{(TB-6){1'b0}}, o_sd} && rd_n != {{(TB-6){1'b0}}, o_end}) fault <= 1'b1;
                        sw <= 1'b1; sw_rev <= 1'b0; sk <= 0; sc <= 0; sub <= 1'b0;
                        st <= S_FWD;
                    end
                end
                S_FWD: if (!sw && tv == 0) begin
                    if (bwd) begin
                        if (smode) begin
                            for (i = 0; i < NC; i = i + 1) h[i] <= sd[i];
                            st <= S_SEED;
                        end else begin
                            sdv <= 1'b1; sdc <= 0; st <= S_SEED;
                        end
                    end else begin
                        pend_bwd <= 1'b0; st <= S_FIN;
                    end
                end
                S_SEED: if (!sdv && !sd1 && !sd2) begin
                    sw <= 1'b1; sw_rev <= 1'b1; sk <= K - 1'b1; sc <= 0; sub <= 1'b0;
                    kg <= K - 1'b1; ng <= 0; st <= S_REV;
                end
                S_REV: if (!sw && tv == 0 && ng == K) begin pend_bwd <= 1'b1; st <= S_FIN; end
                S_OPT: begin
                    aw_ <= op_p[0] ? wO[op_p[4:1]] : wE[op_p[4:1]];
                    am_ <= op_p[0] ? mO[op_p[4:1]] : mE[op_p[4:1]];
                    av_ <= op_p[0] ? vO[op_p[4:1]] : vE[op_p[4:1]];
                    ag_ <= op_p[0] ? gO[op_p[4:1]] : gE[op_p[4:1]];
                    ad_go <= 1'b1; st <= S_OPTW;
                end
                S_OPTW: if (ad_done) begin
                    if (op_p[0]) begin wO[op_p[4:1]] <= wn; mO[op_p[4:1]] <= mn; vO[op_p[4:1]] <= vn; gO[op_p[4:1]] <= 32'd0; end
                    else         begin wE[op_p[4:1]] <= wn; mE[op_p[4:1]] <= mn; vE[op_p[4:1]] <= vn; gE[op_p[4:1]] <= 32'd0; end
                    if (op_p == K - 1'b1) begin eb <= 0; st <= S_EMIT; end
                    else begin op_p <= op_p + 1'b1; st <= S_OPT; end
                end
                S_EMIT: begin
                    if (eb < wr_n) begin
                        c_we <= 1'b1; c_wa <= {hf, eb[TB-1:0]}; c_wd <= ebeat; eb <= eb + 1'b1;
                    end else begin
                        if (md == 2'd1 && wr_n != (pend_bwd ? {{(TB-5){1'b0}}, RB} + 3'd3 : 3'd3)) fault <= 1'b1;
                        st <= S_FIN;
                    end
                end
                S_FIN: begin
                    c_done <= 1'b1; c_done_h <= hf; tiles_done <= tiles_done + 1'b1; st <= S_IDLE;
                end
                default: st <= S_IDLE;
            endcase
        end
    end
endmodule
