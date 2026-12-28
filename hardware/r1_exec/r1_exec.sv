module r1_exec #(parameter integer CAP=8, BANKS=1) (
    input wire clk,rst,valid,cache_valid,
    input wire [63:0] cache_data,
    input wire [4:0] op,layer,
    input wire [3:0] head,
`ifdef R1_PAGED
    input wire [17:0] step,pos,length,batch_count,
    output wire hist_request, output wire [17:0] hist_pos,
    output wire [8:0] hist_ch, input wire hist_ready,hist_fault,
    input wire [63:0] hist_value,
`ifdef R1_SHARED
`define R1_EXEC_SHARED
    input wire [255:0] hist_line,
`endif
`else
    input wire [15:0] step,pos,length,batch_count,
`endif
    input wire [17:0] word_index,token,
    output wire ready,exec_error,
    output wire [63:0] data,
    output wire emit_valid, input wire emit_ready,
    output wire [17:0] emit_token,
    output wire rom_valid, output wire [31:0] rom_addr,
    input wire rom_ready,rom_error, input wire [63:0] rom_data,
`ifdef R1_BATCH2
    // B=2: r1_dual owns the shared projection banks. This context waits in
    // START_BANK until both contexts arrive, then both consume every beat.
    input wire [31:0] prompt_base, input wire bank_go,
    output wire bank_wait,bank_wide,bank_reuse,bank_act_valid,
    output wire [31:0] bank_tag, output wire [33:0] bank_offset,
    output wire [4:0] bank_groups, output wire [33:0] bank_act,
    input wire bank_act_ready,bank_busy,bank_finished,bank_error,bank_out_valid,
    input wire [63:0] bank_out_data, input wire [8:0] bank_out_row
`else
    output wire [33:0] araddr [0:2*BANKS-1], output wire [7:0] arlen [0:2*BANKS-1],
    output wire [2:0] arid [0:2*BANKS-1], output wire [2:0] arsize [0:2*BANKS-1],
    output wire [1:0] arburst [0:2*BANKS-1],
    output wire [2*BANKS-1:0] arvalid, input wire [2*BANKS-1:0] arready,
    input wire [255:0] rdata [0:2*BANKS-1], input wire [2:0] rid [0:2*BANKS-1],
    input wire [1:0] rresp [0:2*BANKS-1], input wire [2*BANKS-1:0] rlast,rvalid,
    output wire [2*BANKS-1:0] rready
`endif
);
    // Command fields are held by r1_control until completion. All row
    // numbers in the working set are batch-relative except cache and RoPE.
    localparam [4:0] EMBED=1, NORM=2, Q=3, K=4, V=5, ROTQ=6, ROTK=7,
        STORE=8, FETCH=9, ATTN=10, O=11, ADD=12, POST=13, GATE=14,
        UP=15, SWIGLU=16, DOWN=17, RESID=18, FINAL_NORM=19, VOCAB=20,
        MAXIMUM=21, EMIT=22;

    // Word offsets. Gate is overwritten by SwiGLU, O by down.
    localparam integer X=0, H=1536, QQ=3072, KK=4608, VV=4864,
        RQ=5120, RK=6656, CTX=6912, OUT=8448, G=9984, U=18944,
`ifdef R1_PAGED
        CACHE=32768, SCORE=CACHE+512, LOGITS=SCORE+CAP,
`else
        CACHE=CAP<<15, SCORE=CACHE+(CAP<<9), LOGITS=SCORE+CAP,
`endif
        SIZE=LOGITS+151936, AW=$clog2(SIZE);
`ifdef R1_SCRATCH_L2
    localparam integer SCRATCH_LATENCY=2;
`else
    localparam integer SCRATCH_LATENCY=1;
`endif
    reg [63:0] ram [0:SIZE-1];
    reg [AW-1:0] rd,wr;
    reg [63:0] mem,wd;
    reg we;
    always @(posedge clk) begin
        mem <= ram[rd];
        if (we && !rst) ram[wr] <= wd;
    end

    typedef enum logic [7:0] {
        IDLE, ACK, ERROR, READ_WAIT, ROM_WAIT, ISSUE, RESPONSE, FETCH_WAIT,
        ROW_BEGIN, PROMPT_ID, EMB_READ, EMB_SAVE, NEXT_ROW,
        MATRIX, PRELOAD, ENCODE, ACT, ACT_SEND, START_BANK, RUN_BANK, BIAS, BIAS_ROM, BIAS_ADD,
        RES_READ, RES_B, RES_ADD, SAVE_ELEMENT,
        RMS_READ, RMS_LOG, RMS_PEAK, RMS_EPS, RMS_SUM, RMS_GAIN, RMS_WEIGHT, RMS_WLOG,
        ROT_READ, ROT_COS, ROT_SIN, ROT_PAIR, ROT_ADD, GU_READ, GU_B,
        PRODUCT, PROD_B, PROD_EXP, GU_DEN, GU_LOG, GU_EXP,
        DOT_BEGIN, DOT_READ, DOT_A, DOT_B, DOT_LOG_B, DOT_TERM, DOT_RESULT,
        SCORE_SAVE, SOFT_READ, SOFT_DIFF, SOFT_EXP, SOFT_SUM, SOFT_NORM,
        PROB_READ, PROB_LOG, PROB_SAVE, ROT_SECOND, ROT_FINISH, GU_START, PROB_BEGIN, PROB_EXP
`ifdef R1_EXEC_SHARED
        , GROUP_START, GROUP_RUN
