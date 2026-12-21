"""Plot actual standard-cell footprints from the tile's OpenROAD global.def."""
import argparse
from collections import Counter
from pathlib import Path
import re

from PIL import Image, ImageDraw, ImageFont


def render(folder, output):
    lef = (folder / "NangateOpenCellLibrary.macro.mod.lef").read_text()
    sizes = {name: (float(w), float(h)) for name, w, h in re.findall(
        r"^MACRO (\S+).*?^  SIZE ([\d.]+) BY ([\d.]+)", lef, re.M | re.S)}
    data = (folder / "global.def").read_text()
    units = int(re.search(r"UNITS DISTANCE MICRONS (\d+)", data)[1])
    side, height = map(int, re.search(r"DIEAREA \( 0 0 \) \( (\d+) (\d+) \)", data).groups())
    assert side == height
    cells = re.findall(r"^    - \S+ (\S+) \+ (?:SOURCE \w+ \+ )?PLACED \( (\d+) (\d+) \) (\w+) ;", data, re.M)
    assert len(cells) == int(re.search(r"^COMPONENTS (\d+)", data, re.M)[1])
    colors = {"Registers": "#ffc766", "Multiplexers": "#3cdbbc",
              "Clock buffers": "#fd8190", "Other logic": "#699ac7"}
    counts = Counter()
    size = 1600
    scale = size / side
    image = Image.new("RGB", (2420, 1760), "#0d192a")
    draw = ImageDraw.Draw(image)
    draw.rectangle((79, 79, 1681, 1681), fill="#081320", outline="#43556c", width=2)
    for cell, x, y, orient in cells:
        assert orient in {"N", "S", "FN", "FS"}
        w, h = sizes[cell]
        group = ("Registers" if cell.startswith("DFF") else "Multiplexers" if cell.startswith("MUX")
                 else "Clock buffers" if cell.startswith("CLKBUF") else "Other logic")
        counts[group] += 1
        left = 80 + scale * int(x)
        bottom = 1680 - scale * int(y)
        draw.rectangle((left, bottom - scale*h*units, left + scale*w*units-1, bottom-1),
                       fill=colors[group])
    def label(y, text, pixels, color="#eef4fa", bold=False, x=1760):
        font = ImageFont.truetype("LiberationSans-" + ("Bold" if bold else "Regular") + ".ttf", pixels)
        draw.text((x, y), text, font=font, fill=color)
    label(106, "R1   /   NANGATE45", 34, "#3cdbbc", True)
    label(201, "Compute tile", 80, bold=True)
    label(324, "Runtime format selection", 43)
    label(389, "OpenROAD global route", 43)
    label(550, f"{len(cells):,}", 94, bold=True)
    label(675, "placed cells", 40, "#9ab3cc")
    for i, (group, color) in enumerate(colors.items()):
        y = 820 + 95*i
        draw.rectangle((1760, y+8, 1796, y+44), fill=color)
        label(y, group, 39, x=1820)
        label(y, f"{counts[group]:,}", 39, bold=True, x=2200)
    label(1290, f"Die width   {side / units:.3f} µm", 41)
    length = round(50 * units * scale)
    draw.rectangle((1760, 1410, 1760+length, 1417), fill="#eef4fa")
    label(1444, "50 µm", 37)
    label(1596, "Cell footprints only", 39, "#9ab3cc")
    image.save(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(args.folder, args.output)
