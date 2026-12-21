# Re-extract the layout with the substrate taps present, in a separate directory.
set p $::env(SKY)
read_liberty $::env(LIB)
read_db $::env(ORIGINAL)/route.odb
set fd [open [file join [file dirname [info script]] sky.tcl]]
set flow [read $fd]
close $fd
set begin [string first "create_clock " $flow]
set end [string first "initialize_floorplan " $flow]
set check [string first {puts "routed=} $flow]
if {$begin<0 || $end<=$begin || $check<=$end} {error "missing constraints or checks"}
eval [string range $flow $begin [expr {$end-1}]]
source $p/setRC.tcl
set_propagated_clock [all_clocks]
eval [string range $flow $check end]
