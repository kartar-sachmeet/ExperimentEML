// Output stationary Q18 dot bank. A tile of N result rows shares one
// activation per cycle. The source holds its payload until accepted.
// The credit counter models a serial-to-wide gearbox fed at link_bits/cycle.
// Charge W bits per weight plus 7 bits of scale per row, including padding.
// Activation replay and the parallel result sink are assumed on chip.
module bank #(parameter integer N=4, parameter integer W=34) (
    input wire clk,rst,valid,first,last,
    input wire [15:0] link_bits,
    input wire [33:0] activation,
    input wire [W-1:0] weight [0:N-1],
    input wire [6:0] fraction [0:N-1],
    output wire accept,done,fault,
    output wire [63:0] result [0:N-1]
);
    localparam [16:0] WORD=N*W;
    localparam [16:0] INITIAL=N*(W+7);
    reg [16:0] credits;
    wire [16:0] cost=first ? INITIAL : WORD;
    wire [16:0] balance=credits+{1'b0,link_bits};
    assign accept=valid && (link_bits==0 || balance>=cost);
    always @(posedge clk) begin
        if(rst || link_bits==0) credits<=0;
        else if(valid) begin
            if(accept) credits<=balance-cost>INITIAL ? INITIAL : balance-cost;
            else credits<=balance;
        end
    end
    wire [N-1:0] issued,overflow;
    assign done=&issued;
    assign fault=(|(overflow & issued)) || ((|issued) && !done);
    genvar i;
    generate for(i=0;i<N;i=i+1) begin : rows
        wire [33:0] decoded;
        if(W==14) begin : compact
            reg [17:0] lut [0:127];
            initial $readmemh("hardware/qwen_stream/mantissa.hex",lut);
            wire [5:0] exponent=weight[i][12:7];
            wire [13:0] integral={8'd0,exponent}-14'd33;
            assign decoded={exponent==0,weight[i][13],integral,lut[weight[i][6:0]]};
        end else begin : direct
            assign decoded=weight[i];
        end
        qf_pe #(.EXP_ROM("hardware/qwen_fixed/exp.hex"),.LOG_ROM("hardware/qwen_fixed/log.hex")) lane(
            .clk(clk),.rst(rst),.in_valid(accept),.in_op(3'd2),.in_first(first),.in_last(last),
            .in_f(fraction[i]),.in_a(64'd0),.in_b(64'd0),.in_k(8'd0),
            .in_la(activation[31:0]),.in_sa(activation[32]),.in_za(activation[33]),
            .in_lb(decoded[31:0]),.in_sb(decoded[32]),.in_zb(decoded[33]),
            .out_valid(issued[i]),.out_raw(result[i]),.out_ovf(overflow[i]),
            .out_op(),.out_l(),.out_s(),.out_z());
    end endgenerate
endmodule
