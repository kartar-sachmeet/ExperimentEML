#!/usr/bin/env bash
# Run from the repository root. Keep weights and optional dependencies outside git.
set -euo pipefail
folder=${1:-$(mktemp -d)}
mkdir -p "$folder"
echo "Run directory $folder"
export OMP_NUM_THREADS=5 OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
export PYTHONPATH="$folder/lib"
rev=7ae557604adf67be50417f59c2c2f167def9a775
UV_CACHE_DIR="$folder/cache" uv pip install --python .venv/bin/python --target "$folder/lib" transformers==4.57.3 safetensors==0.6.2
for f in config.json tokenizer.json tokenizer_config.json generation_config.json merges.txt vocab.json model.safetensors; do
    if [ ! -f "$folder/$f" ]; then
        curl --fail --location --retry 2 "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/$rev/$f" -o "$folder/$f.partial"
        mv "$folder/$f.partial" "$folder/$f"
    fi
done
.venv/bin/python -m experiments.eml_lm_scaling.qwen_equivalence "$folder"
.venv/bin/python -m experiments.eml_lm_scaling.qwen_sequences "$folder"
cp "$folder/sequences.json" docs/research/qwen_sequences.json
bash experiments/eml_lm_scaling/equivalence_lane.sh .venv/bin/python -m experiments.eml_lm_scaling.qwen_audit "$folder"
.venv/bin/python -m experiments.eml_lm_scaling.qwen_attention_range "$folder"
.venv/bin/python -m experiments.eml_lm_scaling.qwen_traffic
