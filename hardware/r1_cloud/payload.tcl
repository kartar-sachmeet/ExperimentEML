# Read-only path inventory for the verified Direct32 checkpoint.
# The source clocks are asynchronous. Ignored timing has no finite slack.
# Record raw data delay separately from the overridden XPM constraint.
apply {{dir} {
    set memory [get_cells -hierarchical -filter {PRIMITIVE_SUBGROUP == LUTRAM && NAME =~ *gnuram_async_fifo.xpm_fifo_base_inst*}]
    set src [get_pins -of_objects $memory -filter {REF_PIN_NAME == CLK}]
    set dest [get_cells -hierarchical -filter {(NAME =~ WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR/* || NAME =~ WRAPPER/CL/CL_HBM/*native_r1*) && NAME =~ */gen_sdpram.xpm_memory_base_inst/*doutb_reg_reg* && IS_SEQUENTIAL}]
    set data [get_pins -of_objects $dest -filter {REF_PIN_NAME == D}]
    if {[llength $data] != 10785 || ![llength $src]} {
        error "Unexpected FIFO selection [llength $src] -> [llength $data]"
    }
    foreach edge {max min} {
        set file [open [file join $dir payload_$edge.tsv] {WRONLY CREAT EXCL}]
        puts $file "start\tend\tdata_ns\tlogic_ns\tnet_ns"
        set paths [get_timing_paths -user_ignored -from $src -to $data -delay_type $edge -max_paths 10785 -nworst 1]
        set seen [dict create]
        foreach p $paths {
            set a [get_property STARTPOINT_PIN $p]
            set b [get_property ENDPOINT_PIN $p]
            set delay [get_property DATAPATH_DELAY $p]
            if {[string is double -strict $delay]} {dict set seen $b 1}
            puts $file [join [list $a $b $delay [get_property -quiet LOGIC_DELAY $p] [get_property -quiet NET_DELAY $p]] "\t"]
        }
        close $file
        puts "FIFO $edge [dict size $seen] distinct measured destinations"
        if {[dict size $seen] != 10785} {
            report_timing -user_ignored -from $src -to $data -delay_type $edge -max_paths 10 -file $dir/payload_$edge.rpt
        }
        set complete($edge) [dict size $seen]
    }
    if {$complete(max) != 10785 || $complete(min) != 10785} {error "Incomplete payload coverage"}
}} $out
