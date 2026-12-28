"""Render true cell footprints from routed DEF and both LEFs, as in R1."""

import math
import os
import re
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PLATFORM = Path(
    os.getenv("PLATFORM", "~/.local/share/r1-array/20261219-eco3")
).expanduser()
MACROS = Path(os.getenv("MACROS", "/tmp/r2-sram-macros"))
RAM = "fakeram45_512x64"


def render(path, output):
    lef = (PLATFORM / "NangateOpenCellLibrary.macro.mod.lef").read_text()
    lef += "\n" + (MACROS / f"{RAM}.lef").read_text()
    sizes = {
        name: (float(w), float(h))
        for name, w, h in re.findall(
            r"^MACRO (\S+).*?^  SIZE ([\d.]+) BY ([\d.]+)",
            lef,
            re.MULTILINE | re.DOTALL,
        )
    }
    with path.open() as f:
        header = []
        for line in f:
            if line.startswith("END COMPONENTS"):
                break
            header.append(line)
    data = "".join(header)
    units = int(re.search(r"UNITS DISTANCE MICRONS (\d+)", data)[1])
    side, height = map(
        int, re.search(r"DIEAREA \( 0 0 \) \( (\d+) (\d+) \)", data).groups()
    )
    cells = re.findall(
        r"^    - (\S+) (\S+) \+ (?:SOURCE \w+ \+ )?(?:FIXED|PLACED) \( (\d+) (\d+) \) (\w+)",
        data,
        re.MULTILINE,
    )
    assert side == height and len(cells) == int(
        re.search(r"^COMPONENTS (\d+)", data, re.MULTILINE)[1]
    )
    counts = Counter()
    macros = []
    colors = {
        "Logic": "#6ba3b9",
        "Flip-flops": "#ffbd66",
        "Clock gates": "#fe6972",
        "SRAM bank 0": "#146357",
        "SRAM bank 1": "#344894",
    }
    size = 1800
    image = Image.new("RGB", (2710, 1960), "#101f30")
    draw = ImageDraw.Draw(image)
    draw.rectangle((80, 80, 1880, 1880), fill="#061421", outline="#6ba3b9", width=2)

    def label(x, y, text, pixels, color="#f5f8fa", bold=False, anchor="lt"):
        font = ImageFont.truetype(
            "LiberationSans-" + ("Bold" if bold else "Regular") + ".ttf", pixels
        )
        draw.text((x, y), text, font=font, fill=color, anchor=anchor)

    for inst, cell, x, y, orient in cells:
        assert orient in {"N", "S", "FN", "FS"}
        w, h = sizes[cell]
        counts[cell] += 1
        group = "Logic"
        if cell.startswith("DFF"):
            group = "Flip-flops"
        if cell.startswith("CLKGATE"):
            group = "Clock gates"
        if cell == RAM:
            b, i = map(
                int,
                re.search(
                    r"banks\[(\d)\].slices\[(\d)\]", inst.replace("\\", "")
                ).groups(),
            )
            group = f"SRAM bank {b}"
            macros.append(
                {
                    "bank": b,
                    "slice": i,
                    "x_um": int(x) / units,
                    "y_um": int(y) / units,
                    "orientation": orient,
                }
            )
        left = 80 + size * int(x) / side
        bottom = 1880 - size * int(y) / side
        width, height = size * w * units / side, size * h * units / side
        draw.rectangle(
            (left, bottom - height, left + max(0, width - 0.3), bottom - 0.5),
            fill=colors[group],
        )
        if cell == RAM:
            label(
                left + width / 2,
                bottom - height / 2,
                f"B{b}   /   {i}",
                41,
                bold=True,
                anchor="mm",
            )

    label(1970, 112, "R2    /    NANGATE45", 39, "#6ee3cf", True)
    label(1970, 236, "Log8  64 × 4", 93, bold=True)
    label(1970, 373, "Pipelined v2 cluster", 53)
    label(1970, 475, "Cell footprints from routed DEF", 42, "#abc1d2")
    label(1970, 660, "64 KiB", 93, bold=True)
    label(1970, 788, "16 × 512 words × 64 bits", 43)
    for i, (group, color) in enumerate(colors.items()):
        y = 980 + i * 97
        draw.rectangle((1970, y, 2018, y + 48), fill=color)
        label(2060, y + 4, group, 43)
    label(1970, 1560, f"Die width   {side / units:,.0f} µm", 43)
    draw.rectangle((1970, 1705, 1970 + size * 100 * units / side, 1714), fill="#f5f8fa")
    label(1970, 1750, "100 µm", 39)
    image.save(output)
    return {
        "die_mm2": (side / units / 1000) ** 2,
        "cell_area_um2": math.fsum(n * math.prod(sizes[c]) for c, n in counts.items()),
        "macro_area_um2": math.prod(sizes[RAM]),
        "macros": macros,
        "components": len(cells),
        "icg": sum(n for c, n in counts.items() if c.startswith("CLKGATE")),
        "flops": sum(n for c, n in counts.items() if c.startswith("DFF")),
    }


def check_access(path, macros):
    """Check for a same-net M3 route point inside each transformed signal pin."""
    lef = (MACROS / f"{RAM}.lef").read_text()
    rects = {
        pin: tuple(map(float, coords.split()))
        for pin, coords in re.findall(
            r"PIN (\S+)\s+DIRECTION \w+ ;\s+USE SIGNAL ;\s+SHAPE ABUTMENT ;\s+"
            r"PORT\s+LAYER metal3 ;\s+RECT ([\d. ]+) ;",
            lef,
        )
    }
    assert len(rects) == 204
    width = float(re.search(r"SIZE ([\d.]+) BY", lef)[1])
    expected = {}
    for m in macros:
        for pin, (left, bottom, right, top) in rects.items():
            if m["orientation"] == "FN":
                left, right = width - right, width - left
            else:
                assert m["orientation"] == "N"
            x, y = m["x_um"], m["y_um"]
            expected[str(m["bank"]), str(m["slice"]), pin] = (
                x + left,
                y + bottom,
                x + right,
                y + top,
            )
    text = path.read_text()
    units = int(re.search(r"UNITS DISTANCE MICRONS (\d+)", text)[1])
    nets = text.split("\nNETS ")[1].split("END NETS")[0]
    found = set()
    for net in nets.split(";"):
        if ".ram " not in net:
            continue
        pins = re.findall(
            r"banks\[(\d)\].slices\[(\d)\].ram (\S+) ", net.replace("\\", "")
        )
        points = []
        for segment in re.split(r"\b(?:ROUTED|NEW) ", net)[1:]:
            if not segment.startswith("metal3 "):
                continue
            x = y = None
            for a, b in re.findall(r"\( ([*\d]+) ([*\d]+)", segment):
                x = x if a == "*" else int(a)
                y = y if b == "*" else int(b)
                points.append((x, y))
        for key in pins:
            l, b, r, t = [round(u * units) for u in expected[key]]
            if any(l <= x <= r and b <= y <= t for x, y in points):
                found.add(key)
    return {
        "pins": len(expected),
        "inside": len(found),
        "other": sorted(expected.keys() - found),
    }
