# Shot 3 Prep: AWS F2 `B=4` Quad-Context Weight-Sharing RTL & Verification (`$0` Local Ready)

**Date:** 24 December 2026 · **Spend:** **`$0`** (100% local Verilator 5.044 + Yosys + Icarus; zero AWS EC2/F2 spend yet)
**Status:** **UNIT-VERIFIED PREP — NOT YET READY FOR AWS BUILD (Claude Audit Blocker Fixed; Full Top-Level `B=4` Sim Required Before Any Spend)**

> **Claude Adversarial Audit Addendum (25 December 2026 — [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) §3.2):**
> 1. **Blocker Found & Fixed (`quad.sv`):** `KV_CAP=65536` (`7 GiB/ctx`) overflowed the 16 GiB DDR aperture on Context 3 (`base=12 GiB → 19 GiB`), causing `r1_external_kv` to enter `fault=1, state=8 (FAILED)` on boot every time. **Fixed** by setting `KV_CAP=32768` (`3.5 GiB/ctx < 4 GiB`) and adding an elaboration-time `if (KV_CAP > 37449) $fatal(...)` guard in [quad.sv](../../hardware/r1_system/quad.sv).
> 2. **Remaining Blockers Before Spending Any AWS Money:**
>    - No full top-level `B=4` simulation (`atg.cpp` / `sim_b2.cpp` lack `B=4` support); multi-beat (`128`-beat) KV page reads and `DRAIN` stalls on `LANES=8` are untested.
>    - `atg.sv` and `host.c` currently verify golden tokens for contexts 0 & 1 only — contexts 2 & 3 must be checked against golden outputs before board signoff.
>    - **Revised VU47P Resource & Speed Projections:** Total URAM288 is **~588 / 960 (`61%`)** (312 scratch + 256 bank stores + ~20 misc, NOT 32.5%); LUTs are the main timing/routing risk (**~74%+** estimated from `891,296` LUTs for 16 `B=4` banks alone vs `B=2`'s `+0.038 ns` margin). Linear latency scaling from measured `B=1` (`244.4 ms`) and `B=2` (`335.7 ms`) predicts **`~518 ms` (`64.8 ms/decision`)**, not `425–460 ms`, and any GPU comparison must benchmark RTX 4090 at matched **`B=4`**.
**Artifacts:** [Quad-Context Top `quad.sv`](../../hardware/r1_system/quad.sv) · [8-Lane Read Arbiter `bridge.sv`](../../hardware/r1_f2/bridge.sv) · [`N=4` KV Write Mux & `smoke.sv`](../../hardware/r1_f2/smoke.sv) · [`0x4c384434` ATG `atg.sv`](../../hardware/r1_f2/atg.sv) · [F2 Overlay `overlay.py`](../../hardware/r1_f2/overlay.py) · [Host Driver `host.c`](../../hardware/r1_f2/host.c) · [Verification Runner `verify_b4_prep.sh`](../../hardware/r1_f2/log8/verify_b4_prep.sh)

---

## 1. Architecture & VU47P Resource Projection (`B=2 → B=4`)

Building directly on the physically verified `B=2` `R1_ULTRA_SCRATCH` F2 board image (`agfi-047528b7765ee181a`, `335.676 ms` / 4 decisions = `83.9 ms/decision`, `9 W` avg Vccint, `41.06%` LUTs, `11.95%` RAMB36, `16.25%` URAM288):

- **`r1_quad` (`hardware/r1_system/quad.sv`):** Instantiates `4` complete R1 contexts sharing one `r1_parallel #(.BANKS(16), .BATCH(4))` Direct32 projection engine (`hbm_bank.sv` already supports `BATCH=4`). All 4 contexts lockstep at `START_BANK`, serving **8 autoregressive decisions per identical `96,672,352`-beat HBM2 weight sweep**.
- **Memory & Bus Scaling:**
  - `R1_ULTRA_SCRATCH`: `4 × 78 = 312 / 960` **URAM288 (`32.5%`)**, keeping `RAMB36E2` flat near **`~12%`** (zero BRAM routing congestion).
  - Disjoint 4 GiB DDR KV apertures per context (`0x0`, `0x1_0000_0000`, `0x2_0000_0000`, `0x3_0000_0000`).
  - `r1_f2_read #(.LANES(8))`: 8-lane round-robin DDR read arbiter (4 KV lanes + 4 512-bit ROM constant lanes).
  - `r1_f2_write_mux #(.N(4))`: round-robin 4-context 4 KiB page KV write mux (zero interleaving between AW and WLAST/B).
  - Hardware signature: **`0x4c384434` (`"L8D4"`)**; contexts `0..3` tokens exposed on OCL registers `4/8`, `40/44`, `48/52`, `56/60`.
- **Projected Physical F2 `B=4` Performance (estimated from measured `B=1` `244.4 ms` & `B=2` `335.7 ms`):**
  - Weight HBM sweep remains identical (`96,672,352` beats across 32 ports); per-context DDR/vector overhead scales linearly (`~425–460 ms` total for **8 decisions** → **`~53–58 ms/decision`**, **`~17.3–18.8 decisions/s`**, narrowing RTX 4090 per-decision ratio from `4.68×` (`B=1`) → `3.21×` (`B=2`) → **`~2.0×–2.2×` (`B=4`) at `~11–13 W` Vccint**).

---

## 2. Local `$0` Verification Gates (5/5 PASSED)

| Gate | Command / Harness | Result |
|---|---|---|
| **1. Full `B=4` Top Verilator Lint** | `r1_f2_atg` (`R1_BATCH4`, `R1_HBM32`, `R1_DIRECT32`, `R1_LOG8_V2`, `R1_ULTRA_SCRATCH`, `38` modules) | **PASS** |
| **2. Backward-Compatible `B=2` Lint** | `r1_f2_atg` (`R1_BATCH2`, identical `B=2` defines) | **PASS** |
| **3. Zero-Multiplier Proof** | Yosys `select -assert-none t:$mul t:$macc t:$div t:$mod t:$pow` on `log8` PE | **PASS** |
| **4. `N=4` KV Write-Mux Stress Test** | `iverilog` `test_write_mux_b4`: 4 contexts × 6 concurrent 4 KiB pages under random AW/W stalls | **PASS (`24/24` pages, 0 interleaving)** |
| **5. `LANES=8` Read Arbiter Test** | `iverilog` `test_read8`: all 4 KV + 4 ROM lanes served concurrently | **PASS (`8/8` lanes, `0` protocol faults)** |

---

## 3. Single-Command AWS F2 Launch Recipe (When Ready to Spend ~$5–$10)

```python
from pathlib import Path
from hardware.r1_f2.overlay import prepare
prepare(Path("/path/to/aws-fpga/hdk"), native=True, direct=True, guarded=True, wide=True, log8=True, log8_v2=True, batch=4)
```
Build with Vivado 2025.2 (`aws-fpga` `build_all.tcl`), package private AFI, compile `hardware/r1_f2/host.c` with `-DR1_LOG8 -DR1_LOG8_V2 -DR1_DIRECT32 -DR1_HBM32 -DR1_BATCH2 -DR1_BATCH4`, and run on `f2.6xlarge` (`~$1.98/hr`, ~15 min board check = `~$1`).
