// Eight independent elements per batch. One stream command/clock, five passes.
// Parent registers rd, then mem, and commits a captured write one edge later.
module r1_swiglu(
    input wire clk, rst, start,
    input wire [63:0] mem,
    output wire [14:0] rd,
    output wire we,
    output wire [13:0] wr,
    output wire [63:0] wd,
    output wire done, fault
);
    localparam [2:0] G_LOG=0, U_LOG=1, DECAY=2, DEN_LOG=3, OUTPUT_EXP=4;
    localparam signed [31:0] ZERO=-100000000, Q48_OFFSET=4194304;
    localparam [13:0] LAST=8959;

    reg active, fetching, failed, committing, finished;
    reg [2:0] pass;
    reg [13:0] index, written;
    // Delay the whole request tag before the existing operand and stream stages.
`ifdef R1_SCRATCH_L2
    reg fetch_d;
    reg [2:0] pass_d, lane_d;
    always @(posedge clk) begin
        if(rst || failed || !active || bad) begin
            fetch_d<=0; pass_d<=0; lane_d<=0;
        end else begin
            fetch_d<=fetching; pass_d<=pass; lane_d<=index[2:0];
        end
    end
`else
    wire fetch_d=fetching;
    wire [2:0] pass_d=pass, lane_d=index[2:0];
