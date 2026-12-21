"""Assemble measured costs and scene-paired uncertainty for real panoramas."""
import json
import numpy as np
from .real_panoramas import ROOT,MANIFEST

RESULTS = ROOT/'results'
ARMS = {'vit_c':'ViT-L C','vit_retrieval':'ViT-L retrieval','dense':'Dense C',
        'dense_retrieval':'Dense retrieval','eml_c':'EML C','real':'EML retrieval',
        'mixed':'EML retrieval, half synthetic','synthetic':'EML retrieval, synthetic'}


def read(key):
    return json.loads((RESULTS/f'photo_{key}.json').read_text())


def main():
    rows = {key:read(key) for key in ARMS}
    n = sum(item['split']=='test' for item in json.loads(MANIFEST.read_text()))
    draws = np.random.default_rng(931).integers(n,size=(10000,n))
    lines = ['# Panoramic retrieval on real photographs','',
             'We sampled 36 indoor and 36 outdoor [Poly Haven panoramas](https://polyhaven.com/hdris) under [CC0](https://polyhaven.com/license). Asset IDs, environment, split and image digests are in [the manifest](results/polyhaven.json). The training set has 48 photographs and the held-out set has 24. Each training photograph supplies two independently rotated pairs. Mixed training replaces the second pair with a synthetic room or courtyard. The synthetic control uses 96 generated scenes. All arms see 768 presentations over eight passes. Training uses half-visible quadrant masks and a denser unmasked teacher. Known rotations give exact correspondences. These photographs lack metric depth labels.','',
             'Each held-out photograph supplies one Haar rotation. Rotated patches retrieve the nearest upright patch by cosine. The median weights rays by solid angle. The mean gives each of the 128 patch centers equal weight. Lower angles are better. The same views and patch grids are used throughout. Compact models use 16-row student, 24-row teacher and 32-row evaluation images. ViT-L uses 64, 96 and 128 rows respectively. The compact retrieval arms also reduce initial position scale. ViT-L uses its original rotary positions with a rank-16 last-layer update. The frozen prefix is cached for both ViT-L runs. These arms compare practical recipes with distinct pretraining, optimizers and resolutions.','',
             '## Accuracy and local training cost','',
             'Times include image preparation, backbone loading and feature caching, where applicable. The update column isolates optimization. CPU seconds sum CPU time across threads. RSS is the process high-water mark through training, including runtime and mapped weights. Test evaluation, downloading and upstream pretraining are excluded. Local runs used 16 PyTorch threads and shared the workstation. Timing varies with competing work. Cloud spend was zero. The host denied access to package energy counters.','',
             '| Recipe | Median deg | Mean deg | Batch | Trainable | Update wall s | Total wall s | CPU s | Peak MiB |',
             '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for key,r in rows.items():
        total = r['total']
        lines.append(f"| {ARMS[key]} | {r['median']:.2f} | {r['mean']:.2f} | {r['batch']} | {r['trainable']:,} | {r['loop']['wall_s']:.2f} | {total['wall_s']:.2f} | {total['cpu_s']:.2f} | {total['peak_rss_mib']:.1f} |")
    lines += ['', 'Mean error reduction and paired 95% bootstrap intervals over photographs, conditional on one training seed. Positive values favor the first recipe.','']
    for a,b in [('vit_retrieval','vit_c'),('real','eml_c'),('real','dense_retrieval'),('mixed','real'),
                ('mixed','synthetic'),('real','vit_c'),('mixed','vit_retrieval')]:
        d = np.array(rows[b]['scene_errors'])-np.array(rows[a]['scene_errors'])
        lo,hi = np.quantile(d[draws].mean(1),[.025,.975])
        lines.append(f'- {ARMS[a]} versus {ARMS[b]} mean error reduction {d.mean():+.2f} degrees ({lo:+.2f} to {hi:+.2f}).')
    lines += ['', '## Smallest configuration tested','',
              'A separate smoke test restricted the process to one logical CPU with no GPU. It trained on eight real pairs for eight passes after preparing the ordinary input pool. RSS measures the working setup. The absolute minimum remains unknown.','',
              '| Recipe | Updates | CPU s | Peak MiB |','|---|---:|---:|---:|']
    for key in ('vit_c','vit_retrieval','dense_retrieval','real'):
        r = read('single_'+key)
        assert r['available_cores']==1 and np.isfinite(r['loss']).all()
        lines.append(f"| {ARMS[key]} | {len(r['loss'])} | {r['total']['cpu_s']:.2f} | {r['total']['peak_rss_mib']:.1f} |")
    lane = json.loads((RESULTS/'lane_replay.json').read_text())
    res = lane['vendor']
    lines += ['', '## Paper and FPGA reference points','',
              'The authors report 1.74 aggregate GPU-hours for continuous V-JEPA 2.1-L adaptation on four A100s and 0.411 GPU-hours with a 10.09 GiB peak on one RTX PRO 6000 for the shared ViT-L entry. Their run uses 84,992 presentations. These are reported configurations. They do not establish minimum VRAM or provide a same-workload price comparison. [360-JEPA, Table 25](https://deepcybo-physai.github.io/360-JEPA/360-JEPA.pdf)','',
              f"The [CXXRTL replay](results/lane_replay.json) ran all seven mixed-training student projections on one 32 x 64 test ERP through the repository’s Mode-2 signed exponential lane. It used {lane['cycles']:,} cycles including drains, excluding reset. Peak absolute encoder deviation was {lane['max_encoder_error']:.3g}. PyTorch supplied squash, accumulation, bias, attention and other operations. The stored AWS VU47P route uses {res['dsp48e2']} DSP blocks, {res['synth_lut_sum']:,} LUTs and {res['synth_ff_sum']} flip-flops. At {res['routed_fmax_mhz']:.2f} MHz the stream implies {lane['projected_ms']:.4f} ms of lane service and {lane['dynamic_uj']:.2f} microjoules of estimated lane switching energy. [Schedule and assumptions](F2_PROJECTION.md). The calculation excludes host transfers, stalls and all other operations. Physical FPGA throughput, training energy and dollar savings remain unmeasured.",'',
              '## Reproduction','',
              'Run the modules with the local virtual environment from the repository root. The backbone fetch needs the official checkpoint host. The replay needs g++ and the installed Yosys CXXRTL headers.','',
              '~~~bash','export OMP_WAIT_POLICY=PASSIVE PYTHONDONTWRITEBYTECODE=1',
              '.venv/bin/python -m experiments.jepa_2_0.real_panoramas',
              '.venv/bin/python -m experiments.jepa_2_0.fetch_backbone',
              'for arm in real dense mixed synthetic vit_c vit_retrieval eml_c dense_retrieval',
              'do','    .venv/bin/python -m experiments.jepa_2_0.photo_benchmark "$arm"','done',
              'for arm in real dense_retrieval vit_c vit_retrieval','do',
              '    taskset -c 0 .venv/bin/python -m experiments.jepa_2_0.photo_benchmark "$arm"','done',
              '.venv/bin/python -m experiments.jepa_2_0.lane_audit',
              '.venv/bin/python -m experiments.jepa_2_0.f2_projection',
              '.venv/bin/python -m experiments.jepa_2_0.photo_report','~~~']
    (ROOT/'PHOTO_AND_FPGA.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
