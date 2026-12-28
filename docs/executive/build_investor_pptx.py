#!/usr/bin/env python3
"""Generate the native 16:9 PowerPoint investor deck (docs/executive/INVESTOR_DECK.pptx).

Every number is drawn from verified repository reports (checked by
docs/paper/verify_log8_paper_numbers.py). Charts are rendered at 300 DPI with
exact proportional scales; all tables, cards, flow diagrams and speaker notes
are native editable PowerPoint objects.
"""

from __future__ import annotations

import io
import math
import sys
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    matplotlib = None
    plt = None
    np = None

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.oxml.xmlchemy import OxmlElement
    from pptx.util import Inches, Pt
except ImportError:
    Presentation = None
    RGBColor = lambda r, g, b: (r, g, b)
    MSO_CONNECTOR = MSO_SHAPE = MSO_ANCHOR = PP_ALIGN = qn = OxmlElement = Inches = Pt = None

HERE = Path(__file__).resolve().parent
OUT_PPTX = HERE / "INVESTOR_DECK.pptx"
CHARTS_DIR: Path | None = None

# ---------------------------------------------------------------------------
# Visual Design System (Dark Obsidian Silicon Palette)
# ---------------------------------------------------------------------------
W_IN = 13.333
H_IN = 7.5

C_BG       = RGBColor(0x0B, 0x0F, 0x17)
C_PANEL    = RGBColor(0x12, 0x19, 0x28)
C_PANEL2   = RGBColor(0x18, 0x22, 0x36)
C_HEADER   = RGBColor(0x1B, 0x26, 0x3B)
C_LINE     = RGBColor(0x28, 0x36, 0x52)
C_INK      = RGBColor(0xEE, 0xF3, 0xFA)
C_MUTED    = RGBColor(0x9A, 0xA8, 0xC0)
C_DIM      = RGBColor(0x64, 0x74, 0x8B)
C_ACCENT   = RGBColor(0x7D, 0xD3, 0xFC)
C_CYAN     = RGBColor(0x38, 0xBD, 0xF8)
C_GOOD     = RGBColor(0x3D, 0xDC, 0x97)
C_WARN     = RGBColor(0xFB, 0xBF, 0x24)
C_BAD      = RGBColor(0xF8, 0x71, 0x71)
C_VIOLET   = RGBColor(0xA7, 0x8B, 0xFA)
C_ORANGE   = RGBColor(0xFB, 0x92, 0x3C)
C_TEAL     = RGBColor(0x2D, 0xD4, 0xBF)
C_LIME     = RGBColor(0xA3, 0xE6, 0x35)
C_PINK     = RGBColor(0xF4, 0x72, 0xB6)
C_BLUE     = RGBColor(0x60, 0xA5, 0xFA)

FONT_SANS = "Liberation Sans"
FONT_MONO = "Liberation Mono"

GRADE_COLORS = {
    "PHYS":     C_GOOD,
    "ROUTED":   C_LIME,
    "LEAN":     C_VIOLET,
    "CPU":      C_BLUE,
    "RTL":      C_CYAN,
    "VCD":      C_WARN,
    "MODEL":    C_ORANGE,
    "BITEXACT": C_PINK,
    "PNR":      C_TEAL,
    "PLAN":     C_MUTED,
    "PROPOSED": C_MUTED,
    "ARB":      RGBColor(0xE8, 0x79, 0xF9),
}


def hex_rgb(c: RGBColor) -> str:
    return f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}"


# ---------------------------------------------------------------------------
# Low-level XML & Shape Helpers
# ---------------------------------------------------------------------------
def set_slide_bg(slide, color: RGBColor = C_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def set_cell_border(cell, color_hex: str = "283652", width_emu: int = 6350, sides=("bottom",)):
    tcPr = cell._tc.get_or_add_tcPr()
    for side in ("left", "right", "top", "bottom"):
        tag = f"a:ln{side[0].upper()}"
        existing = tcPr.find(qn(tag))
        if existing is not None:
            tcPr.remove(existing)
        ln = OxmlElement(tag)
        if side in sides:
            ln.set("w", str(width_emu))
            ln.set("cap", "flat")
            ln.set("cmpd", "sng")
            ln.set("algn", "ctr")
            sf = OxmlElement("a:solidFill")
            clr = OxmlElement("a:srgbClr")
            clr.set("val", color_hex)
            sf.append(clr)
            ln.append(sf)
        else:
            ln.append(OxmlElement("a:noFill"))
        tcPr.append(ln)


def set_cell_margins(cell, l=0.07, r=0.07, t=0.04, b=0.04):
    cell.margin_left = Inches(l)
    cell.margin_right = Inches(r)
    cell.margin_top = Inches(t)
    cell.margin_bottom = Inches(b)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE


def add_rect(slide, x, y, w, h, fill=C_PANEL, line=C_LINE, line_pt=0.75, rounded=True, dash=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            sh.adjustments[0] = 0.05
        except Exception:
            pass
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_pt)
        if dash:
            ln = sh._element.spPr.find(qn("a:ln"))
            if ln is not None:
                pd = OxmlElement("a:prstDash")
                pd.set("val", "dash")
                ln.append(pd)
    sh.shadow.inherit = False
    return sh


def add_textbox(slide, x, y, w, h, text="", size=11, color=C_INK, bold=False,
                italic=False, font=FONT_SANS, align=None,
                valign=None, line_spacing=1.18):
    if align is None:
        align = PP_ALIGN.LEFT
    if valign is None:
        valign = MSO_ANCHOR.TOP
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = valign
    if text:
        for idx, line in enumerate(text.split("\n")):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = line_spacing
            r = p.add_run()
            r.text = line
            r.font.name = font
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.italic = italic
            r.font.color.rgb = color
    return tb


def add_rich_paragraphs(slide, x, y, w, h, paragraphs, default_size=10.5,
                        line_spacing=1.18, space_after=4, valign=None):
    """Add paragraphs where each item is a list of (text, color, bold, italic, mono) tuples."""
    if valign is None:
        valign = MSO_ANCHOR.TOP
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = valign
    for idx, runs in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        for spec in runs:
            txt = spec[0]
            clr = spec[1] if len(spec) > 1 and spec[1] is not None else C_INK
            bld = spec[2] if len(spec) > 2 else False
            itl = spec[3] if len(spec) > 3 else False
            mono = spec[4] if len(spec) > 4 else False
            sz = spec[5] if len(spec) > 5 else default_size
            r = p.add_run()
            r.text = txt
            r.font.name = FONT_MONO if mono else FONT_SANS
            r.font.size = Pt(sz)
            r.font.bold = bld
            r.font.italic = itl
            r.font.color.rgb = clr
    return tb


def add_chip(slide, x, y, label, color=None, h=0.22, size=8.0):
    clr = color or GRADE_COLORS.get(label.upper(), C_ACCENT)
    w = max(0.48, len(label) * 0.068 + 0.16)
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        sh.adjustments[0] = 0.5
    except Exception:
        pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = C_PANEL2
    sh.line.color.rgb = clr
    sh.line.width = Pt(1.0)
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = False
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.0)
    tf.margin_bottom = Inches(0.0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT_MONO
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = clr
    return x + w + 0.07


def add_callout(slide, x, y, w, h, border_color, title, body_runs, title_size=10.5, body_size=9.5):
    add_rect(slide, x, y, w, h, fill=C_PANEL, line=C_LINE, line_pt=0.6, rounded=True)
    # Left accent stripe
    bar = add_rect(slide, x, y + 0.03, 0.06, h - 0.06, fill=border_color, line=None, rounded=False)
    _ = bar
    if title:
        add_textbox(slide, x + 0.14, y + 0.07, w - 0.22, 0.24, title,
                    size=title_size, color=border_color, bold=True)
        add_rich_paragraphs(slide, x + 0.14, y + 0.30, w - 0.22, h - 0.35,
                            body_runs, default_size=body_size, line_spacing=1.15, space_after=2)
    else:
        add_rich_paragraphs(slide, x + 0.14, y + 0.08, w - 0.22, h - 0.14,
                            body_runs, default_size=body_size, line_spacing=1.16, space_after=2)


def add_table(slide, x, y, w, h, headers, rows, col_widths=None, alignments=None,
              font_size=9.5, header_size=8.5, mono_cols=(), bold_cells=(), highlight_rows=()):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)
    # Header row
    for j, htxt in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_HEADER
        set_cell_margins(cell, 0.06, 0.06, 0.04, 0.04)
        set_cell_border(cell, "3B4C70", 12700, ("bottom",))
        p = cell.text_frame.paragraphs[0]
        p.alignment = alignments[j] if alignments else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_SANS
        r.font.size = Pt(header_size)
        r.font.bold = True
        r.font.color.rgb = C_ACCENT
    # Body rows
    for i, row in enumerate(rows):
        row_bg = C_PANEL2 if (i in highlight_rows) else (C_PANEL if i % 2 == 0 else RGBColor(0x0F, 0x15, 0x22))
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = row_bg
            set_cell_margins(cell, 0.06, 0.06, 0.035, 0.035)
            set_cell_border(cell, "24304A", 6350, ("bottom",))
            p = cell.text_frame.paragraphs[0]
            p.alignment = alignments[j] if alignments else PP_ALIGN.LEFT
            p.line_spacing = 1.1
            if isinstance(val, tuple):
                txt, clr, bld = val
            else:
                txt = str(val)
                clr = C_INK
                bld = (i, j) in bold_cells
            r = p.add_run()
            r.text = txt
            r.font.name = FONT_MONO if j in mono_cols else FONT_SANS
            r.font.size = Pt(font_size)
            r.font.bold = bld
            r.font.color.rgb = clr
    return shape


def add_arrow(slide, x1, y1, x2, y2, color=C_ACCENT, width_pt=1.5, dash=False):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width_pt)
    ln = conn._element.spPr.find(qn("a:ln"))
    if ln is not None:
        if dash:
            pd = OxmlElement("a:prstDash")
            pd.set("val", "dash")
            ln.append(pd)
        tail = OxmlElement("a:tailEnd")
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
        ln.append(tail)
    return conn


def add_line(slide, x1, y1, x2, y2, color=C_LINE, width_pt=0.75, dash=False):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width_pt)
    if dash:
        ln = conn._element.spPr.find(qn("a:ln"))
        if ln is not None:
            pd = OxmlElement("a:prstDash")
            pd.set("val", "dash")
            ln.append(pd)
    return conn


def set_notes(slide, text: str):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def chrome(slide, num: int, total: int, kicker: str, grades: list[str],
           title: str, headline: str, footer_right: str):
    set_slide_bg(slide, C_BG)
    # Subtle top accent bar
    add_rect(slide, 0, 0, W_IN, 0.05, fill=C_CYAN, line=None, rounded=False)
    # Header row
    add_textbox(slide, 0.50, 0.16, 4.2, 0.26, kicker.upper(),
                size=9.5, color=C_MUTED, bold=True)
    cx = 0.50 + len(kicker) * 0.082 + 0.25
    for g in grades:
        cx = add_chip(slide, cx, 0.16, g, h=0.22, size=7.8)
    add_textbox(slide, W_IN - 1.50, 0.16, 1.00, 0.26, f"{num:02d} / {total:02d}",
                size=10, color=C_MUTED, font=FONT_MONO, align=PP_ALIGN.RIGHT)
    add_line(slide, 0.50, 0.46, W_IN - 0.50, 0.46, color=C_LINE, width_pt=0.75)
    # Title & takeaway
    add_textbox(slide, 0.50, 0.52, W_IN - 1.00, 0.42, title,
                size=22, color=C_INK, bold=True)
    add_textbox(slide, 0.50, 0.96, W_IN - 1.00, 0.48, headline,
                size=11.5, color=C_ACCENT, bold=True, line_spacing=1.18)
    # Footer
    add_line(slide, 0.50, 7.12, W_IN - 0.50, 7.12, color=C_LINE, width_pt=0.5)
    add_textbox(slide, 0.50, 7.16, 5.5, 0.24, "Kartar AI Labs · ExperimentEML · 22 December 2026",
                size=8.2, color=C_DIM)
    add_textbox(slide, 5.8, 7.16, W_IN - 6.30, 0.24, footer_right,
                size=8.2, color=C_DIM, align=PP_ALIGN.RIGHT)


# ---------------------------------------------------------------------------
# High-DPI Matplotlib Chart Generators
# ---------------------------------------------------------------------------
def get_chart(name: str, generator):
    if CHARTS_DIR is not None:
        p = CHARTS_DIR / f"{name}.png"
        if p.exists():
            return str(p)
    return generator()


def fig_to_stream(fig) -> io.BytesIO:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    buf.seek(0)
    return buf


def chart_slide2_bytes() -> io.BytesIO:
    fig, ax = plt.subplots(figsize=(6.0, 2.05))
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")
    labels = ["Log8 center8+k2", "INT8", "BF16-input Q14"]
    vals = [432_285_696, 417_118_208, 832_370_688]
    colors = ["#3ddc97", "#60a5fa", "#f87171"]
    y = np.arange(len(labels))
    bars = ax.barh(y, [v / 1e6 for v in vals], height=0.55, color=colors, edgecolor="none", alpha=0.92)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, color="#eef3fa", fontsize=10, fontweight="bold", fontfamily="DejaVu Sans")
    ax.set_xlim(0, 990)
    ax.set_xlabel("Off-chip MB / token (B=4, T=2,048, HBM2)", color="#9aa8c0", fontsize=8.5)
    ax.tick_params(axis="x", colors="#9aa8c0", labelsize=8.5)
    ax.tick_params(axis="y", length=0)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("bottom", "left"):
        ax.spines[spine].set_color("#283652")
    ax.grid(axis="x", color="#283652", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_width() + 14, bar.get_y() + bar.get_height() / 2,
                f"{v:,}", va="center", ha="left", color="#eef3fa",
                fontsize=9, fontweight="bold", fontfamily="DejaVu Sans Mono")
    plt.tight_layout()
    return fig_to_stream(fig)


