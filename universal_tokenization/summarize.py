import json
from pathlib import Path
import numpy as np

runs=json.loads(Path('results.json').read_text())
def pm(a):
    return f'{np.mean(a):.2f} ± {np.std(a,ddof=1):.2f}'
def avg(a):
    return f'{np.mean(a):.3g}'

lines=['# Retrieval and diagnostics','',
'Numerical observations on 8 runs, 4 complementary folds used twice each. Mean ± sample SD across dependent runs, in percentage points. No independent population confidence interval. See [protocol](EXPERIMENT_LOG.md) for supervision and cost differences. Each direction uses a 64-item gallery. Chance is 1.56 / 7.81 / 15.62 percent. Shared accepts all matches agreeing on every jointly observable factor. QA measures separate factor accuracy on that same subset.','',
'| Arm | Source → target | R1 | R5 | R10 | Reverse R1 | Reverse R5 | Reverse R10 | Shared R1 | QA |',
'|---|---|---|---|---|---|---|---|---|---|']
diag=['','## Latent diagnostics and costs','',
'Means. Rank is exp(entropy of normalized centered squared singular values). Spread is total source variance. Prediction uses paired cosine loss. Reconstruction is squared error summed over normalized pooled source coordinates then averaged over scenes, with a separately fitted decoder. Params counts deployed learned maps excluding target PCA, input means, probes and frozen components. Times include transform where timed, in ms. B reuses precomputed arrays so no fit. Timing varies across runs.','',
'| Arm | Width | Params | Pairs | Rank src / tgt | Spread | Prediction | Reconstruction | Fit + transform ms |',
'|---|---|---|---|---|---|---|---|---|']
for key in runs[0]['arms']:
    arms=[r['arms'][key] for r in runs]
    d=arms[0]
    values=np.array([a['forward']+a['reverse']+[a['shared_r1'],a['transfer_qa']] for a in arms])*100
    lines.append(f"| {key} | {d['source']} → {d['target']} | "+' | '.join(map(pm,values.T))+' |')
    ranks=np.mean([a['rank'] for a in arms],0)
    fields=[avg([a[k] for a in arms]) for k in ['spread','cosine_loss','reconstruction_nmse']]
    ms=avg([a['fit_transform_s']*1000 for a in arms]) if not key.startswith('B') else '–'
    diag.append(f"| {key} | {d['width']} | {d['trainable']} | {d['pairs']} | {ranks[0]:.2f} / {ranks[1]:.2f} | "+' | '.join(fields+[ms])+' |')
lines+=diag+['','## Collision audit and host measurements','',
'Full-grid raw → pooled distinct counts. Ceiling is one correct exact top match per distinct held-out observation of this view against unique captions. Counts are per observation. Ratio compares source bytes to 192 float32s, before metadata. Inference times the common frozen transform plus D applied to an already pooled array (shape test across modalities). Packing includes padding and conversion. MB/s uses output bytes only. These are median CPU timings per row in batches of 256.','',
'| View | Distinct | Test ceiling | Tokens | Raw bytes | Ratio | Inference µs | Pack µs | Pack MB/s |',
'|---|---|---|---|---|---|---|---|---|']
audit=[r['audit'] for r in runs]
for m in ['image','symbol','text','video','audio']:
    d=audit[0][m]
    t=np.median([[a['inference_us'][m],a['packing'][m]['us_row'],a['packing'][m]['output_MB_s']] for a in audit],0)
    lines.append(f"| {m} | {d['raw'][0]['distinct']} → {d['pool'][0]['distinct']} | {d['pool'][1]['ceiling']:.1%} | {d['tokens']} | {d['raw_bytes']} | {d['raw_over_pool32']:.2f} | {t[0]:.2f} | {t[1]:.2f} | {t[2]:.1f} |")
lines+=['','## Checks','']
for key in ['shuffle_mean','local_shuffle_mean','random_gallery_mean']:
    lines.append('- '+key+' R@1/5/10 (%) '+ ' / '.join(pm(col) for col in np.array([a[key] for a in audit]).T*100))
for key in ['signed_log_gap','reflection_max']:
    lines.append(f'- Maximum {key} = {max(a[key] for a in audit):.4g}')
lines.append('- Source identification from B alone (five equally likely modalities), mean '+
             f"{np.mean([list(a['modality_accuracy'].values()) for a in audit]):.2%}")
lines.append('- Local adapter rounded input, weights and output, float sums, mean R1 '+
             f"{np.mean([a['rounded_io_r1'] for a in audit]):.2%}")
lines+=['','## Shape failure and map recovery','',
'Mean D probe accuracy by factor, including hidden motion (chance).','']
for name,acc in zip('shape color count side orientation size motion height'.split(),np.mean([r['arms']['D']['qa_per_factor'] for r in runs],0)):
    lines.append(f'- {name} {acc:.2%}')
lines+=['','| Independent anchors | Mean map Frobenius error | Held-out R1 (%) |','|---|---|---|']
for k in audit[0]['anchor']:
    lines.append(f"| {k} | "+avg([a['anchor'][k]['error'] for a in audit])+' | '+pm([a['anchor'][k]['r1']*100 for a in audit])+' |')
Path('BENCHMARK_RESULTS.md').write_text('\n'.join(lines)+'\n')
