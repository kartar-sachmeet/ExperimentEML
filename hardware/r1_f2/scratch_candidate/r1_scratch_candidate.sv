`timescale 1ns/1ps
// Direct32 paged executor only. Inputs are the existing queued port signals.
// Bound depth per macro to encourage two wide BRAMs instead of narrow strips.
module r1_scratch_candidate #(parameter integer LATENCY=1) (
    input wire clk, rst, we,
    input wire [18:0] rd, wr,
    input wire [63:0] wd,
    output wire [63:0] mem
);
    localparam integer WORDS = 316288;
`ifdef R1_ULTRA_SCRATCH
    localparam integer BANK_WORDS = 4096;
    localparam integer BANK_ADDR_W = 12;
    localparam integer BANK_SEL_W = 7;
    localparam MEM_PRIM = "ultra";
`else
    localparam integer BANK_WORDS = 1024;
    localparam integer BANK_ADDR_W = 10;
    localparam integer BANK_SEL_W = 9;
    localparam MEM_PRIM = "block";
`endif
    localparam integer BANKS = (WORDS + BANK_WORDS - 1) / BANK_WORDS;
    wire [63:0] q [0:BANKS-1];
    reg [BANK_SEL_W-1:0] read_bank;
    always @(posedge clk) read_bank <= rd[18:BANK_ADDR_W];
    if (LATENCY == 2) begin : registered_output
        reg [63:0] mem_q;
        always @(posedge clk) mem_q <= q[read_bank];
        assign mem = mem_q;
    end else if (LATENCY == 1) begin : direct_output
        assign mem = q[read_bank];
    end else initial $fatal(1,"unsupported scratch latency");

    wire commit = we && !rst && wr < 19'(WORDS);
    for (genvar b=0; b<BANKS; b=b+1) begin : bank
        localparam integer ROWS = b == BANKS-1 ? WORDS - b*BANK_WORDS : BANK_WORDS;
        wire write_bank = commit && wr[18:BANK_ADDR_W] == b;
        wire read_enable = rd[18:BANK_ADDR_W] == b;
        xpm_memory_sdpram #(
            .MEMORY_PRIMITIVE(MEM_PRIM), .MEMORY_SIZE(ROWS*64),
            .CLOCKING_MODE("common_clock"), .ECC_MODE("no_ecc"),
            .USE_MEM_INIT(0), .ADDR_WIDTH_A(BANK_ADDR_W), .ADDR_WIDTH_B(BANK_ADDR_W),
            .WRITE_DATA_WIDTH_A(64), .BYTE_WRITE_WIDTH_A(64),
            .READ_DATA_WIDTH_B(64), .READ_LATENCY_B(1),
            .WRITE_MODE_B("read_first"), .SIM_ASSERT_CHK(1)
        ) storage (
            .clka(clk), .clkb(clk), .ena(write_bank), .wea(write_bank),
            .addra(wr[BANK_ADDR_W-1:0]), .dina(wd),
            .enb(read_enable), .addrb(rd[BANK_ADDR_W-1:0]), .doutb(q[b]),
            .rstb(1'b0), .regceb(1'b1), .sleep(1'b0),
            .injectsbiterra(1'b0), .injectdbiterra(1'b0),
            .sbiterrb(), .dbiterrb()
        );
    end
endmodule