def chart_slide4_ci() -> io.BytesIO:
    fig, ax = plt.subplots(figsize=(6.55, 2.55))
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")
    models = ["Pythia-410M\n(GPT-NeoX)", "SmolLM2-360M\n(Llama)", "DeepSeek-1.5B\n(Qwen2)"]
    c8_mean = [0.030920, 0.076487, 0.019492]
    c8_lo   = [0.022467, 0.067482, 0.009066]
    c8_hi   = [0.039305, 0.085581, 0.029474]
    int8    = [0.159764, 0.136272, 0.137449]
    ratios  = ["5.17× closer", "1.78× closer", "7.05× closer"]
    y = np.arange(len(models))

    # Budget vertical line
    ax.axvline(0.02, color="#fbbf24", linestyle="--", linewidth=1.3, zorder=1)
    ax.text(0.0215, 2.48, "+0.02 budget", color="#fbbf24", fontsize=8.5, fontweight="bold", va="top")

    # Whiskers and dots for center8+k2
    xerr_lo = [m - l for m, l in zip(c8_mean, c8_lo)]
    xerr_hi = [h - m for m, h in zip(c8_mean, c8_hi)]
    ax.errorbar(c8_mean, y, xerr=[xerr_lo, xerr_hi], fmt="o", color="#3ddc97",
                ecolor="#3ddc97", elinewidth=2.2, capsize=4.5, markersize=8.5, zorder=4,
                label="Log8 center8+k2 Q20 [95% CI]")
    ax.scatter(int8, y, color="#f87171", s=68, marker="D", zorder=4, label="Full INT8 Q20")

    # DeepSeek Q8 bonus marker
    ax.errorbar([0.011251], [2.26], xerr=[[0.011251 - 0.001069], [0.021009 - 0.011251]],
                fmt="s", color="#7dd3fc", ecolor="#7dd3fc", elinewidth=1.6, capsize=3,
                markersize=6.5, zorder=4, label="DeepSeek Q8 (12.2× closer)")

    for i in range(len(models)):
        ax.text(c8_hi[i] + 0.004, y[i] - 0.14,
                f"+{c8_mean[i]:.4f} ({ratios[i]})",
                color="#3ddc97", fontsize=8.2, fontweight="bold", va="top")
        ax.text(int8[i] + 0.004, y[i], f"+{int8[i]:.4f}",
                color="#f87171", fontsize=8.2, va="center", fontfamily="DejaVu Sans Mono")

    ax.set_yticks(y)
    ax.set_yticklabels(models, color="#eef3fa", fontsize=9.2, fontweight="bold")
    ax.set_xlim(0.0, 0.205)
    ax.set_ylim(-0.55, 2.70)
    ax.set_xlabel("Δ NLL vs BF16 (nats/token, lower is better · 8,192 targets/model)", color="#9aa8c0", fontsize=8.5)
    ax.tick_params(axis="x", colors="#9aa8c0", labelsize=8.5)
    ax.tick_params(axis="y", length=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("bottom", "left"):
        ax.spines[sp].set_color("#283652")
    ax.grid(axis="x", color="#283652", linestyle=":", alpha=0.5)
    leg = ax.legend(loc="upper center", bbox_to_anchor=(0.48, 1.22), ncol=3,
                    frameon=True, facecolor="#121928", edgecolor="#283652",
                    fontsize=7.3, labelcolor="#eef3fa", columnspacing=0.9, handletextpad=0.4)
    _ = leg
    plt.tight_layout()
    return fig_to_stream(fig)


def chart_slide5_latency() -> io.BytesIO:
    fig, ax = plt.subplots(figsize=(6.0, 1.55))
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")
    labels = ["RTX 4090 BF16 (B=1)", "AWS F2 Log8 v2 (B=1)"]
    vals = [52.277, 244.411]
    colors = ["#94a3b8", "#38bdf8"]
    y = np.arange(len(labels))
    bars = ax.barh(y, vals, height=0.52, color=colors, alpha=0.92)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, color="#eef3fa", fontsize=9.5, fontweight="bold")
    ax.set_xlim(0, 310)
    ax.set_xlabel("Launch-to-done ms (2-decision DeepSeek fixture, excluding staging)", color="#9aa8c0", fontsize=8.2)
    ax.tick_params(axis="x", colors="#9aa8c0", labelsize=8)
    ax.tick_params(axis="y", length=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("bottom", "left"):
        ax.spines[sp].set_color("#283652")
    ax.grid(axis="x", color="#283652", linestyle="--", alpha=0.45)
    ax.set_axisbelow(True)
    ax.text(52.277 + 6, 0, "52.277 ms", va="center", color="#eef3fa", fontsize=9, fontweight="bold", fontfamily="DejaVu Sans Mono")
    ax.text(244.411 + 6, 1, "244.411 ms (4.68×)", va="center", color="#7dd3fc", fontsize=9, fontweight="bold", fontfamily="DejaVu Sans Mono")
    plt.tight_layout()
    return fig_to_stream(fig)


def chart_slide6_drain() -> io.BytesIO:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 1.75))
    fig.patch.set_alpha(0.0)
    for ax in (ax1, ax2):
        ax.set_facecolor("none")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("bottom", "left"):
            ax.spines[sp].set_color("#283652")
        ax.tick_params(colors="#9aa8c0", labelsize=8)

    # Idle leakage
    ax1.barh([0, 1], [0.325366, 2.411222], height=0.5, color=["#3ddc97", "#f87171"], alpha=0.9)
    ax1.set_yticks([0, 1])
    ax1.set_yticklabels(["v2 piped", "v1 serial"], color="#eef3fa", fontsize=8.8, fontweight="bold")
    ax1.set_xlim(0, 3.25)
    ax1.set_title("k2 Idle Leakage (mJ/tok) · −86.51%", color="#7dd3fc", fontsize=8.8, fontweight="bold", pad=6)
    ax1.text(0.325366 + 0.08, 0, "0.3254", va="center", color="#3ddc97", fontsize=8.5, fontweight="bold", fontfamily="DejaVu Sans Mono")
    ax1.text(2.411222 + 0.08, 1, "2.4112", va="center", color="#f87171", fontsize=8.5, fontweight="bold", fontfamily="DejaVu Sans Mono")

    # Throughput
    ax2.barh([0, 1], [7.794, 1.763], height=0.5, color=["#38bdf8", "#64748b"], alpha=0.92)
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["v2 piped", "v1 serial"], color="#eef3fa", fontsize=8.8, fontweight="bold")
    ax2.set_xlim(0, 10.6)
    ax2.set_title("k2 Tile Throughput (tok/s) · 4.42×", color="#7dd3fc", fontsize=8.8, fontweight="bold", pad=6)
    ax2.text(7.794 + 0.2, 0, "7.794", va="center", color="#7dd3fc", fontsize=8.5, fontweight="bold", fontfamily="DejaVu Sans Mono")
    ax2.text(1.763 + 0.2, 1, "1.763", va="center", color="#9aa8c0", fontsize=8.5, fontweight="bold", fontfamily="DejaVu Sans Mono")

    plt.tight_layout(w_pad=2.0)
    return fig_to_stream(fig)


def chart_slide7_fabric() -> io.BytesIO:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 2.35))
    fig.patch.set_alpha(0.0)
    for ax in (ax1, ax2):
        ax.set_facecolor("none")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("bottom", "left"):
            ax.spines[sp].set_color("#283652")
        ax.tick_params(colors="#9aa8c0", labelsize=8)
        ax.grid(axis="x", color="#283652", linestyle="--", alpha=0.45)
        ax.set_axisbelow(True)

    # Panel 1: Llama 3 70B @ 8 chips
    l1 = ["center8+k2", "INT8/FP8*", "BF16"]
    v1 = [844.50, 858.24, 1543.58]
    t1 = ["27.45 tok/s", "30.70 tok/s", "29.20 tok/s"]
    c1 = ["#3ddc97", "#60a5fa", "#f87171"]
    ax1.barh([0, 1, 2], v1, height=0.52, color=c1, alpha=0.92)
    ax1.set_yticks([0, 1, 2])
    ax1.set_yticklabels(l1, color="#eef3fa", fontsize=8.8, fontweight="bold")
    ax1.set_xlim(0, 2250)
    ax1.set_title("Llama 3 70B · 8 chips (mJ/tok)", color="#7dd3fc", fontsize=9.2, fontweight="bold", pad=6)
    for idx, (val, tk) in enumerate(zip(v1, t1)):
        ax1.text(val + 35, idx, f"{val:.1f} ({tk})", va="center", color="#eef3fa", fontsize=7.6, fontfamily="DejaVu Sans Mono")

    # Panel 2: DeepSeek-V3 671B @ 64 chips
    l2 = ["center8+k2", "INT8/FP8*", "BF16"]
    v2 = [6720.43, 7586.0, 9566.0]  # compute exact from -11.41% and -29.75%
    # Exact check: 6720.43 / (1 - 0.1141) = 7585.99, 6720.43 / (1 - 0.2975) = 9566.45
    t2 = ["5.07 tok/s", "5.10 tok/s", "5.93 tok/s"]
    ax2.barh([0, 1, 2], v2, height=0.52, color=c1, alpha=0.92)
    ax2.set_yticks([0, 1, 2])
    ax2.set_yticklabels(l2, color="#eef3fa", fontsize=8.8, fontweight="bold")
    ax2.set_xlim(0, 14200)
    ax2.set_xticks([0, 4000, 8000, 12000])
    ax2.set_xticklabels(["0", "4k", "8k", "12k"])
    ax2.set_title("DeepSeek-V3 671B · 64 chips (mJ/tok)", color="#7dd3fc", fontsize=9.2, fontweight="bold", pad=6)
    labels2 = ["6,720.43 (−29.75%)", "−11.41% vs c8+k2", "BF16 baseline"]
    for idx, (val, lbl, tk) in enumerate(zip(v2, labels2, t2)):
        ax2.text(val + 200, idx, f"{tk}", va="center", color="#eef3fa", fontsize=7.8, fontfamily="DejaVu Sans Mono")
    ax2.text(6720.43 - 250, 0, "6,720.43", va="center", ha="right", color="#0b0f17", fontsize=7.8, fontweight="bold", fontfamily="DejaVu Sans Mono")

    plt.tight_layout(w_pad=1.8)
    return fig_to_stream(fig)


def chart_slide11_structure() -> io.BytesIO:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(4.1, 4.3))
    fig.patch.set_alpha(0.0)
    for ax in (ax1, ax2):
        ax.set_facecolor("none")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("bottom", "left"):
            ax.spines[sp].set_color("#283652")
        ax.tick_params(colors="#9aa8c0", labelsize=8)
        ax.grid(axis="x", color="#283652", linestyle="--", alpha=0.45)
        ax.set_axisbelow(True)

    # Bytes
    ax1.barh([0, 1], [432.29, 832.37], height=0.48, color=["#3ddc97", "#f87171"], alpha=0.92)
    ax1.set_yticks([0, 1])
    ax1.set_yticklabels(["center8+k2", "BF16-in"], color="#eef3fa", fontsize=8.8, fontweight="bold")
    ax1.set_xlim(0, 1120)
    ax1.set_title("Off-chip MB / token · 1.93× fewer", color="#7dd3fc", fontsize=9.2, fontweight="bold", pad=5)
    ax1.text(432.29 + 18, 0, "432.3 MB", va="center", color="#3ddc97", fontsize=8.4, fontweight="bold", fontfamily="DejaVu Sans Mono")
    ax1.text(832.37 + 18, 1, "832.4 MB", va="center", color="#f87171", fontsize=8.4, fontweight="bold", fontfamily="DejaVu Sans Mono")

    # Energy
    ax2.barh([0, 1, 2], [18.0703, 17.9175, 33.1306], height=0.52, color=["#3ddc97", "#60a5fa", "#f87171"], alpha=0.92)
    ax2.set_yticks([0, 1, 2])
    ax2.set_yticklabels(["center8+k2", "INT8", "BF16-in"], color="#eef3fa", fontsize=8.8, fontweight="bold")
    ax2.set_xlim(0, 44)
    ax2.set_title("System Energy (mJ/tok, B=4) · −45.46% vs BF16", color="#7dd3fc", fontsize=9.2, fontweight="bold", pad=5)
    ax2.text(18.0703 + 0.8, 0, "18.07", va="center", color="#3ddc97", fontsize=8.4, fontweight="bold", fontfamily="DejaVu Sans Mono")
    ax2.text(17.9175 + 0.8, 1, "17.92", va="center", color="#60a5fa", fontsize=8.4, fontweight="bold", fontfamily="DejaVu Sans Mono")
    ax2.text(33.1306 + 0.8, 2, "33.13", va="center", color="#f87171", fontsize=8.4, fontweight="bold", fontfamily="DejaVu Sans Mono")

    plt.tight_layout(h_pad=1.6)
    return fig_to_stream(fig)


