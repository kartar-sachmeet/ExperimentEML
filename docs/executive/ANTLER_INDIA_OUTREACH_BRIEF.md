# ExperimentEML · Antler India Direct-Outreach Brief

**Kartar AI Labs · 24 December 2026 · Sachmeet Singh Bhatia**

Companion to the [vendor ledger and costed ask](VENDOR_QUOTES_AND_ASK_BUDGET.md), the [deck](INVESTOR_DECK.md) and the [pre-read](EXECUTIVE_SUMMARY_AND_VC_PREREAD.md). Antler India's terms below are quoted from [india.antler.co](https://india.antler.co/), read 22 December 2026: "INR 4Cr (~$470K)" for "11% equity" (the FAQ gives "~$425K"), "Over $1M in AI-Relevant Perks and upto $4M in total perks", "Funding decisions made in just 3 weeks", a "one-time INR 2L grant", a Residency "in-person in Bengaluru only for the first 2 weeks", "Next Residency will be announced soon", and "Around 50% of our investments so far have been made directly outside of the Residency". Every technical number is copied from a repository report and checked by `docs/paper/verify_log8_paper_numbers.py`.

---

## A · Direct-outreach messages

### A1 · Email (under 180 words, subject included)

**Subject:** Zero-multiplier LLM arithmetic, already running on a physical FPGA · Antler India pre-seed

Hi [Partner name],

I'm Sachmeet Singh Bhatia. At Kartar AI Labs, in India, I turned a one-operator mathematics project into Log8: a one-byte format where multiplying an LLM weight by an activation becomes adding two small codes. No multiplier.

