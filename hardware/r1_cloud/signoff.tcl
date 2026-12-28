# Batch entrypoint for direct32_signoff.py. Reuse the existing global gates.
# An active path with the same budget can still be a replacement DPO.
# Join exception positions from this run only. Ignore non-R1 rows such
# as the SmartConnect pin-to-cell replacement rules.
proc verify_payload_dpo {out} {
    set positions {}
    set f [open $out/exceptions.rpt]
    while {[gets $f line]>=0} {
        if {![regexp {^(\d+) +Max Delay Datapath Only +max_dpo=([\d.]+) +- +\d+ pins +\d+ pins +(\d+) +} $line -> pos budget width]} continue
        if {($budget==4 && $width in {65 515 2}) ||
            ($budget==10 && $width in {32 45 577 38}) ||
            ($budget==2.222 && $width==259)} {dict set positions $pos 1}
    }
    close $f
    if {[dict size $positions]!=71} {error "expected 71 payload DPOs"}
    set f [open $out/ignored.rpt]
    set overrides 0
    set header 0
    while {[gets $f line]>=0} {
        if {[regexp {^Position .*Status} $line]} {set header 1}
        if {[regexp {^(\d+) +} $line -> pos] && [dict exists $positions $pos]} {incr overrides}
    }
    close $f
    if {!$header || $overrides} {error "ignored report header=$header overridden DPOs=$overrides"}
}

proc log8_v2_inventory {out {want_pairs 16} {want_vectors 1}} {
    set pairs [get_cells -quiet -hierarchical -filter {NAME =~ *CL_DRAM_HBM_DMA_AXI_MSTR/* && REF_NAME =~ r1_log8_pair*}]
    set vectors [get_cells -quiet -hierarchical -filter {NAME =~ *CL_DRAM_HBM_DMA_AXI_MSTR/* && REF_NAME =~ r1_log8_vector*}]
    set fd [open $out/log8_v2.tsv {WRONLY CREAT EXCL}]
    puts $fd "pairs\t[llength $pairs]\tvectors\t[llength $vectors]"
    close $fd
    if {[llength $pairs]!=$want_pairs || [llength $vectors]!=$want_vectors} {
        error "expected $want_pairs K2 pairs and $want_vectors Log8 vector units"
    }
}

proc direct32_reports {out} {
    if {[lindex $::argv 4] eq "direct32_log8"} {
        set cores [get_cells -quiet -hierarchical -filter {NAME =~ *CL_DRAM_HBM_DMA_AXI_MSTR/* && REF_NAME =~ r1_log8_core*}]
        if {[llength $cores]!=16} {error "expected 16 Log8 cores"}
    }
    if {[lindex $::argv 4] eq "direct32_log8_v2"} {
        log8_v2_inventory $out
    }
    # B=2: two pair cores per bank and one vector unit per context.
    if {[lindex $::argv 4] eq "direct32_log8_v2_b2"} {
        log8_v2_inventory $out 32 2
    }
    # B=4: four pair cores per bank and one vector unit per context.
    if {[lindex $::argv 4] eq "direct32_log8_v2_b4"} {
        log8_v2_inventory $out 64 4
    }
    report_exceptions -ignored -file $out/ignored.rpt
    report_bus_skew -file $out/bus_skew.rpt
    set rule [get_drc_checks REQP-1773]
    if {[llength $rule]!=1 || ![get_property IS_ENABLED $rule]} {error "missing REQP-1773"}
    report_drc -name r1_ram -checks $rule -file $out/target_drc.rpt
    set hits [get_drc_violations -quiet -name r1_ram REQP-1773*]
    set fd [open $out/reqp.txt w]
    puts $fd [llength $hits]
    close $fd

    set memory [get_cells -hierarchical -filter {PRIMITIVE_SUBGROUP == LUTRAM && NAME =~ *gnuram_async_fifo.xpm_fifo_base_inst*}]
    set src [get_pins -of_objects $memory -filter {REF_PIN_NAME == CLK}]
    set dest [get_cells -hierarchical -filter {(NAME =~ WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR/* || NAME =~ WRAPPER/CL/CL_HBM/*native_r1*) && NAME =~ */gen_sdpram.xpm_memory_base_inst/*doutb_reg_reg* && IS_SEQUENTIAL}]
    set data [get_pins -of_objects $dest -filter {REF_PIN_NAME == D}]
    if {[llength $data]!=10785 || ![llength $src]} {error "unexpected FIFO pins"}
    set paths [get_timing_paths -from $src -to $data -delay_type max -max_paths 10785 -nworst 1]
    set f [open $out/payload.tsv {WRONLY CREAT EXCL}]
    set seen {}
    set bad 0
    foreach path $paths {
        set a [get_property STARTPOINT_PIN $path]
        set b [get_property ENDPOINT_PIN $path]
        set delay [get_property DATAPATH_DELAY $path]
        set req [get_property REQUIREMENT $path]
        set slack [get_property SLACK $path]
        puts $f [join [list $a $b $delay $req $slack] "\t"]
        dict set seen $b 1
        if {![string is double -strict $slack] || !($slack>=0 && $slack<1000)} {incr bad}
    }
    close $f
    ram_probe $out
    verify_payload_dpo $out
    if {$bad || [dict size $seen]!=10785} {error "missing or failing payload checks"}
    foreach port {28 29 30 31} {
        set block [get_pblocks r1_return_$port]
        if {[llength $block]!=1 || ![llength [get_cells -of_objects $block]]} {
            error "missing placement group $port"
        }
    }
    if {![llength [get_cells -hierarchical -filter {NAME =~ *CL_HBM/*main_guard/*}]]} {
        error "missing reset guard"
    }
}
set here [file dirname [info script]]
# Keep the four-argument Direct32 collector usable for archived commands.
if {[llength $argv] == 4} {lappend argv direct32}
if {[lrange $argv 2 3] ne {hbm32 direct32} ||
    [lindex $argv 4] ni {direct32 direct32_log8 direct32_log8_v2 direct32_log8_v2_b2 direct32_log8_v2_b4}} {error "unexpected signoff variant"}
source $here/ram_probe.tcl
source $here/audit.tcl
set fd [open $out/complete {WRONLY CREAT EXCL}]
puts $fd [lindex $argv 4]
close $fd
