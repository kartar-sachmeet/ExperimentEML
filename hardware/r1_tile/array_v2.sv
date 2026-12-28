// Same serialized load, issue and drain protocol as r1_array (direct).
module r1_array_v2 #(parameter [6:0] CUTOFF=80, localparam integer W=8) (
    input wire clk, rst,
    // 256 ordered beats per matrix: group outer, term inner, lane 0 low.
    input wire weight_valid, output wire weight_ready,
    input wire [16*W-1:0] weights,
    // 16 accepted activation beats per vector. No padding beats on stalls.
    input wire x_valid, output wire x_ready, input wire [W-1:0] x,
    // 16 groups per vector. Each lane returns signed Q14 in 32 bits.
    output wire out_valid, input wire out_ready,
    output logic [3:0] out_group, output wire [511:0] results
);
    logic [7:0] load_index;
    logic [3:0] term;
    logic loaded, complete, occupied;
    wire take = out_valid && out_ready;
    wire release_bank = take && out_group == 15;
    wire slot = !occupied || release_bank;
    wire capture = complete && slot;
    wire write = weight_valid && weight_ready;
    wire issue = x_valid && x_ready;
    wire first = issue && term == 0;
    wire last = issue && term == 15;

    assign weight_ready = !rst && term == 0 && !complete && !occupied;
    assign x_ready = !rst && loaded && (!complete || slot) &&
                     (term != 0 || !weight_valid);
    assign out_valid = !rst && occupied;

    wire x_live = issue && (|x[6:0]);
    wire [6:0] x_exp = x[6:0] - 7'd1;
    wire [319:0] groups [0:15];
    wire [319:0] selected = groups[out_group];
    for (genvar i=0; i<16; i=i+1) begin : extend
        assign results[i*32 +: 32] = {{12{selected[i*20+19]}},selected[i*20 +: 20]};
    end

    for (genvar g=0; g<16; g=g+1) begin : group
        wire enable = write && load_index[7:4] == g;
        for (genvar lane=0; lane<16; lane=lane+1) begin : row
            r1_row_v2 #(.CUTOFF(CUTOFF)) u(
                .clk(clk), .write(enable), .first(first), .capture(capture),
                .write_term(load_index[3:0]), .term(term),
                .weight(weights[lane*8 +: 8]), .x_live(x_live),
                .x_exp(x_exp), .x_sign(x[7]), .result(groups[g][lane*20 +: 20])
            );
        end
    end

    always_ff @(posedge clk) begin
        if (rst) begin
            load_index <= 0;
            loaded <= 0;
            term <= 0;
            complete <= 0;
            occupied <= 0;
            out_group <= 0;
        end else begin
            if (write) begin
                loaded <= load_index == 255;
                load_index <= load_index + 1'b1;
            end
            if (issue) term <= term + 1'b1;
            if (last) complete <= 1;
            else if (capture) complete <= 0;
            if (capture) begin
                occupied <= 1;
                out_group <= 0;
            end else if (take) begin
                out_group <= out_group + 1'b1;
                if (release_bank) occupied <= 0;
            end
        end
    end
endmodule

module r1_row_v2 #(parameter [6:0] CUTOFF=80) (
    input wire clk, write, first, capture, x_live, x_sign,
    input wire [3:0] write_term, term,
    input wire [7:0] weight,
    input wire [6:0] x_exp,
    output wire signed [19:0] result
);
    logic [7:0] store [0:15];
    always_ff @(posedge clk) if (write) store[write_term] <= weight;
    pe_v2 #(.CUTOFF(CUTOFF)) pe(.w(store[term]), .*);
endmodule
