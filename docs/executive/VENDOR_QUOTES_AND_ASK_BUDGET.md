# ExperimentEML · Vendor Quotes Ledger and Costed Antler India Pre-Seed Ask

**Kartar AI Labs · 22 December 2026 · Prepared by Sachmeet Singh Bhatia for the Antler India investment conversation**

Companion files: [Antler India outreach brief](ANTLER_INDIA_OUTREACH_BRIEF.md) · [deck](INVESTOR_DECK.md) · [pre-read](EXECUTIVE_SUMMARY_AND_VC_PREREAD.md) · [diligence Q&A](VC_DILIGENCE_QA_AND_STORYLINE.md) · [trust boundary](../../TRUST_BOUNDARY.md)

**How to read this file.** Every money figure comes from [`ask_budget.py`](ask_budget.py), which holds each rate, quantity and assumption in one place and prints the tables below. `python3 docs/paper/verify_log8_paper_numbers.py` checks that each number here is either in a source report or produced by that script. Each line carries one of three tiers:

| Tier | Meaning | What it is not |
|---|---|---|
| **Published Rate** | A price the vendor lists publicly, with the page and the date we read it | A quote. Prices, shuttles and eligibility change |
| **Broker Reference** | A published MPW broker list price (Europractice). **Formal quote required** | A reservation, or a price for our exact area, node options and packaging |
| **Planning Assumption** | Our own estimate: salaries, hours, FX, duty, contingency | A vendor number of any kind |

**We hold no signed vendor quote and no quote letter for any line.** Section 1.3 lists the exact requests for quotation (RFQs) we send next. Technical results are copied from the reports cited in the deck, at their stated grades.

---

## Section 1 · Published vendor pricing and broker reference ledger

All pages were read on **22 December 2026**. Planning FX: **EUR 1 = $1.1** and **$1 = INR 88**. At INR 88, Antler's INR 4 Cr is about $454,545. Antler's own page gives both ~$470K and ~$425K, so we plan against the lower figure.

### 1.1 Ledger

