// One outstanding single-beat read. Only earlier, committed positions can
// use this port. The current position is forwarded by the full-page fetch.
module r1_history (
    input logic clk,rst,start,
    input logic [33:0] base,
    input logic request,
    input logic [4:0] layer,
    input logic [17:0] current,position,
    input logic [8:0] channel,
    output logic ready,fault,
`ifdef R1_SHARED
    output wire [255:0] hist_line,
`endif
    output logic [63:0] value,
    output logic arvalid,rready,output logic [33:0] araddr,
    input logic arready,rvalid,rlast,
    input logic [255:0] rdata,input logic [2:0] rid,input logic [1:0] rresp
);
    typedef enum logic [2:0] {IDLE, SEND, WAIT_DATA, DRAIN, FAILED} state_t;
    state_t state;
    logic [21:0] origin;
    logic [255:0] line;
`ifdef R1_SHARED
    assign hist_line=line;
`endif
    logic filled;
    wire [22:0] p = 23'(position);
    wire [22:0] page = 23'(origin)+(p<<5)-(p<<2)+23'(layer);
    wire [33:0] address={page[21:0],channel[8:2],5'd0};
    wire legal=position<current && current<131072 && layer<28 && !page[22];
    wire hit=filled && address==araddr;
    assign ready=state==IDLE && request && legal && hit && !rst;
    assign fault=state==FAILED || state==DRAIN;
    assign value=line[{channel[1:0],6'b0}+:64];
    assign arvalid=state==SEND;
    assign rready=state==WAIT_DATA || state==DRAIN;
    always_ff @(posedge clk) begin
        if(rst) begin state<=IDLE; filled<=0; araddr<=0; origin<=0; end
        else case(state)
            IDLE: if(start) begin origin<=base[33:12]; filled<=0; end
                  else if(request) begin
                      if(!legal) state<=FAILED;
                      else if(!hit) begin state<=SEND; filled<=0; araddr<=address; end
                  end
            SEND: if(arready) state<=WAIT_DATA;
            WAIT_DATA: if(rvalid) begin
                if(!rlast) state<=DRAIN;
                else if(rid!=0 || rresp!=0) state<=FAILED;
                else begin line<=rdata; filled<=1; state<=IDLE; end
            end
            DRAIN: if(rvalid && rlast) state<=FAILED;
            default: state<=FAILED;
        endcase
    end
endmodule
