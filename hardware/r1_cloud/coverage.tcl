# Read-only Direct32 coverage probe. Source on the reopened routed design.
# Emit limitations explicitly when a protected shell object is not visible.
apply {{dir} {
    set f [open [file join $dir coverage_objects.txt] {WRONLY CREAT EXCL}]
    foreach path {
        SL/UC_PCIE4_BRIDGE/inst/pcie4_ip_i/inst/bufg_gt_sysclk
        WRAPPER/RL/HOST_PCIE4C/inst/bufg_gt_sysclk
    } {
        set root [get_cells -quiet $path]
        puts $f [list ROOT $path [llength $root]]
        if {[llength $root] != 1} continue
        foreach pin [get_pins -of_objects $root] {
            set nets [get_nets -quiet -of_objects $pin]
            puts $f [list PIN $pin $nets [get_clocks -quiet -of_objects $pin]]
            foreach net $nets {
                puts $f [list NET $net [get_property TYPE $net] [get_pins -quiet -of_objects $net -filter {DIRECTION == OUT}]]
            }
        }
        set output [get_pins -quiet $path/O]
        foreach arcs {timing all} {
            if {[catch {all_fanout -from $output -flat -endpoints_only -trace_arcs $arcs} sinks]} {
                puts $f [list UNAVAILABLE $path $arcs $sinks]
                continue
            }
            puts $f [list FANS $path $arcs [llength $sinks]]
            foreach p $sinks {
                puts $f [list SINK $arcs $p [get_property -quiet REF_NAME [get_cells -quiet -of_objects $p]] [get_clocks -quiet -of_objects $p]]
            }
        }
    }
    close $f
}} $out
report_drc -name r1_coverage -checks [get_drc_checks {PDCN-1569 RTSTAT-10 REQP-1773 HDPRA-57}] -file $out/target_drc.rpt
apply {{dir} {
    set f [open [file join $dir violation_objects.txt] {WRONLY CREAT EXCL}]
    foreach rule {RTSTAT-10 PDCN-1569 REQP-1773 HDPRA-57} {
        set rows [get_drc_violations -quiet -name r1_coverage ${rule}*]
        puts $f [list COUNT $rule [llength $rows]]
        foreach row $rows {
            foreach n [get_nets -quiet -of_objects $row] {
                puts $f [list NET $row $n]
            }
            foreach c [get_cells -quiet -of_objects $row] {
                puts $f [list CELL $row $c [get_property REF_NAME $c]]
                if {$rule ne "PDCN-1569"} continue
                puts $f [list INIT $c [get_property INIT $c] [get_property BEL $c] [get_property LOC $c]]
                foreach p [get_pins -of_objects $c] {
                    puts $f [list LUTPIN $p [get_bel_pins -quiet -of_objects $p] [get_nets -quiet -of_objects $p]]
                }
            }
        }
    }
    close $f
}} $out
