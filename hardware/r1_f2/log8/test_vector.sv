`timescale 1ns/1ps
module test_vector;
    bit clk,rst,start,rotate,rom_ready,rom_error;
    logic [11:0] count;
    wire [31:0] base=32'h12340000;
    wire request,done,fault,we;
    wire [31:0] address;
    wire [10:0] rd,wr;
    wire [63:0] wd;
    reg [63:0] x [0:1535], coeff [0:1535];
    reg [63:0] mem;
    reg [10:0] ptr;
    wire [63:0] rom_data=rom_ready ? coeff[address-base] : 64'bx;
`ifdef R1_SCRATCH_L2
    reg [63:0] selected;
    always @(posedge clk) begin ptr<=rd; selected<=x[ptr]; mem<=selected; end
`else
    always @(posedge clk) begin ptr<=rd; mem<=x[ptr]; end
`endif
    r1_log8_vector dut(.*);
    task automatic tick;
        #1 clk=1; #1 clk=0;
    endtask
    integer i,t,n,reads;
    reg held;
    reg [31:0] prior;
    initial begin
        $readmemh("x.hex",x);
        $readmemh("coeff.hex",coeff);
        rst=1; tick(); rst=0;
        for(i=0;i<5;i++) begin
            rotate=i==1 || i==2;
            count=i==2 ? 256 : 1536;
            if(i==3) for(n=0;n<1536;n++) x[n]=0;
            start=1; tick(); start=0;
            held=0; reads=0; n=0;
            for(t=0;t<15000 && !done && !fault;t++) begin
                rom_ready=t%7>=3;
                rom_error=i==4 && reads==3;
                #1;
                if(held && (!request || prior!==address)) $fatal(1,"ROM stall");
                held=request && !rom_ready;
                prior=address;
                if(request && rom_ready) reads++;
                if(we) begin
                    if(wr!==n[10:0] || ^wd===1'bx) $fatal(1,"output");
                    $display("%0d",$signed(wd));
                    n++;
                end
                tick();
            end
            if(i==4) begin
                if(!fault || done) $fatal(1,"missing ROM fault");
            end else if(fault || !done || n!=count || reads!=count*(rotate ? 2 : 1))
                $fatal(1,"retirement");
        end
        $display("PASS vector");
    end
endmodule
