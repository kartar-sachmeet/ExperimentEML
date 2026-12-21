# R1 direct reader image

From the repository root, run

```sh
python3 -m hardware.r1_parallel.pack32 /dev/shm/eml-r1-image /dev/shm/r1-direct-ports
```

The packer checks the exact manifest bytes against SHA-256
`bc8f9548710a70a29c12812e1530724d210eb20ef281dce540d21533b5674fb2`.
It checks both channel sizes and SHA-256 digests against the first two
[stage records](../../hardware/r1_f2/stage.py) before writing. Each verified
file replaces its predecessor individually. Wait for successful completion
before starting readers. The command itself leaves readiness signaling to the caller.

## Addressing

Each matrix starts a fresh wave sequence. For depth 1536 use S = 43,072 bytes
per channel per 32 rows. For depth 8960 use S = 250,944 bytes. For zero-based
wave w, group g and channel c, the mapping in bytes is

```text
B             = matrix.offset + w * 16 * S
source        = channel[c][B + g*S : B + (g+1)*S]
port          = 2*g + c
local         = B >> 3
physical      = (port << 29) + local
```

B is 256-byte aligned. A wave covers at most 512 rows. Only groups with
`512*w + 32*g < rows` carry data. Each group is copied once, unchanged.
Use the local offset within `port00.bin` through `port31.bin`. Each sparse
file spans 169,027,168 bytes (one original channel length divided by eight).
Gaps and unused tails read as zero. Preserve sparsity when copying files.

## Local validation on 18 December 2026

The command processed 197 matrices in 1,613 waves. It read back and compared
2,704,434,688 payload bytes with the source and checked every gap and tail
for zeros. A separate sequential traversal of both source channels also
matched every group using the running channel position at each wave start
and a group size of `64 + 28*depth`. The output directory occupied
2,894,200,832 bytes on tmpfs. These checks cover the memory image only.

```sh
.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_r1_pack32.py tests/test_r1_fixed.py
```
