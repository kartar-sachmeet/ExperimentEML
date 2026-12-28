// Split output rows into contiguous groups of 32. Each sub-bank
// receives an independent pair of AXI ports and the same activation vector.
// BANKS=16 schedules up to 512 rows. Each pair of ports has its own
// physical window and consumes one 32-row group per wave (see pack32.py).
module r1_parallel #(parameter integer BANKS=4
`ifdef R1_LOG8_BATCH
 , parameter integer BATCH=2
`endif
) (
`ifdef R1_DIRECT32
 input wire [4:0] groups,
`endif
`ifdef R1_LOG8_BATCH
 // Extra contexts preload independently. Every bank shares their weights.
 input wire [BATCH-2:0] extra_valid, output wire [BATCH-2:0] extra_ready,
 input wire [33:0] extra_act [0:BATCH-2],
 output wire [63:0] extra_data [0:BATCH-2],
`endif
 input wire clk,rst,start,wide,reuse,
 input wire [31:0] act_tag,
 input wire [33:0] base [0:1],
 input wire act_valid, input wire [33:0] act,
 output wire act_ready, busy, done, fault,
 output wire [33:0] araddr [0:2*BANKS-1], output wire [7:0] arlen [0:2*BANKS-1],
 output wire [2:0] arid [0:2*BANKS-1], output wire [2:0] arsize [0:2*BANKS-1],
 output wire [1:0] arburst [0:2*BANKS-1],
 output wire [2*BANKS-1:0] arvalid, input wire [2*BANKS-1:0] arready,
 input wire [255:0] rdata [0:2*BANKS-1], input wire [2:0] rid [0:2*BANKS-1],
 input wire [1:0] rresp [0:2*BANKS-1], input wire [2*BANKS-1:0] rlast,rvalid,
 output wire [2*BANKS-1:0] rready,
 output wire out_valid, input wire out_ready, output wire [63:0] out_data,
 output wire [(BANKS==16 ? 8 : 6):0] out_row
);
 localparam integer GROUPS=BANKS==16 ? 1 : 4/BANKS;
 localparam integer ROW_BITS=$clog2(32*GROUPS);
 localparam integer SEL=BANKS==1 ? 1 : $clog2(BANKS);
`ifdef R1_DIRECT32
 if (BANKS!=16) initial $fatal(1,"direct32 requires 16 banks");
 wire [15:0] enabled=16'((17'd1<<groups)-17'd1);
 // The smallest final wave has eight groups. Its original channel span
 // divided by eight reserves space for one entire group on each port.
 wire [34:0] extent=wide ? 35'd250944 : 35'd43072;
 wire layout_bad=groups<8 || groups>16 || base[0]!=base[1] || |base[0][7:0]
                 || {4'd0,base[0][33:3]}+extent>35'h020000000;
`else
 wire [BANKS-1:0] enabled='1;
 if (BANKS!=1 && BANKS!=2 && BANKS!=4) initial $fatal(1,"unsupported bank count");
`endif
 wire [BANKS-1:0] active,finished,bad,available,valid;
 wire [63:0] values[0:BANKS-1];
 wire [6:0] rows[0:BANKS-1];
 reg [BANKS-1:0] retired;
 reg [SEL-1:0] owner;
 reg invalid;
`ifdef R1_DIRECT32
 wire outside=layout_bad;
`else
 wire [34:0] bytes=wide ? 35'd1003776 : 35'd172288;
 wire outside={1'b0,base[0]}+bytes>35'h400000000 || {1'b0,base[1]}+bytes>35'h400000000;
`endif
 assign busy=|active;
 assign fault=invalid || |bad;
 assign done=(& (retired|finished)) && |finished && !fault;
 assign act_ready=(&available) && !busy && !fault;
 assign out_valid=valid[owner] && !fault;
 assign out_data=values[owner];
`ifdef R1_LOG8_BATCH
 wire [BANKS-1:0] extra_available [0:BATCH-2];
 wire [63:0] extra_values [0:BANKS-1][0:BATCH-2];
 for(genvar c=0;c<BATCH-1;c++) begin: extra
    assign extra_ready[c]=(&extra_available[c]) && !busy && !fault;
    assign extra_data[c]=extra_values[owner][c];
 end
`endif
 if (BANKS==1) assign out_row=rows[0];
 else assign out_row={owner,rows[owner][ROW_BITS-1:0]};
 always @(posedge clk) begin
    if(rst) begin owner<=0; retired<=0; invalid<=0; end
    else if(start) begin owner<=0; retired<=~enabled; invalid<=invalid || outside || busy; end
    else begin
        retired<=retired|finished;
        if(BANKS>1 && out_valid && out_ready && (&rows[owner][ROW_BITS-1:0])) owner<=owner+1'b1;
    end
 end
 for(genvar i=0;i<BANKS;i++) begin: banks
    wire [33:0] origin[0:1];
`ifdef R1_LOG8_BATCH
    wire [BATCH-2:0] ready_i;
    for(genvar c=0;c<BATCH-1;c++) begin: ready
       assign extra_available[c][i]=ready_i[c];
    end
`endif
`ifdef R1_DIRECT32
    for(genvar j=0;j<2;j++) assign origin[j]={5'(2*i+j),base[j][31:3]};
    // A short final wave must discard unused banks' preloaded activations.
    wire bank_reset=rst || (start && !busy && !enabled[i]);
`else
    localparam [33:0] SHORT=i*GROUPS*43072,LONG=i*GROUPS*250944;
    for(genvar j=0;j<2;j++) assign origin[j]=base[j]+(wide ? LONG : SHORT);
    wire bank_reset=rst;
`endif
    hbm_bank #(.GROUPS(GROUPS)
`ifdef R1_LOG8_BATCH
      ,.BATCH(BATCH)
`endif
    ) part(
`ifdef R1_LOG8_BATCH
      .extra_valid(extra_valid & extra_ready),.extra_act,.extra_data(extra_values[i]),
      .extra_ready(ready_i),
`endif
      .clk,.rst(bank_reset),.start(start && enabled[i] && !outside && !busy && !fault),.wide,.reuse,.act_tag,.base(origin),
      .quad(1'b0),.out_pos(),.act_valid(act_valid && act_ready),.act,.act_ready(available[i]),
      .busy(active[i]),.done(finished[i]),.fault(bad[i]),
      .araddr(araddr[2*i:2*i+1]),.arlen(arlen[2*i:2*i+1]),.arid(arid[2*i:2*i+1]),
      .arsize(arsize[2*i:2*i+1]),.arburst(arburst[2*i:2*i+1]),
      .arvalid(arvalid[2*i+:2]),.arready(arready[2*i+:2]),
      .rdata(rdata[2*i:2*i+1]),.rid(rid[2*i:2*i+1]),.rresp(rresp[2*i:2*i+1]),
      .rlast(rlast[2*i+:2]),.rvalid(rvalid[2*i+:2]),.rready(rready[2*i+:2]),
      .out_valid(valid[i]),.out_ready(fault || (owner==i && out_ready)),
      .out_data(values[i]),.out_row(rows[i]),.issue(),.starved(),.blocked());
 end
endmodule
