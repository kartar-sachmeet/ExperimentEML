// Standalone address and data-contract probe. No DUT or bus timing model.
module row_probe;
    logic [63:0] words [0:1535];
    logic [31:0] addr, id;
    logic [63:0] digest;
    initial begin
        $readmemh("row.hex",words);
        digest=0;
        for (int k=0;k<3;k++) begin
            id=(k==0)?0:((k==1)?17:151935);
            for (int col=0;col<1536;col++) begin
                addr=32'h10000000+(id<<10)+(id<<9)+col;
                if (addr!=32'h10000000+id*1536+col || addr>=32'h20000000) $fatal;
                if (k==1) digest={digest[62:0],digest[63]} ^ words[col];
            end
        end
        $display("ROW %016x",digest);
        $finish;
    end
endmodule
