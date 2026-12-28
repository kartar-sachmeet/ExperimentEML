# Decision 2A · Direct32 Log8 Q14

**Keep the Log8 candidate for lower traffic and smaller banks. Board release remains on hold.** The [8,192-target CPU study](R1_Q14_MODEL.md) motivates the format. Its +0.00077 nats/token versus BF16 and −0.05370 versus INT8-Q14 apply to the host graph with FP32 row scaling. The FPGA uses fixed-point scaling and the existing integer executor. Its two-decision fixture cannot establish those quality numbers.

[Measurements and hashes](R1_DIRECT32_LOG8.json) · [14-bit control](R1_DIRECT32.md) · [Original address map](R1_PACK32.md)

## Layout and arithmetic

The [packer](../../hardware/r1_f2/log8/pack32_log8.py) checks the pinned BF16 checkpoint and manifest, encodes 1,024 rows at a time with the Q14 model encoder, then checks every written group by readback. Wait for success and the final `log8.json` digest manifest. Use a fresh output directory. Each sparse port spans 169,027,168 bytes to preserve the original matrix offsets in DDR. Only populated group prefixes travel over HBM.

A wave contains up to 16 groups of 32 rows. For depth D, wave w and group g, start at local byte address `(matrix.offset + w * 16 * (64 + 28*D)) >> 3` on ports 2g and 2g+1. The physical window starts at `port << 29`. The first two paired words contain 32 signed little-endian Q18 log₂ row maxima in row order. An all-zero row uses scale one. Each subsequent 512-bit word holds 32 weights of the even column on the lower port and 32 of the following odd column on the upper port. The [bank](../../hardware/qwen_hbm/hbm_bank.sv) holds the pair for two cycles. The original DDR strides leave holes, and inactive tail ports issue no reads.

The [core](../../hardware/r1_f2/log8/core.sv) uses the existing vector LOG preload. Subtract each Q18 log magnitude from the vector peak, multiply the difference by eight and round 1 plus that value to nearest even. Clip to code 127 and zero values more than 16.75 octaves below peak. Each of 512 lanes instantiates [log8](../../hardware/r1_local/pe.sv) with the default accumulator. A bubble supplies zero and the first valid product clears the accumulator. The 8,960-term absolute bound is 146,800,640.

The drain adds the row and activation log peaks. For their sum S in Q18 units, the upper nine fractional bits select the Q15 mantissa of the existing exp2 table. A pipelined shift-add product multiplies its unsigned magnitude by the absolute Q14 dot. Shift by `floor(S / 2^18) + 3` to produce Q32.32, rounding right shifts half up on magnitude. Restore sign and flag overflow on saturation. This approximates the row scale. The encoded Q14 products and wrapping sum retain the ASIC arithmetic.

## Traffic and simulated clocks

| Quantity | Direct32 | Direct32 Log8 |
|---|---:|---:|
| Projection weights | 1,543,569,408 | 1,543,569,408 |
| Weight bytes plus 797,056 four-byte scales | 2,704,434,688 | 1,546,757,632 |
| Including a BF16 embedding for format comparison | 3,171,182,080 | 2,013,505,024 |
| 256-bit beats for two decisions | 169,027,168 | 96,672,352 |

The saving is **72,354,816 physical beats (42.8066%)**. The 14-bit layout packs eight 448-bit columns in seven paired words. Its average is 36.57 weights per 512 bits before headers. Log8 fits 64, giving 1.75× density. The embedding comparison adds 466,747,392 bytes. It excludes other constants, padding and KV state. The replay uses the original Q32.32 DDR fixture.

[Matched wave bench](../../hardware/r1_parallel/waves.cpp), with clocks from start through completion summed over all waves, excluding initial activation preload. The stalled case delays responses by 32 clocks and applies deterministic AR, R and sink backpressure.

| Input × output | 14-bit clocks | Log8 clocks | 14-bit stalled | Log8 stalled | 14-bit beats | Log8 beats |
|---|---:|---:|---:|---:|---:|---:|
| 1536 × 1536 | 6,633 | 6,648 | 8,755 | 7,905 | 129,216 | 73,920 |
| 1536 × 8960 | 39,542 | 39,632 | 52,114 | 47,014 | 753,760 | 431,200 |
| 8960 × 1536 | 30,072 | 30,078 | 36,761 | 31,770 | 752,832 | 430,272 |

The unstalled bank still issues one column per clock. Fewer transfers help when backpressure would otherwise starve it. Verilator checked ordered rows, wave reuse, port bounds and bursts. The [checker](../../hardware/r1_f2/log8/verify.py) compared all 24,064 checkpoint outputs against `r1_q14_kernel.cpp` plus the drain calculation. A second synthetic pass used unity combined scale, including both signs of zero. Icarus matched all 65,536 byte pairs and tested ties, bubbles, held output, saturation and signed 32-bit wrap.

