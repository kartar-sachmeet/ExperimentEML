// Host scheduled Qwen datapath. One independent command per clock. DOT is a
// multi-command reduction. Host streams addresses/operands and retains results.
// Auxiliary control outputs are combinational and sampled before issue.
module stream (
    input wire clk, rst, valid,
    input wire [2:0] op,
    input wire first,last,
    input wire [6:0] f,
    input wire [63:0] a,b,
    input wire [7:0] shift,
    input wire [31:0] la,lb,
    input wire sa,sb,za,zb,
    output wire ready,
    output wire [2:0] result_op,
    output wire [63:0] raw,
    output wire fault,
    output wire [31:0] logcode,
    output wire signbit,zero,

    // Dynamic scale from upper bound on log product and ceil(log2(width)).
    input wire signed [31:0] peak_a,peak_b,
    input wire [6:0] count_bits,
    output wire [6:0] fraction,
    // exp(-distance) where distance is Q32.32 after attention scaling.
    input wire [63:0] distance,
    output wire signed [31:0] argument,
    input wire signed [31:0] l0,l1,l2,
    input wire halve,
    output wire signed [31:0] adjusted
);
    wire signed [32:0] peak={peak_a[31],peak_a}+{peak_b[31],peak_b};
    wire signed [32:0] headroom=33'sd59-$signed({26'b0,count_bits})-(peak >>> 18);
    assign fraction=headroom<0 ? 0 : headroom>62 ? 7'd62 : headroom[6:0];
    // log2(e) in Q32, with truncation in the same order as the CPU reference.
    localparam [32:0] LOG2E=33'd6196328019;
    wire [63:0] acc[0:33];
    assign acc[0]=0;
    genvar k;
    generate for(k=0;k<=32;k=k+1) begin : constant_terms
        assign acc[k+1]=acc[k]+(LOG2E[k] ? distance>>(32-k) : 64'd0);
    end endgenerate
    wire [63:0] rounded=(acc[33]+8192)>>14;
    assign argument=distance>=(64'd48<<32) ? -32'sd100000000 : -$signed(rounded[31:0]);
    wire signed [31:0] total=l0+l1-l2;
    assign adjusted=halve ? total >>> 1 : total;
    qf_pe #(.EXP_ROM("hardware/qwen_fixed/exp.hex"),.LOG_ROM("hardware/qwen_fixed/log.hex")) core(.clk(clk),.rst(rst),.in_valid(valid),.in_op(op),.in_first(first),.in_last(last),
         .in_f(f),.in_a(a),.in_b(b),.in_k(shift),.in_la(la),.in_lb(lb),
         .in_sa(sa),.in_sb(sb),.in_za(za),.in_zb(zb),.out_valid(ready),
         .out_op(result_op),.out_raw(raw),.out_ovf(fault),.out_l(logcode),.out_s(signbit),.out_z(zero));
endmodule
