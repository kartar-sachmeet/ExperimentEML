// Q18 log2 magnitude relative to the activation vector's absolute maximum.
// Signed zero is harmless. Round ties to even before clipping the code.
module r1_log8_core #(parameter bit PIPE=0) (
 input wire clk,rst,valid,first,last,
 input wire [33:0] x,
 input wire signed [31:0] xpeak,
 input wire [255:0] weights,
 input wire signed [31:0] peaks [0:31],
 output reg complete,
 output wire [69:0] result [0:31]
);
 wire [32:0] delta={xpeak[31],xpeak}-{x[31],x[31:0]};
 wire round_up=delta[14] && (|delta[13:0] || !delta[15]);
 wire [6:0] code=x[33] || delta>33'd4390912 ? 0 :
                 delta>=33'd4128768 ? 7'd127 : 7'd1+delta[21:15]+round_up;
 wire [7:0] activation;
 wire [255:0] pe_weights;
 wire clear;
 if(PIPE) begin : encode
    reg [7:0] activation_d;
    reg [255:0] weights_d;
    reg valid_d,first_d,last_d;
    always @(posedge clk) begin
       activation_d<={x[32],code};
       weights_d<=weights;
       valid_d<=!rst && valid;
       first_d<=!rst && first;
       last_d<=!rst && last;
       complete<=!rst && valid_d && last_d;
    end
    // The PE accumulates every clock, including bubbles during drain.
    assign activation=valid_d ? activation_d : 8'd0;
    assign clear=valid_d && first_d;
    assign pe_weights=weights_d;
 end else begin : bypass
    assign activation=valid ? {x[32],code} : 8'd0;
    assign clear=valid && first;
    assign pe_weights=weights;
    always @(posedge clk) complete<=!rst && valid && last;
 end
 for(genvar j=0;j<32;j++) begin : lanes
    wire [31:0] dot;
    log8 pe(.clk,.clear,.x(activation),.w(pe_weights[j*8+:8]),.sum(dot));
    wire [32:0] scale={xpeak[31],xpeak}+{peaks[j][31],peaks[j]};
    assign result[j]={5'b0,scale,dot};
 end
endmodule

// Serialize the completed dots. Apply the combined log2 scale once per row.
// Q15 mantissa from the existing exp2 table, pipelined shift-add, Q32.32 out.
module r1_log8_drain(
 input wire clk,rst,available,out_ready,
 input wire [69:0] result [0:31],
 output wire out_valid, output wire [63:0] out_data, output wire scale_fault
);
 reg [5:0] issued;
 reg [17:0] valid;
 reg [35:0] rom [0:511];
 initial $readmemh("hardware/qwen_hbm/exp36.hex",rom);
 reg [15:0] factor [0:16];
 reg [31:0] magnitude [0:16];
 reg [47:0] product [0:16];
 reg [15:0] shift [0:16];
 reg negative [0:16];
 wire [69:0] entry=result[issued[4:0]];
 wire [35:0] coeff=rom[entry[49:41]];
 wire advance=!out_valid || out_ready;
 always @(posedge clk) begin
    if(rst) begin issued<=0; valid<=0; end
    else if(advance) begin
       valid<={valid[16:0],available && !issued[5]};
       if(available && !issued[5]) issued<=issued+1'b1;
    end
    if(advance) begin
       factor[0]<={1'b1,coeff[29:15]};
       magnitude[0]<=entry[31] ? -entry[31:0] : entry[31:0];
       product[0]<=0;
       negative[0]<=entry[31];
       shift[0]<={entry[64],entry[64:50]}+16'd3;
    end
 end
 for(genvar i=0;i<16;i++) begin : multiply
    always @(posedge clk) if(advance) begin
       factor[i+1]<=factor[i];
       magnitude[i+1]<=magnitude[i];
       product[i+1]<=product[i]+(factor[i][i] ? {16'd0,magnitude[i]}<<i : 48'd0);
       negative[i+1]<=negative[i];
       shift[i+1]<=shift[i];
    end
 end
 wire [62:0] scaled;
 wire overflow;
 qf_mshift #(.W(48)) rescale(.mag(product[16]),.k(shift[16]),.out(scaled),.ovf(overflow));
 reg [63:0] data;
 reg fault;
 always @(posedge clk) if(advance) begin
    data<=negative[16] ? -{1'b0,scaled} : {1'b0,scaled};
    fault<=overflow;
 end
 assign out_valid=valid[17];
 assign out_data=data;
 assign scale_fault=out_valid && fault;
endmodule

`ifdef R1_LOG8_K2
// Two independent modulo-2^32 reductions. Only the merged dot is rescaled.
module r1_log8_pair(
 input wire clk,rst,valid,first,last,
 input wire [67:0] pair_q,
 input wire signed [31:0] xpeak,
 input wire [511:0] weights,
 input wire signed [31:0] peaks [0:31],
 output wire complete,
 output wire [69:0] result [0:31]
);
 wire [69:0] lo [0:31], hi [0:31];
 r1_log8_core #(.PIPE(1)) even(.clk,.rst,.valid,.first,.last,.x(pair_q[33:0]),.xpeak,
    .weights(weights[255:0]),.peaks,.complete,.result(lo));
 r1_log8_core #(.PIPE(1)) odd(.clk,.rst,.valid,.first,.last,.x(pair_q[67:34]),.xpeak,
    .weights(weights[511:256]),.peaks,.complete(),.result(hi));
 for(genvar j=0;j<32;j++)
    assign result[j]={lo[j][69:32],lo[j][31:0]+hi[j][31:0]};
endmodule
`endif
