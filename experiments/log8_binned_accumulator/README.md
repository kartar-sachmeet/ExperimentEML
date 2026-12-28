# Grouping Log8 products before converting them back

**Result: rejected.** Summing products in 8 bins (one per 1/8-octave fraction) and applying the 8 constants once at the end removes the 8-entry table, but the extra accumulators cost far more than the table saves.

25 December 2026 · Nangate45, OpenROAD post-route, 200 MHz, 16 MACs/clock, 512 cycles of heavy-tailed stimulus. Gate-level output matches RTL, and RTL matches [model.py](model.py), for all six designs. 0 DRC violations, 0 unannotated pins.

| Design | Area (um2) | Fmax (MHz) | pJ/MAC |
|---|---:|---:|---:|
| 16 PEs, table + shift, 32-bit accumulator (current R2 PE) | 13,291 | 419.5 | 1.5458 |
| Same, 29-bit accumulator | 12,570 | 451.2 | 1.4768 |
| Same, 2 bins | 16,960 | 406.4 | 1.7558 |
| Same, 8 bins | 43,476 | 432.9 | 2.3764 |
| One 16-input adder tree, table + shift | 8,073 | 305.8 | 1.0266 |
| Same, 8 bins | 31,057 | 201.5 | 2.9323 |

RMS error of the dot product at depth 8,960, relative to its RMS value: 0.49% for table + shift, 0.05% for 8 bins. Log8 rounding of the inputs contributes 3.9%, so the gain does not matter.

## Limits

- Power uses zero-delay gate simulation, so glitch energy is missing. Adder trees may glitch more than single accumulators.
- The bin designs leave out the final merge hardware, which favours them. They still lose.
- The adder-tree rows are **not** a like-for-like replacement for the 16-PE rows: they read 16 weights and 16 activations per clock for one output, instead of 4 and 4 for 16 outputs.
- 29 bits is safe for Q14 sums up to depth 16,383. Other formats could narrow their accumulators too.

## Reproduce

From the repository root, with `W` an empty scratch directory (about 25 minutes):

```bash
mkdir -p $W/src && cp experiments/log8_binned_accumulator/* $W/src/
uv run --no-project --with numpy python experiments/log8_binned_accumulator/model.py $W/vec
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD:/repo:ro" -v "$W:/work" -w /work \
  -v "$HOME/.local/share/r1-array/20261219-eco3:/p:ro" --entrypoint bash \
  ghcr.io/librelane/librelane:3.0.17 /work/src/run.sh
```
