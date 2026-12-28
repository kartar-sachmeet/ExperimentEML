# AWS F2 Per-User Latency Breakdown (`91.3 ms/user`, Item 6)

**Date:** 25 December 2026 · **Grade:** `ANALYTICAL_DECOMPOSITION_FROM_MEASURED_F2_COUNTERS` (reproduced by [analyze_f2_per_user.py](../../experiments/f2_per_user_breakdown/analyze_f2_per_user.py), machine-readable [F2_PER_USER_BREAKDOWN.json](F2_PER_USER_BREAKDOWN.json)).

## 1. Root Cause of the `91.3 ms/user` Wall

From measured physical `f2.6xlarge` medians (`100 MHz` `clk_hbm_ref`, 2-decision fixture):
- `B=1` Combo 1 (`agfi-0d3124de1dfde29ed`): **`24,419,262` cycles (`244.411 ms`)**
- `B=2` URAM (`agfi-047528b7765ee181a`): **`33,507,980` cycles (`335.676 ms`)**
- Two-point linear fit: **`153.15 ms` (`15,330,544` cycles) shared + `91.27 ms` (`9,088,718` cycles) per user** (asymptotic ceiling: **`21.9 dec/s`**).

Notice two decisive anchors from archived Verilator replays ([R1_DIRECT32_LOG8_V2_B2.json](R1_DIRECT32_LOG8_V2_B2.json)):
1. **In the behavioral system bench (`dual2` vs `b1_regression`, separate per-context memories):** `B=2` takes `13,467,348` cycles vs `13,465,465` for `B=1` — **only `+1,883` cycles (`+0.019 ms`) per extra user!** All executor compute (`SWIGLU` `2.51M`, `MAXIMUM` `0.91M`, `ADD+RESID` `1.20M`, `ATTN` `0.46M`) and weight streaming (`RUN_BANK` `5.33M`) run fully in parallel.
2. **The shared intercept (`15,330,544` cycles) matches the ideal-DDR `B=1` ATG simulation (`15,322,210` cycles) within `0.05%` (`8,334` cycles).**

Therefore, virtually **100% of the `90.89 ms/user` (`9,088,718` cycles/user)** is serialized single-outstanding AWS DDR4 round-trip wait through [bridge.sv](../../hardware/r1_f2/bridge.sv) (`r1_f2_read`, 1 transaction in flight across all contexts) and [rom.sv](../../hardware/r1_f2/rom.sv) (`r1_f2_rom`, 1-line 64 B direct-mapped cache).

### The Smoking Gun: `ROTQ` + `ROTK` 1-Line Cache Thrashing (`83.1%` of `91 ms/user`)