`endif
    reg [8:0] valid;
    reg [2:0] phase [0:8], lane [0:8];
    wire [2:0] src=lane[2], dst=lane[8];
    wire [2:0] issue=phase[2], retire=phase[8];
    assign rd=pass==U_LOG ? 15'd8960+{1'b0,index} : {1'b0,index};

    reg signed [31:0] arg [0:7], gate_log [0:7], numerator [0:7], den_log [0:7];
    reg gate_neg [0:7], negative [0:7];
    reg [63:0] denominator [0:7];

    // Keep the executor RAM read separate from negation and log conversion.
    reg [63:0] operand;
    always @(posedge clk) operand <= mem;

    // Match stream.sv exactly: shift each term before summation. A single
    // constant multiply would round differently. For |gate| < 48 in Q32.32
    // the sum is below 70 * 2^32. Larger magnitudes use the cutoff.
    localparam [32:0] LOG2E=33'd6196328019;
    reg [63:0] magnitude;
    reg [38:0] partial [0:5];
    reg [38:0] total;
    reg cutoff_q, cutoff_qq;
    always @(posedge clk) begin
        if(valid[2] && issue==G_LOG) magnitude<=operand[63] ? -operand : operand;
        if(valid[3] && phase[3]==G_LOG) cutoff_q<=magnitude>=(64'd48<<32);
        if(valid[4] && phase[4]==G_LOG) begin
            cutoff_qq<=cutoff_q;
            total<=partial[0]+partial[1]+partial[2]+partial[3]+partial[4]+partial[5]+39'd8192;
        end
    end
    for(genvar g=0;g<6;g++) begin : groups
        wire [38:0] terms [0:6];
        assign terms[0]=0;
        for(genvar j=0;j<6;j++) begin : bits
            localparam integer K=g*6+j;
            if(K<33) assign terms[j+1]=terms[j]+(LOG2E[K] ? magnitude[38:0]>>(32-K) : 39'd0);
            else assign terms[j+1]=terms[j];
        end
        always @(posedge clk)
            if(valid[3] && phase[3]==G_LOG) partial[g]<=terms[6];
    end
    wire signed [31:0] argument=cutoff_qq ? ZERO : -$signed({7'd0,total[38:14]});
    wire [31:0] logcode;
    wire [63:0] raw;
    wire ready, overflow, zero;
    wire [2:0] result_op;
    wire signed [31:0] log_value=zero ? ZERO : $signed(logcode);
    wire is_exp=issue==DECAY || issue==OUTPUT_EXP;
    // Test the zero cutoff before adjusting the fractional precision.
    wire signed [31:0] value=issue==DECAY ? arg[src] :
        numerator[src]-den_log[src]+Q48_OFFSET;
    wire signed [31:0] exp_code=issue==DECAY ? value+Q48_OFFSET : value;
    stream arithmetic(
        .clk,.rst,.valid(valid[2] && active),.op(is_exp ? 3'd1 : 3'd0),
        .first(1'b0),.last(1'b0),.f(7'd32),
        .a(issue==DEN_LOG ? denominator[src] : operand),.b(64'd0),.shift(8'd0),
        .la(exp_code),.lb(32'd0),.sa(issue==OUTPUT_EXP && negative[src]),.sb(1'b0),
        .za(value<=-32'sd50000000),.zb(1'b0),
        .ready,.result_op,.raw,.fault(overflow),.logcode,.signbit(),.zero,
        .peak_a(32'd0),.peak_b(32'd0),.count_bits(7'd0),.fraction(),
        .distance(64'd0),.argument(),.l0(32'd0),.l1(32'd0),.l2(32'd0),.halve(1'b0),.adjusted()
    );

    wire [2:0] expected=(retire==DECAY || retire==OUTPUT_EXP) ? 3'd1 : 3'd0;
    wire signed [64:0] sum={raw[63],raw}+65'sd281474976710656;
    wire bad_add=sum[64]!=sum[63] || sum[63:0]==64'h8000000000000000;
    wire bad=ready!=valid[8] || (ready && (overflow || result_op!=expected ||
                                          (retire==DECAY && bad_add)));
    assign we=active && !rst && ready && !bad && retire==OUTPUT_EXP;
    assign wr=written;
    assign wd=raw;
    assign fault=failed;
    assign done=finished;

    integer i;
    always @(posedge clk) begin
        if(rst) begin
            active<=0; fetching<=0; failed<=0; committing<=0; finished<=0;
            valid<=0; pass<=G_LOG; index<=0; written<=0;
        end else if(!failed) begin
            finished<=committing;
            committing<=0;
            if(!active) begin
                if(start && !committing) begin
                    active<=1; fetching<=1; pass<=G_LOG; index<=0; written<=0;
                end
            end else if(bad) begin
                failed<=1; active<=0; fetching<=0; valid<=0;
            end else begin
                valid<={valid[7:0],fetch_d};
                phase[0]<=pass_d; lane[0]<=lane_d;
                for(i=1;i<9;i=i+1) begin
                    phase[i]<=phase[i-1]; lane[i]<=lane[i-1];
                end
                if(fetching) begin
                    if(index[2:0]!=7) index<=index+1'b1;
                    else if(pass!=OUTPUT_EXP) begin
                        index<=index-14'd7; pass<=pass+1'b1;
                    end else if(index==LAST) fetching<=0;
                    else begin index<=index+1'b1; pass<=G_LOG; end
                end

                // Per-lane state is overwritten only after the prior batch's
                // last consumer issued. No reset or clearing of data RAM needed.
                if(valid[2] && issue==G_LOG) begin
                    // The magnitude pipeline writes three edges after issue.
                    // Both consumers are at least eight edges later.
                    gate_neg[src]<=operand[63];
                end
                if(valid[2] && issue==U_LOG) negative[src]<=gate_neg[src]^operand[63];
                if(valid[5] && phase[5]==G_LOG) arg[lane[5]]<=argument;
                if(ready) case(retire)
                    G_LOG: gate_log[dst]<=log_value;
                    U_LOG: numerator[dst]<=gate_log[dst]+log_value+
                                          (gate_neg[dst] ? arg[dst] : 32'sd0);
                    DECAY: denominator[dst]<=sum[63:0];
                    DEN_LOG: den_log[dst]<=log_value;
                    OUTPUT_EXP: begin
                        if(written==LAST) begin
                            active<=0; committing<=1;
                        end else written<=written+1'b1;
                    end
                    default: failed<=1;
                endcase
            end
        end
    end
endmodule
