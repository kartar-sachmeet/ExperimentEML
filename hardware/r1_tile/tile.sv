// One request port. Write a pair at index, or reduce pairs 0..index inclusive.
// FORMAT 0/1/2/3 fixes the operation at synthesis. 4 enables runtime selection.
module r1_tile #(parameter integer FORMAT = 4) (
    input wire clk, rst,
    input wire req_valid, output wire req_ready,
    input wire run, input wire [3:0] index,
    input wire [31:0] x, w,
    input wire [1:0] op, input wire minus,
    output wire rsp_valid, input wire rsp_ready,
    output logic signed [33:0] result, output logic error
);
    localparam [1:0] LOG8=0, INT8=1, BF16=2, LSE=3;
    typedef enum logic [2:0] {IDLE, SCAN, EXP_SUM, DRAIN, WAIT_LOG,
                              PIPE, CAPTURE, RESPONSE} state_t;
    state_t state;
    logic [63:0] pairs [0:15];
    logic [15:0] loaded;
    logic [3:0] addr, last, retired;
    logic [1:0] command;
    logic negative;
    wire [1:0] active = FORMAT == 4 ? command : FORMAT[1:0];
    wire [31:0] a, b;
    assign {a,b} = pairs[addr];
    assign req_ready = !rst && state == IDLE;
    assign rsp_valid = !rst && state == RESPONSE;
    wire [15:0] required_mask = 16'hffff >> (4'd15-index);

    // All dot PEs replace the running sum on the first term. Capture before
    // the next free-running update and hold the response independently.
    wire first = state == SCAN && addr == 0;
    wire signed [31:0] sl, si, sb;
    log8 pl(clk, first, a[7:0], b[7:0], sl);
    int8 pi(clk, first, a[7:0], b[7:0], si);
    bf16 pb(clk, first, a[15:0], b[15:0], sb);
    wire signed [31:0] dot = active == LOG8 ? sl : active == INT8 ? si :
                             active == BF16 ? sb : 32'sd0;

    wire term_valid, log_valid, domain_error;
    wire signed [33:0] maximum, lse;
    wire [35:0] total;
    wire finalize_sum = state == DRAIN && term_valid && retired == last;
    generate if (FORMAT == 4 || FORMAT == 3) begin : fused
        eml_fused_signed4_lane lane(
            .clk(clk), .rst(rst), .stall(1'b0),
            .in_valid(active == LSE && (state == SCAN || state == EXP_SUM)),
            .mode(state == SCAN ? 2'd0 : 2'd1), .op_neg(negative),
            .clear_acc(first), .x_in(a), .w_in(b), .ref_lse(maximum),
            .g_sign(1'b0), .g_zero(1'b0), .ln_abs_g(32'd0),
            .out_valid(term_valid), .out_mode(), .out_op_neg(), .term_grad(),
            .max_u(maximum), .sum_acc(total),
            .ln_start(finalize_sum), .ln_acc_in(total), .ln_max_in(maximum),
            .ln_valid(log_valid), .lse_out(lse), .ln_domain_error(domain_error)
        );
    end else begin : no_fused
        assign term_valid = 0;
        assign log_valid = 0;
        assign domain_error = 0;
        assign lse = 0;
    end endgenerate

    always_ff @(posedge clk) begin
        if (rst) begin
            state <= IDLE;
            loaded <= 0;
            error <= 0;
            result <= 0;
        end else case (state)
            IDLE: if (req_valid) begin
                if (!run) begin
                    pairs[index] <= {x,w};
                    loaded[index] <= 1;
                end else if ((loaded & required_mask) != required_mask) begin
                    error <= 1;
                    result <= 0;
                    state <= RESPONSE;
                end else begin
                    error <= 0;
                    command <= op;
                    negative <= minus;
                    last <= index;
                    addr <= 0;
                    retired <= 0;
                    state <= SCAN;
                end
            end
            SCAN: if (addr != last) addr <= addr + 1'b1;
                  else begin
                      addr <= 0;
                      if (active == LSE) state <= EXP_SUM;
`ifdef PE_PIPE
                      else state <= PIPE;
`else
                      else state <= CAPTURE;
`endif
                  end
            // Early terms can retire before the last issue. The final
            // out_valid coincides with the updated sum, ready for ln_start.
            EXP_SUM: begin
                if (term_valid) retired <= retired + 1'b1;
                if (addr == last) state <= DRAIN;
                else addr <= addr + 1'b1;
            end
            DRAIN: if (finalize_sum) state <= WAIT_LOG;
                   else if (term_valid) retired <= retired + 1'b1;
            WAIT_LOG: if (log_valid || domain_error) begin
                result <= domain_error ? 34'sd0 : lse;
                error <= domain_error;
                state <= RESPONSE;
            end
            PIPE: state <= CAPTURE;
            CAPTURE: begin
                result <= {{2{dot[31]}},dot};
                state <= RESPONSE;
            end
            RESPONSE: if (rsp_ready) state <= IDLE;
        endcase
    end
endmodule
