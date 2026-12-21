#!/bin/bash
set -eu
cd "$(dirname "$0")"
export TMPDIR="$PWD"
g++ -std=c++17 -Ofast -march=native -fopenmp-simd -shared -fPIC cpu.cpp -lopenblas -o cpu.so
glslc --target-env=vulkan1.2 -O projection.comp -o projection.spv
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
section("struct Transfers","pub const CUDA_KERNELS_SRC")
print(Path("bridge.rs").read_text().replace('"projection.spv"', '"'+str(Path("projection.spv").resolve())+'"'))
PY
