# Run each variant in its own fresh copy. No project, checkpoint or shell inputs.
if {$argc != 1 || $argv ni {baseline candidate}} {error "expected baseline or candidate"}
if {[version -short] ne "2025.2"} {error "use Vivado 2025.2"}
set top r1_scratch_$argv
set part xcvu47p-fsvh2892-2-e
set_param general.maxThreads 2
file mkdir reports
set fd [open reports/run.txt {WRONLY CREAT EXCL}]
puts $fd [list [version -short] $part $top]
close $fd
set_part $part
set_property XPM_LIBRARIES XPM_MEMORY [current_project]
read_verilog -sv $top.sv
set fd [open reports/core.xdc {WRONLY CREAT EXCL}]
puts $fd {create_clock -name core -period 10.000 [get_ports clk]}
close $fd
read_xdc reports/core.xdc
synth_design -mode out_of_context -part $part -top $top -keep_equivalent_registers
write_checkpoint reports/synth.dcp
write_verilog -mode funcsim reports/funcsim.v
report_utilization -file reports/utilization.rpt
report_timing_summary -delay_type min_max -report_unconstrained -file reports/timing.rpt
report_drc -file reports/drc.rpt
set rule [get_drc_checks REQP-1773]
if {[llength $rule]!=1 || ![get_property IS_ENABLED $rule]} {error "missing or disabled rule"}
report_drc -name scratch -checks $rule -file reports/target_drc.rpt
set hits [get_drc_violations -quiet -name scratch REQP-1773*]
set cells [get_cells -hier -filter {REF_NAME =~ RAMB*}]
set fd [open reports/ram.txt {WRONLY CREAT EXCL}]
puts $fd [list REQP-1773 [llength $hits] $hits]
set narrow 0
foreach c $cells {
    set wa [get_property WRITE_WIDTH_A $c]
    set wb [get_property WRITE_WIDTH_B $c]
    if {![string is integer -strict $wa] || ![string is integer -strict $wb]} {
        error "missing write width on $c"
    }
    if {max($wa,$wb)<=9 || ($wa>0 && $wa<=9) || ($wb>0 && $wb<=9)} {incr narrow}
    puts $fd [list CELL $c [get_property REF_NAME $c] $wa $wb \
        [get_property WRITE_MODE_A $c] [get_property WRITE_MODE_B $c]]
    foreach pin [get_pins -of_objects $c -filter {REF_PIN_NAME =~ WE* || REF_PIN_NAME =~ EN*}] {
        puts $fd [list PIN $pin [get_nets -of_objects $pin]]
    }
}
puts $fd [list complete [llength $cells] narrow $narrow]
close $fd
if {![llength $cells] || [llength [get_cells -hier -quiet -filter {IS_BLACKBOX == 1}]]} {
    error "missing BRAM or unresolved design"
}
if {$argv eq "candidate" && ($narrow || [llength $hits])} {
    error "narrow mapping or REQP-1773 remains"
}
