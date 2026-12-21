"""Single-stream incremental byte inference for the scaling harness.

Keep model weights, dtype and device fixed while a decoder is live. Prefill
returns the next-byte logits [256], as does step after consuming one byte.
"""
from operator import index

import torch
from torch.nn import functional as F

from .models import LogMuP_PureEML_LM, PureEMLLM, eml_center, eml_mix


class CachedDecoder:
    def __init__(self, model, context_window=2048):
        if not isinstance(model, (LogMuP_PureEML_LM, PureEMLLM)):
            raise TypeError("expected a LogMuP or Signed4 pure EML language model")
        self.context_window = index(context_window)
        if self.context_window < 1:
            raise ValueError("context_window must be positive")
        self.model = model
        self.logmup = isinstance(model, LogMuP_PureEML_LM)
        weight = model.embedding.weight
        heads = model.blocks[0].heads
        self.kv = weight.new_empty(len(model.blocks), 2, 1, heads,
                                   self.context_window, weight.shape[1] // heads)
        self.tokens = torch.empty((1, self.context_window), device=weight.device, dtype=torch.long)
        lag = torch.arange(self.context_window - 1, -1, -1, device=weight.device)
        self.recency = -torch.log1p(lag.to(weight.dtype))
        self.length = 0
        self.rebuilds = 0
        self.evicted = 0

    @property
    def kv_bytes(self):
        return self.kv.nbytes

    @property
    def cache_bytes(self):
        return self.kv_bytes + self.tokens.nbytes + self.recency.nbytes

    @torch.inference_mode()
    def prefill(self, prefix):
        """Reset from bytes, a list of byte IDs or one integer tensor stream."""
        if isinstance(prefix, (bytes, bytearray)):
            prefix = list(prefix)
        ids = torch.as_tensor(prefix, device=self.tokens.device)
        if ids.ndim == 2 and ids.size(0) == 1:
            ids = ids[0]
        if ids.ndim != 1 or not ids.numel() or ids.dtype not in (
            torch.int64, torch.int32, torch.int16, torch.int8, torch.uint8
        ) or ids.min() < 0 or ids.max() > 255:
            raise ValueError("prefix must be a nonempty stream of bytes")
        self.rebuilds = 0
        self.evicted = max(0, ids.numel() - self.context_window)
        self.length = min(ids.numel(), self.context_window)
        self.tokens[0, :self.length].copy_(ids[-self.length:])
        return self._forward(0)

    @torch.inference_mode()
    def step(self, byte):
        byte = index(byte)
        if not 0 <= byte <= 255:
            raise ValueError("byte must be in [0,255]")
        start = self.length
        if start == self.context_window:
            # Dropping only K/V would leak evicted context through deeper blocks.
            self.tokens[:, :-1].copy_(self.tokens[:, 1:].clone())
            self.rebuilds += 1
            self.evicted += 1
            start = 0
        else:
            self.length += 1
        self.tokens[0, self.length - 1] = byte
        return self._forward(start)

    def _forward(self, start):
        end = self.length
        # A causal byte-pair embedding needs its predecessor even for a single new byte.
        left = min(start, getattr(self.model.embedding, "left_context", 0))
        x = self.model.embedding(self.tokens[:, start-left:end])[:, left:]
        _, count, width = x.shape
        if count == 1:
            bias = self.recency[-end:].view(1, end)
        else:
            pos = torch.arange(end, device=x.device)
            lag = pos[:, None] - pos
            bias = -torch.log1p(lag.clamp_min(0).to(x.dtype)).masked_fill(lag < 0, torch.inf)
        if self.logmup:
            bias = self.model.attention_bias(bias)
        for i, block in enumerate(self.model.blocks):
            norm = eml_center if self.logmup else block.norm
            z = norm(x)
            q, k, v = [proj(z).reshape(1, count, block.heads, -1).transpose(1, 2)
                       for proj in (block.q, block.k, block.v)]
            keys, values = self.kv[i, :, :, :, :end].unbind(0)
            keys[:, :, start:].copy_(k)
            values[:, :, start:].copy_(v)
            if self.logmup:
                out = block.attend(q, keys, values, bias)
            else:
                # Bound Signed4's pairwise feature workspace as in Block.forward.
                tile = 64 if q.is_cuda else 16
                out = torch.cat([eml_mix(q[:, :, j:j+tile], keys, values, bias[j:j+tile])
                                 for j in range(0, count, tile)], dim=2)
            x = x + block.o(out.transpose(1, 2).reshape(1, count, width))
            x = x + block.down(F.softplus(block.up(norm(x))))
        last = x[:, -1:]
        return self.model.output(eml_center(last) if self.logmup else last)[0, 0]


@torch.inference_mode()
def generate_bytes(model, prefix, *, max_new_bytes=180, context_window=2048, stop=None):
    """Greedy continuation only, including the optional terminating marker."""
    if max_new_bytes < 0:
        raise ValueError("max_new_bytes must be nonnegative")
    decoder = CachedDecoder(model, context_window)
    output = bytearray()
    if max_new_bytes:
        logits = decoder.prefill(prefix)
        for i in range(max_new_bytes):
            if i:
                logits = decoder.step(output[-1])
            output.append(int(logits.float().softmax(-1).argmax()))
            if stop and output.endswith(stop):
                break
    return bytes(output)
