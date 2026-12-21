module check_pe(input wire clk,clear,input wire [31:0] a,b,
    output wire [31:0] i,f,l);
    int8 u0(clk,clear,a[7:0],b[7:0],i);
    bf16 u1(clk,clear,a[31:16],b[31:16],f);
    log8 u2(clk,clear,a[15:8],b[15:8],l);
endmodule