| # | Item | Vendor | Unit rate | Tier | Source, read 22 Dec 2026 | What it buys us |
|---:|---|---|---|---|---|---|
| 1 | Tiny Tapeout digital tile, SKY130 | Tiny Tapeout | **EUR 80 per tile** | Published Rate, **reconfirm** | Rate supplied with this brief. The [calculator](https://app.tinytapeout.com/) did not render for our reader, and [tinytapeout.com](https://tinytapeout.com/) states only that pricing depends on size, shuttle and analog/digital | One 1×1 tile on a shared die |
| 2 | Tiny Tapeout devkit (1 demo board + 1 breakout board) | Tiny Tapeout | **EUR 300** | Published Rate, **reconfirm** | As row 1. Devkit contents from the [FAQ](https://tinytapeout.com/faq/) | Board to clock and read our tile |
| 3 | Tiny Tapeout shipping | Tiny Tapeout | **EUR 15** | Published Rate, **reconfirm** | As row 1 | — |
| 3a | → Log8-only `tt_um_r1_log8_reuse`, 1×1 | Tiny Tapeout | EUR 395 ≈ $434.50 | Derived from rows 1–3 | — | First fabricated Log8 arithmetic |
| 3b | → Paired Log8/INT8 die, 1×2 | Tiny Tapeout | EUR 475 ≈ $522.50 | Derived from rows 1–3 | A 1×2 trial and both 1×1 pairs routed locally ([R1_CHIP](../research/R1_CHIP.md)) | Log8 and INT8 lanes on one die, one supply, one clock |
| 4 | chipIgnite tapeout | ChipFoundry | **$14,950 per tapeout** | Published Rate | [chipfoundry.io/chipignite](https://chipfoundry.io/chipignite): "100 QFN-packaged parts or Bare Die", "Up to 15mm² of die space with a standard I/O ring". The page does not name the PDK. chipIgnite has been a SkyWater SKY130 programme | A dedicated die with its own supply pins: the clean same-die Log8 vs INT8 energy measurement, or an open-PDK R2 test chip |
| 5 | MPW, TSMC 65 LP MS RF (mini@sic) | Europractice | **EUR 4,491** for 1 mm² minimum, **EUR 419 per extra 0.1 mm²** | Broker Reference, **formal quote required** | [Europractice schedules and prices 2026](https://europractice-ic.com/schedules-prices-2026/), standard (non-academic) price | R2 test die at 3 mm²: EUR 12,871 ≈ $14,158 |
| 6 | MPW, TSMC 40 LP MS RF (mini@sic) | Europractice | **EUR 21,386** for 3 mm² minimum, **EUR 664 per extra 0.1 mm²** | Broker Reference, **formal quote required** | As row 5. 28 nm and 40 nm areas are on-silicon, so designed area can be area/0.81 | R2 test die at 3 mm²: EUR 21,386 ≈ $23,525 |
| 7 | MPW, TSMC 28 HPC+ RF (mini@sic) | Europractice | **EUR 10,609** for 1 mm² minimum, **EUR 919.19 per extra 0.1 mm²** | Broker Reference, **formal quote required** | As row 5 | At 3 mm²: EUR 28,992.80 ≈ $31,892 before EDA and IP access. **Seed round, not this ask** |
| 8 | MPW, GF 28 nm SLPe | Europractice | **EUR 12,430 per mm²**, 4 mm² minimum | Broker Reference, **formal quote required** | As row 5 | At the 4 mm² minimum: EUR 49,720 ≈ $54,692. **Seed round** |
| 9 | MPW, IHP SG13 130 nm SiGe:C BiCMOS | Europractice | **EUR 4,500 per mm²**, minimum charge equivalent to 0.8 mm² | Broker Reference, **formal quote required** | As row 5 | Open-PDK 130 nm alternative to SKY130 |
| 10 | MPW, GF 130 nm BCDlite | Europractice | **EUR 1,760 per mm²**, 12 mm² minimum | Broker Reference, **formal quote required** | As row 5 | Large-area 130 nm option, not planned |
| 11 | Shared-block MPW, TSMC | Muse Semiconductor | **No public price** | Quote only | The [shared-block pricing page](https://www.musesemi.com/shared-block-tapeout-pricing) shows no price text to our reader | Second broker quote for rows 5–7 |
| 12 | `f2.6xlarge` On-Demand, us-east-1 (1 VU47P FPGA, 24 vCPU) | AWS | **$1.980 per hour** | Published Rate | [Vantage EC2 index](https://instances.vantage.sh/aws/ec2/f2.6xlarge), updated 22 Dec 2026. Confirm in the AWS Price List before purchase | B=2/B=4 board runs, sustained-decode energy |
| 13 | `r7i.4xlarge` On-Demand, us-east-1 (Vivado builder) | AWS | **$1.0584 per hour** | Published Rate | [Vantage](https://instances.vantage.sh/aws/ec2/r7i.4xlarge), updated 22 Dec 2026. Our own watchdog used the same $1.0584/hour ([R1_VIVADO](../research/R1_VIVADO.md)) | FPGA builds |
| 14 | `p5.48xlarge` On-Demand, us-east-1 (8× H100) | AWS | **$55.04 per hour** | Published Rate | [Vantage](https://instances.vantage.sh/aws/ec2/p5.48xlarge), updated 22 Dec 2026 | 7B/8B held-out eval and Log8 QAT; 70B eval |
| 15 | `p4d.24xlarge` On-Demand, us-east-1 (8× A100) | AWS | **$21.957642 per hour** | Published Rate | [Vantage](https://instances.vantage.sh/aws/ec2/p4d.24xlarge), updated 22 Dec 2026 | Cheaper eval-only fallback |
| 16 | Bench rig: source-measure unit, scope/logic analyser, two bring-up PCB spins, probes, host boards | Several | $14,000 in total | Planning Assumption | No vendor read yet. Includes India import duty | Real bench mW and pJ/dot |
| 17 | Packaging, dicing, R2 bring-up PCB and socket | Broker or OSAT | $11,000 in total | Planning Assumption | Not yet read | R2 bring-up |

**What our own F2 history says about cloud cost.** One earlier build-and-board cycle cost an estimated $4.3589 for the builder and $1.0197 for the board, **$5.38** in total ([R1_CLOUD](../research/R1_CLOUD.md), watchdog estimate, not an invoice). The two instances together cost $3.0384 per hour of overlap. Board time is cheap. The scarce inputs are engineering time and a clean signoff.

### 1.2 Where the supplied figures and the vendor pages disagree

We kept the vendor's own figure wherever they differ, and we say so here.

- **Tiny Tapeout: no SKY130 shuttle is open today.** [tinytapeout.com/chips](https://tinytapeout.com/chips/) lists TTSKY26e as closed on 30 November 2026. The next SKY130 runs are **TTSKY27a (May 2027 deadline)** and **TTSKY27b (September 2027)**. The only open shuttle is **TTIHP27a**, on IHP's 130 nm PDK, which closes on 8 March 2027 with estimated shipping on 23 August 2027. Our package is hardened for SKY130, so TTIHP27a would need re-hardening on IHP. The EUR 80 / 300 / 15 rates could not be confirmed on a readable page and stay marked *reconfirm*.
- **ChipFoundry shuttle dates conflict on its own page.** One banner says "December sold out. We are planning a February 2027 shuttle". Another says CI2612 is open. The schedule table lists **CI2705 (tapeout 19 May 2027)** and **CI2709 (tapeout 22 September 2027)**. We plan the paired die on CI2709 and confirm the dates in RFQ-2.
- **Europractice 2026 list prices replace the supplied broker ranges.** We were given 130 nm at about EUR 1,400–1,500 per mm², 65 nm at $3,800–4,700 per mm², 40 nm at $5,000–7,250 per mm² and 28 nm at $10,000–14,000 per mm², with a 9–10 mm² minimum. The 2026 Europractice page differs:
  - **Minimum areas.** TSMC mini@sic minimums are **1 mm²** (65 nm, 28 nm) and **3 mm²** (40 nm), not 9–10 mm².
  - **Incremental rates.** These fall inside or near the supplied ranges: EUR 4,190 per mm² at 65 nm (EUR 419 per 0.1 mm²), EUR 6,640 per mm² at 40 nm and EUR 9,191.90 per mm² at TSMC 28 nm. GF 28 nm lists EUR 12,430 per mm².
  - **130 nm.** IHP's 130 nm process is EUR 4,500 per mm², and GF's 130 nm BCDlite is EUR 1,760 per mm². Neither matches the supplied EUR 1,400–1,500 figure.
  - **Muse Semiconductor** shows no public price.
- **Shuttle price is not the whole cost of a TSMC node.** TSMC PDKs need an NDA, commercial EDA licences and usually SRAM compiler and I/O IP. None of that is on the Europractice price list. We reserve $35,000 for it and ask for it in RFQ-4. On SKY130 or IHP the open LibreLane/OpenROAD flow we already use applies, and that reserve goes back to runway.
- **Antler's cheque in dollars.** [india.antler.co](https://india.antler.co/) states "INR 4Cr (~$470K)" in one place and "up to ~$425K (~INR 4 crores)" in its FAQ. The equity is "11%" in both. The budget below fits inside **$425K**.

### 1.3 RFQ checklist: what we request next

None of these has been sent. Each RFQ names the deliverable we need in writing.

| RFQ | To | Ask, in writing | Needed by |
|---|---|---|---|
| RFQ-0 | Tiny Tapeout | Current EUR price per digital tile, devkit and shipping for **TTSKY27a**, invoiced to an Indian Pvt Ltd. Prepurchase terms. Can one project's supply current be isolated on the shared die, or is a per-project power measurement limited by the shared rail? Cost of re-hardening for TTIHP27a | Residency week 1 |
| RFQ-1 | Tiny Tapeout | Same for a **1×2** paired tile and one extra devkit. Date the TTSKY27a submission closes | Residency week 1 |
| RFQ-2 | ChipFoundry | chipIgnite quote for **CI2709**: confirm PDK (SKY130), $14,950 inclusions, QFN pin count and package, bare-die option, Caravel harness requirements, shipping to Bengaluru, payment schedule, firm tapeout and delivery dates | Month 2 |
| RFQ-3 | Europractice | Formal quote, **TSMC 65 LP and 40 LP mini@sic at 3 mm²**, standard industrial price: run dates in 2027–28, number of dies returned, packaging (QFN/CQFP) and dicing prices, eligibility for an Indian startup | Month 6 |
| RFQ-4 | Europractice and TSMC Design Center Alliance partners | TSMC PDK access and NDA path for a startup. Commercial EDA licence options (Cadence and Synopsys startup programmes). Standard-cell, I/O and SRAM compiler IP costs for 65/40 nm | Month 6 |
| RFQ-5 | Muse Semiconductor | Shared-block quote for the same 3 mm² TSMC 65/40 nm die, as a second price | Month 6 |
| RFQ-6 | Antler India | Which perks make up the "$1M in AI-relevant perks". Is AWS Activate the AWS route? Which credit tier? Do credits cover F-family (`f2.6xlarge`) and P-family (`p5.48xlarge`) instances? Expiry dates. Help with the GPU quota | IC stage |
| RFQ-7 | AWS | Service-quota increase for P-family On-Demand vCPUs in us-east-1 (8× H100 needs 192 vCPU). Confirm that our F quota covers `f2.6xlarge` | Month 1 |
| RFQ-8 | Bench vendors (Keysight / Tektronix-Keithley / Rigol distributors in India) | Source-measure unit with µA resolution, a 4-channel mixed-signal scope, delivered Bengaluru, with GST | Month 3 |
| RFQ-9 | PCB fab and assembly (Indian and overseas) | Two spins of a 4-layer bring-up board with QFN socket and current-sense headers | Month 4 |
| RFQ-10 | AMD distributor | Price and lead time of an owned HBM FPGA card, for wall-plug J/token. Only if Gate T1-3 shows the F2 sensors cannot give board energy | Month 6 |

---

## Section 2 · Costed Antler India pre-seed budget

**The ask:** INR 4 Cr (~$425K–$470K) for 11% from Antler India, plus Antler's AI perks. **The base plan costs $398,028 with a 15% contingency (INR 3.50 Cr at INR 88).** It funds 18 months and four silicon tracks with a team of three.

**Planning anchors.** Month 0 is the month the money lands, February 2027 if the 3-week decision lands in January. Salaries are Bengaluru CTC (planning). India duty and IGST on imported silicon are taken as 20% (planning). Contingency is 15% of the base and is held centrally.

### 2.1 Summary by track

| Track | What it buys | Cash | Perk-funded, list-price equivalent |
|---|---|---:|---:|
| **1 · First fabricated CMOS** | Tiny Tapeout SKY130 Log8-only 1×1 and paired 1×2, ChipFoundry dedicated paired die, bench power rig | **$34,111** | — |
| **2 · Retire the equal-quality risk** | Pre-registered held-out 7B/8B eval, Log8-aware QAT, 70B eval if perks allow | **$7,000** | $22,016 (400 `p5.48xlarge` hours). 70B stretch: $110,080 (2,000 hours) |
| **3 · F2 board J/token and B=2/B=4** | 60 builds and 400 board hours on the Combo 1 lineage. Optional owned card | **$9,500** | $1,546.02 (240 h `r7i.4xlarge` $254.02, 400 h `f2.6xlarge` $792.00, storage $500) |
| **4 · R2 64×4 MPW reserve** | One open-PDK or TSMC 65/40 nm shuttle, packaging, bring-up PCB, PDK/EDA/IP access | **$75,000** | — |
| **5 · Lean Bengaluru team, legal/IP, ops** | Me full-time, Hire #1 (month 2), Hire #2 (month 4), fractional ASIC contractor, legal, IP, coworking, compliance, travel | **$220,500** | — |
| **Base** | | **$346,111** | **$23,562.02** in the base plan |
| **Contingency, 15%** | Covers the whole perk-funded base ($23,562.02) if perks fall through, with $28,355 left | **$51,917** | |
| **Total** | 18 months | **$398,028** (INR 3.50 Cr) | |
| **Bridge reserve** | Unspent cash after month 18, at the steady burn of $10,090/month | **$26,972** at $425K (2.7 months) · **$71,972** at $470K (7.1 months) | |

Cash spent on silicon and compute (Tracks 1–4) is $125,611: about a third of the base. Antler's perks carry the GPU and FPGA hours.

### 2.2 Line items

**Track 1 · First fabricated CMOS ($34,111)**

| Line | USD | Tier | Tranche |
|---|---:|---|---|
| Tiny Tapeout: Log8-only 1×1 (EUR 395), paired 1×2 (EUR 475), spare devkit for Hire #1 (EUR 300), one 1×2 re-spin on TTSKY27b (EUR 475). EUR 1,645 in total | 1,809.50 | Published Rate, reconfirm | 1 |
| Freight, customs and IGST on Tiny Tapeout parts (20%) | 361.90 | Planning | 1 |
| Bench rig A: source-measure unit, host FPGA/MCU boards | 7,000.00 | Planning | 1 |
| ChipFoundry chipIgnite paired Log8/INT8 die, CI2709 (100 QFN parts or bare die, up to 15 mm²) | 14,950.00 | Published Rate | 2 |
| Freight, customs and IGST on ChipFoundry parts (20%) | 2,990.00 | Planning | 2 |
| Bench rig B: scope/logic analyser, two bring-up PCB spins, probes | 7,000.00 | Planning | 2 |

*Why two shuttles.* Tiny Tapeout is the cheapest way to fabricate the exact `pe.sv` and to replay the tiny-LLM and DeepSeek-slice demos that pass in Icarus today. Our paired 128-dot replay estimate puts Log8 at +2.18% energy against INT8 at small scale ([R1_CHIP](../research/R1_CHIP.md)). Settling that needs a supply we can measure. If a single Tiny Tapeout project's current cannot be isolated on the shared die (RFQ-0), the ChipFoundry die with its own supply pins is where the same-die Log8 vs INT8 number comes from.

**Track 2 · Retire the equal-quality risk ($7,000 cash; perk-funded compute)**

| Line | USD | Tier | Tranche |
|---|---:|---|---|
| 400 `p5.48xlarge` hours at $55.04 (7B/8B held-out eval, QAT runs and ablations) | 22,016.00 perk-funded | Published Rate × Planning hours | 1–2 |
| 2,000 `p5.48xlarge` hours for 70B held-out eval + QAT, **only if perks cover it** | 110,080.00 perk-funded, stretch | Published Rate × Planning hours | 2–3 |
| GPU cash fallback if perks exclude a needed instance, plus eval storage | 7,000.00 cash | Planning | 1 |

The measurement is a pre-registered benchmark on documents we did not select on. Today's 64-document result on DeepSeek-R1-Distill-Qwen-1.5B is +0.019492 nats/token over BF16 for center8+k2, against +0.137449 for full INT8 (7.05× closer). No configuration yet has a 95% upper endpoint under +0.02, and nothing above 1.5B has been tested. The CPU run that produced it scored 24,576 targets.

**Track 3 · F2 sustained-decode board J/token and B=2/B=4 batching ($9,500 cash; perk-funded hours)**

| Line | USD | Tier | Tranche |
|---|---:|---|---|
| 240 `r7i.4xlarge` builder hours at $1.0584 (60 builds at the 240-minute builder timer) | 254.02 perk-funded | Published Rate × Planning hours | 1–2 |
| 400 `f2.6xlarge` board hours at $1.980 | 792.00 perk-funded | Published Rate × Planning hours | 1–2 |
| S3, EBS and transfer | 500.00 perk-funded | Planning | 1–2 |
| F2 cash buffer if perks exclude F-family instances | 1,500.00 cash | Planning | 1 |
| Owned HBM FPGA card for wall-plug J/token. Optional, decided at month 6 (RFQ-10) | 8,000.00 cash | Planning | 2 |

Today's physical result is the Combo 1 image `agfi-0d3124de1dfde29ed`: 3/3 reloads with exact tokens, median 244.411 ms, 0 DSPs, 236,992 LUTs (18.18%), 10 W on the Vccint rail, `r1_scope` 0 CDC findings. 10 W is one rail, not board energy per token. The B=4 standalone map needs 72.6% of LUTs before shell and routing, so B=2 goes first and uses some of the 81.82% of LUTs the B=1 build leaves free.

**Track 4 · R2 64×4 MPW test-chip reserve ($75,000)**

| Line | USD | Tier | Tranche |
|---|---:|---|---|
| MPW shuttle fee reserve | 25,000.00 | Broker Reference | 3 |
| PDK, EDA and IP access for a TSMC node, part A (zero on an open PDK) | 15,000.00 | Planning | 2 |
| PDK, EDA and IP access, part B | 20,000.00 | Planning | 3 |
| Packaging and dicing | 6,000.00 | Planning | 3 |
| Bring-up PCB and test socket | 5,000.00 | Planning | 3 |
| MPW freight and duty | 4,000.00 | Planning | 3 |

*Sizing the R2 test die.* The full R2 v2 tile model is 0.2749243 mm² of logic and 6.4620844 mm² including SRAM, at a Nangate45 proxy. A test chip does not need the full weight buffer. It needs the 64×4 tile, the pipelined drain and enough SRAM to replay real layers, so we plan a **3 mm²** designed area (planning assumption, to be fixed by the routed floorplan).

| Option at 3 mm² | Shuttle fee | Fits the $25,000 reserve? | Extra cost | When |
|---|---:|---|---|---|
| ChipFoundry chipIgnite, SKY130 (open PDK) | $14,950 (up to 15 mm²) | Yes | None. Open flow we already run. Slow 130 nm logic | This ask |
| TSMC 65 LP mini@sic | EUR 12,871 ≈ $14,158 | Yes | PDK/EDA/IP access (reserved, RFQ-4) | This ask |
| TSMC 40 LP mini@sic | EUR 21,386 ≈ $23,525 | Yes | PDK/EDA/IP access (reserved, RFQ-4) | This ask, if RFQ-4 fits the $35,000 reserve |
| TSMC 28 HPC+ mini@sic | EUR 28,992.80 ≈ $31,892 | No | Higher IP and EDA cost, larger team | **Seed round** |
| GF 28 nm SLPe (4 mm² minimum) | EUR 49,720 ≈ $54,692 | No | As above | **Seed round** |

**Node decision rule (month 9).** Pick the cheapest node that measures **block energy per dot at equal arithmetic** against the INT8 and BF16-input Q14 blocks on the same die. That is Gate 4 in the deck. Pick 65/40 nm only if RFQ-4 lands inside the $35,000 access reserve. Otherwise tape out on SKY130 chipIgnite and return the unused reserve to runway. A **28 nm or advanced-node MPW is a seed-round item.** It becomes fundable once Tracks 1–3 have passed and a design partner has named a workload, a power envelope and a decision date.

**Track 5 · Lean Bengaluru team, legal/IP and ops ($220,500)**

| Role | Start | Monthly CTC (planning) | 18-month cost |
|---|---|---:|---:|
| Sachmeet Singh Bhatia, founder, full-time (architecture, Lean, QAT, partner work) | Month 1 | INR 1.5 lakh | $30,682 |
| Hire #1 · Independent replication / RTL engineer: rebuilds pinned F2 and SKY130 results from our runbooks, then owns B=2/B=4 | Month 2 | INR 2.5 lakh | $48,295 |
| Hire #2 · Physical silicon / verification engineer: Tiny Tapeout and chipIgnite bring-up, bench rig, R2 floorplan with SRAM macros | Month 4 | INR 3.0 lakh | $51,136 |
| Benefits and statutory costs, 8% of salaries | — | — | $10,409 |
| Fractional ASIC PD/signoff contractor, months 9–15, for the R2 tapeout | Month 9 | — | $18,000 |

| Other Track 5 lines | USD | Tranche |
|---|---:|---|
| Legal: Antler round documents and ESOP pool | 6,000 | 1 |
| IP: provisional filings, only after the literature check (no novelty claim before it) | 8,000 | 1 |
| IP: PCT / national phase | 12,000 | 2 |
| Recruiting | 3,000 | 1–2 |
| Workstations | 6,000 | 1 |
| Ops over 18 months: coworking (3 seats × INR 12,000/month), CA/compliance (INR 25,000/month), SaaS $2,500, insurance $2,000, travel $10,000 | 26,977 | 1–3 |

### 2.3 Tranche-gate release schedule

We plan on Antler's investment arriving in one transfer (to confirm in the term sheet). **The tranches are our own release discipline:** cash for the next tranche is not committed until its gate is reported to Antler in writing, with the evidence file and the grade. Contingency ($51,917) is released only against a written variance note.

| Tranche | Window | Cash released (before contingency) | What it funds |
|---|---|---:|---|
| **T1** | Months 0–6 | **$86,096** (INR 75.8 lakh) | Tiny Tapeout TTSKY27a submissions, bench rig A, held-out 7B/8B eval and QAT, F2 B=2, Hire #1 and Hire #2, legal, provisionals |
| **T2** | Months 6–12 | **$131,764** (INR 116.0 lakh) | ChipFoundry paired die on CI2709, bench rig B, F2 B=4 and sustained-decode energy, R2 routed with SRAM macros, PDK/EDA access part A, PCT |
| **T3** | Months 12–18 | **$128,252** (INR 112.9 lakh) | R2 MPW tapeout, packaging, bring-up, seed raise on measured data |

**Gate T1 · month 6.** All four must pass before T2 is committed.

| # | Pass | Fail → stop trigger |
|---|---|---|
| T1-1 | Log8-only 1×1 and paired 1×2 pass the **official Tiny Tapeout precheck** and are submitted to TTSKY27a, or to TTSKY27b if the deadline moves | Two failed prechecks: submit the smaller Log8-only variant alone and move the paired energy test entirely to the ChipFoundry die |
| T1-2 | On a fresh, pre-registered held-out corpus, **at least one 7B/8B model** has a center8+k2 or Log8-QAT configuration with a **95% upper bound under +0.02 nats/token** over BF16 | **No pass: Track 4 is frozen** ($75,000 not committed). Silicon spend stops at Track 1. The plan is re-cut with Antler around quality research and Certify |
| T1-3 | F2 **B=2** build: 3/3 reloads with exact tokens and beat counts, `r1_scope` clean. A written method for board J/token from the F2 sensors, or the decision to buy the owned card | B=2 fails to route: B=4 is dropped and Track 3 ends at B=1 sustained-decode energy |
| T1-4 | Hire #1 **independently reproduces** the Combo 1 result from the runbooks: same tokens `692 151649`, same 96,672,352 beats | No independent reproduction: no new hardware claim goes into investor material until it is reproduced |

**Gate T2 · month 12.** All must pass before T3 is committed.

| # | Pass | Fail → stop trigger |
|---|---|---|
| T2-1 | **Measured same-die pJ/dot, Log8 vs INT8,** from Tiny Tapeout silicon if it has returned, otherwise from the ChipFoundry die by month 14 | Log8 ≥ INT8 pJ/dot with no explained cause: **no R2 tapeout as an energy test.** Track 4 reserve goes back to runway |
| T2-2 | R2 64×4 tile with pipelined drain and real SRAM macros **routed, DRC/LVS clean** in the chosen PDK. Node chosen by the month-9 rule | Not clean by month 12: the MPW moves to the seed round and the reserve returns to runway |
| T2-3 | F2 **sustained-decode board J/token** measured on the B=2 or B=4 image, with a new release reaching global signoff PASS or a documented vendor-shell review | No board J/token method works: the owned-card measurement replaces it, or Track 3 closes with a written verdict |
| T2-4 | 70B held-out eval run if perks covered it, reported at its grade | Perks not available: 70B moves to the seed round. Not a stop |

**Gate T3 · month 18.**

| # | Pass | Fail → stop trigger |
|---|---|---|
| T3-1 | R2 test chip **taped out by month 14**. First measured **block energy per dot at equal arithmetic** by month 18 if the shuttle returns on schedule | Shuttle slips: bring-up continues on the bridge reserve. Seed materials say "taped out, not yet measured" |
| T3-2 | Seed round opened on measured data: same-die pJ/dot, held-out 7B+ quality, F2 board J/token | — |
| T3-3 | In parallel: at least 2 Certify buyers with a paid repeat or CI renewal | Fewer: Certify stays a discovery channel only |

**Stop triggers that apply at any time.**
- The day-21 Certify funnel kill signal: fewer than 2 discovery calls from 20 teardown-first contacts. Response: change the ICP and the hook.
- Any number in investor material that cannot be traced to a report: it is withdrawn and logged in [ERRATA](../../ERRATA.md).

### 2.4 Antler's perks: what they carry and what happens without them

Antler lists "over $1M in AI-relevant perks" and "up to $4M in total perks". The base plan uses **$23,562.02** of list-price compute. That is 400 `p5.48xlarge` hours, 240 `r7i.4xlarge` hours, 400 `f2.6xlarge` hours and $500 of storage. The 70B stretch adds $110,080. We do not yet know which providers the perks cover or whether F- and P-family instances are eligible (RFQ-6). **If no perk applies, the 15% contingency covers the base compute in cash ($23,562.02 of $51,917), and the 70B stretch moves to the seed round.**

### 2.5 Parallel self-funding wedge: EML Certify (upside, not relied on)

EML Certify is a fixed-scope, five-business-day precision audit of one kernel change at a **proposed USD 4,000** (50% at kickoff, 50% at acceptance). We are pre-revenue and launching the first audits now. **Year-1 assumed upside: 10 audits × USD 4,000 = USD 40,000.** The 18-month base plan **does not rely on it**: every number in Section 2.1 holds with Certify revenue at zero. Certify revenue would extend the bridge reserve, at about 4.0 months of steady burn for USD 40,000. Its main job is discovery: warm introductions to the kernel and silicon teams that Tracks 2 and 4 need.

### 2.6 What this ask does not buy

- A 28 nm or advanced-node MPW, a full-system R2 chip, or a GHz-class implementation. Those are seed-round items, after the gates above.
- A measured multi-chip system. The 70B and 671B results stay an analytic model.
- Any guarantee that a vendor price holds. Every Published Rate and Broker Reference line is re-quoted before purchase.

---

## Section 3 · Ready-to-paste Slide 14 ask table

Same two columns and four rows as `build_slide_14_ask_founder()` in [`build_investor_pptx.py`](build_investor_pptx.py).

| Ask Component | Status & Governance |
|---|---|
| Amount, runway & hires | INR 4 Cr (~$425K–$470K) for 11% from Antler India. Base plan $398,028 incl. 15% contingency: 18 months, me + replication/RTL engineer (month 2) + physical-silicon/verification engineer (month 4) |
| Vendor quotes | Published rates ledgered 22 Dec 2026: ChipFoundry $14,950/tapeout · F2 $1.980/h · r7i $1.0584/h · p5 $55.04/h. Tiny Tapeout and Europractice/Muse formal quotes requested. None signed yet |
| Contingency & stop date | 15% ($51,917) held centrally · tranches gated at months 6 and 12 · stop date month 18, with a 2.7–7.1 month bridge reserve |
| Fixed stop triggers | No held-out 7B/8B config under +0.02 at 95% by month 6 → R2 MPW frozen · same-die Log8 ≥ INT8 pJ/dot → no R2 energy tapeout · Certify < 2 calls / 20 contacts by day 21 |

Drop-in `rows` for the existing `add_table(...)` call (column widths `[1.88, 4.39]` unchanged):

```python
[
    ["Amount, runway & hires", "INR 4 Cr (~$425K–$470K) for 11% from Antler India. Base plan $398,028 incl. 15% contingency: 18 months, me + replication/RTL engineer (month 2) + physical-silicon/verification engineer (month 4)"],
    ["Vendor quotes", "Published rates ledgered 22 Dec 2026: ChipFoundry $14,950/tapeout · F2 $1.980/h · r7i $1.0584/h · p5 $55.04/h. Tiny Tapeout and Europractice/Muse formal quotes requested. None signed yet"],
    ["Contingency & stop date", "15% ($51,917) held centrally · tranches gated at months 6 and 12 · stop date month 18, with a 2.7–7.1 month bridge reserve"],
    ["Fixed stop triggers", ("No held-out 7B/8B config under +0.02 at 95% by month 6 → R2 MPW frozen · same-die Log8 ≥ INT8 pJ/dot → no R2 energy tapeout · Certify < 2 calls / 20 contacts by day 21", C_WARN, True)],
]
```

The longer cells may need `font_size=8.2` to fit the existing 2.86-inch table height. Render-check the slide after pasting.
