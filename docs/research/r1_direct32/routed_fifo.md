# HC FIFO review · 2026_12_19-101811

**HOLD release.** False path 283 still masks all 10,785 payload endpoints. **362 ignored max delays exceed the original XPM budget on 11 of 32 native R queues.** P31 R bit 186 is worst at 3.643 ns against 2.222 ns, a difference of −1.421 ns. Its source is memory slice 182–195 RAMC/CLK (payload_max.tsv line 2). P28 R bit 202 and P30 R bit 61 equal the limit at reported precision. The other 10,421 are below it. None has finite reported payload slack. These are screening results, not active STA violations or proof of functional failure.

## Reopening the checkpoint for diagnostics

The [standalone diagnostic](../../../hardware/r1_cloud/payload_stress.tcl)
uses the archived selection and pin pairs from the 20 December retry.
The 1,629 explicitly named cells already belong to the 29,214 cells selected
automatically. Count distinct full names for verification and keep the
original scoped collections for Vivado. The tool lacks a standalone
`reset_path` command in this run. That branch left the context inside
`WRAPPER/CL`, so a second relative lookup failed with Vivado 12-613.
The fallback now returns to the root before selecting that hierarchy.

Run on an isolated copy only. `STRESS_ONLY` applies a uniform 2.222 ns
test limit. It cannot establish that the original 71 per-channel rules
are active. Verify exact pin identities, finite slack and the applied
requirements before interpreting any output. Never publish this branch.

### Measured stress result · 20 December

Vivado 2025.2 returned finite slack for all 10,785 exact launch and
destination pairs on the disposable copy. All reported requirements were
2.222 ns. The ignored-exception report identifies DPO 1943 as overriding
all 71 original XPM limits in this experiment. The original checkpoint
retains its original exceptions.

| Native R port | 0 | 7 | 16 | 17 | 24 | 25 | 28 | 29 | 30 | 31 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Negative slack paths | 4 | 1 | 2 | 9 | 13 | 5 | 41 | 75 | 86 | 104 |

All 340 failures were in the native read-return group whose original
budget is also 2.222 ns. Ports 28–31 account for 306 (90%). The worst
path ends at P31 bit 186 with a 3.643 ns data delay and −1.396 ns reported
slack. The earlier 362 count compared raw delays to limits. Use the
reported slack for this stress test. No routing change occurred between
these measurements. Prioritize the read-return paths on ports 28–31 and
repeat at the original per-channel budgets before sign-off.

The verified SSB archive is `R1-20261220/payload/measurements/measured.tgz`.
Its `reports/stress.tsv` SHA-256 is
`b7a923afc71f34f67058751a010b754214d314219cbeb052b6c31dc3556c2dd7`.
The archived probe is the executed revision. The repository copy adds
input digests, a target subset guard and a separate scope procedure for tests.

## Payload comparison

All times in ns. Ranges span the endpoint estimates in each file. Difference is scoped XPM limit minus largest max. HBM means clk_out1_clk_mmcm_hbm, ref means clk_hbm_ref and main means clk_main_a0.

|Launch → capture|Channels|Bits|XPM|Min file|Max file|Difference|Worst bit|
|---|---:|---:|---:|---:|---:|---:|---|
|main → ref|3|582|4.000|0.172–0.936|0.473–1.970|+2.030|master R 436|
|ref → main|4|699|10.000|0.172–0.927|0.474–1.971|+8.029|master W 237|
|ref → HBM|32|1,216|10.000|0.168–0.501|0.465–1.120|+8.880|P28 AR 24|
|HBM → ref|32|8,288|2.222|0.163–1.794|0.454–3.643|−1.421|P31 R 186|

Build clocks.rpt gives main and HBM periods of 4 ns and ref 10 ns. The HBM launch constraint is **2.222 ns** in effective.xdc, regardless of clock period. Build exceptions.rpt and reopened coverage.rpt match at 283 (12,756 source pins, 29,214 target cells, 10,785 endpoints) and 1245–1315. Each of those 71 DPO entries says “Totally overridden path by FP 283” in ignored.rpt. Scoped LUTRAM rules at effective.xdc 40153–40466 and 59833–60023 agree in order, width and budget with 1245 (commands), 1246–49 (replies, AR, AW, W), 1250–51 (R, B), 1252–83 (native AR), 1284–1315 (native R). Positions alone cannot identify equal-width ports. The scope names supply the limits. The broad false path appears at 56853.

