// Both contexts write 4 KiB pages at once under random stalls. Every page
// must leave as one uninterrupted AW/W/B transaction from its own context.
module test_write_mux;
    localparam integer PAGES=6;
    logic clk=0, rst=1;
    always #1 clk=!clk;
    logic [33:0] awaddr [0:1];
    logic [7:0] awlen [0:1];
    logic [2:0] awsize [0:1], awid [0:1];
    logic [1:0] awburst [0:1];
    logic [1:0] awvalid,wvalid,wlast,bready;
    wire [1:0] awready,wready,bvalid;
    logic [255:0] wdata [0:1];
    logic [31:0] wstrb [0:1];
    wire [2:0] bid [0:1];
    wire [1:0] bresp [0:1];
    wire [33:0] m_awaddr; wire [7:0] m_awlen; wire [2:0] m_awsize,m_awid; wire [1:0] m_awburst;
    wire m_awvalid,m_wvalid,m_wlast,m_bready; wire [255:0] m_wdata; wire [31:0] m_wstrb;
    logic m_awready,m_wready,m_bvalid;
    r1_f2_write_mux dut(.clk,.rst,.awaddr,.awlen,.awsize,.awid,.awburst,.awvalid,.wvalid,.wlast,
        .bready,.awready,.wready,.bvalid,.wdata,.wstrb,.bid,.bresp,.m_awaddr,.m_awlen,.m_awsize,
        .m_awid,.m_awburst,.m_awvalid,.m_wvalid,.m_wlast,.m_bready,.m_wdata,.m_wstrb,
        .m_awready,.m_wready,.m_bvalid,.m_bid(3'd0),.m_bresp(2'd0));
    // Each context: AW and W independent, as in kv.sv. One page in flight.
    integer page [0:1], beat [0:1], responses [0:1];
    logic aw_done [0:1];
    for(genvar c=0;c<2;c++) begin: source
        always @(posedge clk) begin
            if(rst) begin page[c]<=0; beat[c]<=0; aw_done[c]<=0; responses[c]<=0; end
            else begin
                if(awvalid[c] && awready[c]) aw_done[c]<=1;
                if(wvalid[c] && wready[c]) beat[c]<=beat[c]+1;
                if(bvalid[c] && bready[c]) begin
                    if(beat[c]!=128 || !aw_done[c]) $fatal(1,"early B for context %0d",c);
                    page[c]<=page[c]+1; beat[c]<=0; aw_done[c]<=0; responses[c]<=responses[c]+1;
                end
            end
        end
        always_comb begin
            awaddr[c]={1'(c),33'(page[c])<<12}; awlen[c]=127; awsize[c]=5; awid[c]=0; awburst[c]=1;
            awvalid[c]=!rst && page[c]<PAGES && !aw_done[c];
            wvalid[c]=!rst && page[c]<PAGES && beat[c]<128;
            wlast[c]=beat[c]==127;
            wdata[c]={1'(c),32'(page[c]),32'(beat[c])};
            wstrb[c]='1;
            bready[c]=!rst;
        end
    end
    // Shell side: random stalls, one page at a time. It accepts W at any time,
    // so the mux alone must keep each page's W between its AW and WLAST.
    logic busy, have_aw, reply;
    logic [33:0] addr;
    integer count, pages;
    always @(posedge clk) begin
        if(rst) begin busy<=0; have_aw<=0; reply<=0; count<=0; pages<=0; end
        else begin
            if(m_awvalid && m_awready) begin
                if(have_aw) $fatal(1,"second AW before B");
                have_aw<=1; addr<=m_awaddr; count<=0;
            end
            if(m_wvalid && m_wready) begin
                if(!have_aw || reply) $fatal(1,"W outside its page");
                if(m_wdata[64]!=addr[33] || m_wdata[63:32]!=32'(addr[32:12]) || m_wdata[31:0]!=32'(count))
                    $fatal(1,"interleaved or reordered page data");
                if(m_wlast!=(count==127)) $fatal(1,"WLAST");
                count<=count+1;
                if(m_wlast) reply<=1;
            end
            if(m_bvalid && m_bready) begin reply<=0; have_aw<=0; pages<=pages+1; end
        end
    end
    logic open_aw, open_w;
    always @(posedge clk) begin open_aw<=$random%3!=0; open_w<=$random%4!=0; end
    always_comb begin
        m_awready=!have_aw && open_aw;
        m_wready=open_w;
        m_bvalid=reply;
    end
    initial begin
        repeat(3) @(posedge clk);
        rst=0;
        repeat(20000) @(posedge clk);
        if(pages!=2*PAGES || responses[0]!=PAGES || responses[1]!=PAGES) $fatal(1,"lost pages %0d",pages);
        $display("PASS write mux pages %0d",pages);
        $finish;
    end
endmodule
