# Eight-way interleaved R1 SwiGLU

[The optional module](../../hardware/r1_parallel/swiglu.sv) schedules eight independent gate/up pairs through **one** existing [Qwen stream](../../hardware/qwen_stream/stream.sv). It accepts one vector of 8,960 Q32.32 pairs per launch. The pipeline issues one command per clock for 44,800 consecutive clocks. The gain comes from keeping the six-stage arithmetic pipeline occupied across independent elements.

## Schedule and arithmetic

Each batch visits lanes 0 through 7 in each pass. The next pass reads a lane eight clocks after the previous pass issued it. This leaves two clocks beyond the stream latency. The next batch starts immediately. The tail of the old batch only writes results while the new one starts reading inputs.

| Pass | Stream command | State retained per lane |
|---|---|---|
| 1 | LOG(G) | Gate log, gate sign and the pipelined argument for abs(G) |
| 2 | LOG(U) | XOR sign and sum of logs, including the argument for negative gates |
| 3 | EXP(argument) at 48 fractional bits | Denominator after checked addition of 1 shifted left by 48 |
| 4 | LOG(denominator) | Log in the stream's native Q32.32 convention |
| 5 | EXP(corrected numerator) | In-order Q32.32 write to G |

The [short scalar path](../../hardware/r1_exec/r1_exec.sv) uses −100,000,000 for a zero log. Both exponentials test the unadjusted code against −50,000,000 before conversion. The first adds 16 × 2¹⁸ to move from 32 to 48 fractional bits. The last subtracts the denominator log and adds back 16 × 2¹⁸. The module preserves the scalar sign rule and rejects 65-bit addition overflow or the excluded negative endpoint. The stream supplies the argument cutoff, interpolation, rounding, saturation and overflow indication through the existing [processing element](../../hardware/qwen_fixed/qf_pe.v).

## Parent contract

* `clk` samples on rising edges. Synchronous active-high `rst` flushes all tags and clears fault. Pulse `start` once when idle. Busy starts are ignored. A new start can be sampled with `done` high.
* `rd[14:0]` is relative to G. The first address is sampled on the edge following start. G is 0–8,959 and U is 8,960–17,919. The parent performs `rd_q <= rd` and `mem <= ram[rd_q]` each clock. The module captures `mem[63:0]` two edges after address capture and issues the registered operand one edge later. Reads outside the two input passes are ignored.
* The parent captures `we`, `wr[13:0]` and `wd[63:0]`, then commits the previous captured write one edge later. Only G is overwritten, in ascending order. The one-clock `done` pulse follows the final commit. Suppress pending parent writes on reset.
* There is no backpressure interface. The parent must sustain one read and one write per clock. A missing, unexpected or mistagged stream response, arithmetic overflow or invalid denominator addition makes `fault` sticky until reset. The offending write and later writes are suppressed. Prior writes may already have committed. Discard a partial result and restore inputs before retrying.

## Verification

The [test](../../tests/test_r1_swiglu.py) builds the repository's [integer CPU reference](../../experiments/eml_lm_scaling/qwen_integer.cc) with the same exp/log ROMs and calls `binary_op(..., 2)` with one thread. The [Verilator harness](../../hardware/r1_parallel/swiglu_test.cpp) feeds identical triples to the standalone parent model and to opcode 16 in the executor. Each run compares all G words with the CPU result and checks that U is unchanged.

The first vector repeats the [executor fixture](../../hardware/r1_exec/test.cpp) exactly. The second covers both signs, zero, one raw LSB, values around one, both sides of the magnitude-48 cutoff, large gates and seeded mixed-sign data. Each configuration checks 17,920 outputs across two launches without an intervening reset. These are finite deterministic checks. No checkpoint data or device run is required.

Standalone checks also cover address and write order, a busy start, a one-cycle completion pulse, reset during fill, arithmetic, writeback and the last pending commit, and an overflowing positive product at index 19. Only indices 0–18 can be issued for write before that fault. The harness checks that fault survives a new start and reset permits recovery.

## Simulated latency

The pre-pipeline baseline with Verilator 5.054 returned identical cycle counts for the two vectors in each configuration. One vector covers one layer and one position.

| Configuration | Interval | Clocks |
|---|---|---:|
| Scalar `R1_SHORT=1` | First valid through ready handshake | 358,404 |
| Standalone `r1_swiglu` | Edges elapsed from accepted start to asserted done | 44,809 |
| Parent `R1_SHORT=1 R1_VECTOR=1` | First valid through ready handshake | 44,815 |

The standalone count is 5 × 8,960 issues, two read stages, six arithmetic stages and one final write commit. The parent comparison saves **313,589 clocks per command (7.997× at equal frequency)**. The [older profile](R1_PROFILE.md) reports 20,070,624 SwiGLU clocks across 56 calls, equal to 56 × 358,404. Replacing just that cost with 56 × 44,815 would save 17,560,984 clocks if all other costs stayed fixed. This extrapolation excludes other parent optimizations. The optional path instantiates a separate stream alongside the scalar one. Area, routed frequency and full-model speedup remain unmeasured here.

### Registered vector revision · 19 December 2026

Verilator 5.046 measured 44,810 standalone and 44,816 integrated clocks on both CPU comparison vectors. Scalar remained at 358,404 clocks. The additional operand register costs one cycle across the entire vector. Each gate magnitude is converted through six partial sums of individually truncated shifts. The rounded result, cutoff and lane tag arrive together before the gate argument is consumed. Reset also covers the revised final commit edge. See the [physical timing context](R1_DIRECT32.md#timing-recovery--19-december-2026).

## Reproduce

Run from the repository root with Python, Bash, g++ with OpenMP, Make and Verilator on PATH. For a relocated Verilator installation set `VERILATOR_ROOT` to its share directory. The [build script](../../hardware/r1_parallel/swiglu_test.sh) uses one build job. The tests build each configuration sequentially under a temporary directory in `/dev/shm` and remove it after the run. The integrated check requires the optional `R1_VECTOR` hook in the parent file list. The standalone and scalar checks run independently of that hook.

```sh
OMP_NUM_THREADS=1 python3 -B -m unittest discover -v -s tests -p test_r1_swiglu.py
```

The vector builds define `R1_VECTOR` for the byte priority encoder. Existing width warnings in `qf_pe.v` remain.