Both CDC reports independently give 10,785 R1 CDC-15 False Path pairs. Both TSVs and the cdc_fifo.txt ignored summary match those exact pairs, including LUTRAM primitive CLK and D bit. Each source has 10,785 unique launches and destinations across 71 scopes, contiguous indices, zero missing, duplicate, foreign or out-of-slice launches. Min ≤ max throughout. The probe selected one ignored path per endpoint per edge. All summary slacks are inf and both TSV logic/net columns are blank. There is no hold, overwrite or earliest-read proof. Build timing.rpt setup +0.048 and hold +0.001 apply to constrained paths.

## Pointers, enables and reset

* All 142 four-bit Gray groups match bus_skew.rpt and XDC. Minimum skew slack is +1.853 ns native (128 groups) and +3.731 ns master (14). All 1,136 ASYNC_REG values are 1. Each sole fan-in and max path start matches the same FIFO, direction and bit from source to stage 0 and then stage 0 to 1. Stage 0 minimum reported slacks for 2.222/4/10 ns requirements are +1.412/+3.397/+8.751 ns (256/28/284 paths). Worst is P31 R write bit 2. Stage 1 minima for 4/10 ns are +3.159/+9.212 ns (284 each). No missing or negative max paths. No per-bit min report or Gray transition proof through reset.
* 72 CE nets cover 71 scopes. Master W has two aliases with identical start sets. All show RAM empty, read reset, FWFT empty and both state bits. Commands also depends on reply full and write reset busy. All 32 native AR cones include owner sync, 31 show HBM ACLK starts and P15 shows register-slice ready. All 32 native R cones include reader state and master sync_reset stage 7. Fan-in lists omit sink membership, logic polarity and timing. Earliest enable and safe reuse remain unresolved for all 71 queues.
* The 104 RST records cover nine four-stage and two eight-stage chains. AXI_MSTR and HBM share synchronized output 0, HBM_AXI uses output 9. Both CDC reports lines 9086 and 10472 trace them to distinct rst_out_n_reg[0] and [9]. AXI_MSTR and HBM stage 3 feed sync_reset and req_reset respectively. All later D links match. Eleven stage-zero D lists are empty. Vivado 12-829 reports eleven no-fanin warnings, including CLR labels despite populated CLR records. Verify pin-specific connectivity before inferring constants. Both CDC reports show two internal depth-two CDC-3 reset crossings per FIFO. Peer synchronization protects converter reset sequencing but does not establish queue flush.
* Separate root registers allow no conclusion about independent assertion in operation. Their drive logic, pulse and clock guarantees, busy overlap and physical ownership during traffic remain unproved. The archived model in cdc_review.md shows blocked AR persisting, a stranded descriptor or a stale return under injected split resets. Hardware reachability remains open for all 32 native pairs and transaction coherence for seven master queues.

## Minimum follow-up

1. On a disposable copy of the same routed checkpoint, inventory FP 283 overlap, isolate only the R1 payload conflict and verify all 71 DPOs effective with zero collateral changes. Export finite per-endpoint max checks across corners, prioritizing P28–31 (321 of 362 excesses). Resolve any confirmed misses and repeat. Recheck pointer min paths and skew.
2. Export CE sink maps, logic and timing, reset pin drivers through the two root register inputs, clock behavior, busy, owner and physical mux. With actual XPM and wrapper logic, bound first capture and overwrite under stalls. Demonstrate split reset unreachable with outstanding traffic or prove coordinated drain/abort and restart including DMA, partial returns, independent AW/W and replies.

## Evidence and reproduction

Local reports only. Read 20261220-coverage/evidence/reports/status.txt first. All four probes DONE, no ERROR, exit.code 0. Diagnostic log shows the checkpoint digest guard matching 20261219-timing/cloud/results/evidence/checkpoint.sha256 (e223fcd6…42b1fe9). No independent DCP rehash. Vivado also records debug warnings and an abstract-shell DRC limitation. The comparison uses that build directory and 20261219-timing/signoff/evidence/reports. Raw inputs unchanged. Run `python3 -B audit.py --table` here for checks and detail. The two coverage harness tests and ten index tests passed. Index freshness check flagged unrelated reload files. No index refresh.

