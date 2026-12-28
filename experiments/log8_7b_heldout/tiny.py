"""Tiny random Qwen2/Llama-style GQA decoders for smoke runs and self-tests.

These use the real Hugging Face Qwen2 and Llama classes (RoPE, RMSNorm, SwiGLU,
grouped-query causal attention, Qwen2 QKV biases), so they exercise the exact
code path a 7B/8B checkpoint takes. Numbers from them are SMOKE_SYNTHETIC and
never enter a gate.
"""
import torch

TINY = dict(hidden_size=64, intermediate_size=128, num_hidden_layers=2,
            num_attention_heads=8, num_key_value_heads=2, vocab_size=96,
            max_position_embeddings=256, rms_norm_eps=1e-6, bos_token_id=1)


def model(family="qwen2", seed=0, **overrides):
    from transformers import AutoConfig, AutoModelForCausalLM

    cfg = AutoConfig.for_model(family, **{**TINY, **overrides})
    cfg.tie_word_embeddings = False
    torch.manual_seed(seed)
    m = AutoModelForCausalLM.from_config(cfg, attn_implementation="eager").eval()
    with torch.no_grad():
        for p in m.parameters():
            if p.ndim == 2:  # larger than init: peaked attention, nontrivial residuals
                p.mul_(4.0)
        for name, p in m.named_parameters():
            if name.endswith("bias"):
                p.normal_(0, 0.5)
    return m.to(torch.bfloat16)


class Tokenizer:
    bos_token_id = TINY["bos_token_id"]

    def __init__(self, vocab=TINY["vocab_size"]):
        self.vocab = vocab

    def encode(self, text):
        data = text.encode()
        return [self.bos_token_id] + [2 + b % (self.vocab - 2) for b in data]


def documents(n_per_domain=2, chars=200, seed=0):
    g = torch.Generator().manual_seed(seed)
    docs = []
    for domain in ("wiki", "code", "math"):
        for i in range(n_per_domain):
            raw = torch.randint(32, 127, (chars,), generator=g).tolist()
            docs.append(dict(id=f"smoke-{domain}-{i}", domain=domain, text=bytes(raw).decode()))
    return docs
