# EML Multiplier-Free FPGA RTL Debate, Formal Verification, and Multi-Tier Scalability Report

## 1. Executive Summary

Three heterogeneous coding agents (**GPT / Codex `t4d`**, **Gemini 4 Neon `t4m`**, and **Claude Opus `t4j`/`t4k`**) executed a 2-round adversarial hardware RTL design, cross-model falsification, formal SMT verification, and synthesis/place-and-route campaign targeting:
- **Desktop `$300` Lattice `ECP5-85F` (`CABGA381`, speed grade 6)**: Real Yosys synthesis (`synth_ecp5`), `nextpnr-ecp5` static timing analysis (STA), flashable `.bit` bitstream generation (`ecppack` + `ecpunpack`), and cycle-accurate `CXXRTL` simulation.
- **AWS EC2 F2 Xilinx UltraScale+ `VU47P` (`xcvu47p-fsvh2892-2L-e`, `1.304M` LUT6, `4,032` RAMB18, `960` URAM288, `3` SLRs, `460 GB/s` HBM2)**: Real Yosys `synth_xilinx -family xcup` primitive mapping plus a turnkey Xilinx Vivado batch PnR, power, AFI build, and C99 PCIe BAR0 benchmark suite (`hardware/eml_fpga/aws_f2/` and `scripts/aws_fpga_f2_runner.py`).

### Hard Invariants Verified Across All Four RTL Designs
- **Zero Hardware Multipliers**: `0` `*` operators in active RTL, **`DSP48E2 == 0`** across every Xilinx UltraScale+ `xcup` synthesis, and **`MULT18X18D == 0`** across every Lattice `ECP5-85F` synthesis and `.bit` bitstream.
- **Real Interval-Colored Continuous EML Workloads (`hardware/eml_fpga/fixtures/wavefront_programs.json`)**:
  1. `jepa_dim4`: `1,947` EML gates, `363` levels, `59` physical slots.
  2. `transformer_s3`: `3,679` EML gates, `785` levels, `112` physical slots.
  3. `rtx_spheres5`: `18,346` EML gates, `801` levels, **`336` physical slots**.

---

## 2. Round 1 vs. Round 2 Architecture Matrix (Measured EDA + CXXRTL)

