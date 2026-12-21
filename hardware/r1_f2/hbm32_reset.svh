    // The two SmartConnect clocks may start at different times. Assert
    // asynchronously, release after both domains have seen 32 edges.
    // Synchronize each request independently. Only combine releases
    // from the same destination clock, never the two raw requests.
    wire main_local, main_peer, hbm_local, hbm_peer, hbm_elapsed;
    xpm_cdc_async_rst #(.DEST_SYNC_FF(4),.RST_ACTIVE_HIGH(1)) sync_main(
        .src_arst(!rst_n),.dest_clk(clk),.dest_arst(main_local));
    xpm_cdc_async_rst #(.DEST_SYNC_FF(4),.RST_ACTIVE_HIGH(1)) sync_main_peer(
        .src_arst(!hbm_axi_rst_n),.dest_clk(clk),.dest_arst(main_peer));
    xpm_cdc_async_rst #(.DEST_SYNC_FF(4),.RST_ACTIVE_HIGH(1)) sync_hbm(
        .src_arst(!hbm_axi_rst_n),.dest_clk(clk_hbm_axi),.dest_arst(hbm_local));
    xpm_cdc_async_rst #(.DEST_SYNC_FF(4),.RST_ACTIVE_HIGH(1)) sync_hbm_peer(
        .src_arst(!rst_n),.dest_clk(clk_hbm_axi),.dest_arst(hbm_peer));
    wire reset_main = main_local || main_peer;
    wire reset_hbm = hbm_local || hbm_peer;
    logic [31:0] main_age, hbm_age;
    always_ff @(posedge clk or posedge reset_main)
        if(reset_main) main_age<='0; else main_age<={main_age[30:0],1'b1};
    always_ff @(posedge clk_hbm_axi or posedge reset_hbm)
        if(reset_hbm) hbm_age<='0; else hbm_age<={hbm_age[30:0],1'b1};
    xpm_cdc_single #(.DEST_SYNC_FF(4),.SRC_INPUT_REG(0)) age_sync(
        .src_clk(clk_hbm_axi),.src_in(hbm_age[31]),.dest_clk(clk),.dest_out(hbm_elapsed));
    logic converter_reset_n;
    always_ff @(posedge clk or posedge reset_main)
        if(reset_main) converter_reset_n<=0;
        else converter_reset_n<=main_age[31] && hbm_elapsed;
    wire raw_ready;
    // The pinned wrapper registers raw_ready on clk. Drive the R1
    // synchronizer from a flop even when converter release changes.
    logic ready_q;
    always_ff @(posedge clk or posedge reset_main)
        if(reset_main) ready_q<=0;
        else ready_q<=raw_ready && converter_reset_n;
    assign o_hbm_ready=ready_q;

