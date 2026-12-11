// 108-atom, one-pair-per-clock experiment. Host supplies coordinates reduced
// into [0,box) and reads physical forces (negative potential gradients).
module argon_resident #(parameter bit USE_EML=1, VECTOR_IO=0, BUFFERED=0) (
    input logic clk, reset, start, coord_we,
    input logic [6:0] atom, input logic [1:0] axis,
    input logic signed [47:0] coord, box,
    output logic signed [63:0] read_force, potential,
    output logic busy, done, domain_error,
    output logic [15:0] pair_count,
    input logic [143:0] coord_xyz, output wire [191:0] force_xyz
);
    typedef logic signed [47:0] fixed_t;
    localparam fixed_t ONE=48'sd1073741824, ONSET=4*ONE, CUTOFF=25*ONE/4;
    localparam int N=108;
    function automatic fixed_t mul(input fixed_t a,b);
        logic signed [95:0] prod;
        prod=a*b;
        return fixed_t'(prod >>> 30);
    endfunction
    // For the distance, inverse-power and switch products below, both operands
    // are in [-16,16). The 0.75 lower guard bounds inv^6 and its derivative.
    function automatic fixed_t mul_small(input fixed_t a,b);
        logic signed [34:0] left,right;
        logic signed [69:0] prod;
        left=35'(a); right=35'(b);
        prod=left*right;
        return fixed_t'(prod >>> 30);
    endfunction
    function automatic fixed_t image(input fixed_t a,b,side);
        fixed_t d; d=a-b;
        if ((d<<<1)>=side) return d-side;
        if ((d<<<1)<=-side) return d+side;
        return d;
    endfunction
    // These converters are specialized to the admitted squared-distance range.
    function automatic integer exponent2(input fixed_t x);
        return x>=4*ONE ? 2 : x>=2*ONE ? 1 : x>=ONE ? 0 : -1;
    endfunction
    function automatic logic [34:0] encode(input fixed_t x);
        integer e,s; fixed_t m;
        e=exponent2(x); s=7+e;
        m=(x+(48'sd1<<<(s-1))-1+((x>>>s)&1))>>>s;
        if (m==(48'sd1<<<24)) begin m=m>>>1; e=e+1; end
        return {1'b0,11'(1023+e),m[22:0]};
    endfunction
    function automatic fixed_t decode(input logic [34:0] w);
        return fixed_t'({1'b1,w[22:0]}) <<< (int'(w[33:23])-1023+7);
    endfunction

    typedef struct packed {
        logic valid, last;
        logic [6:0] i,j;
        fixed_t dx,dy,dz;
    } tag_t;
    fixed_t displacement[3];
    wire [2:0] bad_coord;
    wire signed [63:0] axis_force[3];
    assign read_force = axis<3 ? axis_force[axis] : 0;
    enum logic [2:0] {IDLE,CLEAR,ISSUE,DRAIN,SNAPSHOT} state;
    logic [6:0] i,j,clear_idx;
    tag_t geom, squared;
    fixed_t r2, side;
    logic rebuild;
    wire [2:0] moved;
    wire [6:0] issue_i,issue_j;
    wire issue_last;
    wire empty_list;
    if (BUFFERED) begin : neighbors
        localparam int MAX_PAIRS=N*(N-1)/2;
        (* ram_style = "block" *) logic [13:0] pairs[MAX_PAIRS];
        logic [13:0] entry;
        logic [12:0] count, cursor;
        // Prefetch the first pair during CLEAR, then one pair per issue clock.
        wire [12:0] read_address=state==ISSUE && !issue_last ? cursor+13'd1 : 13'd0;
        always_ff @(posedge clk) begin
            entry<=pairs[read_address];
            if(state==CLEAR) cursor<=0;
            if(state==ISSUE && !rebuild && !issue_last) cursor<=cursor+13'd1;
            if(state==SNAPSHOT) count<=0;
            if((state==ISSUE || state==DRAIN) && rebuild && squared.valid &&
               r2<=729*ONE/100) begin
                pairs[count]<={squared.i,squared.j}; count<=count+13'd1;
            end
        end
        assign empty_list=count==0;
        assign {issue_i,issue_j}=rebuild ? {i,j} : entry;
        assign issue_last=rebuild ? i==N-2 && j==N-1 : cursor+13'd1==count;
    end else begin
        assign empty_list=0;
        assign {issue_i,issue_j}={i,j};
        assign issue_last=i==N-2 && j==N-1;
    end
    wire accept_pair=squared.valid && r2>=3*ONE/4 && r2<CUTOFF;
    wire signed [47:0] safe_x=accept_pair ? r2 : ONE;
    localparam int RECIP_LAT=USE_EML ? 60 : 8;
    fixed_t inv;

    if (USE_EML) begin : eml_reciprocal
        logic [34:0] neglog, reciprocal;
        logic [7:0] lat1,lat2;
        eml_real_lane log_gate(clk,35'h7ff800000,encode(safe_x),neglog,lat1);
        eml_real_lane exp_gate(clk,neglog,35'h1ff800000,reciprocal,lat2);
        assign inv=decode(reciprocal);
        // Catch changes to the reference lane schedule during simulation.
        `ifndef SYNTHESIS
        always @(posedge clk) if (!reset && int'(lat1)+int'(lat2)!=RECIP_LAT)
            $fatal(1,"Unexpected EML lane latency");
        `endif
    end else begin : newton_reciprocal
        // Matched control: normalize to [1,2), then three Newton refinements.
        fixed_t norm[8], y[8], residual[8];
        logic signed [3:0] expo[8];
        always_ff @(posedge clk) begin
            expo[0]<=4'(exponent2(safe_x));
            norm[0]<=exponent2(safe_x)<0 ? safe_x<<<1 : safe_x>>>exponent2(safe_x);
            for (int k=1;k<8;k++) begin norm[k]<=norm[k-1]; expo[k]<=expo[k-1]; end
            y[1]<=24*ONE/17-mul_small(8*ONE/17,norm[0]);
            for (int k=2;k<=6;k+=2) begin
                residual[k]<=2*ONE-mul_small(norm[k-1],y[k-1]);
                y[k]<=y[k-1]; y[k+1]<=mul_small(y[k],residual[k]);
            end
        end
        assign inv=expo[7]<0 ? y[7]<<<1 : y[7]>>>expo[7];
    end

    typedef struct packed {tag_t tag; fixed_t x;} input_t;
    input_t delay_data[RECIP_LAT];
    always_ff @(posedge clk) begin
        geom.valid<=state==ISSUE; geom.last<=state==ISSUE && issue_last;
        geom.i<=issue_i; geom.j<=issue_j;
        geom.dx<=displacement[0];
        geom.dy<=displacement[1];
        geom.dz<=displacement[2];
        squared<=geom;
        r2<=mul_small(geom.dx,geom.dx)+mul_small(geom.dy,geom.dy)+mul_small(geom.dz,geom.dz);
        delay_data[0].tag<=squared; delay_data[0].tag.valid<=accept_pair;
        delay_data[0].x<=safe_x;
        for(int k=1;k<RECIP_LAT;k++) delay_data[k]<=delay_data[k-1];
    end

    // Parallel Horner and inverse-power chains. All taps are registered.
    typedef struct packed {
        tag_t tag; fixed_t u,u2,u4,u5,a,b,c,s,ds,v,dv,g,gx,gy,gz;
    } stage_t;
    stage_t pipe[10];
    always_ff @(posedge clk) begin
        for (int k=1;k<10;k++) pipe[k]<=pipe[k-1];
        pipe[0].tag<=delay_data[RECIP_LAT-1].tag; pipe[0].a<=inv;
        pipe[0].u<=delay_data[RECIP_LAT-1].x>ONSET ?
            mul(delay_data[RECIP_LAT-1].x-ONSET,4*ONE/9) : 0;
        pipe[1].b<=mul_small(pipe[0].a,pipe[0].a);
        pipe[1].u2<=mul_small(pipe[0].u,pipe[0].u);
        pipe[1].s<=315*ONE-70*pipe[0].u; pipe[1].ds<=2520*ONE-630*pipe[0].u;
        pipe[2].b<=mul_small(pipe[1].b,pipe[1].a);
        pipe[2].u4<=mul_small(pipe[1].u2,pipe[1].u2);
        pipe[2].s<=-540*ONE+mul(pipe[1].u,pipe[1].s);
        pipe[2].ds<=-3780*ONE+mul(pipe[1].u,pipe[1].ds);
        pipe[3].c<=mul_small(pipe[2].b,pipe[2].b);
        pipe[3].u5<=mul_small(pipe[2].u4,pipe[2].u);
        pipe[3].s<=420*ONE+mul(pipe[2].u,pipe[2].s);
        pipe[3].ds<=2520*ONE+mul(pipe[2].u,pipe[2].ds);
        pipe[4].v<=4*(pipe[3].c-pipe[3].b);
        pipe[4].dv<=-12*mul_small(pipe[3].a,2*pipe[3].c-pipe[3].b);
        pipe[4].s<=-126*ONE+mul(pipe[3].u,pipe[3].s);
        pipe[4].ds<=-630*ONE+mul(pipe[3].u,pipe[3].ds);
        pipe[5].s<=ONE+mul(pipe[4].u5,pipe[4].s);
        pipe[5].ds<=mul(pipe[4].u4,pipe[4].ds);
        pipe[6].ds<=mul_small(pipe[5].ds,4*ONE/9);
        pipe[7].g<=-2*(mul(pipe[6].dv,pipe[6].s)+mul_small(pipe[6].v,pipe[6].ds));
        pipe[7].v<=mul_small(pipe[6].v,pipe[6].s);
        pipe[8].gx<=mul(pipe[7].g,pipe[7].tag.dx);
        pipe[8].gy<=mul(pipe[7].g,pipe[7].tag.dy);
        pipe[8].gz<=mul(pipe[7].g,pipe[7].tag.dz);
    end
    wire signed [47:0] component[3]='{pipe[9].gx,pipe[9].gy,pipe[9].gz};
    // First-atom and second-atom contributions have independent write ports.
    // Splitting the sum lets each bank infer a single-write RAM. Both terms are
    // integer Q30 sums, so combining them on read is exact within the domain.
    for(genvar d=0;d<3;d++) begin : axis_bank
        fixed_t position[N];
        logic signed [63:0] first_sum[N], second_sum[N];
        wire clearing=state==CLEAR;
        wire update=(state==ISSUE || state==DRAIN) && pipe[9].tag.valid;
        wire [6:0] first_addr=clearing ? clear_idx : pipe[9].tag.i;
        wire [6:0] second_addr=clearing ? clear_idx : pipe[9].tag.j;
        always_ff @(posedge clk) begin
            if(state==IDLE && coord_we && atom<N && (VECTOR_IO || axis==d))
                position[atom]<=VECTOR_IO ? coord_xyz[48*d+:48] : coord;
            if(clearing || update) begin
                first_sum[first_addr]<=clearing ? 0 : first_sum[first_addr]+64'($signed(component[d]));
                second_sum[second_addr]<=clearing ? 0 : second_sum[second_addr]-64'($signed(component[d]));
            end
        end
        assign force_xyz[64*d+:64]=axis_force[d];
        if (BUFFERED) begin : anchor_bank
            fixed_t anchor[N];
            wire signed [47:0] delta=image(position[clear_idx],anchor[clear_idx],side);
            // sqrt(3)*0.057 < half the 0.2 skin, with room for Q30 rounding.
            assign moved[d]=delta>57*ONE/1000 || delta<-(57*ONE/1000);
            always_ff @(posedge clk) if(state==SNAPSHOT) anchor[clear_idx]<=position[clear_idx];
        end else assign moved[d]=0;
        assign displacement[d]=image(position[issue_i],position[issue_j],side);
        assign bad_coord[d]=position[clear_idx]<0 || position[clear_idx]>side;
        assign axis_force[d]=first_sum[atom]+second_sum[atom];
    end
    assign busy=state!=IDLE;
    // Warm-up flushing also makes a reset during a frame recoverable.
    always_ff @(posedge clk) begin
        done<=0;
        if(reset) begin state<=IDLE; i<=0; j<=1; side<=0; rebuild<=1; domain_error<=0; end
        else case(state)
            IDLE: begin
                if(start) begin rebuild<=BUFFERED && (side!=box || domain_error || empty_list); side<=box; clear_idx<=0; potential<=0; pair_count<=0;
                    domain_error<=box<=0 || box>8*ONE; state<=CLEAR; end
            end
            CLEAR: begin
                if(|bad_coord) domain_error<=1;
                if(BUFFERED && ((|moved) || (|bad_coord))) rebuild<=1;
                if(clear_idx==N-1) begin
                    i<=0; j<=1; clear_idx<=0;
                    state<=BUFFERED && (rebuild || (|moved) || (|bad_coord)) ? SNAPSHOT : ISSUE;
                end
                else clear_idx<=clear_idx+1;
            end
            SNAPSHOT: begin
                if(clear_idx==N-1) state<=ISSUE;
                else clear_idx<=clear_idx+1;
            end
            ISSUE,DRAIN: begin
                if(state==ISSUE) begin
                    if(issue_last) state<=DRAIN;
                    else if(!BUFFERED || rebuild) begin
                        if(j<N-1) j<=j+1;
                        else if(i<N-2) begin i<=i+1; j<=i+2; end
                    end
                end
                if(squared.valid && r2<3*ONE/4) domain_error<=1;
                if(pipe[9].tag.valid) begin
                    pair_count<=pair_count+1;
                    potential<=potential+64'($signed(pipe[9].v));
                end
                if(pipe[9].tag.last) begin state<=IDLE; done<=1; end
            end
        endcase
    end
endmodule
