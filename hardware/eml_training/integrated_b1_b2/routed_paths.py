"""Extract ranked setup paths from a routed Vivado min_max timing summary."""
import argparse
import hashlib
import json
from pathlib import Path
import re

TOP = "eml_hbm2_b1_b2_trainer_top"
NUMBER = r"(-?\d+(?:\.\d+)?)"


def match(pattern, text, label):
    result = re.search(pattern, text, re.MULTILINE)
    if not result:
        raise ValueError(f"missing or malformed {label}")
    return result


def extract(data, expected_design=TOP):
    text = data.decode("utf-8")

    def header(name):
        return match(r"^\| " + name + r" +: +(.+)$", text, name)[1].strip()

    design = header("Design")
    if design != expected_design:
        raise ValueError(f"expected {expected_design}, got {design}")
    state = header("Design State")
    if state not in ("Routed", "Physopt postRoute"):
        raise ValueError(f"not a routed report: {state}")
    summary = match(r"^ +WNS\(ns\) +TNS\(ns\).*\n[ -]+\n +(.+)", text,
                    "design timing summary")[1].split()
    if len(summary) < 8:
        raise ValueError("incomplete design timing summary")
    wns, tns, whs, ths = map(float, (summary[0], summary[1], summary[4], summary[5]))
    paths = []
    for block in re.split(r"(?=^Slack \()", text, flags=re.MULTILINE)[1:]:
        def field(name):
            return match(r"^ +" + name + r": +(.+)$", block, name)[1].strip()

        if field("Path Type").split()[0] != "Setup":
            continue
        slack = float(match(r"^Slack \((?:MET|VIOLATED)\) *: +" + NUMBER + "ns",
                            block, "slack")[1])
        delay = match(NUMBER + r"ns +\(logic +" + NUMBER + r"ns .*?route +" + NUMBER
                      + "ns", field("Data Path Delay"), "delay breakdown")
        total, logic, route = map(float, delay.groups())
        if abs(total - logic - route) > 0.002:
            raise ValueError("inconsistent data path delay")
        levels = field("Logic Levels")
        paths.append(dict(slack_ns=slack, source=field("Source"),
                          destination=field("Destination"), group=field("Path Group"),
                          requirement_ns=float(match(NUMBER + "ns", field("Requirement"),
                                                     "requirement")[1]),
                          delay_ns=total, logic_ns=logic, route_ns=route,
                          logic_levels=int(levels.split()[0]),
                          primitives={k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", levels)}))
    paths.sort(key=lambda row: row["slack_ns"])
    if not paths or paths[0]["slack_ns"] != wns:
        raise ValueError("missing worst setup path or mismatch with WNS")
    return dict(design=design, device=header("Device"), state=state,
                tool=header("Tool Version"), report_sha256=hashlib.sha256(data).hexdigest(),
                wns_ns=wns, tns_ns=tns, whs_ns=whs, ths_ns=ths, setup_paths=paths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(extract(args.report.read_bytes()), indent=2, allow_nan=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
