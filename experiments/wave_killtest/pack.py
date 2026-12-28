"""Headerless, fixed-architecture payload. Decode packed INT4 and verify PTQ parity."""

import torch
from torch.nn import functional as F

from .run import deploy


@torch.no_grad()
def pack(trained, arm):
    target = deploy(trained, arm)
    original = trained.state_dict()
    data = bytearray()
    for name, p in target.state_dict().items():
        if arm == "B1" and name.endswith("weight") and name != "embedding.weight":
            w = original[name]
            width = w.size(-1)
            groups = F.pad(w, (0, -width % 32)).view(len(w), -1, 32)
            peak = groups.abs().amax(-1, keepdim=True)
            scale = torch.where(peak > 0, peak / 7, torch.ones_like(peak))
            q = (
                (groups / scale)
                .round()
                .clamp(-7, 7)
                .to(torch.int8)
                .flatten(1)[:, :width]
            )
            assert width % 2 == 0
            packed = ((q[:, ::2] & 15) | (q[:, 1::2] << 4)).contiguous()
            data.extend(packed.numpy().tobytes())
            data.extend(scale.numpy().tobytes())
            # Sign extend each nibble before applying the original per-group scale.
            restored = torch.stack(((packed << 4) >> 4, packed >> 4), -1).flatten(1)
            assert torch.equal(
                restored * scale.squeeze(-1).repeat_interleave(32, 1)[:, :width], p
            )
        else:
            dtype = (
                torch.float32
                if arm in ("FP32", "Small32") or name.endswith("freq")
                else torch.bfloat16
            )
            encoded = p.to(dtype)
            assert torch.equal(encoded.float(), p)
            data.extend(encoded.contiguous().view(torch.uint8).numpy().tobytes())
    return bytes(data)


def verify():
    import hashlib
    import json

    from .account import account
    from .run import ARMS, HERE, SEEDS, model

    result = {}
    for arm in [*ARMS, "B1", "FP32"]:
        base = "B0" if arm in ("B1", "FP32") else arm
        m = model(base)
        rows = []
        for seed in SEEDS:
            path = HERE / f"{base}-{seed}.pt"
            m.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
            data = pack(m, arm)
            assert len(data) == account(arm)["total_bytes"]
            rows.append(
                {
                    "seed": seed,
                    "bytes": len(data),
                    "sha256": hashlib.sha256(data).hexdigest(),
                }
            )
        result[arm] = rows
    (HERE / "payloads.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    torch.set_num_threads(1)
    verify()
