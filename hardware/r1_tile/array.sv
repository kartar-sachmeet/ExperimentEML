// 16 groups of 16 independent dot products. FORMAT 0 Log8, 1 INT8, 2 BF16.
// The host supplies pre-encoded, bounded operands following r1_local/pe.sv.
module r1_array_row #(
    parameter integer FORMAT=0,
    localparam integer W = FORMAT == 2 ? 16 : 8
) (
    input wire clk, write, first, capture,
    input wire [3:0] write_term, term,
    input wire [W-1:0] weight, activation,
    output logic signed [31:0] result
);
    logic [W-1:0] store [0:15];
    wire [W-1:0] w = store[term];
    wire signed [31:0] sum;
    always_ff @(posedge clk) begin
        if (write) store[write_term] <= weight;
        if (capture) result <= sum;
    end
    generate
        if (FORMAT==0) log8 pe(clk, first, activation, w, sum);
        else if (FORMAT==1) int8 pe(clk, first, activation, w, sum);
        else if (FORMAT==2) bf16 pe(clk, first, activation, w, sum);
        else invalid_array_format invalid();
    endgenerate
endmodule

module r1_array #(
    parameter integer FORMAT=0,
    parameter bit EARLY_RELOAD=0,
    localparam integer W = FORMAT == 2 ? 16 : 8
) (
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

`ifdef PE_PIPE
    // One drain cycle to accumulate the registered final product.
    logic drain;
    always_ff @(posedge clk) drain <= !rst && last;
    wire finished = drain;
`else
    wire drain = 1'b0;
    wire finished = last;
`endif
    // After term 15, every remaining product is already in a register.
    // The sum and result bank survive a reload, even under backpressure.
    // EARLY_RELOAD allows writes at that boundary. A partial load still
    // clears loaded, so no issue can observe a partially updated matrix.
    // A pending reload has priority over starting another vector.
    assign weight_ready = !rst && term == 0 &&
                          (EARLY_RELOAD || (!drain && !complete && !occupied));
    assign x_ready = !rst && loaded && !drain && (!complete || slot) &&
                     (term != 0 || !weight_valid);
    assign out_valid = !rst && occupied;
    // The PEs free-run. Encoded zero is neutral in all three supported formats.
    // Keep sums live until the previous output bank has drained.
    wire [W-1:0] broadcast_x = issue ? x : '0;
    wire [511:0] groups [0:15];
    assign results = groups[out_group];

    for (genvar g=0; g<16; g=g+1) begin : group
        wire enable = write && load_index[7:4] == g;
        for (genvar lane=0; lane<16; lane=lane+1) begin : row
            r1_array_row #(.FORMAT(FORMAT)) u(
                .clk(clk), .write(enable), .first(first), .capture(capture),
                .write_term(load_index[3:0]), .term(term),
                .weight(weights[lane*W +: W]), .activation(broadcast_x),
                .result(groups[g][lane*32 +: 32])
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
            if (finished) complete <= 1;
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
