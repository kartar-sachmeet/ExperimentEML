# Matched retrieval transfer to V-JEPA 2.1 ViT-L

Both arms start from the official EMA image encoder. The frozen prefix runs once per view. Each arm learns a rank-16 update to the last MLP output matrix and a masked transformer predictor. The paired runs share initialization, order, quadrant masks and teacher updates. Only the retrieval arm adds the visible-ray contrastive loss at half weight. The native backbone uses rotary positions. The small EML position initialization has no counterpart here.

Each seed uses eight passes over 96 fixed scene pairs at 64 x 128 and 96 x 192. An upright linear ridge probe fits 40 separate scenes. Evaluation uses 48 held-out panoramas at 128 x 256 with one Haar view each. Matching queries the upright view from each rotated patch. The median weights by solid angle. Depth uses exact ray hits, including the courtyard sky dome. The two seeds share test scenes. This local CPU adaptation uses dense AdamW and synthetic data. The paper uses full adaptation and different datasets.

| Arm | Median deg | Mean deg | Depth delta1 % | RMSE m | Rotated mIoU |
|---|---:|---:|---:|---:|---:|
| Frozen | 81.578 | 81.482 | 19.792 | 4.364 | 31.548 |
| 591 C | 81.586 | 81.497 | 19.759 | 4.358 | 31.566 |
| 591 C + retrieval | 81.148 | 81.027 | 19.727 | 4.289 | 31.421 |
| 592 C | 81.595 | 81.511 | 19.808 | 4.365 | 31.529 |
| 592 C + retrieval | 81.148 | 81.039 | 19.922 | 4.265 | 31.756 |

Paired 95% scene-bootstrap intervals for retrieval minus C, conditional on each training seed. Positive delta1 changes and negative error changes favor retrieval.

- 591 delta1 points from -0.505 to +0.472
- 591 mean degrees from -1.034 to +0.099
- 591 RMSE meters from -0.094 to -0.047
- 592 delta1 points from -0.342 to +0.602
- 592 mean degrees from -1.118 to +0.134
- 592 RMSE meters from -0.125 to -0.076

[Official pretrained weights and architecture](https://github.com/facebookresearch/vjepa2) and [360-JEPA protocol](https://deepcybo-physai.github.io/360-JEPA/).
