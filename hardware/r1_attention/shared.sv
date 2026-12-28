// One paged GQA group. The command and its addresses stay stable through done.
// DEPTH <= 4096 keeps softmax at 48 fractional bits.
module r1_shared_attention #(parameter integer DEPTH=4096) (
    input wire clk,rst,start,upper,
    input wire [17:0] pos,
    input wire [31:0] query_base,context_base,cache_base,
    output wire [31:0] rd, input wire [63:0] mem,
    output wire we, output wire [31:0] wr, output wire [63:0] wd,
    output wire request, output wire [17:0] position, output wire [8:0] channel,
    input wire hist_ready,hist_fault, input wire [255:0] hist_line,
    output wire done,fault
);
    localparam integer W=DEPTH<=1 ? 1 : $clog2(DEPTH);
    localparam signed [31:0] ZERO=-100000000, SCALE_LOG=-917505; // LOG(379625062)
    localparam [2:0] LOG=0, EXP=1, DOT=2, PLUS=3;
    typedef enum logic [4:0] {
        IDLE, QUERY, LOAD, PRIME, MAC, REDUCE, SCALE, SCORE,
        DIFF_READ, DIFF, DISTANCE, WEIGHT, DENOM,
        PROB_READ, PROB, NORMALIZE, ROUND_P, ENCODE_P, WRITE, FINISH, FAILED
    } phase_t;
    phase_t state;
    reg pv;
    reg [4:0] stripe;
    reg key_sent;
    reg [2:0] h;
    reg [1:0] slot;
    reg [11:0] t,term,received;
    reg [9:0] issued;
    wire [11:0] stop=pos[11:0];
    wire [11:0] last=pv ? stop : 12'd127;
    wire [31:0] offset=upper ? 768 : 0;
    assign done=state==FINISH;
    assign fault=state==FAILED;
    assign we=state==WRITE;
    assign wr=context_base+offset+32'({h,stripe,slot});
    assign position=18'(t);
    assign channel={pv,upper,stripe,2'b00};
    assign request=state==LOAD && t<stop && !key_sent && !rst;

    // The parent registers rd and then reads RAM synchronously. Pack the
    // local page in the same little-endian lane order as a history beat.
    wire local_read=(state==QUERY && issued<768) ||
        (state==LOAD && t==stop && issued<(pv ? 4 : 128));
    assign rd=!local_read ? 0 : state==QUERY ? query_base+offset+32'(issued) :
        cache_base+32'({pv,upper,7'd0})+(pv ? 32'({stripe,2'b00}) : 0)+32'(issued);
`ifdef R1_SCRATCH_L2
    localparam integer SCRATCH_LATENCY=2;
`else
    localparam integer SCRATCH_LATENCY=1;
