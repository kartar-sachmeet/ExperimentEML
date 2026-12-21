# Qwen fixed-point processing element

`qf_pe.v` implements one signed-log processing element. It can take one
operation or pre-encoded dot term per clock. The local CXXRTL runner simulates
the Verilog, and `model.py` provides integer expectations. All measurements
below are for this PE with synthetic inputs.

## Run locally

Start at the repository root. The scripts use the existing
`.venv/bin/yowasp-yosys` and its CXXRTL headers. The build also needs Bash,
GNU coreutils and a C++17 compiler with `__int128` support (g++). No downloads
or ROM regeneration are required.

```bash
cd hardware/qwen_fixed
./build.sh
printf 'dot 48\nf 1.5 0\nq 4294967296 -2147483648\nend -2147483648 0\n' | ./run.sh -
../../.venv/bin/python -m pytest -p no:cacheprovider -q -s .
```

`build.sh` prints the binary path. `run.sh` builds on demand and reuses a
binary keyed by the RTL, ROMs and runner source. Set `TMPDIR` to a fresh
absolute directory to force a clean build after changing toolchains.
The suite includes synthesis. Use `-k 'not synthesis'` for a faster rerun.

To replay just the vector checks or run synthesis separately, stay in this directory.

```bash
vectors=$(mktemp)
../../.venv/bin/python gen_vectors.py --seed 11 "$vectors"
./run.sh --quiet "$vectors"
./run.sh --quiet --stress 99 "$vectors"
rm "$vectors"
./check_synth.sh
```

See [FORMAT.md](FORMAT.md) for the record syntax, optional expectations,
decimal input conversion and exit codes.

## Hardware interface

Assert synchronous active-high `rst` to clear pipeline validity and dot state.
There is no backpressure. With `in_valid=1` at rising edge N, the sixth
pipeline stage produces the result just after edge N+5. Sample only when
`out_valid=1` and use `out_op` to identify the payload.

| in_op | Operation | Input | Valid result |
| --- | --- | --- | --- |
| 0 | LOG | signed Q32.32 `in_a` | `out_l`, `out_s`, `out_z` |
| 1 | EXP | log code A | Q32.32 `out_raw`, `out_ovf` |
| 2 | DOT | log codes A and B | same, only for `in_last` |
| 3 | ADD | Q32.32 `in_a`, `in_b` | same as EXP |
| 4 | SHIFT | Q32.32 `in_a`, signed 8-bit `in_k` | same as EXP |

For a nonzero code, the value is (-1)^s × 2^(L / 2^18). The zero flag
overrides sign and exponent. Each 512 × 64 ROM stores Q30 base and delta
pairs. Nine fractional bits address the row and nine drive shift-and-add
interpolation. DOT adds the signed logs in 33 bits, combines signs with XOR
and zeros with OR, then converts each term to linear fixed point.

Assert `in_first` to start a fresh dot and latch `in_f` (F). Also assert
`in_last` on a single-term dot. Bubbles and other operations may separate
terms. Only one dot can be active. The runner issues two RTL LOGs per
`q` or `f` term before issuing the dot. Pre-encoded `l` terms skip that work.

Choose F to keep every term and running sum within ±(2^63−1) × 2^−F.
Larger F improves fractional resolution but reduces headroom. Overflow is
sticky. For example, at F=100 a unit term saturates to 2^63−1, then the
68-bit right shift rounds it to zero with overflow still set.

## Measured local results

Python 3.13.15, pytest 9.1.1, g++ 16.2.1 and YoWASP Yosys 0.71
(`b4c586fd3`). All 11 tests passed in 97.03 seconds with the runner cached,
including synthesis. The ROM test recomputes all 512 rows of each table in memory.

* Seed 11 generated 9,041 checked records, including 3,256 LOG, 2,072 EXP,
  1,006 ADD, 1,077 SHIFT and 1,630 DOT records (25,702 terms).
  Both ordinary and stress-seed-99 runs had **zero mismatches**. The runner
  checks output timing and opcode. Stress inserts bubbles and unrelated ADDs
  and changes F on subsequent terms to check that the first F is retained.
* Independent directed cases cover signed limits, half-way rounding, mixed
  encodings, 33-bit log sums, cancellation after saturation, final rescaling
  and sticky overflow. Parser tests exercise malformed records and exit codes.

The following sampled errors compare the integer model with real arithmetic.
They are observations on the specified inputs, not worst-case guarantees.

| Test | Sample | Maximum observed error |
| --- | --- | --- |
| LOG | 20,000 raw inputs, seed 3 | 2.001 Q18 units for nonzero inputs |
| EXP | 20,000 logs in [−30, 30], seed 4 | 2.30 × 10⁻⁷ relative after allowing half a raw unit for output rounding |
| DOT | 300 dots, seed 5, F=33…60 | 3.882 × 10⁻⁶ absolute error divided by the sum of absolute products, over 249 dots without overflow |

The other 51 dots overflowed and were excluded from the accuracy metric.
Bitwise RTL comparisons include overflow cases.

### Synthesis

Before mapping, Yosys found zero multiply, multiply-accumulate, divide,
modulo or power cells. `synth_xilinx -family xcup -flatten -top qf_pe`
with DSP inference enabled reported the following primitive counts.

| DSP | LUT | Flip-flop | Carry | RAMB36E2 |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 3,456 | 429 | 214 | 2 |

These are mapped cell counts. Clock frequency, timing closure, power and
full-model performance have not been measured.
