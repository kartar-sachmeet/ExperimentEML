"""Drive all fixed matrix projections through a persistent Verilated AXI bank."""

import argparse
import json
import struct
import subprocess
import time
from contextlib import nullcontext
from pathlib import Path

import numpy as np
import torch

from .qwen_prepacked import RESEARCH, SHA, Prepacked, sha


def bundles(code, tile):
    """Keep row order, handling tails with single-position commands."""
    pos = 0
    while pos < len(code):
        count = 4 if tile and len(code) - pos >= 4 else 1
        yield code[pos : pos + count]
        pos += count


class Hardware(Prepacked):
    def __init__(self, folder, proc, reuse, mac, tile=False):
        self.tile = tile
        self.reuse, self.mac = reuse, mac
        super().__init__(2)
        self.proc = proc
        manifest = self.load(folder)
        self.files = manifest["files"]
        self.offsets = {}
        for name, entry in manifest["tensors"].items():
            if len(entry["shape"]) != 2:
                continue
            if name == "model.embed_tokens.weight":
                w = self.head
            else:
                _, _, layer, block, proj, _ = name.split(".")
                w = getattr(getattr(self.layers[int(layer)], block), proj).weight
            self.offsets[id(w)] = entry["offset"]
        self.packed_scale = False

    def encoded_dot(self, x, w, key):
        # Run before sending commands. The integer reference also rejects
        # unsafe peak combinations even if a particular sum would cancel.
        reference = None if self.mac else super().encoded_dot(x, w, key)
        self.calls += 1
        rows, depth = w.logs.shape
        if self.mac:
            from .qwen_mac import mac_codes

            code = mac_codes(x)
        else:
            code = (
                (self.encode(x).long() & 0xFFFFFFFF)
                | ((x < 0).long() << 32)
                | ((x == 0).long() << 33)
            )
        actual = []
        for vector in bundles(code, self.tile):
            batch = len(vector)
            header = struct.pack("<QQQ", depth, self.offsets[id(w)], rows)
            self.proc.stdin.write(
                header + (struct.pack("<Q", batch) if self.tile else b"")
            )
            self.proc.stdin.write(vector.numpy().astype("<u8").tobytes())
            self.proc.stdin.flush()
            n = rows // 128
            size = 128 * batch
            width = size + (5 if self.reuse else 4)
            data = self.proc.stdout.read(n * width * 8)
            if len(data) != n * width * 8:
                raise RuntimeError("short simulator response")
            reply = np.frombuffer(data, dtype="<i8").reshape(n, width)
            self.metrics += reply[:, size : size + 4].sum(0)
            self.preload += int(reply[:, size + 4].sum()) if self.reuse else n * depth
            self.commands += n
            self.compared += n * size
            actual.extend(
                reply[:, :size]
                .reshape(n, batch, 128)
                .transpose(1, 0, 2)
                .reshape(batch, rows)
            )
        output = torch.from_numpy(np.stack(actual))
        if self.mac:
            reference = np.frombuffer(self.stream.read(output.numel() * 8), dtype="<i8")
            if not np.array_equal(output.numpy().ravel(), reference):
                raise ArithmeticError((key, self.calls))
        elif not torch.equal(output, reference):
            raise ArithmeticError((key, self.calls))
        if self.calls % 7 == 0:
            print(
                "layer",
                self.calls // 7,
                self.commands,
                self.metrics.tolist(),
                flush=True,
            )
        return output


@torch.inference_mode()
def run(folder, work, reuse=False, mac=False, tile=False):
    if tile and mac:
        raise ValueError("tile requires EML")
    reuse = reuse or tile
    torch.set_num_threads(2)
    reference = json.loads((RESEARCH / "qwen_fixed.json").read_text())["rtl"]
    ids = reference["steps"][0]["ids"].copy()
    cache = {}
    if mac:
        oracle = json.loads((work / "reference.json").read_text())
    with (
        work.joinpath("rows.bin").open("rb") if mac else nullcontext() as stream,
        subprocess.Popen(
            [
                work / "obj/Vhbm_bank",
                "--serve-tile" if tile else "--serve-reuse" if reuse else "--serve",
                folder,
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        ) as proc,
    ):
        e = Hardware(folder, proc, reuse, mac, tile)
        e.stream = stream
        report = {
            "checkpoint": SHA,
            "files": e.files,
            "prompt": reference["prompt"],
            "steps": [],
        }
        if reuse or mac:
            report.update(reuse=reuse, arithmetic="mac" if mac else "eml")
        if tile:
            report["tile_positions"] = 4
        for step in reference["steps"]:
            e.stats.clear()
            e.metrics = np.zeros(4, dtype=np.int64)
            e.compared = e.commands = e.preload = e.calls = 0
            started = time.monotonic()
            logits, hashes = e.step(ids if not cache else ids[-1:], cache)
            token = int(logits.argmax())
            if mac:
                ref = oracle[len(report["steps"])]
                if (
                    hashes != ref["layer_sha256"]
                    or sha(logits) != ref["logits_sha256"]
                    or token != ref["token_id"]
                ):
                    raise ArithmeticError(step["phase"])
            elif (
                hashes != step["layer_sha256"]
                or sha(logits) != step["logits_sha256"]
                or [token] != step["comparison"]["decisions"]
            ):
                raise ArithmeticError(step["phase"])
            ticks, starved, beats, issued = map(int, e.metrics)
            if e.calls != 169 or (
                not mac
                and issued * 32
                != sum(v["terms"] for v in e.stats.values() if "weight_elements" in v)
            ):
                raise ValueError("missing projections")
            result = {
                "phase": step["phase"],
                "input_ids": ids.copy(),
                "token_id": token,
                "matrices": e.calls,
                "commands": e.commands,
                "compared_rows": e.compared,
                "dot_terms": issued * 32,
                "beats": beats,
                "weight_bytes": beats * 32,
                "command_cycles": ticks,
                "load_cycles": e.preload,
                "start_cycles": e.commands,
                "cycles": ticks + e.preload + e.commands,
                "starved_cycles": starved,
                "simulation_seconds": time.monotonic() - started,
                "layer_sha256": hashes,
                "logits_sha256": sha(logits),
            }
            if mac:
                result["matches_eml_decision"] = [token] == step["comparison"][
                    "decisions"
                ]
            if reuse:
                np.save(work / (step["phase"] + ".npy"), logits.numpy())
            print(step["phase"], token, result["cycles"], flush=True)
            report["steps"].append(result)
            ids.append(token)
            (work / "inference.json").write_text(json.dumps(report, indent=2) + "\n")
        if mac and stream.read(1):
            raise ArithmeticError("unused reference rows")
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("simulator failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("--reuse", action="store_true")
    parser.add_argument("--mac", action="store_true")
    parser.add_argument("--tile", action="store_true")
    run(**vars(parser.parse_args()))
