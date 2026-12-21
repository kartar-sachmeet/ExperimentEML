// One job per reset. request describes the current word, held until accept.
// A FETCH request launches the row read even if the executor isn't ready.
// accept is the successful executor handshake, qualified by this block's ready.
module r1_external_kv #(parameter integer CAP=131072) (
    input logic clk, rst, init,
    input logic [33:0] base,
    input logic request, accept, store,
    input logic [4:0] layer,
    input logic [17:0] pos,
    input logic [8:0] word_idx,
    input logic [63:0] data,
    output logic ready, cache_valid, fault,
    output logic [63:0] cache_data,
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
    input logic [255:0] rdata
);
    localparam logic [3:0] IDLE=0, COLLECT=1, LOAD=2, SEND=3, RESP=4,
        ADDRESS=5, RECEIVE=6, UNPACK=7, FAILED=8, RESET=9, DRAIN=10;
    logic [3:0] state;
    logic [21:0] origin, page;
    logic [17:0] prefix [0:27];
    logic [4:0] owner;
    logic [8:0] expected_word;
    logic [6:0] beat;
    logic aw_pending, w_pending;

    // Reserve the entire CAP aperture. The end may equal 2^34 exactly.
    localparam integer PAGES = CAP * 28;
    wire config_ok = CAP>=1 && CAP<=131072 && base[11:0]==0 &&
                     {1'b0,base[33:12]} <= 23'(4194304-PAGES);
    wire [21:0] p = {4'b0,pos};
    wire [21:0] target = origin + (p<<5) - (p<<2) + 22'(layer);
    wire [17:0] limit = prefix[layer<28 ? layer : 0];
    wire in_range = layer<28 && pos<18'(CAP);
    wire first_ok = in_range && word_idx==0 && (store ? pos==limit : pos<limit);
    wire continuation = in_range && page==target && word_idx==expected_word &&
                        store==(state==COLLECT);
    assign ready = !rst && ((state==IDLE && store && first_ok) ||
                   ((state==COLLECT || state==UNPACK) && continuation));
    wire transfer = request && accept && ready;
    assign fault = state==FAILED || state==DRAIN;
    assign awaddr = {page,12'b0};
    assign araddr = awaddr;
    assign awlen = 127;
    assign arlen = 127;
    assign awsize = 5;
    assign arsize = 5;
    assign awburst = 1;
    assign arburst = 1;
    assign awid = 0;
    assign arid = 0;
    assign wstrb = '1;
    assign awvalid = !rst && state==SEND && aw_pending;
    assign wvalid = !rst && state==SEND && w_pending;
    assign wlast = beat==127;
    assign bready = !rst && state==RESP;
    assign arvalid = !rst && state==ADDRESS;
    assign rready = !rst && (state==RECEIVE || state==DRAIN);

    // Synchronous single-row staging RAM. Prefetch the next W beat only
    // when its predecessor transfers, so WDATA holds through any stall.
    logic [255:0] staging [0:127];
    logic [191:0] pack_low;
    logic [255:0] buffered;
    logic [1:0] lane;
    wire [6:0] read_index = state==UNPACK ? word_idx[8:2] :
                            state==LOAD ? 7'd0 : beat+1'b1;
    always_ff @(posedge clk) begin
        if (transfer && store) begin
            case (word_idx[1:0])
                0: pack_low[63:0] <= data;
                1: pack_low[127:64] <= data;
                2: pack_low[191:128] <= data;
                3: staging[word_idx[8:2]] <= {data,pack_low};
            endcase
        end else if (rvalid && rready && state==RECEIVE)
            staging[beat] <= rdata;
        if (state==LOAD || (wvalid && wready) || (transfer && !store))
            buffered <= staging[read_index];
        lane <= word_idx[1:0];
        cache_valid <= transfer && !store;
    end
    assign wdata = buffered;
    assign cache_data = buffered[{lane,6'b0} +: 64];

    integer i;
    always_ff @(posedge clk) begin
        if (rst) begin
            state <= RESET;
            for (i=0; i<28; i=i+1) prefix[i] <= 0;
        end else case (state)
            RESET: if (init) begin
                origin <= base[33:12];
                state <= config_ok ? IDLE : FAILED;
            end
            IDLE: if (request) begin
                if (!first_ok) state <= FAILED;
                else if (!store || transfer) begin
                    page <= target;
                    owner <= layer;
                    expected_word <= store ? 1 : 0;
                    beat <= 0;
                    state <= store ? COLLECT : ADDRESS;
                end
            end
            COLLECT, UNPACK: if (request) begin
                if (!continuation) state <= FAILED;
                else if (transfer) begin
                    expected_word <= expected_word+1'b1;
                    if (word_idx==511) state <= store ? LOAD : IDLE;
                end
            end
            LOAD: begin
                aw_pending <= 1;
                w_pending <= 1;
                state <= SEND;
            end
            SEND: begin
                // AXI permits all data to precede the address.
                if (awready) aw_pending <= 0;
                if (wvalid && wready) begin
                    if (wlast) w_pending <= 0;
                    else beat <= beat+1'b1;
                end
                if ((!aw_pending || awready) && (!w_pending || (wready && wlast)))
                    state <= RESP;
            end
            RESP: if (bvalid) begin
                if (bid!=0 || bresp!=0) state <= FAILED;
                else begin
                    prefix[owner] <= prefix[owner]+1'b1;
                    state <= IDLE;
                end
            end
            ADDRESS: if (arready) state <= RECEIVE;
            RECEIVE: if (rvalid) begin
                if (rid!=0 || rresp!=0 || rlast!=(beat==127))
                    state <= rlast ? FAILED : DRAIN;
                else if (rlast) state <= UNPACK;
                else beat <= beat+1'b1;
            end
            DRAIN: if (rvalid && rlast) state <= FAILED;
            default: state <= FAILED;
        endcase
    end
endmodule
