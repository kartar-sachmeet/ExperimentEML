// Directed pipeline and overflow tests independent of the model fixture.
module mac_test;
 reg clk=0, rst=1, valid=0, first=0, last=0;
 reg [33:0] activation;
 reg [13:0] weight [0:31];
 reg [6:0] fraction [0:31];
 wire [63:0] result [0:31];
 wire accept, done, fault;
 mac_bank dut(.*);
 task automatic tick;
   #1; clk=1; #1; clk=0; #1;
 endtask
 task automatic word(input bit begin_row,end_row, input [5:0] ea,ew,input [6:0] f);
   valid=1;first=begin_row;last=end_row;
   activation={2'b00,ea,26'h2000000};
   for(integer j=0;j<32;j++) begin
     weight[j]={j[0],j[1]?6'd0:ew,7'd0};
     fraction[j]=f;
   end
   tick();
   if (!accept) $fatal(1,"input stalled");
   valid=0;
 endtask
 task automatic check_row(input [63:0] mag);
   if(!done || fault) $fatal(1,"wrong status");
   for(integer j=0;j<32;j++)
     if(result[j] !== (j[1] ? 64'd0 : j[0] ? -mag : mag))
       $fatal(1,"lane %d got %h expected magnitude %h",j,result[j],mag);
 endtask
 task automatic check_fault;
   repeat(10) tick();
   if(!fault) $fatal(1,"missed overflow");
   repeat(4) tick();
   if(!fault) $fatal(1,"lost sticky error");
   rst=1; tick(); rst=0;
   if(fault || done) $fatal(1,"failed reset");
 endtask
 initial begin
   tick();rst=0;
   word(1,0,33,33,32);
   tick(); // bubble, then a different fraction which must be ignored
   word(0,1,33,33,0);
   word(1,1,17,16,32); // half a Q32.32 unit, rounded during alignment
   word(1,1,17,16,33); // same value rounded during final conversion
   repeat(6) tick();
   check_row(64'd8589934592);
   tick();check_row(1);
   tick();check_row(1);
   word(1,1,63,63,32); // aligned product too large
   check_fault();
   word(1,0,48,48,32); // two 2^62 terms
   word(0,1,48,48,32);
   check_fault();
   word(1,1,49,49,0); // sum fits but Q32.32 output does not
   check_fault();
   $display("MAC directed checks passed");
   $finish;
 end
endmodule
