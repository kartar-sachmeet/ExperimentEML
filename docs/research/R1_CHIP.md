# R1 first silicon experiment · 20 December 2026

**Engineering preview, release on hold.** Both 1×1 variants fit a local SKY130HD trial with the same 161 × 111.52 µm outline and all 43 Tiny Tapeout signal rectangles. No reservation, publication, foundry approval or silicon measurements. [Archived measurements](R1_CHIP.json) distinguish the routed design from its well-tied stream.

## What to build

Keep the paired version as the research candidate. The same die lets us run the same real inputs through either lane using the same controller, interface, supply and clock. This reduces variation between samples and lets us test whether Log8 actually saves energy. The control exposed a small reversal in this experiment. Keep the smaller variant for comparing the cost of adding the reference and for fallback if the shuttle flow cannot close the larger layout.

| Local 1×1 trial | Log8 alone | Both lanes |
|---|---:|---:|
| Placed cell area before physical fill (µm²) | 4,457 | 9,932 |
| Core utilization | 29% | 65% |
| Setup / hold slack (ns) | +24.9798 / +0.1203 | +25.5027 / +0.1263 |
| VCD-annotated signal pins | 2,077 | 4,484 |
| Log8 estimate, pJ per 16-term dot | 279.14 | 417.57 |
| INT8 estimate, pJ per 16-term dot | — | 408.67 |

For this one 128-dot replay, paired Log8 costs 2.18% more than paired INT8. Adding the reference increases cell area by 123% and estimated Log8 energy by 49.6%. The latter includes the changed layout, control, multiplexers and an inactive lane whose clock still toggles. Neither figure isolates arithmetic alone. In an earlier auto-sized control, paired Log8 cost 409.01 versus 400.40 pJ. The [256-row Nangate45 study](R1_ARRAY_ACTIVITY.md) used parallel rows and weight reuse on another library and found a 7.47% Log8 advantage. These results give no universal ranking.

The gate traces use seed 417, the same uniform real operands pre-encoded separately, one reset and 128 × 38 cycles at 25 MHz. Each dot needs one start, 16 operand pairs, a status check and four result reads. Include reset in the 194.6 µs window. Unknowns at startup settle on reset. These estimates include only the wrapper, with zero-delay cell simulation, extracted interconnect, one typical corner at 1.8 V and 25 °C and assumed I/O loads. They omit glitch timing, host conversion, board and pad power. The test measures neither model quality nor tokens per second.

## Interface

[RTL](../../hardware/r1_chip/tt_um_r1_dot.sv) reuses the [Q14 lanes](../../hardware/r1_local/pe.sv) without PE_PIPE. The host drives the low nibble of uio_in and the data byte on ui_in. All bidirectional pins are inputs. An enabled rising edge executes the selected command. Reset is synchronous active-low and overrides disable. With ena low, state holds and output reads zero.

| Command | Action |
|---|---|
| 0 | Read 0xA0 plus mode bit 2, pending operand bit 1 and result ready bit 0 |
| 1 | Start fresh with ui_in bit 0 selecting Log8 (0) or INT8 (1) |
| 2 | Stage one x byte, replacing any pending operand |
| 3 | Consume x with the weight byte if active and loaded |
| 4–7 | Read the signed Q14 result least-significant byte first, zero until done |
| 8 | Read accepted pair count |
| 9–15 | Reserved, reads zero |

An unsupported INT8 start on the Log8-only build is ignored. Always check the mode and done flag before accepting a result. The [host decoder](../../hardware/r1_chip/host.py) rejects missing completion status, early reads, wrong modes and inconsistent repeated bytes. A board driver still needs to configure inputs and synchronize reads. No physical host has been exercised.

## Reproduce

