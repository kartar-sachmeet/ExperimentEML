// Primitive harness: every unit fed each cycle, outputs sampled after their latency.
module prim_top(input clk, input [35:0] a, input [35:0] b, input signed [35:0] l,
 input signed [33:0] q, input signed [35:0] x, input signed [31:0] ly,
 output [35:0] s, output signed [31:0] la, output sa, output za,
 output [35:0] ya, output oa, output ua, output [35:0] fq,
 output signed [33:0] cx, output signed [33:0] cl, output [35:0] sh);
 f36_add u_add(clk, a, b, s);
 wire signed [31:0] lb; wire sb, zb; wire [35:0] yb; wire ob, ub;
 lns_flog2x2 u_log(clk, a, la, sa, za, b, lb, sb, zb);
 lns_fexp2x2 u_exp(clk, l, ya, oa, ua, l, yb, ob, ub);
 lns_fix26_to_f36 u_fix(clk, q, fq);
 lns_cmul_log2e u_c1(clk, x, cx);
 lns_cmul_ln2 u_c2(clk, ly, cl);
 f36_shr u_sh(a, b[5:0], sh);
endmodule
