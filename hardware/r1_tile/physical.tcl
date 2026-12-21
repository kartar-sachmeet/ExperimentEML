# Restart each milestone from its predecessor. All timing is single-corner.
set dir $::env(TILE_DIR)
set stage $::env(TILE_STAGE)
set prior [dict get {place runtime cts place global cts route global extract route power global activity global eco baseline/route} $stage]
read_liberty $::env(TILE_LIB)
read_db $dir/$prior.odb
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
create_clock -name core -period 5.0 [get_ports clk]
set_clock_uncertainty -setup 0.10 [get_clocks core]
set_clock_uncertainty -hold 0.03 [get_clocks core]
set data_in [all_inputs -no_clock]
set_input_delay -clock core -min 0.20 $data_in
set_input_delay -clock core -max 0.75 $data_in
set_output_delay -clock core -min -0.10 [all_outputs]
set_output_delay -clock core -max 0.75 [all_outputs]
set_input_transition 0.05 [all_inputs]
set_load 5 [all_outputs]
source $dir/setRC.tcl
set_routing_layers -signal metal2-metal10 -clock metal4-metal10
set_global_routing_layer_adjustment metal2-metal10 0.2
if {$stage in {global route extract power activity eco}} {set_propagated_clock [all_clocks]}
if {$stage eq "activity"} {
    estimate_parasitics -global_routing
    read_vcd -scope tb/dut gate.vcd
    report_activity_annotation -report_unannotated -report_annotated > coverage.txt
    report_power -digits 8
    exit 0
}
if {$stage eq "eco"} {
    if {[file exists $dir/global.odb] || [file exists $dir/route.odb]} {
        error "Use a fresh ECO directory to preserve existing checkpoints"
    }
    source [file join [file dirname [info script]] eco.tcl]
    exit 0
}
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
    pdngen
    global_placement -density 0.65 -timing_driven -routability_driven
    estimate_parasitics -placement
    repair_design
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
    repair_timing -hold
    detailed_placement
    check_placement -verbose
    estimate_parasitics -placement
    report_cts
} elseif {$stage eq "global"} {
    estimate_parasitics -placement
    repair_timing -hold -hold_margin 0.03
    detailed_placement
    check_placement -verbose
    global_route -guide_file $dir/global.guide -congestion_report_file $dir/congestion.rpt -verbose
    estimate_parasitics -global_routing
} elseif {$stage eq "route"} {
    detailed_route -output_drc $dir/drc.rpt -output_maze $dir/maze.log -verbose 1
} elseif {$stage eq "power"} {
    estimate_parasitics -global_routing
} elseif {$stage eq "extract"} {
    puts "design_is_routed=[design_is_routed -verbose]"
    check_placement -verbose
    define_process_corner -ext_model_index 0 typical
    extract_parasitics -ext_model_file $dir/rcx_patterns.rules
    write_spef $dir/route.spef
    read_spef $dir/route.spef
    report_parasitic_annotation -report_unannotated > $dir/annotation.rpt
    report_clock_skew -setup -digits 4
    report_clock_skew -hold -digits 4
    report_units
}
if {$stage ni {extract power}} {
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
    if {$stage in {extract power}} {
        set_power_activity -input -activity 0.1 -duty 0.5
        set_power_activity -input_ports [get_ports rst] -activity 0 -duty 0
        report_power -digits 6
    }
}

if {$stage eq "extract"} {check_antennas -report_file $dir/antenna.rpt}
if {$stage in {extract power}} {
    foreach net {VDD VSS} {
        check_power_grid -net $net -error_file $dir/$net.rpt
    }
}
