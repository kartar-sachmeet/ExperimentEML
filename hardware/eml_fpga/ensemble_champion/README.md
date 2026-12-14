# Ensemble barrel SIMD EML core

The top-level RTL files link to the selected implementation in `refined/`. The core broadcasts a 27-bit instruction from a single 18,346-word program store. Each lane evaluates sixteen independent inputs in round-robin order. A gate writes its result fifteen clocks after the slot read. Consecutive instructions may reuse a destination immediately. The next read for the same context occurs on clock sixteen.

The slot file supports slots 0 through 335. Even and odd contexts use separate banks. Both operands come from the read bank while the other bank accepts a prior result. Each cell computes `exp(left) - ln(right)` with binary32 normal operands, shift-add interpolation and a table correction for curvature. Sticky flags report invalid logarithm arguments, overflow and underflow. A nonpositive or flushed-to-zero right operand uses a finite fallback of 2⁻²² and raises Gate‑0. RTX results can contain this fallback.

## Reproduce the measurements

Run the following at the repository root.

```sh
bash hardware/eml_fpga/ensemble_champion/verify.sh
```

The script regenerates tables, replays the rival implementations, checks the four-lane CXXRTL model and serial interface, synthesizes one, four and eight lanes for Xilinx, routes one and four lanes for ECP5, and verifies the packed bitstream. It writes the audit to `hardware/eml_fpga/debate/round2_gpt_champion_and_audit.json`. The two earlier single-lane retiming experiments are retained in `retiming/`.

The selected Xilinx mapping uses the same slot-bank RTL on both parities. One maps to block RAM and one to UltraRAM. The comparison mappings in the report use block RAM on both parities or UltraRAM on both parities. Whole-device forecasts use synthesis resource counts. The implemented ECP5 bitstream uses the ULX3S pin constraints and its 25 MHz board clock.

## Serial interface

Shift each 64-bit frame MSB first, then pulse latch. Hold shift and latch high and low for at least four board clocks per transition. Commands use bits 63 through 61 as their opcode. Issue commands while the core is idle.

| Opcode | Operation | Fields |
|---|---|---|
| 1 | Write instruction | PC in 41–27, destination in 26–18, left in 17–9, right in 8–0 |
| 2 | Write slot | Lane in 47–45, slot in 44–36, context in 35–32, binary32 word in 31–0 |
| 3 | Select read address | Same lane, slot and context as a write |
| 4 | Start | Program length in 14–0, from 1 through 18,346 |
| 5 | Capture readback | Shift out the next frame to read the word in 31–0 and sticky Gate‑0, overflow and underflow in bits 32, 33 and 34 |

The packed board implements one lane. The four-lane serial test also writes and reads slot 335 for all contexts and checks sticky Gate‑0.
