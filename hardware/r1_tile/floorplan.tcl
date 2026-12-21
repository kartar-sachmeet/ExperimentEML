# Initial tile floorplan only. Run map.sh with output $TILE_DIR/map first.
set dir $::env(TILE_DIR)
set mode runtime
if {[info exists ::env(TILE_MODE)]} {set mode $::env(TILE_MODE)}
set top r1_tile
set expected_pins 113
if {[regexp {^(log8|int8|bf16)-(direct|pipe)$} $mode]} {
    set top r1_array
    set expected_pins [expr {[string match bf16-* $mode] ? 796 : 660}]
} elseif {$mode ni {runtime log8 int8 bf16 lse}} {
    error "Unknown tile mode $mode"
}
puts "Mapped netlist: $mode.v"
read_lef $dir/NangateOpenCellLibrary.tech.lef
read_lef $dir/NangateOpenCellLibrary.macro.mod.lef
read_liberty $::env(TILE_LIB)
# OpenSTA rejects signed declarations. This structural netlist has no arithmetic.
exec sed {s/^  \(wire\|output\|input\) signed /  \1 /} $dir/map/$mode.v > $dir/structural.v
read_verilog $dir/structural.v
link_design $top
initialize_floorplan -utilization 50 -aspect_ratio 1.0 -core_space 5 \
    -site FreePDK45_38x28_10R_NP_162NW_34O
make_tracks
place_pins -hor_layers metal3 -ver_layers metal2
report_design_area
set block [ord::get_db_block]
set rows [llength [$block getRows]]
set cells [llength [$block getInsts]]
set pins [llength [$block getBTerms]]
puts "rows=$rows cells=$cells pins=$pins"
if {$rows == 0 || $cells == 0 || $pins != $expected_pins} {error "Unexpected floorplan"}
foreach port [$block getBTerms] {
    if {![llength [$port getBPins]]} {error "Missing pin for [$port getName]"}
    foreach pin [$port getBPins] {
        if {[$pin getPlacementStatus] ni {PLACED FIRM LOCKED}} {error "Unplaced pin"}
    }
}
write_db $dir/runtime.odb
write_def $dir/runtime.def
