# Run at root after open_checkpoint. Never infer a mask from pin connectivity.
proc lut5_mask {value} {
    if {[regexp -nocase {^32'h([0-9a-f]{8})$} $value -> bits]} {
        return [format %08X [scan $bits %x]]
    }
    if {[regexp -nocase {^32'b([01]{32})$} $value -> bits]} {
        return [format %08X [scan $bits %b]]
    }
    error "missing or invalid LUT5 INIT <$value>"
}

proc lut5_netlist {text} {
    # Fail closed on ambiguous instance names, including repeated submodules.
    set masks {}
    foreach {match init name} [regexp -all -inline -nocase {\mLUT5\s*#\s*\(\s*\.INIT\s*\(\s*(32'[hb][[:alnum:]]+)\s*\)\s*\)\s*([^\s(]+)\s*\(} $text] {
        set name [string trimleft $name "\\"]
        if {[dict exists $masks $name]} {
            dict set masks $name ambiguous
        } else {
            dict set masks $name [lut5_mask $init]
        }
    }
    return $masks
}

proc ram_probe {dir} {
    set core WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR/core/atg/core/core
    if {[lindex $::argv 4] in {direct32_log8_v2_b2 direct32_log8_v2_b4}} {
        # r1_dual / r1_quad places one executor in each ctx generate block.
        set is_b4 [expr {[lindex $::argv 4] eq "direct32_log8_v2_b4"}]
        set ctx_list [expr {$is_b4 ? {0 1 2 3} : {0 1}}]
        set n_ctx [llength $ctx_list]
        set want_ultra [expr {$is_b4 ? {78 78 78 78} : {78 78}}]
        set want_zero [expr {$is_b4 ? {0 0 0 0} : {0 0}}]
        set want_wide [expr {$is_b4 ? {618 618 618 618} : {618 618}}]
        set narrow 0
        set counts {}
        set ultra_counts {}
        foreach c $ctx_list {
            set engine $core/ctx?$c?.engine
            incr narrow [llength [get_cells -quiet -hierarchical -filter \
                "REF_NAME == RAMB36E2 && NAME =~ $engine/ram_reg_* && WRITE_WIDTH_A == 1"]]
            lappend counts [llength [get_cells -quiet -hierarchical -filter \
                "REF_NAME == RAMB36E2 && NAME =~ $engine/scratch/* && WRITE_WIDTH_A == 36 && WRITE_WIDTH_B == 36"]]
            lappend ultra_counts [llength [get_cells -quiet -hierarchical -filter \
                "REF_NAME == URAM288 && NAME =~ $engine/scratch/*"]]
        }
        set f [open $dir/ram.tsv {WRONLY CREAT EXCL}]
        if {!$narrow && $ultra_counts eq $want_ultra && $counts eq $want_zero} {
            puts $f "contexts\t$n_ctx\tnarrow\t$narrow\tultra\t[join $ultra_counts \t]"
            close $f
            return
        }
        if {$is_b4} {
            puts $f "contexts\t4\tnarrow\t$narrow\tultra\t[join $ultra_counts \t]"
            close $f
            error "unexpected B=4 scratch geometry (expected ultra 78 78 78 78)"
        }
        puts $f "contexts\t$n_ctx\tnarrow\t$narrow\twide\t[join $counts \t]"
        close $f
        if {$narrow || $counts ne $want_wide} {error "unexpected B=$n_ctx scratch geometry"}
        return
    }
    set engine $core/engine
    set rams [get_cells -hierarchical -filter "REF_NAME == RAMB36E2 && NAME =~ $engine/ram_reg_* && WRITE_WIDTH_A == 1"]
    set wide [get_cells -quiet -hierarchical -filter "REF_NAME == RAMB36E2 && NAME =~ $engine/scratch/* && WRITE_WIDTH_A == 36 && WRITE_WIDTH_B == 36"]
    set f [open $dir/ram.tsv {WRONLY CREAT EXCL}]
    try {
        puts $f "narrow\t[llength $rams]\twide\t[llength $wide]"
        if {![llength $rams] && [llength $wide]==618} {return}
        if {[llength $rams]!=640 || [llength $wide]} {error "unexpected scratch geometry"}
        set masks {}
        foreach ram $rams {
            set wea {}
            foreach pin {ENARDEN WEA[0] WEA[1] WEA[2] WEA[3]} {
                set p [get_pins [format %s/%s $ram $pin]]
                set outputs [get_pins -leaf -of_objects [get_nets -segments -of_objects $p] -filter {DIRECTION == OUT}]
                set c [get_cells -of_objects $outputs]
                if {[llength $outputs]!=1 || [llength $c]!=1 || [get_property REF_NAME $c] ne "LUT5"} {
                    error "unresolved driver $p"
                }
                if {![dict exists $masks $c]} {
                    set init [get_property -quiet INIT $c]
                    if {$init eq ""} {
                        if {![info exists netlist]} {
                            write_verilog -mode funcsim -cell [get_cells $engine] $dir/engine.v
                            set v [open $dir/engine.v]
                            set netlist [lut5_netlist [read $v]]
                            close $v
                        }
                        if {[file dirname $c] ne $engine} {error "foreign LUT $c"}
                        set mask [dict get $netlist [file tail $c]]
                        if {$mask eq "ambiguous"} {error "ambiguous LUT $c"}
                    } else {
                        set mask [lut5_mask $init]
                    }
                    set inputs {}
                    foreach i {0 1 2 3 4} {
                        set net [get_nets -segments -top_net_of_hierarchical_group -of_objects [get_pins $c/I$i]]
                        if {[llength $net]!=1} {error "unresolved input $c/I$i"}
                        lappend inputs $net
                    }
                    dict set masks $c [list $mask $inputs]
                    puts $f "lut\t$c\t$mask\t[join $inputs \t]"
                }
                if {$pin ne "ENARDEN"} {lappend wea $c}
            }
            puts $f "wea\t$ram\t[join $wea \t]"
            # Same logical I0..I4 order and all 32 truth-table rows required.
            foreach c $wea {
                if {[dict get $masks $c] ne [dict get $masks [lindex $wea 0]]} {
                    error "WEA function or ordered input mismatch on $ram"
                }
            }
        }
        puts $f "complete\t[dict size $masks]"
    } finally {close $f}
}
