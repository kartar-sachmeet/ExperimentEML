# R1 command execution unit

See the [integrated system](R1_SYSTEM.md) for the paged configuration and checkpoint replay. The component tests below cover a separate configuration.

`hardware/r1_exec/r1_exec.sv` consumes commands 1 through 22 from
`r1_control`. The controller remains a sibling. The execution unit contains
one `stream`, one R1 `hbm_bank` and a synchronous 64-bit scratch memory.
It processes one position at a time. There is no host arithmetic, weight
conversion, rotary coefficient generation or token sampling inside the unit.

## Wiring

Connect same-name controller signals directly. Hold command fields stable
until `valid && ready`. Tie both blocks and their memory interfaces to the
same clock and synchronous active-high reset. Set matching `CAP` values
(default 8). The published interface uses 16-bit step, position, length and
batch count. Use small contexts that fit the allocated scratch. A wider
external KV controller alone does not extend this unit's context.

* STORE supplies one `data` word per handshake in rotated K then V order.
  FETCH accepts one request and waits for `cache_valid` and `cache_data`
  before accepting another command. The saved address belongs to the
  accepted request even when the controller has advanced to ATTN.
* MAXIMUM returns signed Q32.32 logits in controller index order.
  The controller owns the strict signed comparison and earliest tie.
  EMIT asserts `emit_valid` with `emit_token=token` until `emit_ready`.
  The next EMBED consumes that same controller token on decode.
* ROM reads use a completion handshake. Hold off `rom_ready` until the
  addressed data or error is available. Sample `rom_data` and `rom_error`
  on `rom_valid && rom_ready`. There is only one outstanding word.
* Connect each AXI read channel to its matching striped image, channel 0
  low and channel 1 high. The bank receives a fresh encoded vector for each
  row and reuses it across 128-output tiles. Per-channel byte strides are
  172288 for depth 1536 and 1003776 for depth 8960. Each tile must complete
  with 128 ordered outputs. Scratch writes are provisional until success.
* On a bank fault the output sink stays open through drain. A failed
  command raises `exec_error` with `ready` and sticks until reset. Discard
  the entire failed job. A nonresponding slave requires a coordinated reset.
  Reset leaves RAM contents untouched. Start each job at EMBED and follow
  the controller sequence so all consumed values have been written.

## Constant image

All addresses below count **64-bit words**. Supply signed Q32.32 values
using the existing `quant` conversion, except unsigned token IDs and byte
offsets. Keep the constants stable throughout a run.

| Word address | Contents |
| --- | --- |
| `i` | Prompt token ID at batch index i |
| `0x10000000 + token*1536 + c` | Embedding channel c |
| `0x20000000 + pos*256 + s*128 + lane` | Absolute position, cosine for s=0, sine for s=1, from `coefficients(pos,128,10000)` |
| `0x30000000 + layer*8192 + offset + c` | Input RMS at 0, post RMS at 1536, Q/K/V biases at 3072/4608/4864 |
| `0x30038000 + c` | Final RMS weight |
| `0x40000000 + layer*32 + op` | 32-byte aligned 34-bit byte offset from the R1 striped manifest, same on both channels |

Use op 3/4/5/11/14/15/17 for Q/K/V/O/gate/up/down and layer 27 op 20
for the LM head. Final norm and vocabulary operate on the last batch row.

## Datapath and storage

The stream supplies LOG, EXP, DOT, ADD, dynamic precision and the negative
exponential argument. The scheduler uses signed Q18 log sums and shifts.
RMS uses three passes with epsilon 1e-6. RoPE reads the opposite 64-lane
half from an unmodified source. Attention scans each dot for peaks, replays
its terms, scales QK by Q32.32 word 379625062 and normalizes only positions
0 through pos. Heads 0–5 share KV head 0 and heads 6–11 share KV head 1.
SwiGLU uses a 48-fraction-bit denominator. The design favors small control
and explicit completion over throughput.

Each batch row reserves 32768 words. X, normalized X, Q, K, V, rotated Q,
rotated K, context, projection output, gate and up start at offsets 0,
1536, 3072, 4608, 4864, 5120, 6656, 6912, 8448, 9984 and 18944.
SwiGLU replaces gate. Down replaces O. The remaining regions hold
512 words per absolute KV position, CAP score words and 151936 logits.
Total scratch is `33281*CAP + 151936` words, or 418184 words at CAP 8.
The controller's persistent KV store is separate.

## Local checks

Run from the repository root so the existing ROM initialization paths resolve.

```bash
# Put Verilator and native Yosys with read_slang on PATH.
hardware/r1_exec/synth.sh
hardware/r1_exec/test.sh
```

For a prebuilt arithmetic oracle set `STREAM_SO=/tmp/r1-hbm/stream.so`
on the test command. For integration source `hardware/r1_exec/files.sh`
and pass the Bash array `"${sources[@]}"` to Verilator. The build uses
QWEN_TILE, QWEN_QUEUE, QWEN_FAST and QWEN_R1. Existing PE and DMA width
warnings are nonfatal in the test build.

The C++ test drives the command pins directly, seeds and inspects scratch
for isolated cases, and uses a separately compiled stream executor for
arithmetic comparisons. Its AXI responders synthesize sparse unit-weight
matrices with gaps on both channels. The Yosys script elaborates the full
execution hierarchy, optimizes it, checks connectivity and rejects multiply,
MAC, divide, modulo, power and DSP cells. This is a structural check before
technology mapping. Device memory fit, placement, timing and end-to-end
checkpoint equivalence require system-level verification.

The local CAP 8 directed run with `/tmp/r1-hbm/stream.so` passed in
11,166,966 simulated cycles. It exercised all 22 command codes, including
1,187 vocabulary tiles and 151,936 MAXIMUM transfers, two-position
attention, token backpressure, decode embedding, ROM error and AXI fault
drain. These are isolated commands with synthetic data. The test supplies
the winning token directly and does not check the controller's argmax.
Yosys 0.69 reported zero structural problems and passed the forbidden-cell
assertion. Verilator 5.054 also elaborated the unit at CAP 3.
