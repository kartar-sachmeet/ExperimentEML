#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD"
for i in 0 1 2 3; do glslc -O -DVARIANT=$i gemm.comp -o $i.spv; spirv-val $i.spv; done
glslc -O ops.comp -o 4.spv; spirv-val 4.spv
# Reuse the repo Vulkan loader and mapped buffer implementation without
# rebuilding the whole crate or modifying its shader table on disk.
python -B - <<'PY' | rustc --edition=2021 -Awarnings -O --crate-type cdylib -o gpu.so -
from pathlib import Path
s = Path("../../eml-core-rs/src/gpu.rs").read_text()
def section(a,b):
    print(s[s.index(a):s.index(b,s.index(a))])
section("use std::{","#[derive(Debug)]")
section("// One dispatch","const GLSL:")
section("fn checked(","fn spirv(")
s = s.replace("if features.shaderFloat64", "if props.vendorID != 0x1002 || props.deviceType != 2 || features.shaderFloat64")
# The original loader changes memory type for certain shader IDs. Our five
# pipelines share resident weights, even in isolated contraction probes.
old="matches!(j.kind, Kernel::CopyRegs | Kernel::RealWave)"
assert s.count(old)==1
s=s.replace(old,"true")
section("struct Transfers","pub const CUDA_KERNELS_SRC")
print(Path("bridge.rs").read_text().replace("BINARY_PATH",str(Path.cwd())))
PY