Use the sky130hd platform from [ORFS 40ffad7](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/40ffad779b405bd9484821dd57b9134705bb8647/flow/platforms/sky130hd) including its sky130hs extraction rules symlink. Put def2stream.py, klayout_drc.py and klayout_lvs.py from the same flow/util revision in a local copy of that platform. Use [tt_block_1x1_pg.def](https://github.com/TinyTapeout/tt-support-tools/blob/a329b99ef7e38e8c7953c06e2a02fb94bf67dbdd/tech/sky130A/def/tt_block_1x1_pg.def) as 1x1.def there. Set SKY to that directory and W to a new scratch root containing r1-sky-proto as a link to SKY. Tools used were Yosys 0.69, OpenROAD dcf36133, Icarus 13, KLayout 0.30.12 batch and the KLayout 0.30.5 Python module.

```bash
python3 -m hardware.r1_chip.host --show-cycles
python3 -m pytest -q tests/test_r1_chip_host.py tests/test_r1_chip_replay.py
src=hardware/r1_chip
for variant in 0 1; do
  init="$W/r1sky2-$variant"
  out="$W/r1fit-$variant-1x1"
  # The auto-sized paired route had one antenna violation. Inspect the
  # result and stop for any other failure before reusing mapped.v.
  bash "$src/sky.sh" "$SKY" "$init" "$variant"
  python3 "$src/fit.py" "$SKY" "$SKY/1x1.def" "$init/mapped.v" "$out"
  python3 "$src/check.py" physical "$out"
  for mode in $(seq 0 "$variant"); do
    bash "$src/power.sh" "$SKY" "$out" "$mode" "$out-trace-$mode"
  done
  opt=()
  if [[ $variant == 0 ]]; then opt=(--log-only); fi
  python3 -m hardware.r1_chip.replay "${opt[@]}" --gates "$out/routed.v" "$out-trace-0/cells.v"
  # inspect.sh also runs the slower hierarchical FEOL checks.
  bash "$src/inspect.sh" "$SKY" "$out" "$(command -v python3)" "$W/r1-final-$variant-1x1"
  export ORIGINAL="$W/r1-final-$variant-1x1"
  export LIB="$SKY/lib/sky130_fd_sc_hd__tt_025C_1v80.lib"
  bash "$src/flat.sh" "$SKY" "$(command -v python3)" "$ORIGINAL"
  post=$(realpath "$src/postfill.tcl")
  (mkdir "$ORIGINAL/rc" && cd "$ORIGINAL/rc" && openroad -no_init -threads 2 -exit "$post" >post.log)
done
python3 -m hardware.r1_chip.results "$W"
```

## Evidence boundary and next gates

The 1×1 fits limit signals to met4 and use an experimental power mesh. They reuse the synthesized logic from the auto-sized experiment. A separate 1×2 trial also routed. The paired auto-sized route needed a diode at ui_in[6]. The fixed 1×1 pair passed its own antenna checks without that change. The earlier unfilled layouts failed LVS. Tying wells and substrate in remaining sites corrected the mismatch against the complete cell and top-level CDL. Confirm the foundry tap spacing rules before adoption. The default metal and grid checks and the expanded flat geometry deck with FEOL enabled reported zero violations for both well-tied layouts. The expanded hierarchical checks also reported zero violations for each final 1×1 layout. The earlier 126 Log8 and 254 paired violations belong to the unfilled 1×1 layouts. Re-extraction with well ties left both slack values unchanged and produced identical signal parasitics after dropping timestamps and filler names. The local decks and LVS equivalences are research checks.

OpenROAD skipped unsupported LEF58 enclosure rules. The unannotated drivers on the two 1×1 routes are unused high command bits, unused tie-high outputs and clock dummy-load outputs. The reports show no partially annotated drivers. Timing uses a 40 ns period, 0.25 ns uncertainty and explicit assumed min/max I/O delays. Recheck extraction under the final PDK, foundry corners, official shuttle pin and power rules, density and fill, timing and full precheck using the selected shuttle's pinned tools. Timings above do not constitute a guaranteed frequency. Test alternating batches against known answers and measure supply energy with an idle baseline before making a silicon comparison.
