"""CPU check of the proposed term-truncated Q10 contract, independent of timing."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

# R1 kernel Q14 magnitudes. Truncate magnitude BEFORE sign and accumulation.
COEFF = np.array([16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933])


def encode(rows):
    peaks = np.max(np.abs(rows), axis=1, keepdims=True)
    x = rows / np.where(peaks == 0, 1, peaks)
    mag = np.abs(x)
    code = np.rint(1 - 8 * np.log2(mag.clip(2**-16))).clip(1, 127)
    return np.where(mag < 2**-16.75, 0, code + 128 * (x < 0)).astype(np.uint8), peaks


def checked(x, bits):
    if x.min() < -(1 << (bits - 1)) or x.max() >= 1 << (bits - 1):
        raise OverflowError(f"signed {bits}-bit Q10 overflow")
    return x.astype(np.int32)


def ring(parts, bits=25):
    """Each rank sends one chunk to its successor per synchronous step."""
    p, n = len(parts), parts[0].size
    buf = np.stack([checked(a, bits).ravel() for a in parts])
    buf = np.pad(buf, ((0, 0), (0, -n % p))).reshape(p, p, -1)
    ranks = np.arange(p)
    for step in range(p - 1):
        chunk = (ranks - step) % p
        incoming = buf[ranks, chunk].astype(np.int64)
        dst = (ranks + 1) % p
        buf[dst, chunk] = checked(buf[dst, chunk] + incoming, bits)
    for step in range(p - 1):
        chunk = (ranks + 1 - step) % p
        buf[(ranks + 1) % p, chunk] = buf[ranks, chunk]
    return buf.reshape(p, -1)[:, :n].reshape((p,) + parts[0].shape)


def lut():
    a, b = np.indices((256, 256))
    exponent = ((a - 1) & 127) + ((b - 1) & 127)
    mag = COEFF[exponent % 8] >> (4 + exponent // 8)
    return np.where((a ^ b) & 128, -mag, mag).astype(np.int16)


PRODUCT = lut()


def tiled(x, w):
    if len(x) != 4 or len(w) % 64:
        raise ValueError("expected four contexts and complete 64-row tiles")
    return np.concatenate(
        [
            PRODUCT[x[:, None, :], block[None, :, :]].sum(axis=2, dtype=np.int64)
            for block in np.split(w, len(w) // 64)
        ],
        axis=1,
    )


def oracle(x, w):
    # Direct full-width dots, explicit zero and sign, no packed lookup or shard.
    def exponent(a):
        return np.where(a & 127, (a.astype(int) & 127) - 1, 127)

    out = []
    for a in x:
        e = exponent(a) + exponent(w)
        q14 = COEFF[e & 7] >> (e >> 3)
        out.append((np.where((a ^ w) & 128, -1, 1) * (q14 // 16)).sum(axis=1))
    return checked(np.stack(out), 25)


def verify(inputs, weights):
    x, sx = encode(inputs)
    w, sw = encode(weights)
    ref = oracle(x, w)
    np.testing.assert_array_equal(tiled(x, w), ref)

    def drain(q):
        return encode((q.astype(np.float64) * sx * sw.T / 1024).astype(np.float32))

    codes, scales = drain(ref)
    results = []
    for p in (2, 4, 8):
        parts = [
            tiled(a, b)
            for a, b in zip(np.array_split(x, p, 1), np.array_split(w, p, 1))
        ]
        replicas = ring(parts)
        for replica in replicas:
            y, scale = drain(replica)
            for got, want in ((replica, ref), (y, codes), (scale, scales)):
                if got.tobytes() != want.tobytes():
                    raise AssertionError(f"TP={p} mismatch")
        results.append(
            {"tp": p, "outputs": ref.size, "replicas": p, "differing_bits": 0}
        )
    return {
        "shape": list(w.shape),
        "max_abs_q10": int(abs(ref).max()),
        "output_sha256": hashlib.sha256(
            ref.tobytes() + codes.tobytes() + scales.tobytes()
        ).hexdigest(),
        "checks": results,
    }


def run(model):
    from safetensors import safe_open

    seed = 20261222
    rng = np.random.default_rng(seed)
    results = {}
    with safe_open(
        str(Path(model) / "model.safetensors"), framework="pt", device="cpu"
    ) as f:
        for suffix in ("self_attn.q_proj", "self_attn.o_proj", "mlp.down_proj"):
            key = f"model.layers.14.{suffix}.weight"
            w = f.get_tensor(key).float().numpy()
            x = rng.standard_normal((4, w.shape[1]), dtype=np.float32)
            results[key] = dict(
                weight_f32_sha256=hashlib.sha256(w.tobytes()).hexdigest(),
                **verify(x, w),
            )
    return {"seed": seed, "projections": results}


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1]), indent=2))
