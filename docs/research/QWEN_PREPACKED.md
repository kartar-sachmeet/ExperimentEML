# Offline Qwen weights for cached integer inference

The pinned Qwen2.5-0.5B checkpoint was converted once. A separate CPU process
loaded the image without opening the checkpoint. For `2+3=` it matched
[the RTL fixture](qwen_fixed.json) at all 24 layer outputs and all 151,936
last-position logits in each phase. The decode input was the prefill argmax.
[Replay evidence](qwen_prepacked.json) includes SHA-256 over the contiguous
little-endian int64 buffers, file digests and counts.

| Phase | New input IDs | KV length | Argmax | Dot terms | Matrix LOGs avoided | RMS weight LOGs avoided |
|---|---|---:|---|---:|---:|---:|
| Prefill | 17, 10, 18, 28 | 4 | 20 (`5`) | 1,568,129,024 | 493,961,216 | 172,928 |
| Decode | 20 | 5 | 11 (`,`) | 494,176,256 | 493,961,216 | 43,904 |

Both phases completed with zero arithmetic faults. The original CPU `dot`
encodes each weight once per call across the query batch. Its `rms` encodes
each gain once per query row, with the final norm on the last position only.
The 169 preencoded matrix calls and 49 norm calls per phase therefore avoid
**988,139,264 weight LOG calls** in total. These counts follow from executed
shapes and kernel code. The zero online weight LOG count is structural,
not a hardware counter. Bias addition and embedding lookup never required LOG.

A separate exhaustive audit read all 290 source tensors and both striped
channels plus the vector file. All 494,032,768 reconstructed Q32.32 values,
signs and expanded logs matched the original integer encoder and every row
peak matched its independently computed maximum. The audit runs outside
inference and its reference LOGs are excluded from the table.

## Reproduce locally

Run from the repository root with the local model, tokenizer, Python dependencies
and an OpenMP-capable C++17 compiler. Run the conversion line once. Later runs
need only the image, repository code and ROMs. The optional exhaustive test
also reads the original checkpoint.

```sh
export PYTHONPATH=/tmp/eml-qwen/lib HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR=/tmp/eml-prepacked PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
module=experiments.eml_lm_scaling.qwen_prepacked
.venv/bin/python -m "$module" "$TMPDIR" --convert /tmp/eml-qwen
.venv/bin/python -m "$module" "$TMPDIR"
cmp "$TMPDIR/qwen_prepacked.json" docs/research/qwen_prepacked.json
QWEN_PREPACKED="$TMPDIR" QWEN_CHECKPOINT=/tmp/eml-qwen \
  .venv/bin/python -m pytest -p no:cacheprovider -q tests/test_qwen_prepacked.py tests/test_qwen_integer.py
```

## Image format `qwen-q18-32x14-v1`

`manifest.json` records the source SHA-256, binary lengths and SHA-256s, and
each tensor's shape and byte offset. Tensors are appended in lexical name
order within each stream. Matrix offsets apply independently to **each**
channel. Vector offsets refer to `vectors.bin`. The tokenizer is copied
separately for the fixture. All binary fields are little-endian.

* The 169 matrices contain 493,961,216 weights. The output head shares
  `model.embed_tokens.weight`. The 14,252 groups use 1,824,256 header bytes.
  Each of `channel0.bin` and `channel1.bin` occupies 433,128,192 bytes.
* The 49 norm vectors and 72 bias vectors contain 43,904 and 27,648 elements
  respectively. Each code uses the low 14 bits of a uint16 in `vectors.bin`
  (143,104 bytes). Total binary weight storage is 866,399,488 bytes.
* Each code comes from `qwen_compact.compress` after Q32.32 rounding. Bit 13
  is the sign, bits 12 through 7 hold the raw magnitude's bit length E, and
  bits 6 through 0 hold fraction M. Zero has code 0 and log sentinel
  -100000000. Otherwise the signed Q18 log magnitude is
  `(E - 33) * 262144 + mantissa[M]` using `hardware/qwen_stream/mantissa.hex`.
  Five checkpoint elements round to zero. Exactness is relative to Q32.32.

For shape [rows, D], rows must be divisible by 32 and D by 8. Construct each
group in increasing row order as follows.

1. Emit **two 512-bit beats** containing 32 signed int32 peaks, lanes 0–15
   then 16–31. Each peak is the exact maximum Q18 log magnitude across the
   lane's row, with all fractional bits retained.
2. Emit D consecutive 448-bit words. Word k contains column k across the
   group. Lane j occupies bits `14*j` through `14*j+13`, lane 0 low.
   Concatenate without padding. Eight words occupy seven beats.
3. For every 512-bit beat including headers, append bytes 0–31 to channel 0
   and 32–63 to channel 1. Group g starts at byte
   `offset + g * 32 * (2 + 7*D/8)` in each channel.

For example, the first embedding group has D = 896 and offset 0. Each channel
holds 786 beats of 32 bytes for this group. Group 1 starts at byte 25,152.
The first two peaks are -1,087,439 and -1,090,728. To read column 0 and
the beginning of column 1 from the first payload beat, run this in the image
directory.

```python
from pathlib import Path

def beat(i):
    halves = []
    for channel in (0, 1):
        with Path(f"channel{channel}.bin").open("rb") as f:
            f.seek(32 * i)
            halves.append(f.read(32))
    return b"".join(halves)

assert int.from_bytes(beat(0)[:4], "little", signed=True) == -1087439
payload = beat(2)
column0 = int.from_bytes(payload[:56], "little")
assert [(column0 >> (14*j)) & 0x3fff for j in range(4)] == [11562, 11631, 11798, 11545]
column1 = int.from_bytes(payload[56:] + beat(3)[:48], "little")
```

## Execution and limits

`Prepacked(Integer)` expands the codes once per load with a lookup table,
checks all headers, and keeps int32 logs, signed bytes (−1 or +1) and int32
peaks in memory. These arrays plus int16 embedding codes consume 2,743,899,648
bytes before vectors, temporary buffers, runtime overhead and KV cache.
`dot_preencoded` consumes these expanded arrays and encodes only activations.
`rms_preencoded` uses cached gain logs and the original gain signs.
The inherited block still quantizes the small norm vectors, which are matched
by their Q32.32 bytes. Both original C entry points remain available.

Dynamic QK and PV operands, nonlinearities, RMS activations and RoPE still
require online work. The fixture uses the original packed attention scaling
and a causal mask. Its hashes cover layer outputs and final logits, with cache
lengths checked separately. This single prompt and one cached step establish
limited regression parity. They provide no throughput, hardware timing,
power, long-context or general accuracy result.
