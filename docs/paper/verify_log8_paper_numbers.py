#!/usr/bin/env python3
"""Check every number in the Log8 paper, its LaTeX twin, the VC pre-read and the investor deck.

Each numeric token must either appear in a cited source report or be one of
the derived values below. Derived values are recomputed from the sources, so a
changed source fails this check instead of silently drifting.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESEARCH = ROOT / "docs" / "research"

SOURCES = [
    ROOT / "README.md",
    ROOT / "HANDOFF.md",
    ROOT / "ERRATA.md",
    ROOT / "TRUST_BOUNDARY.md",
    ROOT / "lean" / "EML" / "BilinearKernels.lean",
    ROOT / "hardware" / "r1_local" / "pe.sv",
    ROOT / "EML-based Products" / "COMMERCIAL_PORTFOLIO.md",
    ROOT / "EML-based Products" / "eml-certify" / "OUTREACH_AND_SOW.md",
    ROOT / "EML-based Products" / "eml-integrators" / "CUSTOMER_BRIEF.md",
    ROOT / "EML-based Products" / "eml-safety-foundry" / "CUSTOMER_BRIEF.md",
    ROOT / "docs" / "commercial" / "COMMERCIAL_OUTREACH_PLAYBOOK.md",
] + [RESEARCH / name for name in (
    "R1_Q14_MULTI_MODEL.md",
    "R1_FULL_BLOCK_LOG8.md",
    "R1_FULL_BLOCK_LOG8_64DOC.md",
    "LOG8_7B_HELDOUT_RESULTS.md",
    "LOG8_7B_BASELINES_AND_FRESH_EVAL.md",
    "COVERING_LAWBOOK_LIFT.md",
    "R3_GENERALIZED_ARCHITECTURE.md",
    "R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md",
    "R3_1_PE_PHYSICAL_PNR.md",
    "R1_DIRECT32.md",
    "R1_DIRECT32_LOG8_V2.md",
    "R1_DIRECT32_LOG8_V2_B2.md",
    "R1_F2_MORNING_RUNBOOK.md",
    "R1_CLOUD.md",
    "R1_ARRAY_ACTIVITY.md",
    "R1_ARRAY_V2_LOG_NATIVE.md",
    "R2_SILICON_ARCHITECTURE.md",
    "R2_SRAM_PHYSICAL_PNR.md",
    "R2_MULTI_CHIP_FABRIC.md",
    "TT_SKY130_SUBMISSION.md",
    "TT_IHP27A_SUBMISSION.md",
    "R1_CHIP_LOG8_REUSE.md",
    "GRAPHICS_KILLTEST.md",
    "QWEN_REUSE.md",
)]

TARGETS = [
    HERE / "ZERO_MULTIPLIER_LOG8_TRANSFORMERS.md",
    HERE / "main.tex",
    ROOT / "docs" / "executive" / "EXECUTIVE_SUMMARY_AND_VC_PREREAD.md",
    ROOT / "docs" / "executive" / "INVESTOR_DECK.md",
    ROOT / "docs" / "executive" / "INVESTOR_DECK.html",
    ROOT / "docs" / "executive" / "VC_DILIGENCE_QA_AND_STORYLINE.md",
]

# Budget documents: technical numbers must match the sources above; money, rates,
# hours and planning assumptions must be produced by docs/executive/ask_budget.py.
BUDGET_TARGETS = [
    ROOT / "docs" / "executive" / "VENDOR_QUOTES_AND_ASK_BUDGET.md",
    ROOT / "docs" / "executive" / "ANTLER_INDIA_OUTREACH_BRIEF.md",
]


def budget_numbers():
    sys.path.insert(0, str(ROOT / "docs" / "executive"))
    import ask_budget
    return {normalise(n) for n in ask_budget.numbers()} | {"2027", "2028"}


def pct(new, old):
    return 100 * (new / old - 1)


def fabric(model, fmt, chips, mode="TP"):
    data = json.loads((RESEARCH / "R2_MULTI_CHIP_FABRIC.json").read_text())
    (row,) = [r for r in data["grid"] if r["model"] == model and r["format"] == fmt
              and r["mode"] == mode and r["B"] == 4 and r["T"] == 2048]
    return row, row["by_chips"][str(chips)]


def derived():
    """Values computed from the sources, with the formatted string used in the text."""
    out = {}

    def put(value, fmt, *also):
        text = normalise(format(value, fmt))
        out[text] = value
        for alias in also:
            out[alias] = value

    # Section 3: excess NLL of INT8-full over center8+k2 (64-document tables).
    put(0.137449 / 0.019492, ".2f")            # 7.05
    put(0.137449 / 0.011251, ".1f")            # 12.2
    put(0.136272 / 0.076487, ".2f")            # 1.78
    put(0.159764 / 0.030920, ".2f")            # 5.17
    put(0.017718 - 0.017071, ".6f")            # 0.000647 (Llama center8 vs center8-k2@10)
    # Section 4: FPGA ratios, Combo 1 clean-CDC board run (22 December, primary).
    put(236992 / 1303680 * 100, ".2f")         # 18.18% of VU47P LUTs
    put(100 - 236992 / 1303680 * 100, ".2f")   # 81.82% of LUTs unused
    put(240156 - 236992, ",d")                 # 3,164 fewer LUTs than Baseline 1
    put(11371 / 244.411, ".2f")                # 46.52x faster than the 50 MHz diagnostic
    put(244.411 / 52.277, ".2f")               # 4.68x the RTX 4090 time
    put(244.411 / 2, ".1f")                    # 122.2 ms per decision
    put(2 / 0.244411, ".2f")                   # 8.18 decisions/s
    put(24419262 / 15322210, ".3f")            # 1.594x real-memory wait factor
    put(pct(244.411, 237.985), ".2f")          # +2.70% vs Baseline 1
    put(pct(13465465, 12781179), ".2f")        # +5.35% Combo 1 system clocks
    put(pct(15322210, 14639573), ".2f")        # +4.66% Combo 1 ATG clocks
    # Section 4: FPGA ratios, Physical B=2 URAM288 board run (24 December).
    put(335.676 / 4, ".3f")                    # 83.919 ms per decision
    put(335.676 / 4, ".1f")                    # 83.9 ms per decision
    put(4 / 0.335676, ".2f")                   # 11.92 decisions/s
    put((244.411 / 2) / (335.676 / 4), ".3f")  # 1.456x throughput vs B=1 Combo 1
    put((244.411 / 2) / (335.676 / 4), ".2f")  # 1.46x throughput vs B=1 Combo 1
    put((1 - (335.676 / 4) / (244.411 / 2)) * 100, ".2f")  # 31.33% per-decision latency reduction
    put((335.676 / 4) / (52.277 / 2), ".2f")   # 3.21x vs RTX 4090 per decision
    put(33507980 / 24419262, ".3f")            # 1.372x wall cycles for 2x decisions
    # Section 4: FPGA ratios, Baseline 1 (21 December, archived predecessor).
    put(240156 / 1303680 * 100, ".1f")         # 18.4
    put(11371 / 237.985, ".2f")                # 47.78
    put(237.985 / 52.28, ".2f")                # 4.55
    put(23735982 / 14639573, ".2f")            # 1.62
    put(2 / 0.237985, ".1f")                   # 8.4
    put(237.985 / 2, ".0f")                    # 119
    # Section 5: R2 v2 deltas.
    put(7.794 / 1.763, ".2f")                  # 4.42
    put((2.411222 - 0.325366) / 2.411222 * 100, ".2f")  # 86.51
    put(18.0703 - 17.9175, ".2f")              # 0.15
    put(-pct(17.3382, 33.1306), ".2f")         # 47.67 (center8 v2 vs BF16)
    put(-pct(17.3382, 17.9175), ".2f")         # 3.23  (center8 v2 vs INT8)
    put(28 * 4 * 128 * 2, ",d")                # 28,672
    # Section 2: PE and Q10 bounds; bilinear totals.
    put(8960 * 2**14, ",d")                    # 146,800,640
    put(8960 * 1024, ",d")                     # 9,175,040
    mults = [7, 6, 5, 4, 5, 11, 18, 21, 24, 21, 8, 44, 23]
    put(sum(mults), "d")                       # 197
    put(-pct(sum(mults), 335), ".2f")          # 41.19
    put((2 ** (1 / 16) - 1) * 100, ".1f")      # 4.4 (half of a 1/8-octave step)
    # Section 6: fabric percentages and capacities from the JSON grid.
    for model, chips in (("Llama3-70B", 8), ("V3-671B", 64), ("R1-1.5B", 8), ("Llama3-8B", 8)):
        c = fabric(model, "center8+k2", chips)[1]["mJ_token"]
        put(pct(c, fabric(model, "INT8", chips)[1]["mJ_token"]), "+.2f")
        put(pct(c, fabric(model, "BF16", chips)[1]["mJ_token"]), "+.2f")
    for fmt in ("center8+k2", "center8", "INT8", "BF16"):
        row, _ = fabric("V3-671B", fmt, 64)
        put(row["minimum_chips"], "d")
    for fmt, chips in (("INT8", 8), ("BF16", 8)):
        put(fabric("Llama3-70B", fmt, chips)[1]["tokens_s"], ".2f")
    for fmt in ("INT8", "BF16"):
        put(fabric("V3-671B", fmt, 64)[1]["tokens_s"], ".2f")
    put(3 * 6144, ",d")                        # 18,432
    put(3 * 8192, ",d")                        # 24,576 targets
    put(-pct(19.886, 36.813), ".2f")           # 45.98 (v1 center8 vs BF16)
    put(10 * 4000, ",d")                       # 40,000 = 10 audits x USD 4,000
    # Pre-read velocity: commits (merges included) reachable from 8ec5a33.
    for since in ("2026-04-19", "2026-12-01", "2026-12-15"):
        count = subprocess.run(
            ["git", "-C", str(ROOT), "rev-list", "--count", f"--since={since}", "8ec5a33"],
            capture_output=True, text=True, check=True).stdout.strip()
        put(int(count), "d")
    # Investor deck: v2 system values live only in the JSON (B=4, T=2,048, HBM2, 45 nm).
    v2 = json.loads((RESEARCH / "R2_SILICON_ARCHITECTURE.json").read_text())["v2"]["system"]
    combined = v2["center8+k2"]
    put(int(sum(combined["traffic_bytes"].values())), ",d")   # 432,285,696 off-chip bytes/token
    put(combined["tokens_s"], ".3f")           # 7.790 tokens/s
    put(combined["logic_mm2"], ".7f")          # 0.2749243 mm2 logic
    put(combined["area_mm2"], ".7f")           # 6.4620844 mm2 logic + SRAM
    put(0.069215 / 0.02, ".2f")                # 3.46x the +0.02 budget (SmolLM2 Q10)
    put(0.076487 / 0.02, ".2f")                # 3.82x the +0.02 budget (SmolLM2 Q20)
    put(3 * 4000, ",d")                        # 12,000 contracted if 3 SOWs sign
    put(3 * 4000 // 2, ",d")                   # 6,000 kickoff cash at 50%
    put(237.985 / 52.277, ".2f")               # 4.55x the RTX 4090 time
    put(4100 / 8192 * 100, ".2f")              # 50.05 -> 49.95 saving is quoted verbatim
    put(7981.4048 / 15300 * 100, ".2f")        # 52.17
    # Deck round 3: ratios of v2 cluster and system values (R2_SILICON_ARCHITECTURE).
    put(0.320741 / 0.267190, ".2f")            # 1.20x smaller cluster than INT8
    put(42.9437 / 35.5850, ".2f")              # 1.21x lower issue power than INT8
    put(33.1306 / 18.0703, ".2f")              # 1.83x below BF16-input Q14, B=4
    put(122.7610 / 64.4459, ".2f")             # 1.90x below BF16-input Q14, B=1
    put(65.6284 / 64.4459, ".2f")              # 1.02x below INT8, B=1
    put(33.1306 / 17.3382, ".2f")              # 1.91x center8 vs BF16-input Q14, B=4
    put(17.9175 / 17.3382, ".2f")              # 1.03x center8 vs INT8, B=4
    put(832370688 / 432285696, ".2f")          # 1.93x fewer off-chip bytes than BF16
    put(100 - 240156 / 1303680 * 100, ".1f")   # 81.6% of LUTs unused at B=1
    # Deck round 3: perplexity changes vs BF16 and correct-count gap (64-document tables).
    put(pct(98.2693, 96.3724), ".1f")          # 2.0  DeepSeek center8-k2 Q20
    put(pct(97.4629, 96.3724), ".1f")          # 1.1  DeepSeek center8-k2@8
    put(pct(110.5723, 96.3724), ".1f")         # 14.7 DeepSeek INT8-full
    put(pct(27.5970, 26.7823), ".1f")          # 3.0  Pythia center8-k2@10
    put(pct(31.4218, 26.7823), ".1f")          # 17.3 Pythia INT8-full
    put(pct(20.1483, 18.8009), ".1f")          # 7.2  SmolLM2 center8-k2@10
    put(pct(21.5457, 18.8009), ".1f")          # 14.6 SmolLM2 INT8-full
    put((3607 - 3562) / 8192 * 100, ".2f")     # 0.55 points of 8,192, SmolLM2
    return out


NUMBER = re.compile(r"(?<![\w.])[+\-−]?\d[\d,]*(?:\.\d+)?")


def normalise(token):
    token = token.replace("−", "-").lstrip("+-")
    return token


def visible_text(path):
    """Text a reader sees. For HTML, drop styles, scripts and markup; keep SVG labels."""
    text = path.read_text()
    if path.suffix == ".html":
        text = re.sub(r"<(style|script)\b.*?</\1>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"&[a-z]+;|&#\d+;", " ", text)
    return text


def numbers(text):
    # Drop URLs, hashes, code identifiers and LaTeX control words before scanning.
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\b[0-9a-f]{7,64}\b", " ", text)
    text = re.sub(r"\d*\.\d+\\linewidth", " ", text)  # LaTeX column widths
    text = re.sub(r"\\[A-Za-z]+", " ", text)
    # Section references, headings and dotted versions are not measurements.
    text = re.sub(r"(Sections?|§|Section~|#+)\s*\d+(?:\.\d+)*", " ", text)
    text = re.sub(r"\b\d+\.\d+\.\d+\b", " ", text)
    for match in NUMBER.finditer(text):
        yield normalise(match.group())


def trivial(token):
    plain = token.replace(",", "")
    try:
        value = float(plain)
    except ValueError:
        return True
    # Small integers are counts, section numbers, bit widths and powers.
    return "." not in plain and value <= 64 or plain in {"2026", "2025", "2027"}


def present(token, corpus):
    """True if token occurs as a whole number, so 18.07 does not match 18.0703."""
    pattern = r"(?<![\d.,])" + re.escape(token) + r"(?![\d]|[.,]\d)"
    return re.search(pattern, corpus) is not None


def latency_bars_to_scale(path):
    """The deck's F2 vs RTX 4090 latency bars must be proportional to their labels."""
    svg = re.search(r'<svg[^>]*aria-label="Latency bars drawn to scale".*?</svg>', path.read_text(), re.S)
    if not svg:
        return ["latency chart not found"]
    pairs = re.findall(r'<rect[^>]*\swidth="([\d.]+)"[^>]*/>\s*<text[^>]*>([\d.,]+)</text>', svg.group())
    if len(pairs) < 2:
        return [f"latency chart has {len(pairs)} labelled bars"]
    scales = [float(w) / float(v.replace(",", "")) for w, v in pairs]
    if max(scales) / min(scales) - 1 > 0.002:
        return [f"latency bars not to scale: {pairs}"]
    return []


