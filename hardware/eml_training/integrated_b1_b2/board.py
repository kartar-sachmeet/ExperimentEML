"""Prepare and check raw trainer HBM images, or inspect local Linux PCI access."""
import argparse
import json
import os
from pathlib import Path
import struct
import sys

import ref_trainer as ref

SIZE = 1 << 20
WORD = struct.Struct("<I")


def apply_words(image, words):
    for address, word in words.items():
        if address % 4 or not 0 <= address < SIZE:
            raise ValueError(f"invalid HBM address {address:#x}")
        WORD.pack_into(image, address, word)


def initial(mem):
    image = bytearray(WORD.pack(0xa55aa55a)) * (SIZE // 4)
    apply_words(image, mem)
    return image


def prepare(directory):
    directory.mkdir(parents=True, exist_ok=True)
    mem = ref.initial_words(ref.train_bits(steps=0))
    (directory / "initial.bin").write_bytes(initial(mem))
    config = dict(image_bytes=SIZE, steps=ref.STEPS, beat_bytes=ref.BEAT,
                  cfg_max_len=3, lr_shift=ref.LR, wd_shift=ref.WD,
                  descriptors=ref.layout()[3])
    (directory / "program.json").write_text(json.dumps(config, indent=2) + "\n")
    return config


def check(stream):
    state = ref.train_bits()
    mem = ref.initial_words(state)
    image = initial(mem)
    for step, row in enumerate(state["hist"], 1):
        updates = ref.step_updates(mem, row)
        mem.update(updates)
        apply_words(image, updates)
        data = stream.read(SIZE)
        if len(data) != SIZE:
            raise ValueError(f"step {step} truncated: {len(data)} of {SIZE} bytes")
        if data != image:
            offset = next(i for i in range(SIZE) if data[i] != image[i]) & ~3
            actual = WORD.unpack_from(data, offset)[0]
            expected = WORD.unpack_from(image, offset)[0]
            raise ValueError(f"step {step} address {offset:#010x}: "
                             f"got {actual:08x}, expected {expected:08x}")
    if stream.read(1):
        raise ValueError("trailing data after final step")
    return dict(steps=ref.STEPS, words_compared=ref.STEPS * SIZE // 4,
                word_mismatches=0)


def probe(pci=Path("/sys/bus/pci/devices"), dev=Path("/dev")):
    """Check Xilinx PCI user functions. Never open, reset or program a board."""
    devices = []
    for device in sorted(pci.iterdir()):
        if (device / "vendor").read_text().strip().lower() != "0x10ee":
            continue
        driver = device / "driver"
        name = driver.resolve().name if driver.exists() else None
        nodes = []
        if name == "xocl":
            nodes = [dev / "dri" / p.name for p in device.glob("drm/renderD*")]
        elif name == "xdma":
            for p in device.glob("xdma/xdma*_user"):
                prefix = p.name.removesuffix("_user")
                nodes.extend(dev / f"{prefix}_{suffix}" for suffix in
                             ("user", "h2c_0", "c2h_0"))
        accessible = bool(nodes) and all(
            p.is_char_device() and os.access(p, os.R_OK | os.W_OK) for p in nodes)
        devices.append(dict(pci=device.name, driver=name, nodes=list(map(str, nodes)),
                            accessible=accessible))
    return dict(devices=devices, host_access=any(d["accessible"] for d in devices),
                trainer_verified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare").add_argument("directory", type=Path)
    commands.add_parser("check").add_argument("trace", type=Path)
    commands.add_parser("probe")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            result = prepare(args.directory)
        elif args.command == "check":
            with args.trace.open("rb") as stream:
                result = check(stream)
        else:
            result = probe()
        print(json.dumps(result))
        return 2 if result.get("host_access") is False else 0
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
