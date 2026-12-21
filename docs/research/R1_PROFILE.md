# R1 critical path with 32 weight consumers

**Start with SwiGLU and activation encoding.** Together they take 32,321,760 clocks in the short executor. That is 63.2% of its measured time outside the banks. With 16 banks of 32 rows, leaving that executor unchanged gives a projected **58,906,441-clock minimum** for two decisions, at most **1.780×** the HBM32 replay at equal frequency under the assumptions below. A wider weight path alone leaves a serial arithmetic pipeline on the critical path.

## Evidence and scope

All counts cover BOS 151646 → 692 → 151649, 28 layers twice and two vocabulary heads. Each run accepts 169,027,168 packed 32-byte weight beats. These are simulated clocks. No device timing, sustained token rate, long-context performance or training result follows.

| Source | Configuration | Total | Bank states | Outside bank |
|---|---|---:|---:|---:|
| [Older base core](r1_local/inference.json) | Two banks, capped at two beats/clock | 151,235,569 | 88,135,865 | 63,099,704 |
| [Older short core](R1_LOCAL.md) | Same cap, paired logs and local add | 139,245,844 | 88,135,883 | 51,109,961 |
| [HBM32 ATG](r1_hbm32/atg.txt) | Two banks, 32 physical interfaces, **four** readers | 104,835,546 | unavailable | unavailable |
| Proposed direct readers | 16 banks, **32** readers, ordered output floor | 58,906,441 | 7,796,480 | 51,109,961 assumed |

The [HBM32 replay](R1_HBM32.md) saw at least two readers accept on 46,722,304 clocks. That counter excludes single-reader and empty clocks. It cannot measure bank residency. Its memory model supplies beats immediately after address acceptance and uses a separate constant/KV bridge. We use its total only as the numerator for speedups relative to HBM32. The opcode mix comes exclusively from the older [system simulator](../../hardware/r1_system/sim.cpp) via the [local collector](../../hardware/r1_local/report.py). Both older variants have the same saved layer and logit hashes. Neither the earlier [serial system](R1_SYSTEM.md) nor the isolated [executor tests](R1_EXEC.md) supply timings for the proposed design.

## Where the clocks go

The simulator samples the controller opcode once per clock before done. The following columns partition each **older short** total. ISSUE and RESPONSE are measured executor states 5 and 6. Pair wait is derived from states 72 and 73, with one pair per SwiGLU element and two per rotary element, five clocks waiting for the first log and one for the second. Counts agree with PRODUCT and PAIR_SECOND. Other includes both paired launches, RAM, ROM, bank, attention and control as applicable. An ISSUE can be a local add. Zero RESPONSE does not imply zero arithmetic.

| Opcode | Total | ISSUE | RESPONSE | Pair wait | Other |
|---|---:|---:|---:|---:|---:|
| IDLE | 1 | 0 | 0 | 0 | 1 |
| EMBED | 9,734 | 0 | 0 | 0 | 9,734 |
| NORM | 5,253,207 | 602,224 | 3,097,248 | 0 | 1,553,735 |
| Q | 5,450,246 | 172,032 | 516,096 | 0 | 4,762,118 |
| K | 1,768,782 | 100,352 | 516,096 | 0 | 1,152,334 |
| V | 1,768,791 | 100,352 | 516,096 | 0 | 1,152,343 |
| ROTQ | 3,881,674 | 258,048 | 1,032,192 | 1,032,192 | 1,559,242 |
| ROTK | 647,143 | 43,008 | 172,032 | 172,032 | 260,071 |
| STORE | 86,016 | 0 | 0 | 0 | 86,016 |
| FETCH | 72,612 | 0 | 0 | 0 | 72,612 |
| ATTN | 461,328 | 0 | 0 | 0 | 461,328 |
| O | 4,837,428 | 86,016 | 516,096 | 0 | 4,235,316 |
| ADD | 602,336 | 86,016 | 0 | 0 | 516,320 |
| POST | 5,253,215 | 602,224 | 3,097,248 | 0 | 1,553,743 |
| GATE | 23,227,601 | 86,016 | 516,096 | 0 | 22,625,489 |
| UP | 23,227,568 | 86,016 | 516,096 | 0 | 22,625,456 |
| SWIGLU | 20,070,624 | 2,007,040 | 9,031,680 | 3,010,560 | 6,021,344 |
| DOWN | 27,447,504 | 501,760 | 3,010,560 | 0 | 23,935,184 |
| RESID | 602,336 | 86,016 | 0 | 0 | 516,320 |
| FINAL_NORM | 187,614 | 21,508 | 110,616 | 0 | 55,490 |
| VOCAB | 13,478,466 | 3,072 | 18,432 | 0 | 13,456,962 |
| MAXIMUM | 911,616 | 0 | 0 | 0 | 911,616 |
| EMIT | 2 | 0 | 0 | 0 | 2 |

