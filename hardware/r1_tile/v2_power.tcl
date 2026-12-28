read_lef /platform/NangateOpenCellLibrary.tech.lef
read_lef /platform/NangateOpenCellLibrary.macro.mod.lef
read_liberty /work/cells.lib
read_verilog structural.v
link_design r1_array
if {![file exists gates.v]} {
    write_verilog gates.v
    exit
}
source constraints.tcl
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
read_vcd -scope tb/dut normalized.vcd
report_activity_annotation -report_unannotated
report_power -digits 8
