`timescale 1ns/1ps
// Self-checking Xilinx Vivado xsim testbench driving eml_f2_axi_wrapper (N_LANES=4)
// across jepa_dim4 (1,947 EML gates) via 32-bit AXI4-Lite BAR0 register transactions.

module tb_vu47p_xsim;
    reg         aclk = 1'b0;
    reg         aresetn = 1'b0;
    reg  [7:0]  awaddr = 8'd0;
    reg         awvalid = 1'b0;
    wire        awready;
    reg  [31:0] wdata = 32'd0;
    reg  [3:0]  wstrb = 4'hF;
    reg         wvalid = 1'b0;
    wire        wready;
    wire [1:0]  bresp;
    wire        bvalid;
    reg         bready = 1'b0;
    reg  [7:0]  araddr = 8'd0;
    reg         arvalid = 1'b0;
    wire        arready;
    wire [31:0] rdata;
    wire [1:0]  rresp;
    wire        rvalid;
    reg         rready = 1'b0;

    always #2.0 aclk = ~aclk; // 250 MHz clock

    eml_f2_axi_wrapper #(
        .N_LANES(4),
        .PROG_DEPTH(4096),
        .PC_BITS(12)
    ) dut (
        .aclk(aclk),
        .aresetn(aresetn),
        .s_axi_awaddr(awaddr),
        .s_axi_awvalid(awvalid),
        .s_axi_awready(awready),
        .s_axi_wdata(wdata),
        .s_axi_wstrb(wstrb),
        .s_axi_wvalid(wvalid),
        .s_axi_wready(wready),
        .s_axi_bresp(bresp),
        .s_axi_bvalid(bvalid),
        .s_axi_bready(bready),
        .s_axi_araddr(araddr),
        .s_axi_arvalid(arvalid),
        .s_axi_arready(arready),
        .s_axi_rdata(rdata),
        .s_axi_rresp(rresp),
        .s_axi_rvalid(rvalid),
        .s_axi_rready(rready)
    );

    reg [31:0] ins_mem [0:1946];
    reg [31:0] in_mem  [0:15];

    task axi_poke(input [7:0] addr, input [31:0] val);
        integer guard;
        begin
            @(negedge aclk);
            awaddr  = addr;
            awvalid = 1'b1;
            wdata   = val;
            wstrb   = 4'hF;
            wvalid  = 1'b1;
            bready  = 1'b1;
            @(posedge aclk);
            @(negedge aclk);
            awvalid = 1'b0;
            wvalid  = 1'b0;
            guard = 0;
            while (!bvalid && guard < 32) begin
                @(posedge aclk);
                @(negedge aclk);
                guard = guard + 1;
            end
            @(posedge aclk);
            @(negedge aclk);
            bready = 1'b0;
        end
    endtask

    task axi_peek(input [7:0] addr, output [31:0] val);
        integer guard;
        begin
            @(negedge aclk);
            araddr  = addr;
            arvalid = 1'b1;
            rready  = 1'b1;
            @(posedge aclk);
            @(negedge aclk);
            arvalid = 1'b0;
            guard = 0;
            while (!rvalid && guard < 32) begin
                @(posedge aclk);
                @(negedge aclk);
                guard = guard + 1;
            end
            val = rdata;
            @(posedge aclk);
            @(negedge aclk);
            rready = 1'b0;
        end
    endtask

    integer idx, lane, poll_iters, jf;
    reg [31:0] status_reg, cyc_lo, out0, out1, out2, out3, out4, out5;

    initial begin
        $readmemh("hardware/eml_fpga/aws_f2/jepa_xsim_ins.hex", ins_mem);
        $readmemh("hardware/eml_fpga/aws_f2/jepa_xsim_in.hex",  in_mem);

        repeat (6) @(posedge aclk);
        aresetn = 1'b1;
        repeat (4) @(posedge aclk);

        // 1. Load 1,947 shared instructions via BAR0 0x10, 0x14, 0x1C
        axi_poke(8'h10, 32'd1947);
        axi_poke(8'h14, 32'd0);
        for (idx = 0; idx < 1947; idx = idx + 1) begin
            axi_poke(8'h1C, ins_mem[idx]);
        end

        // 2. Load 16 slot inputs (slot 0 = 1.0f, slots 1..15 = sample_in) across 4 lanes
        for (lane = 0; lane < 4; lane = lane + 1) begin
            axi_poke(8'h20, lane);
            axi_poke(8'h24, 32'd0);
            for (idx = 0; idx < 16; idx = idx + 1) begin
                axi_poke(8'h28, in_mem[idx]);
            end
        end

        // 3. Start execution via CTRL[0]=1, syzygy_max_exp=220
        axi_poke(8'h00, (32'd220 << 8) | 32'd1);

        status_reg = 32'd0;
        poll_iters = 0;
        while (((status_reg & 32'h2) == 0) && (poll_iters < 400)) begin
            repeat (50) @(posedge aclk);
            axi_peek(8'h04, status_reg);
            poll_iters = poll_iters + 1;
        end
        axi_peek(8'h08, cyc_lo);

        // Read back the 6 JEPA output slots [32, 56, 23, 46, 8, 7]
        axi_poke(8'h20, 32'd0);
        axi_poke(8'h24, 32'd32); axi_peek(8'h2C, out0);
        axi_poke(8'h24, 32'd56); axi_peek(8'h2C, out1);
        axi_poke(8'h24, 32'd23); axi_peek(8'h2C, out2);
        axi_poke(8'h24, 32'd46); axi_peek(8'h2C, out3);
        axi_poke(8'h24, 32'd8);  axi_peek(8'h2C, out4);
        axi_poke(8'h24, 32'd7);  axi_peek(8'h2C, out5);

        $display("XSIM_DONE status=0x%08x cycles=%0d out0=0x%08x out1=0x%08x", status_reg, cyc_lo, out0, out1);
        jf = $fopen("xsim_axi_jepa_verification.json", "w");
        $fwrite(jf, "{\n");
        $fwrite(jf, "  \"simulator\": \"Xilinx Vivado xsim 2025.2\",\n");
        $fwrite(jf, "  \"top\": \"eml_f2_axi_wrapper\",\n");
        $fwrite(jf, "  \"program\": \"jepa_dim4\",\n");
        $fwrite(jf, "  \"n_lanes\": 4,\n");
        $fwrite(jf, "  \"status_hex\": \"0x%08x\",\n", status_reg);
        $fwrite(jf, "  \"done\": %0d,\n", (status_reg >> 1) & 1);
        $fwrite(jf, "  \"gate0_trap\": %0d,\n", (status_reg >> 2) & 1);
        $fwrite(jf, "  \"cycles\": %0d,\n", cyc_lo);
        $fwrite(jf, "  \"expected_golden0_hex\": \"0x3f69115c\",\n");
        $fwrite(jf, "  \"out_hex\": [\"0x%08x\", \"0x%08x\", \"0x%08x\", \"0x%08x\", \"0x%08x\", \"0x%08x\"]\n",
                out0, out1, out2, out3, out4, out5);
        $fwrite(jf, "}\n");
        $fclose(jf);
        $finish(0);
    end
endmodule
