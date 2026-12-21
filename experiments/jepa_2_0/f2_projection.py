"""Explicit scheduling assumptions for compact JEPA on the F2 target."""
from collections import Counter
import json
from math import ceil
from pathlib import Path

from .lane_audit import ROOT, RESULTS, VENDOR

TRAINER = Path('hardware/eml_training/integrated_b1_b2')


def schedule(lanes,batch,steps,builds,adam_cycles):
    lane = builds['fused_lse_lane']
    trainer = builds['integrated_b1_b2']
    cycles = Counter()

    def charge(kind,work,passes):
        cycles[kind] += passes*(ceil(batch*work/lanes)+4)

    def projection(tokens,din,dout,passes):
        charge('projection',tokens*din*dout*2,passes)
        charge('squash',tokens*din*6,passes)

    def block(q,k,passes):
        for tokens in (q,k,k,q):
            projection(tokens,16,16,passes)
        projection(q,16,32,passes)
        projection(q,32,16,passes)
        charge('attention_squash',6*16*(q+2*k),passes)
        charge('distance_and_pool',q*k*(3*16+4*16+4),passes)
        charge('residual_softplus',q*(2*16+2*32),passes)

    for tokens,passes in ((16,3),(72,1)):
        projection(tokens,48,16,passes)
        block(tokens,tokens,passes)
    block(32,16,3)
    charge('target_interpolation_ln',32*16*16,1)
    charge('weighted_l1',32*16*4,3)
    charge('retrieval',16*32*(2*16+4)+48*16*4,3)
    cycles_per_step = sum(cycles.values())
    adam = ceil(6128/64)*adam_cycles
    ema = 3456
    # One weight/gradient/moment sweep, EMA traffic and activation spills.
    hbm_bytes = 32*6128+12*3456+batch*(24*16*(16+72+32)+8*(16*16+72*72+32*16))
    pcie_bytes = batch*3*4*(16*32+24*48)
    times = dict(lanes=cycles_per_step/(lane['routed_fmax_mhz']*1e6),
                 updates=(adam+ema)/(trainer['routed_fmax_mhz']*1e6),
                 hbm=hbm_bytes/460e9,pcie=pcie_bytes/12e9)
    step_s = sum(times.values())
    seconds = steps*step_s
    return dict(lanes=lanes,steps=steps,batch=batch,cycles_per_step=cycles,
                adam_cycles=adam,ema_cycles=ema,step_seconds=times,step_ms=step_s*1000,
                hbm_bytes=hbm_bytes,pcie_bytes=pcie_bytes,seconds=seconds,
                images_per_second=batch/step_s,envelope_j=75*seconds,
                lane_dynamic_j=cycles_per_step*lanes*steps*lane['dynamic_pj_per_cycle_at_fmax']*1e-12,
                prorated_usd=seconds*1.65/3600)


def main():
    vendor = json.loads(VENDOR.read_text())
    builds = vendor['builds']
    trace = json.loads((RESULTS/'lane_replay.json').read_text())
    samples = json.loads((TRAINER/'cycles.json').read_text())
    adam, = {s['adamw_cycles'] for s in samples}
    cpu = json.loads((RESULTS/'photo_mixed.json').read_text())
    schedules = [schedule(n,b,s,builds,adam) for b,s in ((4,192),(32,2656)) for n in (1,12,364)]
    records = dict(VERIFIED_CXXRTL=trace,MEASURED_VENDOR_VIVADO_2025_2_VU47P=vendor,
                   CALIBRATED_F2_6XLARGE_BOARD_PROJECTION=schedules)
    (RESULTS/'f2_projection.json').write_text(json.dumps(records,indent=2)+'\n')
    lines = ['# AWS F2 calibration for compact JEPA','',
             f"VERIFIED_CXXRTL. The mixed-photo checkpoint produced {trace['cycles']:,} cycles including seven drains. Maximum encoder deviation was {trace['max_encoder_error']:.3g}. The 720,896 output terms provide the reference for the vendor replay.",'',
             'MEASURED_VENDOR_VIVADO_2025_2_VU47P. The [stored implementation results](../aws_f2_results/vu47p_v2_and_b1_b2_collated_metrics.json) describe separate designs. The signed lane reached 250 MHz with zero DSPs and zero setup slack. The 254.07 MHz three-SLR shell contains atomic cores. The integrated B1/B2 design reports 114.97 MHz with negative setup slack of 4.698 ns at its original constraint. Its use here assumes retiming or a relaxed clock. The previous 1,024-term activity capture matched 832 of 3,263 nets. Its estimated 228 pJ per cycle implies %.4f ms and %.2f microjoules for one lane on the projection trace alone.'%(trace['projected_ms'],trace['dynamic_uj']),'',
             'CALIBRATED_F2_6XLARGE_BOARD_PROJECTION. The following scenarios assume independent fused lanes at 250 MHz. The 12 and 364 lane configurations are hypothetical. The second workload scales compact training to the paper’s presentation count and batch size while retaining the compact model and input sizes.','',
             '| Images | Lanes | Step ms | Images/s | Total s | Lane J | 75 W envelope J | Prorated USD |',
             '|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in schedules:
        lines.append(f"| {r['batch']*r['steps']:,} | {r['lanes']} | {r['step_ms']:.3f} | {r['images_per_second']:.1f} | {r['seconds']:.3f} | {r['lane_dynamic_j']:.4f} | {r['envelope_j']:.2f} | {r['prorated_usd']:.7f} |")
    lines += ['', '## Assumptions and comparisons','',
              'The [scheduler](f2_projection.py) rounds each stage up to whole lane cycles and drains four cycles per pass. Student and predictor cost three passes including reverse work. Teacher cost is one pass. Only projection terms have a verified hardware mapping. Squash, L1 attention, normalization, interpolation, retrieval and loss use assumed scalar-operation counts at one operation per lane cycle. Emulating the retrieval dot products on this architecture may cost more. Energy applies the lane estimate across allocated slots. The 75 W scenario includes the lanes.','',
              f"The optimizer charges {adam} cycles per 64 parameters from the two-tile [trainer trace](../../hardware/eml_training/integrated_b1_b2/cycles.json). EMA assumes one cycle per student parameter. The model serializes these stages with idealized 460 GB/s HBM transfers and 12 GB/s PCIe inputs. It excludes host rendering, startup, billing minimums and contention. Costs assume $1.65 per F2 hour. No physical board run was made.",'',
              f"The matched CPU job took {cpu['total']['wall_s']:.2f} wall seconds including preparation and {cpu['loop']['wall_s']:.2f} seconds for updates. [Local measurements](PHOTO_AND_FPGA.md) include the dense and ViT-L controls. The RTX 4090 reference rate of $0.89/hour implies cost parity at 1.65/0.89 times each projected F2 duration. Matched 4090 timing is unavailable. The [paper, Table 25](https://deepcybo-physai.github.io/360-JEPA/360-JEPA.pdf) reports 1.74 A100 GPU-hours for V-JEPA 2.1-L and 0.411 RTX PRO 6000 GPU-hours for the shared ViT-L entry. Model capacity and resolution differ. These rows cannot establish savings on the full model.",'',
              '## Vendor replay pending','',
              'After sourcing Vivado 2025.2, run `tclsh replay_xsim.tcl` from this directory. Generate the stimulus first with the lane audit in [the reproduction steps](PHOTO_AND_FPGA.md). The runner compares every term with CXXRTL and writes results/xsim/photo_lane.saif. An implementation power report must separately import the new activity. The local machine lacks Vivado. No cloud launch is part of the runner.']
    (ROOT/'F2_PROJECTION.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