**Three disjoint buckets** reconcile to 139,245,844 clocks.

* Nonprojection opcodes, including IDLE, take 38,039,458.
* START_BANK and RUN_BANK (18 and 19) take 88,135,883. These states cover delivery, computation and retirement together. The older [fixed-bandwidth tile measurements](r1_parallel.json) weighted by command counts give 88,135,732, a 151-clock difference. Per-matrix bank times in the JSON are proxies. The simulator did not record a state-by-opcode cross-tab for these states.
* Projection commands spend another 13,070,503 outside those states. [r1_exec](../../hardware/r1_exec/r1_exec.sv) reads and log-encodes 1,020,928 activations. Each takes PRELOAD, READ_WAIT, ENCODE, ISSUE, six RESPONSE, ACT and ACT_SEND, totaling **12,251,136**. State counts 14–17 and projection RESPONSE confirm this. The remaining 819,367 cover six setup/completion clocks per matrix, seven per Q/K/V bias element and 14,187 extra ROM waits. Encoding is already included in the opcode table.

The base-to-short change saved 11,989,725 clocks overall, including 7,024,640 in SwiGLU. RESPONSE plus paired waits still occupy 26,881,368 short clocks. They overlap the categories above. A response often supplies the very next instruction, so treating all waits as removable gives an optimistic limit.

## Critical path and bounds

The [controller](../../hardware/r1_control/control.sv) waits for each command. Q/K/V share an input but execute in order. Attention precedes O, the first residual feeds POST, GATE and UP both feed SwiGLU, then DOWN feeds the residual for the next layer. The signed maximum fixes the next token. The bounds retain this serialization.

1. **Delivery.** Dividing accepted beats by 32 gives 5,282,099 clocks at peak. Each [32-row group](../../hardware/r1_parallel/bank.sv) needs two headers plus seven beats per eight columns on each of its two ports. With low banks active in each tail, the busiest reader needs 5,433,524 clocks.
2. **Issue.** Perfect packing gives 3,087,138,816 terms / 512 lanes = 6,029,568 clocks. For each invocation round rows up to whole 512-row waves. Q/O/DOWN need three waves each, K/V one each, GATE/UP 18 each and VOCAB 297. Across 56 layer executions and two vocabulary calls this makes 3,226 waves. Multiply waves by depth (8,960 for DOWN, otherwise 1,536) to get 6,202,368 clocks. This exceeds delivery even within each wave. Reads can overlap issue, so adding both costs would double count.
3. **Retirement.** In a wave each active [bank](../../hardware/qwen_hbm/hbm_bank.sv) computes one group. No result can retire before its last column. The single ordered sink writes one word per clock and the executor waits for completion before starting another wave. Add 1,594,112 output words for a 7,796,480-clock bank floor. Ignoring retirement would give 57,312,329 total. A separate scenario uses [four-bank independent tile timings](R1_PARALLEL.md) of 1,823 or 9,636 clocks per wave plus one clock per row beyond 128. It gives 59,484,727 total. That extrapolation assumes unchanged startup and no additional contention.
4. **Sensitivity.** Holding the older nonbank budget fixed, even instantaneous banks cap the HBM32 ratio at 2.051×. Dropping IDLE, STORE, FETCH, ATTN, EMIT and all 37,522 ROM waits beyond one per lookup while retaining ordered banks gives 58,248,960 clocks (1.800×). This optimistic sensitivity check removes real work. Actual stalls, clock changes and placement remain unknown.

