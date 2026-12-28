# Run on the builder on a reopened routed checkpoint, including failed routes.
set dcp [lindex $argv 0]
set out [lindex $argv 1]
file mkdir $out
open_checkpoint $dcp
report_route_status -file $out/route.rpt
report_timing_summary -delay_type min_max -report_unconstrained -max_paths 5 -file $out/timing.rpt
report_clocks -file $out/clocks.rpt
report_utilization -hierarchical -hierarchical_depth 5 -file $out/hierarchy.rpt
report_drc -file $out/drc.rpt
set divs [get_cells -quiet -hier -filter {REF_NAME == BUFGCE_DIV && NAME =~ *CL_DRAM_HBM_DMA_AXI_MSTR*}]
if {[llength $divs]==1} {
    set pin [get_pins -of_objects $divs -filter {REF_PIN_NAME == O}]
    set coreclock [get_clocks -of_objects $pin]
} elseif {[llength $divs]==0} {
    # Vivado can flatten the r1_shell slow input. Use the registered
    # clock in the pinned HDK, then check it against a core register.
    set coreclock [get_clocks -quiet clk_hbm_ref]
    set regs [get_cells -quiet -hier -filter {REF_NAME =~ FD* && NAME =~ *CL_DRAM_HBM_DMA_AXI_MSTR*}]
    set observed [get_clocks -of_objects [get_pins -of_objects $regs -filter {REF_PIN_NAME == C}]]
    if {[lsearch -exact $observed $coreclock] < 0} {error "reference clock not found on core registers"}
} else {error "multiple dividers in R1 hierarchy"}
if {[llength $coreclock]!=1} {error "missing or ambiguous R1 clock"}
set period [get_property PERIOD $coreclock]
set dsps [get_cells -quiet -hier -filter {REF_NAME =~ DSP48* && NAME =~ *CL_DRAM_HBM_DMA_AXI_MSTR*}]
set fd [open $out/core.txt w]
puts $fd "Clock $coreclock"
puts $fd "Period_ns $period"
puts $fd "R1_DSPs [llength $dsps]"
foreach check {setup hold} {
    set paths [get_timing_paths -$check -max_paths 1]
    if {[llength $paths]!=1} {error "no $check path"}
    puts $fd "$check [get_property SLACK $paths]"
}
close $fd
report_timing -from $coreclock -to $coreclock -max_paths 3 -file $out/core_timing.rpt
if {[lindex $argv 2] eq "hbm32"} {
    # Keep endpoint names and RAM pin connectivity for post-route review.
    check_timing -verbose -file $out/check.rpt
    report_exceptions -coverage -file $out/exceptions.rpt
    report_pulse_width -file $out/pulse.rpt
    set wea [open $out/wea.txt w]
    foreach cell [get_cells -hier -filter {REF_NAME == RAMB36E2 && NAME =~ *CL_DRAM_HBM_DMA_AXI_MSTR*}] {
        set nets {}
        foreach i {0 1 2 3} {
            set pin [get_pins [format {%s/WEA[%d]} $cell $i]]
            lappend nets [get_nets -of_objects $pin]
        }
        puts $wea [list $cell [get_property WRITE_WIDTH_A $cell] $nets]
    }
    close $wea
    report_cdc -details -file $out/cdc.rpt
    report_clock_interaction -file $out/interactions.rpt
    report_design_analysis -congestion -file $out/congestion.rpt
    set hbm [get_clocks -quiet clk_out1_clk_mmcm_hbm]
    set main [get_clocks -quiet clk_main_a0]
    if {[llength $main]!=1 || abs([get_property PERIOD $main]-4.0)>0.001} {
        error "expected 250 MHz main clock"
    }
    if {[llength $hbm]!=1 || abs([get_property PERIOD $hbm]-4.0)>0.001 ||
        abs($period-10.0)>0.001} {error "expected 100 MHz R1 and 250 MHz HBM"}
    if {[llength $dsps]} {error "unexpected R1 DSPs"}
    # Capture several endpoint families before rejecting a failed build.
    # The five worst global paths can all start at the same register.
    # Keep the unrestricted setup/hold checks below for inter-clock paths.
    foreach {domain clock} [list core $coreclock main $main hbm $hbm] {
        report_timing -delay_type max -from $clock -to $clock -nworst 1 \
            -max_paths 128 -file $out/${domain}_setup.rpt
        # Include incoming inter-clock paths as well. Increase the limit
        # until every failing endpoint fits, even on a badly failing route.
        set limit 2000
        while {[llength [get_timing_paths -delay_type max -to $clock \
                -slack_lesser_than 0.0 -nworst 1 -max_paths $limit]] >= $limit} {
            set limit [expr {2 * $limit}]
        }
        report_timing -delay_type max -to $clock \
            -slack_lesser_than 0.0 -nworst 1 -max_paths $limit \
            -file $out/${domain}_neg_setup.rpt
    }
    if {[lindex $argv 3] eq "direct32"} {direct32_reports $out}
    foreach check {setup hold} {
        if {[get_property SLACK [get_timing_paths -$check -max_paths 1]] < 0} {
            error "negative $check slack"
        }
    }
}
close_design
