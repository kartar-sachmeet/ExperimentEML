# Only repair the reviewed Log8 array. Preserve the independent tile ECO.
set route_hash [lindex [exec sha256sum $dir/baseline/route.odb] 0]
if {$route_hash eq "83dd0ee20e74066caeb17f9a89cb25ab7a8d90028f621d0ab61234df9f433912"} {
    # Third pass. The two-load data buffer on weights[19] feeds every
    # path below 10 ps hold margin in the second extracted checkpoint.
    if {[lindex [exec sha256sum $dir/baseline/extract.timing] 0] ne
        "16ddbe2e7b3d988a67bbfbad9c3e08cc6ddfaef026f3eca250d26e232b144920" ||
        [file size $dir/baseline/extract.limits] != 0} {
        error "Unreviewed second-pass timing or electrical results"
    }
    set net [[[$block findInst hold17972] findITerm Z] getNet]
    if {[$net getSigType] ne "SIGNAL" || [$net isSpecial] ||
        [llength [$net getITerms]] != 3 || [llength [$net getBTerms]]} {
        error "Unexpected hold17972 data net"
    }
    dict set changes hold17972 [list CLKBUF_X3 CLKBUF_X1]
    return
}
if {$route_hash eq "8a1296afa98999cef70d9f02a5a2b87a7d6e55a9f4be035fa0af64bfcf53b8a4"} {
    # Second pass. The X8 data buffer on weights[20] missed hold by
    # 2.6 ps. Its measured 235.20 fF load fits X4 (242.31 fF).
    foreach {file expected} {
        extract.limits 2f81ca7a5582c34de2778474114c3170767701b19e15b361c48ede3200f0e4b9
        extract.timing f4501ecab4f188dc4a227e6dcd92e43900fb3a2ae5a0facb2775cd62f50d38bd
    } {
        if {[lindex [exec sha256sum $dir/baseline/$file] 0] ne $expected} {
            error "Unreviewed Log8 first-pass $file"
        }
    }
    foreach {name pin from to} {
        hold17907 Z BUF_X8 BUF_X4
        _10706_ ZN NAND2_X1 NAND2_X2
    } {
        set net [[[$block findInst $name] findITerm $pin] getNet]
        if {[$net getSigType] ne "SIGNAL" || [$net isSpecial]} {error "Unexpected net $name"}
        dict set changes $name [list $from $to]
    }
    return
}
foreach {file expected} {
    extract.limits 94bd8e4585470bd2c00271fbb30f91cd8133aae9c1f7f56fa4ee5a64be1e2d93
    route.odb 5a8fd76462a8ba8b8e3e486c6f7af0d2d93dcc8863337d1be0e150599fc59f8a
} {
    if {[lindex [exec sha256sum $dir/baseline/$file] 0] ne $expected} {
        error "Unreviewed Log8 baseline $file"
    }
}
set f [open $dir/baseline/extract.limits]
while {[gets $f line] >= 0} {
    if {![regexp {^(.+)/(Z|ZN) +[0-9.]+ +([0-9.]+) +-[0-9.]+ +\(VIOLATED\)} $line -> name pin cap]} {continue}
    # STA reports unescaped generate indices, OpenDB stores escapes.
    set name [string map [list {[} {\[} {]} {\]}] $name]
    set inst [$block findInst $name]
    if {$inst eq "NULL"} {error "Missing driver $name"}
    set master [[$inst getMaster] getName]
    set net [[$inst findITerm $pin] getNet]
    if {[$net getSigType] ne "SIGNAL" || [$net isSpecial]} {error "Unexpected net $name"}
    if {$master eq "CLKBUF_X3" && [string match hold* $name]} {
        # Data hold buffers. Both families implement Z=A. Leave margin
        # below BUF_X4's 242.31 fF limit after legalization and rerouting.
        set next [expr {$cap > 220.0 ? "BUF_X8" : "BUF_X4"}]
    } elseif {[regexp {^(NAND[234]|AND2|INV|OAI21|BUF)_X1$} $master -> gate]} {
        set next ${gate}_X2
    } else {error "Unexpected driver $name $master"}
    dict set changes $name [list $master $next]
}
close $f
if {[dict size $changes] != 49} {error "Expected 49 reviewed drivers"}
