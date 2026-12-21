#!/usr/bin/env bash
# usage: run.sh [--quiet] [--stress SEED] FILE   (see FORMAT.md)
set -euo pipefail
bin=$("$(dirname "$0")/build.sh")
exec "$bin" "$@"
