module pair(input clk,input rst_n,input [1:0] shift,input [1:0] latch,input [1:0] din,
            output [1:0] dout,output [1:0] active);
board engine0(clk,rst_n,shift[0],latch[0],din[0],dout[0],active[0]);
board engine1(clk,rst_n,shift[1],latch[1],din[1],dout[1],active[1]);
endmodule
