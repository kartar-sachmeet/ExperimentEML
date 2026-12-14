# vivado -mode batch -source verify_vivado_uram.tcl (working directory may be arbitrary)
if {![string match "2025.2*" [version -short]]} {error "Vivado 2025.2 required"}
set here [file dirname [file normalize [info script]]]
set options {-sv}
if {[lsearch -exact $argv native] >= 0} {lappend options -define B2_NATIVE_URAM}
read_verilog {*}$options [list $here/eml_hbm2_pingpong_streamer.v $here/eml_b2_channel.v]
synth_design -mode out_of_context -top eml_b2_channel -part xcvu47p-fsvh2892-2L-e
set urams [get_cells -hier -filter {REF_NAME =~ URAM288*}]
if {[llength $urams] != 8} {error "Expected 8 UltraRAMs, found [llength $urams]"}
if {[llength [get_cells -quiet -hier -filter {REF_NAME =~ DSP48*}]]} {error "Inferred a DSP"}
foreach ram $urams {
    set a [get_property OREG_A $ram]
    set b [get_property OREG_B $ram]
    if {$a ne "TRUE" && $b ne "TRUE"} {error "$ram lacks an internal output register"}
}
puts "Verified UltraRAM primitives and internal output registers in Vivado 2025.2"
