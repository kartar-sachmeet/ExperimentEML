read_lef /p/NangateOpenCellLibrary.tech.lef
read_lef /p/NangateOpenCellLibrary.macro.mod.lef
read_liberty /p/cells.lib
read_verilog structural.v
link_design $::env(TOP)
if {![file exists gates.v]} {
    write_verilog gates.v
    exit
}
create_clock -period 10 clk
set_input_delay 0.2 -clock clk [all_inputs -no_clock]
set_output_delay 0.2 -clock clk [all_outputs]
set_load 5 [all_outputs]
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
read_vcd -scope tb/dut normalized.vcd
report_activity_annotation -report_unannotated
report_power -digits 8
