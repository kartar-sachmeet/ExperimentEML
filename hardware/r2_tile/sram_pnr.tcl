# Restartable Nangate45 flow adapted from hardware/r1_tile/physical.tcl.
set stage $::env(STAGE)
set dir .
read_liberty /p/cells.lib
read_liberty /m/fakeram45_512x64.lib
if {$stage eq "floor"} {
    read_lef /p/NangateOpenCellLibrary.tech.lef
    read_lef /p/NangateOpenCellLibrary.macro.mod.lef
    read_lef /m/fakeram45_512x64.lef
    read_verilog structural.v
    link_design r2_tile_sram_top
    initialize_floorplan -die_area {0 0 1240 1240} -core_area {6 6 1234 1234} \
        -site FreePDK45_38x28_10R_NP_162NW_34O
    make_tracks
    set count 0
    foreach inst [[ord::get_db_block] getInsts] {
        if {![[$inst getMaster] isBlock]} continue
        set name [string map [list \\ ""] [$inst getName]]
        if {![regexp {banks\[([01])\].*slices\[([0-7])\]} $name -> b i]} {error $name}
        set x [expr {$b ? 1075 : 12}]
        set y [expr {28.0 + 148.4 * $i}]
        $inst setOrient [expr {$b ? "R0" : "MY"}]
        $inst setLocation [expr {int(round(2000 * $x))}] [expr {int(round(2000 * $y))}]
        $inst setPlacementStatus LOCKED
        incr count
    }
    if {$count!=16} {error "Found $count macros"}
    cut_rows -halo_width_x 8 -halo_width_y 10
    place_pins -hor_layers metal5 -ver_layers metal6
    write_db floor.odb
    exit
}
set prior [dict get {place floor cts place global cts route global extract route issue route overlap route} $stage]
read_db $prior.odb
# OpenSTA creates unused one_/zero_ supply nets inside hierarchical
# modules too. Also handle existing global-route checkpoints on restart.
if {$stage in {global route}} {
    set removed 0
    set block [ord::get_db_block]
    set empty_constants {}
    foreach net [$block getNets] {
        if {[$net getSigType] ni {GROUND POWER} || [$net isSpecial]} {continue}
        set name [$net getName]
        if {![regexp {(^|/)(zero_|one_)$} $name]} {continue}
        if {[llength [$net getITerms]] || [llength [$net getBTerms]] ||
            [llength [$net getSWires]] || [$net getWire] ne "NULL"} {
            error "Refusing to remove connected or wired constant net $name"
        }
        lappend empty_constants $net
    }
    foreach net $empty_constants {
        odb::dbNet_destroy $net
        incr removed
    }
    puts "Removed $removed empty constant nets"
}
create_clock -name core -period 10.0 [get_ports clk]
set_clock_uncertainty -setup 0.10 [get_clocks core]
set_clock_uncertainty -hold 0.03 [get_clocks core]
set data_in [all_inputs -no_clock]
set_input_delay -clock core -min 0.20 $data_in
set_input_delay -clock core -max 0.75 $data_in
set_output_delay -clock core -min -0.10 [all_outputs]
set_output_delay -clock core -max 0.75 [all_outputs]
set_input_transition 0.05 [all_inputs]
set_load 5 [all_outputs]
source /p/setRC.tcl
set_routing_layers -signal metal2-metal10 -clock metal4-metal10
set_global_routing_layer_adjustment metal2 0.50
set_global_routing_layer_adjustment metal3 0.40
set_global_routing_layer_adjustment metal4-metal10 0.25
if {$stage in {global route extract issue overlap}} {set_propagated_clock [all_clocks]}
if {$stage eq "place"} {
    add_global_connection -net VDD -pin_pattern {^VDD$} -power
    add_global_connection -net VSS -pin_pattern {^VSS$} -ground
    global_connect
    set_voltage_domain -name CORE -power VDD -ground VSS
    define_pdn_grid -name mesh -voltage_domains CORE -pins metal7
    add_pdn_stripe -grid mesh -layer metal1 -width 0.17 -followpins
    add_pdn_stripe -grid mesh -layer metal4 -width 0.48 -pitch 56 -offset 2
    add_pdn_stripe -grid mesh -layer metal7 -width 1.40 -pitch 30 -offset 2
    add_pdn_connect -grid mesh -layers {metal1 metal4}
    add_pdn_connect -grid mesh -layers {metal4 metal7}
    define_pdn_grid -macro -default -name banks -voltage_domains CORE -grid_over_pg_pins
    add_pdn_connect -grid banks -layers {metal4 metal7}
    pdngen
    set_placement_padding -global -left 2 -right 2
    global_placement -density 0.42 -routability_driven -timing_driven
    estimate_parasitics -placement
    repair_design -slew_margin 15 -cap_margin 15
    detailed_placement
    check_placement -verbose
    estimate_parasitics -placement
} elseif {$stage eq "cts"} {
    estimate_parasitics -placement
    clock_tree_synthesis -root_buf CLKBUF_X3 -buf_list {CLKBUF_X1 CLKBUF_X2 CLKBUF_X3} -sink_clustering_enable -repair_clock_nets
    set_propagated_clock [all_clocks]
    detailed_placement
    estimate_parasitics -placement
    repair_timing -setup
    repair_timing -hold -hold_margin 0.06
    detailed_placement
    check_placement -verbose
    estimate_parasitics -placement
    report_cts
} elseif {$stage eq "global"} {
    estimate_parasitics -placement
    repair_timing -hold -hold_margin 0.06
    detailed_placement
    check_placement -verbose
    global_route -guide_file $dir/global.guide -congestion_report_file $dir/congestion.rpt -verbose
    estimate_parasitics -global_routing
    repair_design -slew_margin 15 -cap_margin 25
    repair_timing -setup -hold -hold_margin 0.06
    detailed_placement
    check_placement -verbose
    global_route -guide_file $dir/global.guide -congestion_report_file $dir/congestion.rpt -verbose
    estimate_parasitics -global_routing
} elseif {$stage eq "route"} {
    detailed_route -output_drc $dir/drc.rpt -output_maze $dir/maze.log -verbose 1
} elseif {$stage in {issue overlap}} {
    read_spef route.spef
    read_vcd -scope tb/dut $stage.vcd
    report_activity_annotation -report_unannotated
    # This OpenSTA build supports -instances but lacks -hierarchy.
    report_power -digits 6
    set memories [get_cells -filter "ref_name == fakeram45_512x64" *]
    if {[llength $memories]!=16} {error "Macro count changed"}
    report_power -instances $memories -digits 8 > $stage.macros
    exit
} elseif {$stage eq "extract"} {
    set routed [design_is_routed -verbose]
    puts "design_is_routed=$routed"
    if {!$routed} {error "Incomplete routing"}
    check_placement -verbose
    define_process_corner -ext_model_index 0 typical
    extract_parasitics -ext_model_file /p/rcx_patterns.rules
    write_spef $dir/route.spef
    read_spef $dir/route.spef
    report_parasitic_annotation -report_unannotated > $dir/annotation.rpt
    report_clock_skew -setup -digits 4
    report_clock_skew -hold -digits 4
    report_units
    puts "Register paths"
    report_clock_min_period
    puts "Including ports"
    report_clock_min_period -include_port_paths
    write_verilog gates.v
}
if {$stage ne "extract"} {
    write_db $dir/$stage.odb
    write_def $dir/$stage.def
}
report_design_area
if {$stage ne "route"} {
    check_setup -verbose
    report_checks -path_delay min_max -fields {slew cap fanout} -digits 4 > $dir/$stage.timing
    report_check_types -violators -max_slew -max_capacitance -max_fanout > $dir/$stage.limits
    report_worst_slack -max -digits 4
    report_worst_slack -min -digits 4
    report_tns -max
    report_tns -min
}
if {$stage eq "extract"} {
    check_antennas -report_file antenna.rpt
    foreach net {VDD VSS} {
        check_power_grid -net $net -error_file $net.rpt
    }
}
