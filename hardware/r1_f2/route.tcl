# Out-of-context timing experiment. This does not generate an AFI.
set part xcvu47p-fsvh2892-2L-e
set_param general.maxThreads 8
set files {}
set defs {}
set fd [open sources.txt r]
while {[gets $fd line] >= 0} {
    if {[string match "-D*" $line]} {
        lappend defs [string range $line 2 end]
    } else {
        lappend files $line
    }
}
close $fd
file mkdir reports
set_part $part
read_verilog -sv $files
set_property verilog_define $defs [current_fileset]
set constraints [open clock.xdc w]
puts $constraints {create_clock -name core -period 10.000 [get_ports clk]}
close $constraints
read_xdc clock.xdc
synth_design -mode out_of_context -top r1_f2_smoke -part $part -max_dsp 0 -flatten_hierarchy rebuilt
report_utilization -file reports/synth.rpt
write_checkpoint -force synth.dcp
opt_design
place_design
report_timing_summary -file reports/placed.rpt
phys_opt_design
route_design
report_route_status -file reports/route.rpt
report_utilization -file reports/util.rpt
report_timing_summary -report_unconstrained -file reports/timing.rpt
report_drc -file reports/drc.rpt
write_checkpoint -force routed.dcp
set dsp [llength [get_cells -quiet -hier -filter {REF_NAME =~ DSP48*}]]
set setup [get_property SLACK [get_timing_paths -delay_type max -max_paths 1]]
set hold [get_property SLACK [get_timing_paths -delay_type min -max_paths 1]]
puts "R1_RESULT setup=$setup hold=$hold dsp=$dsp"
if {$dsp || $setup < 0 || $hold < 0} {error "Failed timing or DSP gate"}
