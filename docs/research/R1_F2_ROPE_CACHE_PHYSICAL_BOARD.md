# Physical AWS F2 VU47P Silicon Verification: `b2_rope` (`2.05×` Speedup, `0` R1 DSPs) & Routed VU47P Characterization of `b4_rope`

**Date:** 25 December 2026 · **Grade:** `PHYSICAL_FPGA_SILICON` (`b2_rope`) + `ROUTED_VU47P_SIGNOFF` (`b4_rope`)
**Artifacts:** [Machine-Readable Ledger](R1_F2_ROPE_CACHE_PHYSICAL_BOARD.json) · [Archived Raw Board & Signoff Logs](f2_b2_rope_evidence/) · [Prior Uncached `B=2` Signoff & Board Run](R1_DIRECT32_LOG8_V2_B2_ROUTED_SIGNOFF.json) · [Pre-AWS RoPE Cache & `B=4` Sim](R1_F2_ROPE_CACHE_AND_B4_SIM.md) · [RTL (`rom.sv`)](../../hardware/r1_f2/rom.sv)
**Cloud Teardown (Operator-Verified via AWS CLI):** `0` active EC2 instances (`us-east-1`), temp S3 bucket `eml-r1-f2-rope-20261225104844-777772035765` deleted, private AFI `afi-0d085408f58572ef7` / `agfi-0d50b21ce49eafbc0` (`r1-b2-rope`) preserved in `available` state.

---

## Executive Summary

1. **`b2_rope` (`direct32_log8_v2_b2` + `R1_ROM_ROPE_CACHE=1`, `afi-0d085408f58572ef7` / `agfi-0d50b21ce49eafbc0`) closed 100 MHz VU47P physical timing on Pass 1 (`WNS = +0.006 ns, WHS = +0.002 ns, 0` failing endpoints, `0` R1 DSPs, `3` total shell DSPs) and passed `3/3` fresh physical `f2.6xlarge` reloads (`R1 PASS`, bit-exact tokens `[692, 151649]` & `[92, 609]`, `96,672,352` HBM2 weight beats, `0` PCIe/DMA/AXI errors).**
   - *Scoped signoff disclosure:* Every R1-scoped signoff gate passed (`physical = true`, `overridden_dpo = 0`, `REQP-1773 = 0`, `payload = 10,785/10,785` `+0.342 ns`, `r1_scope`: `0` critical CDC / `0/0/0` clock). As in prior F2 builds, the global shell-inclusive `direct32_signoff.py` script still returns raw `verdict = "FAIL"` solely on `aws_shell_scope` (`26` critical CDC, `35` no-clock, `883` unconstrained endpoints, `883` constant-clock exclusions).
