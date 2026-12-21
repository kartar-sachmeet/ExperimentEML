// Convert the executor's word lookup into a single aligned DDR read.
// rom_valid/address are held until rom_ready. DDR image is immutable per reset.
module r1_f2_rom(
    input logic clk, rst, rom_valid,
    input logic [31:0] rom_addr,
    output logic rom_ready, rom_error,
    output logic [63:0] rom_data,
    output logic [35:0] araddr, output logic arvalid, input logic arready,
    input logic [511:0] rdata, input logic [1:0] rresp,
    input logic rvalid, rlast, output logic rready
);
    typedef enum logic [1:0] {IDLE, WAIT_R, DRAIN, FAIL} state_t;
    state_t state;
    logic [28:0] tag;
    logic [511:0] line;
    logic valid;
    wire hit = valid && tag == rom_addr[31:3];
    assign araddr = {2'b01, rom_addr[30:3], 6'b0};
    assign arvalid = !rst && state == IDLE && rom_valid && !hit && !rom_addr[31];
    assign rready = !rst && (state == WAIT_R || state == DRAIN);
    assign rom_error = state == FAIL || rom_addr[31];
    assign rom_ready = !rst && rom_valid && (state == FAIL || (state == IDLE && (hit || rom_addr[31])));
    assign rom_data = line[rom_addr[2:0]*64 +: 64];
    always_ff @(posedge clk) begin
        if (rst) begin
            state <= IDLE;
            valid <= 0;
        end else case (state)
            IDLE: if (arvalid && arready) begin
                tag <= rom_addr[31:3];
                valid <= 0;
                state <= WAIT_R;
            end
            WAIT_R: if (rvalid) begin
                if (!rlast) state <= DRAIN;
                else if (rresp != 0) state <= FAIL;
                else begin
                    line <= rdata;
                    valid <= 1;
                    state <= IDLE;
                end
            end
            DRAIN: if (rvalid && rlast) state <= FAIL;
            FAIL: state <= FAIL;
        endcase
    end
endmodule
