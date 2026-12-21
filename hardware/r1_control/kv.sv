// CAP is the number of positions per layer (1..65536).
// Each accepted request produces registered status in the following cycle.
// Faults are per request and leave the cache unchanged. rdata is meaningful
// only with rvalid. Reset invalidates all words without clearing the RAM.
module r1_kv #(parameter integer CAP=8) (
    input  wire        clk, rst, valid, write_en,
    input  wire [4:0]  layer,
    input  wire [15:0] pos,
    input  wire        is_v,
    input  wire [7:0]  channel,
    input  wire [63:0] wdata,
    output wire        ready,
    output reg         rvalid,
    output reg  [63:0] rdata,
    output reg         fault
);
    localparam integer WORDS = (CAP << 14) - (CAP << 11);
    localparam integer ROW_BITS = $clog2(WORDS) - 9;
    localparam integer COUNT_BITS = $clog2(CAP + 1) + 9;

    reg [63:0] ram [0:WORDS-1];
    // One past the written prefix, including space for the full sentinel.
    reg [COUNT_BITS-1:0] cursor [0:27];
    wire [COUNT_BITS-1:0] index_word = COUNT_BITS'({pos, is_v, channel});
    wire in_range = layer < 28 && {1'b0, pos} < 17'(CAP);
    wire [COUNT_BITS-1:0] limit = cursor[layer < 28 ? layer : 5'd0];
    wire legal = in_range && (write_en ? index_word == limit : index_word < limit);
    assign ready = !rst;
    wire accept = valid && ready;
    wire store = accept && legal && write_en;
    wire fetch = accept && legal && !write_en;

    // Position-major rows, 28 layers per position, 512 words per row.
    wire [ROW_BITS-1:0] p = ROW_BITS'(pos);
    wire [ROW_BITS-1:0] row = (p << 5) - (p << 2) + ROW_BITS'(layer);
    wire [ROW_BITS+8:0] addr = {row, is_v, channel};
    always @(posedge clk) begin
        if (store)
            ram[addr] <= wdata;
        else if (fetch)
            rdata <= ram[addr];
    end

    integer i;
    always @(posedge clk) begin
        rvalid <= fetch;
        fault <= accept && !legal;
        for (i = 0; i < 28; i = i + 1)
            if (rst)
                cursor[i] <= 0;
            else if (store && layer == i[4:0])
                cursor[i] <= limit + 1'b1;
    end
endmodule
