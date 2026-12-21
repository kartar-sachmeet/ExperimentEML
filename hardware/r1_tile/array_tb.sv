`timescale 1ns/1ps
module array_tb #(parameter integer FORMAT=0);
    localparam integer W = FORMAT==2 ? 16 : 8;
`ifdef PE_PIPE
    localparam integer II=17;
`else
    localparam integer II=16;
`endif
    reg clk=0, rst=0, weight_valid=0, x_valid=0, out_ready=0;
    reg [16*W-1:0] weights;
    reg [W-1:0] x;
    wire weight_ready, x_ready, out_valid;
    wire [3:0] out_group;
    wire [511:0] results;
    r1_array #(.FORMAT(FORMAT)) dut(.*);
    reg [16*W-1:0] matrix [0:511];
    reg [W-1:0] vectors [0:511];
    reg [511:0] golden [0:1023];
    integer edges=0, issued=0, received=0, writes=0, overlap=0;
    integer epoch=0, stalls=0, blocked=0, first_seen=0, start_edge;
    integer i;
    reg held=0;
    reg accepted;
    reg [515:0] saved;

    // Score the handshake at the edge, including held and replacement beats.
    task tick;
        begin
            #1;
            if (rst) begin
                if ({weight_ready,x_ready,out_valid} !== 3'b000) $fatal(1,"reset");
                issued=0; received=0; writes=0; held=0;
            end else begin
                if (held && {out_valid,out_group,results} !== {1'b1,saved})
                    $fatal(1,"unstable response at %0d",edges);
                if (writes!=256 && x_ready) $fatal(1,"accepted partial matrix");
                if ((issued%16!=0 || received!=issued) && weight_ready)
                    $fatal(1,"reload during vector or drain");
                if (weight_valid && weight_ready) begin
                    if (x_valid && x_ready) $fatal(1,"double acceptance");
                    if (writes==256) begin writes=0; issued=0; received=0; end
                    writes=writes+1;
                end
                accepted=x_valid && x_ready;
                if (x_valid && !x_ready) blocked=blocked+1;
                if (x_valid && x_ready) issued=issued+1;
                if (x_valid && x_ready && out_valid && out_ready) overlap=overlap+1;
                if (out_valid) begin
                    if (!first_seen) first_seen=edges-start_edge;
                    if (received>=512 || received/16>=issued/16 ||
                        out_group!==received[3:0] ||
                        results!==golden[epoch*512+received])
                        $fatal(1,"wrong response epoch=%0d beat=%0d edge=%0d",epoch,received,edges);
                    if (out_ready) received=received+1;
                    else stalls=stalls+1;
                end
                held=out_valid && !out_ready;
                saved={out_group,results};
            end
            clk=1; #1; clk=0; #1;
            edges=edges+1;
            if (edges>6000) $fatal(1,"timeout");
        end
    endtask

    task load_matrix(input integer count, input integer bubbles);
        integer n;
        begin
            x_valid=1; x='1; out_ready=1;
            for (n=0; n<count; n=n+1) begin
                if (bubbles && n>0 && n%7==0) begin
                    weight_valid=0; tick();
                end
                weight_valid=1; weights=matrix[epoch*256+n];
                if (!weight_ready) $fatal(1,"unexpected load stall");
                tick();
            end
            weight_valid=0; x_valid=0;
        end
    endtask

    initial begin
        $readmemh("weights.hex",matrix);
        $readmemh("vectors.hex",vectors);
        $readmemh("golden.hex",golden);
        rst=1; tick(); rst=0; #1;
        load_matrix(19,1);
        rst=1; tick(); rst=0; #1;
        start_edge=edges;
        load_matrix(256,0);
        if (edges-start_edge!=256) $fatal(1,"load");
        start_edge=edges; overlap=0; first_seen=0;
        while (received<512) begin
            x_valid=issued<512;
            x=x_valid ? vectors[issued] : '1;
            out_ready=1; tick();
        end
        if (issued!=512 || first_seen!=II+1 || edges-start_edge!=32*II+17)
            $fatal(1,"stream timing %0d %0d %0d",issued,first_seen,edges-start_edge);
        $display("STREAM loads=256 activations=%0d beats=%0d hot=%0d cold=%0d first_valid=%0d overlap=%0d",
            issued,received,edges-start_edge,256+edges-start_edge,first_seen,overlap);
        if (overlap==0) $fatal(1,"serialized");
        // Replace the whole matrix. Simultaneous first x must lose to the load.
        epoch=1; load_matrix(256,1);
        stalls=0; blocked=0; overlap=0; start_edge=edges;
        while (received<512) begin
            x_valid=issued<512 && (edges%7!=2 || x_valid);
            x=x_valid ? vectors[issued] : '1;
            out_ready=edges-start_edge>80 && edges%5!=1 && edges%11!=0;
            tick();
            if (accepted) x_valid=0;
        end
        if (issued!=512 || stalls<40 || blocked<10 || overlap==0) $fatal(1,"stall coverage");
        $display("STALL clocks=%0d beats=%0d held=%0d blocked=%0d overlap=%0d",
            edges-start_edge,received,stalls,blocked,overlap);
        // Replay a prefix and reset while a response is stalled.
        issued=0; received=0; out_ready=0;
        for (i=0; i<24; i=i+1) begin
            x_valid=1; x=vectors[i]; tick();
        end
        if (!out_valid) $fatal(1,"no pending response");
        rst=1; tick(); rst=0; out_ready=1;
        repeat (5) tick();
        if (out_valid || x_ready || !weight_ready) $fatal(1,"reset recovery");
        $display("PASS format=%0d II=%0d rows_checked=16384",FORMAT,II);
        $finish;
    end
endmodule
