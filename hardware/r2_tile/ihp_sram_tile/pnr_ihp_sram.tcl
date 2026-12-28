# OpenROAD P&R + Multi-Corner STA + VCD Power for Real Foundry IHP SG13G2 130nm SRAM R2 Tile
set top $::env(TOP)
set period $::env(PERIOD_NS)
set stage $::env(STAGE)

read_lef /pdk/sg13g2_stdcell/lef/sg13g2_tech.lef
read_lef /pdk/sg13g2_stdcell/lef/sg13g2_stdcell.lef
read_lef /pdk/sg13g2_sram/lef/RM_IHPSG13_1P_512x64_c2_bm_bist.lef

if {$stage eq "pnr"} {
    read_liberty /pdk/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib
    read_liberty /pdk/sg13g2_sram/lib/RM_IHPSG13_1P_512x64_c2_bm_bist_typ_1p20V_25C.lib
    read_verilog structural.v
    link_design $top

    create_clock -name clk -period $period [get_ports clk]
    set non_clk_in [lsearch -inline -all -not [all_inputs] [get_ports clk]]
    set_input_delay  [expr {$period * 0.2}] -clock clk $non_clk_in
    set_output_delay [expr {$period * 0.2}] -clock clk [all_outputs]
    set_driving_cell -lib_cell sg13g2_buf_4 $non_clk_in
    set_load 0.05 [all_outputs]

    # Die: 1200 x 1040 um -> holds 2 x (784.48 x 191.34 um) real foundry 512x64 SRAMs + 16 R2 PEs (wide channels)
    initialize_floorplan -site CoreSite -die_area {0 0 1200 1040} -core_area {24 24 1176 1016}
    make_tracks Metal1 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42
    make_tracks Metal2 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42
    make_tracks Metal3 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42
    make_tracks Metal4 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42
    make_tracks Metal5 -x_offset 0.24 -x_pitch 0.48 -y_offset 0.21 -y_pitch 0.42

    place_macro -macro_name u_sram_bank0 -location {200 50}  -orientation R0
    place_macro -macro_name u_sram_bank1 -location {200 800} -orientation MX
    place_pins -hor_layers Metal3 -ver_layers Metal2
    cut_rows -halo_width_x 24 -halo_width_y 24

    global_placement -density 0.35 -pad_left 2 -pad_right 2
    detailed_placement
    check_placement -verbose

    set_wire_rc -signal -layer Metal3
    set_wire_rc -clock  -layer Metal4
    clock_tree_synthesis -root_buf sg13g2_buf_8 -buf_list {sg13g2_buf_2 sg13g2_buf_4 sg13g2_buf_8}
    detailed_placement
    estimate_parasitics -placement
    repair_design
    repair_timing -setup -hold -setup_margin 0.5 -hold_margin 0.1
    detailed_placement

    set_routing_layers -signal Metal2-Metal5 -clock Metal2-Metal5
    global_route -congestion_iterations 60
    detailed_route -droute_end_iter 20 -output_drc drc.rpt

    estimate_parasitics -global_routing
    report_design_area
    report_checks -path_delay max -fields {slew cap input_pins nets} -digits 4
    report_checks -path_delay min -digits 4
    write_db routed.odb
    write_verilog gates.v
    exit
}

if {$stage eq "power_typ" || $stage eq "power_slow"} {
    if {$stage eq "power_typ"} {
        read_liberty /pdk/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib
        read_liberty /pdk/sg13g2_sram/lib/RM_IHPSG13_1P_512x64_c2_bm_bist_typ_1p20V_25C.lib
    } else {
        read_liberty /pdk/sg13g2_stdcell/lib/sg13g2_stdcell_slow_1p08V_125C.lib
        read_liberty /pdk/sg13g2_sram/lib/RM_IHPSG13_1P_512x64_c2_bm_bist_slow_1p08V_125C.lib
    }
    read_db routed.odb
    create_clock -name clk -period $period [get_ports clk]
    set non_clk_in [lsearch -inline -all -not [all_inputs] [get_ports clk]]
    set_input_delay  [expr {$period * 0.2}] -clock clk $non_clk_in
    set_output_delay [expr {$period * 0.2}] -clock clk [all_outputs]
    set_driving_cell -lib_cell sg13g2_buf_4 $non_clk_in
    set_load 0.05 [all_outputs]
    set_wire_rc -signal -layer Metal3
    set_wire_rc -clock  -layer Metal4
    estimate_parasitics -global_routing

    report_checks -path_delay max -digits 4
    report_checks -path_delay min -digits 4
    read_vcd -scope tb_ihp/dut active_sram.vcd
    report_power -digits 6
    exit
}
