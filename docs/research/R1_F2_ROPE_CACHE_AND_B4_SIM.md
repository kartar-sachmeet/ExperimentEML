# AWS F2 `$0` Pre-Run Verification: `R1_ROM_ROPE_CACHE` & Full Top-Level `B=4` ATG Simulation

**Date:** 25 December 2026 · **Spend:** **`$0`** (100% local Verilator 5.046 + Icarus Verilog 13.0 + Yosys 0.69; zero AWS EC2/F2 spend)
**Scope & Evidence Grade:** `LOCAL_CYCLE_ACCURATE_RTL_SIMULATION` (no Vivado routed timing, AFI, or physical `f2.6xlarge` run yet). Machine-readable summary: [R1_F2_ROPE_CACHE_AND_B4_SIM.json](R1_F2_ROPE_CACHE_AND_B4_SIM.json).

---

## 1. Executive Summary

1. **Opt-in 32-line (`2 KiB`) RoPE cache (`R1_ROM_ROPE_CACHE`) in [rom.sv](../../hardware/r1_f2/rom.sv):**
   - Eliminates `cos`/`sin` 1-line cache thrashing during `ROTQ` + `ROTK` (`vector.sv` line 33) while leaving default behavior (without `-DR1_ROM_ROPE_CACHE`) **100% unchanged**.
   - **Unit differential trace** (exact 2-step × 28-layer R1 ROM stream, `493,963` words, `38`-cycle DDR4 latency): **`0` differing bits**, RoPE misses drop **`200,704 → 64` (`3,136×` reduction)**, total constant-line reads drop **`237,651 → 37,011` (`-84.43%`)**, and DDR4 wait cycles drop **`9,268,389 → 1,443,429` (`-7,824,960` cycles = `-78.25 ms/user` at `100 MHz`)**.
   - **Full top-level `r1_f2_atg` Verilator simulations** on the real 32-port Log8 weights (`/tmp/d32l/ports`) + real `constants.bin` (`/tmp/r1-timing.DRR1XM/fixture/constants.bin`): **`-84.43%` DDR4 `constant_lines` across `B=1`, `B=2`, and `B=4`** with **bit-exact golden token parity on every context** and identical `96,672,352` HBM2 weight beats across all 32 ports.
