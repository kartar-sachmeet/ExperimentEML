# R1 external KV cache

See the [integrated system](R1_SYSTEM.md) for the paged configuration and checkpoint replay. The component tests below cover a separate configuration.

Define `R1_EXTERNAL` and compile `hardware/r1_control/control.sv` with
`hardware/r1_external/kv.sv`. The top is `r1_external_control`. Without the
define, build `r1_control` with its original `hardware/r1_control/kv.sv`.
The default build keeps the original pins, widths, command numbers and CAP of 8.

## Job and executor contract

The external build defaults to CAP = 131072. Valid configurations have
1 through 131072 positions per layer. The 18-bit prompt, decisions, step,
pos, length and batch_count ports accommodate the full count. A 16-bit
executor would need widening for long jobs. Pulse start after synchronous
reset with positive prompt and decisions and a 4 KiB aligned byte base.
The controller samples base at start and rejects any configuration whose
entire CAP allocation would exceed the 34-bit address space. It requires
`prompt + decisions - 1 <= CAP` because the last emission needs no new row.

Wait for valid on **each** executor word. Operation 8 accepts data on a
successful valid/ready handshake. Operation 9 produces cache_data with
cache_valid one clock after each successful handshake. The executor must
consume that response even if it stalls the next command. The op number
can change before a pending write completes. The next cache handshake
waits for the B response. An executor error on a handshake ends the job.

## Memory contract

Each position occupies 112 KiB across 28 layers. At full capacity reserve
14 GiB of contiguous byte addresses, with base at most 2 GiB. For layer
`l`, position `p` and word `w`, the address is
`base + (28*p + l)*4096 + 8*w`. Words 0–255 are K and 256–511 are V.
The lowest address occupies bits 63 through 0 of each 256-bit beat.

The master issues one AXI4 INCR burst per row, with ID zero, LEN 127,
SIZE 5 and full write strobes. AW and W advance independently. A burst
starts on a page boundary and ends within that page. There is at most
one outstanding transaction. Supply any optional interconnect attributes
in the system wrapper. A synchronous 128 × 256-bit staging RAM holds one
row regardless of context length.

Each layer has its own count of successfully written rows. Writes must
append at that count. Reads can select any earlier row. Both operations
consume words 0 through 511 in order within a row. Only an OKAY B response
with matching ID advances the count. Reads validate the entire burst
before offering any word to the executor. Invalid requests, wrong IDs,
non-OKAY responses and misplaced RLAST latch fault until reset. On a read
error the master remains ready to drain through RLAST. There is no timeout.
Reset the fabric and controller together to abandon an outstanding operation.
Reset clears the counts and drops partial rows without erasing external data.

## Local evidence

[Recorded results](r1_external.json) include two Verilator runs with a
deterministic C++ AXI memory model. It delays address, write data, response
and read data transfers, sometimes accepting every W beat before AW. It
checks payloads under stalls, beat counts, row addresses, word order and
the cycle of every cache response. The model retains memory across reset.

* A third Verilator test checked the RTL page calculation for every one
  of the 3,670,016 layer and position pairs at both zero and 2 GiB base.
  It compared each byte address against a 64-bit running offset. This
  checks address coverage separately from the AXI transfers.
* The backend appended all 131,072 rows of layer 27 without seeding the
  prefix. It read every word at positions 0, 1, 65535, 65536, 131070 and
  131071. The last burst began at `0x3fffff000` and ended at `0x3ffffffff`.
  Negative cases cover bounds, holes, duplicate writes, layer changes,
  stale reads, resets during W and R, response errors, ID errors and early
  or late RLAST.
* The integrated controller ran a three-position prompt with two decisions
  across all 28 layers. It wrote 112 rows and fetched 196, checking 57,344
  input words and 100,352 returned words. Separate start tests checked
  128K lengths, overflow, zero counts, alignment and aperture limits.
  The full 128K sequence was exercised on one backend layer only.
* Yosys XCUP synthesis of the external top used four RAMB36E2 blocks and
  zero DSPs. The run reported block RAM address port resizing warnings
  and passed `check -assert`. This is logic mapping and simulation only.
  The tests use synthetic executor data and do not establish model accuracy,
  physical HBM compatibility, timing, throughput or board operation.

Run from the repository root with Verilator, Yosys, Python 3 and a C++ compiler.
The backend memory model stores about 512 MiB of row payloads. The report
includes reset and fault cases in the counters.

```bash
# Put Verilator and native Yosys with read_slang on PATH.
build=$(mktemp -d)
hardware/r1_external/report.sh "$build"
cat "$build/r1_external.json"
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q tests/test_r1_control.py
```
