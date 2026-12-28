    // One outstanding OCL request. Answer identity reads before the host
    // releases the HBM clocks. Never enqueue an early launch for later use.
    wire strobe = axi_mstr_cfg_bus.wr || axi_mstr_cfg_bus.rd;
    logic held, pending, outstanding, local_ack;
    logic [31:0] local_data;
    logic [64:0] request;
    wire accepted, take, write_cmd, response_ready, reply;
    wire [31:0] result;
    wire abort_run = trip_main && !flush_main;
    always_ff @(posedge aclk) begin
        local_ack <= 0;
        if (rst) begin
            held <= 0;
            pending <= 0;
            outstanding <= 0;
        end else begin
            held <= strobe;
            if (accepted || abort_run) pending <= 0;
            if (reply || abort_run) outstanding <= 0;
            if (strobe && !held) begin
                if (!online || abort_run) begin
                    local_ack <= 1;
                    case (axi_mstr_cfg_bus.addr[7:0])
                        8'h1c: local_data <= 32'h52313634;
`ifdef R1_BATCH4
                        8'h20: local_data <= 32'h4c384434;
`elsif R1_BATCH2
                        8'h20: local_data <= 32'h4c384433;
`elsif R1_LOG8_V2
                        8'h20: local_data <= 32'h4c384432;
`elsif R1_LOG8
                        8'h20: local_data <= 32'h4c384431;
`else
                        8'h20: local_data <= 32'h44333231;
`endif
                        default: local_data <= axi_mstr_cfg_bus.wr ? 32'h80 : 0;
                    endcase
                end else begin
                    pending <= 1;
                    outstanding <= 1;
                    request <= {axi_mstr_cfg_bus.wr,axi_mstr_cfg_bus.addr,axi_mstr_cfg_bus.wdata};
                end
            end
        end
    end
    r1_channel #(65) commands(aclk,flush_main,slow,request,pending && online,accepted,
        {write_cmd,cfg.addr,cfg.wdata},take,response_ready && !stop_ref);
    assign cfg.wr = take && write_cmd && response_ready && !stop_ref;
    assign cfg.rd = take && !write_cmd && response_ready && !stop_ref;
    r1_channel #(32) replies(slow,flush_ref,aclk,cfg.rdata,cfg.ack && !stop_ref,response_ready,
        result,reply,online);
    assign axi_mstr_cfg_bus.ack = local_ack || (outstanding && (abort_run || (online && reply)));
    assign axi_mstr_cfg_bus.rdata = abort_run ? 32'h40 : local_ack ? local_data : result;
