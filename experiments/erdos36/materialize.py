"""Reconstruct the Erdős #36 witness from Pang2026b and our sparse height changes."""
import argparse
from array import array
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

N = 9_633_792
D = 10**18
BASE_SHA = "e84a7d8308f04c1d09d049f3c6a8f148d7dabd9af1f173112c569a2c19af77c8"
RESULT_SHA = "bdd00d40366688df28e9379f1dadb43b083a9eda3a9e8eb5f54952dd70c87201"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base_gzip", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--eml", action="store_true", help="also apply the EML exp/log refinement")
    args = parser.parse_args()
    with gzip.open(args.base_gzip, "rb") as source:
        raw = source.read()
    if sha256(raw).hexdigest() != BASE_SHA:
        raise ValueError("Wrong Pang2026b base certificate")
    heights = array("Q")
    heights.frombytes(raw)
    if sys.byteorder != "little":
        heights.byteswap()
    if len(heights) != N or heights.itemsize != 8:
        raise ValueError("Expected N unsigned 64-bit heights")

    changes = json.loads(Path(__file__).with_name("height_changes.json").read_text())
    expected_sha = RESULT_SHA
    if args.eml:
        changes.extend(json.loads(Path(__file__).with_name("eml_height_changes.json").read_text()))
        expected_sha = "1fd9e9fb4cdf45025a16516c0970f011c75bcf3a74b104b9a9ffd7c7cb048ebd"
    for i, delta in changes:
        if not 0 <= i < N:
            raise ValueError("Invalid changed index")
        heights[i] += delta
    if max(heights) > D or sum(heights) != N*D//2:
        raise ValueError("Invalid height or mass")
    if sys.byteorder != "little":
        heights.byteswap()
    if sha256(heights).hexdigest() != expected_sha:
        raise ValueError("Wrong reconstructed certificate")
    with args.output.open("xb") as output:
        heights.tofile(output)
    print(expected_sha)


if __name__ == "__main__":
    main()
