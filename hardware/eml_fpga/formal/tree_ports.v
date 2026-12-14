// Port wrapper so CXXRTL can drive the two multiplier-free trees of eml_gate0_formal.v directly.
module eml_tree_ports (
    input  wire signed [27:0] x,
    input  wire signed [27:0] l,
    output wire signed [27:0] e,
    output wire signed [27:0] lnv
);
    eml_exp_tree    t (.x(x), .e_q20(e));
    eml_ln_lns_comb u (.l_q20(l), .ln_q20(lnv));
endmodule
