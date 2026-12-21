# Export the design actually checked at global route, including clock buffers.
read_liberty $::env(TILE_LIB)
read_db $::env(TILE_DIR)/global.odb
write_verilog gates.v
set block [ord::get_db_block]
set out [open pins.txt w]
foreach port [$block getBTerms] {
    if {[$port getSigType] ni {POWER GROUND}} {puts $out [$port getName]}
}
foreach inst [$block getInsts] {
    foreach term [$inst getITerms] {
        set pin [$term getMTerm]
        if {[$pin getSigType] ni {POWER GROUND}} {
            puts $out "[$inst getName]/[$pin getName]"
        }
    }
}
close $out
