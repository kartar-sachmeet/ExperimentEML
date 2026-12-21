`timescale 1ns/1ps
module photo_lane_tb;
    logic clk=0, rst=1, in_valid=0, op_neg=0, g_sign=0;
    logic [31:0] x_in=0, w_in=0;
    wire out_valid;
    wire [1:0] out_mode;
    wire [31:0] term_grad;
    always #2 clk = ~clk;
    eml_fused_signed4_lane dut (
        .clk(clk), .rst(rst), .stall(1'b0), .in_valid(in_valid),
        .mode(2'd2), .op_neg(op_neg), .g_sign(g_sign), .g_zero(1'b0),
        .clear_acc(1'b0), .x_in(x_in), .w_in(w_in), .ref_lse(34'd0),
        .ln_abs_g(32'd0), .ln_start(1'b0), .ln_acc_in(36'd0), .ln_max_in(34'd0),
        .out_valid(out_valid), .out_mode(out_mode), .term_grad(term_grad)
    );
    localparam N = 720896;
    logic [95:0] vectors [0:N-1];
    integer sent=0, received=0, layer=0, j;
    integer lengths [0:6];
    initial begin
        lengths[0]=196608;
        for (j=1;j<=4;j=j+1) lengths[j]=65536;
        lengths[5]=131072;
        lengths[6]=131072;
        $readmemh("photo_lane.hex",vectors);
        @(negedge clk);
        rst=0;
        for (layer=0;layer<7;layer=layer+1) begin
            for (j=0;j<lengths[layer];j=j+1) begin
                in_valid=1;
                {x_in,w_in}=vectors[sent][95:32];
                op_neg=sent[0];
                g_sign=sent[0]^sent[1];
                sent=sent+1;
                @(negedge clk);
            end
            in_valid=0;
            repeat(4) @(negedge clk);
        end
        #1;
        if (received!=N || sent!=N) $fatal(1,"Incomplete replay");
        $display("JEPA_PASS %0d",received);
        $finish;
    end
    always @(negedge clk) begin
        if (out_valid) begin
            if (received>=N || out_mode!==2'd2 || term_grad!==vectors[received][31:0])
                $fatal(1,"CXXRTL mismatch at %0d",received);
            received=received+1;
        end
    end
endmodule