## Channel detail

P denotes a native port. Width equals distinct launches and distinct D pins in every source. The two delay columns give the smallest min and largest max. Bit numbers index doutb_reg_reg. The final column lists every strict excess. All times are ns.

|Channel|Width|Limit|Min|Max|Difference|Worst bit|Over|Bits above limit|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|commands|65|4.000|0.185|1.931|2.069|4|0|–|
|r|515|4.000|0.172|1.970|2.030|436|0|–|
|b|2|4.000|0.205|0.553|3.447|0|0|–|
|replies|32|10.000|0.218|1.212|8.788|17|0|–|
|ar|45|10.000|0.220|1.116|8.884|38|0|–|
|aw|45|10.000|0.190|1.067|8.933|28|0|–|
|w|577|10.000|0.172|1.971|8.029|237|0|–|
|P0.ar|38|10.000|0.173|0.837|9.163|14|0|–|
|P0.r|259|2.222|0.495|2.417|-0.195|169|6|3, 49, 103, 169, 176, 216|
|P1.ar|38|10.000|0.208|0.888|9.112|18|0|–|
|P1.r|259|2.222|0.421|1.939|0.283|219|0|–|
|P2.ar|38|10.000|0.177|0.886|9.114|32|0|–|
|P2.r|259|2.222|0.382|1.820|0.402|110|0|–|
|P3.ar|38|10.000|0.190|0.751|9.249|10|0|–|
|P3.r|259|2.222|0.387|1.879|0.343|8|0|–|
|P4.ar|38|10.000|0.203|0.892|9.108|25|0|–|
|P4.r|259|2.222|0.361|2.110|0.112|47|0|–|
|P5.ar|38|10.000|0.219|0.941|9.059|26|0|–|
|P5.r|259|2.222|0.431|2.130|0.092|90|0|–|
|P6.ar|38|10.000|0.204|0.853|9.147|29|0|–|
|P6.r|259|2.222|0.357|2.241|-0.019|73|1|73|
|P7.ar|38|10.000|0.194|0.939|9.061|31|0|–|
|P7.r|259|2.222|0.422|2.380|-0.158|104|1|104|
|P8.ar|38|10.000|0.222|0.977|9.023|10|0|–|
|P8.r|259|2.222|0.230|1.419|0.803|62|0|–|
|P9.ar|38|10.000|0.207|0.885|9.115|10|0|–|
|P9.r|259|2.222|0.249|1.102|1.120|39|0|–|
|P10.ar|38|10.000|0.203|0.886|9.114|33|0|–|
|P10.r|259|2.222|0.169|0.934|1.288|206|0|–|
|P11.ar|38|10.000|0.192|0.784|9.216|6|0|–|
|P11.r|259|2.222|0.163|1.024|1.198|140|0|–|
|P12.ar|38|10.000|0.232|0.879|9.121|18|0|–|
|P12.r|259|2.222|0.186|1.081|1.141|117|0|–|
|P13.ar|38|10.000|0.172|0.924|9.076|25|0|–|
|P13.r|259|2.222|0.167|1.078|1.144|150|0|–|
|P14.ar|38|10.000|0.218|1.016|8.984|10|0|–|
|P14.r|259|2.222|0.291|1.266|0.956|192|0|–|
|P15.ar|38|10.000|0.194|0.845|9.155|15|0|–|
|P15.r|259|2.222|0.167|0.920|1.302|105|0|–|
|P16.ar|38|10.000|0.272|1.044|8.956|30|0|–|
|P16.r|259|2.222|0.438|2.864|-0.642|187|2|59, 187|
|P17.ar|38|10.000|0.200|0.862|9.138|24|0|–|
|P17.r|259|2.222|0.489|2.770|-0.548|216|9|11, 129, 131, 139, 159, 207, 215–216, 241|
|P18.ar|38|10.000|0.196|0.893|9.107|22|0|–|
|P18.r|259|2.222|0.164|0.973|1.249|13|0|–|
|P19.ar|38|10.000|0.168|0.974|9.026|5|0|–|
|P19.r|259|2.222|0.168|1.015|1.207|38|0|–|
|P20.ar|38|10.000|0.174|0.947|9.053|15|0|–|
|P20.r|259|2.222|0.199|1.398|0.824|163|0|–|
|P21.ar|38|10.000|0.207|0.882|9.118|23|0|–|
|P21.r|259|2.222|0.195|1.263|0.959|83|0|–|
|P22.ar|38|10.000|0.175|0.945|9.055|1|0|–|
|P22.r|259|2.222|0.204|1.306|0.916|94|0|–|
|P23.ar|38|10.000|0.199|0.897|9.103|14|0|–|
|P23.r|259|2.222|0.175|1.134|1.088|208|0|–|
|P24.ar|38|10.000|0.233|0.844|9.156|32|0|–|
|P24.r|259|2.222|0.434|2.781|-0.559|98|16|12, 52, 55, 66, 96, 98, 106, 132, 162, 166, 181, 186, 188, 198, 214, 217|
|P25.ar|38|10.000|0.232|1.047|8.953|33|0|–|
|P25.r|259|2.222|0.448|2.377|-0.155|127|6|32, 47, 58, 103, 127, 151|
|P26.ar|38|10.000|0.197|0.837|9.163|18|0|–|
|P26.r|259|2.222|0.164|1.182|1.040|250|0|–|
|P27.ar|38|10.000|0.172|0.816|9.184|2|0|–|
|P27.r|259|2.222|0.174|1.231|0.991|240|0|–|
|P28.ar|38|10.000|0.299|1.120|8.880|24|0|–|
|P28.r|259|2.222|0.528|2.997|-0.775|175|43|14, 21, 24–25, 33, 39, 43, 54, 84–85, 103, 112–113, 121–122, 124, 127–128, 134, 138, 141, 150, 154–155, 157, 169, 173–179, 184, 187, 197, 203, 211, 213, 224–225, 227, 257|
|P29.ar|38|10.000|0.200|0.931|9.069|15|0|–|
|P29.r|259|2.222|0.544|3.524|-1.302|12|80|0–1, 5, 7–8, 12, 15, 20–21, 25, 27–29, 32, 39, 44, 47–49, 51, 53, 55, 57–58, 61, 63, 65–69, 80–81, 83, 86, 88–90, 94–95, 99–100, 102, 108, 113–114, 122, 126, 134, 136, 140, 142–143, 147, 150–151, 156, 159–160, 162, 167, 174, 181–182, 188–189, 191, 196, 198, 201, 206, 214–215, 227, 234, 240, 246, 250, 252, 256|
|P30.ar|38|10.000|0.264|1.012|8.988|37|0|–|
|P30.r|259|2.222|0.619|3.341|-1.119|96|90|5–6, 8, 10–11, 14, 16, 18, 24–25, 30–31, 35, 43, 45, 51, 55, 58–60, 71, 73, 81–82, 84–85, 88–90, 94, 96, 99–100, 102, 104–105, 107, 110–112, 118, 120, 125, 127–129, 131–132, 134, 136–137, 139–140, 145, 147–148, 158, 173, 175–178, 180, 192–194, 196–199, 201, 205, 209, 213–215, 217, 219–220, 223, 227, 238–239, 243, 246, 248, 250, 252, 257–258|
|P31.ar|38|10.000|0.172|0.891|9.109|1|0|–|
|P31.r|259|2.222|0.544|3.643|-1.421|186|108|4, 6–7, 10, 13, 16, 18, 21, 24, 27, 30–31, 35, 40, 42–44, 47–49, 52, 57, 60, 63–68, 70, 72, 75, 79–80, 82, 88–89, 92, 94–95, 97, 99–102, 104, 108–109, 112, 114–119, 124–125, 128, 131–133, 136, 138, 141–142, 145, 147, 155, 160, 166, 169, 172–173, 178, 181, 184–187, 189–190, 196–199, 208–211, 215, 217–219, 222, 224–225, 227–228, 233–234, 236–237, 241–242, 244–245, 247, 252|
