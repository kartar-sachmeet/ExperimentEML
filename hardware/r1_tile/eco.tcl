set block [ord::get_db_block]
set changes {}
if {[info exists ::env(TILE_MODE)] && $::env(TILE_MODE) eq "log8-direct"} {
    source [file join [file dirname [info script]] array_eco.tcl]
} elseif {[info exists ::env(TILE_MODE)] && $::env(TILE_MODE) eq "bf16-final"} {
    source [file join [file dirname [info script]] bf16_final.tcl]
} elseif {[info exists ::env(TILE_MODE)] && $::env(TILE_MODE) in {int8-direct bf16-direct}} {
    source [file join [file dirname [info script]] matched_eco.tcl]
} else {
    # Input is the routed baseline in a separate directory. Only these nine
    # measured max-cap failures are eligible for the one-step X1 -> X2 ECO.
    set targets {
        _26965_ NOR2 _27152_ NOR2 _27258_ AOI211 _29735_ NOR2
        _29927_ AOI21 _30240_ AOI21 _30271_ NOR2 _21343_ NOR2 _21779_ NOR2
    }
    set violations {}
    set f [open $dir/baseline/extract.limits]
    while {[gets $f line] >= 0} {
        if {[regexp {^(_[0-9]+_)/ZN .*\(VIOLATED\)} $line -> name]} {
            lappend violations $name
        }
    }
    close $f
    if {[lsort $violations] ne [lsort [dict keys $targets]]} {
        error "Unexpected baseline violations. Review the measured driver list."
    }
    dict for {name type} $targets {
        dict set changes $name [list ${type}_X1 ${type}_X2]
    }
}
global_route -start_incremental
proc placement_key {inst} {
    return [list [$inst getLocation] [$inst getOrient] [[$inst getMaster] getName]]
}
foreach inst [$block getInsts] {
    set old([$inst getName]) [placement_key $inst]
}
dict for {name change} $changes {
    lassign $change expected to
    set inst [$block findInst $name]
    set from [[$inst getMaster] getName]
    if {$from ne $expected} {error "Unexpected driver $name $from"}
    puts "CHANGE $name $from $to"
    replace_cell $name $to
    if {[[$inst getMaster] getName] ne $to} {error "Swap failed for $name"}
}
detailed_placement
check_placement -verbose
# Include neighbors moved by legalization. Retain all other wires as input
# to TritonRoute, which may also repair conflicts on surrounding nets.
set nets {}
foreach inst [$block getInsts] {
    if {$old([$inst getName]) eq [placement_key $inst]} {continue}
    puts "EDIT [$inst getName]"
    foreach term [$inst getITerms] {
        set net [$term getNet]
        if {$net ne "NULL" && [$net getSigType] eq "SIGNAL" && ![$net isSpecial]} {
            dict set nets [$net getName] $net
        }
    }
}
puts "AFFECTED [dict size $nets]"
dict for {name net} $nets {
    set wire [$net getWire]
    if {$wire ne "NULL"} {odb::dbWire_destroy $wire}
}
global_route -end_incremental -verbose
write_db $dir/global.odb
