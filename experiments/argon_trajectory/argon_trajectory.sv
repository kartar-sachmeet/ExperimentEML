// Autonomous PEFRL integration at dt=1/70. The host loads 108 particles and
// supplies box and inverse box in Q30. Pulsed samples are ordered x,y,z for
// harmonic 1, then x,y,z for harmonic 6. Sums have scale 32767.
module argon_trajectory #(parameter bit BUFFERED=0) (
    input logic clk, reset, start, write_en, velocity,
    input logic [6:0] atom, input logic [1:0] axis,
    input logic signed [47:0] data_in, box, input logic [30:0] inverse_box,
    input logic [15:0] steps, input logic [2:0] mode_sel,
    output logic signed [47:0] data_out,
    output logic signed [31:0] rho_re, rho_im,
    output logic sample_valid, done, domain_error,
    output logic [15:0] steps_done
);
    typedef logic signed [47:0] fixed_t;
    typedef logic signed [34:0] coeff_t;
    enum logic [2:0] {IDLE, DRIFT, START_FORCE, WAIT_FORCE, KICK, SAMPLE} state;
    fixed_t side;
    logic [30:0] inv_side;
    logic [15:0] target;
    logic [2:0] stage, sample_count;
    logic [6:0] idx;
    wire signed [47:0] host_component[3];
    logic [191:0] forces;
    logic [143:0] positions;
    logic core_done, core_error;
    logic [2:0] overflow;
    coeff_t coeff;
    // round(2^40 * splitting coefficient / 70)
    always_comb begin
        if (state==KICK) coeff=(stage==0 || stage==3) ? 35'sd11188973231 : -35'sd3335318747;
        else case(stage)
            0,4: coeff=35'sd2805606477;
            1,3: coeff=-35'sd1040838274;
            default: coeff=35'sd12177772561;
        endcase
    end
    argon_resident #(.VECTOR_IO(1), .BUFFERED(BUFFERED)) core (
        .clk, .reset, .start(state==START_FORCE), .coord_we(state==DRIFT && stage<4),
        .atom(idx), .axis(2'd0), .coord(48'd0), .box(side), .read_force(),
        .potential(), .busy(), .done(core_done), .domain_error(core_error),
        .pair_count(), .coord_xyz(positions), .force_xyz(forces)
    );
    logic signed [15:0] sine[1024];
    initial $readmemh("sin_q15.hex",sine);
    logic signed [31:0] re[6], im[6];
    assign rho_re=mode_sel<6 ? re[mode_sel] : 0;
    assign rho_im=mode_sel<6 ? im[mode_sel] : 0;
    assign data_out=(axis<3 && atom<108) ? host_component[axis] : 0;

    for (genvar d=0; d<3; d++) begin : component
        fixed_t q[108], v[108];
        wire host_write=state==IDLE && write_en && atom<108 && axis==d;
        wire [6:0] write_address=state==IDLE ? atom : idx;
        assign host_component[d]=velocity ? v[atom] : q[atom];
        wire signed [63:0] operand=state==KICK ? $signed(forces[64*d+:64]) : 64'(v[idx]);
        wire signed [98:0] product=operand*coeff;
        wire signed [63:0] delta=64'((product+99'sd549755813888)>>>40);
        wire signed [63:0] value=(state==KICK ? 64'(v[idx]) : 64'(q[idx]))+delta;
        wire signed [63:0] wrapped=value<0 ? value+64'(side) :
                                   value>=64'(side) ? value-64'(side) : value;
        assign positions[48*d+:48]=48'(wrapped);
        assign overflow[d]=state==KICK ? value!=64'(fixed_t'(value)) : wrapped<0 || wrapped>=64'(side);
        always_ff @(posedge clk) begin
            if ((host_write && !velocity) || state==DRIFT)
                q[write_address]<=state==IDLE ? data_in : 48'(wrapped);
            if ((host_write && velocity) || state==KICK)
                v[write_address]<=state==IDLE ? data_in : 48'(value);
        end
        // Wrapped positions are below 8 in Q30. Only the fractional phase
        // survives the periodic boundary, including for the sixth harmonic.
        wire [59:0] phase=33'(q[idx])*inv_side;
        for (genvar harmonic=0; harmonic<2; harmonic++) begin : wave
            localparam int k=3*harmonic+d;
            wire [59:0] angle=harmonic==0 ? phase : (phase<<2)+(phase<<1);
            wire [9:0] address=angle[59:50]+10'(angle[49]);
            always_ff @(posedge clk) if (state==SAMPLE) begin
                re[k]<=(idx==0 ? 32'sd0 : re[k])+32'(sine[10'(address+10'd256)]);
                im[k]<=(idx==0 ? 32'sd0 : im[k])+32'(sine[address]);
            end
        end
    end
    always_ff @(posedge clk) begin
        sample_valid<=0;
        done<=0;
        if (reset) begin
            state<=IDLE; idx<=0; steps_done<=0; domain_error<=0;
        end else case(state)
            IDLE: if (start) begin
                side<=box; inv_side<=inverse_box; target<=steps;
                steps_done<=0; sample_count<=0; stage<=0; idx<=0;
                domain_error<=box<=0 || box>(48'sd8<<<30);
                if (steps==0 || box<=0 || box>(48'sd8<<<30)) done<=1;
                else state<=DRIFT;
            end
            DRIFT,KICK: if (|overflow) begin domain_error<=1; done<=1; state<=IDLE; end
            else if (idx!=107) idx<=idx+1'b1;
            else begin
                idx<=0;
                if (state==KICK) begin stage<=stage+1'b1; state<=DRIFT; end
                else if (stage<4) state<=START_FORCE;
                else begin
                    stage<=0; steps_done<=steps_done+1'b1;
                    if (sample_count==6) begin sample_count<=0; state<=SAMPLE; end
                    else if (steps_done+16'd1==target) begin state<=IDLE; done<=1; end
                    else sample_count<=sample_count+1'b1;
                end
            end
            START_FORCE: state<=WAIT_FORCE;
            WAIT_FORCE: if (core_done) begin
                if (core_error) begin domain_error<=1; done<=1; state<=IDLE; end
                else state<=KICK;
            end
            SAMPLE: if (idx!=107) idx<=idx+1'b1;
            else begin
                idx<=0; sample_valid<=1;
                if (steps_done==target) begin done<=1; state<=IDLE; end
                else state<=DRIFT;
            end
            default: state<=IDLE;
        endcase
    end
endmodule
