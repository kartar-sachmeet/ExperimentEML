# AWS F2 calibration for compact JEPA

VERIFIED_CXXRTL. The mixed-photo checkpoint produced 720,924 cycles including seven drains. Maximum encoder deviation was 1.82e-06. The 720,896 output terms provide the reference for the vendor replay.

MEASURED_VENDOR_VIVADO_2025_2_VU47P. The [stored implementation results](../aws_f2_results/vu47p_v2_and_b1_b2_collated_metrics.json) describe separate designs. The signed lane reached 250 MHz with zero DSPs and zero setup slack. The 254.07 MHz three-SLR shell contains atomic cores. The integrated B1/B2 design reports 114.97 MHz with negative setup slack of 4.698 ns at its original constraint. Its use here assumes retiming or a relaxed clock. The previous 1,024-term activity capture matched 832 of 3,263 nets. Its estimated 228 pJ per cycle implies 2.8837 ms and 164.37 microjoules for one lane on the projection trace alone.

CALIBRATED_F2_6XLARGE_BOARD_PROJECTION. The following scenarios assume independent fused lanes at 250 MHz. The 12 and 364 lane configurations are hypothetical. The second workload scales compact training to the paper’s presentation count and batch size while retaining the compact model and input sizes.

| Images | Lanes | Step ms | Images/s | Total s | Lane J | 75 W envelope J | Prorated USD |
|---|---:|---:|---:|---:|---:|---:|---:|
| 768 | 1 | 36.763 | 108.8 | 7.058 | 0.3873 | 529.39 | 0.0032351 |
| 768 | 12 | 4.326 | 924.5 | 0.831 | 0.3875 | 62.30 | 0.0003807 |
| 768 | 364 | 1.475 | 2711.7 | 0.283 | 0.3959 | 21.24 | 0.0001298 |
| 84,992 | 1 | 284.513 | 112.5 | 755.666 | 42.8568 | 56674.93 | 0.3463468 |
| 84,992 | 12 | 25.020 | 1279.0 | 66.454 | 42.8601 | 4984.04 | 0.0304580 |
| 84,992 | 364 | 2.208 | 14492.9 | 5.864 | 42.9817 | 439.83 | 0.0026879 |

## Assumptions and comparisons

The [scheduler](f2_projection.py) rounds each stage up to whole lane cycles and drains four cycles per pass. Student and predictor cost three passes including reverse work. Teacher cost is one pass. Only projection terms have a verified hardware mapping. Squash, L1 attention, normalization, interpolation, retrieval and loss use assumed scalar-operation counts at one operation per lane cycle. Emulating the retrieval dot products on this architecture may cost more. Energy applies the lane estimate across allocated slots. The 75 W scenario includes the lanes.

The optimizer charges 1602 cycles per 64 parameters from the two-tile [trainer trace](../../hardware/eml_training/integrated_b1_b2/cycles.json). EMA assumes one cycle per student parameter. The model serializes these stages with idealized 460 GB/s HBM transfers and 12 GB/s PCIe inputs. It excludes host rendering, startup, billing minimums and contention. Costs assume $1.65 per F2 hour. No physical board run was made.

The matched CPU job took 35.02 wall seconds including preparation and 34.30 seconds for updates. [Local measurements](PHOTO_AND_FPGA.md) include the dense and ViT-L controls. The RTX 4090 reference rate of $0.89/hour implies cost parity at 1.65/0.89 times each projected F2 duration. Matched 4090 timing is unavailable. The [paper, Table 25](https://deepcybo-physai.github.io/360-JEPA/360-JEPA.pdf) reports 1.74 A100 GPU-hours for V-JEPA 2.1-L and 0.411 RTX PRO 6000 GPU-hours for the shared ViT-L entry. Model capacity and resolution differ. These rows cannot establish savings on the full model.

## Vendor replay pending

After sourcing Vivado 2025.2, run `tclsh replay_xsim.tcl` from this directory. Generate the stimulus first with the lane audit in [the reproduction steps](PHOTO_AND_FPGA.md). The runner compares every term with CXXRTL and writes results/xsim/photo_lane.saif. An implementation power report must separately import the new activity. The local machine lacks Vivado. No cloud launch is part of the runner.
