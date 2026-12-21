`timescale 1ps/1ps
module tb #(parameter W=8);
    reg clk=0, rst=1, weight_valid=0, x_valid=0, out_ready=1;
    reg [16*W-1:0] weights=0;
    reg [W-1:0] x=0;
    wire weight_ready, x_ready, out_valid;
    wire [3:0] out_group;
    wire [511:0] results;
    r1_array dut(.*);
    reg [16*W-1:0] matrix [0:511];
    reg [W-1:0] vectors [0:511];
    reg [511:0] golden [0:1023];
    integer epoch, i, beat;

    // Start each cycle at the falling edge. Sample settled handshakes
    // immediately before the rising edge of the propagated gate clock.
    task cycle(input integer load, input integer issue, input integer response);
        begin
            #2300;
            if (load && weight_ready !== 1) $fatal(1,"load %d",i);
            if (issue && x_ready !== 1) $fatal(1,"issue %d",i);
            if (out_valid !== response[0]) $fatal(1,"valid %d",i);
            if (response) begin
                if (out_group !== beat[3:0] || results !== golden[epoch*512+beat])
                    $fatal(1,"wrong epoch %d beat %d",epoch,beat);
                beat=beat+1;
            end
            clk=1; #2500 clk=0;
        end
    endtask

    initial begin
        $readmemh("weights.hex",matrix);
        $readmemh("vectors.hex",vectors);
        $readmemh("golden.hex",golden);
        #200; cycle(0,0,0);
        for (epoch=0; epoch<2; epoch=epoch+1) begin
            beat=0;
            if (epoch==1) begin
                $dumpfile("gate.vcd");
                $dumpvars(0,dut);
            end
            for (i=0; i<256; i=i+1) begin
                #200; rst=0; weight_valid=1; weights=matrix[epoch*256+i];
                cycle(1,0,0);
            end
            for (i=0; i<529; i=i+1) begin
                #200; weight_valid=0; x_valid=i<512;
                x=x_valid ? vectors[i] : 0;
                cycle(0,i<512,i>=17);
            end
            if (beat!=512) $fatal(1,"beat count");
            $display("PASS epoch=%0d cycles=785 beats=512 rows=8192",epoch);
        end
        $finish;
    end
endmodule
