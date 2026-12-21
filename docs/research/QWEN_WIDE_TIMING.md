# Queued Qwen HBM tile logic depth

Native Yosys reported the following longest combinational paths for `hbm_bank`
with `ltp -noff`. Both variants had the same generic gate depth.

| Queued lanes | Word-level cells | Generic gates |
| ---: | ---: | ---: |
| 32 | 21 | 84 |
| 64 | 22 | 84 |

For both variants the word-level path ran from `row[4]` to `bad`. After generic
`techmap`, the reported path ran from `core.lanes[0].r2[1]` to
`core.lanes[0].m[27]`. Yosys reported zero problems at both stages. The tile
guard checked for live tile logic and rejected multiply, MAC and DSP48 cells
before generic mapping. RTL SHA-256 prefixes were `b11b31a1a219` for
`hbm_bank.sv` and `cf1c93cf531f` for `tile_bank.sv`.

These are structural counts. Memories remain abstract. The check omits device
carry chains, physical memory delays, placement, routing and clock skew. Equal
gate depth does not establish equal delay. No device synthesis, implementation
or power analysis was run for these measurements.

## Reproduce locally

Run from the repository root in Bash. The local environment selects native Yosys 0.69
(`9f75ca1f`) with `read_slang`. The commands pin each check to one CPU and run them
in sequence. Change CPU 0 if the local affinity mask requires it.

```bash
(
  set -e
  source /tmp/eml-wide/env
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
  unset QWEN_MAC QWEN_HYBRID QF_CSA
  "${YOSYS:?native Yosys required}" -V
  QWEN_TILE=1 QWEN_QUEUE=1 QWEN_WIDE=0 taskset -c 0 hardware/qwen_hbm/timing/paths.sh gates
  QWEN_TILE=1 QWEN_QUEUE=1 QWEN_WIDE=1 taskset -c 0 hardware/qwen_hbm/timing/paths.sh gates
)
```

Run the offline control-flow tests with Tcl 8.6. On this host the interpreter is
outside the default PATH.

```bash
/nix/store/biz055ybc5x1vxar1dqlrjsw7w9axgc2-tcl-8.6.16/bin/tclsh hardware/qwen_hbm/timing/check_flow.tcl
```

## Variant selection

Both [paths.sh](../../hardware/qwen_hbm/timing/paths.sh) and
[signoff.tcl](../../hardware/qwen_hbm/timing/signoff.tcl) require explicit queue
selection for wide mode. Unset flags default to zero. The directories below are
relative to `QWEN_OUT_ROOT`, which defaults to the timing script directory.

| Tile variant | QWEN_TILE | QWEN_QUEUE | QWEN_WIDE | Signoff directory |
| --- | ---: | ---: | ---: | --- |
| Original | 1 | 0 | 0 | `routed_tile/` |
| 32 queued | 1 | 1 | 0 | `routed_tile_queue/` |
| 64 queued | 1 | 1 | 1 | `routed_tile_wide/` |

Tile runs reject MAC, hybrid and CSA. Signoff sets a zero DSP budget and requires
zero routed DSP48 cells. The [matched launcher](../../hardware/qwen_hbm/timing/matched.sh)
still compares default against the original tile. It rejects enabled or malformed
queue and wide flags before launching either process.

The Tcl tests use command doubles and archived report fixtures. They check defines,
output paths, implementation arguments and failure handling. They cannot validate
Vivado behavior, device mapping or timing closure.
