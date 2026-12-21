// One streamer per physical AXI3 port. The crossing forces ARID to zero
// and maps a nonzero physical RID to an error in he.
module r1_direct32(
    input wire clk,rst,
    input wire [33:0] hbm_addr [0:31],
    input wire [7:0] arlen [0:31],
    input wire [2:0] arid [0:31],
    input wire [31:0] arvalid,rready,
    output wire [31:0] arready,rvalid,rlast,
    output wire [255:0] rdata [0:31],
    output wire [2:0] rid [0:31],
    output wire [1:0] rresp [0:31],
    output wire [33:0] ha [0:31],
    output wire [3:0] hl [0:31],
    output wire [31:0] hv,hr,
    input wire [31:0] hack,hvdata,hend,
    input wire [255:0] hd [0:31],
    input wire [1:0] he [0:31],
    output wire [31:0] beats [0:31],
    output wire h_fault
);
    wire [31:0] bad;
    assign h_fault=|bad;
    for(genvar p=0;p<32;p++) begin: reader
        logic failed,pending,held;
        logic [33:0] addr;
        logic [3:0] len,beat;
        logic [2:0] tag;
        logic [31:0] count;
        logic [6:0] fifo [0:7];
        logic [3:0] head,tail;

        // Reserve a slot for the registered AR even while HBM is stalled.
        // Only issued bursts may receive data. Pointers include a wrap bit.
        wire [3:0] used=tail-head;
        wire full=used==8 || (used==7 && pending);
        wire [33:0] a=hbm_addr[p];
        wire malformed=a[33:29]!=p[4:0] || |a[4:0] || |arlen[p][7:4] ||
                       {1'b0,a[11:5]}+{4'b0,arlen[p][3:0]} >= 8'd128;
        assign ha[p]=addr;
        assign hl[p]=len;
        assign hv[p]=pending && !rst;
        wire issue=hv[p] && hack[p];
        assign arready[p]=!rst && !failed && !full && (!pending || hack[p]);
        wire take=arvalid[p] && arready[p];

        wire [6:0] front=fifo[head[2:0]];
        wire last=beat==front[3:0];
        wire unexpected=hvdata[p] && head==tail;
        wire enabled=!rst && head!=tail && (!failed || held);
        assign hr[p]=enabled && rready[p];
        assign rvalid[p]=enabled && hvdata[p];
        assign rdata[p]=hd[p];
        assign rid[p]=front[6:4];
        assign rlast[p]=last;
        assign rresp[p]=hend[p]!=last ? 2'b10 : he[p];
        wire transfer=hr[p] && hvdata[p];
        wire error=unexpected || (transfer && |rresp[p]);
        assign bad[p]=failed;
        assign beats[p]=count;

        always_ff @(posedge clk) begin
            if(rst) begin
                failed<=0; pending<=0; held<=0;
                head<=0; tail<=0; beat<=0; count<=0;
                addr<=0; len<=0; tag<=0;
            end else begin
                // Honor an already asserted VALID under backpressure, even
                // if the opposite channel faults. Block new traffic until reset.
                held<=rvalid[p] && !rready[p];
                if(error || (take && malformed)) failed<=1;
                if(issue) begin
                    fifo[tail[2:0]]<={tag,len};
                    tail<=tail+1'b1;
                    pending<=0;
                end
                if(take && !malformed && !error) begin
                    addr<=a; len<=arlen[p][3:0]; tag<=arid[p];
                    pending<=1;
                end
                if(transfer) begin
                    count<=count+1'b1;
                    beat<=last ? 4'd0 : beat+1'b1;
                    if(last) head<=head+1'b1;
                end
            end
        end
    end
endmodule
