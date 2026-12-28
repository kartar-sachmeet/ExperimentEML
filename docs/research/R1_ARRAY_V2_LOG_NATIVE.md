# Log8 array v2 on model traces

**Track B, S2 · 21 December 2026** · [Machine-readable results](R1_ARRAY_V2_LOG_NATIVE.json) · [V1 protocol](R1_ARRAY.md) · [Prior routed study](R1_ARRAY_ACTIVITY.md)

## Decision

**V2 misses both INT8 targets.** At cutoff 80, synthesis saves 7.168% area versus INT8 and costs 1.966% more area than v1. The requested area saving was 20–30%. The requested energy saving was at least 25%. All four designs fail pre-layout timing at 5 ns. These are single-corner synthesis estimates at an assumed activity rate. Keep v1 as the reference until buffered physical results and a larger quality evaluation justify a change.

| Design | Cell area µm² | Cells | Uniform pJ/dot | DeepSeek pJ/dot | Setup ns | Hold ns | Annotated pins per trace |
|---|---:|---:|---:|---:|---:|---:|---:|
| Log8 v1 | 519,066.814 | 266,126 | 71.938138 | 72.651663 | -5.1159 | -0.0443 | 977,339 |
| Log8 v2 | 529,270.042 | 294,305 | 72.230017 | 70.916921 | -8.1464 | -0.0443 | 1,055,908 |
| INT8 | 570,138.814 | 319,630 | 74.573704 | 69.763730 | -5.1021 | -0.0443 | 1,142,971 |
| BF16-input Q14 | 886,547.410 | 460,780 | 116.451959 | 117.695501 | -4.3303 | -0.0443 | 1,674,500 |

OpenROAD reported zero unannotated pins throughout. Negative energy changes below are savings. The skip counts cover the second matrix only.

| Trace | Gated / 131,072 products | Gated % | V2 vs INT8 | V2 vs v1 | V2 vs BF16-Q14 |
|---|---:|---:|---:|---:|---:|
| uniform | 6,096 | 4.650879 | -3.143% | +0.406% | -37.974% |
| real | 41,434 | 31.611633 | +1.653% | -2.388% | -39.745% |

The real tile rejects a larger share than the whole DeepSeek pilot. The full projection sweep at 80 raises loss on all three checkpoints. Cutoff 112 is a useful accuracy-preserving control. The hardware comparison uses a fixed cutoff of 80 selected as a mid-sweep design point before the quality sweep finished. Energy at the other cutoffs remains unmeasured.

The DeepSeek ranking changes because the power components move in opposite directions. Against INT8, v2 saves 3.762 mW of switching power and 0.677 mW of leakage but adds 6.845 mW of internal power. Against v1, sequential power drops from 61.748 to 57.875 mW while combinational power rises from 89.894 to 90.147 mW. These totals do not isolate the contribution of each RTL change.

## What changed in silicon

The [array](../../hardware/r1_tile/array_v2.sv) preserves 256 rows, 16 resident weights per row, one accepted scalar per clock and the original serialized reload protocol. Each row starts a new sum on the first accepted term, even when that term is zero. A stall advances neither the term counter nor the sum. A simultaneous capture and first term stores the previous vector and starts the new one.

The broadcast logic qualifies the activation and subtracts one from its seven-bit magnitude once. The [PE](../../hardware/r1_tile/pe_v2.sv) adds the weight magnitude minus one. An eighth carry bit rejects sums above 127 before the seven-bit cutoff comparison. Zero codes of either sign and rejected terms select fixed shift controls and zero magnitude. The subtotal registers hold on skips except for a required first-term clear. This is data gating. Flop clocks, the weight mux, comparator and shared control can still switch. A gated product count measures arithmetic eligibility, not circuit inactivity.

We used the narrow octave-bucket option. The large-product path covers octaves 0–7. The second path covers octaves 8 and up, where even the largest coefficient contributes at most 64 Q14 units. Over 16 terms the signed bounds are ±262144 and ±1024, so 20 and 12 bits suffice respectively. Only the selected subtotal updates. A 20-bit add combines them at capture and sign extension follows the output mux. The total absolute sum is bounded by 16 × 16384. A longer dot needs external reduction. The extra combine logic remains combinational between captures.

## Projection pilot

