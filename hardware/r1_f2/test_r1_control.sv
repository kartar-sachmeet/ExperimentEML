// HDK control-plane check. No memory image needed, never start inference.
module test_r1_control;
    import tb_type_defines_pkg::*;
`ifdef R1_HBM32
`ifndef R1_DIRECT_CFG
    `include "base_test_utils.svh"
`endif
`endif
`ifdef R1_DIRECT32
    localparam int EXPECTED_READS=4;
`else
    localparam int EXPECTED_READS=3;
`endif
    int writes=0, reads=0;
`ifdef R1_DIRECT_CFG
    always @(posedge tb.aclk) begin
        if (tb.axi_mstr_cfg_bus.wr) writes++;
        if (tb.axi_mstr_cfg_bus.rd) reads++;
    end
`else
    always @(posedge tb.card.fpga.CL.CL_DRAM_HBM_DMA_AXI_MSTR.slow) begin
        if (tb.card.fpga.CL.CL_DRAM_HBM_DMA_AXI_MSTR.cfg.wr) writes++;
        if (tb.card.fpga.CL.CL_DRAM_HBM_DMA_AXI_MSTR.cfg.rd) reads++;
    end
`endif
`ifndef R1_DIRECT_CFG
`ifdef R1_GUARDED
    always @(posedge tb.card.fpga.CL.gen_clk_main_a0)
        if (tb.card.fpga.CL.CL_DRAM_HBM_DMA_AXI_MSTR.local_ack) reads++;
`endif
`endif
    initial begin
        logic [31:0] value;
        tb.power_up(.clk_recipe_a(ClockRecipe::A1));
        tb.issue_flr();
`ifdef R1_DIRECT32
        tb.peek_ocl(.addr(32'h51c), .data(value));
        if (value !== 32'h52313634) $fatal(1,"R1 signature %h",value);
        tb.peek_ocl(.addr(32'h520), .data(value));
`ifdef R1_BATCH4
        if (value !== 32'h4c384434) $fatal(1,"Direct layout %h",value);
`elsif R1_BATCH2
        if (value !== 32'h4c384433) $fatal(1,"Direct layout %h",value);
`elsif R1_LOG8_V2
        if (value !== 32'h4c384432) $fatal(1,"Direct layout %h",value);
`elsif R1_LOG8
        if (value !== 32'h4c384431) $fatal(1,"Direct layout %h",value);
`else
        if (value !== 32'h44333231) $fatal(1,"Direct layout %h",value);
`endif
`endif
`ifdef R1_HBM32
`ifndef R1_DIRECT_CFG
        // Match the host clock generator release after MMCM lock.
        aws_clkgen_dsrt_rst();
`ifdef R1_GUARDED
        fork
            wait(tb.card.fpga.CL.r1_online === 1'b1);
            #1000000ns $fatal(1,"guard startup timeout");
        join_any
        disable fork;
`endif
`endif
`endif
`ifndef R1_DIRECT32
        tb.peek_ocl(.addr(32'h51c), .data(value));
        if (value !== 32'h52313634) $fatal(1,"R1 signature %h",value);
`endif
        tb.peek_ocl(.addr(32'h500), .data(value));
        if (value[31:2] !== 30'b0) $fatal(1,"R1 initial state %h",value);
        // An invalid command must set denied without starting, even if ready.
        tb.poke_ocl(.addr(32'h500), .data(32'd2));
        tb.peek_ocl(.addr(32'h500), .data(value));
        if (value[31:2] !== 30'd32) $fatal(1,"R1 command guard %h",value);
        #1000ns;
`ifdef R1_HBM32
`ifndef R1_DIRECT_CFG
        #2000ns;
        if (tb.card.fpga.CL.CL_HBM.HBM_PRESENT_EQ_1.converter_reset_n !== 1'b1)
            $fatal(1,"HBM converter still in reset");
        $display("R1 HBM converter released");
`endif
`endif
        $display("R1 OCL accepted writes=%0d reads=%0d",writes,reads);
        if (writes!=1 || reads!=EXPECTED_READS) $fatal(1,"duplicate or dropped OCL transfer");
        tb.power_down();
        $display("R1 CONTROL PASS");
        $finish;
    end
endmodule
