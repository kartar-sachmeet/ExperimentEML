`timescale 1ns/1ps
module tile_tb #(parameter FORMAT=0,GATED=1,localparam W=FORMAT==2?16:8);
    reg clk=0,rst,load_valid,x_valid,out_ready,reuse;
    reg [13:0] depth_minus_one;
    reg [64*W-1:0] weights;
    reg [4*W-1:0] x;
    wire load_ready,x_ready,out_valid;
    wire [1:0] we,re,ctx;
    wire [13:0] wa,ra;
    wire [2047:0] results;
    r2_tile #(FORMAT,GATED) dut(.*);
    reg lr,xr,ov;
    reg [1:0] ew,er,ec;
    reg [13:0] aw,ar;
    reg [2047:0] gold;
    integer f,n,active,compare,beats=0,cycles=0;
    string path;
    initial begin
        if(!$value$plusargs("path=%s",path)) $fatal;
        f=$fopen(path,"r");
        while(!$feof(f)) begin
            n=$fscanf(f,"%d %d %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h %h\n",
                active,compare,rst,load_valid,x_valid,out_ready,reuse,depth_minus_one,
                weights,x,lr,xr,ov,ew,er,aw,ar,ec,gold);
            #2;
            if(n!=19 || {load_ready,x_ready,out_valid,we,re}!=={lr,xr,ov,ew,er} ||
               (!rst && {wa,ra,ctx}!=={aw,ar,ec}) || (compare && results!==gold))
                $fatal(1,"tile mismatch cycle %d",cycles);
            beats=beats+compare;
            cycles=cycles+1;
            #3 clk=1; #5 clk=0; #1;
        end
        if(beats!=32 || cycles!=203) $fatal;
        $display("PASS tile %s gated=%d dots=%d",path,GATED,beats*64);
    end
endmodule

module vector_tb;
    reg clk=0,rst;
    reg [3:0] op;
    reg signed [31:0] a,b,c,gold;
    wire signed [31:0] y;
    r2_vector dut(.*);
    integer f,n,active,compare,cycles=0;
    string path;
    initial begin
        if(!$value$plusargs("path=%s",path)) $fatal;
        f=$fopen(path,"r");
        while(!$feof(f)) begin
            n=$fscanf(f,"%d %d %h %h %h %h %h %h\n",active,compare,rst,op,a,b,c,gold);
            #2;
            if(n!=8 || (compare && y!==gold)) $fatal(1,"vector mismatch cycle %d",cycles);
            cycles=cycles+compare;
            #3 clk=1; #5 clk=0;
        end
        if(cycles!=6849) $fatal;
        $display("PASS vector %s cycles=%d",path,cycles);
    end
endmodule