# ---------------------------------------------------------------------------
# Slide Builders (1 through 13)
# ---------------------------------------------------------------------------
def build_slide_0_title(prs: Presentation):
    """Slide 1 / 15: Clean, minimalist boardroom title slide."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s, C_BG)
    add_rect(s, 0, 0, W_IN, 0.08, fill=C_CYAN, line=None, rounded=False)

    # Subtle architectural silicon accent frame on right
    add_rect(s, 8.95, 0.72, 3.85, 5.72, fill=C_PANEL, line=C_LINE, line_pt=0.9)
    add_rect(s, 8.95, 0.72, 3.85, 0.05, fill=C_GOOD, line=None, rounded=False)
    add_textbox(s, 9.20, 0.96, 3.35, 0.24, "PROOF SNAPSHOT · 22 DEC 2026",
                size=9.2, color=C_MUTED, bold=True, font=FONT_MONO)

    stats = [
        ("0 DSPs", C_GOOD, "AWS F2 VU47P · 3/3 physical runs\n244.411 ms · 10 W avg Vccint · 0 R1 CDCs"),
        ("7.05×–12.2×", C_ACCENT, "Closer to BF16 than full INT8\non DeepSeek-1.5B (8,192 targets)"),
        ("−45.46%", C_WARN, "Modeled energy vs BF16 at B=4\nR2 64×4 ASIC tile (18.0703 mJ/tok)"),
        ("5,262", C_VIOLET, "Lean 4 declarations · sorry = 0\n13/13 bilinear kernels verified"),
    ]
    for idx, (val, clr, desc) in enumerate(stats):
        sy = 1.38 + idx * 1.22
        add_rect(s, 9.18, sy, 3.38, 1.06, fill=C_PANEL2, line=C_LINE, line_pt=0.6)
        add_rect(s, 9.18, sy + 0.04, 0.05, 0.98, fill=clr, line=None, rounded=False)
        add_textbox(s, 9.34, sy + 0.08, 3.12, 0.34, val, size=16, color=clr, bold=True, font=FONT_MONO)
        add_textbox(s, 9.34, sy + 0.44, 3.12, 0.56, desc, size=8.4, color=C_MUTED, line_spacing=1.18)

    # Left: Pure hero typography
    add_textbox(s, 0.72, 1.15, 7.8, 0.30, "KARTAR AI LABS  ·  EXPERIMENTEML",
                size=12, color=C_CYAN, bold=True, font=FONT_MONO)
    add_textbox(s, 0.72, 1.62, 7.8, 1.85,
                "Zero-Multiplier\nLogarithmic AI Silicon",
                size=42, color=C_INK, bold=True, line_spacing=1.06)
    add_textbox(s, 0.72, 3.65, 7.6, 1.05,
                "One-byte, multiplier-free Transformer inference — from Lean 4 algebra to a physical AWS F2 FPGA, Tiny Tapeout SKY130 CMOS, and custom R2 silicon.",
                size=15.5, color=C_ACCENT, bold=False, line_spacing=1.32)

    # Subtle accent bar + equation
    add_rect(s, 0.72, 4.98, 6.45, 0.56, fill=C_PANEL, line=C_CYAN, line_pt=0.9)
    add_textbox(s, 0.90, 5.11, 6.15, 0.32,
                "log₂|w · x| = log₂|w| + log₂|x|  ·  0 hardware multipliers",
                size=11.0, color=C_INK, bold=True, font=FONT_MONO)

    # Bottom founder / meeting strip
    add_line(s, 0.72, 6.26, 8.45, 6.26, color=C_LINE, width_pt=0.75)
    add_textbox(s, 0.72, 6.40, 4.8, 0.30, "Sachmeet Singh Bhatia",
                size=13.5, color=C_INK, bold=True)
    add_textbox(s, 0.72, 6.72, 7.85, 0.28,
                "Founder, Kartar AI Labs  ·  IIT Roorkee  ·  sachmeet@kartar.ai  ·  22 December 2026",
                size=9.8, color=C_MUTED)
    add_textbox(s, W_IN - 1.55, 6.72, 1.0, 0.26, "01 / 15",
                size=10, color=C_MUTED, font=FONT_MONO, align=PP_ALIGN.RIGHT)

    set_notes(s, (
        "Thank you for taking the time. I'm Sachmeet Singh Bhatia, founder of Kartar AI Labs. "
        "We are building zero-multiplier logarithmic AI silicon — replacing matrix multiplications in LLM inference "
        "with one-byte log additions — already running end-to-end on a physical AWS F2 FPGA with zero DSP blocks."
    ))


def build_slide_1(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s, C_BG)
    add_rect(s, 0, 0, W_IN, 0.06, fill=C_CYAN, line=None, rounded=False)

    # Top bar
    add_textbox(s, 0.55, 0.22, 6.0, 0.26, "EXECUTIVE OVERVIEW · KARTAR AI LABS",
                size=10, color=C_MUTED, bold=True)
    add_textbox(s, W_IN - 1.55, 0.22, 1.0, 0.26, "02 / 15",
                size=10, color=C_MUTED, font=FONT_MONO, align=PP_ALIGN.RIGHT)
    add_line(s, 0.55, 0.52, W_IN - 0.55, 0.52, color=C_LINE, width_pt=0.75)

    # Left hero
    add_textbox(s, 0.55, 0.82, 6.9, 0.30, "EXPERIMENTEML  /  KARTAR AI LABS",
                size=11.5, color=C_CYAN, bold=True)
    add_textbox(s, 0.55, 1.12, 6.85, 1.38,
                "Zero-Multiplier Logarithmic AI Silicon & Formal Kernel Verification",
                size=26.5, color=C_INK, bold=True, line_spacing=1.10)
    add_textbox(s, 0.55, 2.66, 6.80, 0.96,
                "We are building a one-byte, multiplier-free arithmetic for LLM inference, and we fund the road to it by certifying that inference teams can cut precision without breaking release targets.",
                size=13.5, color=C_ACCENT, bold=True, line_spacing=1.26)

    # 3 KPI cards
    cards = [
        ("3/3", C_GOOD, "PHYS · ROUTED",
         "Reloads of a 2-decision DeepSeek fixture on a physical AWS F2 FPGA, routed with 0 DSPs and 0 R1 CDCs."),
        ("Launching", C_CYAN, "PROPOSED",
         "EML Certify: 5-business-day audit of one kernel change at USD 4,000 proposed. Pre-revenue; first audits now."),
        ("The Raise", C_WARN, "PLAN",
         "Funds the path to real silicon: first SKY130 CMOS, held-out 7B+ eval, board J/token, then R2 MPW."),
    ]
    for idx, (big, clr, tag, desc) in enumerate(cards):
        cx = 0.55 + idx * 2.30
        add_rect(s, cx, 3.82, 2.18, 2.35, fill=C_PANEL, line=C_LINE, line_pt=0.8)
        add_rect(s, cx, 3.82, 2.18, 0.05, fill=clr, line=None, rounded=False)
        add_textbox(s, cx + 0.14, 3.98, 1.90, 0.42, big, size=20, color=clr, bold=True, font=FONT_MONO)
        add_textbox(s, cx + 0.14, 4.42, 1.90, 0.22, tag, size=8.0, color=clr, bold=True, font=FONT_MONO)
        add_textbox(s, cx + 0.14, 4.68, 1.90, 1.38, desc, size=9.4, color=C_MUTED, line_spacing=1.2)

    # Right card: Native Log8 Q14 PE block diagram
    rx, ry, rw, rh = 7.62, 0.82, 5.16, 5.35
    add_rect(s, rx, ry, rw, rh, fill=C_PANEL, line=C_LINE, line_pt=0.9)
    add_textbox(s, rx + 0.20, ry + 0.14, rw - 0.40, 0.28,
                "THE LOG8 Q14 PROCESSING ELEMENT · NO MULTIPLIER",
                size=9.5, color=C_MUTED, bold=True)

    def pe_box(bx, by, bw, bh, title, sub="", stroke=C_LINE, fill=C_PANEL2, title_c=C_INK, dash=False):
        add_rect(s, bx, by, bw, bh, fill=fill, line=stroke, line_pt=1.3 if stroke != C_LINE else 0.8, dash=dash)
        if sub:
            add_textbox(s, bx + 0.05, by + 0.06, bw - 0.10, 0.24, title, size=9.5, color=title_c, bold=True, align=PP_ALIGN.CENTER)
            add_textbox(s, bx + 0.05, by + 0.28, bw - 0.10, 0.22, sub, size=8.2, color=C_MUTED, font=FONT_MONO, align=PP_ALIGN.CENTER)
        else:
            add_textbox(s, bx + 0.05, by + 0.04, bw - 0.10, bh - 0.08, title, size=9.8, color=title_c, bold=True,
                        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Inputs
    pe_box(rx + 0.18, ry + 0.62, 1.38, 0.48, "activation code")
    pe_box(rx + 0.18, ry + 1.38, 1.38, 0.48, "weight code")
    # 8-bit adder
    pe_box(rx + 1.92, ry + 0.94, 1.38, 0.60, "8-bit adder", "k = mx + mw − 2", stroke=C_CYAN, fill=C_BG, title_c=C_ACCENT)
    add_arrow(s, rx + 1.56, ry + 0.86, rx + 1.92, ry + 1.14, color=C_CYAN)
    add_arrow(s, rx + 1.56, ry + 1.62, rx + 1.92, ry + 1.34, color=C_CYAN)
    # 8-entry table + barrel shifter
    pe_box(rx + 3.60, ry + 0.56, 1.38, 0.54, "8-entry table", "C[k mod 8]")
    pe_box(rx + 3.60, ry + 1.44, 1.38, 0.54, "barrel shifter", ">> floor(k/8)")
    add_arrow(s, rx + 3.30, ry + 1.14, rx + 3.60, ry + 0.84, color=C_CYAN)
    add_arrow(s, rx + 4.29, ry + 1.10, rx + 4.29, ry + 1.44, color=C_CYAN)
    # Sign XOR + Accumulator
    pe_box(rx + 2.86, ry + 2.38, 2.12, 0.56, "sign XOR + negate", "term ≤ 16,384")
    add_arrow(s, rx + 4.29, ry + 1.98, rx + 4.05, ry + 2.38, color=C_CYAN)
    pe_box(rx + 2.86, ry + 3.28, 2.12, 0.56, "signed 32-bit accumulator", "", stroke=C_GOOD, fill=C_BG, title_c=C_GOOD)
    add_arrow(s, rx + 3.92, ry + 2.94, rx + 3.92, ry + 3.28, color=C_CYAN)
    # Zero bypass
    pe_box(rx + 0.18, ry + 2.38, 2.02, 0.56, "zero code on either input?", "bypass → contributes 0",
           stroke=C_WARN, fill=C_BG, title_c=C_WARN, dash=True)
    add_arrow(s, rx + 0.87, ry + 1.86, rx + 0.87, ry + 2.38, color=C_WARN, dash=True)
    add_line(s, rx + 1.18, ry + 2.94, rx + 1.18, ry + 3.56, color=C_WARN, width_pt=1.4, dash=True)
    add_arrow(s, rx + 1.18, ry + 3.56, rx + 2.86, ry + 3.56, color=C_WARN, dash=True)

    # Formula bar inside PE card
    add_rect(s, rx + 0.18, ry + 4.14, rw - 0.36, 1.00, fill=C_BG, line=C_LINE, line_pt=0.7)
    add_rich_paragraphs(s, rx + 0.30, ry + 4.24, rw - 0.60, 0.82, [
        [("For nonzero magnitudes, log₂ of a product equals the sum of the logs:", C_MUTED, False, False, False, 9.5)],
        [("log₂|w · x| = log₂|w| + log₂|x|", C_ACCENT, True, False, True, 13.0)],
    ], space_after=4)

    # Evidence legend strip along bottom
    add_line(s, 0.55, 6.42, W_IN - 0.55, 6.42, color=C_LINE, width_pt=0.5)
    legend = [
        ("PHYS", "Physical F2"), ("ROUTED", "Vivado Route"), ("LEAN", "Lean 4 Proof"),
        ("CPU", "24,576-Tok Eval"), ("RTL", "RTL Sim"), ("VCD", "Gate VCD"),
        ("MODEL", "Analytic Model"), ("BITEXACT", "SW Sharding"), ("PNR", "Local SKY130"), ("PLAN", "Proposed/Plan")
    ]
    lx = 0.55
    for idx, (tag, lbl) in enumerate(legend):
        if idx == 5:
            lx = 0.55
        ly = 6.54 if idx < 5 else 6.86
        nx = add_chip(s, lx, ly, tag, h=0.22, size=7.2)
        add_textbox(s, nx - 0.02, ly + 0.02, 1.55, 0.22, lbl, size=8.2, color=C_MUTED)
        lx += 2.45

    set_notes(s, (
        "We're building a one-byte log format where multiplying an activation and a weight becomes adding two small codes. "
        "It has already run a real DeepSeek fixture on a physical FPGA with zero DSP blocks. Our first product, launching now, "
        "is a fixed-scope precision audit at a proposed USD 4,000, and it puts us in the room with the kernel teams who make "
        "these decisions. This round funds the path to real silicon, and I'll show you exactly where each piece stands."
    ))


def build_slide_2(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 3, 15, "The Wall", ["MODEL", "VCD", "CPU"],
        "AI Inference Is Memory-Bandwidth & Energy Bound",
        "At B=1, dense decode streams every active weight once per token, and batching amortizes those reads. Bytes and multipliers set the bill, and full INT8 costs quality. Log8 attacks all three.",
        "Sources: R2_SILICON_ARCHITECTURE.md · R1_FULL_BLOCK_LOG8_64DOC.md"
    )
    # Left top: chart card
    add_rect(s, 0.50, 1.58, 6.25, 2.75, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.66, 1.66, 5.9, 0.24, "OFF-CHIP BYTES PER TOKEN · R2 v2 MODEL (B=4, T=2,048, HBM2)",
                size=9.2, color=C_MUTED, bold=True)
    s.shapes.add_picture(get_chart("slide2_bytes", chart_slide2_bytes), Inches(0.60), Inches(1.94), width=Inches(6.00))

    # Left bottom: cluster table card
    add_rect(s, 0.50, 4.48, 6.25, 2.46, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.66, 4.56, 5.9, 0.24, "INTEGRATED CLUSTER SYNTHESIS (45 nm PRE-LAYOUT, VCD)",
                size=9.2, color=C_MUTED, bold=True)
    add_table(
        s, 0.64, 4.88, 5.97, 1.88,
        ["Metric (R2 v2, 45 nm)", "BF16-in Q14", "INT8", "Log8 c8+k2"],
        [
            ["Off-chip bytes/tok (MODEL)", "832,370,688", "417,118,208", ("432,285,696", C_GOOD, True)],
            ["Cluster area, mm² (VCD)", "0.369537", "0.320741", ("0.267190", C_GOOD, True)],
            ["Issue power, mW (VCD)", "54.8783", "42.9437", ("35.5850", C_GOOD, True)],
        ],
        col_widths=[2.37, 1.20, 1.20, 1.20],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        font_size=9.5, mono_cols=(1, 2, 3), highlight_rows=(1, 2)
    )

    # Right column: 3 crisp cards + amber interpretation box
    add_callout(s, 6.98, 1.58, 5.85, 1.25, C_CYAN, "1 · Bytes (1.93× less off-chip traffic vs BF16)", [[
        ("One-byte weights halve weight bytes vs BF16. Including KV, scales and metadata, ", C_INK),
        ("center8+k2 moves 432,285,696 bytes/token", C_ACCENT, True),
        (" vs 832,370,688 for BF16 (", C_INK),
        ("1.93× fewer", C_GOOD, True),
        ("), slightly above INT8 due to its second key byte.", C_INK),
    ]], body_size=9.8)

    add_callout(s, 6.98, 2.98, 5.85, 1.38, C_GOOD, "2 · Multipliers (1.20× smaller · 1.21× lower issue power vs INT8)", [[
        ("The Log8 PE uses one 8-bit adder, an 8-entry table, a barrel shifter, sign XOR and a 32-bit accumulator — ", C_INK),
        ("no multiplier", C_GOOD, True),
        (". Yosys rejected inferred multiplier/MACC cells, yielding a ", C_INK),
        ("1.20× smaller", C_ACCENT, True),
        (" cluster drawing ", C_INK),
        ("1.21× less issue power", C_ACCENT, True),
        (" than INT8 in pre-layout synthesis.", C_INK),
    ]], body_size=9.8)

    add_callout(s, 6.98, 4.50, 5.85, 1.15, C_BAD, "3 · Full INT8 Quality Loss (CPU 24,576-target eval)", [[
        ("Full INT8 Q20 blocks added ", C_INK),
        ("+0.137449", C_BAD, True, False, True), (" (DeepSeek), ", C_INK),
        ("+0.136272", C_BAD, True, False, True), (" (SmolLM2) and ", C_INK),
        ("+0.159764", C_BAD, True, False, True), (" nats/token (Pythia) over BF16.", C_INK),
    ]], body_size=9.8)

    add_callout(s, 6.98, 5.79, 5.85, 1.15, C_WARN, "Why a Log Grid Helps (interpretation, not separately measured)", [[
        ("Inside representable range, per-component rounding error is bounded ", C_INK),
        ("relative to magnitude (~±4.4%", C_WARN, True),
        (" at half an 1/8-octave step), whereas uniform INT8 spends fixed absolute steps across the entire peak range.", C_INK),
    ]], body_size=9.4)

    set_notes(s, (
        "At batch one, dense decode streams every active weight once per token. Batching spreads those reads, "
        "but the bill is still bytes and joules. BF16 moves almost twice the bytes of our combined mode. "
        "Multipliers cost area and power, and with none, our cluster comes out 1.20 times smaller than INT8's "
        "in pre-layout synthesis. INT8 fixes bytes, but full INT8 blocks lose more than a tenth of a nat per token on all three models."
    ))


def build_slide_3(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 4, 15, "The Story Arc", ["LEAN", "RTL", "CPU", "PHYS", "ROUTED", "VCD", "MODEL", "PNR"],
        "From eml(a,b) = exp(a) − Log(b) to the R2 Chip We Are Pursuing",
        "One operator gave us multiplier-free arithmetic. Lean proves selected identities, RTL checks fixed-point hardware, board counters check one fixture, and R2 & the fabric are what we now want to build.",
        "Sources: ZERO_MULTIPLIER_LOG8_TRANSFORMERS.md · R1_DIRECT32_LOG8_V2.md · R2_SILICON_ARCHITECTURE.md"
    )

    nodes = [
        ("1", "EML Operator", "Math", C_ACCENT,
         "eml(a,b) = exp(a) − Log(b) with const 1 generates elementary functions [Odrzywołek 2026]. In log space products become sums."),
        ("2", "Lean 4 Library", "LEAN", C_VIOLET,
         "167 modules · 5,262 decls · 0 axiom violations · sorry = 0. 13/13 bilinear kernels (335 → 197 products). ~72% machine-generated."),
        ("3", "Log8 Q14 PE", "RTL", C_CYAN,
         "Sign + 7-bit code. Term = C[k mod 8] >> floor(k/8), each ≤ 16,384. Zero multipliers."),
        ("4", "3-Family Eval", "CPU", C_BLUE,
         "24,576 targets across DeepSeek-R1 / Qwen2, SmolLM2 / Llama and Pythia / GPT-NeoX."),
        ("5", "AWS F2 FPGA", "PHYS", C_GOOD,
         "3/3 reloads matched 2 decisions · 244.411 ms median · 0 DSPs · 0 R1 CDCs routed."),
        ("6", "R2 64×4 ASIC", "VCD", C_WARN,
         "Pipelined drain. 18.0703 mJ/tok at B=4: −45.46% vs BF16, +0.85% vs INT8."),
        ("7", "Multi-Chip Fabric", "MODEL", C_ORANGE,
         "Llama 3 70B on 8 chips at 844.50 mJ/tok. DeepSeek-V3 671B in ≥ 10 chips."),
    ]

    nx0 = 0.50
    nw = 1.62
    gap = 0.165
    ny = 1.78
    nh = 2.65
    for idx, (num, title, grade, clr, desc) in enumerate(nodes):
        x = nx0 + idx * (nw + gap)
        if idx >= 2:
            x += 0.16  # room for formal boundary dashed line
        add_rect(s, x, ny, nw, nh, fill=C_PANEL, line=clr, line_pt=1.1)
        add_rect(s, x, ny, nw, 0.34, fill=C_PANEL2, line=None, rounded=False)
        add_textbox(s, x + 0.08, ny + 0.04, 0.30, 0.26, num, size=11, color=clr, bold=True, font=FONT_MONO)
        add_chip(s, x + nw - 0.72, ny + 0.06, grade, color=clr, h=0.21, size=7.2)
        add_textbox(s, x + 0.08, ny + 0.42, nw - 0.16, 0.34, title, size=10.5, color=C_INK, bold=True)
        add_textbox(s, x + 0.08, ny + 0.78, nw - 0.16, nh - 0.86, desc, size=8.6, color=C_MUTED, line_spacing=1.18)
        if idx < len(nodes) - 1:
            next_x = nx0 + (idx + 1) * (nw + gap) + (0.16 if idx + 1 >= 2 else 0)
            add_arrow(s, x + nw, ny + 1.25, next_x, ny + 1.25, color=C_LINE if idx == 1 else C_ACCENT, width_pt=1.3, dash=(idx == 1))

    # Vertical dashed Formal Boundary between node 2 and node 3
    bx = nx0 + 2 * (nw + gap) - 0.01
    add_line(s, bx, 1.56, bx, 4.92, color=C_VIOLET, width_pt=1.6, dash=True)
    add_textbox(s, 0.50, 4.98, 3.45, 0.52,
                "FORMAL BOUNDARY (STAGES 1–2)\nLean proves selected identities;\nhardware (stages 3–7) is tested, not proved.",
                size=8.1, color=C_VIOLET, bold=True, align=PP_ALIGN.LEFT, line_spacing=1.16)

    # Branch down from Node 3 to SKY130 Shuttle Package
    n3x = nx0 + 2 * (nw + gap) + 0.16
    add_line(s, n3x + nw / 2, ny + nh, n3x + nw / 2, 5.42, color=C_TEAL, width_pt=1.5, dash=True)
    add_arrow(s, n3x + nw / 2, 5.42, n3x + nw / 2 + 0.30, 5.42, color=C_TEAL, width_pt=1.5, dash=True)

    add_rect(s, n3x + nw / 2 + 0.32, 4.92, 7.35, 1.05, fill=C_PANEL, line=C_TEAL, line_pt=1.2)
    add_textbox(s, n3x + nw / 2 + 0.48, 5.01, 5.25, 0.24,
                "SIDE BRANCH · SKY130 SHUTTLE PACKAGE (TINY TAPEOUT)",
                size=9.2, color=C_TEAL, bold=True)
    add_chip(s, n3x + nw / 2 + 5.95, 5.00, "PNR", color=C_TEAL, h=0.22, size=7.5)
    add_chip(s, n3x + nw / 2 + 6.60, 5.00, "RTL", color=C_CYAN, h=0.22, size=7.5)
    add_textbox(s, n3x + nw / 2 + 0.48, 5.32, 7.05, 0.56,
                "2 lanes × 4 resident Log8 weights in a 161 × 111.52 µm 1×1 tile (exact pe.sv). Local LVS & DRC clean (0 violations), +12.532 ns slow-corner slack at 25 MHz (40 ns). Official CI hardening & submission pending.",
                size=9.1, color=C_INK, line_spacing=1.2)

    # Bottom epistemic discipline bar
    add_callout(s, 0.50, 6.18, 12.33, 0.78, C_VIOLET, "", [[
        ("Scope boundary: ", C_VIOLET, True),
        ("Lean covers the EML library and selected identities — it does ", C_INK),
        ("not", C_INK, True),
        (" prove the Log8 PE, the AWS F2 bitstream or the R2 ASIC tile. A formal Lean model of the PE is open work.", C_INK),
    ]], body_size=9.6)

    set_notes(s, (
        "We started with mathematics: one operator, exp minus log, that builds the elementary functions. "
        "Lean proves selected identities in that library. The hardware consequence is simple and powerful: "
        "in log space, products become sums. That gave us a PE with no multiplier. RTL simulation checks the "
        "fixed-point hardware, board counters check one real fixture, and R2 and the fabric are what we want "
        "to build next. The shuttle package is our first step onto real CMOS."
    ))


def build_slide_4(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 5, 15, "Why Log8 Works", ["CPU", "VCD"],
        "Near-BF16 Next-Token Accuracy Where Full INT8 Breaks",
        "On DeepSeek, Log8 attention predicts as many correct next tokens as BF16 while full INT8 loses over a hundred. We found and fixed a one-byte attention cliff; the next gate is a 95% bound under +0.02 on held-out data.",
        "Sources: R1_FULL_BLOCK_LOG8_64DOC.md · R1_FULL_BLOCK_LOG8.md · R1_Q14_MULTI_MODEL.md"
    )

    # Top-left: plain-English accuracy table
    add_rect(s, 0.50, 1.54, 6.80, 2.02, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.64, 1.60, 6.5, 0.24,
                "CORRECT NEXT TOKENS OUT OF 8,192 PER MODEL (CPU · NOT A 45% ACCURACY LOSS)",
                size=8.8, color=C_MUTED, bold=True)
    add_table(
        s, 0.62, 1.88, 6.56, 1.56,
        ["Model (Family)", "BF16", "Log8 c8+k2", "Full INT8", "PPL Δ: Log8 / INT8"],
        [
            ["DeepSeek-1.5B (Qwen2)", "2,556", ("2,556–2,561", C_GOOD, True), "2,443", ("+2.0% / +1.1% vs +14.7%", C_GOOD, True)],
            ["Pythia-410M (GPT-NeoX)", "3,216", ("3,227 (Q10)", C_GOOD, True), "3,068", ("+3.0% vs +17.3%", C_GOOD, True)],
            ["SmolLM2-360M (Llama)", "3,607", ("3,562 (Q10)", C_ACCENT, True), "3,486", ("+7.2% vs +14.6%", C_ACCENT, True)],
        ],
        col_widths=[1.92, 0.68, 1.24, 0.80, 1.92],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        font_size=8.6, header_size=8.0, mono_cols=(1, 2, 3, 4)
    )

    # Bottom-left: CI dot-and-whisker chart
    add_rect(s, 0.50, 3.68, 6.80, 3.28, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.64, 3.74, 6.5, 0.24,
                "Q20 FULL BLOCKS: NO 95% UPPER ENDPOINT IS UNDER +0.02 YET (PAIRED BOOTSTRAP)",
                size=8.8, color=C_WARN, bold=True)
    s.shapes.add_picture(get_chart("slide4_ci", chart_slide4_ci), Inches(0.58), Inches(4.00), width=Inches(6.62))

    # Right column: Cliff card + 3 disclosure/hypothesis cards
    add_callout(s, 7.48, 1.54, 5.35, 1.66, C_CYAN, "The One-Byte Attention Cliff & Fix (4-opening pilot, 512 targets)", [
        [("Full 1-byte Log8: ", C_MUTED), ("+0.46265", C_BAD, True, False, True),
         (" · Extra byte on Q only: ", C_MUTED), ("+0.43467", C_BAD, True, False, True)],
        [("Extra byte on K only: ", C_MUTED), ("−0.00728", C_GOOD, True, False, True),
         (" · Centered keys (1B): ", C_MUTED), ("+0.02135", C_GOOD, True, False, True)],
        [("Fix: ", C_ACCENT, True), ("center8 subtracts a per-sequence reference key post-RoPE (exact under softmax shift invariance) + k2 adds a second Log8 key byte. Common ", C_INK),
         ("25-bit signed Q10", C_ACCENT, True), (" register replays all three Q10 traces.", C_INK)],
    ], body_size=8.9)

    add_callout(s, 7.48, 3.34, 5.35, 1.24, C_WARN, "Why SmolLM2 Lags (hypothesis, untested above 1.5B)", [[
        ("SmolLM2 combined is +0.076487 vs +0.052541 projections (still 1.78× closer to BF16 than INT8). Hypothesis: compact 360M activations have less redundancy than 7B–70B heavy-tailed outliers. ", C_INK),
        ("Next: held-out 7B+ benchmark + Log8-aware QAT.", C_ACCENT, True),
    ]], body_size=8.8)

    add_callout(s, 7.48, 4.72, 5.35, 1.00, C_MUTED, "Statistical Hygiene (shared 64-doc corpus)", [[
        ("Selection and evaluation used the same 64 documents with no multiplicity correction. DeepSeek Q8 hit +0.011251 [+0.001069, +0.021009] (12.2× closer than INT8). ", C_INK),
        ("Next gate: fresh, pre-registered held-out corpus.", C_ACCENT, True),
    ]], body_size=8.8)

    add_callout(s, 7.48, 5.86, 5.35, 1.10, C_GOOD, "Why INT8 Is Faster on CPU — The Case for Native Silicon", [[
        ("INT8 scored >2× faster on CPU because x86 has native INT8 SIMD and none for Log8 (emulated in software). In native silicon, Log8 is ", C_INK),
        ("1.20× smaller", C_GOOD, True), (" and uses ", C_INK), ("1.21× less issue power", C_GOOD, True), (" than INT8 (VCD).", C_INK),
    ]], body_size=8.8)

    set_notes(s, (
        "Here's accuracy in plain English. On DeepSeek, Log8 gets the same 2,556 next tokens right as BF16, "
        "while full INT8 drops to 2,443. On Pythia it gets 3,227 against BF16's 3,216. Even tiny SmolLM2 is "
        "within half a point. In the pilot, one-byte attention fell off a cliff. We traced it to post-RoPE keys "
        "and fixed it with centering and a second key byte. DeepSeek ends 7 to 12 times closer to BF16 than INT8. "
        "The gate we haven't cleared yet is a 95% bound under our budget on held-out data, and that's what the 7B+ run measures."
    ))


def build_slide_5(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 6, 15, "Physical Silicon Proof · AWS F2 VU47P", ["PHYS", "ROUTED", "RTL"],
        "Physical Proof on AWS F2 VU47P (Combo 1 Clean-CDC Build)",
        "A 100 MHz FPGA running our zero-multiplier datapath matched 2 DeepSeek decisions in 3/3 reloads using 18.18% of the chip and 0 DSPs. Our R1 logic is 100% clean (0 CDC, 0 clock); global FAIL is Amazon's shell only.",
        "Sources: R1_DIRECT32_LOG8_V2.md · R1_F2_MORNING_RUNBOOK.md · R1_CLOUD.md"
    )

    # Left top: 3-run board table
    add_rect(s, 0.50, 1.54, 6.25, 2.08, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.64, 1.60, 5.95, 0.24,
                "3/3 FRESH-RELOAD BOARD RUNS · IMAGE agfi-0d3124de1dfde29ed (22 DEC)",
                size=8.8, color=C_GOOD, bold=True)
    add_table(
        s, 0.62, 1.88, 6.00, 1.32,
        ["Run", "Status", "Tokens", "Weight Beats", "HW Cycles", "ms"],
        [
            ["1", "0x2f", "692 151649", "96,672,352", "24,417,501", "244.314"],
            ["2", "0x2f", "692 151649", "96,672,352", "24,419,262", "244.502"],
            ["3", "0x2f", "692 151649", "96,672,352", "24,419,891", ("244.411", C_GOOD, True)],
        ],
        col_widths=[0.48, 0.66, 1.24, 1.24, 1.26, 1.12],
        alignments=[PP_ALIGN.RIGHT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        font_size=8.8, header_size=8.0, mono_cols=(1, 2, 3, 4, 5)
    )
    add_textbox(s, 0.64, 3.26, 6.00, 0.30,
                "Exact beats on all 32 HBM2 ports, 0 errors. +2.70% vs Dec 21 Baseline 1 (237.985 ms); 46.52× vs 50 MHz diag. 56 layer & logit hashes verified in RTL sim.",
                size=8.0, color=C_MUTED, line_spacing=1.15)

    # Left bottom: latency bar chart + context strip
    add_rect(s, 0.50, 3.74, 6.25, 3.22, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.64, 3.80, 5.95, 0.24,
                "B=1 LATENCY VS RTX 4090 (BOTH EXCLUDING STAGING) · 4.68× THE TIME",
                size=8.8, color=C_MUTED, bold=True)
    s.shapes.add_picture(get_chart("slide5_latency", chart_slide5_latency), Inches(0.58), Inches(4.06), width=Inches(6.05))
    add_rect(s, 0.64, 5.74, 5.97, 1.08, fill=C_PANEL2, line=C_LINE, line_pt=0.6)
    add_rich_paragraphs(s, 0.76, 5.80, 5.75, 0.96, [
        [("Hardware context (vendor specs, not normalized): ", C_ACCENT, True, False, False, 8.6),
         ("100 MHz · 16 nm FPGA · 18.18% LUTs · 0 DSPs · 10 W Vccint rail", C_INK, False, False, False, 8.6),
         (" vs ", C_MUTED, False, False, False, 8.6),
         ("~2.5 GHz · 4 nm-class GPU · 450 W rated board", C_INK, False, False, False, 8.6),
         (" (~25× clock gap). 10 W is one rail, not board J/token.", C_MUTED, False, False, False, 8.6)],
        [("Hardware took 24.42M cycles vs 15.32M ideal-memory ATG cycles (1.594× memory wait).", C_MUTED, False, False, False, 8.3)],
    ], space_after=3)

    # Right top: 3 KPI tiles
    kpis = [
        ("0 DSPs", C_GOOD, "236,992 LUTs (18.18%)\n−3,164 vs Baseline 1"),
        ("10 W avg", C_CYAN, "12 W max Vccint rail\n(not board J/tok)"),
        ("+0.848 ns", C_LIME, "100 MHz core setup\n(worst R1 +1.264 ns)"),
    ]
    for idx, (val, clr, sub) in enumerate(kpis):
        kx = 6.95 + idx * 1.98
        add_rect(s, kx, 1.54, 1.88, 1.18, fill=C_PANEL, line=C_LINE)
        add_rect(s, kx, 1.54, 1.88, 0.04, fill=clr, line=None, rounded=False)
        add_textbox(s, kx + 0.10, 1.66, 1.68, 0.36, val, size=16.5, color=clr, bold=True, font=FONT_MONO)
        add_textbox(s, kx + 0.10, 2.06, 1.68, 0.58, sub, size=8.2, color=C_MUTED, line_spacing=1.18)

    # Right middle & bottom: 3 crisp callout boxes
    add_callout(s, 6.95, 2.86, 5.88, 1.32, C_GOOD, "R1 Core Is 100% Clean (ROUTED · 643,598 / 643,598 nets)", [[
        ("Global WNS ", C_MUTED), ("+0.042 ns", C_GOOD, True, False, True),
        (" · WHS ", C_MUTED), ("+0.010 ns", C_GOOD, True, False, True),
        (" · WPWS 0.000 ns (0 failing endpoints). All 4 design blockers cleared: 0 DPO overrides, 10,785/10,785 FIFO payload positive (+0.504 ns), 0 REQP-1773, 0 R1 DSPs. ", C_INK),
        ("r1_scope: critical_cdc = 0, clock = 0/0/0.", C_GOOD, True),
    ]], body_size=9.0)

    add_callout(s, 6.95, 4.30, 5.88, 1.24, C_WARN, "Why Global Signoff Still Reads FAIL (No Auto-Waivers)", [[
        ("Our fail-closed script audits Amazon's encrypted F2 shell too. Every remaining item is in ", C_INK),
        ("aws_shell_scope", C_WARN, True, False, True),
        (": 26 critical CDCs, 35 no_clock pins, 883 unconstrained/constant-clock endpoints. ", C_INK),
        ("All 8 prior R1 CDC-11 warnings are gone", C_GOOD, True),
        (" (cleared by shared-capture reset guards).", C_INK),
    ]], body_size=9.0)

    add_callout(s, 6.95, 5.66, 5.88, 1.30, C_CYAN, "What Unlocks Next (Plan)", [[
        ("Same board: ", C_ACCENT, True),
        ("B=2 then B=4 batching reuses each weight beat across 2–4 contexts using the 81.82% free LUTs. ", C_INK),
        ("Own silicon: ", C_ACCENT, True),
        ("No AWS shell exists on our R2 ASIC (eliminating all 26/35/883 shell items by construction), and GHz-class advanced-node silicon targets the ~25× clock gap.", C_INK),
    ]], body_size=9.0)

    set_notes(s, (
        "On a physical F2 board, three fresh reloads gave the same two decisions and the same beat counts on all 32 HBM ports, "
        "with zero DSPs. Yes, a 4090 is 4.68 times faster, but that's a 100 megahertz FPGA using under a fifth of its LUTs against "
        "a 450-watt GPU clocked about 25 times higher. Batching on this same board is next. Our R1 core is completely clean: "
        "every design blocker cleared, zero CDC findings and zero clock findings in our own logic, and our 100 megahertz core now "
        "has 0.848 nanoseconds of setup margin. The global verdict says FAIL only because our script audits Amazon's encrypted shell "
        "too, and it never waives vendor IP. On our own silicon there is no AWS shell at all."
    ))


def build_slide_6(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 7, 15, "The Chip We Are Pursuing", ["VCD", "MODEL", "RTL"],
        "The R2 64×4 Log-Native ASIC Tile",
        "Close-to-BF16 quality at INT8's energy and byte envelope. In our 45 nm model, center8+k2 uses 1.83× less energy than BF16 at B=4 (+0.85% vs INT8) and beats both at B=1. Pipelining the drain cut k2 idle leakage 86.51%.",
        "Sources: R2_SILICON_ARCHITECTURE.md · R2_SILICON_ARCHITECTURE.json (v2.system, v2.sweep)"
    )

    # Left: Native R2 64x4 Tile Dataflow Diagram
    lx, ly, lw, lh = 0.50, 1.56, 5.75, 5.40
    add_rect(s, lx, ly, lw, lh, fill=C_PANEL, line=C_LINE)
    add_textbox(s, lx + 0.16, ly + 0.10, lw - 0.32, 0.24,
                "R2 64×4 TILE DATAFLOW · 256 DIRECT v1 PEs · 138 ICGs · ZERO MULTIPLIERS",
                size=8.6, color=C_MUTED, bold=True)

    def tbox(bx, by, bw, bh, title, sub, stroke=C_LINE, fill=C_PANEL2, tc=C_INK):
        add_rect(s, bx, by, bw, bh, fill=fill, line=stroke, line_pt=1.2 if stroke != C_LINE else 0.75)
        add_textbox(s, bx + 0.08, by + 0.05, bw - 0.16, 0.24, title, size=9.8, color=tc, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(s, bx + 0.08, by + 0.28, bw - 0.16, bh - 0.32, sub, size=8.2, color=C_MUTED, align=PP_ALIGN.CENTER, line_spacing=1.12)

    # Double-buffered SRAM Banks
    tbox(lx + 0.24, ly + 0.48, 2.50, 0.62, "SRAM Weight Bank A", "64 weights / clock", stroke=C_CYAN, tc=C_ACCENT)
    tbox(lx + 3.00, ly + 0.48, 2.50, 0.62, "SRAM Weight Bank B", "ping-pong reload", stroke=C_CYAN, tc=C_ACCENT)
    add_arrow(s, lx + 1.49, ly + 1.10, lx + 2.30, ly + 1.38, color=C_CYAN)
    add_arrow(s, lx + 4.25, ly + 1.10, lx + 3.44, ly + 1.38, color=C_CYAN)

    # 64-weight broadcast bus
    add_rect(s, lx + 0.24, ly + 1.38, 5.26, 0.34, fill=C_HEADER, line=C_CYAN, line_pt=1.0)
    add_textbox(s, lx + 0.30, ly + 1.42, 5.14, 0.26,
                "64-Weight Broadcast Bus → 1 weight read shared across 4 contexts (4× reuse at B=4)",
                size=8.6, color=C_ACCENT, bold=True, align=PP_ALIGN.CENTER)

    # 4 Context columns inside 64x4 PE grid
    add_rect(s, lx + 0.24, ly + 1.88, 5.26, 1.04, fill=C_BG, line=C_GOOD, line_pt=1.2)
    add_textbox(s, lx + 0.34, ly + 1.92, 5.06, 0.22, "64×4 PE GRID (256 DIRECT v1 PEs · 0 $mul)",
                size=8.8, color=C_GOOD, bold=True, align=PP_ALIGN.CENTER)
    for c in range(4):
        cx = lx + 0.38 + c * 1.26
        add_rect(s, cx, ly + 2.18, 1.16, 0.64, fill=C_PANEL2, line=C_LINE)
        add_textbox(s, cx + 0.04, ly + 2.24, 1.08, 0.52, f"Ctx {c}\n64 Log8 PEs", size=8.4, color=C_INK, bold=True, align=PP_ALIGN.CENTER)
        add_arrow(s, cx + 0.58, ly + 1.72, cx + 0.58, ly + 1.88, color=C_CYAN, width_pt=1.1)

    add_arrow(s, lx + 2.87, ly + 2.92, lx + 2.87, ly + 3.16, color=C_GOOD)
    tbox(lx + 0.24, ly + 3.16, 5.26, 0.58, "Quartet Capture + Pipelined Dual-Row Drain (v2)",
         "Overlaps drain with next tile issue · cuts k2 idle leakage −86.51%", stroke=C_WARN, tc=C_WARN)
    add_arrow(s, lx + 2.87, ly + 3.74, lx + 2.87, ly + 3.98, color=C_WARN)
    tbox(lx + 0.24, ly + 3.98, 2.54, 0.62, "Scalers + Shared ROM", "1 shared 9-bit exp2 ROM", stroke=C_LINE)
    tbox(lx + 2.96, ly + 3.98, 2.54, 0.62, "Q16 Scratch + Residual", "Signed 25-bit Q10 register", stroke=C_LINE)

    # Quality pilot note at bottom of left card
    add_rect(s, lx + 0.24, ly + 4.72, 5.26, 0.56, fill=C_PANEL2, line=C_LINE, line_pt=0.6)
    add_rich_paragraphs(s, lx + 0.34, ly + 4.77, 5.06, 0.46, [[
        ("Quality pilot: ", C_ACCENT, True, False, False, 8.4),
        ("SW mirror +0.005357 nats/tok on 4 DeepSeek openings; Icarus matched ", C_INK, False, False, False, 8.4),
        ("28,672", C_GOOD, True, False, True, 8.4),
        (" real QK passes bit-exact.", C_INK, False, False, False, 8.4),
    ]])

    # Right top: Energy table
    add_rect(s, 6.45, 1.56, 6.38, 1.76, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 6.60, 1.62, 6.10, 0.22,
                "R2 v2 SYSTEM ENERGY (mJ/token · T=2,048 · HBM2 · 45 nm SRAM PROXY)",
                size=8.6, color=C_MUTED, bold=True)
    add_table(
        s, 6.58, 1.88, 6.12, 1.32,
        ["Batch", "center8+k2", "INT8", "BF16-in Q14", "vs INT8", "vs BF16"],
        [
            ["B=1", ("64.4459", C_GOOD, True), "65.6284", "122.7610", ("−1.80%", C_GOOD, True), ("−47.50%", C_GOOD, True)],
            ["B=4", ("18.0703", C_ACCENT, True), "17.9175", "33.1306", ("+0.85%", C_WARN, True), ("−45.46%", C_GOOD, True)],
        ],
        col_widths=[0.62, 1.14, 1.00, 1.18, 1.05, 1.13],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        font_size=8.8, header_size=8.0, mono_cols=(1, 2, 3, 4, 5)
    )

    # Right middle: Value prop + center8 beat + upside
    add_callout(s, 6.45, 3.44, 6.38, 1.48, C_GOOD, "Why R2 Wins — And Where It Already Beats Both", [
        [("B=1 combined beats BF16 by 1.90× and INT8 by 1.02×. ", C_INK),
         ("1-byte center8 at B=4 (17.3382 mJ/tok) beats BF16 by 1.91× and INT8 by 1.03×", C_GOOD, True),
         (" (+0.033999 vs +0.137449 nats for INT8). B=4 +0.15 mJ/tok gap is k2 DRAM (+0.481 mJ/tok).", C_MUTED)],
        [("Next levers (Plan): ", C_ACCENT, True),
         ("per-layer/head selectable k2, Log8-aware QAT, 25-bit Q10 residual (vs 35-bit Q20), then physical P&R with real SRAM macros.", C_INK)],
    ], body_size=8.8)

    # Right bottom: k2 before/after bar chart
    add_rect(s, 6.45, 5.04, 6.38, 1.92, fill=C_PANEL, line=C_LINE)
    s.shapes.add_picture(get_chart("slide6_drain", chart_slide6_drain), Inches(6.52), Inches(5.12), width=Inches(6.22))

    set_notes(s, (
        "R2 is the chip we want to build. Four contexts share every weight read. Pipelining the drain cut k2 idle leakage "
        "86.51 percent. The result: DeepSeek quality 7 to 12 times closer to BF16 than INT8, at 1.83 times less modeled "
        "energy than BF16 and within 0.85 percent of INT8 at batch 4. At batch 1 we beat both, and one-byte center8 beats "
        "both at batch 4. Per-layer k2 and Log8-aware fine-tuning are the next levers. This is pre-layout and zero-delay, "
        "and routing with real SRAM macros is the next test."
    ))


def build_slide_7(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 8, 15, "Multi-Chip R2 Fabric", ["MODEL", "BITEXACT"],
        "Scaling to 70B & 671B: Multi-Chip R2 Fabric (NVLink / UCIe)",
        "In the fabric model, Llama 3 70B on 8 chips uses 45.29% less energy than BF16 and 1.60% less than the INT8/FP8 proxy. Throughput trails both today; software Q10 sharding is bit-exact across TP 2, 4 and 8.",
        "Sources: R2_MULTI_CHIP_FABRIC.md · R2_MULTI_CHIP_FABRIC.json"
    )

    # Disclosure banner
    add_rect(s, 0.50, 1.52, 12.33, 0.34, fill=C_PANEL2, line=C_ORANGE, line_pt=0.9)
    add_textbox(s, 0.64, 1.56, 12.05, 0.26,
                "MODEL SCOPE: Separate serial-drain model (v1 activity, 18 clocks/drain — NOT Slide 7's pipelined v2 schedule) · ideal NVLink4 ring · aggregate throughput · B=4, T=2,048 · FP8 = INT8 layout proxy.",
                size=8.6, color=C_ORANGE, bold=True)

    # Left top: 8-chip table
    add_rect(s, 0.50, 1.98, 7.20, 2.02, fill=C_PANEL, line=C_LINE)
    add_table(
        s, 0.62, 2.08, 6.96, 1.82,
        ["Scenario (center8+k2)", "Chips", "tok/s", "mJ/token", "vs INT8/FP8*", "vs BF16"],
        [
            ["Llama 3 70B (ring TP)", "8", ("27.45", C_ACCENT, True), ("844.50", C_GOOD, True), ("−1.60%", C_GOOD, True), ("−45.29%", C_GOOD, True)],
            ["Llama 3 8B (TP)", "8", "96.36", "116.37", "+0.40%", ("−40.43%", C_GOOD, True)],
            ["DeepSeek-R1 1.5B (TP)", "8", "170.90", "41.75", "+2.45%", ("−33.68%", C_GOOD, True)],
        ],
        col_widths=[2.12, 0.64, 0.86, 1.04, 1.22, 1.08],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        font_size=8.8, header_size=8.0, mono_cols=(1, 2, 3, 4, 5), highlight_rows=(0,)
    )

    # Left bottom: dual 70B / 671B bar charts
    add_rect(s, 0.50, 4.12, 7.20, 2.84, fill=C_PANEL, line=C_LINE)
    s.shapes.add_picture(get_chart("slide7_fabric", chart_slide7_fabric), Inches(0.58), Inches(4.24), width=Inches(7.02))

    # Right top: Native 8-chip NVLink4 ring diagram
    rx, ry, rw, rh = 7.90, 1.98, 4.93, 2.40
    add_rect(s, rx, ry, rw, rh, fill=C_PANEL, line=C_LINE)
    add_textbox(s, rx + 0.14, ry + 0.08, rw - 0.28, 0.22,
                "MODELED 8-CHIP RING · NVLink4 450 GB/s (3 pJ/bit) · UCIe 500 GB/s (0.5 pJ/bit)",
                size=7.9, color=C_MUTED, bold=True)
    # Draw 8 chips on an ellipse
    cx0, cy0 = rx + rw / 2, ry + 1.32
    rx_e, ry_e = 1.65, 0.68
    coords = []
    for k in range(8):
        ang = 2 * math.pi * k / 8 - math.pi / 2
        coords.append((cx0 + rx_e * math.cos(ang), cy0 + ry_e * math.sin(ang)))
    for k in range(8):
        x1, y1 = coords[k]
        x2, y2 = coords[(k + 1) % 8]
        add_line(s, x1, y1, x2, y2, color=C_CYAN, width_pt=1.5)
    for k, (px, py) in enumerate(coords):
        add_rect(s, px - 0.34, py - 0.17, 0.68, 0.34, fill=C_PANEL2, line=C_GOOD if k == 0 else C_CYAN, line_pt=1.1)
        add_textbox(s, px - 0.34, py - 0.14, 0.68, 0.28, f"R2-{k}", size=8.0, color=C_INK, bold=True, font=FONT_MONO,
                    align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s, cx0 - 0.95, cy0 - 0.18, 1.90, 0.36, "NVLink4 / UCIe\nRing All-Reduce",
                size=8.2, color=C_ACCENT, bold=True, align=PP_ALIGN.CENTER)

    # Right middle: Throughput & 671B capacity
    add_callout(s, 7.90, 4.50, 4.93, 1.32, C_ORANGE, "Throughput Gap & 671B Capacity (MODEL)", [
        [("70B throughput: ", C_MUTED), ("27.45 tok/s vs 30.70 (INT8) and 29.20 (BF16). Carrying Slide 7's 4.42× pipelined v2 drain into the fabric is next.", C_INK)],
        [("DeepSeek-V3 671B: ", C_ACCENT, True), ("fits in ≥10 chips (80 GB each; INT8 9, BF16 18; expanded heads, no HBM workspace). At 16 chips, balanced EP hits 13.90 tok/s vs 5.90 TP.", C_INK)],
    ], body_size=8.4)

    # Right bottom: Bit-exact sharding card
    add_callout(s, 7.90, 5.92, 4.93, 1.04, C_PINK, "Bit-Exact Distributed Sharding (BITEXACT · SW Check)", [[
        ("Software Q10 sharding matched ", C_INK),
        ("18,432 DeepSeek-1.5B layer-14 outputs", C_PINK, True),
        (" at each of TP = 2, 4 and 8 with ", C_INK),
        ("0 differing bits", C_GOOD, True),
        (". Covers proposed Q10 math, not existing Q14 RTL.", C_MUTED),
    ]], body_size=8.5)

    set_notes(s, (
        "This is a separate analytic model, and it still uses the serial-drain activity, not slide 6's pipelined schedule. "
        "In it, 70B on eight chips uses 45.29 percent less energy than BF16 and slightly less than the INT8 proxy. "
        "It's slower than both today, and carrying the pipelined drain into the fabric is the obvious next step. "
        "671B fits in ten chips if heads are expanded and no workspace is reserved. And sharding is exact: "
        "18,432 real outputs at each TP size, with zero differing bits."
    ))


def build_slide_8(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 9, 15, "First Silicon Candidate · Tiny Tapeout SKY130", ["PNR", "RTL", "PLAN"],
        "First Step onto Real CMOS: Tiny Tapeout SKY130 2×4 Test Chip",
        "A low-cost shared shuttle puts the exact pe.sv from our RTL runs onto fabricated SKY130 silicon, with a tiny-LLM pin demo ready to replay — the stepping stone to a paired Log8/INT8 die and the R2 MPW.",
        "Sources: TT_SKY130_SUBMISSION.md · R1_CHIP_LOG8_REUSE.md"
    )

    # Left: checks table
    add_rect(s, 0.50, 1.56, 6.75, 5.38, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.64, 1.64, 6.45, 0.24,
                "LOCAL VERIFICATION & PHYSICAL CHECKS · tt_um_r1_log8_reuse (1×1 DIGITAL TILE)",
                size=8.6, color=C_TEAL, bold=True)
    add_table(
        s, 0.62, 1.94, 6.51, 3.65,
        ["Check", "Result", "Grade"],
        [
            ["Local LVS + flat & hier DRC", ("0 violations (61% util, 9,303 µm²)", C_GOOD, True), "PNR"],
            ["Setup slack @ 25 MHz (40 ns)\ntt / ss / ff corners", ("+24.5670 / +12.5320 / +29.2278 ns", C_GOOD, True), "PNR"],
            ["Hold slack, same corners", "+0.4218 / +0.9283 / +0.1551 ns", "PNR"],
            ["tt-support-tools & Yosys", "161 × 111.52 µm outline · 0 $mul · cocotb 60-edge", "Tool/RTL"],
            ["Tiny LLM (seed 730) via pins", ("All 64 logits identical · greedy IDs 6, 4, 1, 2", C_ACCENT, True), "RTL"],
            ["DeepSeek q_proj 8×128 slice", ("2,084 clocks · 0 differing output bits", C_ACCENT, True), "RTL"],
        ],
        col_widths=[2.15, 3.52, 0.84],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER],
        font_size=8.6, header_size=8.0, mono_cols=(2,)
    )
    add_callout(s, 0.62, 5.72, 6.51, 1.08, C_TEAL, "Why It Matters", [[
        ("Fastest, lowest-cost path to real fabricated CMOS using the exact archived ", C_INK),
        ("pe.sv", C_ACCENT, True, False, True),
        (". Once chips return, the same tiny-LLM & DeepSeek-slice replays run live over USB on the demo board (14,140 tok/s ideal 25 MHz pin ceiling; ~2.04 tok/s USB bridge estimate).", C_INK),
    ]], body_size=8.7)

    # Right top: SKY130 161 x 111.52 um die graphic
    rx, ry, rw = 7.45, 1.56, 5.38
    add_rect(s, rx, ry, rw, 2.02, fill=C_PANEL, line=C_LINE)
    add_textbox(s, rx + 0.14, ry + 0.08, rw - 0.28, 0.22,
                "1×1 TILE FLOORPLAN · 161 × 111.52 µm · LOG8-ONLY (2 LANES × 4 WEIGHTS)",
                size=8.2, color=C_MUTED, bold=True)
    # Die frame
    add_rect(s, rx + 0.20, ry + 0.38, 4.98, 1.50, fill=C_BG, line=C_TEAL, line_pt=1.3)
    for lane in range(2):
        ly_b = ry + 0.50 + lane * 0.66
        add_rect(s, rx + 0.34, ly_b, 1.55, 0.54, fill=C_PANEL2, line=C_CYAN, line_pt=0.9)
        add_textbox(s, rx + 0.38, ly_b + 0.06, 1.47, 0.42, f"Lane {lane} Log8 PE\n(0 $mul · Q14)", size=8.3, color=C_ACCENT, bold=True, align=PP_ALIGN.CENTER)
        for w_i in range(4):
            wx = rx + 2.04 + w_i * 0.74
            add_rect(s, wx, ly_b + 0.05, 0.66, 0.44, fill=C_PANEL, line=C_GOOD, line_pt=0.8)
            add_textbox(s, wx, ly_b + 0.12, 0.66, 0.30, f"W{lane},{w_i}", size=8.2, color=C_GOOD, font=FONT_MONO, bold=True, align=PP_ALIGN.CENTER)

    # Stepping-stone strip
    sy = 3.70
    steps = [("1 · Tiny Tapeout", "Log8-only CMOS", C_TEAL),
             ("2 · Paired Die", "Log8 vs INT8 same die", C_CYAN),
             ("3 · R2 MPW", "64×4 + real SRAM", C_GOOD)]
    for idx, (st, sub, clr) in enumerate(steps):
        sx = rx + idx * 1.84
        add_rect(s, sx, sy, 1.68, 0.70, fill=C_PANEL, line=clr, line_pt=1.0)
        add_textbox(s, sx + 0.06, sy + 0.08, 1.56, 0.24, st, size=8.6, color=clr, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(s, sx + 0.06, sy + 0.34, 1.56, 0.28, sub, size=8.0, color=C_MUTED, align=PP_ALIGN.CENTER)
        if idx < 2:
            add_arrow(s, sx + 1.68, sy + 0.35, sx + 1.84, sy + 0.35, color=C_MUTED, width_pt=1.2)

    # Energy honesty card
    add_callout(s, rx, 4.52, rw, 1.24, C_MUTED, "Why It Is Log8-Only (Separate Energy Replays, Not Same-Die)", [
        [("64-dot reuse vs Log8-only: ", C_MUTED), ("347.99367 vs 245.11549 pJ/dot (saved 22.59% clocks, cost energy).", C_INK)],
        [("128-dot paired die replay: ", C_MUTED), ("Log8 417.57 vs INT8 408.67 pJ/dot (+2.18%). Real same-die Log8 vs INT8 bench power comes from Step 2.", C_INK)],
    ], body_size=8.4)

    # Remaining steps amber box
    add_callout(s, rx, 5.86, rw, 1.08, C_WARN, "Remaining Steps Before Silicon (Plan)", [[
        ("Push to GitHub, run official Tiny Tapeout CI hardening (aligned to ", C_INK),
        ("25 MHz / 40 ns", C_GOOD, True),
        (" matching our +12.532 ns slow-corner run), precheck, shuttle purchase & fabrication. Host RMSNorm/RoPE/SwiGLU stay in Python.", C_INK),
    ]], body_size=8.5)

    set_notes(s, (
        "This is our first step onto real CMOS. It's a low-cost shared shuttle that puts the exact PE we ran in RTL "
        "onto fabricated SKY130. Locally the layout is clean, and through the chip's pins in simulation it reproduces "
        "a tiny LLM's linear maps and a real DeepSeek slice with zero differing bits. When chips come back, that becomes "
        "a live demo. It's Log8-only by design. The Log8-versus-INT8 energy answer comes from the paired die that follows, "
        "and then the R2 MPW."
    ))


def build_slide_9(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 10, 15, "Engineering Judgment & Kill-Tests", ["VCD", "CPU", "PLAN"],
        "What We Learned When Real Data Reversed the Result",
        "The Log8 v2 cutoff PE looked better on uniform data and worse on real DeepSeek data, so R2 keeps the direct v1 PE. We close every line with a recorded verdict so capital follows evidence.",
        "Sources: R1_ARRAY_V2_LOG_NATIVE.md · GRAPHICS_KILLTEST.md · ERRATA.md · TRUST_BOUNDARY.md"
    )

    # Top reversal callout banner
    add_rect(s, 0.50, 1.56, 12.33, 1.24, fill=C_PANEL, line=C_BAD, line_pt=1.2)
    add_rect(s, 0.50, 1.56, 0.08, 1.24, fill=C_BAD, line=None, rounded=False)
    add_textbox(s, 0.72, 1.64, 5.5, 0.24, "THE CUTOFF PE REVERSAL (WHY REAL WORKLOAD DATA WINS)",
                size=9.5, color=C_BAD, bold=True)
    # 3 visual pills inside banner
    add_rect(s, 0.72, 1.96, 3.05, 0.68, fill=C_PANEL2, line=C_GOOD, line_pt=0.9)
    add_textbox(s, 0.82, 2.02, 2.85, 0.56, "Synthetic Uniform Data\n−3.143% energy · −7.168% area",
                size=9.2, color=C_GOOD, bold=True, align=PP_ALIGN.CENTER)
    add_arrow(s, 3.77, 2.30, 4.18, 2.30, color=C_BAD, width_pt=2.0)
    add_rect(s, 4.20, 1.96, 3.35, 0.68, fill=C_PANEL2, line=C_BAD, line_pt=0.9)
    add_textbox(s, 4.30, 2.02, 3.15, 0.56, "Real DeepSeek Tile + 3 Checkpoints\n+1.653% energy vs INT8 · Higher loss",
                size=9.2, color=C_BAD, bold=True, align=PP_ALIGN.CENTER)
    add_arrow(s, 7.55, 2.30, 7.96, 2.30, color=C_CYAN, width_pt=2.0)
    add_rect(s, 7.98, 1.96, 4.65, 0.68, fill=C_PANEL2, line=C_CYAN, line_pt=1.0)
    add_textbox(s, 8.08, 2.02, 4.45, 0.56, "Decision: STOPPED\nR2 keeps 256 direct v1 PEs (every Q14 term intact)",
                size=9.2, color=C_ACCENT, bold=True, align=PP_ALIGN.CENTER)

    # Middle: 5-row verdict table
    add_rect(s, 0.50, 2.96, 12.33, 2.88, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.66, 3.04, 10.0, 0.22, "RECORDED KILL-TESTS, PAUSES & PUBLIC ERRATA",
                size=8.8, color=C_MUTED, bold=True)
    add_table(
        s, 0.64, 3.32, 12.05, 2.40,
        ["Research / Product Line", "Verdict", "Evidence That Decided It"],
        [
            ["Log8 v2 cutoff PE", ("STOPPED", C_BAD, True), "+1.653% estimated energy vs INT8 on real DeepSeek tile; cutoff 80 raised projection loss on all 3 models."],
            ["Graphics preview renderer", ("STOPPED", C_BAD, True), "Independent direct FP32 shader beat EML on p95 latency in every trajectory across 380 frame pairs."],
            ["Translinear analog", ("PAUSED", C_WARN, True), "Direct one-cell-per-gate analog implementation lost to digital on all four matched comparisons."],
            ["Phase 0 bug-finding study", ("INCONCLUSIVE", C_MUTED, True), "Only 3 of 35 bug/fix pairs admitted where 10 were required. Zero recall claim made."],
            ["EML-4S '21.9% fewer forces'", ("WITHDRAWN", C_VIOLET, True), "Step-grid artifact logged publicly as erratum E-006 (errata E-001 through E-006 are public)."],
        ],
        col_widths=[2.75, 1.50, 7.80],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.LEFT],
        font_size=9.2, header_size=8.4, mono_cols=(1,)
    )

    # Bottom: Independent replication card
    add_callout(s, 0.50, 6.00, 12.33, 0.96, C_CYAN, "Next Step for Institutional Credibility: Independent Replication (Plan)", [[
        ("Every result so far was produced under my direction. This round funds a ", C_INK),
        ("second operator who independently reproduces a pinned build directly from our runbooks", C_ACCENT, True),
        (", turning single-team evidence into independently replicated engineering proof.", C_INK),
    ]], body_size=9.6)

    set_notes(s, (
        "This is the slide on judgment. The cutoff PE saved area and looked fine on uniform data. On real DeepSeek "
        "data it cost energy and raised loss on every model, so R2 keeps the plain v1 PE. Every line we open ends "
        "with a verdict: stopped, paused, inconclusive or withdrawn. That's how we'll spend your money. The next "
        "step for credibility is replication: a second engineer rebuilding a pinned result from our runbooks."
    ))


def build_slide_10(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 11, 15, "Commercial Wedge · Hand-Built Distribution", ["PROPOSED", "ARB"],
        "EML Certify: Distribution Built by Hand",
        "One buyer, one kernel pair, five business days, USD 4,000 proposed. Certify is our self-funding wedge that earns early revenue and warm introductions to the silicon design partners R2 needs.",
        "Sources: OUTREACH_AND_SOW.md · COMMERCIAL_OUTREACH_PLAYBOOK.md"
    )

    # Top: 5-stage horizontal funnel (30-day targets)
    add_textbox(s, 0.50, 1.54, 12.33, 0.24,
                "30-DAY OUTREACH FUNNEL TARGETS (TARGETS, NOT RESULTS · IF ACHIEVED: USD 12,000 CONTRACTED / USD 6,000 KICKOFF CASH)",
                size=8.6, color=C_MUTED, bold=True)
    funnel = [
        ("30", "Contacts", "Public PRs in vLLM,\nSGLang, FlashInfer", C_LINE),
        ("12", "Replies", "Private 15-min\nkernel teardown hook", C_BLUE),
        ("10", "Teardowns", "Maintainer-first\nnumerical audit", C_CYAN),
        ("6", "Discovery Calls", "Live release-gate\npain confirmed", C_ACCENT),
        ("3", "Deposited Scopes", "USD 4,000 proposed\n50% kickoff / 50% sign", C_GOOD),
    ]
    for idx, (num, title, sub, clr) in enumerate(funnel):
        fx = 0.50 + idx * 2.50
        add_rect(s, fx, 1.84, 2.30, 1.24, fill=C_PANEL, line=clr, line_pt=1.3 if idx == 4 else 0.9)
        add_textbox(s, fx + 0.10, 1.92, 0.72, 0.44, num, size=22, color=clr if idx > 0 else C_INK, bold=True, font=FONT_MONO)
        add_textbox(s, fx + 0.80, 1.98, 1.42, 0.34, title, size=10.5, color=C_INK, bold=True)
        add_textbox(s, fx + 0.10, 2.46, 2.10, 0.54, sub, size=8.4, color=C_MUTED, line_spacing=1.15)
        if idx < 4:
            add_arrow(s, fx + 2.30, 2.46, fx + 2.50, 2.46, color=C_ACCENT, width_pt=1.5)

    # Middle: Single EML Certify offer table + why pre-revenue
    add_rect(s, 0.50, 3.24, 7.60, 2.66, fill=C_PANEL, line=C_CYAN, line_pt=1.0)
    add_textbox(s, 0.66, 3.32, 5.2, 0.24, "EML CERTIFY · FIXED-SCOPE OFFER", size=9.5, color=C_ACCENT, bold=True)
    add_chip(s, 6.20, 3.30, "PRE-REVENUE · LAUNCHING", color=C_WARN, h=0.22, size=7.2)
    add_table(
        s, 0.64, 3.62, 7.32, 2.18,
        ["Dimension", "Specification"],
        [
            ["Buyer", "Release owner for one kernel change (activation, softmax, norm or quantized GEMM)"],
            ["Scope", "1 kernel pair · 5 business days · GO / NO-GO w/ reproducible counterexample / UNRESOLVED + CI gate"],
            ["Price", ("USD 4,000 (50% kickoff / 50% acceptance) — Proposed, validated by first deposits", C_ACCENT, True)],
            ["Proof we show", "Arb-certified GELU [0.00047323, 0.00048027] on [−6, 6] (CERTIFIED_ARB_256B); hard-sigmoid NO-GO at −1.95703125 (CPU pilot timings)"],
        ],
        col_widths=[1.42, 5.90],
        font_size=8.6, header_size=8.0
    )

    # Right middle: Why pre-revenue + prospect sources
    add_callout(s, 8.30, 3.24, 4.53, 1.50, C_GOOD, "Why Pre-Revenue Today", [[
        ("We shipped the physical FPGA board run and formal Lean/Arb proofs first — because that is what makes a precision audit credible. Technical authority now converts into hand-built Certify audits, CI gates, and silicon design partners.", C_INK),
    ]], body_size=8.9)

    add_callout(s, 8.30, 4.86, 4.53, 1.04, C_BAD, "Disciplined Kill Signal", [[
        ("Fewer than ", C_INK), ("2 discovery calls from 20 teardown-first contacts by Day 21", C_BAD, True),
        (" triggers an immediate wedge stop/pivot.", C_INK),
    ]], body_size=9.0)

    # Bottom: 2 parallel goal pills tracked separately from funnel
    add_callout(s, 0.50, 6.04, 6.05, 0.94, C_ACCENT, "Parallel Goal 1 · Recurring CI Gate", [[
        ("1 CI-gate integration request originating directly from a delivered Certify audit.", C_INK),
    ]], body_size=9.2)
    add_callout(s, 6.78, 6.04, 6.05, 0.94, C_VIOLET, "Parallel Goal 2 · Silicon-Architect NDA", [[
        ("1 silicon-architect NDA conversation — counts ONLY if the architect supplies a workload, power envelope and decision date.", C_INK),
    ]], body_size=9.2)

    set_notes(s, (
        "One product, one buyer. A kernel release owner gets a five-day audit of one change, proposed at USD 4,000. "
        "We're pre-revenue because we shipped the board run and the proofs first, and that's what makes the audit credible. "
        "I source prospects from public kernel changes and open with a private teardown. The 30-day target is three deposited "
        "scopes, USD 12,000 contracted. Every audit puts us in front of a team with a live precision decision, and some of those teams build silicon."
    ))


def build_slide_11(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 12, 15, "Market Potential & Strategic Exits", ["MODEL", "VCD", "PROPOSED"],
        "Market Potential & Strategic Exits",
        "The silicon case rests on bytes and joules per token: 1.93× fewer bytes than BF16, beating INT8 at B=1 and tracking within 0.85% at B=4. We size the market by reachable programs, not vanity TAM.",
        "Sources: R2_SILICON_ARCHITECTURE.md · VC_DILIGENCE_QA_AND_STORYLINE.md"
    )

    # Left: structural charts
    add_rect(s, 0.50, 1.56, 4.25, 5.40, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.64, 1.64, 3.98, 0.24, "STRUCTURAL ADVANTAGE (B=4, HBM2, MODEL)",
                size=8.6, color=C_MUTED, bold=True)
    s.shapes.add_picture(get_chart("slide11_structure", chart_slide11_structure), Inches(0.58), Inches(1.94), width=Inches(4.08))
    add_textbox(s, 0.64, 6.46, 3.98, 0.42,
                "Quality above 1.5B parameters is the next gate (Slide 13).",
                size=8.6, color=C_WARN, bold=True)

    # Center: Revenue sizing formula + honest Unknown table
    add_rect(s, 4.95, 1.56, 4.90, 5.40, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 5.10, 1.64, 4.60, 0.24, "HOW WE SIZE THE OPPORTUNITY (NO VANITY TAM)",
                size=8.6, color=C_ACCENT, bold=True)
    add_rect(s, 5.10, 1.94, 4.60, 0.84, fill=C_BG, line=C_CYAN, line_pt=1.0)
    add_textbox(s, 5.20, 2.02, 4.40, 0.68,
                "Revenue = reachable programs × expected wins\n          × integration fee + licensed units × royalty",
                size=9.5, color=C_ACCENT, bold=True, font=FONT_MONO, line_spacing=1.25)

    add_table(
        s, 5.10, 2.94, 4.60, 3.84,
        ["Model Input", "Value", "How We Measure It"],
        [
            ["Reachable silicon / FPGA programs", ("Unknown", C_MUTED, True), "Design-partner conversations"],
            ["Expected win rate", ("Unknown", C_MUTED, True), "Needs held-out 7B+ quality first"],
            ["Integration fee / win", ("Unknown", C_MUTED, True), "No priced eval kit yet"],
            ["Shipped units × royalty", ("Unknown", C_MUTED, True), "Needs MPW data & licence term"],
            ["Year-1 assumed audit billings", ("USD 40,000", C_GOOD, True), "10 × USD 4,000 proposed (assumption; 0 silicon fees in Yr 1)"],
        ],
        col_widths=[1.62, 1.00, 1.98],
        font_size=8.4, header_size=8.0, highlight_rows=(4,)
    )

    # Right: Year-1 card + Strategic exit logic
    add_callout(s, 10.05, 1.56, 2.78, 2.15, C_GOOD, "Year-1 Commercial Base", [
        [("USD 40,000", C_GOOD, True, False, True, 18.0)],
        [("Assumed audit billings (10 audits × USD 4,000 proposed). No CI licences or silicon fees are assumed in Year 1.", C_INK, False, False, False, 8.9)],
    ], body_size=8.9)

    add_callout(s, 10.05, 3.88, 2.78, 3.08, C_VIOLET, "Strategic Exit Logic", [
        [("A strategic buyer pays for one of two proven assets:", C_INK, True, False, False, 9.2)],
        [("1 · Lower energy per token at equal quality ", C_ACCENT, True, False, False, 9.0),
         ("(inference ASIC & hyperscaler silicon teams).", C_MUTED, False, False, False, 8.8)],
        [("2 · Verified numerical correctness in release CI ", C_ACCENT, True, False, False, 9.0),
         ("(compiler, EDA & AI runtime vendors).", C_MUTED, False, False, False, 8.8)],
        [("Named buyer classes detailed in Q&A.", C_DIM, False, True, False, 8.3)],
    ], body_size=8.8)

    set_notes(s, (
        "We won't size this from industry joules. The structure is almost half the bytes of BF16 and, at batch 4, "
        "45.46 percent fewer modeled joules, close to INT8. So our market model is the programs we can reach, "
        "times wins, times an integration fee, plus licensed units times a royalty. Each input gets measured through "
        "design-partner conversations. Year one is audit billings: ten audits would bring in USD 40,000. That is an assumption."
    ))


def build_slide_12(prs: Presentation):
    """Slide 13 / 15: Spacious Execution Roadmap & Path to Real Silicon."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 13, 15, "Execution Roadmap · Path to Real Silicon", ["PLAN"],
        "Execution Roadmap & Path to Real Silicon",
        "This round funds the path to real silicon across four gated tracks. EML Certify runs alongside as our self-funding commercial wedge, and we stop any line that fails its exit gate.",
        "Sources: INVESTOR_DECK.md · EXECUTIVE_SUMMARY_AND_VC_PREREAD.md"
    )

    # Top: 4 Funded-by-this-ask track cards (spacious!)
    add_textbox(s, 0.50, 1.54, 12.33, 0.24, "FOUR GATED SILICON TRACKS FUNDED BY THIS ASK (PLAN)",
                size=9.0, color=C_ACCENT, bold=True)
    tracks = [
        ("1 · First Fabricated CMOS", C_TEAL,
         "Tiny Tapeout SKY130 2×4 Log8 package, then separate paired Log8/INT8 die.",
         "Gate: Official precheck pass; measured bench pJ/dot Log8 vs INT8 on same die."),
        ("2 · Retire Equal-Quality Risk", C_BLUE,
         "Held-out, pre-registered 7B+ validation, Log8-aware QAT & full-block RTL closure.",
         "Gate: center8+k2 95% upper bound < +0.02 and partner budget on held-out data."),
        ("3 · F2 Board Energy & Batching", C_GOOD,
         "Sustained-decode board J/token on Combo 1 image; wire B=2 then B=4 weight sharing.",
         "Gate: Global signoff PASS, scoped R1 clean (done), vendor reset review, real J/tok."),
        ("4 · R2 MPW Test Chip", C_WARN,
         "64×4 tile, pipelined v2 drain, real foundry SRAM macros.",
         "Gate: Measured block energy/dot at equal math → basis for IP licence or fabless chip."),
    ]
    for idx, (title, clr, what, gate) in enumerate(tracks):
        tx = 0.50 + idx * 3.12
        add_rect(s, tx, 1.84, 2.97, 2.28, fill=C_PANEL, line=clr, line_pt=1.15)
        add_rect(s, tx, 1.84, 2.97, 0.05, fill=clr, line=None, rounded=False)
        add_textbox(s, tx + 0.12, 1.96, 2.73, 0.28, title, size=10.2, color=clr, bold=True)
        add_textbox(s, tx + 0.12, 2.28, 2.73, 0.78, what, size=9.0, color=C_INK, line_spacing=1.2)
        add_line(s, tx + 0.12, 3.12, tx + 2.85, 3.12, color=C_LINE, width_pt=0.6, dash=True)
        add_textbox(s, tx + 0.12, 3.20, 2.73, 0.84, gate, size=8.6, color=C_MUTED, line_spacing=1.18)

    # Middle: 5-window horizontal roadmap
    add_textbox(s, 0.50, 4.30, 12.33, 0.24, "36-MONTH EXECUTION WINDOWS",
                size=9.0, color=C_MUTED, bold=True)
    windows = [
        ("NEXT", "Combo 1 F2 done (22 Dec). Route R2 v2 drain w/ SRAM. Official TT hardening.", C_GOOD),
        ("0–6 MO", "Tiny Tapeout shuttle push. Held-out 7B+ & Log8 QAT. F2 B=2 build.", C_CYAN),
        ("6–12 MO", "Paired Log8/INT8 SKY130 bench power. Sustained F2 J/tok. F2 B=4.", C_ACCENT),
        ("12–24 MO", "R2 MPW test chip (64×4 tile, pipelined drain, real SRAM macros).", C_WARN),
        ("24–36 MO", "IP licence or fabless product — decided by MPW partner-workload data.", C_VIOLET),
    ]
    wy = 4.60
    for idx, (win, desc, clr) in enumerate(windows):
        wx = 0.50 + idx * 2.50
        add_rect(s, wx, wy, 2.34, 1.38, fill=C_PANEL2, line=C_LINE, line_pt=0.85)
        add_textbox(s, wx + 0.12, wy + 0.10, 2.10, 0.24, win, size=9.4, color=clr, bold=True, font=FONT_MONO)
        add_textbox(s, wx + 0.12, wy + 0.38, 2.10, 0.90, desc, size=8.6, color=C_INK, line_spacing=1.18)
        if idx < 4:
            add_arrow(s, wx + 2.34, wy + 0.69, wx + 2.50, wy + 0.69, color=C_MUTED, width_pt=1.3)

    # Parallel self-funding Certify band
    add_rect(s, 0.50, 6.20, 12.33, 0.72, fill=C_PANEL, line=C_MUTED, line_pt=0.9, dash=True)
    add_rich_paragraphs(s, 0.66, 6.30, 12.00, 0.52, [[
        ("PARALLEL: ", C_MUTED, True, False, True, 8.8),
        ("EML Certify — 3 deposited scopes → 10 audits → CI gates (gate: paid repeat or CI renewal from ≥2 buyers). Earns early cash & warm design-partner introductions for Tracks 2 and 4.", C_INK, False, False, False, 9.2),
    ]])

    set_notes(s, (
        "Here's the 36-month silicon roadmap. Your capital funds four gated tracks: first fabricated CMOS on Tiny Tapeout "
        "followed by a paired Log8-versus-INT8 die; held-out 7B-plus validation and Log8-aware QAT; sustained board energy and "
        "batching on F2; and an R2 MPW test chip with real SRAM macros. EML Certify runs in parallel as our self-funding wedge."
    ))


