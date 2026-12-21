# Panoramic latent prediction with EML

ExperimentEML’s earlier JEPA predicts continuous robot state and force for MPC. Here a masked patch transformer predicts momentum-teacher features along physical viewing rays. Only its student encoder supplies downstream features. This local analytic benchmark uses newly trained compact encoders. The upstream study uses pretrained vision backbones and different datasets. [360-JEPA paper and project](https://deepcybo-physai.github.io/360-JEPA/)

## Architecture and equations

Equation 1 maps a student ray into the teacher frame by inverse teacher rotation after student rotation. Equation 2 converts longitude and latitude to ERP coordinates. Equation 3 wraps longitude, clamps latitude and layer-normalizes the bilinearly sampled teacher target. Equation 4 measures local ERP deformation via singular values of the chart Jacobian. Equation 5 averages by cosine latitude separately on masked and visible sites, with half weight on visible loss. Equation 6 uses mean absolute feature error. Equation 7 distils a centered, sharpened prototype distribution. Equation 8 bounds cross-view prediction disagreement by the sum of aligned target errors. The matching probe measures the bare encoder empirically.

Training used seed 591, 240 updates and 960 unlabeled scene presentations per condition. Each 16-row student panorama has half of its patches visible in alternating quadrants. The 24-row teacher sees the complete view. The predictor cross-attends from learned site queries and visible residuals. Same-frame controls share architecture, initial EML weights, scenes, masks and exposure. The dense control uses dot-product attention and AdamW. EML projections expand signed exponential differences and attention uses absolute-distance energy with signed exponential value aggregation. Teacher updates subtract the parameter difference shifted by 8 bits.

Frozen probes fit ridge regressions on 64 disjoint upright scenes and evaluate on 80 new scenes with alternating tilted and Haar rotations. Segmentation uses patch-center labels. Polar mIoU uses rotated chart latitude. Both seam probes concatenate horizontal neighbors and differ only in boundary handling. Restoration predicts all clean patch pixels from degraded features. Depth and restoration use rotated test images.

## Frozen readouts

| Condition | Trainable params | Loss first / last | Upright mIoU | Rotated mIoU | Drop % | Polar mIoU | Match deg | Seam recall planar / periodic % | Depth delta1 | RMSE m | PSNR dB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Initialization | 6128 | untrained | 44.34 | 26.18 | 40.96 | 25.06 | 64.28 | 70.78 / 72.29 | 0.228 | 4.762 | 16.28 |
| EML vanilla | 6128 | 0.594 / 0.282 | 46.73 | 26.22 | 43.88 | 24.39 | 63.52 | 71.39 / 60.24 | 0.227 | 4.664 | 16.63 |
| EML shared | 6128 | 0.594 / 0.348 | 50.55 | 29.50 | 41.64 | 26.24 | 60.45 | 74.70 / 62.35 | 0.218 | 4.648 | 17.15 |
| EML cross C | 6128 | 0.647 / 0.523 | 53.22 | 34.14 | 35.85 | 31.75 | 56.51 | 90.66 / 78.01 | 0.212 | 4.606 | 17.78 |
| EML cross P | 6400 | 3.185 / 3.826 | 53.16 | 33.50 | 36.99 | 32.53 | 59.32 | 76.51 / 32.83 | 0.220 | 4.623 | 17.63 |
| Dense cross C | 6128 | 0.750 / 0.786 | 56.64 | 39.63 | 30.03 | 39.21 | 52.97 | 89.46 / 76.51 | 0.230 | 4.565 | 18.30 |

The first and last loss windows follow an evolving momentum teacher. On sampled updates the same batch, teacher and center were also scored just before and just after the optimizer step. The mean fixed-target loss reductions were measured as follows.

- EML vanilla averaged 0.00677.
- EML shared averaged 0.00668.
- EML cross C averaged 0.00573.
- EML cross P averaged 0.07816.
- Dense cross C averaged 0.01004.

Against shared rotation, continuous cross-frame EML gained 4.64 rotated mIoU points and 5.51 polar mIoU points. The dense control reached 39.63 rotated mIoU. The continuous EML model's periodic seam recall was 78.01% versus 90.66% with planar padding.

## Physical-ray matching and ERP deformation

The paired mean reduction in angular error for EML cross C uses scene-bootstrap confidence intervals conditional on the training seed. Positive values favor cross-frame training.

- Against Initialization, 7.76 degrees (4.84 to 10.98).
- Against EML vanilla, 7.01 degrees (4.13 to 10.19).
- Against EML shared, 3.94 degrees (2.04 to 5.97).

Aligned feature cosine by increasing log singular-value ratio. Column headings give mean log ratio within each quintile.

| Condition | 0.14 | 0.42 | 0.64 | 0.88 | 1.33 |
|---|---:|---:|---:|---:|---:|
| Initialization | 0.932 | 0.894 | 0.888 | 0.890 | 0.880 |
| EML vanilla | 0.519 | 0.276 | 0.223 | 0.257 | 0.237 |
| EML shared | 0.572 | 0.361 | 0.317 | 0.342 | 0.328 |
| EML cross C | 0.712 | 0.578 | 0.554 | 0.575 | 0.564 |
| EML cross P | 0.944 | 0.917 | 0.910 | 0.913 | 0.907 |
| Dense cross C | 0.869 | 0.814 | 0.795 | 0.785 | 0.772 |

## Silicon audit

The table reports observed Mode-2 exponential peaks on the sample, pole violations, scalar projection DAG error against fp64, and dispatched floating product operators for the core, EMA and optimizer. The optimizer computes each ROM slope interpolation product with conditional integer shifts and additions. Geometry, loss, probe fitting and automatic differentiation fall outside the core count. This is a software audit.

| Condition | Layers | Peak exp | Poles | DAG gates | Absolute error | Core / EMA / optimizer products | Integer optimizer product ops |
|---|---:|---:|---:|---:|---:|---:|---:|
| EML vanilla | 20 | 2.252 | 0 | 4250 | 6.99e-15 | 0 / 0 / 0 | 0 |
| EML shared | 20 | 2.239 | 0 | 4250 | 1.53e-14 | 0 / 0 / 0 | 0 |
| EML cross C | 20 | 1.914 | 0 | 4250 | 1.19e-14 | 0 / 0 / 0 | 0 |
| EML cross P | 22 | 2.401 | 0 | 4250 | 9.55e-15 | 0 / 0 / 0 | 0 |
