#!/usr/bin/env python3
"""Single source for the vendor ledger and the costed Antler India pre-seed budget.

Every rate, quantity and planning assumption used in
VENDOR_QUOTES_AND_ASK_BUDGET.md and ANTLER_INDIA_OUTREACH_BRIEF.md lives here.
Run it to print the tables; docs/paper/verify_log8_paper_numbers.py imports
`numbers()` so that a budget figure typed into either document that this script
does not produce fails the check.

Tiers:
  PUBLISHED  a rate a vendor lists publicly, with the page and the date it was read
  BROKER     a published MPW broker list price; a formal quote is still required
  PLANNING   our own assumption (salaries, contingency, FX, hours, duty)
No signed vendor quote exists for any line.
"""

CHECKED = "22 December 2026"
EUR_USD = 1.10        # PLANNING: EUR to USD
INR_USD = 88.0        # PLANNING: INR per USD (Antler quotes INR 4 Cr as ~$470K and ~$425K)
LAKH_USD = 1e5 / INR_USD
CONTINGENCY = 0.15
DUTY = 0.20           # PLANNING: freight, customs and IGST on imported silicon and boards
ANTLER_LOW, ANTLER_HIGH = 425_000, 470_000

# Published and broker rates ------------------------------------------------
TT_TILE_EUR, TT_DEVKIT_EUR, TT_SHIP_EUR = 80, 300, 15   # user-supplied; calculator unreadable
CF_TAPEOUT_USD = 14_950                                  # chipfoundry.io, chipIgnite
F2_HR, R7I_HR = 1.980, 1.0584                            # On-Demand, us-east-1
P5_HR, P4D_HR = 55.04, 21.957642                         # 8x H100, 8x A100, On-Demand, us-east-1
# Europractice 2026 schedules-and-prices page, standard (non-academic) EUR prices.
EP_TSMC65_MIN_EUR, EP_TSMC65_EXTRA_EUR = 4_491, 419      # 1 mm2 minimum, per extra 0.1 mm2
EP_TSMC40_MIN_EUR, EP_TSMC40_EXTRA_EUR = 21_386, 664     # 3 mm2 minimum
EP_TSMC28_MIN_EUR, EP_TSMC28_EXTRA_EUR = 10_609, 919.19  # 1 mm2 minimum
EP_GF28_MM2_EUR, EP_GF28_MIN_MM2 = 12_430, 4
EP_IHP130_MM2_EUR, EP_IHP130_MIN_MM2 = 4_500, 0.8
EP_GF130_MM2_EUR, EP_GF130_MIN_MM2 = 1_760, 12
R2_TEST_DIE_MM2 = 3   # PLANNING: R2 64x4 tile + reduced SRAM + pads, designed area


def mini_sic(min_eur, extra_eur, min_mm2, area_mm2):
    return min_eur + max(0, round((area_mm2 - min_mm2) * 10)) * extra_eur


TT_1X1_EUR = TT_TILE_EUR + TT_DEVKIT_EUR + TT_SHIP_EUR          # 395
TT_1X2_EUR = 2 * TT_TILE_EUR + TT_DEVKIT_EUR + TT_SHIP_EUR      # 475
TT_TOTAL_EUR = TT_1X1_EUR + TT_1X2_EUR + TT_DEVKIT_EUR + TT_1X2_EUR

MPW_OPTIONS = {
    "TSMC 65 LP mini@sic": mini_sic(EP_TSMC65_MIN_EUR, EP_TSMC65_EXTRA_EUR, 1, R2_TEST_DIE_MM2),
    "TSMC 40 LP mini@sic": mini_sic(EP_TSMC40_MIN_EUR, EP_TSMC40_EXTRA_EUR, 3, R2_TEST_DIE_MM2),
    "TSMC 28 HPC+ mini@sic": mini_sic(EP_TSMC28_MIN_EUR, EP_TSMC28_EXTRA_EUR, 1, R2_TEST_DIE_MM2),
    "GF 28 SLPe": EP_GF28_MM2_EUR * max(EP_GF28_MIN_MM2, R2_TEST_DIE_MM2),
}

