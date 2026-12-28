module fakeram45_512x64(input clk,ce_in,we_in,input [8:0] addr_in,
    input [63:0] wd_in,w_mask_in,output reg [63:0] rd_out);
`ifndef SYNTHESIS
    reg [63:0] words[0:511];
    always @(posedge clk) if(ce_in) begin
        if(we_in) words[addr_in]<=(words[addr_in] & ~w_mask_in) | (wd_in & w_mask_in);
        else rd_out<=words[addr_in];
    end
`endif
endmodule
