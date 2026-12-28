#!/bin/bash
set -euo pipefail
root=$(realpath "${1:?scratch}")
shift
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD:/repo:ro" \
 -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
 -v "$root:/work" -w /work --entrypoint bash ghcr.io/librelane/librelane:3.0.17 \
 /repo/hardware/r2_tile/run.sh "$@"
