// Formal miter over all 30 mantissa fraction bits and all signed shifts.
module align_proof(input wire [29:0] fraction,input wire [15:0] k,output wire mismatch);
    wire [32:0] mag={3'b001,fraction};
    wire [62:0] a,b;
    wire x,y;
    qf_mshift #(.W(33),.KW(16)) original(.mag(mag),.k(k),.out(a),.ovf(x));
    tile_align compact(.mag(mag),.k(k),.out(b),.ovf(y));
    assign mismatch=(a!=b)||(x!=y);
endmodule
