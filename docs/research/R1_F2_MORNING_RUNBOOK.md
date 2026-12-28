# R1 F2 morning run

**Build Option A first.** Keep guarded `direct32_log8_v2`, B=1, H0. The [three successful runs](R1_DIRECT32_LOG8_V2.md#physical-aws-f2-build-and-board-run--21-december-2026) measured the **old** image at 237.985 ms median. Replaying `afi-0204ef99f0276117b` / `agfi-0cc6467295a5605cf` only measures that baseline. A changed design needs a fresh route, review and new private AFI.

## Combo 1 local qualification · 22 December 2026

Both K2 halves register the rounded, clipped byte with its weights and tags. A bubble contributes zero and cannot clear the dot. The v2 overlay and wide replay enable `R1_SCRATCH_L2` to register the selected 64-bit word after the 309-bank mux. XPM reads remain one-cycle `read_first`. BIAS overlaps the extra cycle with the ROM lookup. Direct32 and Log8 v1 retain L=1.

Local `R1_LOG8_V2=1` replays with `hardware/r1_f2/log8/wide.sh` matched [the archived v2 trace](R1_DIRECT32_LOG8_V2.json) byte for byte across 56 layers and two 151,936-logit vectors. First layer took 207,134 clocks. System and ATG returned 692 and 151649 with all 32 port counts unchanged (96,672,352 beats). ATG rejected ROM and weight errors at cycles 11 and 13,639.

| Replay | Archived cycles | Combo 1 cycles | Delta |
|---|---:|---:|---:|
| System | 12,781,179 | 13,465,465 | +684,286 (+5.35%) |
| ATG | 14,639,573 | 15,322,210 | +682,637 (+4.66%) |

System finished 24 cycles above the 13,465,441 projection. All 3,226 bank waves added one clock each. READ_WAIT added 676,608 clocks as projected. The remaining difference came from IDLE (+9), ROM_WAIT (+12) and vector execution (+3 beyond the 226 scan fills).

The standalone Yosys K2 bank gained 531 FFs (6,345 total) and mapped to 10 URAMs and zero DSPs. B=4 mapped to 16 URAMs and zero DSPs. These checks use local RTL and a behavioral XPM model. Confirm 618 wide scratch RAMB36E2s and timing on a fresh route. Review `{core,main,hbm}_neg_setup.rpt` alongside the top-128 reports.

## Dry run on the workstation

Use Bash at the committed repo root, Python 3.11+, and a clean [aws-fpga](https://github.com/aws/aws-fpga/tree/c0671419010779e0ebcc136987ba2c8fd167b063) checkout. Set `HDK` to its absolute `hdk` directory. Set `PORTS` to the Log8 manifest and port directory and `FIXTURE` to the directory containing constants.bin. They can be the same.

```bash
check=hardware/r1_cloud/preflight_morning.sh
bash "$check" --offline build "$HDK"
bash "$check" --offline board "$HDK"
```

Offline checks stage a disposable copy and verify pinned source hashes. Board mode also hashes every input. For login and Git pin checks, export `AWS_REGION ACCOUNT AMI SUBNET SG KEY_NAME` for the selected phase and approved account. Use a Vivado 2025.2 builder AMI or F2 runtime AMI with Python 3.11+, cloud-init, working sudo, enough disk, restricted SSH and delete-on-termination volumes. Confirm quotas, subnet availability, cost limit and SSH access first. Board mode also requires exported `AFI AGFI` for the approved image.

```bash
bash "$check" build "$HDK"
# Only after separate board approval, with runtime settings
bash "$check" board "$HDK"
```

The checker only reads STS and, for board mode, EC2 image metadata. **No launch or termination is executed.** For one approved phase, review the printed type and timer, then copy its single `TYPE=... MINUTES=... && ID=$(aws ec2 run-instances ...)` line. Save the ID immediately. The [EC2 shutdown setting](https://docs.aws.amazon.com/cli/latest/reference/ec2/run-instances.html) requests termination on guest shutdown. Verify `sudo cat /run/systemd/shutdown/scheduled` immediately after login. If missing, use the printed termination command immediately. Keep an independent local timer for 240 minutes on r7i.4xlarge or 45 minutes on f2.6xlarge. Cloud-init or guest failure can defeat scheduled shutdown.

## On each fresh host

Set `HOST` locally to the verified SSH destination. Transfer the committed sources, then prepare the pinned checkout on the host.

```bash
git archive HEAD 'hardware/r1*' 'hardware/qwen*' hardware/eml_training/b2_claude_hbm_streamer | ssh "$HOST" 'mkdir ~/r1 && tar -xC ~/r1'
ssh "$HOST" 'git clone https://github.com/aws/aws-fpga.git ~/aws-fpga && git -C ~/aws-fpga checkout --detach c0671419010779e0ebcc136987ba2c8fd167b063'
```

**Builder only**, from SSH, with Vivado 2025.2 on PATH and its license available

```bash
(cd "$HOME/aws-fpga" && source hdk_setup.sh && cd "$HOME/r1" && bash hardware/r1_cloud/build_hbm32.sh "$HDK_DIR" "$HOME/r1-out" direct32_log8_v2)
```

Save `~/r1-out` and the DCP named in `checkpoint.sha256` off-host even on failure. Check the digest against `signoff/verdict.json`. The script stops at audit. Terminate the builder before waiting for any image.

| Evidence | Archived R1 | Archived shell | New R1 required |
|---|---:|---:|---:|
| Critical CDC | 8 | 26 | 0 |
| no_clock | 0 | 35 | 0 |
| constant_clock | 0 | 0 | 0 |
| unconstrained_internal_endpoints | 0 | 883 | 0 |

The archived verdict remains **FAIL**. `r1_scope` counts either CDC endpoint in the replaced master or injected HBM logic, and individual clock pins there. `aws_shell_scope` includes stock HBM IP and the remaining rows. `fully_hidden_in_shell` identifies the encrypted subset (4 CDC, 35 no-clock and 779 unconstrained). Their ownership cannot be independently confirmed from pin names. The 883 constant exclusions overlap the endpoints.

Inspect CDC-11 pairs for AXI master reset and ready into reference, HBM AXI reset into main, and HBM reset into AXI. The guards now share converter captures. The master uses the reference guard stop and supervisor ready. Require XSim split reset and quarantine, OCL 1 write/4 reads, vendor reset review, zero ignored payload DPOs, 10,785 passing endpoints, 618 wide RAMs, zero REQP-1773, 16 pairs, one vector, zero R1 DSPs and passing routing, skew, pulse, setup and hold. **Stop on missing evidence or global FAIL.** Shell attribution grants no waiver. Only after release approval package the matching checkpoint through the approved AFI process and wait for availability.

**Board only** after preflight, transfer the fixture from the workstation

```bash
tar -Scf - -C "$PORTS" log8.json port{00..31}.bin -C "$FIXTURE" constants.bin | ssh "$HOST" 'mkdir ~/fixture && tar -xC ~/fixture'
ssh "$HOST" "cd ~/r1 && AWS_FPGA_REPO_DIR=\$HOME/aws-fpga R1_LOG8=1 R1_LOG8_V2=1 bash hardware/r1_cloud/board.sh '$AGFI' \$HOME/fixture" >board.log 2>&1
```

Require exit zero, OCL 0x4c384432, status 0x2f, tokens 692 and 151649, 96,672,352 beats (3,107,636 × 16, 2,935,156 × 8, 2,933,616 × 8 in port order). Save cycles, upload, verify and launch latencies. **After either phase**, run the printed `terminate-instances` and `wait instance-terminated` line using the saved ID and region. Confirm termination even if the timer fired.

## Option B staging order

Choose **B=2 first** for lower replication and routing pressure. Neither batch size is ready. B=1 routed with only +0.017 ns setup and +0.004 ns hold. The [standalone mapping](R1_DIRECT32_LOG8_V2.md) gives B=4 at 59,146 LUTs × 16 = 946,336 (72.6% of 1,303,680), 201,120 FF and 256 URAM before shell, executor, scratch, distribution and routing. B=2 has no measured map. The B=4 bench feeds three extra activations and consumes four simultaneous results at one bank. The system has one context.

1. Parameterize the fixed three extra ports in hbm_bank.sv and batch.cpp. Compare B=1/2/4 at both depths under stalls, independent peaks and shared weight traffic. Map B=2 with the same Yosys flow.
2. Wire context tags, preload, ordered drains and backpressure through r1_parallel/bank.sv and r1_exec.sv. Isolate scratch, vector state, KV and token results per context. For speculation add proposal, verification and rollback.
3. Add a distinct variant, OCL signature, host checks, golden fixtures and inventory gates. Require bit-exact multi-context system and ATG replay, reset tests and unchanged B=1 regression before a separate full Vivado route.

**Status 23 December 2026 (local RTL and Yosys only):** steps 1–3 are wired as `direct32_log8_v2_b2` (OCL `0x4c384433`, `R1_LOG8=1 R1_LOG8_V2=1 R1_BATCH=2`). See [R1_DIRECT32_LOG8_V2_B2.md](R1_DIRECT32_LOG8_V2_B2.md). The B=2 bank maps to 28,538 LUTs (16 banks: 35.02%) with 0 DSPs. Two contexts replay bit-exact against B=1 on one weight stream over 8 decode steps each, at 1.9997× decisions per clock (system bench) and 1.940× (ATG, shared DDR ports). B=1 Combo 1 reproduces unchanged. Reset tests with one context faulting, the HDK overlay check and a Vivado utilization screen of the doubled scratch (1,236 RAMB36) remain before any B=2 route.

## Combo 1 physical AWS F2 outcome · 22 December 2026

Option A (`direct32_log8_v2`, B=1, H0) completed on AWS after two Vivado passes:

1. **Baseline 2 AM clean-CDC route (`i-0145a1ee7ddc27a29`, terminated):** Confirmed `r1_scope.critical_cdc = 0` and `r1_scope.clock = 0/0/0`, but missed 100 MHz setup (`WNS = -0.133 ns`, `305` failing endpoints across the scratch 309:1 mux and `hbm_bank` URAM-to-encoder paths). Stopped before AFI packaging.
2. **Combo 1 PM route (`i-019dccd7c24e1655d`, terminated; `cl_mem_perf.2026_12_22-103717.post_route.dcp`, SHA-256 `8b353ac3a98036365cea82b1f3165072d27a42e37f261199c78bed069f1dd649`):** Closed all user constraints (`WNS = +0.042 ns`, `WHS = +0.010 ns`, `WPWS = 0.000 ns`; `core_setup = +0.848 ns`, worst R1 path `+1.264 ns`; `main_setup = +0.042 ns`; `hbm_setup = +0.091 ns`; `236,992` R1 LUTs; `0` R1 DSPs; `618` wide RAMB36E2; `0` `REQP-1773`; `10,785/10,785` payload endpoints `+0.504 ns`; `r1_scope.critical_cdc = 0`; `r1_scope.clock = 0/0/0`). Global `verdict.json` stays `FAIL` on `aws_shell_scope` only (`26` CDC, `35` `no_clock`, `883` unconstrained/constant-clock endpoints).
3. **Physical `f2.6xlarge` verification (`i-058898380ffc1a9c1`, terminated; private AFI `afi-0cdbcc68eb52d40b3` / `agfi-0d3124de1dfde29ed`):** Passed **3/3** fresh-reload runs with status `0x2f`, tokens `692 151649`, `96,672,352` beats across all 32 HBM2 ports, median **`244.411 ms`** (`244.314 / 244.502 / 244.411 ms`, `24,419,262` cycles @ 100 MHz), `10 W` average / `12 W` max Vccint, and zero protocol/timeout errors. Temporary S3 bucket `eml-r1-log8-v2-combo1-777772035765` deleted. See full evidence in [R1_DIRECT32_LOG8_V2.md](R1_DIRECT32_LOG8_V2.md#physical-aws-f2-combo-1-clean-cdc-build-and-board-run--22-december-2026).