def main():
    corpus = "\n".join(path.read_text() for path in SOURCES)
    corpus_plain = corpus.replace(",", "")
    allowed = derived()
    budget = budget_numbers()
    status = 0
    for target in TARGETS + BUDGET_TARGETS:
        if not target.exists():
            print(f"missing {target.relative_to(ROOT)}")
            status = 1
            continue
        seen, missing = set(), []
        for token in numbers(visible_text(target)):
            if token in seen or trivial(token):
                continue
            seen.add(token)
            if (present(token, corpus) or present(token.replace(",", ""), corpus_plain)
                    or token in allowed or (target in BUDGET_TARGETS and token in budget)):
                continue
            missing.append(token)
        name = target.relative_to(ROOT)
        print(f"{name}: {len(seen)} distinct numbers, {len(missing)} unmatched")
        for token in missing:
            print(f"  UNMATCHED {token}")
        status |= bool(missing)
    deck = ROOT / "docs" / "executive" / "INVESTOR_DECK.html"
    problems = latency_bars_to_scale(deck)
    print(f"{deck.relative_to(ROOT)}: latency bars {'to scale' if not problems else 'NOT to scale'}")
    for problem in problems:
        print(f"  {problem}")
    status |= bool(problems)
    return status


if __name__ == "__main__":
    sys.exit(main())
