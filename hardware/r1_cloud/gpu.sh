#!/bin/bash
set -eo pipefail
nvidia-smi --query-gpu=name,driver_version --format=csv
python -m pip install -q --no-cache-dir transformers==4.48.3 safetensors==0.5.3 'numpy<2'
revision=$(python -c 'from experiments.eml_lm_scaling.deepseek_r1 import REVISION; print(REVISION)')
mkdir -p checkpoint
for f in config.json tokenizer.json tokenizer_config.json model.safetensors; do
  curl --retry 2 --max-time 900 -fsSL "https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B/resolve/$revision/$f" -o "checkpoint/$f"
done
python -m hardware.r1_cloud.gpu
