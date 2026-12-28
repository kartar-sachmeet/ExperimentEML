// One command = 128 rows of width 896 or 4864 (R1: 1536 or 8960). Stream depth activations while
// idle, then pulse start. Reset the job after a fault and discard its outputs.
// Each paired beat is {port1,port0}. Each group of 32 rows has two header beats
// (signed Q18 row peaks) followed by tightly packed 448-bit column vectors.
// R1_LOG8_BATCH adds BATCH-1 contexts that share every weight beat. Each
// context preloads through its own valid/ready pair and drains with context 0.
module hbm_bank #(parameter integer GROUPS=4
`ifdef R1_LOG8_BATCH
 , parameter integer BATCH=2
`endif
) (
`ifdef QWEN_TILE
 input wire quad, output wire [1:0] out_pos,
`endif
`ifdef R1_LOG8_BATCH
 input wire [BATCH-2:0] extra_valid, output wire [BATCH-2:0] extra_ready,
 input wire [33:0] extra_act [0:BATCH-2],
 output wire [63:0] extra_data [0:BATCH-2],
`endif
 input wire clk,rst,start,wide,reuse,
 input wire [31:0] act_tag,
 input wire [33:0] base [0:1],
 input wire act_valid, input wire [33:0] act,
 output wire act_ready, busy, done, fault,
 output wire [33:0] araddr [0:1], output wire [7:0] arlen [0:1],
 output wire [2:0] arid [0:1], output wire [2:0] arsize [0:1],
 output wire [1:0] arburst [0:1],
 output wire [1:0] arvalid, input wire [1:0] arready,
 input wire [255:0] rdata [0:1], input wire [2:0] rid [0:1],
 input wire [1:0] rresp [0:1], input wire [1:0] rlast,rvalid,
 output wire [1:0] rready,
 output wire out_valid, input wire out_ready, output wire [63:0] out_data,
 output wire [6:0] out_row,
 output wire issue, output wire starved, output wire blocked
);
 localparam IDLE=0,CONFIG=1,LAUNCH=2,ACTIVE=3,DRAIN=4,FINISH=5;
 reg [2:0] state;
 reg bad, long_row;
 // busy covers transfer through drain. FINISH is a status cycle. A command
 // samples act_tag at start. Reuse requires a matching successful job
 // and no intervening preload. Issue start only in IDLE. On fault
 // keep draining both channels and the sink, then reset when !busy.
 // If a slave stops responding, reset the fabric and this block together.
 assign busy=state!=IDLE && state!=FINISH;
 assign done=state==FINISH && !fault;
`ifdef QWEN_R1
 localparam integer COL_BITS=14, SHORT_DEPTH=1536, LONG_DEPTH=8960, MAX_POS=1;
`else
 localparam integer COL_BITS=13, SHORT_DEPTH=896, LONG_DEPTH=4864, MAX_POS=4;
`endif
 localparam [COL_BITS-1:0] SHORT_LAST=COL_BITS'(SHORT_DEPTH-1), LONG_LAST=COL_BITS'(LONG_DEPTH-1);
 localparam signed [32:0] SHORT_FRAC=59-$clog2(SHORT_DEPTH), LONG_FRAC=59-$clog2(LONG_DEPTH);
`ifdef R1_LOG8
 wire [34:0] bytes=wide ? 35'd143424 : 35'd24640;
`else
 wire [34:0] bytes=wide ? GROUPS*(2+LONG_DEPTH*7/8)*32 : GROUPS*(2+SHORT_DEPTH*7/8)*32;
`endif
 reg [33:0] origin [0:1];
`ifdef QWEN_TILE
 reg [14:0] loaded;
 reg four,load_wide,load_four;
 reg [1:0] pos;
 reg [COL_BITS-1:0] load_col;
 reg [1:0] load_pos;

`ifdef QWEN_WIDE
 wire advance=!four || pos==2;
`else
 wire advance=!four || pos==3;
`endif
 localparam [14:0] MAX_LOAD=15'(MAX_POS*LONG_DEPTH);
 wire [14:0] depth=wide ? 15'(LONG_DEPTH) : 15'(SHORT_DEPTH);
 wire [14:0] expected=quad && MAX_POS==4 ? depth<<2 : depth;
 // Input layout is position-major. Each physical word holds two columns.