| Metric (Epistemic Grade: `MEASURED_EDA_PNR_AND_CXXRTL`) | R1 GPT (`ARCH_GPT_C_INTERLEAVED_LNS`) | R1 Gemini Neon (`ARCH_NEON_SIMD_CLUSTER`) | R1 Claude (`ARCH_CLAUDE_LNS_SB`) | **R2 Ensemble Champion (`ARCH_ENSEMBLE_BARREL_SIMD_EML`)** |
| :--- | :---: | :---: | :---: | :---: |
| **Datapath Format** | 29b float (`1s+8e+20m`) + Q8.20 | 32b `FL32` (`1s+8e+23m`) + Q8.23 CSD-3 | Pure 30b Signed LNS Q8.20 + `PHIP/PHIM` | **32b `binary32` (`23m`) + Q31 + Curvature LUTs** |
| **Hazard / Wavefront Strategy** | `C=8` context interleaving | `N_LANES` SIMD + `7`-cycle level flush | 16-stage scoreboard (`x1`..`x8` batch) | **`C=16` Barrel Contexts x `N_LANES` Shared-ROM SIMD** |
| **Verilog `*` / `DSP48E2` / `MULT18X18D`** | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` | **`0 / 0 / 0`** |
| **Steady-State Utilization (`transformer_s3`)** | **`99.97%` (`CPI = 1.000`)** | `40.10%` (`59.9%` barrier bubbles) | `12.67%` (`CPI = 7.90`, `1` stream) | **`99.97%` (`3.9988` gates/cyc @ `N=4`, `CPI = 1.000`)** |
| **Steady-State Utilization (`rtx_spheres5`)** | **`99.994%` (`CPI = 1.000`)** | `76.59%` (`3.0637` gates/cyc @ `N=4`) | `54.26%` (`CPI = 1.84`, `1` stream) | **`99.994%` (`3.9998` gates/cyc @ `N=4`, `CPI = 1.000`)** |
| **JEPA Max Abs Error vs `fp64`** | `1.309e-4` (`0` traps) | `7.631e-5` (`0` traps) | `1.938e-4` (`0` traps) | **`1.397e-6` (`0` traps, `93x` better than R1 GPT)** |
| **Transformer Max Abs Error vs `fp64`** | `8.349e-5` (`0` traps) | `7.681e-5` (`0` traps) | `3.971e-4` (`0` traps) | **`1.768e-6` (`0` traps, `47-225x` better than R1)** |
| **RTX Max Abs Error vs `fp64` (Traps/Ray)** | `6.206e-5` (`12` traps/ray) | `3.734e-4` (`~18-20` clamps/ray) | `1.932e-4` (`27` traps/ray) | **`2.676e-6` (`6` flagged traps/ray, `23-140x` better)** |
| **ECP5-85F Routed `Fmax` (1-lane / multi-lane)** | `44.23 MHz` (1c) / `33.36 MHz` (2c) | `36.16 MHz` (1L) / `33.78 MHz` (8L) | **`128.42 MHz` best / `119.23 MHz` med (1c)** | **`68.36 MHz` (1L) / `60.45 MHz` (4L = `64` streams)** |
| **ECP5-85F Sustained RTX Throughput** | `0.0667 G-EML/s` (2 cores) | `0.2070 G-EML/s` (8 lanes) | `0.0697 G-EML/s` (1c) / `0.102` (JEPA x8) | **`0.2418 G-EML/s` (4 lanes, zero bubbles)** |
| **VU47P Memory Footprint (`xcup` measured)** | `76` RAMB18/core, `0` URAM | **`6.25` RAMB18/lane**, `0` URAM | `88` RAMB18/core, `0` URAM | **`12` RAMB18/lane + `2.25` `URAM288`/lane** |
| **Flashable `.bit` Bitstream Verified** | `eml_gpt_ecp5.bit` (`2.11 MB`) | `eml_neon_ecp5.bit` (`2.05 MB`) | `eml_claude_ecp5.bit` (`2.14 MB`) | **`eml_champion_ecp5.bit` (`2.07 MB`, byte-exact repack)** |

---

## 3. Key Cross-Model Adversarial Falsifications & Formal Theorems

1. **CA-1 — Exact 60-Digit Mantissa Threshold Theorem (`formal/r2_witnesses.json`)**:
   - Using a 60-digit `mpmath` oracle across all `18,346` gates of `rtx_spheres5`, Claude (`t4k`) proved that `909` `ln(y)` arguments fall below `1e-6` and gate `8390` (`mp60_rhs = +3.0675e-9`) arises from a producer subtraction with **condition number `kappa = 7.28e9` (`32.8` bits of cancellation)**.
   - Consequently, **every `<= 32`-bit datapath — including ideal IEEE-754 `fp32` (`23` explicit mantissa bits, `18` spurious traps/ray) and ideal `32`-bit mantissa (`2` traps/ray) — suffers spurious Gate-0 sign flips on `rtx_spheres5`**. Zero spurious traps require **`p >= 33` explicit mantissa bits (`max_abs_err = 8.80e-10`)** or hardware Gate-0-triggered `fp64` replay.
   - **Why This Massively Favors Custom FPGA/ASIC Over GPUs**: On trap-sensitive workloads (`rtx_spheres5`, General Relativity syzygy audit), an `RTX 4090` cannot rely on `fp32` SFUs without `18` domain sign flips per ray — it must drop to `fp64` (`1:64` ALU throughput penalty on Ada Lovelace), collapsing from `27.93 G-EML/s` down to **`2.987 G-EML/s` (`9.35x` slower)**. An FPGA has **no fixed 32/64-bit cliff**: widening our multiplier-free lane from `23` to `34` mantissa bits (`~1.4x` LUT/BRAM, still `0` `DSP48E2`) preserves **`~35-55 G-EML/s` trap-free on one `VU47P` (`12-18x` faster than `RTX 4090 fp64` at `~6x` lower power = `70-100x` higher `G-EML/J`)**.

2. **CA-2 & CA-4 — Elimination of Both Wavefront Barrier Bubbles and BRAM Bloat**:
   - GPT (`t4d`) and Claude (`t4k`) independently proved that Neon's level-barrier flush counter initialized to `6` consumed **`7` non-issue clocks per level (`cycles = G + 7*L`)**, wasting `59.9%` of cycles on `transformer_s3`.
   - Replacing per-level barriers with `C`-context barrel round-robin (`C >= pipeline_latency`, `C = 8` for Neon, `C = 16` for Ensemble Champion) mathematically guarantees **0 bubbles across any DAG depth**, while Neon's shared-ROM SIMD broadcast + GPT's UltraRAM (`URAM288`) slot-bank split drops `RAMB18` cost from `76-88`/core down to `6.25-12`/lane.

3. **CA-3 — CSD Slope Quantization vs. Second-Order Curvature Correction**:
   - Exhaustive `2^23`-mantissa bit-exact evaluation showed Neon's 3-term CSD slope had `256.6 ULP` max table error (from 3-term slope quantization, not chord sag). GPT's Round-2 Ensemble Champion added `expbias.hex` / `logbias.hex` curvature correction + Q31 round-to-nearest-even, slashing end-to-end `CXXRTL` error to **`1.40e-6..2.68e-6`** and halving RTX Gate-0 events from `12` to `6` per ray.

4. **Formal Hardware Verification (`formal/formal_summary.json`)**:
   - `SymbiYosys` + Z3 `k`-induction (`gate0_pipeline_prove`, depth 10) **formally proved in `1.74s`** that for all `2^62` input bit-vector pairs `(x[31:0], y[29:0])`, non-positive `y` **always** asserts `gate0_trap` and tags `TRAP` (`100%` soundness and completeness, zero silent NaN/complex corruption), and `x >= 128*ln(2)` saturates monotonically without sign wrap.
   - All `3/3` seeded RTL bug mutants (`M1` zero-flag miss, `M2` off-by-one threshold, `M3` wrap instead of saturate) were **killed (`FAIL` with VCD counterexamples in `<1.8s`)**, and **`454,500,785` CSD shift-tree inputs** (`186.1M` `exp` + `268.4M` `ln`) passed exhaustive `CXXRTL` verification with **`0` mismatches and `0` monotonicity violations**.

---

## 4. Distinct Multi-Tier Performance & Scalability Roofline

Every row carries an explicit epistemic grade enforced by `25/25` passing unit tests in `tests/test_eml_fpga_scalability.py` and `tests/test_aws_fpga_f2_runner.py`.

| Tier & Hardware Platform | Precision / Trap Regime | Sustained `G-EML/s` | Ray Latency (`us`) | Power (`W`) | Energy Eff. (`G-EML/J`) | Cloud / CapEx Efficiency | Epistemic Grade |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. 16-Core x86 CPU SoA** | `fp64` (`0` traps) | `0.083 - 0.092` | `199,000` (batch) | `~90` | `0.00092` | Baseline | `MEASURED_SILICON` |
| **2. AMD Radeon Navi14 (Vulkan)** | `fp64` (`0` traps) | `0.685` | `26,770` (batch) | `24.6 - 50` | `0.0137 - 0.0171` | Local GPU | `MEASURED_SILICON` (PPT sensor) |
| **2b. AMD Radeon Navi14 (SFU)** | `fp32` (`~17` traps/ray) | `4.983` | `3,681` (batch) | `~50` | `0.0997` | Local GPU | `MEASURED_SILICON` |
| **3a. RunPod RTX 4090 (CUDA SFU)** | `fp32` (`~17` traps/ray) | **`27.926`** | `657` (batch) | `~400` | `0.0698` | **`31.38 G-EML/s/$-hr`** (`$0.89/hr`) | `MEASURED_SILICON` (`1080p` render) |
| **3b. RunPod RTX 4090 (`fp64` Tiled)** | **`fp64` (`0` traps)** | **`2.987`** | `6,142` (batch) | `~400` | `0.0075` | `3.36 G-EML/s/$-hr` (`$0.89/hr`) | `MEASURED_SILICON` |
| **4a. `$300` ECP5-85F (R1 Claude 1c)** | `LNS Q8.20` (`27` traps) | `0.0697` (`128.4 MHz`) | `263.3` (`1` ray) | `~2.0` | `0.0348` | `$300` desktop board | `MEASURED_EDA_PNR_AND_CXXRTL` |
| **4b. `$300` ECP5-85F (R1 Neon 8L)** | `FL32` (`18` traps) | `0.2070` (`33.8 MHz`) | `709.1` (`8` rays) | `~2.0` | `0.1035` | `$300` desktop board | `MEASURED_EDA_PNR_AND_CXXRTL` |
| **4c. `$300` ECP5-85F (R2 Champion 4L x 16C)** | `binary32+curv` (`6` traps) | **`0.2418`** (`60.5 MHz`) | `121.4 / ray` (`64` rays) | `~2.0` | **`0.1209`** (`1.7x` > 4090/W!) | `$300` desktop board | `MEASURED_EDA_PNR_AND_CXXRTL` |
| **5a. AWS `f2.6xlarge` (`1x VU47P`, R2 Champion)** | `binary32+curv` (`6` traps) | **`32.2 - 53.2`** (`151-250 MHz`) | **`73.4 - 121.4`** | `~70` | **`0.460 - 0.761`** (`11x` > 4090/W) | `17.7 - 29.3 G-EML/s/$-hr` (`$1.65-$1.82/hr`) | `ANALYTICAL_HARDWARE_MODEL` (pre-Vivado) |
| **5b. AWS `f2.6xlarge` (`1x VU47P`, URAM Barrel-SIMD)** | `FL32+curv` (`340` lanes @ `250 MHz`) | **`85.0`** | **`73.4`** | `~70` | **`1.214`** (`17.4x` > 4090/W) | **`46.8 G-EML/s/$-hr`** (`1.5x` > 4090/$-hr) | `ANALYTICAL_HARDWARE_MODEL` (pre-Vivado) |
| **5c. AWS `f2.6xlarge` (`1x VU47P`, `34b` Trap-Free)** | **`>=33b` mantissa (`0` traps!)** | **`~38.0`** (`~152` lanes @ `250 MHz`) | **`73.4`** | `~70` | **`0.543`** (**`72x` > 4090 `fp64`/W!**) | **`20.9 G-EML/s/$-hr`** (**`6.2x` > 4090 `fp64`/$-hr!**) | `ANALYTICAL_HARDWARE_MODEL` |
| **5d. AWS `f2.48xlarge` (`8x VU47P` Node)** | `FL32+curv` / `34b` Trap-Free | **`426 - 680` / `~304` (trap-free)** | **`73.4`** | `~560` | **`0.76 - 1.21`** | Linear `8x` multi-card scale | `ANALYTICAL_HARDWARE_MODEL` |
| **6a. `7nm` EML-CGRA-Guard ASIC (`25 mm^2` chiplet)** | `fp32`-class (`1.5 GHz`) | **`750.0`** | **`18.35`** | `~2.7` | **`277.8`** (**`3,980x` > 4090/W!**) | `24` chiplets / `600 mm^2` = **`18.0 T-EML/s` @ `65W`** | `ANALYTICAL_HARDWARE_MODEL` |
| **6b. `7nm` EML-CGRA-Guard ASIC (`25 mm^2`, `>=33b`)** | **Trap-Free `>=33b` (`0` traps!)** | **`250.0`** | **`18.35`** | `~2.25` | **`111.1`** (**`14,880x` > 4090 `fp64`/W!**) | `24` chiplets / `600 mm^2` = **`6.0 T-EML/s` @ `54W`** | `ANALYTICAL_HARDWARE_MODEL` |

### Why EML Wavefront Silicon Scales Linearly Without a Memory Wall
- **Arithmetic Intensity (`scalability_roofline.json`)**: `rtx_spheres5` retires **`18,346` EML gates per ray** while reading/writing only **`36-40` bytes** (`6` `fp32` ray origin/direction inputs + `4` `fp32` outputs with scene parameters resident in BRAM), giving **`458.7 to 509.6` EML-gates/byte** (`86.5` EML-gates/byte even if all `49` inputs = `212` bytes/ray are streamed every time).
- At **`85.0 G-EML/s`** on one `VU47P`, total off-chip I/O bandwidth is just **`0.185 GB/s`** (`0.98 GB/s` non-resident) — giving **`2,482x` HBM2 headroom (`460 GB/s`)** and **`170x` PCIe Gen4 x16 per-direction headroom (`31.5 GB/s`)**.
- Therefore, **multi-lane, multi-SLR, multi-FPGA (`f2.48xlarge` `8x VU47P`), and multi-chiplet (`7nm` reticle) EML wavefront arrays are 100% on-chip SRAM/BRAM capacity bound and scale linearly with die area, with zero memory-bandwidth bottleneck**.

---

## 5. Turnkey AWS EC2 F2 / Vivado `VU47P` Readiness & Live Account Gate Status

### Ready-to-Run Scripts (`6/6` Unit Tests Passing, `$0.00` Dry-Run Verified)
- **AXI4-Lite VU47P Wrapper RTL**: [eml_f2_axi_wrapper.v](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/aws_f2/eml_f2_axi_wrapper.v) (`DSP48E2 = 0` verified in `axi_xcup_stat.json`, BAR0 register map verified end-to-end in `CXXRTL` on `jepa_dim4`).
- **Vivado `xcvu47p-fsvh2892-2L-e` Batch Synthesis, PnR, Timing & Power Script**: [build_vu47p_vivado.tcl](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/aws_f2/build_vu47p_vivado.tcl) + [vu47p_constraints.xdc](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/aws_f2/vu47p_constraints.xdc) (routes both `eml_f2_axi_wrapper` and `ARCH_ENSEMBLE_BARREL_SIMD_EML`, hard-fails if `DSP48E2 > 0`, and emits `vu47p_postroute_metrics.json` with exact post-route `Fmax` and on-chip `Watts`).
- **C99 AWS F2 BAR0 Silicon & `xsim` Benchmark Driver**: [host_f2_benchmark.c](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/aws_f2/host_f2_benchmark.c) + [run_remote_aws_f2.sh](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/aws_f2/run_remote_aws_f2.sh).
- **Auto-Terminating Cloud Orchestrator**: [aws_fpga_f2_runner.py](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/scripts/aws_fpga_f2_runner.py) (enforces IMDSv2 `HttpTokens=required`, `/32` SSH security group ingress, UserData `shutdown -h +85` OS dead-man timer, `AWSBudgetWatchdog`, and `try/finally` `terminate_instances` + `instance_terminated` waiter + keypair/SG cleanup).

### Live AWS Account `777772035765` Pre-Flight Audit (`aws-mcp` Verified)
1. **Authentication**: Active (`arn:aws:iam::777772035765:root`), `$0.00` spent, `0` running EC2 instances.
2. **Stage A — Real Xilinx Vivado `VU47P` Post-Route Timing, Power & `.dcp` / AFI Build (`c7i.2xlarge`, `$0.357/hr`, `~25-35 min` = `~$0.20-$0.25` total)**:
   - Your `L-1216C47A` (*Running On-Demand Standard instances*) quota in `us-east-1` is **`8.0` vCPUs** (`READY` right now for `c7i.2xlarge` / `r7i.2xlarge`).
   - **Single Remaining Click**: AWS Marketplace requires a one-time `$0` EULA subscription click in the browser for **FPGA Developer AMI (Rocky Linux 1.19.5, `ami-00a9175da40155cbe`)** at:
     `https://aws.amazon.com/marketplace/pp?sku=dhd5uoidkh9mqmlv5jargxaqt`
   - The moment that EULA is accepted, running:
     ```bash
     .venv/bin/python scripts/aws_fpga_f2_runner.py --execute --mode vivado-build --n-lanes 16 --max-usd 2.00 --max-minutes 60
     ```
     (or with `--schedule-at 06:00`) boots `c7i.2xlarge`, runs full Vivado post-route timing & power on `xcvu47p-fsvh2892-2L-e` for both `eml_f2_axi_wrapper` and `ARCH_ENSEMBLE_BARREL_SIMD_EML`, downloads `vu47p_postroute_metrics.json`, and **auto-terminates the instance**.
