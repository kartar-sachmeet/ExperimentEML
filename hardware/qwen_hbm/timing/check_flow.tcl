# Offline command doubles only. No Vivado implementation or measured results.
set dir [file dirname [file normalize [info script]]]
cd [file normalize [file join $dir ../../..]]
source $dir/checks.tcl
set archive experiments/aws_f2_results/champion_n16
set power_fixture [read_report $archive/vu47p_power.rpt]
set timing_fixture [string map {
    {no_input_delay (109)} {no_input_delay (0)}
    {no_output_delay (98)} {no_output_delay (0)}
    {Timing constraints are not met.} {All user specified timing constraints are met.}
} [read_report $archive/vu47p_timing_summary.rpt]]
proc fixture {path data} {
    set f [open $path w]
    puts $f $data
    close $f
}
foreach cmd {set_part read_xdc create_pblock resize_pblock add_cells_to_pblock opt_design
             place_design phys_opt_design route_design write_checkpoint report_utilization
             report_high_fanout_nets report_timing} {
    proc $cmd args [format {lappend ::steps [list %s {*}$args]} $cmd]
}
proc read_verilog args {set ::inputs $args}
proc synth_design args {lappend ::steps $args}
proc get_ports args {return clk}
proc get_clocks args {return core_clk}
proc get_pblocks args {return bank_slr0}
proc all_registers {} {return registers}
proc get_timing_paths args {return [lindex $args 1]}
proc get_property {key path} {
    if {$::scenario eq "hold" && $path eq "min"} {return -1}
    return 0
}
proc get_cells args {
    switch -glob -- [lindex $args end] {
        *tile_bank* {if {$::scenario ne "missing"} {return core}}
        *DSP48* {
            if {$::scenario eq "dsp"} {return unexpected}
            if {$::mac} {return [lrepeat 32 dsp]}
        }
    }
    return {}
}
proc report_route_status args {
    fixture [lindex $args end] "# of routable nets: 1\n# of fully routed nets: 1\n# of nets with routing errors: 0"
}
proc report_timing_summary args {fixture [lindex $args end] $::timing_fixture}
proc read_saif args {set ::annotation $args}
proc report_power args {
    set data $::power_fixture
    if {$::scenario eq "annotated"} {
        set data [string map {--- test.saif { NA } { 1% }} $data]
    }
    fixture [lindex $args end] $data
}
proc expect_error {script pattern} {
    if {![catch {uplevel 1 $script} msg] || ![string match $pattern $msg]} {
        error "Expected $pattern, got $msg"
    }
}
proc run {name tile_flag mac_flag {activity 0} {queue_flag unset} {wide_flag unset}} {
    global env scenario inputs steps annotation dir
    set scenario $name
    set inputs {}
    set steps {}
    set annotation {}
    set env(QWEN_TILE) $tile_flag
    set env(QWEN_MAC) $mac_flag
    unset -nocomplain env(QWEN_QUEUE) env(QWEN_WIDE)
    if {$queue_flag ne "unset"} {set env(QWEN_QUEUE) $queue_flag}
    if {$wide_flag ne "unset"} {set env(QWEN_WIDE) $wide_flag}
    unset -nocomplain env(QWEN_SAIF) env(QWEN_STRIP_PATH)
    if {$activity} {
        set env(QWEN_SAIF) $env(QWEN_OUT_ROOT)/test.saif
        set env(QWEN_STRIP_PATH) tb/dut
    }
    uplevel #0 [list source $dir/signoff.tcl]
    if {$activity && $annotation ne [list -strip_path tb/dut $env(QWEN_SAIF)]} {error "Wrong SAIF arguments"}
    if {!$activity && $annotation ne {}} {error "Unexpected SAIF"}
}
foreach key {QWEN_HYBRID QF_CSA} {unset -nocomplain env($key)}
set env(QWEN_OUT_ROOT) [exec mktemp -d $dir/.mock.XXXXXXXX]
# Suppress all simulated metrics and success messages from signoff.
rename puts real_puts
proc puts args {if {[llength $args] > 1} {real_puts {*}$args}}
try {
    fixture $env(QWEN_OUT_ROOT)/test.saif "mock input"
    unset -nocomplain env(QWEN_FAST)
    unset -nocomplain env(QWEN_R1)
    run default 0 0
    set common [lindex $inputs end]
    set baseline $steps
    if {$inputs ne [list -sv $common] || [file tail $out] ne "routed" ||
        ![string match {*-top hbm_bank -max_dsp 0 *} $steps]} {error "Wrong default"}
    foreach {queued widened accelerated folder macros} {
        0 0 0 routed_tile       QWEN_TILE
        1 unset 0 routed_tile_queue {QWEN_TILE QWEN_QUEUE}
        1 1 0 routed_tile_wide  {QWEN_TILE QWEN_QUEUE QWEN_WIDE}
        1 0 1 routed_tile_queue_fast {QWEN_TILE QWEN_QUEUE QWEN_FAST}
        1 1 1 routed_tile_wide_fast {QWEN_TILE QWEN_QUEUE QWEN_WIDE QWEN_FAST}
    } {
        set env(QWEN_FAST) $accelerated
        run annotated 1 0 1 $queued $widened
        if {$inputs ne [list -sv -define $macros [concat $common hardware/qwen_hbm/tile_bank.sv]] ||
            $out ne [file join $env(QWEN_OUT_ROOT) $folder] ||
            [string map [list $folder routed] $steps] ne $baseline} {
            error "Unmatched flow for $folder"
        }
        expect_error {run missing 1 0 0 $queued $widened} {Missing synthesized*}
        expect_error {run dsp 1 0 0 $queued $widened} {Expected 0 DSPs}
        expect_error {run conflict 1 1 0 $queued $widened} {Select one*}
        foreach key {QWEN_HYBRID QF_CSA} {
            set env($key) 1
            expect_error {run conflict 1 0 0 $queued $widened} {Select one*}
            unset env($key)
        }
    }
    expect_error {run invalid 1 0 0 0} {QWEN_FAST requires*}
    unset env(QWEN_FAST)
    set env(QWEN_R1) 1
    expect_error {run invalid 1 0 0 1} {QWEN_R1 requires*}
    set env(QWEN_FAST) 1
    expect_error {run invalid 1 0 0 1 1} {QWEN_R1 requires*}
    run annotated 1 0 1 1 0
    if {[file tail $out] ne "routed_tile_queue_fast_r1" ||
        [lindex $inputs 2] ne {QWEN_TILE QWEN_QUEUE QWEN_FAST QWEN_R1}} {error "Wrong R1 variant"}
    unset env(QWEN_R1) env(QWEN_FAST)
    run mac 0 1
    if {[file tail $out] ne "routed_mac" || $expected_dsp != 32} {error "MAC regression"}
    expect_error {run invalid true 0} {Expected QWEN_TILE*}
    expect_error {run invalid 1 0 0 true} {Expected QWEN_QUEUE*}
    expect_error {run invalid 1 0 0 1 2} {Expected QWEN_WIDE*}
    expect_error {run invalid 0 0 0 1} {QWEN_QUEUE requires*}
    expect_error {run invalid 0 1 0 1 1} {QWEN_QUEUE requires*}
    expect_error {run invalid 1 0 0 0 1} {QWEN_WIDE requires*}
    expect_error {run hold 1 0} {Invalid or negative min slack}
    expect_error {run unmatched 1 0 1} {No confirmed SAIF*}
    expect_error {check_power [string map {{Internal nodes activity} missing} $power_fixture] 0} {*confidence*}
    expect_error {check_power [string map {routed synthesized} $power_fixture] 0} {Expected routed*}
    expect_error {check_power [string map {--- test.saif { NA } { 0% }} $power_fixture] 1} {No confirmed SAIF*}
    expect_error {check_route {# of routable nets: 2
# of fully routed nets: 1
# of nets with routing errors: 0}} {Incomplete*}
    expect_error {check_route {}} {Missing route*}
    expect_error {check_coverage [read_report $archive/vu47p_timing_summary.rpt]} {check_timing no_input_delay*}
} finally {
    file delete -force $env(QWEN_OUT_ROOT)
}
real_puts "Offline Tcl control-flow and report parser tests passed (mock Vivado)."
