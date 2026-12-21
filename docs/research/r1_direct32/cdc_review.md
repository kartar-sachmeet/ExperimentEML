# Direct32 FIFO and reset review · 2026_12_19-101811

**HOLD release.** Pointer skew passes in the reported scope. False path 283 overrides the payload delay limits for all 71 R1 FIFOs. The native request, return and descriptor queues can lose agreement under split resets in simulation. Whether those sequences can occur on this implementation remains open. No new waiver, constraint change or RTL change.

## Evidence boundary

Local evidence root `~/.local/share/r1-direct32/20261219-timing`. Build reports are under `cloud/results/evidence`. Report positions and line references below use `signoff/evidence/reports` unless specified. The build checkpoint manifest and reopening script identify SHA-256 `e223fcd6600f6588f4c8cd8dd20c147fe5bd1fba5721d7d37c7de95ef42b1fe9`. This review used saved reports, without opening the DCP. It updates the FIFO questions in `cloud/independent-review.md`.

Verified extracted `cloud/direct.tgz` against `cloud/inputs.sha256`. Applied the archived reference clock transformation and staging prefix. Reconstructed crossing, HDK adapter, ATG and Direct32 files each matched the **build** inputs.sha256. Staged crossing SHA-256 is `2f8a58bf4fc8a016e67d1492c94b587aabe9ff915f6f5e9e5842044cb9001edc`. The test uses the archived kernel and converter reset fragments injected by native.py. The full external cl_mem_perf and cl_mem_hbm_axi4 sources were unavailable for independent hash reproduction. Conclusions about their reset relationships or downstream isolation require more evidence.

## Pointer and payload dispositions

Staged crossing.sv lines 2–22 instantiate distributed depth-16 XPM async FIFOs with equal widths, FWFT, read latency zero, two sync stages and RELATED_CLOCKS=0. The source writes on push with reset low, write busy low and space available. The destination consumes on pop with read busy low and nonempty. A whole beat crosses together. The read side depends on local busy and empty indications. It has no direct source-reset mask. Correctness requires the written location to settle before capture, stay protected until consumed, and become visible via synchronized pointer state. Gray encoding limits changes on consecutive single-step advances. Reset can break that sequence.

**Scoped pass for reported skew.** Matched summary source and destination lists by FIFO scope, direction and bit index. Each R1 instance has read and write groups from src_gray_ff_reg[0..3] to dest_graysync_ff_reg[0][0..3]. Each XDC scope pairs a datapath-only max delay with bus skew and already contains an internal XPM CDC-6 waiver (examples effective.xdc 37356–60 and 58717–20). Silence in report_cdc therefore cannot prove pointer safety. No additional waiver is justified.

| Scope | Groups | Max delay limits (ns) | Skew limit (ns) | Minimum reported slack (ns) | bus_skew.rpt ID |
|---|---:|---:|---:|---:|---|
| Native AR and R, ports 0–31 | 128 | 10 / 2.222 | 2.222 | +1.853 | 93, port 21 AR read |
| Master, seven channels | 14 | 10 / 4 | 4 | +3.731 | 113, AR write |
| SmartConnect, five channels | 10 | 4 / 2.222 | 2.222 | +2.710 | 155, W read address to write clock |

For each group the preceding exception position in coverage.rpt has four endpoints for R1 or six for SmartConnect, 100% From and 33.33% To. The report counts implicit pins. The bus lists explicitly include every first-stage bit. Neither paired position appears in ignored.rpt. The position pairing is inferred from adjacent constraints and matching limits, since coverage lacks names. Aggregate clock interaction margins are positive. Per-bit effective delay slack, destination stage connectivity and Gray transition behavior through reset remain separate checks. Build clocks.rpt shows 10 ns ref and 4 ns each for main and HBM AXI. The tighter 2.222 ns constraint is preserved.

**HOLD R1 payload timing.** In both CDC reports, grouped CDC-15 by instance and checked same-instance memory CLK to distinct doutb_reg_reg D indices, contiguous from zero through width minus one, all False Path.

| Source → destination | Channels and widths | Bits | coverage.rpt positions |
|---|---|---:|---|
| main → ref | commands 65, R 515, B 2 | 582 | 1245, 1250–51 |
| ref → main | replies 32, AR 45, AW 45, W 577 | 699 | 1246–49 |
| ref → HBM AXI | 32 × AR 38 | 1,216 | 1252–83 |
| HBM AXI → ref | 32 × R 259 | 8,288 | 1284–1315 |

The scoped LUTRAM delay rules appear at effective.xdc 40153–40466 and 59833–60023. The broader cl_timing_user.xdc exception at 56853 selects gnuram async FIFO LUTRAM clock pins and a broad doutb register set under WRAPPER/CL. Coverage position 283 lists 12,756 source pins, 29,214 target cells and **10,785 endpoints**. Every position 1245–1315 is marked **Totally overridden path by FP 283** in ignored.rpt (190–485). Their endpoint counts sum to exactly 10,785. The nonzero coverage entries do not establish active delay checks. Matching widths and same-instance paths explain the warnings, but cannot bound payload arrival. Require a routed bound on every payload relative to the earliest legal read enable and overwrite, including variations and stalls. A separate timing analysis with the conflicting exception narrowed or removed and scoped limits active could establish this. Check all affected endpoints before changing anything.

**SmartConnect has different coverage.** Both reports show 1,180 same-memory CDC-15 rows with Max Delay Datapath Only (AR 42, AW 43, W 578, B 2, R 515). At positions 1316–1335 the ten even rules are overridden by the next odd DPO rules. These replacements retain delay constraints. This supports scoped classification only. Converter reset and outstanding transactions still require system evidence.

