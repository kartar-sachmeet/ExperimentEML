// Command completion is a valid/ready handshake. The external execution unit
// holds ready low until the named operation is complete. For WRITE and MAX
// each handshake transfers one word. READ returns a word one cycle later.
`ifdef R1_EXTERNAL
module r1_external_control #(parameter integer CAP=131072, localparam integer CW=18) (
    input logic [33:0] base,
    output logic [33:0] awaddr, araddr,
    output logic [7:0] awlen, arlen,
    output logic [2:0] awsize, arsize, awid, arid,
    output logic [1:0] awburst, arburst,
    output logic awvalid, arvalid, wvalid, wlast, bready, rready,
    output logic [255:0] wdata,
    output logic [31:0] wstrb,
    input logic awready, arready, wready, bvalid, rvalid, rlast,
    input logic [2:0] bid, rid,
    input logic [1:0] bresp, rresp,
    input logic [255:0] rdata,
`else
module r1_control #(parameter integer CAP=8, localparam integer CW=16) (
`endif
    input logic clk, rst, start, ready, exec_error,
    input logic [CW-1:0] prompt, decisions,
    input logic [63:0] data,
    output logic valid, done, fault, cache_valid,
    output logic [63:0] cache_data,
    output logic [4:0] op, layer,
    output logic [3:0] head,
    output logic [CW-1:0] step, pos, length, batch_count,
    output logic [17:0] word_index,
    output logic [17:0] token
);
    localparam logic [4:0] IDLE=0, EMBED=1, NORM=2, Q=3, K=4, V=5,
        ROTQ=6, ROTK=7, STORE=8, FETCH=9, ATTN=10, O=11, ADD=12,
        POST=13, GATE=14, UP=15, SWIGLU=16, DOWN=17, RESID=18,
        FINAL_NORM=19, VOCAB=20, MAXIMUM=21, EMIT=22, FINISH=23, FAILED=24;
    logic kv_ready, kv_fault;
    logic signed [63:0] best;
    logic [CW-1:0] goal;
`ifdef R1_PAGED
    logic [CW-1:0] prompt_count;
`endif
    wire cache_cmd = op==STORE || op==FETCH;
    assign fault = op==FAILED || kv_fault;
    assign done = op==FINISH;
    assign valid = op!=IDLE && !done && !fault && (!cache_cmd || kv_ready);
    wire fire = valid && ready && !exec_error;
`ifdef R1_EXTERNAL
    r1_external_kv #(.CAP(CAP)) cache (
        .clk, .rst, .init(op==IDLE && start), .base,
        .request(cache_cmd), .accept(fire && cache_cmd), .store(op==STORE),
        .layer, .pos, .word_idx(word_index[8:0]), .data,
        .ready(kv_ready), .cache_valid, .cache_data, .fault(kv_fault),
        .awaddr, .awlen, .awsize, .awid, .awburst, .awvalid, .awready,
        .wdata, .wstrb, .wvalid, .wlast, .wready, .bid, .bresp, .bvalid, .bready,
        .araddr, .arlen, .arsize, .arid, .arburst, .arvalid, .arready,
        .rdata, .rid, .rresp, .rvalid, .rlast, .rready
    );
`else
    r1_kv #(.CAP(CAP)) cache (
        .clk, .rst, .valid(fire && cache_cmd), .write_en(op==STORE),
        .layer, .pos, .is_v(word_index[8]), .channel(word_index[7:0]),
        .wdata(data), .ready(kv_ready), .rvalid(cache_valid),
        .rdata(cache_data), .fault(kv_fault)
    );
`endif
    always_ff @(posedge clk) begin
        if (rst) begin
            op<=IDLE; layer<=0; step<=0; head<=0; pos<=0; length<=0;
            batch_count<=0; goal<=0; word_index<=0; best<=0; token<=0;
        end else if (kv_fault || (valid && ready && exec_error)) op<=FAILED;
        else if (op==IDLE && start) begin
            if (prompt==0 || decisions==0 ||
                ({1'b0,prompt}+{1'b0,decisions})>(CW+1)'(CAP+1)) op<=FAILED;
            else begin
                goal<=decisions; op<=EMBED;
`ifdef R1_PAGED
                prompt_count<=prompt; length<=1; batch_count<=1;
`else
                length<=prompt; batch_count<=prompt;
`endif
            end
        end else if (fire) begin
            case(op)
                ROTK: begin op<=STORE; pos<=length-batch_count; end
                STORE,FETCH: begin
                    if (word_index==511) begin
                        word_index<=0;
                        if (pos+1==length) begin
                            op<=op+1'b1;
                            `ifdef R1_PAGED
                            pos<=length-1'b1;
`else
                            pos<=op==STORE ? 0 : length-batch_count;
`endif
                        end else pos<=pos+1'b1;
                    end else word_index<=word_index+1'b1;
                end
                ATTN: begin
                    if (head==11) begin
                        head<=0;
                        if (pos+1==length) begin op<=O; pos<=length-batch_count; end
                        else pos<=pos+1'b1;
                    end else head<=head+1'b1;
                end
                RESID: begin
                    `ifdef R1_PAGED
                    if (layer==27 && length<prompt_count) begin
                        op<=EMBED; layer<=0; pos<=length; length<=length+1'b1;
                    end else
`endif
                    if (layer==27) op<=FINAL_NORM;
                    else begin layer<=layer+1'b1; op<=NORM; end
                end
                VOCAB: begin op<=MAXIMUM; word_index<=0; end
                MAXIMUM: begin
                    if (word_index==0 || $signed(data)>best) begin
                        token<=word_index; best<=$signed(data);
                    end
                    if (word_index==151935) begin word_index<=0; op<=EMIT; end
                    else word_index<=word_index+1'b1;
                end
                EMIT: begin
                    if (step+1==goal) op<=FINISH;
                    else begin
                        step<=step+1'b1; layer<=0; batch_count<=1;
                        length<=length+1'b1; pos<=length; op<=EMBED;
                    end
                end
                EMBED,NORM,Q,K,V,ROTQ,O,ADD,POST,GATE,UP,SWIGLU,DOWN,FINAL_NORM:
                    op<=op+1'b1;
                default: op<=FAILED;
            endcase
        end
    end
endmodule
