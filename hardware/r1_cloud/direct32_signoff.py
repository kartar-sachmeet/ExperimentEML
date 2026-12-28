"""Run a fresh, read-only Vivado Direct32 audit. Exit zero only for complete evidence."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess

MASTER = "WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR/"
NATIVE = "WRAPPER/CL/CL_HBM/HBM_PRESENT_EQ_1.native_r1"
MEM = "/fifo/gnuram_async_fifo.xpm_fifo_base_inst/gen_sdpram.xpm_memory_base_inst/"
CHANNELS = {MASTER + name: spec for name, spec in {
    "commands": (65, 4), "replies": (32, 10), "ar": (45, 10), "aw": (45, 10),
    "w": (577, 10), "r": (515, 4), "b": (2, 4),
}.items()}
for port in range(32):
    CHANNELS[f"{NATIVE}[{port}].ar_fifo"] = (38, 10)
    CHANNELS[f"{NATIVE}[{port}].r_fifo"] = (259, 2.222)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value):
    n = float(value)
    require(math.isfinite(n), "nonfinite measurement")
    return n


def exceptions(report, ignored):
    # Vivado positions change across builds. Match the pin-through-pin
    # LUTRAM rows by requirement and destination width, then join by ID.
    expected = Counter(CHANNELS.values())
    ids = {}
    for pos, delay, count in re.findall(
            r"^(\d+) +Max Delay Datapath Only +max_dpo=([\d.]+) +- +\d+ pins +\d+ pins +(\d+) +",
            report, re.M):
        spec = int(count), number(delay)
        if spec in expected:
            require(pos not in ids, "duplicate DPO position")
            ids[pos] = spec
    require(Counter(ids.values()) == expected, "expected 71 scoped payload DPO rows")
    require("Exceptions Report" in ignored and "Status" in ignored, "invalid ignored report")
    return len(ids.keys() & set(re.findall(r"^(\d+) +", ignored, re.M)))


def payload(rows, cdc):
    pairs = Counter(re.findall(
        r"^ *\d+ +CDC-15 +.*?Max Delay Datapath Only +(\S+) +(\S+) *$", cdc, re.M))
    bits, launches = set(), set()
    worst = math.inf
    negative = 0
    for row in rows.splitlines():
        a, b, delay, req, slack = row.split("\t")
        scope, end = b.split(MEM)
        width, budget = CHANNELS[scope]
        bit = int(re.search(r"doutb_reg_reg\[(\d+)\]/D$", end)[1])
        require(bit < width and (scope, bit) not in bits, f"invalid or duplicate endpoint {b}")
        require(a.startswith(scope + MEM) and a.endswith("/CLK") and a not in launches
                and pairs[a, b] == 1, f"unmatched DPO launch {a} -> {b}")
        bits.add((scope, bit))
        launches.add(a)
        require(number(delay) >= 0 and number(req) == budget, f"invalid delay or budget {b}")
        slack = number(slack)
        negative += slack < 0
        worst = min(worst, slack)
    require(len(bits) == 10785, f"incomplete payload: {len(bits)}")
    return {"endpoints": len(bits), "negative": negative, "worst_ns": worst}


def critical(report):
    counts = Counter()
    for code, severity, count in re.findall(r"^(CDC-\d+) +(\w+) +(\d+) ", report, re.M):
        counts[code, severity] += int(count)
    details = Counter(re.findall(r"^ *\d+ +(CDC-\d+) +(\w+) ", report, re.M))
    require(counts and counts == details and sum(counts.values()) >= 10785,
            "incomplete CDC summary/details")
    return sum(n for (_, severity), n in counts.items() if severity == "Critical")


def clocks(report):
    result = {}
    for category in ("no_clock", "constant_clock", "unconstrained_internal_endpoints"):
        values = re.findall(rf"^\d+\. checking {category} \((\d+)\)", report, re.M)
        require(len(values) == 2 and values[0] == values[1], f"incomplete {category}")
        result[category] = int(values[0])
    excluded = re.findall(r"There (?:are|is) (\d+) pins? that (?:are|is) not constrained "
                          r"for maximum delay due to constant clock", report)
    result["constant_exclusions"] = sum(map(int, excluded))
    return result


# The pinned overlay owns the replaced master and injected HBM logic.
# Keep the stock AXI slices, converter and HBM wrapper on the shell side.
HBM = "WRAPPER/CL/CL_HBM/HBM_PRESENT_EQ_1."
STOCK = tuple(HBM + name + "/" for name in (
    "AXI3_REG_SLC_HBM_1", "AXI3_REG_SLC_HBM_2", "AXI_CONVERTER_AXI4_AXI3", "HBM_WRAPPER_I"))


def r1_pin(pin):
    return pin.startswith(MASTER) or (pin.startswith(HBM) and not pin.startswith(STOCK))


def scopes(cdc, timing, checks):
    # Count each detail once, including crossings launched *from* R1.
    # Report redactions separately so shell attribution remains auditable.
    r1, shell, hidden = ({"clock": {}} for _ in range(3))

    def split(key, rows, total):
        require(len(rows) == total and all("/" in p for row in rows for p in row),
                f"incomplete {key} pin details")
        owned = sum(any(map(r1_pin, row)) for row in rows)
        opaque = sum(all(p.startswith("<hidden>/") for p in row) for row in rows)
        for result, count in zip((r1, shell, hidden), (owned, total - owned, opaque)):
            target = result if key == "critical_cdc" else result["clock"]
            target[key] = count

    paths = [line.split()[-2:] for line in cdc.splitlines()
             if re.match(r"^ *\d+ +CDC-\d+ +Critical ", line)]
    split("critical_cdc", paths, checks["critical_cdc"])
    # check_timing repeats headings in the index. Only the last section
    # contains one pin per line. Root-clock prose is not an endpoint.
    sections = re.split(r"^\d+\. checking (\w+) \(\d+\).*?$", timing, flags=re.M)
    bodies = dict(zip(sections[1::2], sections[2::2]))
    for key in ("no_clock", "constant_clock", "unconstrained_internal_endpoints"):
        pins = re.findall(r"^[ \t]*(\S+/\S+)[ \t]*$", bodies[key], re.M)
        split(key, [(p,) for p in pins], checks["clock"][key])
    return {"r1_scope": r1, "aws_shell_scope": shell, "fully_hidden_in_shell": hidden}


def reqp(report, targeted):
    require("Report DRC" in report and re.search(r"Design State +: Fully Routed", report),
            "missing routed DRC")
    details = re.findall(r"^REQP-1773#(\d+) ", report, re.M)
    summary = re.findall(r"^\| REQP-1773 +\|[^|]+\|[^|]+\| +(\d+) +\|", report, re.M)
    count = int(targeted)
    require(count == len(details) == len(set(details)) and
            (summary == [str(count)] or not count and not summary),
            "inconsistent REQP-1773 reports")
    return count


def ram(report):
    lines = report.splitlines()
    if lines == ["narrow\t0\twide\t618"]:
        return {"wide": 618}
    # B=2 duplicates the executor. Each context must own a complete wide (618 BRAM) or ultra (78 URAM) scratch.
    if lines == ["contexts\t2\tnarrow\t0\twide\t618\t618"]:
        return {"wide": [618, 618]}
    if lines == ["contexts\t2\tnarrow\t0\tultra\t78\t78"]:
        return {"ultra": [78, 78]}
    if lines == ["contexts\t4\tnarrow\t0\tultra\t78\t78\t78\t78"]:
        return {"ultra": [78, 78, 78, 78]}
    require(lines[0] == "narrow\t640\twide\t0" and lines[-1] == "complete\t270",
            "unexpected or incomplete scratch mapping")
    lut, seen = {}, set()
    split = 0
    for line in lines[1:-1]:
        kind, name, *data = line.split("\t")
        if kind == "lut":
            require(name not in lut and len(data) == 6 and all(data)
                    and re.fullmatch("[0-9A-F]{8}", data[0]), "invalid LUT5")
            lut[name] = data
        else:
            require(kind == "wea" and name not in seen and len(data) == 4, "invalid WEA")
            seen.add(name)
            require(all(lut[c] == lut[data[0]] for c in data), f"unequal WEA {name}")
            split += len(set(data)) > 1
    require(len(seen) == 640 and len(lut) == 270, "incomplete LUT or RAM inventory")
    return {"narrow": len(seen), "split": split}


def physical(read, variant="direct32"):
    route = read("route.rpt")
    def nets(key):
        return int(re.search(rf"# of {key} nets\.+ : +(\d+)", route)[1])
    require(nets("routable") == nets("fully routed") > 0 and
            re.search(r"# of nets with routing errors\.+ : +0 :", route), "incomplete route")
    summary = re.search(r"^ +WNS\(ns\).*WPWS\(ns\).*\n[- ]+\n([^\n]+)",
                        read("timing.rpt"), re.M)[1].split()
    require(len(summary) == 12 and all(number(summary[i]) >= 0 and int(summary[i+2]) == 0
                                      and int(summary[i+3]) > 0 for i in (0, 4, 8)),
            "setup, hold or pulse width failure")
    skew = re.findall(r"^ +(?:Fast|Slow) +\S+ +\S+ +(\S+) *$", read("bus_skew.rpt"), re.M)
    require(len(skew) >= 142 and min(map(number, skew)) >= 0, "missing or negative bus skew")
    require(read("complete").strip() == variant, "incomplete Tcl audit")
    return True


def log8_v2_inventory(read):
    row = re.fullmatch(r"pairs\t(\d+)\tvectors\t(\d+)", read("log8_v2.tsv").rstrip("\n"))
    require(row, "invalid Log8 v2 inventory")
    dsps = re.findall(r"^R1_DSPs (.*)$", read("core.txt"), re.M)
    require(len(dsps) == 1 and dsps[0].isdigit(), "invalid R1 DSP count")
    return {"pairs": int(row[1]), "vectors": int(row[2]), "R1_DSPs": int(dsps[0])}


def audit(directory, variant="direct32"):
    errors, checks = [], {}

    @lru_cache(maxsize=2)
    def read(name):
        return (directory / name).read_text()

    def check(key, measure, passes=lambda v: v == 0):
        try:
            value = measure()
            checks[key] = value
            if not passes(value):
                errors.append(key)
        except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            errors.append(f"{key}: {exc}")

    check("overridden_dpo", lambda: exceptions(read("exceptions.rpt"), read("ignored.rpt")))
    check("payload", lambda: payload(read("payload.tsv"), read("cdc.rpt")), lambda v: not v["negative"])
    check("critical_cdc", lambda: critical(read("cdc.rpt")))
    check("clock", lambda: clocks(read("check.rpt")), lambda v: not any(v.values()))
    breakdown = {}
    if "critical_cdc" in checks and "clock" in checks:
        try:
            breakdown = scopes(read("cdc.rpt"), read("check.rpt"), checks)
        except (KeyError, ValueError) as exc:
            errors.append(f"scope: {exc}")
    check("REQP-1773", lambda: reqp(read("drc.rpt"), read("reqp.txt")))
    b2 = variant == "direct32_log8_v2_b2"
    b4 = variant == "direct32_log8_v2_b4"
    check("scratch", lambda: ram(read("ram.tsv")), lambda v: not v.get("split") and
          (variant == "direct32" or
           (v == {"ultra": [78, 78, 78, 78]} if b4 else
            (v in ({"wide": [618, 618]}, {"ultra": [78, 78]}) if b2 else v == {"wide": 618}))))
    if variant in ("direct32_log8_v2", "direct32_log8_v2_b2", "direct32_log8_v2_b4"):
        check("log8_v2", lambda: log8_v2_inventory(read),
              lambda v: v == {"pairs": 64 if b4 else (32 if b2 else 16),
                              "vectors": 4 if b4 else (2 if b2 else 1), "R1_DSPs": 0})
    check("physical", lambda: physical(read, variant), bool)
    return {"verdict": "FAIL" if errors else "PASS", "checks": checks, "errors": errors, **breakdown}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--variant", choices=("direct32", "direct32_log8", "direct32_log8_v2",
                                              "direct32_log8_v2_b2", "direct32_log8_v2_b4"), default="direct32")
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    verdict = out / "verdict.json"
    verdict.write_text('{"verdict":"FAIL","errors":["audit interrupted"]}\n')
    error = None
    digest = None
    try:
        with args.checkpoint.open("rb") as f:
            sha = hashlib.sha256()
            for chunk in iter(lambda: f.read(1 << 20), b""):
                sha.update(chunk)
            digest = sha.hexdigest()
        subprocess.run(["vivado", "-mode", "batch", "-source", Path(__file__).resolve().with_name("signoff.tcl"),
                        "-tclargs", args.checkpoint.resolve(), out, "hbm32", "direct32", args.variant], cwd=out, check=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        error = str(exc)
    result = audit(out, args.variant)
    result["variant"] = args.variant
    result["checkpoint_sha256"] = digest
    if error:
        result["errors"].append(error)
        result["verdict"] = "FAIL"
    data = json.dumps(result, indent=2, allow_nan=False)
    verdict.write_text(data + "\n")
    print(data)
    return int(result["verdict"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