The [runner](../../hardware/r1_tile/cutoff.py) takes the first WikiText and first Python opening (indices 0 and 48) from the [pinned corpus](R1_Q14_MULTI_MODEL.md). The multi-model runner uses the model configuration BOS and 128 targets per opening. DeepSeek therefore starts with 151643, while the original DeepSeek study used tokenizer BOS 151646. Substituting 151646 reproduces both original token hashes. The 128 targets match, but the context and hence the losses can differ. SmolLM2 and Pythia match the original hashes directly. The JSON stores the exact token IDs and checkpoint SHA-256. This 256-target pilot is too small for a general accuracy claim. Compare rows within a model. Absolute PPL is sensitive to tokenization and the two openings.

Each run repeats teacher forcing from the embeddings through the vocabulary head with the same BF16-rounded parameters and eager FP32 model operations. Every Linear uses max-scaled Log8 and signed Q14 dots. The control uses the original packed AVX2 kernel. The [instrumented kernel](../../hardware/r1_tile/cutoff.cpp) reuses its coefficient lookup and counts every rejected byte pair before summation. In packed form zero has exponent 127 and is always rejected. For nonzero operands the predicate is strictly k > cutoff with k = (a & 127) + (w & 127) − 2. Products beyond 112 already truncate to zero, so 112 is lossless. Baseline counts explicit skips as zero. Each cutoff sees its own downstream activations. Counts include every row and vocabulary logit, exclude attention matrix products, and equal 256 times the sum of projection weight counts before gating. PPL is exp(mean next-token cross entropy).

| Model | Cutoff | NLL | Δ NLL | PPL | Δ PPL | Gated products | Gated % |
|---|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek | off | 6.06415161 | +0.00000000 | 430.157580 | +0.000000 | 0 | 0.000000 |
| DeepSeek | 112 | 6.06415161 | +0.00000000 | 430.157580 | +0.000000 | 13,295,523,128 | 3.364645 |
| DeepSeek | 96 | 6.10700017 | +0.04284856 | 448.989799 | +18.832219 | 35,588,883,740 | 9.006338 |
| DeepSeek | 88 | 6.21734162 | +0.15319002 | 501.368633 | +71.211053 | 56,499,124,103 | 14.298010 |
| DeepSeek | 80 | 6.34228603 | +0.27813442 | 568.093506 | +137.935927 | 87,295,115,359 | 22.091429 |
| DeepSeek | 72 | 6.22456843 | +0.16041682 | 505.005049 | +74.847469 | 125,876,678,754 | 31.855113 |
| DeepSeek | 64 | 6.15785020 | +0.09369859 | 472.411391 | +42.253811 | 178,953,253,216 | 45.286991 |
| DeepSeek | 56 | 7.04989173 | +0.98574012 | 1152.733926 | +722.576346 | 240,741,692,423 | 60.923547 |
| SmolLM2 | off | 3.11638873 | +0.00000000 | 22.564745 | +0.000000 | 0 | 0.000000 |
| SmolLM2 | 112 | 3.11638873 | +0.00000000 | 22.564745 | +0.000000 | 3,701,987,550 | 3.997385 |
| SmolLM2 | 96 | 3.14138852 | +0.02499979 | 23.135969 | +0.571224 | 10,000,254,947 | 10.798218 |
| SmolLM2 | 88 | 3.13271757 | +0.01632884 | 22.936226 | +0.371481 | 15,741,824,606 | 16.997932 |
| SmolLM2 | 80 | 3.19533081 | +0.07894208 | 24.418250 | +1.853505 | 23,833,983,573 | 25.735799 |
| SmolLM2 | 72 | 3.55313774 | +0.43674902 | 34.922724 | +12.357979 | 34,387,484,108 | 37.131409 |
| SmolLM2 | 64 | 4.41590197 | +1.29951324 | 82.756451 | +60.191706 | 46,932,368,952 | 50.677304 |
| SmolLM2 | 56 | 6.17892481 | +3.06253608 | 482.472925 | +459.908181 | 60,592,120,282 | 65.427025 |
| Pythia | off | 3.45120305 | +0.00000000 | 31.538312 | +0.000000 | 0 | 0.000000 |
| Pythia | 112 | 3.45120305 | +0.00000000 | 31.538312 | +0.000000 | 1,218,345,900 | 1.346294 |
| Pythia | 96 | 3.44721466 | -0.00398839 | 31.412775 | -0.125537 | 3,839,374,370 | 4.242576 |
| Pythia | 88 | 3.44897128 | -0.00223177 | 31.468004 | -0.070308 | 6,685,064,211 | 7.387113 |
| Pythia | 80 | 3.47896095 | +0.02775790 | 32.426012 | +0.887701 | 11,294,398,880 | 12.480509 |
| Pythia | 72 | 3.55828321 | +0.10708016 | 35.102881 | +3.564570 | 18,353,883,637 | 20.281363 |
| Pythia | 64 | 3.79543246 | +0.34422941 | 44.497475 | +12.959164 | 28,094,298,791 | 31.044692 |
| Pythia | 56 | 4.35763116 | +0.90642812 | 78.071975 | +46.533664 | 39,756,852,670 | 43.932019 |

