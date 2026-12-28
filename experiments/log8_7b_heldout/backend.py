"""Device-portable kernels for the unchanged full-block Log8 reference.

The arithmetic lives in ``experiments/eml_lm_scaling/r1_full_block_log8.py``
(``Block``). That class calls two CPU-only C++ kernels: the AVX2 PE dot
(``r1_q14_kernel.cpp``, the software model of ``hardware/r1_local/pe.sv``) and
the Q18 log encoder (``qwen_integer.cc``). This module ports exactly those two
kernels to plain torch so the same ``Block`` code runs on CUDA. Tests check the
ports bit-for-bit against the C++ kernels and check whole-model logits are
identical between backends.

Nothing here changes a rounding rule. A dot product is a sum of
``coeff[s & 7] >> (s >> 3)`` terms where ``s`` adds the two packed codes, so the
truncating shift happens after the log-domain add. That does not factor into a
floating matmul, so the Log8 dot is an exact chunked signed table lookup with an int64
sum wrapped to int32 like the PE's modulo-2^32 accumulator.

Three steps of ``Block`` use floating point: the weight encoder
(``r1_q14_model.encode``), the log2 of each weight-row scale, and RoPE cos/sin.
CUDA libm can differ from the CPU by one ulp there, which flips Q20 roundings.
``HostWeightCache`` and ``host_rotary`` therefore keep those three on the host
CPU, so device logits are identical to the CPU C++ reference.
"""
import copy
import warnings
from contextlib import ExitStack, contextmanager
from pathlib import Path
from unittest.mock import patch

import torch

from experiments.eml_lm_scaling import r1_full_block_log8 as s

q = s.q
ROOT = s.ROOT
LOG_ROM = ROOT / "hardware/qwen_fixed/log.hex"
COEFF = (16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933)
B, ONE = 18, 1 << 18
MASK = ONE - 1
ZERO = -100_000_000
# Term for packed code sum s in 0..254. Octaves >= 15 shift every coefficient to zero.
TERMS = tuple(COEFF[t & 7] >> min(t >> 3, 31) for t in range(256))


def wrap32(x):
    """Reduce an int64 sum modulo 2^32 to signed int32, as the PE accumulator does."""
    return ((x + (1 << 31)) % (1 << 32) - (1 << 31)).to(torch.int32)


def pack_weights(w, mode):
    """Device-agnostic twin of r1_q14_model.pack_weights (same formula, any device)."""
    if w.dtype != torch.uint8 or w.ndim != 2:
        raise ValueError("expected byte matrices")
    w = w.contiguous()
    if mode == "INT8":
        return q.PackedWeights(w.clone(), mode)
    if mode != "Log8":
        raise ValueError(mode)
    return q.PackedWeights(((w - 1) & 127) | (w & 128), mode)


# Signed table over s' = (sx + 256 nx) + (sw + 256 nw): bit 8 of s' is the XOR of
# the two sign bits, so one add and one gather give the signed PE term.
SIGNED = tuple(TERMS[t] if t < 256 else -TERMS[t - 256] if t < 512 else TERMS[t - 512]
               for t in range(767))


def _log8_chunk(ax, aw, table):
    return table[ax[:, None, :] + aw[None, :, :]].sum(-1, dtype=torch.int64)