`endif
    reg [SCRATCH_LATENCY:0] pending;
    reg [1:0] part;
    reg [191:0] pack_data;
    always @(posedge clk) begin
        pending<=rst ? 0 : {pending[SCRATCH_LATENCY-1:0],local_read};
        if(rst || state!=LOAD) part<=0;
        else if(pending[SCRATCH_LATENCY]) begin
            part<=part+1'b1;
            pack_data<={mem,pack_data[191:64]};
        end
    end
    wire [255:0] beat=request ? hist_line : {mem,pack_data};
    wire line_valid=(request && hist_ready) || (pending[SCRATCH_LATENCY] && part==3);

    // Six heads in lockstep for QK and softmax. For PV, broadcast one
    // head's rounded probability to four independent channel reductions.
    wire [5:0] ready,overflow,empty;
    wire [63:0] raw[0:5];
    wire [33:0] code[0:5];
    reg signed [31:0] qpeak[0:5],ppeak[0:5],vpeak[0:3],kpeak;
    reg [63:0] scratch[0:5];
    reg [33:0] key[0:3],value[0:3];
    reg [63:0] out_word[0:3];
    assign wd=out_word[slot];
    wire [11:0] ahead=state==MAC ? term+1'b1 : 0;
    wire [W-1:0] address=pv ? ahead[W-1:0] : t[W-1:0];
    function automatic signed [31:0] larger(input signed [31:0] a,b);
        larger=a>b ? a : b;
    endfunction
    wire signed [31:0] line_peak=larger(larger(code[0][31:0],code[1][31:0]),
                                       larger(code[2][31:0],code[3][31:0]));
    function automatic [6:0] width_bits(input [11:0] n);
        integer j;
        begin
            width_bits=0;
            for(j=0;j<12;j=j+1) if(n[j]) width_bits=7'(j+1);
        end
    endfunction

    genvar i;
    generate for(i=0;i<4;i=i+1) begin : channels
        reg [33:0] keys[0:31],values[0:DEPTH-1];
        always @(posedge clk) begin
            key[i]<=keys[ahead[6:2]];
            value[i]<=values[ahead[W-1:0]];
            if(state==LOAD && ready[0]) begin
                if(pv) values[received[W-1:0]]<=code[i];
                else keys[received[4:0]]<=code[i];
            end
            if(state==LOAD && pv && ready[0])
                vpeak[i]<=received==0 ? $signed(code[i][31:0]) :
                    larger(vpeak[i],code[i][31:0]);
            if(state==REDUCE && pv && ready[0]) out_word[i]<=raw[i];
        end
    end endgenerate

    generate for(i=0;i<6;i=i+1) begin : lanes
        localparam integer C=i<4 ? i : 0;
        reg [33:0] queries[0:127],q;
        // Reuse the same row for scaled score, weight, then encoded P.
        reg [63:0] rows[0:DEPTH-1];
        reg signed [63:0] maximum;
        reg [63:0] sum;
        reg signed [31:0] norm;
        assign empty[i]=sum==0;
        always @(posedge clk) begin
            q<=queries[ahead[6:0]];
            scratch[i]<=rows[address];
            if(state==QUERY && ready[0] && received[9:7]==3'(i)) begin
                queries[received[6:0]]<=code[0];
                qpeak[i]<=received[6:0]==0 ? $signed(code[0][31:0]) :
                    larger(qpeak[i],code[0][31:0]);
            end
            if(state==SCORE && ready[0]) begin
                if(t==0 || $signed(raw[i])>maximum) maximum<=raw[i];
            end
            // At most 4096 nonnegative weights <= 2^48, so no saturation.
            if(state==WEIGHT && ready[0]) sum<=t==0 ? raw[i] : sum+raw[i];
            if(state==DENOM && ready[0]) norm<=code[i][31:0];
            if(state==ENCODE_P && ready[0])
                ppeak[i]<=t==0 ? $signed(code[i][31:0]) : larger(ppeak[i],code[i][31:0]);
            if(ready[0] && (state==SCORE || state==WEIGHT || state==ENCODE_P))
                rows[t[W-1:0]]<=state==ENCODE_P ? {30'd0,code[i]} : raw[i];
        end

        wire [33:0] lhs=pv ? scratch[h][33:0] : q;
        wire [33:0] rhs=pv ? value[C] : key[term[1:0]];
        wire [6:0] fraction;
        wire signed [31:0] argument;
        wire [31:0] logcode;
        wire signbit,z;
        assign code[i]={z,signbit,z ? ZERO : logcode};
        reg valid,neg,zero;
        reg [2:0] op;
        reg [63:0] a,b;
        reg signed [31:0] la;
        always @* begin
            valid=0; op=LOG; a=raw[i]; b=0; la=lhs[31:0]; neg=lhs[32]; zero=lhs[33];
            case(state)
                QUERY: begin valid=i==0 && pending[SCRATCH_LATENCY]; a=mem; end
                LOAD: begin valid=i<4 && line_valid; a=beat[64*C+:64]; end
                MAC: begin valid=!pv || i<4; op=DOT; end
                REDUCE: valid=!pv && ready[0];
                SCALE: begin
                    valid=ready[0]; op=EXP; la=code[i][31:0]+SCALE_LOG;
                    neg=signbit; zero=z;
                end
                DIFF: begin valid=1; op=PLUS; a=maximum; b=-scratch[i]; end
                DISTANCE: begin
                    valid=ready[0]; op=EXP; la=argument+32'sd4194304;
                    neg=0; zero=argument<=-32'sd50000000;
                end
                WEIGHT: begin valid=ready[0] && t==stop; a=t==0 ? raw[i] : sum+raw[i]; end
                PROB: begin valid=1; a=scratch[i]; end
                NORMALIZE: begin
                    // Both inputs have 48 fractional bits, so offsets cancel.
                    valid=ready[0]; op=EXP; la=code[i][31:0]-norm; neg=0; zero=z;
                end
                ROUND_P: valid=ready[0];
                default: ;
            endcase
        end
        stream pe(
            .clk,.rst,.valid,.op,.first(term==0),.last(term==last),.f(fraction),
            .a,.b,.shift(8'd0),.la(la),.lb(rhs[31:0]),.sa(neg),.sb(rhs[32]),
            .za(zero),.zb(rhs[33]),.ready(ready[i]),.result_op(),.raw(raw[i]),
            .fault(overflow[i]),.logcode,.signbit,.zero(z),
            .peak_a(pv ? ppeak[h] : qpeak[i]),.peak_b(pv ? vpeak[C] : kpeak),
            .count_bits(pv ? width_bits(stop) : 7'd7),.fraction,
            .distance(raw[i]),.argument,.l0(32'd0),.l1(32'd0),.l2(32'd0),
            .halve(1'b0),.adjusted()
        );
    end endgenerate

    always @(posedge clk) begin
        if(rst) state<=IDLE;
        else if((request && hist_fault) || |(ready & overflow)) state<=FAILED;
        else case(state)
            IDLE: if(start) begin
                pv<=0; key_sent<=0; stripe<=0; t<=0; issued<=0; received<=0; state<=QUERY;
            end
            QUERY: begin
                if(local_read) issued<=issued+1'b1;
                if(ready[0]) begin
                    received<=received+1'b1;
                    if(received==767) begin received<=0; issued<=0; state<=LOAD; end
                end
            end
            LOAD: begin
                if(local_read) issued<=issued+1'b1;
                if(request && hist_ready) begin
                    if(pv) t<=t+1'b1;
                    else stripe<=stripe+1'b1;
                end
                if(!pv && request && hist_ready && stripe==31) key_sent<=1;
                if(ready[0]) begin
                    if(!pv) kpeak<=received==0 ? line_peak : larger(kpeak,line_peak);
                    received<=received+1'b1;
                    if(received==(pv ? stop : 12'd31)) begin
                        key_sent<=0; received<=0; issued<=0; h<=0; state<=PRIME;
                    end
                end
            end
            PRIME: begin term<=0; state<=MAC; end
            MAC: if(term==last) state<=REDUCE;
                 else term<=term+1'b1;
            REDUCE: if(ready[0]) begin
                slot<=0; state<=pv ? WRITE : SCALE;
            end
            SCALE: if(ready[0]) state<=SCORE;
            SCORE: if(ready[0]) begin
                stripe<=0;
                if(t==stop) begin t<=0; state<=DIFF_READ; end
                else begin t<=t+1'b1; state<=LOAD; end
            end
            DIFF_READ: state<=DIFF;
            DIFF: state<=DISTANCE;
            DISTANCE: if(ready[0]) state<=WEIGHT;
            WEIGHT: if(ready[0]) begin
                if(t==stop) begin t<=0; state<=DENOM; end
                else begin t<=t+1'b1; state<=DIFF_READ; end
            end
            DENOM: if(ready[0]) state<=|empty ? FAILED : PROB_READ;
            PROB_READ: state<=PROB;
            PROB: state<=NORMALIZE;
            NORMALIZE: if(ready[0]) state<=ROUND_P;
            ROUND_P: if(ready[0]) state<=ENCODE_P;
            ENCODE_P: if(ready[0]) begin
                if(t==stop) begin pv<=1; t<=0; state<=LOAD; end
                else begin t<=t+1'b1; state<=PROB_READ; end
            end
            WRITE: if(slot!=3) slot<=slot+1'b1;
                   else if(h!=5) begin h<=h+1'b1; state<=PRIME; end
                   else if(stripe!=31) begin stripe<=stripe+1'b1; t<=0; state<=LOAD; end
                   else state<=FINISH;
            FINISH: state<=IDLE;
            default: state<=FAILED;
        endcase
    end
endmodule
