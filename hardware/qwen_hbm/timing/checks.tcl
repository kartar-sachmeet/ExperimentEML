# Vivado 2025.2 English text reports. Fail closed on missing sections.
proc read_report {path} {
    set f [open $path r]
    set data [read $f]
    close $f
    return $data
}

proc check_route {data} {
    foreach key {routable fully_routed routing_errors} pattern {
        {# of routable nets} {# of fully routed nets} {# of nets with routing errors}
    } {
        if {![regexp -nocase [format {%s[. :\t]+([0-9,]+)} $pattern] $data _ count]} {
            error "Missing route field $pattern"
        }
        set nets($key) [string map {, ""} $count]
    }
    if {$nets(routable) == 0 || $nets(fully_routed) != $nets(routable) || $nets(routing_errors) != 0} {
        error "Incomplete or erroneous routing. See route.rpt"
    }
}

proc check_coverage {data} {
    foreach key {no_clock constant_clock pulse_width_clock unconstrained_internal_endpoints no_input_delay
                 no_output_delay multiple_clock generated_clocks loops partial_input_delay
                 partial_output_delay latch_loops} {
        if {![regexp [format {checking %s \(([0-9]+)\)} $key] $data _ count]} {
            error "Missing check_timing field $key"
        }
        if {$count != 0} {error "check_timing $key = $count"}
    }
    if {[string first "All user specified timing constraints are met." $data] < 0} {
        error "Timing summary does not confirm closure. Inspect setup, hold and pulse width."
    }
}

proc check_reports {out} {
    check_route [read_report $out/route.rpt]
    check_coverage [read_report $out/timing.rpt]
}

# Vivado English power summary and activity breakdown. A parsed estimate
# is never evidence that the workload or annotation coverage is adequate.
proc check_power {data saif} {
    if {![regexp -line {^\| Design State +: routed *$} $data] ||
        ![regexp -line {^\| core_clk +\| clk +\| +4(\.0+)? *\|} $data]} {
        error "Expected routed power at 4 ns on clk"
    }
    foreach row [split $data "\n"] {
        set fields [split $row |]
        if {[llength $fields] < 4} {continue}
        set key [string trim [lindex $fields 1]]
        set value($key) [string trim [lindex $fields 2]]
    }
    foreach key {{Total On-Chip Power (W)} {Dynamic (W)} {Device Static (W)}} {
        if {![info exists value($key)] || ![regexp {^[0-9]+(\.[0-9]+)?$} $value($key)]} {
            error "Missing or invalid power field $key"
        }
        puts "$key = $value($key)"
    }
    set exploratory [expr {!$saif}]
    foreach key {{Confidence Level} {Clock nodes activity} {I/O nodes activity} {Internal nodes activity}} {
        if {![info exists value($key)] || $value($key) ni {Low Medium High}} {
            error "Missing or unknown confidence for $key"
        }
        puts "$key = $value($key)"
        if {$value($key) ne "High"} {set exploratory 1}
    }
    set file $value(Simulation Activity File)
    set matched $value(Design Nets Matched)
    puts "Simulation activity file = $file, design nets matched = $matched"
    if {$saif} {
        if {$file in {{} --- NA} || ![regexp {^([0-9]+(\.[0-9]+)?) *%?$} [string map {, ""} $matched] _ n] || $n <= 0} {
            error "No confirmed SAIF matches. Check DUT scope and power.rpt"
        }
    } elseif {$file ne "---" || $matched ne "NA"} {
        error "Unexpected simulation activity in vectorless run"
    }
    if {$exploratory} {
        puts "WARNING: Exploratory power only. Review switching coverage before comparing designs."
    }
}
