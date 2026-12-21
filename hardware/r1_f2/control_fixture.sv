// Stand-in for the AWS testbench. Exercises the generated RTL at the cfg bus.
// The real shell must still test PCIe, OCL routing, reset and clock crossing.
package tb_type_defines_pkg;
    class ClockRecipe;
        localparam int A1=1;
    endclass
endpackage
module tb;
    bit aclk,aresetn,ddr_ready,hbm_ready;
    axi_bus_t cl_axi_mstr_bus();
    cfg_bus_t axi_mstr_cfg_bus();
`ifdef R1_HBM32
    wire [33:0] ha [0:31];
    wire [3:0] hl [0:31];
    wire [31:0] hv,hr;
    wire [31:0] hack=0,hvdata=0,hend=0;
    logic [255:0] hd [0:31];
    logic [1:0] he [0:31];
    wire h_owner;
`endif
    r1_f2_hdk dut(.*);
    test_r1_control control_test();
    always #5 aclk = !aclk;
    task automatic power_up(input int clk_recipe_a);
        axi_mstr_cfg_bus.rd=0;
        axi_mstr_cfg_bus.wr=0;
        repeat(4) @(negedge aclk);
        aresetn=1;
        repeat(3) @(negedge aclk);
    endtask
    task automatic issue_flr();
        aresetn=0;
        repeat(2) @(negedge aclk);
        aresetn=1;
        hbm_ready=1;
        ddr_ready=1;
        repeat(3) @(negedge aclk);
    endtask
    task automatic peek_ocl(input logic [31:0] addr,output logic [31:0] data);
        axi_mstr_cfg_bus.addr=addr;
        axi_mstr_cfg_bus.rd=1;
        @(negedge aclk);
        if(!axi_mstr_cfg_bus.ack) $fatal(1,"read ack");
        data=axi_mstr_cfg_bus.rdata;
        axi_mstr_cfg_bus.rd=0;
        @(negedge aclk);
    endtask
    task automatic poke_ocl(input logic [31:0] addr,input logic [31:0] data);
        axi_mstr_cfg_bus.addr=addr;
        axi_mstr_cfg_bus.wdata=data;
        axi_mstr_cfg_bus.wr=1;
        @(negedge aclk);
        if(!axi_mstr_cfg_bus.ack) $fatal(1,"write ack");
        axi_mstr_cfg_bus.wr=0;
        @(negedge aclk);
    endtask
    task automatic power_down();
        aresetn=0;
        @(negedge aclk);
    endtask
endmodule