`ifdef QWEN_WIDE
 // Split positions by parity. Both memories supply the same column.
 (* ram_style="ultra" *) reg [67:0] pairs [0:4863], peers [0:4863];
 wire [12:0] write_addr={1'b0,load_col[12:1]}+(load_pos[1]?(wide?13'd2432:13'd448):13'd0);
`else
 (* ram_style="ultra" *) reg [67:0] pairs [0:MAX_POS*LONG_DEPTH/2-1];
`endif
 reg [33:0] even;
 reg signed [31:0] peaks [0:3];
 assign act_ready=state==IDLE && !bad && loaded<MAX_LOAD && !start;
`else
 reg [12:0] loaded;
 wire advance=1;
`endif
 reg cached;
 reg [31:0] saved_tag;
`ifndef QWEN_TILE
 reg signed [31:0] xpeak;
 reg [33:0] xmem [0:4863];
 assign act_ready=state==IDLE && !bad && loaded<4864 && !start;
`endif
 wire load=act_ready && act_valid;
`ifdef QWEN_MAC
 // Floor log2 of a normalized Q32.32 magnitude.
 wire signed [31:0] xlog=act[33] ? -32'sd100000000 :
     (($signed({26'd0,act[31:26]})-32'sd33) <<< 18);
`else
 wire signed [31:0] xlog=act[33] ? -32'sd100000000 : $signed(act[31:0]);
`endif
`ifdef QWEN_TILE
 always @(posedge clk) begin
    if(load && !loaded[0]) even<=act;
`ifdef QWEN_WIDE
    if(load && loaded[0] && !load_pos[0]) pairs[write_addr]<={act,even};
    if(load && loaded[0] && load_pos[0]) peers[write_addr]<={act,even};
`else
    if(load && loaded[0]) pairs[loaded[$clog2(MAX_LOAD/2):1]]<={act,even};
`endif
    if(load) begin
      if(load_col==0 || xlog>peaks[load_pos]) peaks[load_pos]<=xlog;
      load_col<=load_col+1'b1;
      if(load_col==(wide ? LONG_LAST : SHORT_LAST)) begin
         load_col<=0; load_pos<=load_pos+1'b1;
      end
      if(loaded==0) begin load_wide<=wide;load_four<=quad;end
    end
    if(rst || state==FINISH) begin load_col<=0;load_pos<=0;end
 end
`else
 always @(posedge clk) if(load) xmem[loaded]<=act;
`endif

 // Two independent AXI masters. Release a half only after its last paired read.
 reg [5:0] desc;
 reg [6:0] tile;
 reg [8:0] offset;
`ifdef QWEN_R1
 // Constant folding keeps descriptor math independent of runtime data.
`ifdef R1_LOG8
 localparam integer LS=4482, SS=770;
`else
 localparam integer LS=GROUPS*7842, SS=GROUPS*1346;
`endif
 wire [6:0] tiles=long_row ? 7'((LS+511)/512) : 7'((SS+127)/128);
 wire [9:0] tail=long_row ? 10'(LS%512) : 10'(SS%128);
 wire [9:0] chunk=long_row ? 10'd512 : 10'd128;
 wire [33:0] displacement=long_row ? {14'd0,desc,14'd0} : {16'd0,desc,12'd0};
`elsif QWEN_FAST
 // 3144 = 24*128+72, 17032 = 53*320+72. Keep 64 descriptor slots.
 wire [6:0] tiles=long_row ? 7'd54 : 7'd25;
 wire [9:0] tail=10'd72;
 wire [9:0] chunk=long_row ? 10'd320 : 10'd128;
 wire [33:0] displacement=long_row ?
     {15'd0,desc,13'd0}+{17'd0,desc,11'd0} : {16'd0,desc,12'd0};
`else
 wire [9:0] chunk=10'd512;
 wire [33:0] displacement={14'd0,desc,14'd0};
 wire [6:0] tiles=long_row ? 7'd34 : 7'd7;
 wire [9:0] tail=long_row ? 10'd136 : 10'd72;
`endif
 wire [9:0] length=({1'b0,desc}+1'b1==tiles) ? tail : chunk;
 wire [1:0] full [0:1],free_half [0:1];
 wire [1:0] flushed;
 wire [3:0] errors [0:1];
 wire [255:0] rd [0:1];
 wire half=tile[0];
 wire available=full[0][half] && full[1][half];
 reg [2:0] used;
 reg pending1,pending2;
 wire [3:0] reserved={1'b0,used}+pending1+pending2;
 wire fetch=state==ACTIVE && tile<tiles && available && reserved<4;
 wire release_half=fetch && ({1'b0,offset}+10'd1==(tile+1'b1==tiles ? tail : chunk));
 genvar p;
 generate for(p=0;p<2;p=p+1) begin : ports
    eml_hbm2_pingpong_streamer #(.TB(9),.ND(6)) dma(
     .clk(clk),.rst(rst || state==IDLE),.start(state==LAUNCH),
     .desc_we(state==CONFIG),.desc_idx(desc),.desc_rd_addr(origin[p]+displacement),
     .desc_rd_beats(length),.desc_wr_addr(34'd0),.desc_wr_beats(10'd0),
     .desc_mode(2'd0),.desc_fence(1'b0),.n_tiles(tiles),.cfg_max_len(7'd15),
     .run(),.flushed(flushed[p]),.c_idx(tile[5:0]),.c_mode(),.c_rd_beats(),.c_wr_beats(),
     .rb_full(full[p]),.wb_free(free_half[p]),.c_start(fetch && offset==0),
     .c_start_h(half),.c_done(release_half),.c_done_h(half),
     .c_re(fetch),.c_ra({half,offset}),.c_rd(rd[p]),.c_we(1'b0),.c_wa(10'd0),.c_wd(256'd0),
     .m_arid(arid[p]),.m_araddr(araddr[p]),.m_arlen(arlen[p]),.m_arsize(arsize[p]),
     .m_arburst(arburst[p]),.m_arvalid(arvalid[p]),.m_arready(arready[p]),
     .m_rid(rid[p]),.m_rdata(rdata[p]),.m_rresp(rresp[p]),.m_rlast(rlast[p]),
     .m_rvalid(rvalid[p]),.m_rready(rready[p]),
     .m_awid(),.m_awaddr(),.m_awlen(),.m_awsize(),.m_awburst(),.m_awvalid(),
     .m_awready(1'b0),.m_wdata(),.m_wstrb(),.m_wlast(),.m_wvalid(),.m_wready(1'b0),
     .m_bid(3'd0),.m_bresp(2'd0),.m_bvalid(1'b0),.m_bready(),.err(errors[p]),.max_rd_out());
 end endgenerate

 // 4-entry paired FIFO absorbs both cycles of URAM read latency.
 reg [511:0] fifo [0:3];
 reg [1:0] wp,rp;
 wire [511:0] word=fifo[rp];
 reg [1:0] headers,group_idx;
 reg [COL_BITS-1:0] col;
`ifdef R1_LOG8_K2
 localparam integer STEP=2;
 wire last=col+1'b1==(long_row ? LONG_LAST : SHORT_LAST);
 wire [511:0] column=word;
`else
 localparam integer STEP=1;
 wire last=col==(long_row ? LONG_LAST : SHORT_LAST);
`ifdef R1_LOG8
 // One paired word holds two complete columns.
 wire [255:0] column=col[0] ? word[511:256] : word[255:0];
`else
 wire [2:0] phase=col[2:0];
 reg [447:0] prior;
 wire [959:0] joined={word,prior};
 // With phase k, k*64 bits remain from the preceding 512-bit beat.
 wire [447:0] column=joined[{1'b0,(3'd7-phase),6'd0} +: 448];
`endif
`endif
`ifdef QWEN_QUEUE
 // Reserve slots on issue. Only completed slots may be read.
 reg [2:0] occupancy,ready_count;
 reg [1:0] write_slot;
`ifdef QWEN_WIDE
 wire [2:0] batch_slots=four ? 3'd2 : 3'd1;
`else
 wire [2:0] batch_slots=3'd1;
`endif
 assign blocked=state==ACTIVE && headers==2 && last && occupancy>3'd4-batch_slots;
 wire in_flight=occupancy!=0;
`else
 reg [5:0] remaining;
 reg in_flight;
 assign blocked=state==ACTIVE && headers==2 && last && (remaining!=0 || in_flight);
`endif
`ifdef R1_LOG8
 wire need_word=1;
`else
 wire need_word=headers!=2 || phase!=7;
`endif
 assign starved=state==ACTIVE && !blocked && need_word && used==0;
 wire take=state==ACTIVE && !blocked && !starved;
`ifdef R1_LOG8_K2
 wire pop=take;
`elsif R1_LOG8
 wire pop=take && (headers!=2 || col[0]);
`else
 wire pop=take && need_word && (headers!=2 || advance);
`endif
 wire send=take && headers==2;
 always @(posedge clk) begin
    if(rst || state==IDLE) begin
        used<=0;wp<=0;rp<=0;pending1<=0;pending2<=0;tile<=0;offset<=0;
    end else begin
        pending1<=fetch;pending2<=pending1;
        if(fetch) offset<=offset+1'b1;
        if(release_half) begin tile<=tile+1'b1;offset<=0;end
        if(pending2) begin fifo[wp]<={rd[1],rd[0]};wp<=wp+1'b1;end
        if(pop) rp<=rp+1'b1;
        used<=used+pending2-pop;
    end
 end

 // Register activation and weights together. Scale is set once per group.
`ifdef QWEN_TILE
 reg [67:0] pair_q;
 reg odd;
 wire [33:0] x=odd ? pair_q[67:34] : pair_q[33:0];
`ifdef QWEN_WIDE
 reg [67:0] peer_q;
 wire [12:0] addr={1'b0,col[12:1]}+(pos[1]?(long_row?13'd2432:13'd448):13'd0);
 always @(posedge clk) if(send && four) peer_q<=peers[addr];
 wire [33:0] peer_x=odd ? peer_q[67:34] : peer_q[33:0];
 wire [69:0] peer_result [0:31];
 reg [6:0] peer_scale [0:31];
 wire signed [31:0] peer_peak=peaks[pos|2'd1];
 wire peer_done,peer_error;
`elsif QWEN_R1
 wire [12:0] addr=col[13:1];
`else
 wire [13:0] stride=long_row ? 14'd2432 : 14'd448;
 wire [13:0] addr={2'b0,col[12:1]}+(pos[0]?stride:14'd0)+(pos[1]?(stride<<1):14'd0);
`endif
 always @(posedge clk) if(send) begin pair_q<=pairs[addr];odd<=col[0];end
 wire signed [31:0] xpeak=peaks[pos];
 wire [69:0] result [0:31];
`else
 reg [33:0] x;
 wire [63:0] result [0:31];
`endif
`ifdef R1_LOG8
 reg [$bits(column)-1:0] packed_col;
 reg valid,first_q,last_q;
 reg signed [31:0] row_peak [0:31];
 for(genvar j=0;j<32;j++) begin : scales
    always @(posedge clk) if(pop && headers==(j<16 ? 2'd0 : 2'd1))
       row_peak[j]<=word[(j%16)*32 +: 32];
 end
 always @(posedge clk) begin
    valid<=!rst && send;
    if(send) begin
       packed_col<=column;
       first_q<=col==0;
       last_q<=last;
    end
 end
 wire complete;
 wire overflow=0;
 assign issue=valid;
`ifdef R1_LOG8_K2
 r1_log8_pair core(.clk,.rst,.valid,.first(first_q),.last(last_q),.pair_q,.xpeak,
    .weights(packed_col),.peaks(row_peak),.complete,.result);
`else
 r1_log8_core core(.clk,.rst,.valid,.first(first_q),.last(last_q),.x,.xpeak,
    .weights(packed_col),.peaks(row_peak),.complete,.result);
`endif

`else
 reg [447:0] packed_col;
 reg valid,first_q,last_q;
 reg [6:0] scale [0:31];
 wire [13:0] weights [0:31];
 wire complete,overflow;
 genvar j;
 generate for(j=0;j<32;j=j+1) begin : lanes
    assign weights[j]=packed_col[j*14 +: 14];
`ifdef QWEN_TILE
    reg signed [31:0] peak;
    always @(posedge clk) if(pop && headers==(j<16 ? 2'd0 : 2'd1))
       peak<=word[(j%16)*32 +: 32];
`else
    wire signed [31:0] peak=word[(j%16)*32 +: 32];
`endif
`ifdef QWEN_WIDE
    wire signed [32:0] peer_sum={peak[31],peak}+{peer_peak[31],peer_peak};
    wire signed [32:0] pf=(long_row ? LONG_FRAC : SHORT_FRAC)-(peer_sum >>> 18);
    always @(posedge clk) if(send && four)
       peer_scale[j]<=pf<0 ? 7'd0 : pf>62 ? 7'd62 : pf[6:0];
`endif
    wire signed [32:0] sum={peak[31],peak}+{xpeak[31],xpeak};
    wire signed [32:0] fraction=(long_row ? LONG_FRAC : SHORT_FRAC)-(sum >>> 18);
`ifdef QWEN_TILE
    always @(posedge clk) if(send)
`else
    always @(posedge clk) if(pop && headers==(j<16 ? 2'd0 : 2'd1))
`endif
       scale[j]<=fraction<0 ? 7'd0 : fraction>62 ? 7'd62 : fraction[6:0];
 end endgenerate
 always @(posedge clk) begin
    valid<=!rst && send;
    if(send) begin
        packed_col<=column;
`ifndef QWEN_TILE
        x<=xmem[col];
`endif
        first_q<=col==0;last_q<=last;
        if(advance && phase!=7) prior<=word[511:64];
    end
 end
`ifdef QWEN_MAC
 mac_bank core(
`elsif QWEN_TILE
 tile_bank core(.quad(four),
`else
 bank #(.N(32),.W(14)) core(.link_bits(16'd0),
`endif
    .clk(clk),.rst(rst),.valid(valid),
    .first(first_q),.last(last_q),.activation(x),.weight(weights),
    .fraction(scale),.accept(issue),.done(complete),.fault(overflow),.result(result));

`ifdef QWEN_WIDE
 tile_bank peer(.quad(four),.clk(clk),.rst(rst),.valid(valid && four),
    .first(first_q),.last(last_q),.activation(peer_x),.weight(weights),
    .fraction(peer_scale),.accept(),.done(peer_done),.fault(peer_error),.result(peer_result));
`endif
`endif
 // Results retain their full precision until the single output port drains them.
`ifdef QWEN_TILE
 // Only one word leaves per clock. Share one final shifter across all lanes.
 reg [8:0] row;
`ifdef QWEN_QUEUE
 wire release_slot=out_valid && out_ready && row[4:0]==31;
 wire reserve_slot=send && last;
`ifdef R1_DIRECT32
 // Direct32 owns one 32-row group per bank. After the last term,
 // acc and scale stay stable until the next command. Drain them in
 // place instead of writing four result slots per lane.
 if (GROUPS!=1) initial $fatal(1,"Direct32 requires one group per bank");
`ifdef R1_LOG8_BATCH
 // Every context shares the FIFO, header decode and sink handshake. Only
 // activations, peaks, pair cores and drains are replicated.
 if (BATCH!=2 && BATCH!=4) initial $fatal(1,"R1_LOG8_BATCH supports BATCH=2 or 4");
 wire [BATCH-1:0] faults;
 wire scale_fault=|faults;
 wire [BATCH-2:0] extra_wrong;
 wire extra_load=|(extra_valid & extra_ready);
 for(genvar b=0;b<BATCH-1;b++) begin : contexts
    (* ram_style="ultra" *) reg [67:0] store [0:LONG_DEPTH/2-1];
    reg [33:0] low;
    reg [67:0] operands;
    reg signed [31:0] peak;
    reg [13:0] count;
    wire [33:0] a=extra_act[b];
    wire signed [31:0] value=a[33] ? -32'sd100000000 : $signed(a[31:0]);
    wire take_act=extra_valid[b] && extra_ready[b];
    assign extra_ready[b]=state==IDLE && !bad && count<14'(LONG_DEPTH) && !start;
    // Same acceptance rule as context 0: a fresh vector for this width, or
    // a successful reuse with no intervening preload.
    assign extra_wrong[b]=reuse ? count!=0 : {1'b0,count}!=expected;
    always @(posedge clk) begin
       if(rst || state==FINISH) count<=0;
       else if(take_act) count<=count+1'b1;
       if(take_act && (count==0 || value>peak)) peak<=value;
       if(take_act && !count[0]) low<=a;
       if(take_act && count[0]) store[count[13:1]]<={a,low};
       if(send) operands<=store[addr];
    end
    wire [69:0] dots [0:31];
    r1_log8_pair mac(.clk,.rst,.valid,.first(first_q),.last(last_q),
       .pair_q(operands),.xpeak(peak),.weights(packed_col),.peaks(row_peak),
       .complete(),.result(dots));
    r1_log8_drain sink(.clk,.rst(rst || state==IDLE),.available(ready_count!=0),
       .result(dots),.out_ready,.out_valid(),.out_data(extra_data[b]),.scale_fault(faults[b+1]));
 end
 r1_log8_drain drain(.clk,.rst(rst || state==IDLE),.available(ready_count!=0),
    .result,.out_ready,.out_valid,.out_data,.scale_fault(faults[0]));
`else
 wire scale_fault;
`ifdef R1_LOG8
 r1_log8_drain drain(.clk,.rst(rst || state==IDLE),.available(ready_count!=0),
`else
 r1_row_drain drain(.clk,.rst(rst || state==IDLE),.available(ready_count!=0),
`endif
    .result,.out_ready,.out_valid,.out_data,.scale_fault);
`endif
`else
 wire [69:0] selected [0:31];
 for(genvar lane=0;lane<32;lane++) begin : queue
    reg [69:0] slots [0:3];
    always @(posedge clk) if(complete) begin
       slots[write_slot]<=result[lane];
`ifdef QWEN_WIDE
       if(four) slots[write_slot+2'd1]<=peer_result[lane];
`endif
    end
    assign selected[lane]=slots[row[6:5]];
 end
 wire [69:0] entry=selected[row[4:0]];
 assign out_valid=ready_count!=0;
`endif
 always @(posedge clk) begin
    if(rst || state==IDLE) begin
       occupancy<=0;ready_count<=0;write_slot<=0;
    end else begin
       occupancy<=occupancy+(reserve_slot ? batch_slots : 3'd0)-release_slot;
       ready_count<=ready_count+(complete ? batch_slots : 3'd0)-release_slot;
       if(complete) write_slot<=write_slot+batch_slots[1:0];
    end
 end
`else
 reg [69:0] saved [0:31];
 wire [69:0] entry=saved[row[4:0]];
 assign out_valid=remaining!=0;
`endif
 assign out_pos=four ? row[6:5] : 2'd0;
 assign out_row=four ? {row[8:7],row[4:0]} : row[6:0];
`ifndef R1_DIRECT32
 wire [62:0] abs_sum=entry[63] ? -entry[62:0] : entry[62:0];
 wire [62:0] scaled;
 wire scale_fault;
 qf_mshift #(.W(63),.KW(8)) rescale(.mag(abs_sum),.k(8'd32-{2'd0,entry[69:64]}),
    .out(scaled),.ovf(scale_fault));
 assign out_data=entry[63] ? -{1'b0,scaled} : {1'b0,scaled};
`endif
 assign fault=bad || (|errors[0]) || (|errors[1]) || overflow || (out_valid && scale_fault);
`else
 reg [63:0] saved [0:31];
 reg [6:0] row;
 assign out_valid=remaining!=0;
 assign out_data=saved[row[4:0]];
 assign out_row=row;
 assign fault=bad || (|errors[0]) || (|errors[1]) || overflow;
`endif
`ifdef QWEN_TILE
 wire wrong_vector=reuse ? (!cached || loaded!=0 || wide!=long_row || saved_tag!=act_tag || quad!=four)
                         : loaded!=expected || wide!=load_wide || quad!=load_four
`ifdef R1_LOG8_BATCH
                         || |extra_wrong
`endif
                         ;
 always @(posedge clk) begin
    if(rst || state==IDLE) pos<=0;
`ifdef QWEN_WIDE
    else if(send && four) pos<=pos+2'd2;
`else
    else if(send && four) pos<=pos+1'b1;
`endif
    if(state==IDLE && start) four<=quad;
 end
`else
 wire wrong_vector=reuse ? (!cached || loaded!=0 || wide!=long_row || saved_tag!=act_tag)
                         : loaded!=(wide ? 4864 : 896);
`endif
 wire invalid=
`ifdef QWEN_R1
     quad ||
`endif
     wrong_vector || (|base[0][4:0]) || (|base[1][4:0]) ||
     {1'b0,base[0]}+bytes>35'h400000000 || {1'b0,base[1]}+bytes>35'h400000000;
 integer i;
 always @(posedge clk) begin
    if(rst) begin
        state<=IDLE;loaded<=0;cached<=0;bad<=0;row<=0;
`ifndef QWEN_QUEUE
        remaining<=0;in_flight<=0;
`endif
    end else begin
        if(fault) bad<=1;
`ifdef R1_LOG8_BATCH
        if(extra_load) cached<=0;
`endif
        if(load || start || fault) cached<=0;
        if(load) begin
            loaded<=loaded+1'b1;
`ifdef QWEN_TILE
`ifdef QWEN_R1
            if(quad) bad<=1;
`endif
            if(loaded!=0 && (wide!=load_wide || quad!=load_four)) bad<=1;
`else
            if(loaded==0 || xlog>xpeak) xpeak<=xlog;
`endif
        end
`ifdef QWEN_QUEUE
        if(occupancy>4 || ready_count>occupancy ||
           (complete && occupancy-ready_count<batch_slots)) bad<=1;
`ifdef QWEN_WIDE
        if(peer_error || (four && peer_done!=complete)) bad<=1;
`endif
        if(out_valid && out_ready) row<=row+1'b1;
`else
        if(send && last) in_flight<=1;
        if(complete) begin
            if(remaining!=0 || !in_flight) bad<=1;
            for(i=0;i<32;i=i+1) saved[i]<=result[i];
            remaining<=32;in_flight<=0;
        end
        if(out_valid && out_ready) begin remaining<=remaining-1'b1;row<=row+1'b1;end
`endif
        case(state)
          IDLE: if(start && !bad) begin
             if(invalid) bad<=1;
             else begin
`ifdef QWEN_TILE
                // A single command drains 128 rows, a quad drains 512.
                // Start the next group at row zero across width changes.
                row<=0;
`endif
                saved_tag<=act_tag;origin[0]<=base[0];origin[1]<=base[1];long_row<=wide;
                desc<=0;state<=CONFIG;col<=0;headers<=0;group_idx<=0;
             end
          end
          CONFIG: if({1'b0,desc}+1'b1==tiles) state<=LAUNCH; else desc<=desc+1'b1;
          LAUNCH: state<=ACTIVE;
          ACTIVE: if(take && (headers!=2 || advance)) begin
              if(headers!=2) headers<=headers+1'b1;
              else if(last) begin
                  col<=0;headers<=0;group_idx<=group_idx+1'b1;
                  if(group_idx==2'(GROUPS-1)) state<=DRAIN;
              end else col<=col+COL_BITS'(STEP);
          end
          DRAIN: if(&flushed && !in_flight && !out_valid) state<=FINISH;
          FINISH: begin state<=IDLE;loaded<=0;cached<=!fault;end
          default: begin state<=IDLE;bad<=1;end
        endcase
    end
 end
endmodule

`ifdef R1_DIRECT32
// One result per clock after fill. A stalled consumer freezes the entire
// pipeline, including the fault bit. The parent retires on output handshakes,
// never on speculative reads. The extra issue bit prevents wrap at row 31.
module r1_row_drain(
 input wire clk, rst, available, out_ready,
 input wire [69:0] result [0:31],
 output wire out_valid, output reg [63:0] out_data, output reg scale_fault
);
 reg [5:0] issued;
 reg [3:0] valid;
 reg [69:0] entry;
 reg [62:0] magnitude, scaled_q;
 reg [7:0] shift;
 reg negative, sign_q, overflow_q;
 wire [62:0] scaled;
 wire overflow;
 qf_mshift #(.W(63),.KW(8)) rescale(.mag(magnitude),.k(shift),.out(scaled),.ovf(overflow));
 assign out_valid=valid[3];
 always @(posedge clk) begin
    if(rst) begin
        valid<=0;
        issued<=0;
        scale_fault<=0;
    end else if(!out_valid || out_ready) begin
        valid<={valid[2:0],available && !issued[5]};
        if(available && !issued[5]) begin
            entry<=result[issued[4:0]];
            issued<=issued+1'b1;
        end
        magnitude<=entry[63] ? -entry[62:0] : entry[62:0];
        shift<=8'd32-{2'd0,entry[69:64]};
        negative<=entry[63];
        scaled_q<=scaled;
        sign_q<=negative;
        overflow_q<=overflow;
        out_data<=sign_q ? -{1'b0,scaled_q} : {1'b0,scaled_q};
        scale_fault<=valid[2] && overflow_q;
    end
 end
endmodule
`endif
