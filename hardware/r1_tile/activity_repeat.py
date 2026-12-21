"""Check two independent four-mode runs and hash the date-free VCDs."""
import hashlib
import json
from pathlib import Path
import sys


def digest(path, vcd=False):
    with path.open("rb") as file:
        if vcd:
            assert file.readline() == b"$date\n"
            file.readline()
            assert file.readline() == b"$end\n"
        return hashlib.file_digest(file, "sha256").hexdigest()


def compare(first, second):
    if first.samefile(second):
        raise ValueError("Provide two distinct run directories")
    for name in ("reference.json", "activity.json", "cells.v"):
        assert digest(first/name) == digest(second/name), name
    proof = {}
    for mode in ("log8", "int8", "bf16", "lse"):
        for name in ("pins.txt", "gates.v"):
            assert digest(first/mode/name) == digest(second/mode/name), (mode, name)
        proof[mode] = {"gate_netlist_sha256": digest(first/mode/"gates.v")}
        for policy in ("reuse4", "reload"):
            a, b = first/mode/policy, second/mode/policy
            for name in ("cycles.txt", "coverage.txt", "power.log"):
                assert digest(a/name) == digest(b/name), (mode, policy, name)
            h = digest(a/"gate.vcd", vcd=True)
            assert h == digest(b/"gate.vcd", vcd=True), (mode, policy, "VCD")
            proof[mode][policy+"_vcd_without_date_sha256"] = h
    return proof


if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1]), Path(sys.argv[2])), indent=2))
