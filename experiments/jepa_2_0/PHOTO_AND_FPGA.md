# Panoramic retrieval on real photographs

We sampled 36 indoor and 36 outdoor [Poly Haven panoramas](https://polyhaven.com/hdris) under [CC0](https://polyhaven.com/license). Asset IDs, environment, split and image digests are in [the manifest](results/polyhaven.json). The training set has 48 photographs and the held-out set has 24. Each training photograph supplies two independently rotated pairs. Mixed training replaces the second pair with a synthetic room or courtyard. The synthetic control uses 96 generated scenes. All arms see 768 presentations over eight passes. Training uses half-visible quadrant masks and a denser unmasked teacher. Known rotations give exact correspondences. These photographs lack metric depth labels.

Each held-out photograph supplies one Haar rotation. Rotated patches retrieve the nearest upright patch by cosine. The median weights rays by solid angle. The mean gives each of the 128 patch centers equal weight. Lower angles are better. The same views and patch grids are used throughout. Compact models use 16-row student, 24-row teacher and 32-row evaluation images. ViT-L uses 64, 96 and 128 rows respectively. The compact retrieval arms also reduce initial position scale. ViT-L uses its original rotary positions with a rank-16 last-layer update. The frozen prefix is cached for both ViT-L runs. These arms compare practical recipes with distinct pretraining, optimizers and resolutions.

## Accuracy and local training cost

Times include image preparation, backbone loading and feature caching, where applicable. The update column isolates optimization. CPU seconds sum CPU time across threads. RSS is the process high-water mark through training, including runtime and mapped weights. Test evaluation, downloading and upstream pretraining are excluded. Local runs used 16 PyTorch threads and shared the workstation. Timing varies with competing work. Cloud spend was zero. The host denied access to package energy counters.

| Recipe | Median deg | Mean deg | Batch | Trainable | Update wall s | Total wall s | CPU s | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ViT-L C | 64.06 | 70.08 | 8 | 481,792 | 4.45 | 45.35 | 241.88 | 1834.3 |
| ViT-L retrieval | 62.22 | 69.30 | 8 | 481,792 | 4.75 | 41.72 | 237.74 | 1876.6 |
| Dense C | 74.59 | 75.70 | 4 | 6,128 | 8.22 | 9.42 | 7.02 | 376.9 |
| Dense retrieval | 61.99 | 66.38 | 4 | 6,128 | 8.50 | 9.38 | 7.73 | 377.1 |
| EML C | 71.13 | 73.73 | 4 | 6,128 | 34.30 | 35.16 | 30.23 | 376.8 |
| EML retrieval | 61.40 | 65.81 | 4 | 6,128 | 15.31 | 16.10 | 24.57 | 393.1 |
| EML retrieval, half synthetic | 59.12 | 64.52 | 4 | 6,128 | 34.30 | 35.02 | 30.12 | 376.4 |
| EML retrieval, synthetic | 59.94 | 65.73 | 4 | 6,128 | 14.15 | 14.65 | 23.90 | 377.1 |

Mean error reduction and paired 95% bootstrap intervals over photographs, conditional on one training seed. Positive values favor the first recipe.

- ViT-L retrieval versus ViT-L C mean error reduction +0.78 degrees (-0.39 to +1.91).
- EML retrieval versus EML C mean error reduction +7.93 degrees (+3.27 to +12.64).
- EML retrieval versus Dense retrieval mean error reduction +0.58 degrees (-1.26 to +2.42).
- EML retrieval, half synthetic versus EML retrieval mean error reduction +1.29 degrees (-0.59 to +3.20).
- EML retrieval, half synthetic versus EML retrieval, synthetic mean error reduction +1.21 degrees (-0.59 to +2.95).
- EML retrieval versus ViT-L C mean error reduction +4.27 degrees (-1.82 to +10.47).
- EML retrieval, half synthetic versus ViT-L retrieval mean error reduction +4.78 degrees (-1.71 to +11.24).

## Smallest configuration tested

A separate smoke test restricted the process to one logical CPU with no GPU. It trained on eight real pairs for eight passes after preparing the ordinary input pool. RSS measures the working setup. The absolute minimum remains unknown.

| Recipe | Updates | CPU s | Peak MiB |
|---|---:|---:|---:|
| ViT-L C | 8 | 28.20 | 1598.3 |
| ViT-L retrieval | 8 | 26.82 | 1598.1 |
| Dense retrieval | 16 | 1.96 | 377.9 |
| EML retrieval | 16 | 4.02 | 378.0 |

## Paper and FPGA reference points

The authors report 1.74 aggregate GPU-hours for continuous V-JEPA 2.1-L adaptation on four A100s and 0.411 GPU-hours with a 10.09 GiB peak on one RTX PRO 6000 for the shared ViT-L entry. Their run uses 84,992 presentations. These are reported configurations. They do not establish minimum VRAM or provide a same-workload price comparison. [360-JEPA, Table 25](https://deepcybo-physai.github.io/360-JEPA/360-JEPA.pdf)

The [CXXRTL replay](results/lane_replay.json) ran all seven mixed-training student projections on one 32 x 64 test ERP through the repository’s Mode-2 signed exponential lane. It used 720,924 cycles including drains, excluding reset. Peak absolute encoder deviation was 1.82e-06. PyTorch supplied squash, accumulation, bias, attention and other operations. The stored AWS VU47P route uses 0 DSP blocks, 1,639 LUTs and 533 flip-flops. At 250.00 MHz the stream implies 2.8837 ms of lane service and 164.37 microjoules of estimated lane switching energy. [Schedule and assumptions](F2_PROJECTION.md). The calculation excludes host transfers, stalls and all other operations. Physical FPGA throughput, training energy and dollar savings remain unmeasured.

## Reproduction

Run the modules with the local virtual environment from the repository root. The backbone fetch needs the official checkpoint host. The replay needs g++ and the installed Yosys CXXRTL headers.

~~~bash
export OMP_WAIT_POLICY=PASSIVE PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -m experiments.jepa_2_0.real_panoramas
.venv/bin/python -m experiments.jepa_2_0.fetch_backbone
for arm in real dense mixed synthetic vit_c vit_retrieval eml_c dense_retrieval
do
    .venv/bin/python -m experiments.jepa_2_0.photo_benchmark "$arm"
done
for arm in real dense_retrieval vit_c vit_retrieval
do
    taskset -c 0 .venv/bin/python -m experiments.jepa_2_0.photo_benchmark "$arm"
done
.venv/bin/python -m experiments.jepa_2_0.lane_audit
.venv/bin/python -m experiments.jepa_2_0.f2_projection
.venv/bin/python -m experiments.jepa_2_0.photo_report
~~~
