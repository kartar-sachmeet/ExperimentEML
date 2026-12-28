// Single outstanding read for initial bring-up on the CL_MEM_PERF ATG port.
// Four weight channels, KV and the constant reader share the same 512-bit bus.
// Requests are INCR, 32-byte aligned and contained in one 4 KiB page.
module r1_f2_read #(parameter integer LANES=6) (
    input logic clk, rst,
    input logic [LANES-1:0] req,
    input logic [36:0] addr [0:LANES-1],
    input logic [7:0] len [0:LANES-1],
    input logic [2:0] id [0:LANES-1],
`ifdef R1_BUFFERED
    output wire pair_line,
`endif
    output logic [LANES-1:0] grant,
    output logic [LANES-1:0] valid,
    input logic [LANES-1:0] ready,
    output logic [511:0] data,
    output logic [2:0] tag,
    output logic last, protocol_fault,
    output logic [1:0] response,
    output logic [36:0] m_araddr, output logic [7:0] m_arlen,
    output logic m_arvalid, input logic m_arready,
    input logic [511:0] m_rdata, input logic [1:0] m_rresp,
    input logic m_rvalid, m_rlast, output logic m_rready
);
    typedef enum logic [1:0] {PICK, ADDRESS, DATA, DRAIN} phase_t;
    phase_t phase;
    logic [3:0] index;
    logic [7:0] left;
    logic upper;
`ifdef R1_BATCH4
    // B=4: odd lanes (1,3,5,7) carry 512-bit ROM constants; even lanes (0,2,4,6) carry 256-bit KV reads.
    wire full = index[0];
`elsif R1_BATCH2
    // Context 1's constants take lane 3. Like lane 5 they return whole 512-bit lines.
    wire full = index==4'd5 || index==4'd3;
`else
    wire full = index==4'd5;
`endif
`ifdef R1_BUFFERED
    // On weight channels enqueue a whole aligned pair. A leading upper
    // or trailing lower beat occupies one queue entry by itself.
    assign pair_line = index<4 && !upper && left!=0;
`else
    wire pair_line = 0;
`endif
    wire consumed = upper || left==0 || full || pair_line;
    wire expected_last = left==0 || (!upper && left==1);
    wire malformed = m_rlast != expected_last;
    assign grant = phase==PICK && !rst && req[index] ? ({{(LANES-1){1'b0}}, 1'b1}<<index) : '0;
    assign m_arvalid = phase==ADDRESS && !rst;
    assign valid = phase==DATA && m_rvalid && !rst ? ({{(LANES-1){1'b0}}, 1'b1}<<index) : '0;
    assign m_rready = !rst && (phase==DRAIN || (phase==DATA && consumed && ready[index]));
    assign data = upper ? {256'b0,m_rdata[511:256]} : m_rdata;
    assign response = malformed ? 2'b10 : m_rresp;
    assign last = left==0 || (pair_line && left==1) || (m_rlast && !expected_last && consumed);
    always_ff @(posedge clk) begin
        if(rst) begin
            phase<=PICK; index<=0; protocol_fault<=0;
        end else case(phase)
            PICK: if(req[index]) begin
                m_araddr<={addr[index][36:6],6'b0};
                m_arlen<=(len[index]+{7'd0,addr[index][5]})>>1;
                upper<=addr[index][5];
                left<=len[index];
                tag<=id[index];
                phase<=ADDRESS;
            end else index<=index==4'(LANES-1) ? 4'd0 : index+4'd1;
            ADDRESS: if(m_arready) phase<=DATA;
            DATA: if(m_rvalid && ready[index]) begin
                if(malformed) protocol_fault<=1;
                if(last) begin
                    if (m_rlast) phase<=PICK; else phase<=DRAIN;
                    index<=index==4'(LANES-1) ? 4'd0 : index+4'd1;
                end else begin
                    left<=left-(pair_line ? 8'd2 : 8'd1);
                    upper<=!upper && !pair_line;
                end
            end
            DRAIN: if(m_rvalid && m_rlast) phase<=PICK;
        endcase
    end
endmodule

`ifdef R1_BUFFERED
// Each weight port drains independently. One page per queue. Backpressure
// holds the head stable, including between halves of a 512-bit return.
module r1_line_queue(
    input wire clk,rst,push,pop,pair_line,last,
    input wire [511:0] data, input wire [2:0] tag,input wire [1:0] response,
    output wire accept,present,rlast,output wire [255:0] word,
    output wire [2:0] rid,output wire [1:0] rresp
);
    logic [518:0] lines [0:63];
    logic [6:0] wr,rd;
    logic upper;
    wire [511:0] payload;
    wire both,final_line;
    assign {both,final_line,rid,rresp,payload}=lines[rd[5:0]];
    assign present=!rst && wr!=rd;
    assign accept=!rst && wr!={~rd[6],rd[5:0]};
    assign word=upper ? payload[511:256] : payload[255:0];
    assign rlast=final_line && (upper || !both);
    always_ff @(posedge clk) begin
        if(rst) begin wr<=0; rd<=0; upper<=0; end
        else begin
            if(push && accept) begin
                lines[wr[5:0]]<={pair_line,last,tag,response,data};
                wr<=wr+1'b1;
            end
            if(present && pop) begin
                if(both && !upper) upper<=1;
                else begin rd<=rd+1'b1; upper<=0; end
            end
        end
    end
endmodule
`endif