### Modeled matrix commands

The proposed design keeps the measured nonprojection opcode totals above. For each matrix the model adds minimum setup, encoding and bias time to issue and ordered writes. The remaining 14,187 ROM clocks stay unassigned because the trace lacks a per-opcode ROM counter. Adding that residual to all 23 entries in `serial_floor_by_opcode` recovers the full modeled floor.

| Matrix | Waves | Outside bank minimum | Issue | Writes | Modeled total |
|---|---:|---:|---:|---:|---:|
| Q | 168 | 1,634,640 | 258,048 | 86,016 | 1,978,704 |
| K | 56 | 1,132,880 | 86,016 | 14,336 | 1,233,232 |
| V | 56 | 1,132,880 | 86,016 | 14,336 | 1,233,232 |
| O | 168 | 1,032,528 | 258,048 | 86,016 | 1,376,592 |
| GATE | 1,008 | 1,032,528 | 1,548,288 | 501,760 | 3,082,576 |
| UP | 1,008 | 1,032,528 | 1,548,288 | 501,760 | 3,082,576 |
| DOWN | 168 | 6,021,456 | 1,505,280 | 86,016 | 7,612,752 |
| VOCAB | 594 | 36,876 | 912,384 | 303,872 | 1,253,132 |

### Whole-job speedups

For a target costing C and ideal acceleration f, the modeled cycles are 58,906,441 − C + ceil(C / f). The following speedups divide **the modeled 16-bank floor** by that result. Each row is an independent experiment. Instant removes C entirely. The [JSON](r1_profile.json) also gives ratios against HBM32 and intermediate factors. These assume perfect scaling of the chosen work, including its control, with all other costs fixed.

| Target | Clocks | % of nonbank | 4× | 16× | Instant |
|---|---:|---:|---:|---:|---:|
| SwiGLU | 20,070,624 | 39.27 | 1.343× | 1.469× | 1.517× |
| Activation encoding | 12,251,136 | 23.97 | 1.185× | 1.242× | 1.263× |
| NORM + POST + FINAL_NORM | 10,694,036 | 20.92 | 1.158× | 1.205× | 1.222× |
| ROTQ + ROTK | 4,528,817 | 8.86 | 1.061× | 1.078× | 1.083× |
| All four above | 47,544,613 | 93.02 | 2.534× | 4.110× | 5.185× |
| MAXIMUM | 911,616 | 1.78 | 1.012× | 1.015× | 1.016× |
| ATTN | 461,328 | 0.90 | 1.006× | 1.007× | 1.008× |
| All arithmetic waits | 26,881,368 | 52.60 | 1.520× | 1.748× | 1.839× |

## CUDA-style optimization order

* Interleave independent SwiGLU elements to hide log/exp latency. Each of 501,760 elements currently costs 40 clocks plus four clocks per vector. Preserve the log → denominator → log → exp dependencies within an element. Fuse the rounded output with DOWN encoding if scratch bandwidth allows. DOWN encoding alone accounts for 6,021,120 clocks.
* Broadcast one encoded normalized vector across Q/K/V and another across GATE/UP. Avoiding the three duplicate passes per layer would save at most 3,096,576 clocks (1.055×), already inside the encoding target. Require correct activation tags and invalidation.
* Parallelize independent RMS peak and weight passes, then check reduction order and fixed-point overflow. Pair rotary lanes separated by 64. Verify unchanged layer hashes, logits and earliest-tie argmax. Attention has little leverage for this two-position case. Longer histories need their own profile.

## Reproduce locally

From the repository root, using only Python's standard library and the three archived inputs above, run the following. Omit the redirection line to check without rewriting the report.

```sh
python3 -B hardware/r1_parallel/profile.py > docs/research/r1_profile.json
python3 -B hardware/r1_parallel/profile.py --check
python3 -B -m unittest discover -s tests -p test_r1_profile.py
```
