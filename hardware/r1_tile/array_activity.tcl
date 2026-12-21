read_liberty $::env(TILE_LIB)
read_db route.odb
set dir $::env(PLATFORM)
source constraints.tcl
set_propagated_clock [all_clocks]
read_spef route.spef
report_parasitic_annotation -report_unannotated > $::env(WORK)/annotation.rpt
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
report_tns -max
report_tns -min
report_check_types -violators -max_slew -max_capacitance -max_fanout > limits.rpt
read_vcd -scope tb/dut $::env(TRACE)
report_activity_annotation -report_unannotated -report_annotated > $::env(WORK)/coverage.txt
report_power -digits 8
