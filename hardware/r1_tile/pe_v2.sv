// One 16-term row. k>=64 is at most 64 Q14 units per term.
// 16*16384 and 16*64 require 20 and 12 signed bits including +endpoints.
module pe_v2 #(parameter [6:0] CUTOFF=80) (
    input wire clk, first, capture, x_live, x_sign,
    input wire [6:0] x_exp,
    input wire [7:0] w,
    output logic signed [19:0] result
);
    wire [7:0] k = {1'b0,x_exp} + {1'b0,w[6:0]} - 8'd1;
    wire live = x_live && (|w[6:0]) && !k[7] && k[6:0] <= CUTOFF;
    // Isolate the coefficient ROM, shift controls and negation on skips.
    wire [6:0] index_k = live ? k[6:0] : 7'd0;
    logic [14:0] coeff;
    always @* case (index_k[2:0])
        0: coeff=16384;
        1: coeff=15024;
        2: coeff=13777;
        3: coeff=12634;
        4: coeff=11585;
        5: coeff=10624;
        6: coeff=9742;
        7: coeff=8933;
    endcase
    wire [14:0] mag = live ? coeff >> index_k[6:3] : 15'd0;
    wire signed [15:0] value = (live && (x_sign ^ w[7])) ? -{1'b0,mag} : {1'b0,mag};
    wire small_term = index_k[6];
    logic signed [19:0] large_sum;
    logic signed [11:0] small_sum;
    wire signed [19:0] high_term = small_term ? 20'sd0 : {{4{value[15]}},value};
    wire signed [11:0] low_term = small_term ? value[11:0] : 12'sd0;
    always_ff @(posedge clk) begin
        if (first) begin
            large_sum <= high_term;
            small_sum <= low_term;
        end else if (live) begin
            if (small_term) small_sum <= small_sum + low_term;
            else large_sum <= large_sum + high_term;
        end
        if (capture) result <= large_sum + {{8{small_sum[11]}},small_sum};
    end
endmodule
