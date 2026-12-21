`timescale 1ns/1ps
// Direct32 paged executor only. Inputs are the existing queued port signals.
// Bound depth per macro to encourage two wide BRAMs instead of narrow strips.
module r1_scratch_candidate (
    input wire clk, rst, we,
    input wire [18:0] rd, wr,
    input wire [63:0] wd,
    output wire [63:0] mem
);
    localparam integer WORDS = 316288;
    localparam integer BANKS = (WORDS + 1023) / 1024;
    wire [63:0] q [0:BANKS-1];
    reg [8:0] read_bank;
    always @(posedge clk) read_bank <= rd[18:10];
    assign mem = q[read_bank];

    wire commit = we && !rst && wr < 19'(WORDS);
    for (genvar b=0; b<BANKS; b=b+1) begin : bank
        localparam integer ROWS = b == BANKS-1 ? WORDS - b*1024 : 1024;
        wire write_bank = commit && wr[18:10] == b;
        wire read_enable = rd[18:10] == b;
        xpm_memory_sdpram #(
            .MEMORY_PRIMITIVE("block"), .MEMORY_SIZE(ROWS*64),
            .CLOCKING_MODE("common_clock"), .ECC_MODE("no_ecc"),
            .USE_MEM_INIT(0), .ADDR_WIDTH_A(10), .ADDR_WIDTH_B(10),
            .WRITE_DATA_WIDTH_A(64), .BYTE_WRITE_WIDTH_A(64),
            .READ_DATA_WIDTH_B(64), .READ_LATENCY_B(1),
            .WRITE_MODE_B("read_first"), .SIM_ASSERT_CHK(1)
        ) storage (
            .clka(clk), .clkb(clk), .ena(write_bank), .wea(write_bank),
            .addra(wr[9:0]), .dina(wd),
            .enb(read_enable), .addrb(rd[9:0]), .doutb(q[b]),
            .rstb(1'b0), .regceb(1'b1), .sleep(1'b0),
            .injectsbiterra(1'b0), .injectdbiterra(1'b0),
            .sbiterrb(), .dbiterrb()
        );
    end
endmodule
