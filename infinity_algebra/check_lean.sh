#!/bin/bash
set -eu
base=$(realpath ../lean)
export LEAN_PATH=$(printf '%s:' "$base"/.lake/packages/*/.lake/build/lib/lean)
lean +leanprover/lean4:v4.19.0 Separation.lean
lean +leanprover/lean4:v4.19.0 ExpLimits.lean