2. **First full top-level `B=4` (`R1_BATCH4`, signature `0x4c384434`) Verilator ATG verification:**
   - Retired **all functional Claude-audit blockers** from [R1_F2_B4_PREP.md](R1_F2_B4_PREP.md):
     - Independent `B=1` `r1_system` references computed for ROM prompt words `2` (`10`) and `3` (`18`), yielding distinct golden tokens **`c2 = (16, 8)`** and **`c3 = (13, 16)`**.
     - Wired golden checks for **all 4 contexts** into [atg.sv](../../hardware/r1_f2/atg.sv), [atg.cpp](../../hardware/r1_f2/atg.cpp), and [host.c](../../hardware/r1_f2/host.c).
     - Added exhaustive `LANES=8` 128-beat 4 KiB KV page + `DRAIN` / early-`RLAST` fault test ([check_bridge_b4.cpp](../../hardware/r1_f2/check_bridge_b4.cpp)).
     - **Caught & fixed an additional pre-AWS boot bug** in [control.svh](../../hardware/r1_f2/reset_candidate/control.svh): `R1_BATCH4` was missing before `` `elsif R1_BATCH2 ``, which would have made the reset guard report `0x4c384433` instead of `0x4c384434` before clock release and abort `host.c` on boot.
   - Under an inferred `R1_ATG_DDR_LATENCY=37` model (`38–39` cycles `AR → first R`, modeled after the `B=2` board delta rather than directly measured DRAM controller latency), **`B=4` + `R1_ROM_ROPE_CACHE` completes all 8 decisions in `19,255,489` cycles (`192.6 ms` @ `100 MHz` = `24.1 ms/decision`, `41.5 decisions/s`)**, vs `~509 ms` extrapolated for unfixed `B=4` (`20.0M` checkpoint at `39.3%` progress) — an uncalibrated latency-model projection of `~2.64×` speedup over unfixed `B=4` and `~3.49×` higher per-decision throughput than measured physical `B=2` (`83.9 ms/decision`).

---

## 2. `R1_ROM_ROPE_CACHE` Architecture & Area

In [vector.sv](../../hardware/r1_f2/log8/vector.sv#L33), `ROTQ` and `ROTK` issue `address = base + {24'd0, sent[0], index[6:0]}` where `base = 32'h2000_0000 + (absolute_row << 8)`. Every decode step uses exactly **32 unique 512-bit lines (`2 KiB`)**:
- `cos` (`sent[0] = 0`, words `0..127`) maps to **`rom_addr[7:3] = 0..15`**
- `sin` (`sent[0] = 1`, words `128..255`) maps to **`rom_addr[7:3] = 16..31`**

With `-DR1_ROM_ROPE_CACHE` in [rom.sv](../../hardware/r1_f2/rom.sv):
- RoPE addresses (`!rom_addr[31] && rom_addr[30:28] == 3'b010`) hit a **32-line direct-mapped distributed-RAM cache** indexed by `rom_addr[7:3]` and tagged by `rom_addr[27:8]`, guaranteeing **zero `cos`/`sin` collisions** and **0-cycle combinational hits** (identical timing protocol to the original 1-line cache).
- All non-RoPE sequential streams (`0x0`, `0x1` EMBED, `0x3` RMSNorm/biases, `0x4` headers) remain in the separate **1-line 512-bit cache**, so layer weights and biases **never evict the active decode step's 32 RoPE lines** across all 28 layers.
- Enabled optionally in [overlay.py](../../hardware/r1_f2/overlay.py) via `prepare(..., rope_cache=True)` (defaults to `False`).

### Standalone Yosys `synth_xilinx -family xcup` (`r1_f2_rom`)

| Variant | Logic LUTs | FFs (`FDRE`) | Distributed RAM | BRAM / URAM | DSP | ABC Logic Levels |
|---|---:|---:|---|---:|---:|---:|
| Baseline 1-line `r1_f2_rom` | `231` | `546` | `0` | `0 / 0` | `0` | — |
| `R1_ROM_ROPE_CACHE` (32-line + 1-line) | `527` | `584` | `17,024` RAM bits (`532` columns × `32` deep: `32×512` SDP + `32×20` SP; Yosys emits `532` unpacked `RAM32M16`; exact Vivado LUTRAM packing unverified locally) | `0 / 0` | `0` | `6` (`2.06 ns`) |

Total incremental cost for `B=4` (4 ROM instances): `~1,184` logic LUTs plus `4 × 17,024` distributed-RAM bits (actual Vivado LUTRAM packing and routing closure must be verified in a real HDK build), `0` BRAMs, `0` URAMs, `0` DSPs.

---

## 3. Measured End-to-End Verilator Results (`B=1`, `B=2`, `B=4`)

### 3.1 Independent `B=1` `r1_system` Golden References (`constants.bin` words `0..3`)

| Context | Prompt Word (`constants.bin`) | Prompt Token | Golden Tokens (2 steps) | `r1_system` Cycles | Trace SHA-256 (`out.bin`) |
|---|---:|---:|---|---:|---|
| Context 0 | `0` | `151646` | **`692, 151649`** | `13,465,465` | `40d777c4037bbb4bbdde28c6e884883aca1277a82bf32ef2855626e06671f85e` |
| Context 1 | `1` | `17` | **`92, 609`** | `13,465,465` | *(archived in `R1_DIRECT32_LOG8_V2_B2.json`)* |
| Context 2 | `2` | `10` | **`16, 8`** | `13,465,465` | `f8d06bee21f6428e162b799809c5d1954d6647306f5031a90620cd9b3f3e091d` |
| Context 3 | `3` | `18` | **`13, 16`** | `13,465,465` | `d5782ffd74412e42402dee7c21d8eb7269abc76135b1f98f20bc91db7f323fb3` |

### 3.2 Full Top-Level `r1_f2_atg` Simulations (Real 32-Port Weights + `constants.bin`)

All standard-ATG completed runs below passed `status == 47`, `weight_peak == 32`, `parallel_clocks == 3,107,636`, exact `96,672,352` HBM2 weight beats across all 32 per-port OCL counters (`cfg(64..188)`), exact `KV_stores == B × 3,584`, `rom-error` + `weight-error` fault-injection rejection, and **100% golden token parity across every active context**. The `37`-cycle DDR latency run (`b4_rope_ddr37.log`) ran the nominal `B=4` pass only (fault-injection runs were verified on the standard-ATG `b4_rope.log` build).

| Run | Batch (`B`) | Decisions | Signature | DDR Model | Cycles | Cycle Δ vs Baseline | `constant_lines` | `constant_lines` Δ | `KV_stores` | Fault Cycles (`rom` / `weight`) |
|---|---:|---:|---|---|---:|---:|---:|---:|---:|---|
| `B=1` Baseline *(archived Combo 1)* | 1 | 2 | `0x4c384432` | Standard ATG | `15,322,210` | — | `237,651` | — | `3,584` | `11` / `13639` |
| **`B=1` `R1_ROM_ROPE_CACHE`** | 1 | 2 | `0x4c384432` | Standard ATG | **`13,863,096`** | **`-9.52%`** | **`37,011`** | **`-84.43%`** | `3,584` | `11` / `13639` |
| `B=2` Baseline | 2 | 4 | `0x4c384433` | Standard ATG | `15,792,775` | — | `475,302` | — | `7,168` | `8` / `12880` |
| **`B=2` `R1_ROM_ROPE_CACHE`** | 2 | 4 | `0x4c384433` | Standard ATG | **`13,888,043`** | **`-12.06%`** | **`74,022`** | **`-84.43%`** | `7,168` | `8` / `12880` |
| **`B=4` Baseline** | 4 | 8 | `0x4c384434` | Standard ATG | **`17,274,841`** | — | **`950,604`** | — | `14,336` | `8` / `14389` |
| **`B=4` `R1_ROM_ROPE_CACHE`** | 4 | 8 | `0x4c384434` | Standard ATG | **`13,998,914`** | **`-18.96%`** | **`148,044`** | **`-84.43%`** | `14,336` | `8` / `14389` |
| **`B=4` `R1_ROM_ROPE_CACHE`** | 4 | 8 | `0x4c384434` | `37`-cyc F2 DDR4 | **`19,255,489`** (`192.6 ms` @ `100 MHz`) | **`~-62.2%`** *(vs `~50.9M`)* | **`148,044`** | **`-84.43%`** | `14,336` | — |

*Note on `B=4` Baseline with `R1_ATG_DDR_LATENCY=37`:* Stopped after the `20,000,000`-cycle checkpoint (`379,705` constant lines, `5,632 / 14,336` KV stores = `39.29%` done, vs `10,000,000` cycle checkpoint `189,660` constant lines, `2,816` KV stores = `19.64%` done) to avoid 90+ min extra wall-clock time; exact linear rate extrapolates to `~50.91M` cycles (`~509 ms` @ `100 MHz`), consistent with the `~517–518 ms` projection in [F2_PER_USER_BREAKDOWN.md](F2_PER_USER_BREAKDOWN.md). By cycle `19,255,489`, `B=4` + `R1_ROM_ROPE_CACHE` had already completed all 8 decisions (`24.07 ms/decision`, `41.55 dec/s` simulated at `100 MHz`).

---

## 4. Verification Gates & Commands Run

All verification ran locally at `$0` using native Verilator 5.046, Icarus Verilog 13.0, Yosys 0.69, and GCC 16.2.1:

```bash
# 1. All 7 Shot 3 B=4 + RoPE cache unit/lint/Yosys/iverilog/Verilator gates
WORK=/dev/shm/r1-f2-b4-prep-v2 bash hardware/r1_f2/log8/verify_b4_prep.sh

# 2. B=4 host self-test (all 4 contexts + fault injection) & RTL/overlay guards
uv run --no-project --with pytest pytest tests/test_r1_f2_rope_cache_b4.py tests/test_r2_next_shots.py -v

# 3. Full top-level B=4 Verilator ATG (baseline & R1_ROM_ROPE_CACHE)
hardware/r1_f2/log8/run_b4_atg.sh /dev/shm/r1-b4-out /tmp/d32l/ports /tmp/r1-timing.DRR1XM/fixture/constants.bin baseline
hardware/r1_f2/log8/run_b4_atg.sh /dev/shm/r1-b4-out /tmp/d32l/ports /tmp/r1-timing.DRR1XM/fixture/constants.bin rope_cache
R1_ATG_DDR_LATENCY=37 hardware/r1_f2/log8/run_b4_atg.sh /dev/shm/r1-b4-out /tmp/d32l/ports /tmp/r1-timing.DRR1XM/fixture/constants.bin rope_cache
```

---

## 5. Remaining Caveats Before Any Future AWS F2 Spend

1. **VU47P Place-and-Route / LUT Congestion Risk (Unverified Locally):** Standalone Yosys estimates `~74%+` LUTs and `~588 / 960` (`61%`) URAM288 for `B=4` (compared to `B=2`'s `41.06%` LUTs and `+0.038 ns` WNS margin). `R1_ROM_ROPE_CACHE` adds `~1,184` logic LUTs plus `4 × 17,024` distributed-RAM bits across 4 contexts; exact Vivado LUTRAM packing, routing congestion, and timing closure remain unverified until a real Vivado 2025.2 HDK build runs. *(Consider building `B=2` + `R1_ROM_ROPE_CACHE` first as a lower-risk timing step before attempting `B=4`.)*
2. **Uncalibrated DDR4 Latency Model Scope:** `R1_ATG_DDR_LATENCY=37` produces `38–39` cycles `AR → first R` (inferred from the `B=2` board delta — note [F2_PER_USER_BREAKDOWN.md](F2_PER_USER_BREAKDOWN.md) counted `3,584` KV write beats rather than `56` 64-beat bursts — not directly measured on a hardware DDR4 controller), omitting DRAM refresh/page-miss jitter and AWS shell CDC overhead. All millisecond and `dec/s` speedups are therefore uncalibrated model projections until measured on physical F2 hardware.
3. **Long-Context KV Scaling:** On this 2-decision fixture, KV `FETCH` + `STORE` is small; at long context lengths $T \gg 100$, KV `FETCH` traffic scales linearly with $T$ once RoPE thrashing is removed.
4. **Matched GPU Comparison:** Any future physical `B=4` board comparison against RTX 4090 must benchmark RTX 4090 at matched `B=4`.
