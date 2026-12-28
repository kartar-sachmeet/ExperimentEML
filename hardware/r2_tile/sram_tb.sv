`timescale 1ns/1ps
module sram_tb;
    reg clk=0,rst,load_valid,x_valid,reuse,scale_valid;
    reg [13:0] depth_minus_one;
    reg [511:0] weights;
    reg [31:0] x,scale;
    reg [63:0] base,gold;
    wire [63:0] y;
    wire load_ready,x_ready,out_valid,done;
    wire [1:0] we,re,ctx,overflow;
    wire [4:0] pair;
    wire [13:0] wa,ra;
    r2_tile_sram_top dut(.*);

    // The original cluster consumes read data combinationally. Delay
    // its request stream by one clock and give it a separate memory.
    reg load_q=0,valid_q=0,reuse_q=0;
    reg [31:0] x_q;
    reg [511:0] payload,shadow[0:1023];
    wire [1:0] bw,br,bc,bflags;
    wire [13:0] ba,bb;
    wire [4:0] bp;
    wire bv,bd;
    wire [63:0] by;
    wire [511:0] weight_q=shadow[{br[1],bb[8:0]}];
    r2_cluster_v2 baseline(.clk(clk),.rst(rst),.load_valid(load_q),.x_valid(valid_q),
        .reuse(reuse_q),.scale_valid(scale_valid),.depth_minus_one(depth_minus_one),
        .weights(weight_q),.x(x_q),.scale(scale),.base(base),.we(bw),.re(br),
        .wa(ba),.ra(bb),.ctx(bc),.pair(bp),.out_valid(bv),.done(bd),.overflow(bflags),.y(by));
    always @(posedge clk) begin
        if(|bw) shadow[{bw[1],ba[8:0]}]<=payload;
        load_q<=load_valid; valid_q<=x_valid; reuse_q<=reuse;
        x_q<=x; payload<=weights;
    end

    integer f,n,active,compare,beats=0,cycles=0,overlaps=0;
    string path;
    reg lr,xr,ov,d;
    reg [1:0] ew,er,ec,flags;
    reg [4:0] ep;
    reg [13:0] aw,ar;
    initial begin
        if(!$value$plusargs("path=%s",path)) $fatal;
        f=$fopen(path,"r");
        if(!f) $fatal;
        while(!$feof(f)) begin
            n=$fscanf(f,"%d %d %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h\n",
                active,compare,rst,load_valid,x_valid,reuse,scale_valid,depth_minus_one,
                weights,x,scale,base,lr,xr,ov,ew,er,aw,ar,ec,ep,d,flags,gold);
            #2;
            if(n!=24 || {load_ready,x_ready,out_valid,we,re}!=={lr,xr,ov,ew,er} ||
               (!rst && ({wa,ra,ctx,pair,done,overflow}!=={aw,ar,ec,ep,d,flags} ||
                         {ctx,pair,out_valid,done,overflow}!=={bc,bp,bv,bd,bflags})) ||
               (compare && (y!==gold || by!==gold)) || (we & re))
                $fatal(1,"cycle %d got %h baseline %h gold %h done %b/%b",cycles,y,by,gold,done,d);
            beats=beats+compare;
            overlaps=overlaps+(out_valid && |re);
            cycles=cycles+1;
            #3 clk=1; #5 clk=0; #1;
        end
        if(beats!=(depth_minus_one==511 ? 256 : 2048) || !overlaps) $fatal;
        $display("PASS %s cycles=%0d dots=%0d overlap=%0d",path,cycles,beats*2,overlaps);
    end
endmodule

// Exercise reuse, backpressure and an immediate reload of the bank whose
// read result is held in the one-entry queue. A write must not change it.
module sram_stall_tb;
    reg clk=0,rst=1,load_valid=0,x_valid=0,reuse=0,scale_valid=0;
    reg [13:0] depth_minus_one=512;
    reg [511:0] weights={64{8'h01}};
    wire [31:0] x={4{8'h01}},scale=0;
    wire [63:0] base=0; wire [63:0] y;
    wire load_ready,x_ready,out_valid,done;
    wire [1:0] we,re,ctx,overflow;
    wire [13:0] wa,ra;
    wire [4:0] pair;
    r2_tile_sram_top dut(.*);
    integer count=0;
    task tick;
        begin
            #5 clk=1; #5 clk=0; #1;
            if(done) begin
                if(overflow!==0 || y!==(count<256 ? {2{32'd65536}} : {2{32'hffff8000}}))
                    $fatal(1,"stalled pair %d got %h", count,y);
                count=count+1;
            end
        end
    endtask
    initial begin
        tick(); rst=0; load_valid=1; #2;
        if({load_ready,x_ready,we,re}!==0) $fatal;
        depth_minus_one=0; tick(); // bank 0
        weights={64{8'h89}}; x_valid=1; reuse=1; tick(); // read 0, fill 1
        load_valid=0; reuse=0; tick(); // reread 0
        weights=0; load_valid=1; tick(); // read 1, overwrite 0
        if(x_ready!==0 || we!==2'b10) $fatal;
        tick(); // overwrite 1 while its read is stalled
        x_valid=0; load_valid=0;
        repeat(7) begin
            tick();
            if({x_ready,out_valid,ctx,pair}!==9'b010000000) $fatal;
        end
        for(integer i=0;i<600;i=i+1) begin
            scale_valid=(i%5!=0); tick();
        end
        if(count!=384 || out_valid) $fatal;
        $display("PASS stalled reuse and refill dots=%0d",2*count);
    end
endmodule
