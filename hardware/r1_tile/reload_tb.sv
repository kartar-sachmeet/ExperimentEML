`timescale 1ns/1ps
// Identical two-matrix workloads with serialized or overlapped reload.
module reload_tb #(parameter integer FORMAT=0, parameter bit EARLY=0);
    localparam integer W = FORMAT==2 ? 16 : 8;
    reg clk=0, rst, weight_valid, x_valid, out_ready;
    reg [16*W-1:0] weights;
    reg [W-1:0] x;
    wire weight_ready, x_ready, out_valid;
    wire [3:0] out_group;
    wire [511:0] results;
    r1_array #(.FORMAT(FORMAT),.EARLY_RELOAD(EARLY)) dut(.*);
    reg [16*W-1:0] matrix [0:511];
    reg [W-1:0] vectors [0:511];
    reg [511:0] golden [0:1023];
    task automatic run(input integer reuse_count, input integer stress);
        integer sent, accepted, seen, cycles, shared, size, index;
        reg held;
        reg [515:0] saved;
        begin
            rst=1; weight_valid=0; x_valid=0; out_ready=0;
            #1; clk=1; #1; clk=0; #1; rst=0;
            sent=0; accepted=0; seen=0; cycles=0; shared=0; held=0;
            size=16*reuse_count;
            while (seen<2*size) begin
                // Offer the replacement during the final vector. The
                // interface must wait until all its terms have issued.
                weight_valid=sent<256 || (sent<512 && accepted>=size-1);
                weights=sent<512 ? matrix[sent] : '0;
                x_valid=accepted<2*size;
                x=vectors[accepted%size];
                // Hold two results across an entire replacement load.
                out_ready=!stress || (cycles>=256+size+320 && cycles%7!=1);
                #1;
                if (held && {out_valid,out_group,results}!=={1'b1,saved})
                    $fatal(1,"output changed under backpressure");
                if (weight_valid && weight_ready) begin
                    if (sent>=256 && accepted!=size) $fatal(1,"early overwrite");
                    if (sent>=256 && seen<size) shared=shared+1;
                    if (x_valid && x_ready) $fatal(1,"simultaneous load and issue");
                    sent=sent+1;
                end
                if (x_valid && x_ready) begin
                    if (sent<(accepted<size ? 256 : 512)) $fatal(1,"partial matrix");
                    accepted=accepted+1;
                end
                if (out_valid) begin
                    index=(seen<size ? 0 : 512)+seen%size;
                    if (out_group!==seen[3:0] || results!==golden[index])
                        $fatal(1,"wrong matrix or group at beat %0d",seen);
                    if (out_ready) seen=seen+1;
                end
                held=out_valid && !out_ready;
                saved={out_group,results};
                clk=1; #1; clk=0; #1;
                cycles=cycles+1;
                if (cycles>3000) $fatal(1,"timeout");
            end
            if (sent!=512 || accepted!=2*size || (EARLY && shared==0) ||
                (!EARLY && shared!=0) || (stress && EARLY && shared!=256))
                $fatal(1,"reload coverage");
            $display("reuse=%0d stress=%0d clocks=%0d shared=%0d rows=%0d",
                     reuse_count,stress,cycles,shared,seen*16);
        end
    endtask
    initial begin
        $readmemh("weights.hex",matrix);
        $readmemh("vectors.hex",vectors);
        $readmemh("golden.hex",golden);
        run(1,0); run(4,0); run(32,0); run(2,1);
        $finish;
    end
endmodule