What already exists:
- Physical AWS F2 VU47P board runs at both `B=1` and **`B=2` dual-context weight sharing** (`agfi-047528b7765ee181a`): 3/3 exact reloads, 4 decisions on `1×` weights in `335.676 ms` (`83.9 ms/dec`, **`1.46×`** physical speedup, `9 W` avg Vccint, `0` DSPs, `0` R1 CDCs, `WNS +0.038 ns`).
- Held-out 7B/8B validation on NVIDIA H100 (`Qwen2.5-7B` & `Llama-3.1-8B`): 1-byte `Log8-LoRA` (0 multipliers) cleared Gate T1-2 (`PASS`, `+0.003061` vs un-tuned BF16, Holm upper `+0.017386`) and on a brand-new 48-doc fresh split scored `+0.003265` on Qwen (vs `SmoothQuant-INT8` `+0.081871`) and `+0.004738` on Llama (vs `FP8-E4M3` `+0.013449`; *caveat: until a matched `BF16+LoRA` control runs on fresh data, part of `Log8-LoRA`'s gain may come from extra calibration-split training*), while zero-grad `SmoothLog8` scored `34/50` (`68.0%`) on Llama 4-shot GSM8K vs `BF16` `33/50` and `FP8-E4M3` `27/50` (`54.0%`).
- Submitted `50 MHz` Tiny Tapeout IHP 27a chip (`10/10` KLayout DRC, `0.460 mW`, `0 $mul`) + green official SKY130 CI (`19/19` precheck), plus routed 45 nm R2 `64×4` + 64 KiB SRAM P&R (`159.19 MHz`, `0` DRC) and R3 complex `Sheet | Flat` PE (`370.76 MHz`, `0` muls).
- 5,262+ sorry-free Lean 4 declarations (plus compiled `EML.Covering`) and a verified 16-page paper + deck. Every number traces to a report.

One F2 build-and-board cycle cost $5.38 in compute.

The open risks are real: measured energy in fabricated silicon (IHP 27a awaits shuttle return; paired Log8/INT8 die and R2 MPW follow), sustained board energy on F2, and commercial foundry SRAM compilation. Your INR 4 Cr and AI perks fund exactly those gates. I have costed 18 months line by line, with stop triggers.

May I send the one-page memo and book 20 minutes?

Sachmeet Singh Bhatia
Kartar AI Labs · [diligence pack link]

### A2 · LinkedIn connection note (under 300 characters)

> Hi [Name], I'm building Log8 at Kartar AI Labs: multiplier-free one-byte AI silicon. It runs on a physical AWS F2 FPGA (0 DSPs), beats FP8-E4M3 & SmoothQuant-INT8 on fresh 7B/8B held-out data, and is submitted on Tiny Tapeout IHP 27a (50 MHz, 0 $mul). Raising pre-seed for paired/R2 silicon. Could I send a 1-page memo?

### A3 · Forwardable blurb for a warm intro (under 80 words)

> Sachmeet Singh Bhatia (Kartar AI Labs, India) builds Log8, a one-byte multiplier-free AI arithmetic. It runs on a physical AWS F2 FPGA at both B=1 and B=2 weight sharing (3/3 exact reloads, 83.9 ms/dec, 1.46× speedup, 9 W Vccint, 0 DSPs), cleared held-out 7B/8B quality gates (beating FP8-E4M3 & SmoothQuant-INT8 on fresh data), and submitted a 50 MHz chip to Tiny Tapeout IHP 27a. Pre-revenue. Raising pre-seed for paired silicon, R2 MPW and 70B scale. Worth 20 minutes?

---

## B · One-page partner pre-read and Residency-fit memo

**To:** Antler India partners · **From:** Sachmeet Singh Bhatia, Kartar AI Labs · **Ask:** INR 4 Cr for 11%, plus AI perks, by direct investment or the next Residency

### What is already proven, and at what grade

| Result | Grade |
|---|---|
| AWS F2 `f2.6xlarge` (VU47P with HBM2): `B=1` (`agfi-0d3124de1dfde29ed`, 3/3 reloads, `244.411 ms`, `10 W`) & **`B=2` URAM288 (`agfi-047528b7765ee181a`, 24 Dec, `WNS +0.038 ns`, `241` RAMB36, `0` R1 DSPs, `0` R1 CDCs)**: **3/3 physical reloads PASS**, Ctx 0 `692 151649` + Ctx 1 `92 609` (4 decisions) on identical `96,672,352` weight beats, median **`335.676 ms`** (`83.9 ms/dec`, `11.92 dec/s`, **`1.46×`** vs B=1, `3.21×` vs RTX 4090/dec), **`9 W` avg / `13 W` max Vccint** | Physical measurement (`B=1` & `B=2`) · Vendor routed report |
| **Held-out 7B/8B (`HELDOUT_REAL`, H100):** 1-byte `Log8-LoRA` (`k2=0%`, `0` muls) cleared Gate T1-2 (`PASS`: Qwen2.5-7B `+0.003061` vs un-tuned BF16, Holm `+0.017386`) and on brand-new `fresh_untouched_48` scored Qwen `+0.003265` (vs `SmoothQuant-INT8` `+0.081871`) and Llama-3.1-8B `+0.004738` (vs `FP8-E4M3` `+0.013449`; matched `BF16+LoRA` control pending); zero-grad Llama GSM8K `SmoothLog8` `34/50` (`68.0%`) vs `BF16` `33/50` & `FP8-E4M3` `27/50` | `HELDOUT_REAL` GPU evaluation |
| **Submitted Tiny Tapeout IHP 27a (`tt_um_kartar_r1_log8`, 50 MHz, `10/10` KLayout DRC, `0.460 mW`, `0 $mul`)** + green SKY130 CI (`19/19` precheck, `25 MHz`) | Official shuttle CI (awaiting fabrication) |
| **R2 `64×4` + 64 KiB SRAM P&R (Nangate45):** **`159.19 MHz`**, `0` DRC, `1` residual max-cap (down from `28`), `19.078 mJ/token` w/ 45 nm LP SRAM (`17.3382 mJ/token` analytic 1-byte `center8`, **−3.23% vs INT8**, **−47.67% vs BF16**). **R3 Complex `Sheet \| Flat` PE:** **`370.76 MHz`**, `0` muls, `0` DRC, `1.487×` smaller / `1.404×` lower energy vs 4-mul `INT8×2` | Post-route SPEF+VCD P&R · Analytic model |
| **167+** Lean 4 modules, **5,262+** declarations (`sorry = 0`, `0` axiom violations), including compiled `EML.Covering` (`668/675` = `98.96%` non-global laws probe-lifted offline) | `PROVED_LEAN4` |

**Never claimed:** returned fabricated silicon on a bench (IHP 27a is submitted, delivery pending), measured F2 board energy per token, commercial foundry SRAM compilation, AWQ/70B held-out eval, or revenue. Each is a funded gate below.

### Why Antler India is the catalytic fit

- **The cash is enough.** The [costed plan](VENDOR_QUOTES_AND_ASK_BUDGET.md#section-2--costed-antler-india-pre-seed-budget) is **$398,028 with 15% contingency** for 18 months. That covers two Tiny Tapeout designs, a ChipFoundry die ($14,950 published), an R2 MPW reserve ($75,000), a team of three in Bengaluru and legal/IP. It fits inside Antler's lower "~$425K" figure.
- **The perks carry the compute.** The base plan uses $23,562.02 of list-price cloud: 400 hours on `p5.48xlarge` at $55.04 for 7B/8B held-out eval and Log8 QAT, plus F2 time at $1.980/h and builder time at $1.0584/h. A 70B stretch adds $110,080. That is a small fraction of the AI perks pool, if F- and P-family instances are eligible (we will confirm this).
- **The timing matches.** A 3-week decision lands the money before the **TTSKY27a deadline (May 2027)** and the **ChipFoundry CI2709 tapeout (22 September 2027)**.
- **The hires are in Bengaluru.** An independent replication/RTL engineer and a physical-silicon engineer are the two hires the plan depends on.

### First two weeks in Bengaluru (or the first two weeks after a direct close)

- **Week 1.**
  - Send RFQ-0 to RFQ-2 (Tiny Tapeout, ChipFoundry) and RFQ-6/7 (perk eligibility, GPU quota).
  - Pre-register the held-out 7B/8B benchmark: corpus, models, the +0.02 nats/token budget at 95%, and a frozen script hash.
  - Publish Hire #1's job description and run the first interviews.
  - Decide between TTSKY27a and re-hardening for TTIHP27a.
- **Week 2.**
  - Run official Tiny Tapeout hardening and precheck on the Log8-only and paired packages.
  - Run the first BF16/INT8/Log8 baselines on a 7B model if quota lands.
  - Dry-run the Combo 1 runbook for Hire #1.
  - Send three Certify teardowns.

### 90-day milestones

- [x] Log8-only `50 MHz` chip (`tt_um_kartar_r1_log8`) passed official CI (`10/10` DRC) and submitted to Tiny Tapeout IHP 27a; SKY130 package passed official CI (`19/19` precheck).
- [x] Held-out 7B/8B evaluation + SmoothQuant-INT8 / FP8-E4M3 + untouched fresh-48 + GSM8K completed (`Qwen2.5-7B` Gate T1-2 `PASS`; `Llama-3.1-8B` beats `FP8-E4M3` `2.84×` on fresh-48).
- [ ] Paired 1×2 Log8/INT8 die submitted + IHP 27a RP2040 bench bring-up upon shuttle return.
- [x] Physical F2 B=2 dual-context board run (`agfi-047528b7765ee181a`, 3/3 reloads PASS, `335.676 ms` for 4 decisions = `83.9 ms/dec`, `1.46×` speedup, `9 W` avg Vccint, `0` DSPs).
- [ ] Sustained multi-token F2 board energy measurement + `B=4` exploration.
- [ ] Hire #1 reproduces Combo 1 / B=2 independently (same tokens, same beats). Hire #2 signed.
- [ ] ChipFoundry CI2709 slot reserved with a written quote + commercial LP foundry SRAM PDK for R2 MPW.
- [ ] Certify target: 3 deposited scopes (USD 4,000 proposed each). This target is not relied on in the budget.

### Honest risks and kill gates

| Risk | Kill gate | What happens on fail |
|---|---|---|
| Log8 quality does not hold at 7B+ on held-out data | Month 6: no 95% upper bound under +0.02 | R2 MPW reserve ($75,000) frozen. Plan re-cut with Antler |
| Log8 saves no energy on real silicon (our 128-dot estimate is +2.18% vs INT8 at small scale) | Month 12: same-die pJ/dot, Log8 vs INT8 | No R2 tapeout as an energy test. Reserve returns to runway |
| Single human author | Month 6: Hire #1 reproduces Combo 1 from the runbooks | No new hardware claim until reproduced |
| Vendor prices move: no signed quote exists today | Each purchase re-quoted. 15% contingency | Cheapest node that measures the gate is chosen at month 9 |
| Certify does not convert | Day 21: fewer than 2 calls from 20 contacts | Change the ICP and the hook. The base plan does not depend on it |

**The decision we ask for:** INR 4 Cr for 11%, released by us tranche by tranche against these gates and reported to you in writing at months 6, 12 and 18.
