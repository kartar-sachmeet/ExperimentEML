// Four independent INCR readers, each with a private set of eight AXI3 ports.
// The two compute banks have separate copies of both weight files. A logical
// page becomes eight aligned 512-byte regions, one per port. One logical
// request per reader can have up to eight simultaneous physical bursts.
module r1_hbm32(
    input wire clk,rst,
    input wire [33:0] hbm_addr [0:3],
    input wire [7:0] arlen [0:3],
    input wire [2:0] arid [0:3],
    input wire [3:0] arvalid,rready,
    output wire [3:0] arready,rvalid,rlast,
    output wire [255:0] rdata [0:3],
    output wire [2:0] rid [0:3],
    output wire [1:0] rresp [0:3],
    output wire [33:0] ha [0:31],
    output wire [3:0] hl [0:31],
    output wire [31:0] hv,hr,
    input wire [31:0] hack,hvdata,hend,
    input wire [255:0] hd [0:31],
    input wire [1:0] he [0:31],
    output wire [31:0] beats [0:31],
    output wire h_fault
);
    wire [3:0] bad;
    assign h_fault=|bad;
    for(genvar g=0;g<4;g++) begin: reader
        logic active,failed;
        logic [2:0] sel,tag;
        logic [7:0] left;
        wire [4:0] index={g[1:0],sel};
        wire [33:0] a=hbm_addr[g];
        wire malformed= a[33:31] != {2'b00,g[0]} || |a[4:0] ||
                        {2'b0,a[11:5]}+{1'b0,arlen[g]} >= 9'd128;
        assign bad[g]=failed;
        assign arready[g]=!rst && !active && !failed;
        wire take=arvalid[g] && arready[g];
        assign rvalid[g]=active && hvdata[index];
        assign rid[g]=tag;
        assign rdata[g]=hd[index];
        assign rlast[g]=left==0;
        wire wrong_last=hend[index] != (left<8);
        assign rresp[g]=wrong_last ? 2'b10 : he[index];
        always_ff @(posedge clk) begin
            if(rst) begin
                active<=0; failed<=0; sel<=0; left<=0; tag<=0;
            end else if(take) begin
                active<=!malformed; failed<=malformed;
                sel<=a[7:5]; left<=arlen[g]; tag<=arid[g];
            end else if(rvalid[g] && rready[g]) begin
                if(wrong_last || |he[index]) failed<=1;
                sel<=sel+3'd1; left<=left-1'b1;
                if(left==0) active<=0;
            end
        end
        for(genvar s=0;s<8;s++) begin: stripe
            localparam logic [4:0] P=g*8+s;
            wire [2:0] delta=s[2:0]-a[7:5];
            wire [7:0] span=arlen[g]-{5'b0,delta};
            wire [3:0] position={1'b0,a[7:5]}+{1'b0,delta};
            wire [23:0] offset={1'b0,a[30:8]}+24'(position[3]);
            logic [33:0] base;
            logic [3:0] len;
            logic pending;
            logic [31:0] count;
            assign beats[P]=count;
            assign ha[P]=base;
            assign hl[P]=len;
            assign hv[P]=pending;
            assign hr[P]=active && sel==s[2:0] && rready[g];
            always_ff @(posedge clk) begin
                if(rst) begin
                    pending<=0; count<=0; base<=0; len<=0;
                end else begin
                    if(take && !malformed) begin
                        base<={P,offset,5'b0};
                        len<=span[6:3];
                        pending<=arlen[g]>={5'b0,delta};
                    end else if(hack[P]) pending<=0;
                    if(hr[P] && hvdata[P]) count<=count+1;
                end
            end
        end
    end
endmodule