def build_slide_14_ask_founder(prs: Presentation):
    """Slide 14 / 15: The Ask & Compact About the Founder section."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 14, 15, "The Ask & About the Founder", ["PLAN"],
        "The Ask & About the Founder",
        "Fund the path to real silicon, released tranche by tranche as each engineering gate passes.",
        "Sources: EXECUTIVE_SUMMARY_AND_VC_PREREAD.md · VC_DILIGENCE_QA_AND_STORYLINE.md"
    )

    # Left column (6.55 in): The Ask + Decision card
    add_rect(s, 0.50, 1.58, 6.55, 3.42, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 0.66, 1.66, 6.20, 0.24, "TRANCHE-GATED ASK · ANTLER INDIA PRE-SEED (18-MONTH BASE PLAN)",
                size=9.0, color=C_ACCENT, bold=True)
    add_table(
        s, 0.64, 1.98, 6.27, 2.86,
        ["Ask Component", "Status & Governance"],
        [
            ["Amount, runway & hires", "INR 4 Cr (~$425K–$470K) for 11% from Antler India. Base plan $398,028 incl. 15% contingency: 18 months, me + replication/RTL engineer (month 2) + physical-silicon/verification engineer (month 4)"],
            ["Vendor quotes", "Published rates ledgered 22 Dec 2026: ChipFoundry $14,950/tapeout · F2 $1.980/h · r7i $1.0584/h · p5 $55.04/h. Tiny Tapeout and Europractice/Muse formal quotes requested. None signed yet"],
            ["Contingency & stop date", "15% ($51,917) held centrally · tranches gated at months 6 and 12 · stop date month 18, with a 2.7–7.1 month bridge reserve"],
            ["Fixed stop triggers", ("No held-out 7B/8B config under +0.02 at 95% by month 6 → R2 MPW frozen · same-die Log8 ≥ INT8 pJ/dot → no R2 energy tapeout · Certify < 2 calls / 20 contacts by day 21", C_WARN, True)],
        ],
        col_widths=[1.88, 4.39],
        font_size=7.9, header_size=8.0
    )

    add_rect(s, 0.50, 5.18, 6.55, 1.76, fill=C_PANEL, line=C_CYAN, line_pt=1.5)
    add_rect(s, 0.50, 5.18, 0.08, 1.76, fill=C_CYAN, line=None, rounded=False)
    add_textbox(s, 0.72, 5.30, 6.15, 0.24, "DECISION WE ASK FOR", size=9.2, color=C_ACCENT, bold=True)
    add_textbox(s, 0.72, 5.58, 6.15, 0.72,
                "Fund the path to real silicon, released tranche by tranche as each gate passes.",
                size=16, color=C_INK, bold=True, line_spacing=1.2)
    add_textbox(s, 0.72, 6.40, 6.15, 0.42,
                "Every milestone is paired with an explicit falsification gate and public evidence ledger.",
                size=9.2, color=C_MUTED)

    # Right column (5.58 in): Compact About the Founder section
    fx, fy, fw, fh = 7.25, 1.58, 5.58, 5.36
    add_rect(s, fx, fy, fw, fh, fill=C_PANEL, line=C_GOOD, line_pt=1.2)
    add_rect(s, fx, fy, fw, 0.05, fill=C_GOOD, line=None, rounded=False)
    add_textbox(s, fx + 0.20, fy + 0.16, fw - 0.40, 0.24, "ABOUT THE FOUNDER",
                size=9.2, color=C_GOOD, bold=True, font=FONT_MONO)

    # Name & role header
    add_textbox(s, fx + 0.20, fy + 0.46, fw - 0.40, 0.36, "Sachmeet Singh Bhatia",
                size=20, color=C_INK, bold=True)
    add_textbox(s, fx + 0.20, fy + 0.84, fw - 0.40, 0.26, "Founder & Technical Architect · Kartar AI Labs · IIT Roorkee",
                size=10.2, color=C_ACCENT, bold=True)
    add_line(s, fx + 0.20, fy + 1.18, fx + fw - 0.20, fy + 1.18, color=C_LINE, width_pt=0.75)

    # Factual stack & execution proof bullets
    add_rich_paragraphs(s, fx + 0.20, fy + 1.30, fw - 0.40, 2.75, [
        [("Full-stack builder across all 5 layers: ", C_INK, True),
         ("directed the entire ExperimentEML chain end-to-end — Lean 4 formal proofs, Log8 attention fix, AWS F2 VU47P RTL/CDC closure, SKY130 P&R, and R2 ASIC modeling.", C_MUTED)],
        [("Execution velocity: ", C_INK, True),
         ("198 commits since 19 April 2026 (143 in December alone), taking AWS F2 from failing timing to a 0-R1-CDC physical board run in one week.", C_MUTED)],
        [("AI-accelerated engineering under strict review: ", C_INK, True),
         ("sole human author orchestrating parallel Claude and Codex branches with fail-closed tests, public errata (E-001–E-006) and hard kill-tests.", C_MUTED)],
        [("Bus-factor plan: ", C_INK, True),
         ("first hire is an independent replication engineer to rebuild pinned milestones directly from our runbooks.", C_MUTED)],
    ], default_size=9.2, line_spacing=1.2, space_after=7)

    # Contact & artifacts box inside founder panel
    add_rect(s, fx + 0.20, fy + 4.24, fw - 0.40, 0.92, fill=C_PANEL2, line=C_LINE, line_pt=0.75)
    add_rich_paragraphs(s, fx + 0.32, fy + 4.34, fw - 0.64, 0.74, [
        [("Contact: ", C_MUTED, True, False, False, 9.2), ("sachmeet@kartar.ai", C_ACCENT, True, False, True, 9.5)],
        [("Diligence pack: ", C_MUTED, True, False, False, 8.8),
         ("16-page technical paper · VC Q&A · public TRUST_BOUNDARY.md & ERRATA.md", C_INK, False, False, False, 8.6)],
    ], space_after=4)

    set_notes(s, (
        "Here is our ask and who is building this. We release each tranche only when its engineering gate passes, "
        "and I'll bring exact vendor quotes for the shuttle, MPW and compute budget to the next meeting. "
        "I'm Sachmeet Singh Bhatia, founder of Kartar AI Labs. I directed every layer of this stack — Lean proofs, "
        "model accuracy, physical AWS F2 hardware, SKY130 layout and R2 modeling — using AI coding agents under "
        "strict fail-closed verification and kill-tests. The first hire is an independent engineer to replicate our pinned runs."
    ))


def build_slide_13(prs: Presentation):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(
        s, 15, 15, "Appendix · Verified Metrics & Source Ledger", ["PHYS", "ROUTED", "LEAN", "CPU", "VCD", "MODEL", "PNR"],
        "Appendix · Verified Metrics & Source Ledger",
        "Every number, its operating conditions, its evidence grade and its repository source report.",
        "Verified by docs/paper/verify_log8_paper_numbers.py · 0 unmatched numbers"
    )

    # Left: Compact verified ledger (12 rows)
    add_table(
        s, 0.50, 1.52, 7.65, 4.74,
        ["Area", "Verified Metric & Conditions", "Grade"],
        [
            ["F2 Board", "3/3 reloads, status 0x2f, tokens 692 151649, 96,672,352 beats (32 ports)", "PHYS"],
            ["F2 Latency", "244.411 ms vs 52.277 ms RTX 4090 (B=1, 4.68×; Dec 21 Base 1: 237.985 ms)", "PHYS"],
            ["F2 Signoff", "0 DSPs · 236,992 LUTs (18.18%) · 10 W avg Vccint · core +0.848 ns · r1_scope 0/0/0 · shell FAIL (26/35/883)", "ROUTED"],
            ["Lean 4", "167 modules · 5,262 decls · 4,793 thms · 0 violations · 13/13 bilinear (335→197)", "LEAN"],
            ["Projections", "Log8−INT8 Q14: DeepSeek −0.05370 · SmolLM2 −0.04875 · Pythia −0.02374", "CPU"],
            ["Full Block Q20", "c8+k2 vs BF16: +0.019492 / +0.076487 / +0.030920 (INT8: +0.137449 / +0.136272 / +0.159764)", "CPU"],
            ["Next Tokens", "Of 8,192 (BF16/Log8/INT8): DS 2556/2556–2561/2443 · Py 3216/3227/3068 · Sm 3607/3562/3486", "CPU"],
            ["R2 v2 Energy", "B=4: 18.0703 mJ/tok (−45.46% vs BF16, +0.85% vs INT8) · B=1: −47.50% / −1.80%", "VCD→MOD"],
            ["R2 Drain (k2)", "Idle 2.411222→0.325366 mJ/tok (−86.51%) · 1.763→7.794 tok/s · 138 ICGs · 28,672 QK", "VCD/RTL"],
            ["Fabric (v1)", "70B 8-chip: 27.45 tok/s, 844.50 mJ/tok (−45.29% vs BF16, −1.60% vs INT8*) · V3 ≥10 chips", "MODEL"],
            ["Sharding", "18,432 DeepSeek L14 outputs at TP 2, 4, 8 · 0 differing bits (Q10 SW)", "BITEXACT"],
            ["SKY130", "0 local LVS/DRC · ss +12.5320 ns @ 25 MHz (40 ns) · 2,084 clocks, 0 diff bits", "PNR/RTL"],
        ],
        col_widths=[1.08, 5.79, 0.78],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER],
        font_size=7.6, header_size=7.6, mono_cols=(2,)
    )

    # Right top: Evidence grade matrix
    add_rect(s, 8.32, 1.52, 4.51, 3.60, fill=C_PANEL, line=C_LINE)
    add_textbox(s, 8.44, 1.58, 4.25, 0.22, "EVIDENCE GRADE MATRIX", size=8.4, color=C_ACCENT, bold=True)
    add_table(
        s, 8.42, 1.84, 4.31, 3.18,
        ["Claim", "Grade"],
        [
            ["F2 tokens, beats, latency, Vccint", ("PHYS", C_GOOD, True)],
            ["F2 timing, LUTs, DSPs, signoff", ("ROUTED", C_LIME, True)],
            ["EML library, bilinear kernels", ("LEAN", C_VIOLET, True)],
            ["Log8 PE, layer & logit hashes", ("RTL", C_CYAN, True)],
            ["Projection / full-block NLL & counts", ("CPU", C_BLUE, True)],
            ["R2 cluster area & issue mW", ("VCD", C_WARN, True)],
            ["R2 mJ/tok & 70B/671B fabric", ("VCD / MODEL", C_ORANGE, True)],
            ["Q10 distributed sharding", ("BITEXACT", C_PINK, True)],
            ["SKY130 LVS, DRC, slack", ("PNR", C_TEAL, True)],
        ],
        col_widths=[3.15, 1.16],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.CENTER],
        font_size=7.8, header_size=7.6, mono_cols=(1,)
    )

    # Bottom red NEVER CLAIMED bar
    add_callout(s, 0.50, 6.34, 12.33, 0.68, C_BAD, "", [[
        ("NEVER CLAIMED: ", C_BAD, True, False, True, 8.8),
        ("fabricated chip · measured board energy per token · any model > 1.5B tested · measured multi-chip system · equal quality at 95% bound · revenue · bug-detection recall · novelty of key centering (lit check pending).", C_INK, False, False, False, 8.6),
    ]])

    set_notes(s, (
        "If you want to check any number, the report is in the source ledger. The grade is next to it, and so is the "
        "condition: batch size, model order, Q20, the INT8 proxy for FP8, and k2 alone for the drain. And here is what "
        "we've never claimed: no fabricated chip yet, no board energy per token yet, nothing above 1.5 billion parameters "
        "yet. Those are exactly the gates this round funds."
    ))


def main():
    global CHARTS_DIR
    if len(sys.argv) >= 3 and sys.argv[1] == "--charts-only":
        out_dir = Path(sys.argv[2])
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, fn in [
            ("slide2_bytes", chart_slide2_bytes),
            ("slide4_ci", chart_slide4_ci),
            ("slide5_latency", chart_slide5_latency),
            ("slide6_drain", chart_slide6_drain),
            ("slide7_fabric", chart_slide7_fabric),
            ("slide11_structure", chart_slide11_structure),
        ]:
            (out_dir / f"{name}.png").write_bytes(fn().getvalue())
        print(f"Rendered 6 charts to {out_dir}")
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "--charts-dir":
        CHARTS_DIR = Path(sys.argv[2])

    prs = Presentation()
    prs.slide_width = Inches(W_IN)
    prs.slide_height = Inches(H_IN)

    build_slide_0_title(prs)
    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)
    build_slide_4(prs)
    build_slide_5(prs)
    build_slide_6(prs)
    build_slide_7(prs)
    build_slide_8(prs)
    build_slide_9(prs)
    build_slide_10(prs)
    build_slide_11(prs)
    build_slide_12(prs)
    build_slide_14_ask_founder(prs)
    build_slide_13(prs)

    prs.save(str(OUT_PPTX))
    print(f"Wrote {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
