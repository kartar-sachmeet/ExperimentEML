# Shared paged R1 attention

Define both `R1_PAGED` and `R1_SHARED` and append
`hardware/r1_attention/shared.sv` to the existing executor source list.
The default and paged-only builds retain the scalar schedule. The grouped
path covers causal lengths 1 through min(CAP, 4096). Starting at position
4096, each op 10 uses the original scalar implementation and `hist_value`.
No change to the controller sequence is needed.

## Probing a group

Use batch count 1, length pos + 1 and a valid layer. For group g = 0 or 1,
initialize these 64-bit scratch words before issuing op 10.

| Start word | Count | Input |
| --- | ---: | --- |
| 5120 + 768g | 768 | Rotated Q for six consecutive heads, 128 channels each |
| 32768 + 128g | 128 | Current rotated K |
| 33024 + 128g | 128 | Current V |

Supply all earlier positions through history. Hold the command until ready.
The first head (0 or 6) writes all 768 CTX words starting at 6912 + 768g.
The next five consecutive head commands at the same layer and position ACK
without memory traffic. An interior head on a cold start computes its entire
group too. Reset or any intervening non-attention command invalidates pending
ACKs. Include both groups when measuring a full query.

History uses the existing request, position, channel, ready and fault signals.
On a successful handshake, `hist_line[63:0]` is the aligned lowest channel
and `hist_line[255:192]` the fourth. Requests stay stable until completion.
The engine reads 32 K beats and 32 V beats per earlier position per group,
exactly once each. The current page comes from the two-cycle scratch read
port. A history or arithmetic fault stops execution until reset. Treat
partial writes as provisional.

## Arithmetic and storage

Six stream lanes encode Q once and run six QK reductions concurrently.
Each key is encoded four channels at a time and buffered for one 128-term
replay. Peak logs use the zero sentinel. Each lane applies the existing
dynamic fraction rule, rounds its dot, and scales by the Q18 log of Q32.32
word 379625062 (−917505). Softmax subtracts from the signed maximum and
uses the stream's shift-add exponential argument. At this length the
denominator always uses 48 fractional bits and fits in 61 unsigned bits.
The weight and denominator log offsets cancel. The probability is rounded
to Q32.32 before being encoded again for PV.

Four lanes then encode and retain one stripe of four V channels across
the visible positions. Each head broadcasts one probability per cycle to
four independent dots with separate V peaks and accumulators. Each dot
preserves causal term order. The four results serialize onto the CTX port
before the next head starts.

For depth D, six 64-bit score banks reuse their storage for weights and
encoded probabilities. Four 34-bit V banks complete the depth-dependent
storage, totaling 520D bits (260 KiB at 4096). Q and K use another 896
34-bit entries. These are logical sizes excluding arithmetic ROMs,
pipeline registers and physical memory packing.

## Reproduction

From the repository root, run the standalone test with Verilator and
an OpenMP-capable C++ compiler. Omit `full` to skip length 4096.

```sh
bash hardware/r1_attention/test.sh full
"$YOSYS" -p 'read_slang --top r1_shared_attention hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/stream.sv hardware/r1_attention/shared.sv; proc; opt; memory_collect; check -assert; select -assert-none t:$mul t:$macc t:$macc_v2 t:$div t:$mod t:$divfloor t:$modfloor t:$pow t:DSP48E1 t:DSP48E2; stat'
```

The test links `experiments/eml_lm_scaling/qwen_integer.cc`, compares
every context word, checks unique aligned history reads and unique writes,
and injects a history fault followed by reset. The responder stalls on
cycles congruent to 1 modulo 5 or 2 modulo 7. Cycle counts exclude command
dispatch and model only this responder, so they do not predict HBM latency.

The standalone run matched all 768 words at each tested length. Selected
measurements for one six-head group follow.

| Visible positions | Accepted history beats | Cycles |
| ---: | ---: | ---: |
| 1 | 0 | 3,787 |
| 2 | 64 | 4,253 |
| 3 | 128 | 4,723 |
| 8 | 448 | 7,088 |
| 17 | 1,024 | 11,329 |
| 64 | 4,032 | 33,545 |
| 129 | 8,192 | 64,210 |
| 4,096 | 262,080 | 1,937,281 |

Yosys 0.69 passed the standalone structural and arithmetic cell checks.
These checks do not establish place-and-route timing or physical area.
