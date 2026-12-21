# R1 core routed at 100 MHz

On December 17, 2026 Vivado 2025.2 placed and routed the 64-lane `r1_f2_smoke` core out of context on xcvu47p-fsvh2892-2L-e. The clock period was 10 ns. The 100 MHz target passed for the constrained internal paths. This build excludes the [F2 adapter and AWS shell](R1_HDK.md). No physical FPGA ran.

| Check | Routed result |
|---|---:|
| Setup slack | +0.582 ns |
| Hold slack | +0.019 ns |
| Pulse width slack | +4.300 ns |
| Failing setup / hold / pulse endpoints | 0 / 0 / 0 |
| Unconstrained internal endpoints | 0 |
| Fully routed / routable nets | 142,724 / 142,724 |
| Routing errors | 0 |
| CLB LUTs | 99,687 |
| CLB registers | 35,857 |
| Block RAM tiles | 686 |
| UltraRAM blocks | 30 |
| DSPs | 0 |

[Timing](r1_vivado/timing.rpt), [routing](r1_vivado/route.rpt), [resource use](r1_vivado/util.rpt) and [DRC](r1_vivado/drc.rpt) are saved with hostnames removed and whitespace normalized. [Synthesis](r1_vivado/synth.rpt) and [placement](r1_vivado/placed.rpt) record earlier stages. The 1.167 ns placement estimate fell to 0.582 ns after routing. The worst setup path ran from the scratch RAM selection logic to an attention lane. Routing contributed 7.856 ns of its 9.399 ns data path delay. The 19 ps hold margin merits a fresh check with the surrounding design.

## Scope of the pass

The [Tcl script](../../hardware/r1_f2/route.tcl) constrains only the core clock and caps DSP usage at zero. The core has 1,847 inputs without input delay constraints and 701 outputs without output delay constraints. There is one RTSTAT-10 warning covering 205 nets with no routable loads. Listed signals include memory handshakes, address fields and burst lengths. Inspect these again with the adapter connected. Verify real clock crossings, interface constraints, timing and DRC before requesting an AFI. No maximum frequency, physical tokens per second or power estimate follows from this run.

## Reproduce and audit

The [source manifest](r1_vivado/sources.txt) and [hashes](r1_vivado/inputs.json) describe the successful attempt. The [executor](r1_vivado/r1_exec.sv.snapshot), [projection scheduler](r1_vivado/bank.sv.snapshot) and [smoke harness](r1_vivado/smoke.sv.snapshot) are preserved at their original hashes because later variants changed these files. The first attempt rejected a read_verilog option. The successful attempt set the macros on the fileset. Both used one standard r7i.4xlarge in us-east-1a. The account's On-Demand F quota was 24 vCPUs and the standard quota was 32 at preflight. The AMI was ami-00a9175da40155cbe. The instance started at 07:04:42 UTC. The termination request was recorded at 07:24:39 UTC and EC2 subsequently reported terminated. The watchdog estimated $0.3656 in compute through cleanup using $1.0584/hour. This is not an invoice. The campaign limit was $20 and 120 minutes, with a second OS shutdown timer set for 130 minutes. The AMI emitted a cloud-init YAML warning for a projectdata resize command. The scheduled shutdown file was checked independently before compilation. The live build used the home directory.

Run these checks from the repository root without cloud access.

```bash
.venv/bin/python -m hardware.r1_f2.evidence
.venv/bin/python -m pytest -q tests/test_r1_f2_campaign.py
.venv/bin/python -m hardware.r1_f2.campaign /tmp/r1-vendor-new
```

The last command packages only RTL, ROM tables and build scripts into a fresh directory. Extract rtl.tar.gz on a machine with Vivado and run `bash hardware/r1_f2/vendor.sh` from its extracted root. The optional `--launch` flag creates a paid EC2 instance and requires a separate spending decision for a new campaign. The campaign retrieves reports and logs. It does not retain the out-of-context checkpoint after termination.