`endif
`ifdef R1_SHORT
        , PAIR_SECOND, PAIR_FIRST_WAIT, PAIR_LAST_WAIT
`endif
`ifdef R1_VECTOR
        , GU_VECTOR_START, GU_VECTOR_RUN
`endif
`ifdef R1_LOG8_V2
        , VECTOR_START, VECTOR_RUN
`endif
    } state_t;
    state_t state, resume, product_return;
    reg [31:0] row, col, tile, idx, term;
    wire [31:0] first_pos = 32'(length)-32'(batch_count);
    wire [31:0] rbase = row<<15;
    wire [31:0] absolute_row = first_pos+row;
    wire [31:0] layer_rom = 32'h30000000+(32'(layer)<<13);
    wire [31:0] rope_rom = 32'h20000000+(absolute_row<<8)+{25'd0,col[6:0]};
    wire [31:0] head_off = 32'(head)<<7;
    wire [31:0] kv_off = head>=6 ? 128 : 0;
    wire [31:0] proj_src = op==O ? CTX : op==DOWN ? G : H;
    wire [31:0] proj_dst = op==VOCAB ? LOGITS : rbase+
        (op==Q ? QQ : op==K ? KK : op==V ? VV : op==GATE ? G : op==UP ? U : OUT);
    wire [31:0] rows = op==VOCAB ? 151936 : op==K || op==V ? 256 :
                           op==GATE || op==UP ? 8960 : 1536;
    wire [31:0] bias_off = op==Q ? 3072 : op==K ? 4608 : 4864;
    wire [31:0] element_dst = rbase+(op==ROTQ ? RQ : op==ROTK ? RK :
        op==SWIGLU ? G : op==NORM || op==POST || op==FINAL_NORM ? H :
        op==Q || op==K || op==V ? proj_dst-rbase : X);
    wire [31:0] elements = op==ROTK || op==K || op==V ? 256 : op==SWIGLU ? 8960 : 1536;
    wire [31:0] rot_src = rbase+(op==ROTQ ? QQ : KK);
    reg [17:0] id;
    reg [31:0] rom_index;
    reg [63:0] rom_word;
`ifdef R1_LOG8_V2
    wire rotate=op==ROTQ || op==ROTK;
    wire vec_request,vec_done,vec_fault,vec_we;
    wire [31:0] vec_addr;
    wire [10:0] vec_rd,vec_wr;
    wire [63:0] vec_data;
    wire [31:0] vec_base=rotate ? 32'h20000000+(absolute_row<<8) :
        (op==FINAL_NORM ? 32'h30038000 : layer_rom)+(op==POST ? 1536 : 0);
    r1_log8_vector transform(.clk,.rst,.start(state==VECTOR_START),.rotate,
        .count(elements[11:0]),.base(vec_base),.mem,.rom_data,.rom_ready,.rom_error,
        .request(vec_request),.address(vec_addr),.rd(vec_rd),.wr(vec_wr),
        .we(vec_we),.wd(vec_data),.done(vec_done),.fault(vec_fault));
    assign rom_addr=state==VECTOR_RUN ? vec_addr : rom_index;
    assign rom_valid=(state==VECTOR_RUN ? vec_request : state==ROM_WAIT) && !rst;
`else
    assign rom_addr=rom_index;
    assign rom_valid=state==ROM_WAIT && !rst;
`endif
    wire geometry_ok=length!=0 && 32'(length)<=CAP && batch_count!=0 &&
                     batch_count<=length && layer<28;
    assign emit_valid=valid && state==IDLE && op==EMIT && geometry_ok && !rst;
    assign emit_token=token;
    assign exec_error=state==ERROR;
    assign ready=!rst && (state==ACK || exec_error || (emit_valid && emit_ready) ||
        (valid && state==IDLE && op==FETCH && pos<length && geometry_ok && word_index<512));
    assign data=(op==STORE || op==MAXIMUM) ? mem : 64'd0;

    // One outstanding stream result. Non-final DOT terms do not respond.
    localparam [2:0] LOG=0, EXP=1, DOT=2, PLUS=3;
    localparam signed [31:0] ZERO=-100000000, LOG_EPS=-2450157, LOG_N=2774784;
    reg [2:0] cmd;
    reg [63:0] a,b,result,x,y,tmp,sum,maximum;
    reg signed [31:0] la,lb,lx,ly,gain,peak_a,peak_b,exponent;
    reg sa,sb,za,zb,first,last;
    reg [6:0] frac;
    wire [6:0] fraction;
    wire [2:0] result_op;
    wire [63:0] raw;
    wire [31:0] logcode;
    wire signed [31:0] argument;
    wire s_ready,s_fault,zero;
    reg signed [31:0] logval;
    reg pv,scan;
    reg [1:0] pass;
    function automatic [6:0] bits(input [$bits(pos)-1:0] n_minus_one);
        integer i;
        begin
            bits=0;
            for(i=0;i<$bits(pos);i=i+1) if(n_minus_one[i]) bits=7'(i+1);
        end
    endfunction
    wire [6:0] count_bits = op!=ATTN ? 11 : pv ? bits(pos) : 7;
    wire [6:0] soft_f = bits(pos)>12 ? 7'd60-bits(pos) : 7'd48;
    wire signed [31:0] scale = (32'(frac)<<18)-(32'd32<<18);
    wire [63:0] distance = op==SWIGLU ? (x[63] ? -x : x) : result;
`ifdef R1_SHORT
    // Issue independent operand logs on adjacent cycles. Keep DOT's
    // existing reduction protocol and drain both logs before any new issue.
    wire pair_log = state==PRODUCT || state==PAIR_SECOND;
    wire send_stream = pair_log || (state==ISSUE && cmd!=PLUS);
    wire [2:0] stream_op = pair_log ? LOG : cmd;
    wire [63:0] stream_a = !pair_log ? a : state==PRODUCT ? x : y;
    // Same symmetric range as qf_pe. An overflow faults before writeback.
    wire signed [64:0] short_sum = {a[63],a}+{b[63],b};
    wire sum_fault = short_sum[64]!=short_sum[63] ||
                     short_sum[63:0]==64'h8000000000000000;
`else
    wire send_stream = state==ISSUE;
    wire [2:0] stream_op = cmd;
    wire [63:0] stream_a = a;
`endif
    // The scratch RAM has a registered address followed by SCRATCH_LATENCY stages.
    // Fill the existing log pipeline at one activation per cycle, then drain
    // in issue order. During preload the banks have room for the whole vector.
`ifdef R1_VECTOR
    wire [14:0] gu_rd;
    wire [13:0] gu_wr;
    wire [63:0] gu_wd;
    wire gu_we,gu_done,gu_fault;
    r1_swiglu vector_product(.clk,.rst,.start(state==GU_VECTOR_START),.mem,
        .rd(gu_rd),.we(gu_we),.wr(gu_wr),.wd(gu_wd),.done(gu_done),.fault(gu_fault));
    wire [31:0] depth_words=op==DOWN ? 8960 : 1536;
    // Local operand stage for the preload LOG path. Capture only a real
    // response so this register stays separate from the SwiGLU read stage.
    reg [63:0] preload_word;
    reg [SCRATCH_LATENCY+1:0] log_request;
    reg [13:0] encoded;
    wire fetch_act=state==PRELOAD && col<depth_words;
    always @(posedge clk) begin
        if(rst || state!=PRELOAD) log_request<=0;
        else begin
            log_request<={log_request[SCRATCH_LATENCY:0],fetch_act};
            if(log_request[SCRATCH_LATENCY]) preload_word<=mem;
        end
    end
    wire encode_word=state==PRELOAD && log_request[SCRATCH_LATENCY+1];
`else
    wire encode_word=0;
    wire [63:0] preload_word=mem;
`endif
`ifdef R1_LOG8_V2
    // During single-row decode the next command is DOWN. Feed rounded
    // SwiGLU outputs to LOG while the next batch is still computing.
    wire fuse=state==GU_VECTOR_RUN && batch_count==1;
    reg down_loaded;
    wire gu_encode=fuse && gu_we;
    wire [63:0] log_operand=gu_encode ? gu_wd : preload_word;
`else
    wire fuse=0;
    wire gu_encode=0;
    wire [63:0] log_operand=preload_word;
`endif
    wire log_sign;
    wire encode_valid=encode_word || gu_encode;
    stream arithmetic(
        .clk,.rst,.valid(send_stream || encode_valid),.op(encode_valid ? LOG : stream_op),.first,.last,.f(frac),
        .a(encode_valid ? log_operand : stream_a),.b,.shift(8'd0),.la(la),.lb(lb),.sa,.sb,.za,.zb,
        .ready(s_ready),.result_op,.raw,.fault(s_fault),.logcode,.signbit(log_sign),.zero,
        .peak_a,.peak_b,.count_bits,.fraction,.distance,.argument,
        .l0(32'd0),.l1(32'd0),.l2(32'd0),.halve(1'b0),.adjusted()
    );

    reg [33:0] offset,activation;
    localparam integer WAVE=BANKS==16 ? 512 : 128;
    localparam integer ROW_W=$clog2(WAVE);
    wire [31:0] wave_rows=rows-tile<WAVE ? rows-tile : WAVE;
    wire [34:0] next_offset={1'b0,offset}+((op==DOWN ? 35'd1003776 : 35'd172288) << (ROW_W-7));
    wire [33:0] base [0:1];
    assign base[0]=offset;
    assign base[1]=offset;
    wire act_ready,busy,bank_done,bank_fault,out_valid;
    wire invalid_matrix=|rom_word[63:34] || |rom_word[4:0];
    wire [63:0] out_data;
    wire [ROW_W-1:0] out_row;
    reg [ROW_W:0] received;
`ifdef R1_BATCH2
    if (BANKS!=16) initial $fatal(1,"B=2 requires 16 Direct32 banks");
    assign bank_wait=state==START_BANK;
    assign bank_wide=op==DOWN || fuse;
    assign bank_reuse=tile!=0;
    assign bank_tag=row;
    assign bank_offset=offset;
    assign bank_groups=wave_rows[9:5];
    assign bank_act_valid=(state==PRELOAD || fuse) && s_ready && !s_fault && result_op==LOG;
    assign bank_act={zero,log_sign,zero ? ZERO : logcode};
    assign act_ready=bank_act_ready;
    assign busy=bank_busy;
    assign bank_done=bank_finished;
    assign bank_fault=bank_error;
    assign out_valid=bank_out_valid;
    assign out_data=bank_out_data;
    assign out_row=bank_out_row;
`else
`ifdef R1_PARALLEL
    r1_parallel #(.BANKS(BANKS)) projections(
`ifdef R1_DIRECT32
        .groups(wave_rows[9:5]),
`endif
`else
    hbm_bank projections(
        .quad(1'b0),.out_pos(),.issue(),.starved(),.blocked(),
`endif
        .clk,.rst,.start(state==START_BANK),.wide(op==DOWN || fuse),.reuse(tile!=0),
        .act_tag(row),.base,
`ifdef R1_VECTOR
        .act_valid((state==PRELOAD || fuse) && s_ready && !s_fault && result_op==LOG),
        .act({zero,log_sign,zero ? ZERO : logcode}),
`else
        .act_valid(state==ACT_SEND),.act(activation),
`endif
        .act_ready,.busy,
        .done(bank_done),.fault(bank_fault),.araddr,.arlen,.arid,.arsize,
        .arburst,.arvalid,.arready,.rdata,.rid,.rresp,.rlast,.rvalid,.rready,
        .out_valid,.out_ready(1'b1),.out_data,.out_row
    );
`endif

    reg extra_wait;
    task automatic read_word(input [31:0] addr,input state_t dest);
        begin
            rd<=addr[AW-1:0]; state<=READ_WAIT; resume<=dest;
            // BIAS_ROM and ROM_WAIT already cover the registered output.
            extra_wait<=SCRATCH_LATENCY==2 && dest!=BIAS_ROM;
        end
    endtask
    task automatic write_word(input [31:0] addr,input [63:0] value);
        begin we<=1; wr<=addr[AW-1:0]; wd<=value; end
    endtask
    task automatic lookup(input [31:0] addr,input state_t dest);
        begin rom_index<=addr; state<=ROM_WAIT; resume<=dest; end
    endtask
    task automatic issue(input [2:0] code,input state_t dest);
        begin cmd<=code; state<=ISSUE; resume<=dest; end
    endtask
    task automatic logarithm(input [63:0] value,input state_t dest);
        begin a<=value; issue(LOG,dest); end
    endtask
    task automatic add(input [63:0] lhs,rhs,input state_t dest);
        begin a<=lhs; b<=rhs; issue(PLUS,dest); end
    endtask
    task automatic exponential(input signed [31:0] value,input neg,
                               input [6:0] precision_bits,input state_t dest);
        begin
            la<=value+(32'(precision_bits)<<18)-(32'd32<<18);
            sa<=neg; za<=(value<=-32'sd50000000);
            issue(EXP,dest);
        end
    endtask
    task automatic product(input [63:0] lhs,rhs,input state_t dest);
        begin x<=lhs; y<=rhs; product_return<=dest; state<=PRODUCT; end
    endtask

    wire [31:0] dot_n = pv ? 32'(pos)+1 : 128;
    wire [31:0] dot_left = pv ? SCORE+term : rbase+RQ+head_off+term;
`ifdef R1_PAGED
`ifdef R1_EXEC_SHARED
    localparam integer GROUP_DEPTH=CAP<4096 ? CAP : 4096;
    wire group_active=state==GROUP_RUN;
    wire group_done,group_error,group_request,group_write;
    wire [17:0] group_pos;
    wire [8:0] group_ch;
    wire [31:0] group_rd,group_wr;
    wire [63:0] group_data;
    // Only successive commands for this exact query can consume the ACKs.
    reg [3:0] next_head;
    reg [4:0] saved_layer;
    reg [17:0] saved_pos;
    r1_shared_attention #(.DEPTH(GROUP_DEPTH)) attention(
        .clk,.rst,.start(state==GROUP_START),.upper(head>=6),.pos,
        .query_base(rbase+RQ),.context_base(rbase+CTX),.cache_base(CACHE),
        .rd(group_rd),.mem,.we(group_write),.wr(group_wr),.wd(group_data),
        .request(group_request),.position(group_pos),.channel(group_ch),
        .hist_ready,.hist_fault,.hist_line,.done(group_done),.fault(group_error)
    );
    assign hist_pos=group_active ? group_pos : pv ? term[17:0] : idx[17:0];
    assign hist_ch=group_active ? group_ch : {pv,head>=6,pv ? idx[6:0] : term[6:0]};
    assign hist_request=group_active ? group_request : state==DOT_B && hist_pos!=pos;
`else
    assign hist_pos=pv ? term[17:0] : idx[17:0];
    assign hist_ch={pv,head>=6,pv ? idx[6:0] : term[6:0]};
    assign hist_request=state==DOT_B && hist_pos!=pos;
`endif
    wire [31:0] dot_right=CACHE+32'(hist_ch);
    wire [31:0] cache_address=CACHE+32'(word_index);
`else
    wire [31:0] dot_right = CACHE+kv_off+(pv ? (term<<9)+256+idx : (idx<<9)+term);

    wire [31:0] cache_address=CACHE+(32'(pos)<<9)+32'(word_index);
`endif
    wire signed [31:0] square_log=logval+logval;
    reg [31:0] fetch_address;
    always @(posedge clk) begin
        we<=0;
        if(rst) begin
            state<=IDLE; extra_wait<=0;
`ifdef R1_LOG8_V2
            down_loaded<=0;
`endif
            row<=0; col<=0; tile<=0; idx<=0; term<=0;
`ifdef R1_EXEC_SHARED
            next_head<=15;
`endif
            frac<=0; pv<=0; first<=0; last<=0;
        end else if(bank_fault) begin
            // Continue accepting the provisional output while AXI drains.
            if(!busy) state<=ERROR;
        end else case(state)
            IDLE: if(valid) begin
                row<=0; col<=0;
`ifdef R1_EXEC_SHARED
                next_head<=15;
`endif
                if(!geometry_ok) state<=ERROR;
                else case(op)
                    STORE: if(pos>=length || 32'(pos)<first_pos || word_index>=512) state<=ERROR;
                           else read_word(((32'(pos)-first_pos)<<15)+
                               (word_index[8] ? VV : RK)+32'(word_index[7:0]),ACK);
                    FETCH: if(!ready) state<=ERROR;
                           else begin fetch_address<=cache_address; state<=FETCH_WAIT; end
                    MAXIMUM: if(word_index>=151936) state<=ERROR;
                             else read_word(LOGITS+32'(word_index),ACK);
                    EMIT: state<=IDLE;
                    ATTN: if(head>=12 || pos>=length || 32'(pos)<first_pos) state<=ERROR;
`ifdef R1_EXEC_SHARED
                          else if(32'(pos)<GROUP_DEPTH) begin
                              row<=32'(pos)-first_pos;
                              if(head==next_head && saved_layer==layer && saved_pos==pos) begin
                                  if(head!=5 && head!=11) next_head<=head+1'b1;
                                  state<=ACK;
                              end else state<=GROUP_START;
                          end
`endif
                          else begin
                              row<=32'(pos)-first_pos; pv<=0; idx<=0;
                              maximum<=64'h8000000000000000; state<=DOT_BEGIN;
                          end
                    FINAL_NORM,VOCAB: begin row<=32'(batch_count)-1; state<=ROW_BEGIN; end
                    default: state<=ROW_BEGIN;
                endcase
            end
            ACK: if(valid) state<=IDLE;
            ERROR: state<=ERROR;
            FETCH_WAIT: if(cache_valid) begin
                write_word(fetch_address,cache_data); state<=IDLE;
            end
            READ_WAIT: begin
                extra_wait<=0;
                if(!extra_wait) state<=resume;
            end
            ROM_WAIT: if(rom_ready) begin
                rom_word<=rom_data;
                state<=rom_error ? ERROR : resume;
            end
            ISSUE:
`ifdef R1_SHORT
                if(cmd==PLUS) begin
                    result<=short_sum[63:0];
                    state<=sum_fault ? ERROR : resume;
                end else
`endif
                state<=cmd==DOT && !last ? resume : RESPONSE;
            RESPONSE: if(s_ready) begin
                result<=raw; logval<=zero ? ZERO : $signed(logcode);
                state<=s_fault || result_op!=cmd ? ERROR : resume;
            end
            ROW_BEGIN: begin
                col<=0;
                case(op)
`ifdef R1_BATCH2
                    EMBED: if(step==0) lookup(prompt_base+absolute_row,PROMPT_ID);
`else
                    EMBED: if(step==0) lookup(absolute_row,PROMPT_ID);
`endif
                           else begin id<=token; state<=EMB_READ; end
                    Q,K,V,O,GATE,UP,DOWN,VOCAB:
                        lookup(32'h40000000+(32'(layer)<<5)+32'(op),MATRIX);
`ifdef R1_LOG8_V2
                    NORM,POST,FINAL_NORM,ROTQ,ROTK: state<=VECTOR_START;
`else
                    NORM,POST,FINAL_NORM: begin
                        pass<=0; peak_a<=LOG_EPS; peak_b<=0; state<=RMS_READ;
                    end
                    ROTQ,ROTK: state<=ROT_READ;
`endif
                    ADD,RESID: state<=RES_READ;
`ifdef R1_VECTOR
                    SWIGLU: state<=GU_VECTOR_START;
`else
                    SWIGLU: state<=GU_READ;
`endif
                    default: state<=ERROR;
                endcase
            end
            NEXT_ROW: if(row+1==32'(batch_count)) state<=ACK;
                      else begin row<=row+1; state<=ROW_BEGIN; end
            PROMPT_ID: begin id<=rom_word[17:0]; state<=rom_word>=151936 ? ERROR : EMB_READ; end
            EMB_READ: if(id>=151936) state<=ERROR;
                      else lookup(32'h10000000+(32'(id)<<10)+(32'(id)<<9)+col,EMB_SAVE);
            EMB_SAVE: begin
                write_word(rbase+X+col,rom_word); col<=col+1;
                state<=col==1535 ? NEXT_ROW : EMB_READ;
            end
`ifdef R1_LOG8_V2
            VECTOR_START: state<=VECTOR_RUN;
            VECTOR_RUN: begin
                rd<=AW'((rotate ? rot_src : rbase+X)+32'(vec_rd));
                if(vec_we) write_word(element_dst+32'(vec_wr),vec_data);
                if(vec_fault) state<=ERROR;
                else if(vec_done) state<=NEXT_ROW;
            end
`endif
            MATRIX: begin
                offset<=rom_word[33:0]; tile<=0;
`ifdef R1_VECTOR
                encoded<=0;
`endif
`ifdef R1_LOG8_V2
                down_loaded<=0;
                if(down_loaded)
                    state<=op!=DOWN || invalid_matrix ? ERROR : START_BANK;
                else
`endif
                state<=invalid_matrix ? ERROR : PRELOAD;
            end
`ifdef R1_VECTOR
            PRELOAD: begin
                if(fetch_act) begin
                    rd<=AW'(rbase+proj_src+col);
                    col<=col+1;
                end
                if(s_ready) begin
                    if(s_fault || result_op!=LOG || !act_ready) state<=ERROR;
                    else if(32'(encoded)+1==depth_words) state<=START_BANK;
                    else encoded<=encoded+1'b1;
                end
            end
            GU_VECTOR_START: begin encoded<=0; state<=GU_VECTOR_RUN; end
            GU_VECTOR_RUN: begin
                rd<=AW'(rbase+G+32'(gu_rd));
                if(gu_fault) state<=ERROR;
                else begin
                    if(gu_we) write_word(rbase+G+32'(gu_wr),gu_wd);
`ifdef R1_LOG8_V2
                    if(fuse) begin
                        if(s_ready) begin
                            if(s_fault || result_op!=LOG || !act_ready) state<=ERROR;
                            else if(encoded==8959) begin down_loaded<=1; state<=NEXT_ROW; end
                            else encoded<=encoded+1'b1;
                        end
                    end else
`endif
                    if(gu_done) state<=NEXT_ROW;
                end
            end
`else
            PRELOAD: read_word(rbase+proj_src+col,ENCODE);
            ENCODE: logarithm(mem,ACT);
            ACT: begin
                activation<={a==0,a[63],logval};
                state<=ACT_SEND;
            end
            ACT_SEND: if(act_ready) begin
                col<=col+1;
                state<=col==(op==DOWN ? 8959 : 1535) ? START_BANK : PRELOAD;
            end
`endif
`ifdef R1_BATCH2
            START_BANK: if(bank_go) begin received<=0; state<=RUN_BANK; end
`else
            START_BANK: begin received<=0; state<=RUN_BANK; end
`endif
            RUN_BANK: begin
                if(out_valid) begin
                    write_word(proj_dst+tile+32'(out_row),out_data);
                    received<=received+1'b1;
                    if(received!={1'b0,out_row}) state<=ERROR;
                end
                if(bank_done) begin
                    if(32'(received)!=wave_rows) state<=ERROR;
                    else if(tile+wave_rows==rows) begin
                        col<=0; state<=op==Q || op==K || op==V ? BIAS : NEXT_ROW;
                    end else begin
                        tile<=tile+WAVE;
                        offset<=next_offset[33:0];
                        state<=next_offset[34] ? ERROR : START_BANK;
                    end
                end
            end
            BIAS: read_word(proj_dst+col,BIAS_ROM);
            BIAS_ROM: lookup(layer_rom+bias_off+col,BIAS_ADD);
            BIAS_ADD: add(mem,rom_word,SAVE_ELEMENT);
            RES_READ: read_word(rbase+X+col,RES_B);
            RES_B: begin x<=mem; read_word(rbase+OUT+col,RES_ADD); end
            RES_ADD: add(x,mem,SAVE_ELEMENT);
            SAVE_ELEMENT: begin
                write_word(element_dst+col,result);
                col<=col+1;
                if(col+1==elements) state<=NEXT_ROW;
                else case(op)
                    Q,K,V: state<=BIAS;
                    NORM,POST,FINAL_NORM: state<=RMS_READ;
                    ROTQ,ROTK: state<=ROT_READ;
`ifdef R1_VECTOR
                    SWIGLU: state<=GU_VECTOR_START;
`else
                    SWIGLU: state<=GU_READ;
`endif
                    default: state<=RES_READ;
                endcase
            end

            // RMS: bound the sum, accumulate at dynamic precision, then
            // apply gain and weight. Re-encode to avoid a second vector RAM.
            RMS_READ: read_word(rbase+X+col,RMS_LOG);
            RMS_LOG: begin x<=mem; logarithm(mem,RMS_PEAK); end
            RMS_PEAK: case(pass)
                0: begin
                    if(square_log>peak_a) peak_a<=square_log;
                    col<=col+1; state<=col==1535 ? RMS_EPS : RMS_READ;
                end
                1: exponential(square_log,0,frac,RMS_SUM);
                default: begin
                    lx<=logval;
                    lookup((op==FINAL_NORM ? 32'h30038000 : layer_rom)+
                           (op==POST ? 1536 : 0)+col,RMS_WEIGHT);
                end
            endcase
            RMS_EPS: begin
                col<=0; frac<=fraction; pass<=1;
                exponential(LOG_EPS,0,fraction,RMS_GAIN);
            end
            RMS_SUM: add(sum,result,RMS_GAIN);
            RMS_GAIN: begin
                sum<=result;
                if(cmd==EXP) state<=RMS_READ;
                else if(col==1535) begin
                    if(result==0) state<=ERROR;
                    else logarithm(result,RMS_WLOG);
                end else begin col<=col+1; state<=RMS_READ; end
            end
            RMS_WLOG: begin
                gain<=(LOG_N-(logval-scale))>>>1;
                col<=0; pass<=2; state<=RMS_READ;
            end
            RMS_WEIGHT: begin
                y<=rom_word;
                logarithm(rom_word,PROD_EXP);
            end

            // Rotate into a disjoint destination so both halves are intact.
            ROT_READ: read_word(rot_src+col,ROT_COS);
            ROT_COS: lookup(rope_rom,ROT_SIN);
            ROT_SIN: product(mem,rom_word,ROT_PAIR);
            ROT_PAIR: begin
                tmp<=result; read_word(rot_src+(col^64),ROT_ADD);
            end
            ROT_ADD: lookup(rope_rom+128,ROT_SECOND);
            ROT_SECOND: product(col[6] ? mem : -mem,rom_word,ROT_FINISH);
            ROT_FINISH: add(tmp,result,SAVE_ELEMENT);
            GU_READ: read_word(rbase+G+col,GU_B);
            GU_B: begin x<=mem; read_word(rbase+U+col,GU_START); end
            GU_START: product(x,mem,SAVE_ELEMENT);
`ifdef R1_SHORT
            PRODUCT: state<=PAIR_SECOND;
            PAIR_SECOND: state<=PAIR_FIRST_WAIT;
            PAIR_FIRST_WAIT: if(s_ready) begin
                lx<=zero ? ZERO : $signed(logcode);
                state<=s_fault || result_op!=LOG ? ERROR : PAIR_LAST_WAIT;
            end
            PAIR_LAST_WAIT: if(s_ready) begin
                logval<=zero ? ZERO : $signed(logcode);
                state<=s_fault || result_op!=LOG ? ERROR : PROD_EXP;
            end
`else
            PRODUCT: logarithm(x,PROD_B);
            PROD_B: begin lx<=logval; logarithm(y,PROD_EXP); end
`endif
            PROD_EXP: if(op==SWIGLU) begin
                ly<=lx+logval; exponent<=argument;
                exponential(argument,0,48,GU_DEN);
            end else if(op==NORM || op==POST || op==FINAL_NORM)
                exponential(lx+logval+gain,x[63]^y[63],32,SAVE_ELEMENT);
            else exponential(lx+logval,x[63]^y[63],32,product_return);
            GU_DEN: add(64'd1<<48,result,GU_LOG);
            GU_LOG: logarithm(result,GU_EXP);
            GU_EXP: exponential(ly+(x[63] ? exponent : 0)-logval+32'sd4194304,
                                x[63]^y[63],32,SAVE_ELEMENT);

`ifdef R1_EXEC_SHARED
            GROUP_START: state<=GROUP_RUN;
            GROUP_RUN: begin
                rd<=group_rd[AW-1:0];
                if(group_write) write_word(group_wr,group_data);
                if(group_error) state<=ERROR;
                else if(group_done) begin
                    saved_layer<=layer; saved_pos<=pos;
                    if(head!=5 && head!=11) next_head<=head+1'b1;
                    state<=ACK;
                end
            end
`endif
            // One causal attention query. Scan each dot for operand peaks,
            // then replay its terms with a single common fraction.
            DOT_BEGIN: begin
                term<=0; scan<=1; peak_a<=ZERO; peak_b<=ZERO; state<=DOT_READ;
            end
            DOT_READ: read_word(dot_left,DOT_A);
            DOT_A: begin x<=mem; logarithm(mem,DOT_B); end
            DOT_B: begin
                lx<=logval;
`ifdef R1_PAGED
                if(hist_request) begin
                    if(hist_fault) state<=ERROR;
                    else if(hist_ready) begin y<=hist_value; logarithm(hist_value,DOT_TERM); end
                end else
`endif
                read_word(dot_right,DOT_LOG_B);
            end
            DOT_LOG_B: begin y<=mem; logarithm(mem,DOT_TERM); end
            DOT_TERM: if(scan) begin
                if(lx>peak_a) peak_a<=lx;
                if(logval>peak_b) peak_b<=logval;
                if(term+1==dot_n) begin term<=0; scan<=0; end
                else term<=term+1;
                state<=DOT_READ;
            end else begin
                frac<=fraction; first<=term==0; last<=term+1==dot_n;
                la<=lx; lb<=logval; sa<=x[63]; sb<=y[63]; za<=x==0; zb<=y==0;
                term<=term+1;
                issue(DOT,term+1==dot_n ? DOT_RESULT : DOT_READ);
            end
            DOT_RESULT: if(!pv) product(result,64'd379625062,SCORE_SAVE);
                        else begin
                            write_word(rbase+CTX+head_off+idx,result);
                            idx<=idx+1; state<=idx==127 ? ACK : DOT_BEGIN;
                        end
            SCORE_SAVE: begin
                write_word(SCORE+idx,result);
                if($signed(result)>$signed(maximum)) maximum<=result;
                if(idx==32'(pos)) begin
                    frac<=soft_f; sum<=0; idx<=0; state<=SOFT_READ;
                end else begin idx<=idx+1; state<=DOT_BEGIN; end
            end
            SOFT_READ: read_word(SCORE+idx,SOFT_DIFF);
            SOFT_DIFF: add(maximum,-mem,SOFT_EXP);
            SOFT_EXP: exponential(argument,0,frac,SOFT_SUM);
            SOFT_SUM: begin
                write_word(SCORE+idx,result); add(sum,result,SOFT_NORM);
            end
            SOFT_NORM: begin
                sum<=result;
                if(idx!=32'(pos)) begin idx<=idx+1; state<=SOFT_READ; end
                else if(result==0) state<=ERROR;
                else begin idx<=0; logarithm(result,PROB_BEGIN); end
            end
            PROB_BEGIN: begin gain<=logval-scale; state<=PROB_READ; end
            PROB_READ: read_word(SCORE+idx,PROB_LOG);
            PROB_LOG: logarithm(mem,PROB_EXP);
            PROB_EXP: exponential(logval-scale-gain,0,32,PROB_SAVE);
            PROB_SAVE: begin
                write_word(SCORE+idx,result);
                if(idx==32'(pos)) begin idx<=0; pv<=1; state<=DOT_BEGIN; end
                else begin idx<=idx+1; state<=PROB_READ; end
            end
            default: state<=ERROR;
        endcase
    end
endmodule
`ifdef R1_EXEC_SHARED
`undef R1_EXEC_SHARED
`endif
