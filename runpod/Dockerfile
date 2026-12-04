# A100 (fp64) frontier search. CUDA PyTorch base already ships torch+CUDA.
FROM pytorch/pytorch:2.4.0-cuda12.1-cudnn9-runtime

WORKDIR /workspace/eml
COPY . /workspace/eml
RUN pip install --no-cache-dir -e . && pip install --no-cache-dir mpmath

# registry.db ships in the image (170MB). Outputs go to a mounted /outputs volume.
CMD ["bash", "runpod/run.sh"]