In [vector.sv](../../hardware/r1_f2/log8/vector.sv#L33):
```systemverilog
assign address = base + (rotate ? {24'd0, sent[0], index[6:0]} : {21'd0, index});
```
On consecutive beats during `ROTQ` and `ROTK`, `sent[0]` toggles `0 → 1 → 0 → 1`, alternating between `cos` (`offset 0..127`) and `sin` (`offset 128..255`, 16 cache lines away). Because `r1_f2_rom` holds only **one 512-bit cache line**, `cos` evicts `sin` and `sin` evicts `cos` on **every single element (100% miss rate)** — amplifying `64` unique RoPE cache lines (`2 KiB`/step × 2 steps) into **`200,704` DDR4 line reads per user** (`3,136×` amplification!).

## 2. Exact Breakdown of `90.89 ms/user` by Opcode & DDR/KV Traffic

Over 2 decode steps (`56` layer passes), each user issues **`237,651` ROM constant-line reads** (verified exact against `atg.constant_lines = 475,302 = 2 × 237,651`), **`3,584` KV write bursts** (`7,168` 256-bit beats), and **`336` KV read bursts** (`10,752` 256-bit beats) — **`241,571` serialized DDR4 transactions/user**, implying **`37.62` cycles (`376 ns`) per unpipelined DDR4 round-trip**:

| Opcode / Traffic Source | Category | DDR4 Tx / User | Share | Est. Cycles / User | Est. `ms` / User |
|---|---|---:|---:|---:|---:|
| **`ROTQ` (RoPE Q — 1-line ROM cache thrash)** | `ROM_ROPE_THRASH` | **`172,032`** | **`71.21%`** | **`6,472,426`** | **`64.72 ms`** |
| **`ROTK` (RoPE K — 1-line ROM cache thrash)** | `ROM_ROPE_THRASH` | **`28,672`** | **`11.87%`** | **`1,078,738`** | **`10.79 ms`** |
| `NORM` + `POST` + `FINAL_NORM` (RMSNorm weights) | `ROM_SEQ` | `21,888` | `9.06%` | `823,501` | `8.24 ms` |
| `Q`/`K`/`V` biases (sequential ROM) | `ROM_SEQ` | `14,336` | `5.93%` | `539,369` | `5.39 ms` |
| `STORE` (KV DDR0 write bursts, 2 steps) | `KV_DDR` | `3,584` | `1.48%` | `134,842` | `1.35 ms` |
| `EMBED` + misc ROM headers | `ROM_SEQ` | `723` | `0.30%` | `27,202` | `0.27 ms` |
| `FETCH` (KV DDR0 read bursts, 2 steps) | `KV_DDR` | `336` | `0.14%` | `12,641` | `0.13 ms` |
| **Total per user (2 steps)** | — | **`241,571`** | **`100.00%`** | **`9,088,718`** | **`90.89 ms`** |

*(Caveat: on this 2-step fixture, KV traffic is only `1.6%` of DDR transactions. At long context lengths $T \gg 100$, KV `FETCH` grows linearly with $T$ and will become a larger share once RoPE thrashing is removed.)*

## 3. Projected Speedup from Fixing the Bottleneck (`ANALYTICAL_MODEL`)

| Fix | Per-User Time | `B=1` (2 dec) | `B=2` (4 dec) | `B=4` (8 dec) | Asymptotic Ceiling |
|---|---:|---:|---:|---:|---:|
| **Baseline (unfixed 1-line `r1_f2_rom`)** | `91.26 ms` | `244.4 ms` (`8.2 dec/s`) | `335.7 ms` (`11.9 dec/s`) | `518.2 ms` (`15.4 dec/s`) | `21.9 dec/s` |
| **Fix A: 2-line `r1_f2_rom` cache** (`+1` 512-bit reg, stops `cos`/`sin` ping-pong, `8×` fewer RoPE misses) | `24.81 ms` | `178.0 ms` (`11.2 dec/s`) | `202.8 ms` (`19.7 dec/s`) | `252.4 ms` (`31.7 dec/s`) | `80.6 dec/s` |
| **Fix B: 2 KiB (`32`-line) RoPE cache** (reads `32` lines once/step = `64` lines total) | `15.40 ms` | `168.5 ms` (`11.9 dec/s`) | `183.9 ms` (`21.8 dec/s`) | `214.7 ms` (`37.3 dec/s`) | `129.9 dec/s` |
| **Fix C: 2 KiB RoPE cache + shared lockstep ROM broadcast** (only KV + `EMBED` per user) | `1.62 ms` | `154.8 ms` (`12.9 dec/s`) | `156.4 ms` (`25.6 dec/s`) | `159.6 ms` (`50.1 dec/s`) | `>1,000 dec/s` *(short $T$; hits shared base + long-$T$ KV)* |

## 4. Test of the `B=4` Linear Prediction (`~517–518 ms`)

- **Linear prediction from physical `B=1` & `B=2`:** `15,330,544 + 4 × 9,088,718 = 51,685,416` cycles = **`516.85 ms` HW cycles (`518.21 ms` wall-clock, `64.78 ms/decision`, `15.44 dec/s`)**.
- **Honest status of `B=4` simulation check:** No full top-level `B=4` Verilator ATG simulation currently exists in the repo ([atg.cpp](../../hardware/r1_f2/atg.cpp) only compiles `B=1` and `B=2`; [R1_F2_B4_PREP.md](R1_F2_B4_PREP.md) lists full top-level `B=4` ATG simulation as an open pre-AWS blocker). Adding `r1_f2_read #(.LANES(8))` round-robin polling adds ~2–4 idle `PICK` cycles per miss (~1–2 ms extra at `B=4`), so unfixed `B=4` should land near `517–525 ms`. **Fixing `r1_f2_rom` (Fix A/B) should happen before any `B=4` AWS build.**
