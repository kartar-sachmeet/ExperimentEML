# R1 inference scheduling and KV storage in RTL

See the [integrated system](R1_SYSTEM.md) for the paged configuration and checkpoint replay. The component tests below cover a separate configuration.

The controller accepts a prompt length and decision count at start. It sequences the 28 layers, selects the attention position and head, requests each projection and residual operation, stores the 64-bit keys and values, reads the visible prefix, scans all 151,936 signed logits and feeds the winning token back into the next embedding request. It keeps the first index on a tie. The simulation adapter acknowledges a command after executing it. Reset starts a fresh sequence and invalidates the cache.

The [five-token example](R1_HBM.md) needs six stored positions for two decisions. Across both phases the controller issues 2,016 per-head attention commands, writes 86,016 KV words and reads 157,696. The [evidence](r1_control.json) checks the arithmetic against the integer reference and the previous host-scheduled run. The controller took 642,126 simulated clocks including 91,732 deliberately inserted stalls. The control test pauses the controller clock during external execution. These clocks cannot predict inference latency or be added to the asynchronous simulator totals to estimate tokens per second.

## Capacity and remaining work

The default eight-position cache holds 896 KiB. The stand-alone controller and cache mapped to 224 RAMB36E2 blocks and zero DSPs with Yosys XCUP and distributed RAM disabled. The default mapping hit a Yosys LUT RAM configuration error. The tested mapping uses block RAM. Independent tests also cover one and three positions, invalid reads, over-capacity requests, cache invalidation on reset, stalled handshakes and execution failure.

At 112 KiB per position, 8,192 positions require 896 MiB. A deployable system needs external KV storage with bounded on-chip staging. The hardware never wraps or silently evicts earlier tokens.

The host still services commands, moves working tensors between separately simulated blocks, resolves matrix offsets, supplies prompt embeddings and constants, and schedules individual arithmetic primitives. The simulated controller owns the sequence and persistent cache. A standalone FPGA still needs a wired execution unit and memory fabric, integrated timing and a physical run. No board measurement or training speedup follows from this replay.

## Reproduce

Use the same environment and pinned checkpoint as the [HBM replay](R1_HBM.md). Use fresh build and image directories.

```bash
hardware/r1_control/kv_test.sh
R1_CONTROL=1 YOSYS=yosys hardware/qwen_hbm/r1.sh /tmp/eml-r1 /tmp/control-image /tmp/control-build
R1_CONTROL_SO=/tmp/control-build/control.so .venv/bin/python -m pytest -q tests/test_r1*.py
```

The wrapper checks the full reference tensors by digest and writes r1_control.json in the build directory. The archived report tests need no checkpoint. The simulator tests build the controller when Verilator is available.
