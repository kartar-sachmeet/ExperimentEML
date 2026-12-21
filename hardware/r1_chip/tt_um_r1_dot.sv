`default_nettype none

// First SKY130 paired 16-term dot wrapper (Tiny Tapeout pinout) over direct
// hardware/r1_local/pe.sv log8/int8 instances (no PE_PIPE).
// Opcodes on uio_in[3:0] (uio_in[7:4] ignored); enabled posedge clk executes:
//   0:     no-op; uo_out = {4'b1010, 1'b0, mode, loaded, done}
//   1:     start fresh 16-term dot, mode = ui_in[0] (0=Log8, 1=INT8);
//          when WITH_INT8 == 0, command 1 with ui_in[0] == 1 is ignored entirely
//   2:     load x = ui_in while active (overwrites pending x)
//   3:     commit w = ui_in iff active && loaded; 16th accepted pair sets done
//   4..7:  combinational read of signed 32-bit Q14 sum low..high byte if done, else 0
//   8:     combinational read of accepted pair count (0..16)
//   9..15: output 0; all reads leave state unchanged
module tt_um_r1_dot #(
    parameter integer WITH_INT8 = 1
) (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);
    assign uio_out = 8'h00;
    assign uio_oe  = 8'h00;

    wire [3:0] op = uio_in[3:0];
    wire _unused_ok = &{1'b0, uio_in[7:4]};

    logic       active;
    logic       loaded;
    logic       done;
    logic [4:0] count;
    logic [7:0] x_reg;

    wire start_allowed = (WITH_INT8 != 0) || !ui_in[0];
    wire cmd_start     = rst_n && ena && (op == 4'd1) && start_allowed;
    wire cmd_load      = rst_n && ena && (op == 4'd2) && active;
    wire cmd_commit    = rst_n && ena && (op == 4'd3) && active && loaded;
    wire first_term    = (count == 5'd0);
    wire last_term     = (count == 5'd15);

    wire               lane_mode;
    wire signed [31:0] log8_sum;
    wire signed [31:0] active_sum;

    wire       log8_en    = cmd_commit && !lane_mode;
    wire [7:0] log8_x     = log8_en ? x_reg : 8'd0;
    wire [7:0] log8_w     = log8_en ? ui_in : 8'd0;
    wire       log8_clear = !rst_n || cmd_start || (log8_en && first_term);

    log8 u_log8 (
        .clk   (clk),
        .clear (log8_clear),
        .x     (log8_x),
        .w     (log8_w),
        .sum   (log8_sum)
    );

    generate
        if (WITH_INT8 != 0) begin : gen_int8
            logic mode_reg;

            always_ff @(posedge clk) begin
                if (!rst_n) begin
                    mode_reg <= 1'b0;
                end else if (cmd_start) begin
                    mode_reg <= ui_in[0];
                end
            end

            assign lane_mode = mode_reg;

            wire               int8_en    = cmd_commit && mode_reg;
            wire signed [7:0]  int8_x     = int8_en ? $signed(x_reg) : 8'sd0;
            wire signed [7:0]  int8_w     = int8_en ? $signed(ui_in) : 8'sd0;
            wire               int8_clear = !rst_n || cmd_start || (int8_en && first_term);
            wire signed [31:0] int8_sum;

            int8 u_int8 (
                .clk   (clk),
                .clear (int8_clear),
                .x     (int8_x),
                .w     (int8_w),
                .sum   (int8_sum)
            );

            assign active_sum = mode_reg ? int8_sum : log8_sum;
        end else begin : gen_log8_only
            assign lane_mode  = 1'b0;
            assign active_sum = log8_sum;
        end
    endgenerate

    always_ff @(posedge clk) begin
        if (!rst_n) begin
            active <= 1'b0;
            loaded <= 1'b0;
            done   <= 1'b0;
            count  <= 5'd0;
            x_reg  <= 8'd0;
        end else if (ena) begin
            if (cmd_start) begin
                active <= 1'b1;
                loaded <= 1'b0;
                done   <= 1'b0;
                count  <= 5'd0;
                x_reg  <= 8'd0;
            end else if (cmd_load) begin
                x_reg  <= ui_in;
                loaded <= 1'b1;
            end else if (cmd_commit) begin
                loaded <= 1'b0;
                count  <= count + 5'd1;
                if (last_term) begin
                    active <= 1'b0;
                    done   <= 1'b1;
                end
            end
        end
    end

    wire [7:0] sum_b0 = active_sum[7:0];
    wire [7:0] sum_b1 = active_sum[15:8];
    wire [7:0] sum_b2 = active_sum[23:16];
    wire [7:0] sum_b3 = active_sum[31:24];

    logic [7:0] uo_val;
    always_comb begin
        case (op)
            4'd0:    uo_val = {4'b1010, 1'b0, lane_mode, loaded, done};
            4'd4:    uo_val = done ? sum_b0 : 8'h00;
            4'd5:    uo_val = done ? sum_b1 : 8'h00;
            4'd6:    uo_val = done ? sum_b2 : 8'h00;
            4'd7:    uo_val = done ? sum_b3 : 8'h00;
            4'd8:    uo_val = {3'b000, count};
            default: uo_val = 8'h00;
        endcase
    end

    assign uo_out = ena ? uo_val : 8'h00;
endmodule

`default_nettype wire
