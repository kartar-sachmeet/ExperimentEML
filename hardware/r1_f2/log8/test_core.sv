`timescale 1ns/1ps
module test_log8;
    bit clk,rst,valid,first,last;
    logic [33:0] x;
    logic [255:0] weights;
    wire signed [31:0] peaks [0:31];
    wire [69:0] result [0:31];
    wire complete;
    for(genvar j=0;j<32;j++) assign peaks[j]=0;
    r1_log8_core dut(.*,.xpeak(32'sd0));
    wire signed [31:0] sum;
    logic clear;
    log8 wrap(.clk,.clear,.x(8'd1),.w(8'd1),.sum);
    task automatic tick;
        #1 clk=1; #1 clk=0;
    endtask

    bit available,out_ready;
    wire out_valid,scale_fault;
    wire [63:0] out_data;
    wire [69:0] entries [0:31];
    for(genvar j=0;j<32;j++) begin
        assign entries[j]={5'd0,33'd10485760,j%2 ? -32'd16384 : 32'd16384};
    end
    r1_log8_drain drain(.clk,.rst,.result(entries),.*);
    integer a,b,i,file;
    initial begin
        file=$fopen("pairs.bin","wb");
        if(!file) $fatal(1,"open");
        rst=1; tick(); rst=0;
        valid=1; first=1; last=1;
        for(a=0;a<256;a++) begin
            x={a[6:0]==0,a[7],-32'((a[6:0]-1)*32768)};
            for(b=0;b<256;b=b+32) begin
                for(i=0;i<32;i++) weights[8*i+:8]=8'(b+i);
                tick();
                if(complete!==1) $fatal(1,"complete");
                for(i=0;i<32;i++) begin
                    if(^result[i]===1'bx) $fatal(1,"unknown");
                    $fwrite(file,"%u",result[i][31:0]);
                end
            end
        end
        $fclose(file);
        weights={32{8'd1}};
        x={2'd0,-32'd16384}; tick();
        if(result[0][31:0]!==15024) $fatal(1,"tie up");
        x={2'd0,-32'd49152}; tick();
        if(result[0][31:0]!==15024) $fatal(1,"tie down");
        first=0; valid=0; tick();
        if(complete!==0 || result[0][31:0]!==15024) $fatal(1,"bubble");
        available=1;
        repeat(21) tick();
        if(!out_valid || !scale_fault || out_data!==64'h7fffffffffffffff) $fatal(1,"saturate");
        out_ready=1; tick();
        if(!out_valid || !scale_fault || out_data!==64'h8000000000000001) $fatal(1,"negative");
        clear=1; tick(); clear=0;
        repeat(131071) tick();
        if(sum!==32'h80000000) $fatal(1,"wrap");
        tick();
        if(sum!==32'h80004000) $fatal(1,"post wrap");
        $display("PASS Log8 pairs, ties, bubble, saturation, wrap");
        $finish;
    end
endmodule
