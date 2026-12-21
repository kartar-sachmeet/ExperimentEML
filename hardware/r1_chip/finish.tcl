# Tie wells and substrate in free single sites without moving logic.
read_db $::env(ORIGINAL)/route.odb
filler_placement sky130_fd_sc_hd__tapvpwrvgnd_1
global_connect
check_placement -verbose
check_power_grid -net VDD
check_power_grid -net VSS
write_db route.odb
write_def route.def
write_cdl -masters $::env(SKY)/cdl/sky130hd.cdl chip.cdl