## Two-decision replay

| Simulation | 14-bit vector control | Direct32 Log8 | Extra clocks |
|---|---:|---:|---:|
| System | 30,710,089 | 30,725,720 | 15,631 |
| ATG | 32,280,561 | 32,296,041 | 15,480 |

The control clocks are from the [19 December vector replay](R1_DIRECT32.md). On prompt ID 151646, the [independent reference](../../hardware/r1_f2/log8/reference.py) starts from BF16, calls the C++ kernel and uses the existing integer graph. The system matched all 56 layer hashes and both complete 151,936-entry logits hashes, selecting 692 then 151649. It wrote 7,168 KV beats and read 10,752. ATG rejected a ROM error at clock 11 and a weight error at 102,412. Both benches reached 32 simultaneous readers. Ports 0–15 delivered 3,107,636 beats each, 16–23 delivered 2,935,156 each and 24–31 delivered 2,933,616 each.

The inferred scratch and [wide behavioral XPM](../../hardware/r1_f2/log8/wide.sh) runs produced byte-identical system traces and identical validated system and ATG reports. The wide ATG build checks both tokens and traffic before asserting PASS. The original exploratory ATG run checked traffic in hardware and reported tokens for offline comparison. The [report checker](../../hardware/r1_f2/log8/report.py) enforces the same token and counter expectations for both.

## UltraScale+ synthesis

Yosys 0.62 with Slang mapped one complete two-port, 32-lane HBM bank including DMA and drain. Both runs used `synth_xilinx -family xcup -flatten -noiopad` with DSP inference enabled, followed by an assertion rejecting DSP48 cells. LUT totals sum LUT1 through LUT6. FF totals sum FDRE and FDSE. The JSON includes the other primitives separately.

| Bank | LUT | FF | DSP | URAM288 | SRL16E |
|---|---:|---:|---:|---:|---:|
| Direct32 | 33,815 | 9,433 | 0 | 10 | 3,106 |
| Direct32 Log8 | 8,924 | 4,535 | 0 | 10 | 49 |

Both mappings warned about resizing ten URAM byte-enable ports from eight to nine bits. Verify memory behavior and timing in Vivado. These counts cover one mapped bank only.

## Signoff and reproduction

The new layout reports `0x4c384431` at OCL 0x520 before and after converter release. The old host requires `0x44333231` and will reject it. The [Log8 loader](R1_DIRECT32_LOG8_V2.md#local-staging-and-board-checks) now supports both board revisions in local mock tests. The pinned local HDK overlay passed control and native mux simulation. The `direct32_log8` build forces vector preload, guarded cold restart and wide scratch. It reuses the [constraints and return Pblocks](../../hardware/r1_f2/direct_signoff.py), [Tcl collector](../../hardware/r1_cloud/signoff.tcl) and [audit](../../hardware/r1_cloud/direct32_signoff.py). Require the Log8 completion marker, 16 Log8 cores, 618 width-36 scratch blocks and every existing FIFO, reset/CDC, DRC, clock, skew, timing and DSP check. No new waiver. Vendor XPM, routed signoff, external cold supervision and board bandwidth remain unverified.

Run from the repository root with the pinned local inputs described in the control study. The local runs used the LibreLane 3.0.17 image for Verilator 5.044, Icarus and Yosys, with host GNU Make and G++ for generated C++. The commands assume those tools on PATH and the repository Python environment with offline model dependencies.

```bash
export OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1
m=hardware.r1_f2.log8
src=hardware/r1_f2/log8
python -m "$m.pack32_log8" "$model/model.safetensors" "$image/manifest.json" "$work/ports"
python -m "$m.reference" "$model" "$work/gold.json"
bash "$src/projections.sh" "$work/waves" "$work/ports" "$ports14"
python -m "$m.verify" "$work/ports" "$work/waves/log8.bin"
for v in direct32 log8; do bash "$src/map.sh" "$v" "$work/$v.json"; done
bash "$src/wide.sh" "$work/sys" "$work/ports" "$fixture/constants.bin" system
bash "$src/wide.sh" "$work/bus" "$work/ports" "$fixture/constants.bin" atg
python -m "$m.report" "$work/sys" "$work/gold.json" "$work/bus/atg.log"
R1_TEST_HDK="$hdk" python -m pytest -q tests/test_r1_direct32{_log8,_signoff,}.py
python -m hardware.r1_cloud.prepare "$fresh_hdk" direct32_log8
```

For a future licensed local audit use `python -m hardware.r1_cloud.direct32_signoff "$dcp" "$new_dir" --variant direct32_log8`. Require a matching checkpoint hash and PASS verdict. No Vivado, cloud or board run was performed for this candidate.
