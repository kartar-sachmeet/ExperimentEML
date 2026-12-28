"""Run vLLM's real `forward_native` code on PyTorch CPU.

`import vllm` needs a full install, so the pinned source is parsed and its class and function
definitions are executed unmodified, with import statements dropped and a few vLLM names stubbed:
CustomOp (nn.Module), current_platform (a CUDA platform), ir.ops (the vendored native IR ops).
CPU PyTorch is not CUDA PyTorch: `forward_native` on a GPU uses other elementary functions.
"""
import ast
import math
from types import SimpleNamespace

import torch
import torch.nn as nn
import torch.nn.functional as F

import upstream as up


class _Platform:
    def __getattr__(self, name):
        if name == "fp8_dtype":
            return lambda: torch.float8_e4m3fn
        return lambda *a, **k: name in ("is_cuda", "is_cuda_alike")


class _CustomOp(nn.Module):
    def __init__(self, *a, **k):
        super().__init__()

    @staticmethod
    def register(*a, **k):
        return lambda cls: cls


def _register_op(fn=None, **_):
    def wrap(f):
        f.maybe_inplace = f
        f.register_input_generator = f.register_fake = lambda g: g
        f.override_tolerance = lambda *a, **k: None
        return f
    return wrap(fn) if fn else wrap


def execute(rel, ns, only=None):
    """Execute definitions of `rel` in `ns`; keep line numbers so tracebacks cite upstream."""
    tree = ast.parse(up.text(rel))
    body = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        # `GroupShape.PER_TOKEN = ...` belongs to GroupShape.
        target = getattr(node, "targets", [node])[0]
        name = getattr(getattr(target, "value", None), "id", None) or getattr(target, "name", None)
        if only is not None and name not in only:
            continue
        body.append(node)
    exec(compile(ast.Module(body, []), rel, "exec"), ns)
    return ns


def _namespace(**extra):
    quiet = SimpleNamespace(warning_once=lambda *a, **k: None, info=lambda *a, **k: None)
    return dict(torch=torch, nn=nn, F=F, math=math, Tensor=torch.Tensor, CustomOp=_CustomOp,
                current_platform=_Platform(), logger=quiet, register_op=_register_op, **extra)


ir_ops = SimpleNamespace()
for _rel in ("activation", "layernorm", "rotary_embedding"):
    _ns = execute(f"vllm/ir/ops/{_rel}.py", _namespace())
    for _k in ("gelu_and_mul_sparse", "rms_norm", "fused_add_rms_norm", "rotary_embedding",
               "rotary_embedding_query_only"):
        if _k in _ns:
            setattr(ir_ops, _k, _ns[_k])
ir = SimpleNamespace(ops=ir_ops)
_rotate = _ns["_rotate"]  # rotary_embedding.py was executed last

# --- activations. Methods only: __init__ binds torch.ops._C, which a CPU torch does not have.
_ACT = "vllm/model_executor/layers/activation.py"
_act = execute(_ACT, _namespace(ir=ir), only={
    "FatreluAndMul", "SiluAndMul", "SituAndMul", "SiluAndMulWithClamp", "MulAndSilu", "GeluAndMul",
    "SwigluOAIAndMul", "NewGELU", "FastGELU", "QuickGELU", "ReLUSquaredActivation", "XIELU"})


def activation(cls, **attrs):
    """x -> cls.forward_native(self, x), with `self` carrying only the attributes the method reads."""
    fn = _act[cls].forward_native
    if cls == "SiluAndMul":  # staticmethod
        return fn
    self = SimpleNamespace(**attrs)
    return lambda x: fn(self, x)


def xielu(dtype):
    """XIELU with its default parameters; __init__ reads torch.get_default_dtype()."""
    old = torch.get_default_dtype()
    torch.set_default_dtype(dtype)
    try:
        return _act["XIELU"]()
    finally:
        torch.set_default_dtype(old)


# --- FP8 helpers
_QU = "vllm/model_executor/layers/quantization/utils/quant_utils.py"


def _quant_utils():
    from collections.abc import Callable, Mapping
    from dataclasses import dataclass, field
    from types import MappingProxyType
    from typing import Any, ClassVar, NamedTuple
    ns = _namespace(Callable=Callable, Mapping=Mapping, MappingProxyType=MappingProxyType, Any=Any,
                    ClassVar=ClassVar, NamedTuple=NamedTuple, dataclass=dataclass, field=field)
    names = {n.name for n in ast.parse(up.text(_QU)).body if hasattr(n, "name")}
    want = {n for n in names if "GroupShape" in n or "group_shape" in n} | {
        "get_fp8_min_max", "scaled_quantize", "group_broadcast", "prep_scale_for_group_broadcast"}
    return execute(_QU, ns, only=want)


quant_utils = _quant_utils()
fp8_utils = execute("vllm/model_executor/layers/quantization/utils/fp8_utils.py", _namespace(),
                    only={"input_to_float8"})
_qf = execute("vllm/model_executor/layers/quantization/input_quant_fp8.py", _namespace(
    is_forward_context_available=lambda: False,
    **{k: quant_utils[k] for k in ("GroupShape", "get_fp8_min_max", "group_broadcast",
                                   "prep_scale_for_group_broadcast")}))
QuantFP8, GroupShape = _qf["QuantFP8"], quant_utils["GroupShape"]


def quant_fp8(group_shape, static=False, use_ue8m0=False):
    """QuantFP8.forward_native bound to the attributes its __init__ would set."""
    self = QuantFP8.__new__(QuantFP8)
    nn.Module.__init__(self)
    self.static, self.group_shape, self.use_ue8m0 = static, group_shape, use_ue8m0
    self.num_token_padding, self.column_major_scales = None, False
    self.is_group_quant = group_shape.is_per_group()
    self.group_size = group_shape.col if self.is_group_quant else None
    return self.forward_native


# --- RoPE
def _rope():
    from contextlib import suppress
    from importlib import import_module
    ns = _namespace(ir=ir, suppress=suppress, direct_register_custom_op=lambda **k: None,
                    import_module=import_module,
                    rocm_aiter_ops=SimpleNamespace(is_triton_rotary_embed_enabled=lambda: False))
    for f in ("common", "base", "yarn_scaling_rope", "ntk_scaling_rope"):
        execute(f"vllm/model_executor/layers/rotary_embedding/{f}.py", ns)
    return ns


rope = _rope()
