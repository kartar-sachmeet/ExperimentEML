// Arty A7 100 MHz, 1 Mbaud 8N1. Frame and byte order are documented in README.
module argon_arty(input logic clk, reset_btn, rx, output logic tx);
    (* ASYNC_REG = "TRUE" *) logic [1:0] reset_sync=2'b11, rx_sync=2'b11;
    always_ff @(posedge clk) begin
        reset_sync <= {reset_sync[0],reset_btn};
        rx_sync <= {rx_sync[0],rx};
    end
    wire reset=reset_sync[1];
    logic [3:0] rx_bit;
    logic [6:0] rx_ticks;
    logic [7:0] rx_data;
    logic byte_valid, framing_error;
    always_ff @(posedge clk) begin
        byte_valid<=0; framing_error<=0;
        if(reset) rx_bit<=0;
        else if(rx_bit==0) begin
            if(!rx_sync[1]) begin rx_bit<=1; rx_ticks<=49; end
        end else if(rx_ticks!=0) rx_ticks<=rx_ticks-1'b1;
        else begin
            rx_ticks<=99;
            if(rx_bit==1) rx_bit<=rx_sync[1] ? 0 : 2;
            else if(rx_bit==10) begin
                byte_valid<=rx_sync[1]; framing_error<=!rx_sync[1]; rx_bit<=0;
            end else begin
                rx_data<={rx_sync[1],rx_data[7:1]}; rx_bit<=rx_bit+1'b1;
            end
        end
    end

    typedef enum logic [2:0] {HEADER,LOAD,LAUNCH,WAIT_DONE,SEND_STATUS,SEND_DATA,FINISH} state_t;
    state_t state=HEADER;
    logic [6:0] atom;
    logic [1:0] axis;
    logic [2:0] byte_idx;
    logic [39:0] partial_word;
    logic [47:0] box;
    logic box_word,energy_word, done,error_flag;
    wire [47:0] coord={rx_data,partial_word};
    wire coord_we=state==LOAD && byte_valid && byte_idx==5 && !box_word;
    wire [63:0] force_word,potential;
    wire [63:0] result_word=energy_word ? potential : force_word;
    argon_resident core(.clk(clk),.reset(reset),.start(state==LAUNCH),.coord_we(coord_we),
        .atom(atom),.axis(axis),.coord(coord),.box(box),.coord_xyz(144'd0),.force_xyz(),.read_force(force_word),
        .potential(potential),.done(done),.domain_error(error_flag),.busy(),.pair_count());

    logic [9:0] tx_shift=10'h3ff;
    logic [3:0] tx_bits;
    logic [6:0] tx_ticks;
    wire send=tx_bits==0 && (state==SEND_STATUS || state==SEND_DATA);
    wire [7:0] payload=state==SEND_STATUS ? {7'b0,error_flag} : result_word[8*byte_idx+:8];
    assign tx=tx_shift[0];
    always_ff @(posedge clk) begin
        if(reset) begin tx_bits<=0; tx_shift<='1; end
        else if(send) begin tx_shift<={1'b1,payload,1'b0}; tx_bits<=10; tx_ticks<=99; end
        else if(tx_bits!=0) begin
            if(tx_ticks!=0) tx_ticks<=tx_ticks-1'b1;
            else begin tx_ticks<=99; tx_shift<={1'b1,tx_shift[9:1]}; tx_bits<=tx_bits-1'b1; end
        end
    end

    always_ff @(posedge clk) begin
        if(reset || (framing_error && state==LOAD)) state<=HEADER;
        else case(state)
            HEADER: if(byte_valid && rx_data==8'hA7) begin
                state<=LOAD; box_word<=1; atom<=0; axis<=0; byte_idx<=0;
            end
            LOAD: if(byte_valid) begin
                partial_word<={rx_data,partial_word[39:8]};
                if(byte_idx!=5) byte_idx<=byte_idx+1'b1;
                else begin
                    byte_idx<=0;
                    if(box_word) begin box<=coord; box_word<=0; end
                    else if(axis!=2) axis<=axis+1'b1;
                    else begin
                        axis<=0;
                        if(atom==107) state<=LAUNCH;
                        else atom<=atom+1'b1;
                    end
                end
            end
            LAUNCH: state<=WAIT_DONE;
            WAIT_DONE: if(done) begin atom<=0; axis<=0; byte_idx<=0; energy_word<=0; state<=SEND_STATUS; end
            SEND_STATUS: if(send) state<=SEND_DATA;
            SEND_DATA: if(send) begin
                if(byte_idx!=7) byte_idx<=byte_idx+1'b1;
                else begin
                    byte_idx<=0;
                    if(energy_word) state<=FINISH;
                    else if(axis!=2) axis<=axis+1'b1;
                    else begin axis<=0; if(atom==107) energy_word<=1; else atom<=atom+1'b1; end
                end
            end
            FINISH: if(tx_bits==0) state<=HEADER;
            default: state<=HEADER;
        endcase
    end
endmodule