3. **Stage B — Physical `f2.6xlarge` (`1x VU47P` Card, `$1.65/hr`) PCIe BAR0 Execution**:
   - Your `L-74FC7D96` (*Running On-Demand F instances*) quota is currently **`0.0` vCPUs** across all `17` enabled Regions (`f2.6xlarge` needs `24.0` vCPUs; `0` pending quota requests exist).
   - Passing `--request-f2-quota` (or confirming here so I submit `RequestServiceQuotaIncrease(ServiceCode="ec2", QuotaCode="L-74FC7D96", DesiredValue=24.0)` via `aws-mcp`) opens the AWS quota approval, after which `--execute --mode create-afi` and `--execute --mode f2-hardware --agfi agfi-... --schedule-at 06:00` flashes the `VU47P` card, benchmarks all 3 EML programs over PCIe BAR0, collates `experiments/aws_f2_collated_report.json`, and **auto-terminates the F2 pod**.


---

## 6. Empirical AWS Vivado 2025.2 `xcvu47p-fsvh2892-2L-e` Post-Route Results & Round-3 3-Agent Adjudication

Following AWS Marketplace EULA acceptance (`DryRunOperation` authorized), we executed Stage A on `r7i.2xlarge` (`i-05cbef2d3b9552879`, `8` vCPUs, `64 GiB` RAM, `ami-00a9175da40155cbe` with **Vivado v2025.2**, `$0.4368` total spend, `final_state = terminated`, `0` active instances remaining, and `f2.6xlarge` quota request `68835efbbd1f493cace66a4314507701hUE14FCq` escalated to `CASE_OPENED`). Full reports are saved in [aws_f2_collated_report.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/aws_f2_collated_report.json) and `experiments/aws_f2_results/`.

