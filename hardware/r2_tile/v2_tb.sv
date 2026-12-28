module pipeline_tb #(parameter FORMAT=0,localparam W=FORMAT==2?16:8);
    reg clk=0,rst,load_valid,x_valid,reuse,scale_valid;
    reg [13:0] depth_minus_one;
    reg [64*W-1:0] weights;
    reg [4*W-1:0] x;
    reg [31:0] scale;
    reg [63:0] base,gold;
    wire [63:0] y;
    wire load_ready,x_ready,out_valid,done;
    wire [1:0] we,re,ctx,overflow;
    wire [4:0] pair;
    wire [13:0] wa,ra;
    r2_cluster_v2 #(FORMAT) dut(.*);
    reg lr,xr,ov,d;
    reg [1:0] ew,er,ec,flags;
    reg [4:0] ep;
    reg [13:0] aw,ar;
    integer f,n,active,compare,beats=0,cycles=0;
    string path;
    initial begin
        if(!$value$plusargs("path=%s",path)) $fatal;
        f=$fopen(path,"r");
        while(!$feof(f)) begin
            n=$fscanf(f,"%d %d %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h\n",
                active,compare,rst,load_valid,x_valid,reuse,scale_valid,depth_minus_one,
                weights,x,scale,base,lr,xr,ov,ew,er,aw,ar,ec,ep,d,flags,gold);
            #2;
            if(n!=24 || {load_ready,x_ready,out_valid,we,re}!=={lr,xr,ov,ew,er} ||
               (!rst && {wa,ra,ctx,pair,done,overflow}!=={aw,ar,ec,ep,d,flags}) ||
               (compare && y!==gold))
                $fatal(1,"pipeline cycle %d got %h expected %h",cycles,y,gold);
            beats=beats+compare;
            cycles=cycles+1;
            #3 clk=1; #5 clk=0; #1;
        end
        if(beats!=2048) $fatal;
        $display("PASS pipeline %s dots=%0d",path,beats*2);
    end
endmodule

module scalar_tb;
    reg clk=0,rst;
    reg [3:0] op;
    reg signed [31:0] a,b,c,gold;
    wire signed [31:0] y;
    wire overflow,clip;
    reg ov,cl;
    r2_scalar dut(.*);
    integer f,n,active,compare,cycles=0;
    initial begin
        f=$fopen("scalar-0.txt","r");
        while(!$feof(f)) begin
            n=$fscanf(f,"%d %d %h %h %h %h %h %h %h %h\n",active,compare,rst,op,a,b,c,ov,cl,gold);
            #2;
            if(n!=10 || (compare && {y,overflow,clip}!=={gold,ov,cl}))
                $fatal(1,"scalar cycle %d got %h expected %h",cycles,y,gold);
            cycles=cycles+compare;
            #3 clk=1; #5 clk=0;
        end
        if(!cycles) $fatal;
        $display("PASS scalar cycles=%0d",cycles);
    end
endmodule

module attention_tb #(parameter NLL=0);
    reg clk=0,rst=1,valid=0;
    reg signed [31:0] dot,base,gold;
    reg signed [15:0] scale;
    wire signed [31:0] y;
    wire overflow,done;
    r2_scale dut(.*);
    integer f,n,count=0;
    task tick;
        begin #5 clk=1; #5 clk=0; #1; end
    endtask
    initial begin
        tick(); rst=0;
        if(NLL) f=$fopen("nll-qk.txt","r");
        else f=$fopen("attention.txt","r");
        while(!$feof(f)) begin
            n=$fscanf(f,"%h %h %h %h\n",dot,scale,base,gold);
            valid=1; tick(); valid=0;
            repeat(4) tick();
            if(n!=4 || {overflow,done,y}!=={2'b01,gold}) $fatal(1,"QK %d",count);
            count=count+1;
        end
        if(count!=(NLL ? 28672 : 1056)) $fatal;
        $display("PASS centered QK passes=%0d",count);
    end
endmodule

module blocked_tb;
    reg clk=0,rst=1,load_valid=0,x_valid=0,scale_valid=0;
    wire reuse=1; wire load_ready,x_ready,out_valid,done;
    wire [13:0] depth_minus_one=0; wire [13:0] wa,ra;
    wire [1:0] we,re,ctx,overflow;
    wire [4:0] pair;
    wire [511:0] weights={64{8'h01}};
    wire [31:0] x={4{8'h01}},scale=0;
    wire [63:0] base=0; wire [63:0] y;
    r2_cluster_v2 dut(.*);
    integer count=0;
    task tick;
        begin
            #5 clk=1; #5 clk=0; #1;
            if(done) begin
                if(y!=={2{32'd65536}} || overflow!==0) $fatal;
                count=count+1;
            end
        end
    endtask
    initial begin
        tick(); rst=0; load_valid=1; tick();
        load_valid=0; x_valid=1; tick(); tick();
        repeat(5) begin
            tick();
            if({x_ready,out_valid,ctx,pair}!==9'b010000000) $fatal;
        end
        x_valid=0; scale_valid=1;
        repeat(127) tick();
        if(!x_ready) $fatal;
        repeat(135) tick();
        if(count!=256 || out_valid) $fatal;
        $display("PASS blocked pairs=%0d",count);
    end
endmodule
