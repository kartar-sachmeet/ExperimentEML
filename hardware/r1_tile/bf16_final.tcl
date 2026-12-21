# Only the December 20 matched BF16 result with one max-cap violation.
if {$::env(TILE_MODE) ne "bf16-final" || [dict size $changes]} {
    error "Expected a standalone BF16 final ECO"
}
foreach {file digest} {
    route.odb 2f9cb272cb910afb2fce80d5ac5b2ff6158c9572973ef0daa132d48d3ebd53c3
    route.spef d423dac12108c24945890dfb5087346174cabaa28e3110d97cb64e1e7da28ae9
    extract.limits c6ec1edf45a2260931c56300f73bc05f37a7cc499b1be105e62da74c1c3ea265
    extract.timing 419e76e2455cba50dffe7dc6a6a7de55a8271f426e659dbd469fd7a5b867e7d4
} {
    if {[lindex [exec sha256sum $dir/baseline/$file] 0] ne $digest} {
        error "Unreviewed BF16 $file"
    }
}
# The pinned limits report identifies _08203_/ZN (14.39 fF vs 13.01).
# X2 has the same Liberty function and a 25.6348 fF limit.
set inst [$block findInst _08203_]
if {$inst eq "NULL" || [[$inst getMaster] getName] ne "AOI222_X1"} {
    error "Unexpected BF16 driver"
}
set term [$inst findITerm ZN]
if {$term eq "NULL" || [[$term getMTerm] getIoType] ne "OUTPUT"} {
    error "Unexpected BF16 output"
}
set net [$term getNet]
if {$net eq "NULL" || [$net getSigType] ne "SIGNAL" || [$net isSpecial]} {
    error "Unexpected BF16 signal"
}
dict set changes _08203_ {AOI222_X1 AOI222_X2}
