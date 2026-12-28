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
`ifdef R1_ROM_ROPE_CACHE
    // Opt-in 32-line (2 KiB) direct-mapped RoPE cache for the 0x2000_0000 region
    // (cos: word offsets 0..127 -> sets 0..15; sin: 128..255 -> sets 16..31).
    // Non-RoPE sequential streams (RMSNorm, biases, embeddings, headers) use the
    // 1-line cache so they never evict the active decode step's 32-line RoPE table.
    (* ram_style = "distributed" *) logic [511:0] rope_line [0:31];
    (* ram_style = "distributed" *) logic [19:0] rope_tag [0:31];
    logic [31:0] rope_valid;
    logic pending_rope;
    logic [4:0] pending_idx;
    wire is_rope = !rom_addr[31] && (rom_addr[30:28] == 3'b010);
    wire [4:0] rope_idx = rom_addr[7:3];
    wire rope_hit = is_rope && rope_valid[rope_idx] && (rope_tag[rope_idx] == rom_addr[27:8]);
    wire gen_hit = !is_rope && !rom_addr[31] && valid && (tag == rom_addr[31:3]);
    wire hit = rope_hit || gen_hit;
    wire [511:0] active_line = is_rope ? rope_line[rope_idx] : line;
`else
    wire hit = valid && tag == rom_addr[31:3];
    wire [511:0] active_line = line;
`endif
    assign araddr = {2'b01, rom_addr[30:3], 6'b0};
    assign arvalid = !rst && state == IDLE && rom_valid && !hit && !rom_addr[31];
    assign rready = !rst && (state == WAIT_R || state == DRAIN);
    assign rom_error = state == FAIL || rom_addr[31];
    assign rom_ready = !rst && rom_valid && (state == FAIL || (state == IDLE && (hit || rom_addr[31])));
    assign rom_data = active_line[rom_addr[2:0]*64 +: 64];
    always_ff @(posedge clk) begin
        if (rst) begin
            state <= IDLE;
            valid <= 0;
`ifdef R1_ROM_ROPE_CACHE
            rope_valid <= 32'd0;
            pending_rope <= 1'b0;
`endif
        end else case (state)
            IDLE: if (arvalid && arready) begin
`ifdef R1_ROM_ROPE_CACHE
                pending_rope <= is_rope;
                pending_idx <= rope_idx;
                if (is_rope) begin
                    rope_tag[rope_idx] <= rom_addr[27:8];
                    rope_valid[rope_idx] <= 1'b0;
                end else begin
                    tag <= rom_addr[31:3];
                    valid <= 0;
                end
`else
                tag <= rom_addr[31:3];
                valid <= 0;
`endif
                state <= WAIT_R;
            end
            WAIT_R: if (rvalid) begin
                if (!rlast) state <= DRAIN;
                else if (rresp != 0) state <= FAIL;
                else begin
`ifdef R1_ROM_ROPE_CACHE
                    if (pending_rope) begin
                        rope_line[pending_idx] <= rdata;
                        rope_valid[pending_idx] <= 1'b1;
                    end else begin
                        line <= rdata;
                        valid <= 1;
                    end
`else
                    line <= rdata;
                    valid <= 1;
`endif
                    state <= IDLE;
                end
            end
            DRAIN: if (rvalid && rlast) state <= FAIL;
            FAIL: state <= FAIL;
        endcase
    end
endmodule
