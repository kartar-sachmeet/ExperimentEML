// Test double only. Intentionally limited to this candidate's XPM contract.
module xpm_memory_sdpram #(
    parameter MEMORY_PRIMITIVE="", MEMORY_SIZE=0, CLOCKING_MODE="", ECC_MODE="",
    USE_MEM_INIT=1, ADDR_WIDTH_A=0, ADDR_WIDTH_B=0, WRITE_DATA_WIDTH_A=0,
    BYTE_WRITE_WIDTH_A=0, READ_DATA_WIDTH_B=0, READ_LATENCY_B=0,
    WRITE_MODE_B="", SIM_ASSERT_CHK=0
)(
    input wire clka, clkb, ena, wea, enb, rstb, regceb, sleep,
    input wire injectsbiterra, injectdbiterra,
    input wire [ADDR_WIDTH_A-1:0] addra,
    input wire [ADDR_WIDTH_B-1:0] addrb,
    input wire [63:0] dina,
    output reg [63:0] doutb,
    output wire sbiterrb, dbiterrb
);
    localparam bit OK_BLOCK = (MEMORY_PRIMITIVE=="block" && ADDR_WIDTH_A==10 && ADDR_WIDTH_B==10 &&
        (MEMORY_SIZE==65536 || MEMORY_SIZE==57344));
    localparam bit OK_ULTRA = (MEMORY_PRIMITIVE=="ultra" && ADDR_WIDTH_A==12 && ADDR_WIDTH_B==12 &&
        (MEMORY_SIZE==262144 || MEMORY_SIZE==57344));
    initial if (!(OK_BLOCK || OK_ULTRA) || CLOCKING_MODE!="common_clock" ||
        ECC_MODE!="no_ecc" || USE_MEM_INIT!=0 || WRITE_DATA_WIDTH_A!=64 ||
        BYTE_WRITE_WIDTH_A!=64 || READ_DATA_WIDTH_B!=64 || READ_LATENCY_B!=1 ||
        WRITE_MODE_B!="read_first" || SIM_ASSERT_CHK!=1)
        $fatal(1,"unexpected XPM parameters");
    reg [63:0] words [0:MEMORY_SIZE/64-1];
    always @(posedge clka) begin
        if (enb) begin
            if (32'(addrb) >= MEMORY_SIZE/64 || rstb || !regceb || sleep) $fatal(1,"read controls");
            doutb <= words[addrb];
        end
        if (ena && wea) begin
            if (32'(addra) >= MEMORY_SIZE/64 || sleep) $fatal(1,"write controls");
            words[addra] <= dina;
        end
    end
endmodule
