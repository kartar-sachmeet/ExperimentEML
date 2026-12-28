"""Write 64-thread MP testbench programs and run the local Verilator model if built."""
import argparse
import subprocess
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.emlc_gate_jump import CHIP, HIGH, LOW, available, chip_api, kernel
from experiments.emlc_near_one_jump import bits, sweep, value


def representative_words(results):
    lo, hi = bits(LOW), bits(HIGH)
    words = {lo, hi, *(r.word for r in results.values())}
    # Fill the largest unrepresented interval first (deterministic tie break).
    while len(words) < 64:
        ordered = sorted(words)
        left, right = max(zip(ordered, ordered[1:]), key=lambda pair: pair[1] - pair[0])
        words.add((left + right) // 2)
    return sorted(words)


def export(name, words, path):
    api = chip_api()
    k = kernel(name)
    p = k.program
    batch = [{1: value(w)} for w in words]
    rows = api.compiler.run(p, batch)
    bundles = k.emit_bundles()
    lines = [f"META {len(words)} {len(bundles)} 1"]
    for pc, b in enumerate(bundles):
        lines.append(f"IMEM {pc} {b & 0xffffffff:x} {(b >> 32) & 0xffffffff:x} {b >> 64:x}")
    for i, (inputs, (expected,)) in enumerate(zip(batch, rows)):
        lines.append(f"# thread {i} binary32 0x{words[i]:08x}")
        slots = {p.input_slots[1]: api.model.complex_to_words(inputs[1]), **p.constant_slots}
        for slot, (re, im) in slots.items():
            lines.append(f"RF {i} {slot} {re:x} {im:x}")
        lines.append(f"EXPECT {i} {p.output_slots[0]} {expected[0]:x} {expected[1]:x}")
    path.write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("build/emlc_jump"))
    parser.add_argument("--testbench", type=Path)
    args = parser.parse_args()
    if not available():
        print("Skipping vector export. Set EML_CHIP to enable it.")
        return
    bench = args.testbench or CHIP / "build/lane/verilator_mp/eml_mp_tb"
    args.output.mkdir(parents=True, exist_ok=True)
    words = representative_words(sweep(include_chip=True))
    for name in ("stock", "direct"):
        path = (args.output / f"{name}.txt").resolve()
        export(name, words, path)
        print(f"{name}: wrote {len(words)} vectors to {path}", flush=True)
        if bench.is_file():
            # The prebuilt bench reads its ROMs relative to the chip directory.
            subprocess.run([bench.resolve(), path], cwd=CHIP, check=True)
        else:
            print("RTL bench unavailable; generated software-model expectations only")


if __name__ == "__main__":
    main()
