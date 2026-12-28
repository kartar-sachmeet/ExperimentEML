// Streaming micro-operations. Linear Q16, log2 Q9, signed 32-bit.
// External scratch supplies replay, signs, masks and per-vector maxima.
// One shared exp2 mantissa ROM, one log2 mantissa ROM.
module r2_vector(input clk,rst,input [3:0] op,
                 input signed [31:0] a,b,c, output reg signed [31:0] y);
    localparam INIT=0,SQUARE=1,NORM=2,ROT0=3,ROT1=4,CENTER=5,
               DOT=6,STEP=7,SOFTSUM=8,PROB=9,SWIGLU=10,LOG=11,
               NAT=12,EXP=13,BASE=14,CORRECT=15;
    reg [15:0] exp_rom [0:511];
    reg [8:0] log_rom [0:511];
    initial begin
        $readmemh("exp.hex",exp_rom);
        $readmemh("log.hex",log_rom);
    end
    reg [47:0] total;
    reg signed [31:0] prior;
    wire signed [31:0] arg = op==SQUARE ? a+a :
        op==SWIGLU ? (a>0 ? -a : a) :
        op==ROT0 || op==ROT1 ? a+b : op==DOT ? b : a;
    wire [15:0] mant=exp_rom[arg[8:0]];
    wire signed [31:0] sh=(arg>>>9)+1;
    wire [31:0] mag=sh<0 ? {16'b0,mant} >> (-sh) : {16'b0,mant} << sh;
    wire signed [31:0] term=c[0] ? -mag : mag;
    wire [47:0] lin=op==LOG ? {16'b0,(a<0 ? -a : a)} :
                    op==SWIGLU ? 48'd65536+mag : total;
    integer i;
    reg [5:0] msb;
    always @* begin
        msb=0;
        for(i=0;i<48;i=i+1) if(lin[i]) msb=i;
    end
    wire [47:0] norm=lin<<(47-msb);
    wire signed [31:0] lg=lin==0 ? -32'sd65536 :
        {17'b0,msb,log_rom[norm[46:38]]}-32'd8192;
    // Q16 natural units -> Q9 octaves using 739/512 for log2(e).
    wire signed [47:0] wide={{16{a[31]}},a};
    wire signed [47:0] nat_log=(wide<<<9)+(wide<<<8)-(wide<<<5)+(wide<<<1)+wide;

    // DOT starts a Q14 dot drain at Q9 log scale b. Issue STEP
    // sixteen times, then BASE, or CORRECT to combine with prior BASE.
    reg [15:0] factor;
    reg [63:0] partial,addend;
    reg negative;
    reg signed [31:0] shift;
    wire [63:0] scaled=shift<0 ? (partial+(64'd1<<(-shift-1)))>>(-shift)
                               : partial<<shift;
    wire signed [31:0] drained=negative ? -scaled[31:0] : scaled[31:0];
    always @(posedge clk) begin
        if(rst) begin
            total<=0; y<=0; prior<=0; factor<=0;
            partial<=0; addend<=0; negative<=0; shift<=0;
        end else case(op)
            INIT: total<={16'b0,a}; // N*epsilon for norm, 0 for softmax
            SQUARE,SOFTSUM: total<=total+mag;
            NORM: y<=a+((b-lg)>>>1); // log(x gamma), log(N)
            ROT0: prior<=term;
            ROT1: y<=prior+term;
            CENTER: y<=a-b;
            DOT: begin
                negative<=a<0; factor<=mant; shift<=(b>>>9)-13;
                partial<=0; addend<={32'b0,(a<0 ? -a : a)};
            end
            STEP: begin
                if(factor[0]) partial<=partial+addend;
                factor<=factor>>1; addend<=addend<<1;
            end
            BASE: begin prior<=drained; y<=drained; end
            CORRECT: y<=prior+drained;
            PROB: y<=a-lg;
            SWIGLU: y<=b+(a<0 ? a : 0)-lg;
            LOG: y<=lg;
            NAT: y<=nat_log>>>16;
            EXP: y<=term;
        endcase
    end
endmodule

// Q14 -> Q16, Q9 scale. Four radix-16 shift/add stages. The caller
// supplies a Q16 scratch read at retirement (zero for the first pass).
module r2_scale(input clk,rst,valid, input signed [31:0] dot,
    input signed [15:0] scale, input signed [31:0] base,
    output reg signed [31:0] y, output reg overflow, output reg done);
    reg [15:0] rom [0:511];
    initial $readmemh("exp.hex",rom);
    wire [31:0] mag [0:4];
    wire [15:0] coeff [0:4];
    wire [47:0] acc [0:4];
    wire signed [8:0] distance [0:4];
    wire neg [0:4], go [0:4];
    assign mag[0]=dot<0 ? -dot : dot;
    assign coeff[0]=rom[scale[8:0]];
    assign distance[0]=9'sd13-($signed(scale)>>>9);
    assign neg[0]=dot<0;
    assign go[0]=valid;
    assign acc[0]=0;
    for(genvar j=0;j<4;j=j+1) begin: stage
        reg [31:0] m;
        reg [15:0] f;
        reg [47:0] p;
        reg signed [8:0] d;
        reg n,v;
        wire gated;
        r2_icg gate(clk,go[j],gated);
        wire [47:0] a={16'b0,mag[j]};
        wire [47:0] lo=(coeff[j][12]?a:0)+(coeff[j][13]?a<<1:0);
        wire [47:0] hi=(coeff[j][14]?a<<2:0)+(coeff[j][15]?a<<3:0);
        always @(posedge gated) begin
            p<= (acc[j]<<4)+lo+hi;
            m<=mag[j]; f<=coeff[j]<<4; d<=distance[j]; n<=neg[j];
        end
        always @(posedge clk) v<=!rst && go[j];
        assign mag[j+1]=m;
        assign coeff[j+1]=f;
        assign acc[j+1]=p;
        assign distance[j+1]=d;
        assign neg[j+1]=n;
        assign go[j+1]=v;
    end
    wire signed [8:0] shift=distance[4];
    // Q9 scale spans [-64,64), so even the largest left shift fits.
    wire [99:0] extended={52'b0,acc[4]};
    wire [99:0] scaled=shift>0 ?
        (extended+(100'd1<<(shift-1)))>>shift : extended<<(-shift);
    wire too_big=scaled>(neg[4]?100'd2147483648:100'd2147483647);
    wire signed [31:0] term=too_big ? (neg[4]?32'h80000000:32'h7fffffff)
                                    : (neg[4]?-scaled[31:0]:scaled[31:0]);
    wire signed [32:0] combined=term+base;
    wire clip=combined[32]!=combined[31];
    always @(posedge clk) begin
        done<=!rst && go[4];
        overflow<=!rst && go[4] && (too_big || clip);
        if(go[4]) y<=clip ? (combined[32]?32'h80000000:32'h7fffffff) : combined[31:0];
    end
endmodule

// V2 scalar micro-ops. Q16 scratch, Q9 logs. RESIDUAL returns a
// sign-extended 25-bit Q10 code. Read it back shifted left six.
// overflow flags linear/reduction saturation, clip flags residual saturation.
module r2_scalar(input clk,rst,input [3:0] op,
    input signed [31:0] a,b,c, output reg signed [31:0] y,
    output reg overflow,clip);
    localparam INIT=0,SQUARE=1,NORM=2,ROT0=3,ROT1=4,CENTER=5,
               RESIDUAL=6,ADD=7,SOFTSUM=8,PROB=9,SWIGLU=10,LOG=11,
               NAT=12,EXP=13;
    reg [15:0] exp_rom [0:511];
    reg [8:0] log_rom [0:511];
    initial begin
        $readmemh("exp.hex",exp_rom);
        $readmemh("log.hex",log_rom);
    end
    reg [47:0] total;
    reg signed [31:0] prior;
    wire signed [32:0] ax=a,bx=b;
    wire signed [32:0] arg=op==SQUARE ? ax+ax :
        op==SWIGLU ? (ax>0 ? -ax : ax) :
        op==ROT0 || op==ROT1 ? ax+bx : ax;
    wire [15:0] mant=exp_rom[arg[8:0]];
    wire signed [32:0] sh=(arg>>>9)+1;
    wire [47:0] mag=sh<0 ? {32'b0,mant}>>(-sh) : {32'b0,mant}<<sh;
    wire [48:0] sum={1'b0,total}+mag;
    wire term_sat=sh>32 || mag>(c[0]?48'd2147483648:48'd2147483647);
    wire signed [31:0] term=term_sat ? (c[0]?32'h80000000:32'h7fffffff)
                                      : (c[0]?-mag[31:0]:mag[31:0]);
    wire [47:0] lin=op==LOG ? {16'b0,(a<0 ? -a : a)} :
                    op==SWIGLU ? 48'd65536+mag : total;
    integer i;
    reg [5:0] msb;
    always @* begin
        msb=0;
        for(i=0;i<48;i=i+1) if(lin[i]) msb=i;
    end
    wire [47:0] norm=lin<<(47-msb);
    wire signed [31:0] lg=lin==0 ? -32'sd65536 :
        {17'b0,msb,log_rom[norm[46:38]]}-32'd8192;
    wire signed [47:0] wide=a;
    wire signed [47:0] nat_log=(wide<<<9)+(wide<<<8)-(wide<<<5)+(wide<<<1)+wide;
    wire signed [33:0] rounded=($signed(a)+$signed(b)+34'sd32)>>>6;
    wire res_sat=rounded>16777215 || rounded< -16777216;
    wire signed [24:0] code=res_sat ? (rounded[33]?25'h1000000:25'h0ffffff)
                                     : rounded[24:0];
    wire signed [32:0] rot=prior+term;
    wire signed [32:0] linear=op==ROT1 ? rot : op==CENTER ? ax-bx : ax+bx;
    wire sat=linear[32]!=linear[31];
    always @(posedge clk) begin
        overflow<=0; clip<=0;
        if(rst) begin total<=0; prior<=0; y<=0; end
        else case(op)
            INIT: total<={16'b0,a};
            SQUARE,SOFTSUM: begin
                total<=sh>32 || sum[48] ? 48'hffffffffffff : sum[47:0];
                overflow<=sh>32 || sum[48];
            end
            NORM: y<=a+((b-lg)>>>1);
            ROT0: begin prior<=term; overflow<=term_sat; end
            ROT1,CENTER,ADD: begin
                y<=sat ? (linear[32]?32'h80000000:32'h7fffffff) : linear[31:0];
                overflow<=sat || (op==ROT1 && term_sat);
            end
            RESIDUAL: begin y<=code; clip<=res_sat; end
            PROB: y<=a-lg;
            SWIGLU: y<=b+(a<0 ? a : 0)-lg;
            LOG: y<=lg;
            NAT: y<=nat_log>>>16;
            EXP: begin y<=term; overflow<=term_sat; end
        endcase
    end
endmodule
