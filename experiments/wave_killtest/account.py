"""Static payload and a batch-one streaming decode schedule, independent of training FFT."""

import math

from torch import nn

from experiments.eml_lm_scaling.eml_chat import FrozenProjection

from .run import Factor, Memory, deploy, model


def account(arm):
    m = model("B0" if arm in ("B1", "FP32") else arm)
    trained = sum(p.numel() for p in m.parameters() if p.requires_grad)
    bytes_per = 4 if arm in ("Small32", "FP32") else 2
    m = deploy(m, arm)
    d = m.embedding.embedding_dim
    layers = len(m.blocks)
    memory = [b for b in m.blocks if isinstance(b, Memory)]
    r = len(memory)
    att = layers - r
    wave = sum(b.wave for b in memory)
    native = arm in ("B2", "B3", "Native")
    payload = {
        "embedding": 256 * d * bytes_per,
        "norm": 0,
        "bias": 0,
        "weights": 0,
        "scales": 0,
        "frequency": 0,
        "decay": 0,
    }
    for name, p in m.state_dict().items():
        if name == "embedding.weight":
            continue
        if name.endswith("freq"):
            payload["frequency"] += 4 * p.numel()
        elif name.endswith("phase"):
            payload["frequency"] += bytes_per * p.numel()
        elif name.endswith("nu"):
            payload["decay"] += bytes_per * p.numel()
        elif name.endswith("bias"):
            payload["bias"] += bytes_per * p.numel()
        elif arm == "B1":
            n, k = p.shape
            payload["weights"] += n * math.ceil(k / 2)
            payload["scales"] += 4 * n * math.ceil(k / 32)
        else:
            payload["weights"] += bytes_per * p.numel()
    mac = naive = trig = without_bias = generated = features = naive_trig = 0
    for l in m.modules():
        if isinstance(l, Factor):
            n, k = l.u.shape
            j = l.d if hasattr(l, "freq") else l.v.size(1)
            groups = 2 if l.arm == "Group" else 1
            mac += k * (n + groups * j)
            without_bias += k * groups
            if hasattr(l, "freq"):
                generated += j * k * groups
                trig += j * k * groups
                naive_trig += j * k * n
                naive += n * j * (k + 1)
            else:
                naive += k * (n + j)
        elif isinstance(l, nn.Linear) or type(l).__name__ == "FullSinh":
            mac += l.weight.numel()
            naive += l.weight.numel()
            if l.bias is None:
                without_bias += l.weight.size(0)
            features += l.weight.size(1)
        elif isinstance(l, FrozenProjection):
            mac += l.effective.numel()
            naive += l.effective.numel()
            features += l.din
    hidden = sum(
        b.up.dout
        if native and arm == "B2"
        else b.up.u.size(0)
        if isinstance(b.up, Factor)
        else b.up.weight.size(0)
        for b in m.blocks
    )
    state = 8 * r * d
    kv = 8 * att * d
    schedule = {}
    for t in (128, 512, 2048, 8192):
        scores = t * att * 4
        attention_macs = 2 * att * d * t
        # Dot, scale, lag bias, max-shifted softmax, weighted sum. Max comparisons excluded.
        attention = 2 * attention_macs + 4 * scores - 4 * att - d * att
        update = (8 * wave + 4 * (r - wave)) * d
        linear = 2 * mac - without_bias
        # Mean, centering, biased variance, eps, inverse sqrt (special), normalization.
        norm = 2 * layers * (5 * d + 1)
        residual = 2 * layers * d
        gelu = 4 * hidden
        # Native LSE, squash and softplus counted separately as compound operations.
        if native:
            norm = (2 * layers + 1) * (d + 2)
            gelu = 0
        special_features = features + 3 * d * att if native else 0
        schedule[t] = {
            "state": state,
            "kv": t * kv,
            "total": state + t * kv,
            "read_previous": state + (t - 1) * kv,
            "write": state + kv,
            "int8_state_if_quantized": wave * (2 * d + 4) + (r - wave) * 8 * d,
            "attention_macs": attention_macs,
            "macs": mac + attention_macs,
            "update_flops": update,
            "arithmetic_flops": linear
            + attention
            + update
            + norm
            + residual
            + gelu
            + 3 * special_features,
            "softmax_exp": scores,
            "lag_log1p": t if att else 0,
            "rsqrt": 0 if native else 2 * layers,
            "erf": 0 if native else hidden,
            "native_exp": 3 * special_features,
            "native_softplus": special_features + (hidden if native else 0),
            "native_logsumexp_vectors": 2 * (2 * layers + 1) if native else 0,
        }
    return {
        "parameters": trained,
        "nonembedding": trained - 256 * d,
        "bytes": payload,
        "total_bytes": sum(payload.values()),
        "projection_macs": mac,
        "unfactored_projection_macs": naive,
        "carrier_sin_cos": trig,
        "naive_sin_cos": naive_trig,
        "carrier_angle_mul": generated if arm == "DCT" else generated // 2,
        "carrier_norm_mul": generated,
        "carrier_fp32_scratch": 4 * generated,
        "coefficient_exp": 2 * (2 * r - wave) * d,
        "coefficient_sin_cos": 2 * wave * d,
        "coefficient_mul": 2 * wave * d,
        "coefficient_fp32_scratch": 8 * r * d,
        "dequant_mul": 2 * payload["weights"] if arm == "B1" else 0,
        "injection_macs": 2 * r * d * d,
        "injection_weight_bytes": 4 * r * d * d,
        "sheet_conversions": 0,
        "contexts": schedule,
    }
