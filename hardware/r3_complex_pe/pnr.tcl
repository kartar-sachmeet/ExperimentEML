# Nangate45 OpenROAD Physical P&R + OpenRCX SPEF + OpenSTA VCD Power Flow
# for Milestone R3-1 (pe_r3_unified vs matched pe_int8_complex).
#
# Environment variables:
#   STAGE        : pnr | power_mode1 | power_mode0
#   TOP          : pe_r3_unified | pe_int8_complex
#   DIE_UM       : square die edge in um (matched ~52-54% core utilization)
#   PERIOD_NS    : target clock period in ns (default 5.0 ns = 200.0 MHz; >= 150 MHz gate)

set stage     $::env(STAGE)
set top       $::env(TOP)
set die_um    $::env(DIE_UM)
set period_ns $::env(PERIOD_NS)
set core_lo   4.0
set core_hi   [expr {$die_um - 4.0}]

read_liberty /p/cells.lib

proc apply_constraints {period_ns propagated} {
    create_clock -name core -period $period_ns [get_ports clk]
    set_clock_uncertainty -setup 0.10 [get_clocks core]
    set_clock_uncertainty -hold  0.03 [get_clocks core]
    set data_in [all_inputs -no_clock]
    set_input_delay  -clock core -min 0.15 $data_in
    set_input_delay  -clock core -max 0.60 $data_in
    set_output_delay -clock core -min -0.05 [all_outputs]
    set_output_delay -clock core -max 0.60 [all_outputs]
    set_input_transition 0.04 [all_inputs]
    set_load 5.0 [all_outputs]
    source /p/setRC.tcl
    set_routing_layers -signal metal2-metal10 -clock metal4-metal10
    set_global_routing_layer_adjustment metal2 0.50
    set_global_routing_layer_adjustment metal3 0.40
    set_global_routing_layer_adjustment metal4-metal10 0.25
    if {$propagated} {
        set_propagated_clock [all_clocks]
    }
}

proc remove_empty_constant_nets {} {
    set removed 0
    set block [ord::get_db_block]
    set empty_constants {}
    foreach net [$block getNets] {
        if {[$net getSigType] ni {GROUND POWER} || [$net isSpecial]} {continue}
        set name [$net getName]
        if {![regexp {(^|/)(zero_|one_)$} $name]} {continue}
        if {[llength [$net getITerms]] || [llength [$net getBTerms]] ||
            [llength [$net getSWires]] || [$net getWire] ne "NULL"} {
            continue
        }
        lappend empty_constants $net
    }
    foreach net $empty_constants {
        odb::dbNet_destroy $net
        incr removed
    }
    puts "Removed $removed empty constant nets"
}

if {$stage eq "pnr"} {
    # 1. Floorplan & IO placement
    read_lef /p/NangateOpenCellLibrary.tech.lef
    read_lef /p/NangateOpenCellLibrary.macro.mod.lef
    read_verilog structural.v
    link_design $top

    initialize_floorplan \
        -die_area  [list 0 0 $die_um $die_um] \
        -core_area [list $core_lo $core_lo $core_hi $core_hi] \
        -site FreePDK45_38x28_10R_NP_162NW_34O
    make_tracks
    place_pins -hor_layers metal5 -ver_layers metal6

    apply_constraints $period_ns 0

    # 2. Power Distribution Network (VDD / VSS mesh)
    add_global_connection -net VDD -pin_pattern {^VDD$} -power
    add_global_connection -net VSS -pin_pattern {^VSS$} -ground
    global_connect
    set_voltage_domain -name CORE -power VDD -ground VSS
    define_pdn_grid -name mesh -voltage_domains CORE -pins metal7
    add_pdn_stripe -grid mesh -layer metal1 -width 0.17 -followpins
    add_pdn_stripe -grid mesh -layer metal4 -width 0.48 -pitch 20.0 -offset 4.0
    add_pdn_stripe -grid mesh -layer metal7 -width 1.40 -pitch 20.0 -offset 4.0
    add_pdn_connect -grid mesh -layers {metal1 metal4}
    add_pdn_connect -grid mesh -layers {metal4 metal7}
    pdngen

    # 3. Timing- & routability-driven Placement
    set_placement_padding -global -left 1 -right 1
    global_placement -density 0.45 -routability_driven -timing_driven
    estimate_parasitics -placement
    repair_design -slew_margin 15 -cap_margin 15
    detailed_placement
    check_placement -verbose

    # 4. Clock Tree Synthesis (CTS) + Post-CTS Setup/Hold Repair
    estimate_parasitics -placement
    clock_tree_synthesis \
        -root_buf CLKBUF_X3 \
        -buf_list {CLKBUF_X1 CLKBUF_X2 CLKBUF_X3} \
        -sink_clustering_enable \
        -repair_clock_nets
    set_propagated_clock [all_clocks]
    detailed_placement
    estimate_parasitics -placement
    repair_timing -setup
    repair_timing -hold -hold_margin 0.06
    detailed_placement
    check_placement -verbose
    report_cts

    # 5. Global Routing + Post-GRT Electrical/Timing Repair + Detailed Routing
    remove_empty_constant_nets
    global_route -guide_file global.guide -congestion_report_file congestion.rpt -verbose
    estimate_parasitics -global_routing
    repair_design -slew_margin 15 -cap_margin 25
    repair_timing -setup -hold -hold_margin 0.06
    detailed_placement
    check_placement -verbose
    remove_empty_constant_nets
    global_route -guide_file global.guide -congestion_report_file congestion.rpt -verbose
    detailed_route -output_drc drc.rpt -output_maze maze.log -verbose 1

    write_db route.odb
    write_def route.def

    # 6. Post-Route Verification, OpenRCX SPEF Extraction, and OpenSTA Signoff
    set routed [design_is_routed -verbose]
    puts "design_is_routed=$routed"
    if {!$routed} {
        error "Design routing incomplete"
    }
    check_placement -verbose
    define_process_corner -ext_model_index 0 typical
    extract_parasitics -ext_model_file /p/rcx_patterns.rules
    write_spef route.spef
    read_spef route.spef
    report_parasitic_annotation -report_unannotated > annotation.rpt

    write_verilog gates.v

    report_design_area
    report_clock_skew -setup -digits 4
    report_clock_skew -hold  -digits 4
    puts "=== REGISTER_PATHS_FMAX ==="
    report_clock_min_period
    puts "=== INCLUDING_PORTS_FMAX ==="
    report_clock_min_period -include_port_paths
    puts "=== END_FMAX ==="

    check_setup -verbose
    report_checks -path_delay min_max -fields {slew cap fanout} -digits 4 > extract.timing
    report_check_types -violators -max_slew -max_capacitance -max_fanout > extract.limits
    report_worst_slack -max -digits 4
    report_worst_slack -min -digits 4
    report_tns -max
    report_tns -min

    check_antennas -report_file antenna.rpt
    foreach net {VDD VSS} {
        check_power_grid -net $net -error_file ${net}.rpt
    }
    exit
}

if {$stage in {power_mode1 power_mode0}} {
    read_db route.odb
    apply_constraints $period_ns 1
    read_spef route.spef
    set vcd_file [expr {$stage eq "power_mode1" ? "mode1_complex.vcd" : "mode0_real.vcd"}]
    read_vcd -scope tb_r3_pe/dut $vcd_file
    report_activity_annotation -report_unannotated
    report_power -digits 8
    exit
}

error "Unknown STAGE=$stage"
