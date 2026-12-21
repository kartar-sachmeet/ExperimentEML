# Standalone analysis on a disposable checkpoint. Never source into implementation.
# Run from the archived 20261220-payload-retry directory with a fresh output path.
# STRESS_ONLY is an artificial 2.222 ns limit, never an XPM qualification result.
foreach {input expected} {
    select.tcl f01939de927b406eb9f8ff25b0a6d967effc15aae1277b191123cb7be1071acd
    pairs.tsv a63eb7e2227538d74c9296ce328dbfa1bf6748af526d75ccbaae37f07a18a05f
} {
    if {[lindex [exec sha256sum $input] 0] ne $expected} {error "unexpected $input"}
}
if {[llength $argv] != 2} {error "expected checkpoint and report directory"}
lassign $argv dcp out
if {[file exists $out]} {error "provide fresh output directory"}
if {[lindex [exec sha256sum $dcp] 0] ne "e223fcd6600f6588f4c8cd8dd20c147fe5bd1fba5721d7d37c7de95ef42b1fe9"} {error "wrong routed checkpoint"}
file mkdir $out
open_checkpoint $dcp
set log [open $out/status.txt w]
proc note {args} {global log; puts $log $args; flush $log; puts $args}
proc measure {tag} {
    global src data pairs out
    set flags {}
    if {$tag eq "baseline"} {set flags {-user_ignored}}
    set paths [get_timing_paths {*}$flags -from $src -to $data -max_paths 10785 -nworst 1 -delay_type max]
    if {![llength $paths]} {note EMPTY $tag;return 0}
    set f [open $out/$tag.tsv w]
    puts $f "start\tend\tdelay\trequirement\tslack"
    set seen {}; set neg 0; set numeric 0; set mismatch 0
    foreach a [get_property STARTPOINT_PIN $paths] b [get_property ENDPOINT_PIN $paths] delay [get_property DATAPATH_DELAY $paths] req [get_property REQUIREMENT $paths] sl [get_property SLACK $paths] {
        if {![dict exists $pairs $b] || [dict get $pairs $b] ne $a} {incr mismatch}
        dict set seen $b 1
        set row [list $a $b $delay $req $sl]
        if {[string is double -strict $sl] && abs($sl)<1000} {
            incr numeric
            if {$sl<0} {incr neg}
        }
        puts $f [join $row "\t"]
    }
    close $f
    note $tag endpoints [dict size $seen] mismatch $mismatch numeric $numeric negative $neg
    return [expr {[dict size $seen]==10785 && !$mismatch && ($tag eq "baseline" || $numeric==10785)}]
}
proc inventory {tag} {
    global out
    if {[catch {report_exceptions -coverage -file $out/$tag.coverage} why]} {note report_error $why}
    if {[catch {report_exceptions -ignored -file $out/$tag.ignored} why]} {note report_error $why}
    if {[catch {report_timing_summary -delay_type min_max -max_paths 5 -file $out/$tag.timing} why]} {note report_error $why}
    if {[catch {report_bus_skew -file $out/$tag.skew} why]} {note report_error $why}
    if {[catch {write_xdc $out/$tag.xdc} why]} {note report_error $why}
}
proc unique_targets {autoNames explicitNames} {
    set all [lsort -unique [concat $autoNames $explicitNames]]
    if {[llength $all]!=[llength [lsort -unique $autoNames]]} {
        error "unexpected explicit target outside automatic set"
    }
    return $all
}
proc probe {} {
    global out pairs src data sources targets
    set pairs {}
    set f [open pairs.tsv]
    while {[gets $f line]>=0} {lassign [split $line "\t"] a b; dict set pairs $b $a}
    close $f
    if {[dict size $pairs]!=10785} {error manifest}
    set memory [get_cells -hierarchical -filter {PRIMITIVE_SUBGROUP == LUTRAM && NAME =~ *gnuram_async_fifo.xpm_fifo_base_inst*}]
    set src [get_pins -of_objects $memory -filter {REF_PIN_NAME == CLK}]
    set dest [get_cells -hierarchical -filter {(NAME =~ WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR/* || NAME =~ WRAPPER/CL/CL_HBM/*native_r1*) && NAME =~ */gen_sdpram.xpm_memory_base_inst/*doutb_reg_reg* && IS_SEQUENTIAL}]
    set data [get_pins -of_objects $dest -filter {REF_PIN_NAME == D}]
    if {[llength $data]!=10785 || ![measure baseline]} {error baseline}
    # The identical checkpoint baseline inventory is archived separately.
    current_instance WRAPPER/CL
    source select.tcl
    set autoNames [get_property NAME [lindex $targets 0]]
    set explicitNames [get_property NAME [lindex $targets 1]]
    set all [unique_targets $autoNames $explicitNames]
    note targets auto [llength $autoNames] explicit [llength $explicitNames] unique [llength $all]
    note selection [llength $sources] [llength $all]
    set f [open $out/selection.txt w]
    puts $f [join [get_property NAME $sources] "\n"]
    puts $f [join $all "\n"]
    close $f
    if {[llength $autoNames]!=29214 || [llength $sources]!=12756 || [llength $all]!=29214 || [llength $explicitNames]!=1629} {error membership}
    apply_bounds
}
proc apply_bounds {} {
    global sources targets out src data
    set ok 0
    if {[llength [info commands reset_path]]} {
        if {[catch {reset_path -from $sources -to $targets} msg]} {note reset_error $msg}
        current_instance
        set ok [measure restored]
        inventory restored
    }
    if {!$ok} {
        # Diagnostic stress bound only. Never save this branch or treat as original XPM.
        note STRESS_ONLY
        current_instance
        current_instance WRAPPER/CL
        set_max_delay -datapath_only -reset_path -from $sources -to $targets 2.222
        current_instance
        if {[catch {measure stress} ok]} {note failure $ok; set ok 0}
        inventory stress
    }
    if {!$ok} {error "no complete active max coverage"}
    if {[catch {report_timing -from $src -to $data -delay_type max -max_paths 50 -file $out/worst.rpt} why]} {note report_error $why}
    note REVIEW_REQUIRED
}
set failed [catch {probe} msg]
if {$failed} {note ERROR $msg $::errorInfo}
close $log
close_design
if {$failed} {error $msg}
