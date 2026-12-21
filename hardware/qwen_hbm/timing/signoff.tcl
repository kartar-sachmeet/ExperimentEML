# Non-project Vivado batch flow. Keep the repository root as the ROM search path.
set here [file dirname [file normalize [info script]]]
cd [file normalize [file join $here ../../..]]
proc flag {key} {
    if {![info exists ::env($key)]} {return 0}
    if {$::env($key) ni {0 1}} {error "Expected $key=0 or 1"}
    return $::env($key)
}
set mac [flag QWEN_MAC]
set tile [flag QWEN_TILE]
set queue [flag QWEN_QUEUE]
set wide [flag QWEN_WIDE]
set fast [flag QWEN_FAST]
set r1 [flag QWEN_R1]
if {$r1 && (!$fast || $wide)} {error "QWEN_R1 requires QWEN_FAST=1 and QWEN_WIDE=0"}
if {$fast && !$queue} {error "QWEN_FAST requires QWEN_QUEUE=1"}
if {$queue && !$tile} {error "QWEN_QUEUE requires QWEN_TILE=1"}
if {$wide && !$queue} {error "QWEN_WIDE requires QWEN_QUEUE=1"}
if {($tile && $mac) || [flag QWEN_HYBRID] || [flag QF_CSA]} {
    error "Select one bank (default, tile or MAC) without hybrid or CSA"
}
set saif [info exists ::env(QWEN_SAIF)]
if {$saif != [info exists ::env(QWEN_STRIP_PATH)]} {
    error "Supply QWEN_SAIF and QWEN_STRIP_PATH together"
}
if {$saif} {
    set activity [file normalize $::env(QWEN_SAIF)]
    set scope [string trim $::env(QWEN_STRIP_PATH)]
    if {$scope eq "" || ![file isfile $activity] || ![file readable $activity] || ![file size $activity]} {
        error "Expected readable, nonempty SAIF and DUT scope"
    }
}
set expected_dsp [expr {$mac ? 32 : 0}]
set root $here
if {[info exists ::env(QWEN_OUT_ROOT)]} {set root [file normalize $::env(QWEN_OUT_ROOT)]}
set folder routed
if {$mac} {set folder routed_mac}
if {$tile} {
    set folder routed_tile
    set defines [list QWEN_TILE]
    if {$queue} {
        set folder routed_tile_queue
        lappend defines QWEN_QUEUE
    }
    if {$wide} {
        set folder routed_tile_wide
        lappend defines QWEN_WIDE
    }
}
if {$fast} {
    append folder _fast
    lappend defines QWEN_FAST
}
if {$r1} {
    append folder _r1
    lappend defines QWEN_R1
}
set out [file join $root $folder]
file mkdir $out
set part xcvu47p-fsvh2892-2L-e
set_part $part
foreach rom {hardware/qwen_fixed/exp.hex hardware/qwen_fixed/log.hex hardware/qwen_stream/mantissa.hex} {
    if {![file readable $rom]} {error "Missing ROM $rom"}
}
set rtl [list hardware/eml_training/b2_claude_hbm_streamer/eml_hbm2_pingpong_streamer.v \
    hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/bank.sv hardware/qwen_hbm/hbm_bank.sv]
if {$tile} {
    if {![file readable hardware/qwen_hbm/exp36.hex]} {error "Missing tile ROM exp36.hex"}
    lappend rtl hardware/qwen_hbm/tile_bank.sv
    read_verilog -sv -define $defines $rtl
} elseif {$mac} {
    lappend rtl hardware/qwen_hbm/mac_bank.sv
    read_verilog -sv -define QWEN_MAC $rtl
} else {
    read_verilog -sv $rtl
}
set xdc [file join $here bank.xdc]
read_xdc $xdc
synth_design -mode out_of_context -part $part -top hbm_bank -max_dsp $expected_dsp -directive PerformanceOptimized
if {$tile && ![llength [get_cells -hier -quiet -filter {ORIG_REF_NAME == tile_bank || REF_NAME == tile_bank}]]} {
    error "Missing synthesized tile_bank hierarchy"
}
if {![llength [get_clocks -quiet core_clk]]} {read_xdc $xdc}
if {[llength [get_clocks]] != 1 || [llength [get_clocks -of_objects [get_ports clk]]] != 1} {
    error "Expected a single clock on clk"
}
create_pblock bank_slr0
resize_pblock [get_pblocks bank_slr0] -add {SLR0:SLR0}
add_cells_to_pblock [get_pblocks bank_slr0] -top
opt_design -directive Explore
place_design -directive ExtraTimingOpt
phys_opt_design -directive AggressiveExplore
route_design -directive Explore
phys_opt_design -hold_fix

write_checkpoint -force $out/routed.dcp
report_route_status -file $out/route.rpt
report_utilization -hierarchical -file $out/utilization.rpt
report_high_fanout_nets -max_nets 50 -file $out/fanout.rpt
report_timing_summary -delay_type min_max -report_unconstrained -max_paths 20 -file $out/timing.rpt
foreach kind {max min} {
    report_timing -delay_type $kind -max_paths 20 -path_type full_clock_expanded -file $out/$kind.rpt
    report_timing -delay_type $kind -from [all_registers] -to [all_registers] \
        -max_paths 20 -file $out/internal_$kind.rpt
}
set memories [open $out/uram.rpt w]
foreach u [get_cells -quiet -hier -filter {REF_NAME =~ URAM288*}] {
    puts $memories "$u OREG_A=[get_property OREG_A $u] OREG_B=[get_property OREG_B $u]"
}
close $memories

if {$saif} {
    puts "Applying $activity with DUT scope $scope"
    read_saif -strip_path $scope $activity
} else {
    puts "Vectorless power estimate. No simulation activity supplied."
}
report_power -file $out/power.rpt
source [file join $here checks.tcl]
check_power [read_report $out/power.rpt] $saif
check_reports $out
foreach kind {max min} {
    set path [get_timing_paths -delay_type $kind -max_paths 1]
    if {![llength $path]} {error "Missing $kind timing paths"}
    set slack [get_property SLACK $path]
    puts "$kind slack (ns) = $slack"
    if {![string is double -strict $slack] || !($slack >= 0 && $slack < Inf)} {
        error "Invalid or negative $kind slack"
    }
}
if {[llength [get_cells -hier -quiet -filter {REF_NAME =~ DSP48*}]] != $expected_dsp} {error "Expected $expected_dsp DSPs"}
puts "hbm_bank OOC timing checks passed. Review memory mapping and interface budgets."
