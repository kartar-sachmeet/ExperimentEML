# HC clock review | 2026_12_19-101811 | HOLD

The constrained pass does not close clock coverage. The new probe exposes 35 clock sinks and all 2,372 reported no-load nets. It does not establish operating mode or full-shell connectivity. No waiver recommended.

## Evidence boundary

Read evidence/reports/status.txt first. All four scripts recorded DONE, no ERROR, exit.code 0. The probe's checkpoint hash guard matches cloud/results/evidence/checkpoint.sha256 for this route. This is an archive comparison, without a new checkpoint read. Both December 19 report sets and December 18 drain build 145539 have identical check.rpt lines 32–978. The comparison below updates cloud/independent-review.md.

The diagnostic log warns of Abstract Shell coverage limits (DRC 23-814 in vivado.log L285), 88 CL_ILA debug restrictions and 11 empty fanin queries. target_drc.rpt L6 incorrectly displays a reset pin as the check list and L10 says “ignored”. Both baseline DRC headers say “Fully Routed”. The archived Tcl, target summary and actual detail rows agree with violation_objects.txt on 133 results across four selected rules (1 PDCN, 130 REQP, 1 RTSTAT, 1 HDPRA). HDPRA returns a count alone, without cell/net detail. No site query was made. This is a targeted cross-check only.

## Clock findings

* **HIGH, 35 no-clock pins.** Both bufg_gt_sysclk roots resolve once. Each O has a GLOBAL_CLOCK net named ext_ch_gt_drpclk and no returned clock. Each I, CE, CEMASK, CLR, CLRMASK and DIV[2:0] returns empty net and clock collections. Empty queries cannot distinguish unavailable connectivity from actual disconnection. No UNAVAILABLE rows. Timing and all-arc fanout match by exact pin and primitive, with empty clocks throughout.
* The bridge root reaches 33 SH_ICAP FDRE C pins (8 status, 24 data out, 1 EOS) and ICAPE3 CLK. The host root reaches the FDCE C pin of sys_reset_in_async_rst_inst stage 0. These are direct probe observations. The split matches check.rpt L34/71 numerically. Masked rows cannot be joined individually.
* Effective XDC generated setup/hold false paths explicitly target all 35 cells (L47904/47991 and L48904/49850–49883). L27205 separately cuts through host src_arst. The sysclk placement examples at L717/1142/2283 are comments. No active explicit root or drpclk constraint or set_case_analysis command was found. A cell exception neither supplies a clock nor proves inactivity. The exception summaries do not certify coverage per pin.
* **MEDIUM, 883 max-delay exclusions.** check.rpt L76–976 reports constant_clock 0 and ordinary unconstrained max-delay pins 0, separately listing 883 due to constant clock. Visible rows comprise 93 CL_VIO_ILA and 11 DDR XSDB arbiter pins. Partial labels show ila_vio_counter on 676 and vio_0 on one. Another 102 are fully masked. No source or enable trace was collected for this population. Keep the one LOW pulse-width pin separate and unidentified.

## No-load and BSCAN findings

RTSTAT-10 text including its 15 of 1,334 nets/buses sample matches both December 19 sets and December 18. Only the current probe establishes the full set of 2,372 distinct net names. Prior full-set equality remains unverified.

| Visible scope | Nets | Breakdown |
|---|---:|---|
| RL_SHIM | 1,491 | PCIM 755 (AR 91, AW 87, W 577), DMA_PCIS 525 (B 6, R 519), other 211 |
| CL | 552 | DDR 455, HBM 34, ILA 31, VIO 6, capture and drck 2, R1 master 24 |
| HBM_SHIM | 166 | Pipeline nets |
| RL | 130 | Includes host reset arststages_ff[0] |
| SH_ICAP | 33 | 24 data out, 8 status, 1 EOS |

The ICAP and reset names overlap the fanout hierarchy. RTSTAT supplies no driver-to-sink proof, especially for ICAPE3 CLK or reset release. No routable load does not establish safe removal.

**R1 master.** Exactly commands FIFO doutb[63:40] appear (violation_objects L71–94). Archived direct.tgz crossing.sv L70–75 packs write at 64, address at 63:32 and data at 31:0. hdk.sv L34 passes the address to atg.sv L35/55/68–69, which only uses its low byte. The 24 bits match discarded address[31:8]. Both CDC reports still show all 65 internal command capture D pins. This supports an unused-field explanation at the decoder, conditional on correct upstream address selection.

**PDCN-1569.** The current debug LUT2 at SLICE_X175Y470/H6LUT has INIT 4'hC. For I1:I0 from 00 to 11 its output is 0,0,1,1. I0 maps id_state[0] to A1, I1 maps bscanid_en to A4, O maps to O6. The reported equation reduces to A4, exactly I1. Connected I0 has no logical influence. December 18 omitted I0 at A3 with an A5 function. No previous pin table establishes the old A5 net. Current mapping is internally consistent, while debug intent remains unverified.

## Minimum evidence to close

1. Obtain a mode-specific shell trace for both source clocks, controls and reset release, including disabled arcs, case values and the reason for each generated cut. Trace the 883 exclusions by source and enable with stable identifiers and resolve the pulse-width row. For active paths restore intended timing coverage and repeat check_timing and setup/hold checks.
2. Verify full-design drivers and intended consumers for the no-load groups, prioritizing host reset, ICAP and interface slices. Confirm upstream address decode prevents unintended aliases. Compare the BSCAN truth table against the matching debug IP specification or functional regression.

Reproduce locally with `python3 -B audit.py` from this directory. Archive checks, two probe tests, ten tool-index tests and git diff --check passed. The repository index freshness check flagged unrelated files. No index refresh or repository edits.
