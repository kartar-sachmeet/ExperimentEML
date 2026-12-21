# HC RAM verdict · 2026_12_19-101811

**HOLD REQP-1773.** All 130 split pairs have identical ordered input sources. Each pair uses two distinct LUT5 outputs. All 270 LUT5 cell records contain literal `INIT {}`, including every ENARDEN driver. Neither equality nor a routed malfunction follows. No waiver or signoff.

## Evidence integrity

Read coverage evidence/reports/status.txt first. It records DONE for coverage, payload, ram_probe and cdc_probe, with no ERROR. exit.code is 0. The diagnostic transcript shows the checkpoint hash guard before open_checkpoint, matching the December 19 cloud checkpoint.sha256 (e223fcd6600f6588f4c8cd8dd20c147fe5bd1fba5721d7d37c7de95ef42b1fe9). This is transcript evidence only. The two archived ram_probe.tcl scripts compare equal.

Run `python3 -B audit.py` here with Tkinter and assertions enabled. It reads Tcl lists via splitlist without evaluating records. Probe SHA-256 is 38fb1453d85b1e9d5aadbcec3e2eec28f75541a04a1f26e94643330a2dde63f6. Final record `complete 924` matches 640 RAMB36E2, 270 LUT5, 13 FDRE and one FDPE. 139,290 pin records, unique cell and pin keys, 640 distinct RAM sites. The archived report sets yielded no replacement LUT tables.

## Connectivity

* All 2,560 ordered local WEA nets match cloud/results/evidence/wea.txt by full cell name. Its other 16 cells are width 36. For each group 0–9, lanes 0–63 give 51 uniform cells and 13 AABB cells at 1,6,…,61. Runs span six pins then 25 runs of ten per group. Exactly these 130 splits occur in both December 19 drc.rpt files (cloud/results/evidence and signoff/evidence/reports) and coverage target_drc.rpt. The rule warns against active WEA[3:1] at width ≤9. Matching logic would still leave that legality question.
* All 3,200 control pins join by top net to unique in-probe LUT outputs. Each group has 26 WEA drivers and one shared ENARDEN driver. I0 is slow_rst for WEA and we_reg/Q for ENARDEN. I1 through I4 use these wr bit indices in order.

| Groups | I1 | I2 | I3 | I4 |
|---|---:|---:|---:|---:|
|0,3,4,7|16|15|18|17|
|1,6|17|16|18|15|
|2,5|17|15|18|16|
|8|16|15|17|18|
|9|18|15|17|16|

Per group, 10 WEA drivers use original address registers, eight use replica and eight use replica_1. ENARDEN uses replica_1. Within every split the same five Q nets feed both LUTs, so pairwise comparison requires no replica assumption. Across copies of each high bit, C, D, CE and R match. R is tied low. CE equals we_reg/D. With common normal FDRE semantics and polarities, an enabled edge loads equal copies and subsequent edges preserve equality. Because we_reg has CE high and R low, a sampled high we after a clock implies that load on the preceding update. Power-up equality remains unknown. FDRE INIT and inversion fields are empty. slow_rst comes from stage 7 FDPE (INIT 1'b0, PRE rst, D stage 6, CE high). Its assertion, release and upstream sequencing are unproved. The RAM reset pins are low. Cancellation depends on logic.

## What the missing bits permit

For each LUT, output is INIT indexed by the sum of I[k] times 2^k. Identical pin order makes equality over all 32 rows equivalent to equality of the two 32-bit masks. **Zero of 130 actual mask comparisons are possible.** An empty value supplies no bits.

As a sensitivity test, assume aligned address copies, normal polarities, group g mapped directly to high nibble h, and effective gating by ENARDEN AND WEA. One possible completion uses WEA = !slow_rst AND (h = g), ENARDEN = we AND (h = g). The script checks all 32 rows per LUT and 64 combinations per cell per WEA pin, including unused banks. A second possible WEA decode targeting g XOR 1 on one side differs on two rows per pair. For group 0 lane 1 the first masks are WEA 0x1 and ENARDEN 0x2. Changing WEA[1:0]’s common driver to 0x10 drops that side at h=0, we=1, slow_rst=0 while the other side asserts. These are hypothetical witnesses to insufficient evidence. The route could also factor the decode differently.

## RAM behavior and remaining checks

All cells report read/write widths 1 on both ports, COMMON clock domains, A READ_FIRST, B WRITE_FIRST, DOA_REG and DOB_REG 0, ECC disabled, cascade orders NONE, cascade data and selects low with mux enables high. Both clock pins share the register clock. All 5,120 WEBWE pins are low. Ten ENBWREN nets and 640 distinct DOUTBDOUT[0] nets are visible. RAM_MODE is absent and inversion fields are empty. Cross-port collision behavior and downstream read selection remain unresolved.

A and B row pins 0–14 match wr and rd bit labels respectively, and DINADIN[0] matches wd lane j across all groups. This supports nine full 32K regions plus 21,376 legal rows in group 9 for 316,288 words. Labels alone cannot establish replica contents, physical bank order or readback.

1. From the hash-matched route obtain only the 270 named LUT equations or nonempty 32-bit INITs with logical pin mappings, using a functional netlist if property export stays blank. Capture effective inversions and register initial states. Reject missing values. Compare all 32 rows per pair and all 64 joint rows per lane against the confirmed bank map, including reset and we low.
2. Trace row/data copies, read enables and output muxes. Check startup and reset history, legal last-bank bounds, arbitrary 64-bit writes, hold and old-data collisions under confirmed primitive semantics. Resolve active unused-pin legality against applicable RAMB36E2 guidance independently.

Local routed inventory test and ten index unit tests passed. The repository index check reported unrelated drift. No RTL simulation rerun. Raw evidence unchanged.