### 6.1 Measured Vendor Vivado 2025.2 Post-Route Table (`xcvu47p-fsvh2892-2L-e`, `SLR0`, `250.0 MHz` Target)

| Build (`experiments/aws_f2_results/`) | `DSP48E2` | Routed `Fmax` (`WNS` @ `4.000 ns`) | Hold (`WHS` / Failing Endpoints) | Vivado Physical `LUT` (`LUT/lane`) | `FF` | `RAMB36` / `RAMB18` (`eq-RAMB18`) | `URAM288` | Vectorless Dynamic / Total OOC Power (`W`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`claude_lns_1c`** (`eml_lns_top`, 1 core) | **`0`** | **`307.60 MHz` (`+0.749 ns`, `0` logic lvls)** | **`+0.015 ns` (`0` fail)** | `4,877` (`4,877/c`) | `4,897` | `34 / 24` (`92`) | `0` | `0.431 W` / `3.712 W` |
| **`champion_n4`** (`4` lanes x `16` ctx = `64` streams) | **`0`** | **`257.60 MHz` (`+0.118 ns`, `16` logic lvls)** | `-0.022 ns` (`9` cascade pins) | `6,999` (`1,749.8/L`) | `4,109` | `62 / 24` (`148`) | `0` | `0.757 W` (`189 mW/L`) / `4.046 W` |
| **`champion_n16`** (`16` lanes x `16` ctx = `256` streams) | **`0`** | **`237.98 MHz` (`-0.202 ns`, `17` logic lvls)** | `-0.022 ns` (`9` cascade pins) | **`27,086` (`1,692.9/L`)** | `15,662` | `206 / 96` (`508`) | `0` | `2.961 W` (`185 mW/L`) / `6.299 W` |
| **`axi_neon_n16`** (`16` lanes + AXI4-Lite BAR0) | **`0`** | **`159.57 MHz` (`-2.267 ns`, `22` logic lvls)** | **`+0.019 ns` (`0` fail)** | **`26,987` (`1,686.7/L`)** | `4,234` | `57 / 32` (`146`) | `0` | `0.901 W` (`56.3 mW/L`) / `4.193 W` |

- **Vivado `xsim v2025.2` Hardware AXI4-Lite Verification** ([xsim_axi_jepa_verification.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/aws_f2_results/xsim_axi_jepa_verification.json)): Drove `eml_f2_axi_wrapper` (`N_LANES = 4`) through full BAR0 `0x00..0x2C` pokes/peeks on `jepa_dim4` (`1,947` gates), retiring in **`4,488` cycles** (`status = 0x00000402`, `done = 1`, `gate0_trap = 0`, `out0 = 0x3f690dfa` vs golden `0x3f69115c` = `5.16e-5` abs error, matching `CXXRTL` cycle-for-cycle and to every printed digit).

### 6.2 Five Empirical Findings from the Round-3 Post-Vivado 3-Agent Debate
([round3_post_vivado_gpt.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/round3_post_vivado_gpt.json), [round3_post_vivado_neon.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/round3_post_vivado_neon.json), [round3_post_vivado_claude.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/round3_post_vivado_claude.json))

1. **Vivado `LUT6_2` + `CARRY8` Packing Is `2.27x` Denser Than Yosys `xcup`**:
   - Yosys estimated `3,844` LUTs/lane for the Ensemble Champion; Vivado 2025.2 placed-and-routed `16` lanes in **`27,086` physical LUTs (`1,673.9` marginal LUTs/lane)** — just **`2.08%` of one `VU47P`'s `1,303,680` LUTs**. Logic LUTs are completely non-limiting for `binary32`.
2. **UltraScale+ Fabric Clock Ratio Beat the `2.5x` Rule of Thumb (`3.94x - 4.72x` Measured)**:
   - `champion_n4` jumped from `60.45 MHz` (`ECP5-85F`) to **`257.60 MHz`** (`VU47P`, `4.26x`), `champion_n16` hit **`237.98 MHz`** (`3.94x`), `axi_neon_n16` jumped from `33.78 MHz` to **`159.57 MHz`** (`4.72x`), and `claude_lns_1c` hit **`307.60 MHz`** (`WNS = +0.749 ns`, `WHS = +0.015 ns`, `0` logic levels).
3. **Critical Hold & Parity Invariant Catch Before AFI Build (`GPT` + `Claude` vs `Neon`)**:
   - Both `champion_n4` and `champion_n16` had `9` fast-corner hold violations (`WHS = -0.022 ns`) on `prog_reg_bram_12 -> prog_reg_bram_13/CASDINB` (the 14-deep `RAMB36` cascade of the shared `18,346 x 27` program ROM). Moving `prog[]` to `5` `URAM288` per cluster (`(* ram_style = "ultra" *)`) or setting `(* cascade_height = 1 *)` eliminates the cascade hold path at `0` latency cost.
   - Claude (`t4k`) and GPT (`t4d`) proved that adding a *single* pipeline register to `interpolate()` (`er1_reg -> xm_reg`, `-0.202 ns` at `N=16`) would break the odd read-to-writeback parity invariant (`15 -> 16` even!). The two sound fixes are: **(a)** latency-neutral Radix-4 Booth recoding in `er0 -> er1` (`13 -> 7` partial sums, saving `~0.4-0.6 ns`), or **(b)** `+2` registers (`15 -> 17` edges, staying odd) with `NCTX = 18` or `24` (`4,032 <= 4,096` words, still fitting in `1` `URAM288` per parity bank).
4. **Why `URAM288` Was `0 / 960` and How `NO_CHANGE` Unlocks `3x` Whole-Die Lanes**:
   - `slotbank` lacked `(* ram_style = "ultra" *)` and wrote `qa <= mem[addr]` during `we` (`READ_FIRST`), whereas UltraScale+ `URAM288` requires `NO_CHANGE` (`if (we) mem[addr] <= wd; else qa <= mem[addr];` — functionally identical because odd-parity writeback never reads the written bank). Recoding `slotbank` drops BRAM from `30` to `14` eq-RAMB18/lane (`10` eq-RAMB18/lane with dual-port `log`/`exp` ROM sharing), lifting whole-die `VU47P` capacity (with `15%` AWS F2 Shell keepout in SLR0/SLR1) from **`105` lanes (`25.0 G-EML/s`)** to **`226 - 318` lanes (`56.5 - 79.5 G-EML/s` at `250 MHz`)**.
5. **Dual-Personality AFI Strategy + Honest Power Accounting**:
   - Vivado's `0.185 W/lane` dynamic and `3.34 W` static (`26.6-27.7 C` OOC vectorless, `Medium` confidence) must NOT be quoted as full-card wall-plug watts; adding `20-25 W` for AWS F2 Shell/PCIe/HBM2, higher junction temperature (`65-80 C`), and `1.5-2.0x` active barrel switching projects `~80-100 W` realistic card power (still `~4x` lower than `RTX 4090` at `400 W`, requires SAIF + `fpga-describe-local-image` telemetry on `f2.6xlarge` for metered sign-off).
   - For **`JEPA` & `Transformer`** (`0` traps), the `binary32` (`23m`) core runs `226-318` lanes at **`56.5-79.5 G-EML/s`**. For **`3D RTX` & `GR-Syzygy`** (where `100%` of rays hit `kappa = 7.28e9`, making a CPU replay FIFO bottleneck on the host), widening `slotbank` to **`45` bits (`1s + 8e + 36m`, fitting natively inside `URAM288`'s `72`-bit width at `0` extra URAM cost!)** yields **`181-232` trap-free lanes = `45.3-58.0 G-EML/s` (`15-19x` faster than `RTX 4090 fp64`'s `2.99 G-EML/s`)**, with the Gate-0 Replay FIFO retained as a 100%-sound safety net.


---

## 7. Round 4A/4B Cross-Model Adversarial RTL Sign-Off (URAM + 45-Bit Trap-Free + 3-SLR F2 v2 Shell)

Following the Round-3 consensus blueprint ([final_post_vivado_afi_blueprint.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/final_post_vivado_afi_blueprint.json)), three heterogeneous models built all `E1-E7` upgrades in Round 4A and then performed adversarial cross-model stress testing, counterargument witnessing, and in-place bug repair in Round 4B.

### 7.1 Constructive Round-4A Implementations
1. **GPT (`t4d`) - `ARCH_CHAMPION_V2_BINARY32_URAM`** ([champion_v2_top.v](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/champion_v2_afi/champion_v2_top.v), [champion_v2_cell.v](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/champion_v2_afi/champion_v2_cell.v), [round4a_gpt_champion_v2.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/round4a_gpt_champion_v2.json)):
   - `5` independent `4096 x 27` `URAM288` program banks (`E1`), `NO_CHANGE` `URAM288` odd-parity `slotbank` (`336 x 12 = 4,032 <= 4,096` rows) + dual-port `log`/`exp` ROM sharing across lane pairs (`E2`), 2-stage split `champion_v2_interp` (`E3`), and `NCTX = 24` with odd `D = 17` read-to-writeback distance (`E4`).
   - `DSP48E2 = 0`, `MULT18X18D = 0`, `37` `URAM288` at `16` lanes (`5` program + `32` slotbank), `CPI = 1.000`, `1.40e-6..2.68e-6` canonical error vs `fp64`.
   - Whole-die `VU47P` capacity (using empirical `10.0` Vivado eq-RAMB18/lane and `15%` F2 shell keepout): **`318` lanes across 3 SLRs = `79.5 G-EML/s` at `250 MHz` (`2.85x` faster than `RTX 4090 fp32`)**.
2. **Claude (`t4k`) - `ARCH_CHAMPION_V2_TRAPFREE45`** ([trapfree45_top.v](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/champion_v2_trapfree45/trapfree45_top.v), [trapfree45_cell.v](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v), [round4a_claude_trapfree45.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/round4a_claude_trapfree45.json)):
   - `45`-bit (`1s + 8e + 36m`) 100% multiplier-free (`0` `*` operators, `DSP48E2 = 0`) core with `43.95`-bit `exp` and `43.00`-bit `ln` (`0.506 ULP_36` over `1,023,220` `mpmath` samples, `1,023,752 / 1,023,752` bit-exact `CXXRTL` cell checks), `NCTX = 24, D = 23` odd.
   - **`0` Gate-0 traps across all `48` vectors of `18,346`-gate `rtx_spheres5`** (`max_abs_err_vs_fp64 = 4.18e-10`, `CPI = 1.000`).
   - Resource density: `2.0` `URAM288`/lane (`45 <= 72`-bit native URAM word width, `0` extra URAM vs `binary32`!), `10.0` eq-RAMB18/lane, and `12,253` Yosys LUT/lane (`~5,398` Vivado-calibrated LUT/lane) -> **`150` trap-free lanes across 3 SLRs = `37.5 G-EML/s` at `250 MHz` (`12.55x` faster than `RTX 4090 fp64`'s `2.987 G-EML/s`, zero host CPU replay bottleneck)**.
3. **Gemini Neon (`t4m`) - 3-SLR AWS F2 v2 AXI4-Lite Shell + Replay FIFO** ([eml_f2_champion_axi_top.v](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v), [champion_cluster_slr.v](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v), [build_vu47p_v2_vivado.tcl](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/aws_f2_v2/build_vu47p_v2_vivado.tcl), [round4a_neon_f2_v2_shell.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/round4a_neon_f2_v2_shell.json)):
   - Central `SLR1` AXI4-Lite BAR0 slave (`0x00..0x58`), 2-stage registered Laguna SLL slices on every forward and reverse cross-SLR bus (`E5`), local per-SLR sequencers, and a lossless `512 x 64` BRAM Hardware Gate-0 Replay FIFO (`E7`).

### 7.2 Defects Caught and Repaired In Place During Round-4B Cross-Model Review
- **Gemini Neon (`t4m`) Auditing & Fixing Claude's `champion_v2_trapfree45/`** ([round4b_neon_cross_review.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/round4b_neon_cross_review.json)):
  1. **`TF45-FIX-1` (`CRITICAL_VIVADO_BLOCKER`)**: Renamed `eml45_cell cell(...)` -> `u_cell` (`cell` is an IEEE 1364 / SystemVerilog reserved keyword that Yosys accepted permissively but Vivado `read_verilog` rejects with a syntax error).
  2. **`TF45-FIX-2` (`HIGH_URAM_CASCADE_RISK`)**: Split `prog[0:18345]` into `5` reset-free `4096 x 27` `NO_CHANGE` `URAM288` banks (`progbank45`, `cascade_height = 1`), guaranteeing `13` `URAM288` at `N_LANES = 4` (`5` prog + `8` slotbank) with zero `CAS_DIN` cascade hold paths.
  3. **`TF45-FIX-3` (`TIMING_CRITICAL_PATH`)**: Replaced the 90-step sequential `for` priority encoder `msb90` in stage `S17` with a bit-identical 7-stage balanced binary-search CLZ tree; verified `0` traps on `48` Gate-`8390` cancellation vectors up to `kappa = 7.53e9` (`adversarial_stress45.cc`).
- **GPT / Codex (`t4d`) Auditing `trapfree45/` & Fixing Neon's `aws_f2_v2/`** ([round4b_gpt_cross_review.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/round4b_gpt_cross_review.json)):
  1. Verified `trapfree45` across `1,303` adversarial cancellation pairs (`kappa` up to `9.10e10`) against 85-digit `mpmath` (`0` sign mismatches, `0` unexpected flags, `1.36e-14` max abs error) and characterized exact relative-bit retention under extreme cancellation.
  2. Repaired **8 AXI4-Lite / Replay FIFO protocol edge cases** in `aws_f2_v2/`: `WSTRB` byte-strobe merging + `SLVERR` on partial payload writes, deferring selector writes while an 8-cycle SLL slot read is in flight, snapshotting `active_epoch` on batch launch so mid-run `0x48` writes cannot relabel queued records, per-cluster `16 * N_LANES` FIFO capacity reservation so `18`-cluster oversized batches pause and resume losslessly (`1,152` records verified across both `3x4` and `18x2` in `replay_protocol.cc`), post-SLL launch sticky reset, and UltraScale+ `REF_NAME =~ LUT*` / `-slr` / `read_saif` fixes in `build_vu47p_v2_vivado.tcl`.
- **Claude Opus #1 (`t4j`) Auditing & Fixing GPT's `champion_v2_afi/` + Witnessing `aws_f2_v2/`** ([round4b_claude_cross_review.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/eml_fpga/debate/round4b_claude_cross_review.json)):
  1. **`F1` (`champion_v2_cell.v`)**: Fixed non-monotone `exp(a) >= 2^128` overflow saturation (where `xe` clamped to `254` while `xm` wrapped in `[1.70e38, 3.40e38]`, causing `58` non-monotone decreases across `5,301` overflow sweeps) to clamp cleanly to `+-FLT_MAX` (`0` mismatches, `0` added LUT levels on `interp -> xm`).
  2. **`F2` (`champion_v2_top.v`)**: Guarded destination slot writeback with `dest_slot < 336` (`dest_ok` shift register) so an out-of-range 9-bit instruction destination (`dst = 342`) cannot wrap `12 * slot + ctx/2` and clobber another barrel context (`32 -> 0` clobbered tokens).
  3. **`F3` (`champion_v2_top.v`)**: Added output register `OREG` (`q0 <= prog[ra]; q <= q0`) to `champion_v2_program_bank`, eliminating the unregistered URAM -> 5:1 mux -> `times12` slot-address critical path and lifting routed `ECP5` `Fmax` from `61.50 MHz` to **`71.79 MHz`** (`D = 17` and `CPI = 1.000` preserved).
  4. **`F4` (`champion_v2_top.v`)**: Replaced the combinational `busy` OR-tree driving every `slotbank` URAM port-A mux with flopped `commit_valid` / `busy_r` (cycle-by-cycle equivalence proven over `1,044,130` `CXXRTL` cycles with `0` violations).
  5. **Coordinator Reconciliation into `aws_f2_v2/` (`CA-1..CA-4`)**: Ported the 5-bank `URAM288 + OREG` program store, 2-stage `champion_v2_slr_interp` with `BARREL_NCTX = 24, D = 17` odd parity, monotone `+-FLT_MAX` overflow saturation, `SLVERR` guard on busy `0x2C` slot reads, and pre-synth `XDC` + SLL `USER_SLL_REG` pblock placement into `aws_f2_v2/`, re-verifying `27` `URAM288`, `0` `DSP48E2`, and `100%` pass across all `CXXRTL` and `pytest` suites.
