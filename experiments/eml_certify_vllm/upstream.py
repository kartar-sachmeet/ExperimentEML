"""Pinned upstream sources: citations and text extraction. Nothing here imports vLLM."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor"
MANIFEST = json.loads((VENDOR / "MANIFEST.json").read_text())
SHA = MANIFEST["sha"]


def text(rel):
    return (VENDOR / rel).read_text()


def blob_hash(rel):
    data = (VENDOR / rel).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def line_of(rel, needle, after=None):
    """1-based line of the only (or first after `after`) occurrence of `needle`."""
    src = text(rel)
    start = src.index(after) if after else 0
    at = src.index(needle, start)
    if after is None and src.count(needle) != 1:
        raise ValueError(f"{needle!r} is ambiguous in {rel}")
    return src.count("\n", 0, at) + 1


def cite(rel, needle, last=None, after=None):
    """'path:first-last' located by content, so a citation cannot drift from the pinned text."""
    first = line_of(rel, needle, after)
    if last is None:
        return f"{rel}:{first}"
    return f"{rel}:{first}-{line_of(rel, last, after=needle)}"


def c_block(rel, needle, semicolon=False):
    """Literal C++ definition starting at `needle`, through its matching closing brace."""
    src = text(rel)
    if src.count(needle) != 1:
        raise ValueError(f"{needle!r} occurs {src.count(needle)} times in {rel}")
    start = src.index(needle)
    depth, i = 0, src.index("{", start)
    while True:
        depth += {"{": 1, "}": -1}.get(src[i], 0)
        i += 1
        if depth == 0:
            break
    line = src.count("\n", 0, start) + 1
    return f'#line {line} "{rel}"\n{src[start:i]}{";" if semicolon else ""}\n'


def c_lines(rel, first, last, after=None):
    """Literal lines from the one containing `first` through the one containing `last`."""
    a = line_of(rel, first, after)
    b = line_of(rel, last, after=first)
    return f'#line {a} "{rel}"\n' + "\n".join(text(rel).splitlines()[a - 1:b]) + "\n"
