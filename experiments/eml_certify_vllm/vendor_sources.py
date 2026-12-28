"""Copy the audited upstream files (Apache-2.0) into vendor/ and pin them by git blob hash.

    .venv/bin/python experiments/eml_certify_vllm/vendor_sources.py [/tmp/vllm_audit]

Read-only with respect to the checkout. Every copied file must equal the blob that the pinned
commit records for that path, so the audit and its tests do not depend on /tmp.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHA = "f07d2493da770a787c8caae8b927cd43bc2d03b6"
FILES = """
vllm/model_executor/layers/activation.py
vllm/model_executor/layers/layernorm.py
vllm/model_executor/layers/rotary_embedding/base.py
vllm/model_executor/layers/rotary_embedding/common.py
vllm/model_executor/layers/rotary_embedding/yarn_scaling_rope.py
vllm/model_executor/layers/rotary_embedding/ntk_scaling_rope.py
vllm/model_executor/layers/quantization/input_quant_fp8.py
vllm/model_executor/layers/quantization/utils/fp8_utils.py
vllm/model_executor/layers/quantization/utils/quant_utils.py
csrc/activation_kernels.cu
csrc/layernorm_kernels.cu
csrc/pos_encoding_kernels.cu
csrc/cuda_vec_utils.cuh
csrc/type_convert.cuh
csrc/core/cuda_compat.h
csrc/quantization/utils.cuh
csrc/quantization/vectorization.cuh
csrc/quantization/vectorization_utils.cuh
csrc/quantization/w8a8/fp8/common.cu
csrc/quantization/w8a8/fp8/common.cuh
csrc/quantization/w8a8/fp8/per_token_group_quant.cu
csrc/quantization/w8a8/int8/scaled_quant.cu
csrc/cpu/fp8_quant.cpp
tests/kernels/allclose_default.py
""".split()
# Outside the sparse checkout; downloaded from the pinned commit.
IR_FILES = """
vllm/ir/op.py
vllm/ir/ops/activation.py
vllm/ir/ops/layernorm.py
vllm/ir/ops/rotary_embedding.py
vllm/ir/tolerances.py
vllm/kernels/vllm_c.py
vllm/kernels/triton/fused_add_layer_norm.py
""".split()


def git(repo, *args):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(["git", "-C", str(repo), *args], check=True, text=True,
                          capture_output=True, env=env).stdout.strip()


def main(repo):
    assert git(repo, "rev-parse", "HEAD") == SHA, "checkout is not at the pinned commit"
    manifest = {}
    for rel in FILES + IR_FILES:
        dst = HERE / "vendor" / rel
        if rel in FILES:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes((repo / rel).read_bytes())
        want = git(repo, "rev-parse", f"HEAD:{rel}")
        got = subprocess.run(["git", "hash-object", "--no-filters", str(dst)], check=True, text=True,
                             capture_output=True).stdout.strip()
        assert want == got, f"{rel}: {got} is not the pinned blob {want}"
        manifest[rel] = got
    (HERE / "vendor" / "MANIFEST.json").write_text(json.dumps(
        {"repo": "https://github.com/vllm-project/vllm", "sha": SHA, "license": "Apache-2.0",
         "blobs": manifest}, indent=1) + "\n")
    print(f"{len(manifest)} files match {SHA}")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/vllm_audit"))
