// One vector per start. Cache signed logs once. Feed the LOG and EXP
// pipelines concurrently during gamma scaling and rotary multiplication.
// Parent registers rd, then mem. ROM requests can stall independently.
module r1_log8_vector(
 input wire clk,rst,start,rotate,
 input wire [11:0] count,
 input wire [31:0] base,
 input wire [63:0] mem,rom_data,
 input wire rom_ready,rom_error,
 output wire request, output wire [31:0] address,
 output wire [10:0] rd,wr,
 output wire we, output wire [63:0] wd,
 output reg done,fault
);
 localparam signed [31:0] EPS=-2450157, LOG_N=2774784, ZERO=-100000000;
 typedef enum logic [2:0] {IDLE,SCAN,SQUARE,GAIN,APPLY} phase_t;
 phase_t phase;
 reg [11:0] sent,received,written;
`ifdef R1_SCRATCH_L2
 localparam integer SCRATCH_LATENCY=2;
`else
 localparam integer SCRATCH_LATENCY=1;
`endif
 reg [SCRATCH_LATENCY:0] fetch;
 reg signed [31:0] peak,gain;
 reg [63:0] sum,cosine;
 reg [32:0] logs [0:1535];
 reg [32:0] operand;
 wire [11:0] terms=rotate ? count<<1 : count;
 wire [10:0] index=rotate ? sent[11:1] : sent[10:0];
 assign rd=sent<count ? sent[10:0] : 0;
 assign request=phase==APPLY && sent<terms && !rst && !fault;
 assign address=base+(rotate ? {24'd0,sent[0],index[6:0]} : {21'd0,index});
 wire accept=request && rom_ready;
 wire [10:0] dest=rotate ? received[11:1] : received[10:0];
 wire second=rotate && received[0];
 wire log_ready,log_fault,signbit,zero;
 wire [31:0] code;
 wire signed [31:0] value=zero ? ZERO : $signed(code);
 wire signed [31:0] square=value+value;
 wire [6:0] fraction;
 wire signed [31:0] scale=(32'(fraction)<<18)-(32'd32<<18);
 stream encode(
    .clk,.rst,.valid(fetch[SCRATCH_LATENCY] || accept || (phase==GAIN && sent==0)),.op(3'd0),
    .a(phase==SCAN ? mem : phase==GAIN ? sum : rom_data),
    .peak_a(peak),.peak_b(32'd0),.count_bits(7'd11),.fraction,
    .ready(log_ready),.fault(log_fault),.logcode(code),.signbit,.zero,
    .first(1'b0),.last(1'b0),.f(7'd32),.b(64'd0),.shift(8'd0),
    .la(32'd0),.lb(32'd0),.sa(1'b0),.sb(1'b0),.za(1'b0),.zb(1'b0),
    .result_op(),.raw(),.distance(64'd0),.argument(),.l0(32'd0),.l1(32'd0),
    .l2(32'd0),.halve(1'b0),.adjusted()
 );
 reg issue,neg,epsilon;
 reg signed [31:0] factor;
 wire signed [31:0] exponent=epsilon ? EPS :
    phase==SQUARE ? operand[31:0]+operand[31:0] : operand[31:0]+factor;
 wire exp_ready,exp_fault;
 wire [63:0] raw;
 stream decode(
    .clk,.rst,.valid(issue),.op(3'd1),
    .la(phase==SQUARE ? exponent+scale : exponent),.sa(neg^(phase==APPLY && operand[32])),
    .za(exponent<=-32'sd50000000),.ready(exp_ready),.fault(exp_fault),.raw,
    .first(1'b0),.last(1'b0),.f(7'd32),.a(64'd0),.b(64'd0),.shift(8'd0),
    .lb(32'd0),.sb(1'b0),.zb(1'b0),.result_op(),.logcode(),.signbit(),.zero(),
    .peak_a(32'd0),.peak_b(32'd0),.count_bits(7'd0),.fraction(),
    .distance(64'd0),.argument(),.l0(32'd0),.l1(32'd0),.l2(32'd0),
    .halve(1'b0),.adjusted()
 );
 wire [63:0] lhs=phase==SQUARE ? sum : cosine;
 wire [64:0] total={lhs[63],lhs}+{raw[63],raw};
 wire overflow=total[64]!=total[63] || total[63:0]==64'h8000000000000000;
 assign we=phase==APPLY && exp_ready && (!rotate || written[0]) && !fault;
 assign wr=rotate ? written[11:1] : written[10:0];
 assign wd=rotate ? total[63:0] : raw;
 // Synchronous log RAM. Read only on issue, never speculatively past count.
 wire [10:0] source=phase==SQUARE ? sent[10:0]-1'b1 : dest^(second ? 11'd64 : 0);
 always @(posedge clk) begin
    if(phase==SCAN && log_ready) logs[received[10:0]]<={signbit,value};
    if((phase==SQUARE && sent!=0 && sent<=count) || (phase==APPLY && log_ready))
       operand<=logs[source];
 end
 always @(posedge clk) begin
    done<=0;
    issue<=0;
    fetch<={fetch[SCRATCH_LATENCY-1:0],phase==SCAN && sent<count};
    if(rst) begin
       phase<=IDLE; fault<=0; issue<=0; fetch<=0;
    end else if(!fault) begin
       if((accept && rom_error) || (log_ready && log_fault) || (exp_ready && exp_fault))
          fault<=1;
       case(phase)
         IDLE: if(start) begin
            phase<=SCAN; sent<=0; received<=0; written<=0;
            gain<=0; peak<=EPS; sum<=0;
         end
         SCAN: begin
            if(sent<count) sent<=sent+1'b1;
            if(log_ready) begin
               if(square>peak) peak<=square;
               received<=received+1'b1;
               if(received+1==count) begin
                  sent<=0; received<=0;
                  if(rotate) phase<=APPLY; else phase<=SQUARE;
               end
            end
         end
         SQUARE: begin
            // Retire epsilon first, then every rounded square in original order.
            if(sent<=count) begin
               issue<=1; neg<=0; epsilon<=sent==0; sent<=sent+1'b1;
            end
            if(exp_ready) begin
               sum<=total[63:0]; received<=received+1'b1;
               if(overflow || (received==count && total==0)) fault<=1;
               if(received==count) begin phase<=GAIN; sent<=0; received<=0; end
            end
         end
         GAIN: begin
            sent<=1;
            if(log_ready) begin
               gain<=(LOG_N-(value-scale))>>>1;
               phase<=APPLY; sent<=0;
            end
         end
         APPLY: begin
            if(accept) sent<=sent+1'b1;
            if(log_ready) begin
               issue<=1; epsilon<=0; factor<=value+gain;
               neg<=signbit^(second && !dest[6]);
               received<=received+1'b1;
            end
            if(exp_ready) begin
               if(rotate && written[0] && overflow) fault<=1;
               cosine<=raw; written<=written+1'b1;
               if(written+1==terms) begin done<=1; phase<=IDLE; end
            end
         end
         default: fault<=1;
       endcase
    end
 end
endmodule