2. **Real physical silicon speedup: `2.047×` faster wall-clock (`335.676 ms → 163.959 ms` median `launch_to_done_ms`) and `2.050×` fewer cycles (`33,507,980 → 16,342,626` cycles @ 100 MHz)** over uncached `B=2`, delivering **`40.99 ms/decision` amortized batch throughput (`24.40 decisions/s` — `2.98×` higher aggregate throughput than `B=1` Combo 1; note `40.99 ms/decision` is amortized across 4 batched decisions, not single-decision latency)** for **`+761` LUTs (`+0.142%` relative to uncached `B=2`, `+0.058%` of VU47P capacity)**, `-290` FFs, `+0` BRAM, `+0` URAM, `+0` DSPs, and **`9–11 W` avg (`11–12 W` max) post-run `Vccint`** (post-run rail telemetry, not synchronized active-decode power).
3. **Hardware `DDR0` aggregate counter check (identical across all 3/3 reloads):** Post-run `fpga-describe-local-image -S 0 -H -M` recorded `write-count = 134,225,007` (`134,217,839` host upload + **`7,168`** net R1 writes, exact 0-beat match vs Verilator's `kv_stores = 7,168`) and `read-count = 134,306,197` (`134,217,839` host verify + **`88,358`** net R1 DDR0 reads). *Attribution caveat:* Hardware `DDR0` counters report aggregate beats only and cannot independently split constant vs KV reads; the decomposition `88,358 = 74,022` cached constant lines `+ 14,336` KV reads (and `-84.43%` reduction vs `475,302` uncached constant lines) is attributed via our Verilator ATG model ([R1_F2_ROPE_CACHE_AND_B4_SIM.json](R1_F2_ROPE_CACHE_AND_B4_SIM.json)).
4. **`b4_rope` (`direct32_log8_v2_b4` + `R1_ROM_ROPE_CACHE=1`) fit and routed with `0` routing errors on VU47P (`1,407,873/1,407,873` nets, `72.56%` LUTs, `63.33%` URAM, `0` R1 DSPs / `3` shell DSPs, `0` R1 CDC/clock issues, `10,785/10,785` payload clean, `WHS = +0.004 ns`), but failed `100 MHz` setup timing (`WNS = -1.599 ns`, `TNS = -17,898.9 ns`, estimated `Fmax ≈ 86.2 MHz`).** The worst reported paths are **`88.5%` routing delay (`10.258 ns` route + `1.335 ns` logic)** originating from `CL_HBM/HBM_PRESENT_EQ_1.ref_guard/power_reset/arststages_ff_reg[7]/C` alongside Level-5/6 routing congestion clusters. Pass 2 (`SSI_ExtraTimingOpt`) was skipped because a ~5h directive-only re-route was judged unlikely to close `-1.599 ns / -17,899 ns TNS` within the 7h builder budget (unproven whether directive search alone could close it).

---

## 1. Physical `f2.6xlarge` Silicon Comparison (`3/3` Fresh Reloads Each, `100 MHz`, `0` R1 DSPs)

| Metric | `B=1` Combo 1 (`R1_DIRECT32_LOG8_V2`) | Uncached `B=2` (`afi-0ce7db6bc73b6413c`) | **NEW `b2_rope` (`afi-0d085408f58572ef7`)** | Delta (`b2_rope` vs Uncached `B=2`) |
|---|---:|---:|---:|---:|
| Reloads passed (`fpga-clear` + `fpga-load`) | `3/3` (`0x2f`) | `3/3` (`0x2f`) | **`3/3` (`0x2f`)** | Bit-exact `[692, 151649]` & `[92, 609]` |
| Decisions decoded (`2`/ctx, prompt len `1`) | `2` | `4` | **`4`** | Same `96,672,352` HBM2 weight beats |
| Median hardware cycles (`100 MHz`) | `24,419,262` | `33,507,980` | **`16,342,626`** | **`2.050×` fewer cycles (`-51.23%`)** |
| **Median `launch_to_done_ms`** | `244.411 ms` | `335.676 ms` | **`163.959 ms`** | **`2.047×` faster (`-51.16%`)** |
| **Amortized `ms / decision`** *(batch throughput)* | `122.206 ms` | `83.919 ms` | **`40.990 ms`** | **`2.047×` faster (`2.98×` vs `B=1`)** |
| **Aggregate throughput (`decisions/s`)** | `8.18 dec/s` | `11.92 dec/s` | **`24.40 dec/s`** | **`+104.7%` (`+198.1%` vs `B=1`)** |
| Total VU47P LUTs (`%` of `1,303,680`) | `236,992` *(r1_shell only)* | `535,278` (`41.06%`) | **`536,039` (`41.12%`)** | **`+761` LUTs (`+0.142%` vs B2 / `+0.058%` VU47P)** |
| Total FFs / BRAM36 / URAM / R1 DSPs (`total DSPs`) | `129,409 / 638 / 170 / 0` *(r1_shell)* | `383,656 / 241 / 368 / 0` (`3`) | **`383,366 / 241 / 368 / 0`** (`3`) | `-290` FFs, `+0` BRAM/URAM/DSP |
| Routed timing (`WNS` / `WHS`) | `+0.042 ns / +0.010 ns` | `+0.038 ns / +0.006 ns` | **`+0.006 ns / +0.002 ns`** | `0` failing endpoints (`978,824` setup) |
| Post-run `Vccint` (`fpga-describe-local-image -M`) | `10 W avg / 12 W max` | `9 W avg / 13 W max` | **`9–11 W avg / 11–12 W max`** | Post-run rail reading (not active-decode power) |

### Per-Reload Physical Board Log (`i-0ef2fddf32bdc17a5`, `agfi-0d50b21ce49eafbc0`, logs in [f2_b2_rope_evidence/board/](f2_b2_rope_evidence/board/))

| Reload | Status | Ctx 0 / Ctx 1 Tokens | HBM2 Weight Beats | Cycles (`100 MHz`) | `upload_ms` | `verify_ms` | **`launch_to_done_ms`** | Post-Run `DDR0` (`write` / `read`) | Post-Run `Vccint` (`last/avg/max`) |
|---:|---|---|---:|---:|---:|---:|---:|---|---|
| 1 | `0x2f` (`R1 PASS`) | `[692, 151649]` / `[92, 609]` | `96,672,352` | `16,342,626` | `4,392.85` | `4,001.25` | **`163.995 ms`** | `134,225,007` / `134,306,197` | `9 / 9 / 11 W` |
| 2 | `0x2f` (`R1 PASS`) | `[692, 151649]` / `[92, 609]` | `96,672,352` | `16,341,861` | `3,815.62` | `4,280.71` | **`163.506 ms`** | `134,225,007` / `134,306,197` | `11 / 11 / 12 W` |
| 3 | `0x2f` (`R1 PASS`) | `[692, 151649]` / `[92, 609]` | `96,672,352` | `16,343,257` | `4,175.85` | `4,151.14` | **`163.959 ms`** | `134,225,007` / `134,306,197` | `10 / 10 / 12 W` |

*Hardware `DDR0` beat accounting:* `constants.bin` (`8,589,941,672` bytes) accounts for `ceil(8,589,941,672 / 64) = 134,217,839` 64-byte AXI beats during host DMA upload and `134,217,839` during host DMA verify. Subtracting `134,217,839` from the post-run hardware counters yields exactly **`7,168` net R1 DDR0 writes** (matching Verilator's `kv_stores = 7,168`) and **`88,358` net R1 DDR0 reads**. Because `fpga-describe-local-image` reports aggregate DDR0 counters only, the split into `74,022` cached constant lines `+ 14,336` KV reads (and `-84.43%` reduction vs `475,302` uncached constant lines) is inferred from our bit-exact Verilator ATG simulation rather than measured separately by hardware sub-counters.

---

## 2. Live AWS F2 Guest Power-Telemetry Boundary (Item 7 Closure)

Live inspection of the two interfaces checked on `f2.6xlarge` (`i-0ef2fddf32bdc17a5`, [guest_telemetry_probe.log](f2_b2_rope_evidence/board/guest_telemetry_probe.log) and [reload_1..3.log](f2_b2_rope_evidence/board/reload_1.log)) confirmed:
- `/sys/class/hwmon` exposes **only `hwmon0 -> amd_energy`** (host AMD CPU energy; no FPGA board sensors appeared under `hwmon`).
- `sudo fpga-describe-local-image -S 0 -H -M` (run inside `board.sh` and post-run in `reload_1..3.log` after `sdk_setup.sh` puts the tool on `PATH`) reports **only `Power consumption (Vccint)` in integer watts (`Last / Average / Max`)**, excluding HBM2 stacks, DDR4 DIMM, VRM conversion losses, fans, and host rails.
- The current AFI executes one shot (`~164 ms` active decode vs `~8.3 s` host upload+verify per reload), and the `Vccint` readings above were sampled post-run. Under these inspected interfaces and this single-shot workload, **whole-board `J/token` and sustained active-decode power are not measured** and must not be compared directly against `nvidia-smi` whole-board GPU power.

---

## 3. Routed VU47P Post-Route Characterization of `b4_rope` (`direct32_log8_v2_b4`)

`build_hbm32.sh` (`R1_ROM_ROPE_CACHE=1`, `R1_PLACE_DIRECT=SSI_SpreadLogic_high`, Vivado v2025.2, `r7i.4xlarge` `i-00e3a05d6cdb177fd`, `ImplCL` `6h 01m 57s`, checkpoint SHA-256 `177d851ec1...7eed0c`, archived summaries in [f2_b2_rope_evidence/b4_rope/](f2_b2_rope_evidence/b4_rope/)) completed full placement, routing, and `direct32_signoff.py`:

| VU47P Metric (`b4_rope`, `direct32_log8_v2_b4`) | Measured Post-Route Value | Signoff Status |
|---|---:|---|
| Routable / fully routed nets (`routing errors`) | `1,407,873 / 1,407,873` (`0`) | **PASS** (fits & routes cleanly) |
| Total LUTs (`%` of `1,303,680`) | `945,895` (`72.56%`) | **PASS** (`30,620` LUTRAMs) |
| Total FFs (`%` of `2,607,360`) | `533,516` (`20.46%`) | **PASS** |
| RAMB36 / URAM288 (`scratch.ultra`) | `281` (`13.94%`) / `608` (`63.33%`, `[78,78,78,78]`) | **PASS** |
| K2 pairs / vectors / `R1_DSPs` (`total DSPs`) | `64` / `4` / **`0`** (`3` shell DSPs) | **PASS** |
| Payload endpoints (`10,785`) / `r1_scope` CDC & clock | `10,785/10,785` (`+0.327 ns`) / `0` CDC, `0/0/0` clock | **PASS** *(global shell-inclusive CDC/clock errors: `26`/`35`/`883`)* |
| Hold & pulse-width timing (`WHS` / `WPWS`) | **`+0.004 ns` (`0` failing)** / **`0.000 ns` (`0` failing)** | **PASS** |
| **Setup timing at `100 MHz` (`WNS` / `TNS`)** | **`-1.599 ns` / `-17,898.908 ns`** (`43,100` failing) | **FAIL** *(estimated `Fmax ≈ 86.2 MHz`, unverified until re-routed)* |

**Observed setup bottleneck (`core_timing_head.rpt`):**
- Worst reported path: `11.593 ns` data path = **`1.335 ns` logic (`11.5%`) + `10.258 ns` route (`88.5%`)**, originating from `WRAPPER/CL/CL_HBM/HBM_PRESENT_EQ_1.ref_guard/power_reset/arststages_ff_reg[7]/C` across 17 logic levels alongside Level-5/6 congestion clusters (`banks[2,5,6,10,14]`, `CL_HBM`, `ctx[3].engine`).
- **Why Pass 2 was skipped:** With `-1.599 ns` WNS and `43,100` failing setup endpoints (`-17,898.9 ns` TNS), a ~5h directive-only re-route was judged unlikely to close 100 MHz within the 7h builder budget and was skipped to conserve cloud spend (not proven impossible).
- **Candidate next engineering steps if `B=4` is pursued later:** (1) investigate replicating/pipelining the `ref_guard/power_reset` fanout across SLRs and easing Level-5/6 bank congestion, and/or (2) test an `80–85 MHz` clock recipe in Vivado (closure unverified until re-routed).