class TorchDots:
    """Callable with the signature of ``r1_q14_model.kernel()``'s ``dots``."""

    def __init__(self, device="cpu", elements=None, compile=False):
        self.device = torch.device(device)
        self.elements = elements or (1 << 27 if self.device.type == "cuda" else 1 << 23)
        self.table = torch.tensor(SIGNED, dtype=torch.int32, device=self.device)
        self.chunk = _log8_chunk
        if compile:
            self.chunk = torch.compile(_log8_chunk, dynamic=True)

    def __call__(self, x, w, mode):
        if mode not in ("INT8", "Log8"):
            raise ValueError(mode)
        packed = isinstance(w, q.PackedWeights)
        if packed:
            if w.mode != mode:
                raise ValueError("packed weight format mismatch")
            w = w.codes
        if x.dtype != torch.uint8 or w.dtype != torch.uint8 or x.ndim != 2 or w.ndim != 2:
            raise ValueError("expected byte matrices")
        m, k = x.shape
        n = len(w)
        if k != w.size(1) or max(m, n, k) >= 2**31:
            raise ValueError("projection block shape")
        if not (m and n and k):
            return torch.zeros(m, n, dtype=torch.int32, device=x.device)
        if mode == "INT8":
            # |sum| <= k * 2^14 < 2^53, so float64 accumulation is exact in any order.
            return wrap32(torch.matmul(x.view(torch.int8).double(),
                                       w.view(torch.int8).double().T).long())
        ax = ((x.int() - 1) & 127) + (x.int() & 128) * 2
        aw = (w.int() & 127 if packed else (w.int() - 1) & 127) + (w.int() & 128) * 2
        table = self.table if self.table.device == x.device else self.table.to(x.device)
        out = torch.zeros(m, n, dtype=torch.int64, device=x.device)
        kc = min(k, 4096)
        mc = min(m, max(1, self.elements // kc))
        nc = min(n, max(1, self.elements // (mc * kc)))
        for i in range(0, m, mc):
            for j in range(0, n, nc):
                for t in range(0, k, kc):
                    args = (ax[i:i+mc, t:t+kc], aw[j:j+nc, t:t+kc], table)
                    try:
                        part = self.chunk(*args)
                    except Exception as exc:  # compiled path unavailable: exact eager path
                        if self.chunk is _log8_chunk:
                            raise
                        warnings.warn(f"torch.compile failed, using eager Log8 dot: {exc}")
                        self.chunk = _log8_chunk
                        part = self.chunk(*args)
                    out[i:i+mc, j:j+nc] += part
        return wrap32(out)


def log_table():
    """The 2^18-entry Q18 log table that ``init_rom`` interpolates from log.hex."""
    rows = [int(v, 16) for v in LOG_ROM.read_text().split()]
    if len(rows) != 512:
        raise ValueError("bad ROM")
    out = []
    for i in range(ONE):
        row = rows[i >> 9]
        value = (row >> 32) + ((256 + (row & 0xffffffff) * (i & 511)) >> 9)
        out.append((value + 2048) >> 12)
    return torch.tensor(out, dtype=torch.int64)


class TorchEncoder:
    """Port of ``encode``/``lg`` in qwen_integer.cc for int64 inputs on any device."""

    _table = None

    def __init__(self, device="cpu"):
        if TorchEncoder._table is None:
            TorchEncoder._table = log_table()
        self.logs = TorchEncoder._table.to(device)

    def encode(self, x):
        if x.dtype != torch.long:
            raise TypeError("expected int64")
        a = x.abs()
        # floor(log2 a). Rounding to float64 can only carry up across a power of two.
        e = torch.frexp(a.double()).exponent.long() - 1
        e = torch.where((a >> e.clamp(0, 63)) == 0, e - 1, e)
        index = torch.where(e >= B, a >> (e - B).clamp_min(0), a << (B - e).clamp_min(0)) & MASK
        logs = self.logs if self.logs.device == x.device else self.logs.to(x.device)
        y = (e - 32) * ONE + logs[index]
        return torch.where(a == 0, ZERO, y).to(torch.int32)


@contextmanager
def device_backend(device, compile=False, elements=None):
    """Run the unchanged ``Block`` on ``device`` with the torch ports.

    Patches, for the duration only: the exp2 and log Phi ROM tensors (moved to
    the device), the encoder factory, the weight packer (CPU-only check) and the
    default tensor device. Yields the ``dots`` callable to pass to ``Block``.
    """
    dev = torch.device(device)
    dots = TorchDots(dev, elements=elements, compile=compile)
    enc = TorchEncoder(dev)
    with ExitStack() as stack:
        stack.enter_context(patch.object(s, "EXP", s.EXP.to(dev)))
        stack.enter_context(patch.object(s, "CDF", s.CDF.to(dev)))
        stack.enter_context(patch.object(s, "encoder", lambda threads: enc))
        stack.enter_context(patch.object(q, "pack_weights", pack_weights))
        stack.enter_context(dev)
        yield dots


class HostWeightCache(dict):
    """``Block.project`` weight cache whose entries are computed on the host CPU.

    ``Block`` asks ``key in cache`` with key = (layer, start, fmt) and then reads
    ``cache[key]``. A miss is filled here with the exact expression from
    ``Block.project`` evaluated on CPU (encode, pack, row-scale log), kept in host
    RAM once per format, and handed to the device on each read. ``drop(fmt)``
    frees a format when no later mode needs it.
    """

    def __init__(self, device="cpu"):
        super().__init__()
        self.device = torch.device(device)

    def __contains__(self, key):
        if not dict.__contains__(self, key):
            layer, start, fmt = key
            if fmt not in ("Log8", "INT8"):
                return False
            with torch.device("cpu"):
                w, sw = q.encode(layer.weight[start:start + 1024].detach().float().cpu(), fmt)
                dict.__setitem__(self, key, (q.pack_weights(w, fmt), sw.T,
                                             (sw.T.log2() * s.ONE).round().long()))
        return True

    def __getitem__(self, key):
        w, sw, pw = dict.__getitem__(self, key)
        if self.device.type == "cpu":
            return w, sw, pw
        return (q.PackedWeights(w.codes.to(self.device, non_blocking=True), w.mode),
                sw.to(self.device), pw.to(self.device))

    def drop(self, fmt):
        for key in [k for k in self if k[-1] == fmt]:
            del self[key]

    def __iter__(self):
        return iter(list(dict.keys(self)))


@contextmanager
def host_rotary(model):
    """Compute RoPE cos/sin with a CPU copy of the rotary module, then move them."""
    rot = decoder_body(model).rotary_emb
    cpu = copy.deepcopy(rot).to("cpu")

    def forward(x, position_ids):
        with torch.device("cpu"):
            cos, sin = cpu(torch.empty(0, dtype=x.dtype), position_ids.cpu())
        return cos.to(x.device), sin.to(x.device)

    with patch.object(rot, "forward", forward):
        yield


class StreamingList(torch.nn.ModuleList):
    """Decoder layers that visit ``target`` one at a time and return to ``home``.

    Both ``Block.forward`` (``for layer in body.layers``) and Hugging Face
    (``self.layers[:n]``) iterate; ModuleList slicing preserves the class.
    """

    target = home = None

    def __iter__(self):
        for layer in super().__iter__():
            layer.to(self.target)
            try:
                yield layer
            finally:
                layer.to(self.home)


def decoder_body(model):
    return model.gpt_neox if model.config.model_type == "gpt_neox" else model.model


@contextmanager
def placement(model, device, offload="resident"):
    """``resident`` moves the whole model; ``stream`` keeps decoder layers on the
    host and moves one layer at a time, so 7B/8B BF16 fits a 24 GB card."""
    dev = torch.device(device)
    if offload == "resident" or dev.type == "cpu":
        model.to(dev)
        yield model
        return
    if offload != "stream":
        raise ValueError(offload)
    body = decoder_body(model)
    original = body._modules["layers"]
    for name, child in model.named_children():
        if child is not body:
            child.to(dev)
    for name, child in body.named_children():
        if name != "layers":
            child.to(dev)
    cls = type("StreamingList", (StreamingList,), dict(target=dev, home=torch.device("cpu")))
    body._modules["layers"] = cls(list(original))
    try:
        yield model
    finally:
        body._modules["layers"] = original


def digest_sources():
    """Digests of every reused arithmetic source, pinned into each run plan."""
    paths = [Path(s.__file__), Path(q.__file__), q.CPP, q.RTL, s.ROM, LOG_ROM,
             ROOT / "experiments/eml_lm_scaling/qwen_integer.cc",
             ROOT / "hardware/r2_tile/system_energy.py",
             ROOT / "docs/research/R2_SILICON_ARCHITECTURE.json",
             *sorted(Path(__file__).parent.glob("*.py")),
             Path(__file__).parent / "run_7b_gpu.sh"]
    return {str(p.relative_to(ROOT)): s.multi.digest(p) for p in paths if p.exists()}
