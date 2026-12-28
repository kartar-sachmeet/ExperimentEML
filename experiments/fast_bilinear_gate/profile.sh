#!/bin/bash
set -eu
cd "$(dirname "$0")"
export CARGO_HOME=$PWD/.cargo TMPDIR=$PWD RAYON_NUM_THREADS=1
cargo run --release --locked >trace.log