# Cloud hours, PLANNING, funded first from Antler perks ---------------------
P5_HOURS = 400          # 7B/8B held-out eval + Log8 QAT ablations
P5_STRETCH_HOURS = 2_000  # 70B held-out eval + QAT, only if perks cover it
R7I_HOURS = 240         # 60 builds at the 240-minute builder timer
F2_HOURS = 400          # B=2, B=4 board runs and sustained-decode campaigns
AWS_STORAGE_USD = 500

PERKS = {
    "p5.48xlarge (8x H100), 7B/8B eval + QAT": P5_HOURS * P5_HR,
    "r7i.4xlarge builder": R7I_HOURS * R7I_HR,
    "f2.6xlarge board": F2_HOURS * F2_HR,
    "S3, EBS, transfer": AWS_STORAGE_USD,
}

# People, PLANNING (INR lakh per month, Bengaluru) ---------------------------
FOUNDER_L, HIRE1_L, HIRE2_L = 1.5, 2.5, 3.0
BENEFITS = 0.08
OPS_LAKH_MONTH = 0.36 + 0.25        # coworking 3 seats x INR 12,000 + CA/compliance INR 25,000
OPS_USD_18M = {"SaaS and tools": 2_500, "Insurance": 2_000, "Travel": 10_000}
CONTRACTOR_USD, CONTRACTOR_MONTHS = 18_000, 7   # fractional ASIC PD/signoff, months 9-15


def team(founder_m, hire1_m, hire2_m):
    salary = (FOUNDER_L * founder_m + HIRE1_L * hire1_m + HIRE2_L * hire2_m) * LAKH_USD
    return salary, BENEFITS * salary


def ops(months):
    return months * (OPS_LAKH_MONTH * LAKH_USD + sum(OPS_USD_18M.values()) / 18)


# Cash lines: (track, tranche, label, USD, tier) -----------------------------
def lines():
    tt = TT_TOTAL_EUR * EUR_USD
    out = [
        (1, 1, f"Tiny Tapeout: Log8-only 1x1 (EUR {TT_1X1_EUR}), paired 1x2 (EUR {TT_1X2_EUR}), spare devkit (EUR {TT_DEVKIT_EUR}), 1x2 re-spin (EUR {TT_1X2_EUR})", tt, "PUBLISHED (reconfirm)"),
        (1, 1, "Freight, customs and IGST on Tiny Tapeout parts", DUTY * tt, "PLANNING"),
        (1, 1, "Bench rig A: source-measure unit, host FPGA/MCU boards", 7_000, "PLANNING"),
        (1, 2, "ChipFoundry chipIgnite paired Log8/INT8 die (100 QFN parts or bare die, up to 15 mm2)", CF_TAPEOUT_USD, "PUBLISHED"),
        (1, 2, "Freight, customs and IGST on ChipFoundry parts", DUTY * CF_TAPEOUT_USD, "PLANNING"),
        (1, 2, "Bench rig B: scope/logic analyser, two bring-up PCB spins, probes", 7_000, "PLANNING"),
        (2, 1, "GPU cash fallback if perks exclude a needed instance, plus eval storage", 7_000, "PLANNING"),
        (3, 1, "F2 cash buffer if perks exclude F-family instances", 1_500, "PLANNING"),
        (3, 2, "Owned HBM FPGA card for wall-plug J/token (optional, decided at month 6)", 8_000, "PLANNING"),
        (4, 2, "PDK, EDA and IP access for a TSMC node, part A (zero on an open PDK)", 15_000, "PLANNING"),
        (4, 3, "PDK, EDA and IP access, part B", 20_000, "PLANNING"),
        (4, 3, "MPW shuttle fee reserve", 25_000, "BROKER"),
        (4, 3, "Packaging and dicing", 6_000, "PLANNING"),
        (4, 3, "Bring-up PCB and test socket", 5_000, "PLANNING"),
        (4, 3, "MPW freight and duty", 4_000, "PLANNING"),
        (5, 1, "Legal: Antler round documents and ESOP pool", 6_000, "PLANNING"),
        (5, 1, "IP: provisional filings after the literature check", 8_000, "PLANNING"),
        (5, 2, "IP: PCT / national phase", 12_000, "PLANNING"),
        (5, 1, "Workstations", 6_000, "PLANNING"),
        (5, 1, "Recruiting", 2_000, "PLANNING"),
        (5, 2, "Recruiting", 1_000, "PLANNING"),
        (5, 2, "Fractional ASIC PD/signoff contractor, months 9-12", CONTRACTOR_USD * 4 / CONTRACTOR_MONTHS, "PLANNING"),
        (5, 3, "Fractional ASIC PD/signoff contractor, months 13-15", CONTRACTOR_USD * 3 / CONTRACTOR_MONTHS, "PLANNING"),
    ]
    for tranche, months in ((1, (6, 5, 3)), (2, (6, 6, 6)), (3, (6, 6, 6))):
        salary, benefits = team(*months)
        out += [
            (5, tranche, "Salaries: Sachmeet Singh Bhatia, Hire #1, Hire #2", salary, "PLANNING"),
            (5, tranche, "Benefits and statutory costs (8%)", benefits, "PLANNING"),
            (5, tranche, "Ops: coworking, CA/compliance, SaaS, insurance, travel", ops(6), "PLANNING"),
        ]
    return out


