# Only the matched December 19 routed databases and their extracted reports.
switch -exact -- $::env(TILE_MODE) {
    int8-direct {
        set expected_count 60
        set hashes {
            route.odb 16fad8269d141d6b0c31c70778cf179a14db3fce0dac3a2b1852a2a06da0f9c7
            route.spef cb2026e9bf8c0bea10b3f2642f52c03aa4ca7cbea2903e5620c654ad88ffeb76
            extract.limits cf35a9b6d70a363560fe3c939d0610d93152ec1a0b223091b6e195d4218f553a
            extract.timing ad88ce71e2a9fa3188ddca7268e98521a22e23740dc2957dca50fd3907d97502
        }
    }
    bf16-direct {
        set expected_count 52
        set hashes {
            route.odb b95d68fcb33e869635dc8717b0e7475087c8bdb963c127c27efb226c37d0f5db
            route.spef a247cc5d048ed82d7be5045e0ff63e0403eb88b7792e3cb3d9602c8be5bcc373
            extract.limits de2fe98856d7dd5017c922c2357e5de2546d632c94066b9533c0704e3219a6aa
            extract.timing 5a86a84c3bfc380e9132f2d786815c60acecaa87e3dcad94e9b66f8eb418d000
        }
    }
    default {error "Unreviewed matched mode"}
}
foreach {file digest} $hashes {
    if {[lindex [exec sha256sum $dir/baseline/$file] 0] ne $digest} {
        error "Unreviewed $::env(TILE_MODE) $file"
    }
}

# INT8 _12063_/ZN appears in both sections. Select by capacitance only,
# then ensure every slew failure is covered by the same output swap.
set section ""
set slew {}
set f [open $dir/baseline/extract.limits]
while {[gets $f line] >= 0} {
    if {[string match "max *" $line]} {set section $line}
    if {![string match "*VIOLATED*" $line]} {continue}
    if {![regexp {^(.+)/(Z|ZN) +[0-9.]+ +([0-9.]+) +-[0-9.]+ +\(VIOLATED\)$} $line -> name pin cap]} {
        error "Unrecognized violation $line"
    }
    set name [string map [list {[} {\[} {]} {\]}] $name]
    if {$section eq "max slew"} {lappend slew $name; continue}
    if {$section ne "max capacitance" || [dict exists $changes $name]} {
        error "Unexpected $section violation $name"
    }
    set inst [$block findInst $name]
    if {$inst eq "NULL"} {error "Missing driver $name"}
    set master [[$inst getMaster] getName]
    set term [$inst findITerm $pin]
    if {$term eq "NULL" || [[$term getMTerm] getIoType] ne "OUTPUT"} {error "Unexpected output $name/$pin"}
    set net [$term getNet]
    if {$net eq "NULL" || [$net getSigType] ne "SIGNAL" || [$net isSpecial]} {
        error "Unexpected net $name"
    }
    if {$master eq "CLKBUF_X3" && [regexp {^hold[0-9]+$} $name]} {
        # Both families implement Z=A. Prefer X4 up to 232 fF to retain
        # data delay while leaving 10 fF below its 242.31 fF limit.
        set next [expr {$cap > 232.0 ? "BUF_X8" : "BUF_X4"}]
    } elseif {$master eq "BUF_X2"} {
        set next BUF_X4
    } elseif {[regexp {^(NAND[234]|AND2|INV|AOI211|AOI222|NOR3|OAI21|XOR2|BUF)_X1$} $master -> gate]} {
        set next ${gate}_X2
    } else {error "Unreviewed driver $name $master"}
    dict set changes $name [list $master $next]
}
close $f
foreach name $slew {
    if {![dict exists $changes $name]} {error "Uncovered slew $name"}
}
if {[dict size $changes] != $expected_count} {error "Unexpected matched driver count"}

# With the swaps above and the original SPEF these short paths lost
# margin. Slow only the small two-load data stages before the large nets.
if {$::env(TILE_MODE) eq "int8-direct"} {
    # weights[77], [78], [121] at 7.2, 12.4 and 13.6 ps respectively.
    set delay_stages {hold19671 hold19771 hold19163}
} else {
    # weights[135] at 5.3 ps. The next path, weights[139], has no
    # comparable two-load stage. Leave its single-load chain intact.
    set delay_stages {hold38660}
}
foreach name $delay_stages {
    set inst [$block findInst $name]
    set net [[$inst findITerm Z] getNet]
    if {[$net getSigType] ne "SIGNAL" || [$net isSpecial] ||
        [llength [$net getITerms]] != 3 || [llength [$net getBTerms]] ||
        [dict exists $changes $name]} {
        error "Unexpected hold stage $name"
    }
    dict set changes $name [list CLKBUF_X3 CLKBUF_X1]
}
