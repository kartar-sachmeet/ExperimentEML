# Invoke with tclsh after sourcing Vivado 2025.2 settings64.sh.
set here [file dirname [file normalize [info script]]]
set rtl hardware/eml_training/fused_lse_unit
set source [file normalize [file join $here ../.. $rtl]]
set work [file join $here results xsim]
file mkdir [file join $work $rtl]
cd $work
foreach rom [glob -directory $source *.hex] {file copy -force $rom $rtl}
file copy -force [file join $here results photo_lane.hex] .
set script [open run.tcl w]
puts $script {
    open_saif photo_lane.saif
    log_saif [get_objects -r /photo_lane_tb/dut/*]
    run all
    close_saif
    quit
}
close $script
exec xvlog -sv [file join $source eml_fused_signed4_lane.v] [file join $here photo_lane_tb.sv] 2>@1
exec xelab photo_lane_tb -debug all -s replay 2>@1
set result [exec xsim replay -tclbatch run.tcl 2>@1]
puts $result
if {![string match "*JEPA_PASS 720896*" $result] || [file size photo_lane.saif] == 0} {
    error "Replay or activity capture failed"
}
