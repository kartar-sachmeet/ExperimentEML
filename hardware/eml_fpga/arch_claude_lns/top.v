// Board/shell top for ARCH_CLAUDE_LNS_SB: every input and output is registered; instructions
// arrive through a 16-entry FIFO with a registered head (skid stage) and a registered almost-full flag, so the core's combinational
// hazard check never reaches a pin. 145 user I/O (fits ECP5-85F CABGA381: 197).
`include "hardware/eml_fpga/arch_claude_lns/eml_lns_core.v"

module eml_lns_top (
    input  wire        clk,
    input  wire        rst_i,
    input  wire        host_we_i,
    input  wire [8:0]  host_waddr_i,
    input  wire [29:0] host_wdata_i,
    input  wire [8:0]  host_raddr_i,
    input  wire        ins_we_i,
    input  wire [26:0] ins_i,           // {dst, l, r}
    input  wire [1:0]  sel_i,
    output reg  [29:0] host_rdata_o,
    output reg         ins_full_o,
    output reg         busy_o,
    output reg  [31:0] status_o
);
    reg        rst, host_we, ins_we;
    reg [8:0]  host_waddr, host_raddr;
    reg [29:0] host_wdata;
    reg [26:0] ins_d;
    reg [1:0]  sel;
    always @(posedge clk) begin
        rst <= rst_i; host_we <= host_we_i; host_waddr <= host_waddr_i; host_wdata <= host_wdata_i;
        host_raddr <= host_raddr_i; ins_we <= ins_we_i; ins_d <= ins_i; sel <= sel_i;
    end

    reg [26:0] fifo [0:15];
    reg [4:0]  wp, rp;
    wire       empty = (wp == rp);
    wire [4:0] level = wp - rp;
    wire [26:0] head = fifo[rp[3:0]];
    wire       ready;
    reg        s_v;                     // registered FIFO head (skid stage) feeding the core
    reg [26:0] s_d;
    wire       s_take = !s_v || ready;
    wire       pop = s_take && !empty;
    always @(posedge clk) begin
        if (ins_we) fifo[wp[3:0]] <= ins_d;
        if (rst) begin wp <= 5'd0; rp <= 5'd0; s_v <= 1'b0; end
        else begin
            if (ins_we) wp <= wp + 5'd1;
            if (pop) rp <= rp + 5'd1;
            if (s_take) begin s_v <= !empty; s_d <= head; end
        end
        ins_full_o <= (level >= 5'd12);
    end

    wire [29:0] rdata;
    wire        pbusy;
    wire [31:0] traps, ovfs, gates;
    eml_lns_core core (
        .clk(clk), .rst(rst),
        .host_we(host_we), .host_waddr(host_waddr), .host_wdata(host_wdata),
        .host_raddr(host_raddr), .host_rdata(rdata),
        .in_valid(s_v), .in_dst(s_d[26:18]), .in_l(s_d[17:9]), .in_r(s_d[8:0]), .in_ready(ready),
        .pipe_busy(pbusy), .trap_count(traps), .ovf_count(ovfs), .gate_count(gates));

    always @(posedge clk) begin
        host_rdata_o <= rdata;
        busy_o <= pbusy | s_v | !empty;
        status_o <= (sel == 2'd0) ? gates : (sel == 2'd1) ? traps : (sel == 2'd2) ? ovfs : {27'd0, level};
    end
endmodule
