# Fresh output directory only. Reuse the same clock and extraction script.
set p $::env(SKY)
read_liberty $::env(LIB)
read_db $::env(ORIGINAL)/route.odb
set fd [open [file join [file dirname [info script]] sky.tcl]]
set flow [read $fd]
close $fd
set begin [string first "create_clock " $flow]
set end [string first "initialize_floorplan " $flow]
set route [string first "detailed_route " $flow]
if {$begin<0 || $end<=$begin || $route<=$end} {error "missing constraints or routing"}
eval [string range $flow $begin [expr {$end-1}]]
source $p/setRC.tcl
set_propagated_clock [all_clocks]
set_routing_layers -signal met1-met5 -clock met3-met5
repair_antennas sky130_fd_sc_hd__diode_2 -iterations 2 -diode_only
global_connect
eval [string range $flow $route end]
