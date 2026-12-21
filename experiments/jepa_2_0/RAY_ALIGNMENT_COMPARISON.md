# Direct alignment of visible panorama features

The training ablation adds a cosine-latitude-weighted L1 loss between layer-normalized visible student features and the transported teacher features. A separate ablation reduces the initial scale of learned ERP positions by a factor of sixteen. Position embeddings remain trainable. A retrieval variant contrasts each visible feature with teacher targets from other directions in the same panorama, excluding close neighbors. The contrastive objective runs only during training. Every variant has the same bare encoder, predictor, optimizer and exposure.

## Validation selection

Among conditions meeting the baseline rotated mIoU, selection minimizes mean ray-matching error. All candidates use the original training seed and identical scenes, masks and rotations. Validation scenes differ from the original benchmark and from the confirmation set.

| Training condition | Rotated mIoU | Mean error (degrees) |
|---|---:|---:|
| Baseline | 32.19 | 55.51 |
| Aligned half | 34.85 | 54.68 |
| Aligned full | 36.16 | 53.83 |
| Small position | 40.13 | 51.68 |
| Small position + aligned half | 42.26 | 51.77 |
| Ray retrieval | 37.70 | 51.51 |
| Small position + ray retrieval | 47.02 | 46.15 |

**Small position + ray retrieval** qualified with the lowest validation error.

## Fresh-scene confirmation

| Training seed and condition | Upright mIoU | Rotated mIoU | Polar mIoU | Orientation drop % | Mean error (degrees) | Area-weighted median (degrees) | Depth delta1 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| 591, Baseline | 51.83 | 33.00 | 30.47 | 36.34 | 55.63 | 72.51 | 20.55 |
| 591, Small position + ray retrieval | 62.17 | 44.70 | 42.04 | 28.11 | 45.73 | 43.97 | 19.51 |
| 592, Baseline | 46.57 | 29.95 | 27.97 | 35.69 | 57.93 | 77.87 | 24.54 |
| 592, Small position + ray retrieval | 60.99 | 47.41 | 48.48 | 22.26 | 47.60 | 46.26 | 21.72 |

Paired reductions in mean error use scene-bootstrap intervals conditional on each training seed.

- Seed 591 reduced error by 9.90 degrees (95% interval 7.10 to 12.70).
- Seed 592 reduced error by 10.34 degrees (95% interval 7.30 to 13.41).

## Comparison with the paper

| Published continuous cross-frame condition | Upright mIoU | Rotated mIoU | Polar mIoU | Orientation drop % | Area-weighted median (degrees) | Depth delta1 % |
|---|---:|---:|---:|---:|---:|---:|
| V-JEPA 2.1-L | 48.18 | 46.69 | 38.65 | 3.09 | 19.47 | 74.40 |
| DINOv3-L | 51.60 | 50.04 | 45.36 | 3.02 | 26.99 | 78.19 |

The deployed local student has 3,456 parameters. Its parameter count and inference graph are identical across the tested training variants. The paper lists a 304.68-million-parameter V-JEPA backbone. Neither this comparison nor the software operator count measures board-level energy or throughput.

Table 2 uses pretrained ViT-L backbones adapted on 84,992 panoramic presentations. Local training starts from random weights and uses 960 analytic panorama presentations. For the paper-style correspondence statistic we match rotated queries to upright features under sixteen fixed Haar rotations and take the pooled solid-angle-weighted median. The original local mean uses upright queries against a mix of tilted and Haar views. The paper uses different images, a different patch grid and 3,055,616 correspondence queries. Its polar segmentation selects equator-to-pole transitions. Local polar segmentation includes all rotated polar patches. Absolute scores describe their respective benchmarks. A claim of improvement on the published task requires an evaluation on its images and splits. [360-JEPA, Table 2 and benchmark protocols](https://deepcybo-physai.github.io/360-JEPA/)