## Reset and ownership

- Master commands, R and B reset from main. Replies, AR, AW and W reset from the eight-stage ref reset. Commands retain a pending strobe and gate consumption on reply capacity and released slow reset. This assumes one outstanding configuration transaction. AW, W and B have independent queues. Reset can separate a write from its data or discard its completion. The staged no-mid-transaction-reset comment is a contract. The wrapper has no drain handshake enforcing it.
- CDC lines 686 and 688 show distinct AXI_MSTR and HBM stage-3 launches into eight-stage sync_reset and req_reset. Lines 10350 and 12428 show HBM_AXI and HBM launches into four-stage peer reset synchronizers. Each R1 FIFO has two internal CDC-3 reset crossings, depth two, false-pathed into synchronization stages. These structures do not show that all queues are cleared together.
- hbm32_reset.svh combines local and peer resets after synchronization in each domain, clears both 32-edge histories, synchronizes HBM elapsed into main and registers converter release and ready. CDC lines 167–68, 10349 and 11755 show ready, age and owner synchronization. ATG lines 34–54 sample ready for launch. Once launched, owner persists until core reset. A ready drop alone cannot abort or inhibit an active native transaction.
- hbm32_kernel.svh lines 4–30 reset AR from synchronized !rst_n and R from !hbm_axi_rst_n. Four-stage owner synchronization gates AR presentation and R acceptance. Converter reset does not flush both native FIFOs. Direct32 records tag and length when the request enters the AR FIFO, before physical AR acceptance. A lost return leaves a descriptor outstanding. A return after descriptor reset raises unexpected and sticky fault. The kernel boundary alone cannot establish physical handshakes during reset.

**Release gate.** Trace the three reset roots, pulse widths, running clocks, FIFO busy intervals, owner and physical mux through startup, reset, clock loss and restart. Prove split reset unreachable with traffic, including host DMA outstanding at ownership transfer, or enforce quiescence and coordinated abort/flush before relaunch. Cover partial bursts, stalled VALID, independent AW/W and pending replies. Require no stale response, orphan descriptor, duplicate transfer or early owner switch. Repeat with vendor XPM and the actual reset/mux paths. Hidden or unrelated critical CDC rows remain outside this disposition.

## Local tests and reproduction

The archived test_native.sv reasserts resets before owner launch. check_direct32.cpp resets a stalled reader with a partial return but drives FIFO boundary signals directly. The new [reset test](../../../hardware/r1_f2/test_direct32_cdc_reset.sv) connects staged Direct32 and r1_channel to both archived fragments. It drives port 0, models owner and ties core reset input to the request reset source, with a separate HBM reset. Main and HBM periods are 4 ns with 0.5 ns phase offset, ref 10 ns. Icarus produced these observations with eight-cycle stalls.

| Stimulus | Observed result |
|---|---|
| HBM reset while AR blocked | Kernel ARVALID and owner stayed high while o_hbm_ready was low |
| HBM reset with single-beat R staged and stalled | After release and 64 ref cycles with RREADY high, used=1, beats=0, fault=0, no RVALID |
| Core and request reset only with R stalled | Old hvdata survived, fault=1 after restart |
| Joint reset with R stalled, then fresh request | One fresh beat, used=0, fault=0 |

These are expected hazard checks under injected conditions. The ideal model resets queue indices and adds synthetic busy delays. It cannot validate XPM reset latency, analog CDC safety, timing or actual reset reachability. No Xsim run here. The existing Verilator reader regression also passed 12,800 bursts, 108,181 words, reset, eleven faults and stalled VALID preservation.

From the repository root, using a new scratch directory and the local tool environment, reproduce with

```bash
set -eu
D=$HOME/.local/share/r1-direct32/20261219-timing
source "$D/env"
testbench=$PWD/hardware/r1_f2/test_direct32_cdc_reset.sv
work=$(mktemp -d /tmp/direct32-cdc.XXXXXX)
cd "$work"
tar xf "$D/cloud/direct.tgz"
sha256sum --quiet -c "$D/cloud/inputs.sha256"
f=hardware/r1_f2
mkdir -p design/r1
printf 'r1_shell CL_DRAM_HBM_DMA_AXI_MSTR\n  (\n' > design/cl_mem_perf.sv
cp "$f/crossing.sv" design/r1/r1_r1_f2_crossing.sv
python3 "$f/reference_clock.py" .
for m in direct32 atg hdk; do cp "$f/$m.sv" "design/r1/r1_r1_f2_$m.sv"; done
sed -i '1i\`default_nettype wire' design/r1/*.sv
grep -E 'r1_f2_(atg|direct32|crossing|hdk).sv' "$D/cloud/results/evidence/inputs.sha256" |
  sed 's|  /.*design/|  design/|' | sha256sum -c -
sed '/^module r1_shell/,$d' design/r1/*crossing.sv > channel.sv
sed '/^module test_native/,$d;s/^module r1_channel/module model_queue/' "$f/test_native.sv" > queue.sv
iverilog -g2012 -DR1_MODEL_CDC -I"$f" -s test_direct32_cdc_reset -o sim \
  queue.sv channel.sv design/r1/*direct32.sv "$testbench"
vvp sim
```

The placeholder top supplies only the generator anchor. The optional local `signoff/cdc_probe.tcl` takes an already open routed design at root and an existing `$out` directory. It creates cdc_fifo.txt exclusively and requests pointer paths, CE fan-in, reset starts and ignored timing. Tcl control flow was smoke-tested with stub commands only. Inspect counts and unsupported commands before interpreting output. Ignored-path reports alone cannot certify payload timing.