def totals():
    rows = lines()
    track = {t: sum(r[3] for r in rows if r[0] == t) for t in range(1, 6)}
    tranche = {t: sum(r[3] for r in rows if r[1] == t) for t in range(1, 4)}
    base = sum(track.values())
    total = base * (1 + CONTINGENCY)
    burn = (FOUNDER_L + HIRE1_L + HIRE2_L) * LAKH_USD * (1 + BENEFITS) + ops(1)
    return {
        "track": track, "tranche": tranche, "base": base,
        "contingency": base * CONTINGENCY, "total": total,
        "total_inr_cr": total * INR_USD / 1e7,
        "perks": sum(PERKS.values()), "perks_stretch": P5_STRETCH_HOURS * P5_HR,
        "burn": burn,
        "headroom_low": ANTLER_LOW - total, "headroom_high": ANTLER_HIGH - total,
        "bridge_low": (ANTLER_LOW - total) / burn, "bridge_high": (ANTLER_HIGH - total) / burn,
    }


def numbers():
    """Every formatted figure this script can produce, for the paper-number verifier."""
    vals = [TT_TILE_EUR, TT_DEVKIT_EUR, TT_SHIP_EUR, TT_1X1_EUR, TT_1X2_EUR, TT_TOTAL_EUR,
            CF_TAPEOUT_USD, F2_HR, R7I_HR, P5_HR, P4D_HR, EUR_USD, INR_USD,
            EP_TSMC65_MIN_EUR, EP_TSMC65_EXTRA_EUR, EP_TSMC40_MIN_EUR, EP_TSMC40_EXTRA_EUR,
            EP_TSMC28_MIN_EUR, EP_TSMC28_EXTRA_EUR, EP_GF28_MM2_EUR, EP_IHP130_MM2_EUR,
            EP_GF130_MM2_EUR, EP_IHP130_MIN_MM2, P5_HOURS, P5_STRETCH_HOURS, R7I_HOURS,
            F2_HOURS, AWS_STORAGE_USD, CONTRACTOR_USD, ANTLER_LOW, ANTLER_HIGH,
            TT_1X1_EUR * EUR_USD, TT_1X2_EUR * EUR_USD, TT_DEVKIT_EUR * EUR_USD,
            1_000_000, 4_000_000, 4 * 10_000, 4_000, 10, 200_000, 12_000, 25_000,
            F2_HR + R7I_HR, 5.38, 4.3589, 1.0197]
    # Ranges supplied with the brief and corrected in Section 1.2, AWS vCPU spec, PPTX layout.
    vals += [1_400, 1_500, 3_800, 4_700, 5_000, 7_250, 10_000, 14_000, 0.81, 0.1, 192,
             8.2, 1.88, 4.39, 2.86, 11_000, 180, 15_000 + 20_000]
    vals += [FOUNDER_L, HIRE1_L, HIRE2_L, 0.12 * 1e5, 0.25 * 1e5, ANTLER_LOW / 1e3, ANTLER_HIGH / 1e3]
    vals += [10 * EP_TSMC65_EXTRA_EUR, 10 * EP_TSMC40_EXTRA_EUR, 10 * EP_TSMC28_EXTRA_EUR,
             4e7 / INR_USD, ops(18), R7I_HOURS * R7I_HR + F2_HOURS * F2_HR + AWS_STORAGE_USD]
    vals += [FOUNDER_L * 18 * LAKH_USD, HIRE1_L * 17 * LAKH_USD, HIRE2_L * 15 * LAKH_USD,
             BENEFITS * (FOUNDER_L * 18 + HIRE1_L * 17 + HIRE2_L * 15) * LAKH_USD]
    vals += list(MPW_OPTIONS.values()) + [v * EUR_USD for v in MPW_OPTIONS.values()]
    vals += [r[3] for r in lines()] + list(PERKS.values())
    t = totals()
    vals += list(t["track"].values()) + list(t["tranche"].values())
    vals += [t[k] for k in ("base", "contingency", "total", "perks", "perks_stretch", "burn",
                            "headroom_low", "headroom_high")]
    vals += [sum(t["track"][k] for k in (1, 2, 3, 4)), t["contingency"] - t["perks"],
             4 * 10_000 / t["burn"]]
    vals += [v * INR_USD / 1e5 for v in list(t["tranche"].values()) + [t["total"], t["base"]]]
    out = set()
    for v in vals:
        for fmt in (",.0f", ",.2f", ".0f", ".2f", ".1f", ".3f", ".4f", ",d" if float(v).is_integer() else ",.0f"):
            out.add(format(int(v) if fmt == ",d" else v, fmt))
    out.add(format(P4D_HR, ".6f"))
    out.update({format(t["bridge_low"], ".1f"), format(t["bridge_high"], ".1f"),
                format(t["total_inr_cr"], ".2f"), format(t["total_inr_cr"], ".1f")})
    return out


