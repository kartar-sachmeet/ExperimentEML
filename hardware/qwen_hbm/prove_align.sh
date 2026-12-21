#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
"${YOSYS:-yosys}" -p 'read_slang -j 1 --top align_proof -DQWEN_FAST hardware/qwen_fixed/qf_pe.v hardware/qwen_hbm/tile_bank.sv hardware/qwen_hbm/align_proof.sv;
 prep -top align_proof -flatten; sat -verify -prove mismatch 0 -show-inputs'