Per-run denominators are DeepSeek 395,153,768,448, SmolLM2 92,610,232,320, Pythia 90,496,303,104.

## Hardware workloads and verification

The [fixture generator](../../hardware/r1_tile/v2_fixture.py) reuses seed 713 including the two special vectors. For the model fixture a pre-hook records the input to zero-based DeepSeek block 14's MLP down projection in the uncapped Log8 forward. Take the first 32 WikiText positions and weight rows 0–255 for warmup and 256–511 for measurement. Keep columns 0–15 after normalizing over all 8,960 columns of each vector or row. Appending a temporary unit lets the common encoder preserve those scales. All formats see identical floating values on this slice, including INT8 and bounded BF16-input Q14. This tests one heavy-tailed layer slice under a shared upstream trajectory. It does not measure a model-wide energy distribution or equal-accuracy inference.

The [PE test](../../hardware/r1_tile/pe_v2_tb.sv) and AVX2 test independently check every byte pair at all seven cutoffs. The existing array scoreboard bound to v2 passed 16,384 rows per fixture including stalls, output holds and reload. All four mapped designs separately checked 8,192 warmup and 8,192 measured rows per fixture, every valid cycle and group, and accepted inputs. The measured window starts at matrix replacement, then covers 256 load, 512 issue and 17 drain cycles with the sink ready. Each energy denominator is 8,192 completed length-16 dots.

## Power boundary

The [local flow](../../hardware/r1_tile/v2_power.sh) uses LibreLane 3.0.17, Yosys 0.62, the pinned Nangate45 typical Liberty and OpenROAD dcf36133. All four designs use hierarchical synthesis, the same ABC constraints and direct schedule. OpenROAD links and exports the full flat mapped netlist. Full flat Icarus elaboration was slow, so [Icarus evaluates all input combinations of each used combinational cell](../../hardware/r1_tile/v2_lut.py) from Yosys Liberty models. The [two-state simulator](../../hardware/r1_tile/v2_replay.cpp) topologically evaluates every mapped gate, simultaneously updates rising-edge DFF_X1 cells and dumps all signal pins with shared net identifiers. State initializes to zero before reset and warmup. Inputs settle at +200 ps, flops update at +2500 ps and the clock falls at +5000 ps. The simulation excludes hazards, delays and X propagation. The RTL tests run independently in Icarus.

The [power script](../../hardware/r1_tile/v2_power.tcl) uses the original I/O constraints through the 5 fF output load, an ideal 5 ns clock, and no placement, clock tree, routed capacitance or SPEF. The JSON gives internal, switching, leakage and total mW in that order. Multiply total mW by 3925 ns and divide by 8192 for pJ/dot. All costs include resident storage and replacement but exclude external traffic, encoding, scaling and cross-tile reduction. The prior 89.368 / 96.583 / 152.531 pJ figures include physical implementation and use a different simulation flow. They cannot serve as baselines here.

## Reproduce offline

Use the study's local CPU environment, pinned corpus, model directories and Git history. Run from the repository root with a writable scratch filesystem large enough for the traces. The machine used for this run had Transformers in the timing cache. Adapt that path for an environment with Transformers already installed.

```bash
set -e
source .venv/bin/activate
export PYTHONPATH=/tmp/r1-timing.DRR1XM/lib HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=""
export OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1
export MALLOC_ARENA_MAX=2 TOKENIZERS_PARALLELISM=false
work=$(mktemp -d)
python -m hardware.r1_tile.cutoff /tmp/r1-timing.DRR1XM/model "$work/197.json" 197
python -m hardware.r1_tile.cutoff /tmp/q14multi/SmolLM2-360M "$work/225.json" 225
python -m hardware.r1_tile.cutoff /tmp/q14multi/pythia-410m "$work/97.json" 97
python -m hardware.r1_tile.v2_fixture "$work"
bash hardware/r1_tile/v2_power.sh "$work"
python -m hardware.r1_tile.v2_report "$work" > "$work/results.json"
python -m pytest -q tests/test_r1_array_v2.py
```

The checked-in JSON retains digests of the generated byte fixtures, golden outputs, flat gates and normalized VCDs. Checkpoints, raw projection slices and large simulation files remain local.