def usd(x):
    return f"${x:,.0f}"


def main():
    print(f"Checked {CHECKED}. EUR 1 = ${EUR_USD}, $1 = INR {INR_USD:.0f}, contingency {CONTINGENCY:.0%}.\n")
    names = {1: "First fabricated CMOS", 2: "Retire equal-quality risk", 3: "F2 board J/token and batching",
             4: "R2 64x4 MPW reserve", 5: "Team, legal/IP and ops"}
    t = totals()
    print("| Track | Cash |\n|---|---:|")
    for k, v in t["track"].items():
        print(f"| {k} · {names[k]} | {usd(v)} |")
    print(f"| Base | {usd(t['base'])} |\n| Contingency | {usd(t['contingency'])} |\n| Total | {usd(t['total'])} (INR {t['total_inr_cr']:.2f} Cr) |\n")
    print("| Tranche | Cash before contingency | INR lakh |\n|---|---:|---:|")
    for k, v in t["tranche"].items():
        print(f"| {k} | {usd(v)} | {v * INR_USD / 1e5:.1f} |")
    print("\n| Track | Tranche | Line | USD | Tier |\n|---|---|---|---:|---|")
    for r in lines():
        print(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]:,.2f} | {r[4]} |")
    print("\nPerk-funded list-price equivalents:")
    for k, v in PERKS.items():
        print(f"  {k}: {v:,.2f}")
    print(f"  total {t['perks']:,.2f}; 70B stretch {t['perks_stretch']:,.2f}")
    print("\nMPW options at", R2_TEST_DIE_MM2, "mm2:")
    for k, v in MPW_OPTIONS.items():
        print(f"  {k}: EUR {v:,.2f} = {usd(v * EUR_USD)}")
    print(f"\nSteady burn {usd(t['burn'])}/month. Headroom {usd(t['headroom_low'])} at $425K "
          f"({t['bridge_low']:.1f} months), {usd(t['headroom_high'])} at $470K ({t['bridge_high']:.1f} months).")


if __name__ == "__main__":
    main()
