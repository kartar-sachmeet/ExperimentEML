"""Local post-campaign checks. Run with .venv/bin/python -B and no cloud credentials."""
import hashlib
import threading
from unittest.mock import Mock, patch
import json
import math
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
import numpy as np
import torch

EXP = Path(__file__).resolve().parents[1]
ROOT = EXP.parent
RAW = EXP / 'runpod_results'
sys.path.insert(0, str(EXP))
import run_exp1_continuous_eml_lm_v2 as lm

SOLID = 'VERIFIED_SOLID'
CAVEAT = 'VERIFIED_WITH_CAVEAT'
OVER = 'OVERCLAIMED_NEEDS_QUALIFICATION'


def grade(status, finding, **evidence):
    return dict(grade=status, finding=finding, **evidence)


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def probe():
    """Paired small answer-slot experiment using the campaign forward implementation."""
    torch.set_num_threads(1)
    T, dim = 12, 12
    def windows(seed, held):
        stream = lm.make_stream(np.random.default_rng(seed), 640, 2, 2, lm.NAMES_TRAIN,
                                sigma=.25, allow_heldout=held, force_heldout_query=held)
        x, t, y = lm.answer_windows(*stream, T)
        return torch.tensor(x), torch.tensor(t, dtype=torch.float32), torch.tensor(y)
    train = windows(41, False)
    test = windows(42, True)
    rows = []
    for seed in (17, 31, 59):
        batch_gen = torch.Generator().manual_seed(seed)
        indices = torch.randint(len(train[2]), (120, 20), generator=batch_gen)
        for kind in ('linear', 'signed4', 'tropical2'):
            for variant, decay in [('original', 0.), ('matched', 0.), ('matched', .01)]:
                cfg = lm.Cfg(dim, 2, 1, T, kind)
                p = lm.init_params(cfg, seed)
                for t in lm.flat_params(p):
                    t.requires_grad_()
                def output(x, t):
                    return lm.forward(p, cfg, x, t)[:, -1]
                with torch.no_grad():
                    logits = output(train[0][:64], train[1][:64])
                    sd = float((logits - logits.mean(-1, keepdim=True)).std())
                gain = 1 / sd if variant == 'matched' else 1.
                opt = torch.optim.Adam(lm.flat_params(p), lr=.014, weight_decay=decay)
                for ix in indices:
                    x, t, y = (v[ix] for v in train)
                    loss = torch.nn.functional.cross_entropy(gain * output(x, t), y)
                    opt.zero_grad()
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(lm.flat_params(p), 1.)
                    opt.step()
                with torch.no_grad():
                    def predict(x, t):
                        return torch.cat([gain * output(a,b) for a,b in zip(x.split(64), t.split(64))])
                    x,t,y = test
                    pred = predict(x,t)
                    # In "?name" contexts with two bindings the two value positions
                    # are -7 and -4. Swap their digits, keeping query/name and times fixed.
                    assert torch.all(x[:,-2] == lm.STOI['?'])
                    swapped = x.clone()
                    swapped[:,[-7,-4]] = x[:,[-4,-7]]
                    first = x[:,-8] == x[:,-1]
                    assert torch.equal(torch.where(first,x[:,-7],x[:,-4]),y)
                    new_y = torch.where(first,swapped[:,-7],swapped[:,-4])
                    diff = new_y != y
                    new_pred = predict(swapped,t).argmax(-1)
                    correct = pred.argmax(-1) == y
                    rows.append(dict(seed=seed,head=kind,scale=variant,adam_weight_decay=decay,
                        initial_centered_logit_sd=sd,fixed_gain=gain,heldout_accuracy=float(correct.float().mean()),
                        heldout_nll=float(torch.nn.functional.cross_entropy(pred,y)),
                        swapped_both_correct=float((correct[diff] & (new_pred[diff]==new_y[diff])).float().mean()),
                        temperature_argmax_changes=int((pred.argmax(-1)!=(pred/3).argmax(-1)).sum())))
    return rows


def image_check(path):
    raw = path.read_bytes()
    header = re.match(rb'P6\n(\d+) (\d+)\n255\n', raw)
    w,h = map(int,header.groups())
    rgb = np.frombuffer(raw, np.uint8, offset=header.end()).reshape(h,w,3)
    def pct(mask):
        return 100*float(mask.mean())
    seams = {}
    for axis in (0,1):
        delta = np.abs(np.diff(rgb.astype(np.int16),axis=axis)).mean(axis=2)
        lines = delta.mean(axis=1-axis)
        for stride in (8,16,32,64):
            boundary = np.arange(1,len(lines)+1) % stride == 0
            seams[f'axis{axis}_stride{stride}'] = dict(boundary_mean=float(lines[boundary].mean()),
                interior_mean=float(lines[~boundary].mean()),max_boundary_line_mean=float(lines[boundary].max()))
    black = np.all(rgb==0,axis=2)
    return dict(width=w,height=h,file_bytes=len(raw),payload_bytes=rgb.nbytes,sha256=digest(path),
        nonblack_pct=pct(~black),all_channels_below_255_pct=pct(np.all(rgb<255,axis=2)),
        full_white_pct=pct(np.all(rgb==255,axis=2)),channel_histograms=[np.bincount(ch.ravel(),minlength=256).tolist() for ch in rgb.transpose(2,0,1)],
        rgb_percentiles=np.percentile(rgb,[0,1,25,50,75,99,100],axis=(0,1)).tolist(),
        black_8x8_aligned_blocks=int(black.reshape(h//8,8,w//8,8).all(axis=(1,3)).sum()),seam_probes=seams)


TASK_LOGS = (Path.home()/'.gemini/antigravity-cli/brain'/
             '1834512f-9718-483f-b46e-47de5badea59/.system_generated/tasks')


def logged_ledger(log):
    start = log.index('{\n  "mode": "execute"')
    return json.JSONDecoder().raw_decode(log[start:])[0]


def binding_baselines():
    """Regenerate original seeded episodes, with deterministic corpus-aware controls."""
    S = lm.SCALES['runpod']
    tokens, _, ans = lm.make_stream(np.random.default_rng(20261213),S['episodes'],
                                    S['kmin'],S['kmax'],lm.NAMES_TRAIN,sigma=.18)
    # Count only name-digit bindings, including repeated query answers.
    seen = {lm.STOI[n]: set() for n in lm.NAMES_TRAIN}
    for name in seen:
        seen[name].update(tokens[1:][tokens[:-1]==name].tolist())
    digit_ids = {lm.STOI[d] for d in lm.DIGITS}
    missing = {n:digit_ids-choices for n,choices in seen.items()}
    assert all(missing[lm.STOI[n]]=={lm.STOI[d] for d in lm.DIGITS if lm.heldout_pair(n,d)}
               for n in lm.NAMES_TRAIN)
    def split(seed, names, **kw):
        data = lm.make_stream(np.random.default_rng(seed),S['episodes']//8,S['kmin'],S['kmax'],
                              names,sigma=.30,**kw)
        return lm.answer_windows(*data,S['cfg'].n_ctx)
    x,_,y = split(2,lm.NAMES_TRAIN,allow_heldout=True,force_heldout_query=True)
    lookup = []
    for row in x:
        # Walk backwards over the binding triples of the current episode.
        candidates = range(len(row)-5,-1,-3)
        name_at = next(i for i in candidates if row[i]==row[-1])
        lookup.append(row[name_at+1])
    new_x,_,_ = split(4,lm.NAMES_ALL)
    return dict(heldout_windows=len(y), training_episodes=len(ans),
                eligible_digits_per_name={n:len(missing[lm.STOI[n]]) for n in lm.NAMES_TRAIN},
                name_only_smallest_excluded_digit_accuracy=float(np.mean([min(missing[n])==target for n,target in zip(x[:,-1],y)])),
                name_only_expected_uniform_excluded_accuracy=float(np.mean([1/len(missing[n]) for n in x[:,-1]])),
                exact_binding_lookup_accuracy=float(np.mean(lookup==y)),
                unseen_split_unseen_query_fraction=float(np.isin(new_x[:,-1],[lm.STOI['j'],lm.STOI['k']]).mean()))


def fallback_replay():
    """Run the existing accounting branches with an in-memory fake provider and SSH."""
    sys.path.insert(0, str(ROOT/'scripts'))
    import runpod_10usd_runner as runner
    fake = Mock()
    fake.create_pod.side_effect = [dict(id='too-expensive',cost=2.50),
                                   dict(id='replacement',cost=1.09)]
    fake.get_pod.return_value = dict(cost=1.09)
    fake.ssh_endpoint.return_value = dict(status='RUNNING',host='fixture')
    spec = runner.PodSpec('fixture','A100',1.39,5,ephemeral=True,fallback_gpus=('A100','L40S'))
    actions = []
    with patch.object(runner,'rpm',fake), patch.object(runner,'time') as clock, \
         patch.object(runner,'build_ssh_base_cmd',return_value=[]), patch.object(runner,'subprocess') as shell:
        clock.monotonic.side_effect = [10.,11.,20.,80.]
        shell.run.return_value = Mock(returncode=0,stdout='READY')
        assert runner._boot_and_wait_ssh(spec,'','','')
        runner._shutdown_single_pod(spec,'',threading.Lock(),actions)
    return dict(replacement_started=spec.started_at,retained_stop=spec.stopped_at,
                simulated_end=80.,elapsed_at_end=spec.elapsed_hours(80.),accrued=spec.accrued_usd(80.),
                termination_calls=[c.args[0] for c in fake.terminate_pod.call_args_list],shutdown_actions=actions)


def main():
    collated = read(EXP/'runpod_10usd_collated_report.json')
    ledger = read(RAW/'execution_ledger.json')
    markdown = EXP/'RUNPOD_10USD_CAMPAIGN_REPORT.md'
    files = sorted(RAW.glob('*/*.json'))
    roles = {p.stem:read(p) for p in files if p.stem!='continuous_emlrs_summary'}
    matched = {str(p.relative_to(RAW)):read(p)==collated['runpod_role_results'][p.parent.name][p.name] for p in files}
    multi_log = (TASK_LOGS/'task-996.log').read_text()
    lm_log = (TASK_LOGS/'task-1015.log').read_text()
    multi, retry = logged_ledger(multi_log), logged_ledger(lm_log)
    claims = {}
    roles_lm = roles['exp1_continuous_eml_lm_v2_runpod_cuda']
    scale = roles_lm['exp1_v2_compositional_cuda_scale_runpod']
    heads = scale['heads_completed_3_of_3']
    claims['LM split scores'] = grade(CAVEAT,'Single-seed stdout reconstruction after the SSH timeout. The supplied JSON differs from the native summary schema. All 21 split rows match the original stdout. Raw per-example predictions and the trained checkpoint are absent. Seven answer-slot splits per head are transcribed below.',config=scale['config'],scores={k:{s:v for s,v in r.items() if isinstance(v,dict)} for k,r in heads.items()})
    matched_rows = 0
    for name, section in re.findall(r"\[train\] head=(\w+)(.*?)(?=\[train\]|\[ablation\])",lm_log,re.S):
        arm = heads[name + ('_control' if name=='linear' else '_eml')]
        for label, acc, nll, ng in re.findall(r"^\s*(\S+)\s+acc ([.0-9]+) nll ([.0-9]+) \| n-gram ([.0-9]+)",section,re.M):
            label = label.replace('1/3','1_3').replace('0.7','0_7')
            assert arm[label] == dict(accuracy=float(acc),nll_nats=float(nll),ngram_lookup=float(ng))
            matched_rows += 1
    assert matched_rows==21 and '[certify] pure-EML DAG' not in lm_log
    claims['LM split scores'].update(stdout_rows_matched=matched_rows,stdout_source='task-1015.log lines 32-75')
    held = {k:r['heldout_name_digit_pairs']['accuracy'] for k,r in heads.items()}
    claims['LM held-out ratios'] = grade(SOLID,'Arithmetic from the rounded held-out answer-slot accuracies.',ratios={k:v/held['linear_control'] for k,v in held.items()})
    claims['LM split construction'] = grade(CAVEAT,'Training rejects excluded bindings at every binding position. The held-out split forces the query binding into the excluded set. The unseen-name split samples all ten names, so its accuracy pools seen and unseen queries. Dilation and compression reuse the IID episode seed; small accuracy shifts occur at reported precision.',excluded_pairs=[[n,d] for n in lm.NAMES_TRAIN for d in lm.DIGITS if lm.heldout_pair(n,d)])
    claims['LM split construction']['regenerated_baselines'] = binding_baselines()
    claims['LM split construction']['baseline_scope'] = ('The name-only control knows this evaluation split '
        'forces a missing pair and chooses the smallest digit never paired with the query name in training. '
        'It ignores the supplied context. The exact lookup baseline reads the binding in the current episode. '
        'Neither is a learned language model. High held-out accuracy alone cannot demonstrate a copy mechanism.')
    blind = claims['LM split construction']['regenerated_baselines']['name_only_smallest_excluded_digit_accuracy']
    claims['LM split construction']['tropical2_margin_over_split_aware_name_only_pp'] = 100*(held['tropical2_eml']-blind)
    rows = probe()
    means = {}
    for row in rows:
        key = f"{row['head']} {row['scale']} wd={row['adam_weight_decay']}"
        means.setdefault(key,[]).append(row['heldout_accuracy'])
    claims['LM mechanism'] = grade(OVER,'All arms train the same signed4 q/k/v/o architecture separately. Only the readout family changes, along with its parameter count and initialization. LSE weight SD is 2, linear SD is 1/sqrt(128). Adam defaults to zero explicit decay in every campaign arm. A positive post-training temperature preserves argmax; training scale changes gradients. The local controls test sensitivity, not causation in the missing checkpoint.',probe_design='Actual one-layer campaign backbone, d=12, context=12, two bindings, fixed train/test streams, 640 episodes each. Three paired seeds, 120 answer-only batches of 20, fixed LR .014. Matched runs scale initial centered logit SD to one throughout training. Counterfactual swaps exchange both bound values and require both answers correct when the target changes. Counterfactual pairs may be in training support. This differs from full-size all-token training.',seed_accuracies=means,probe_runs=rows)
    claims['LM mechanism']['diagnostic_conclusion'] = (
        'Under campaign-style initialization the small probe put tropical2 first on one of three seeds. '
        'With matched scale, tropical2 exceeded linear on two of three. Adding .01 Adam decay drove '
        'all held-out accuracies to zero. The no-decay original arms answered both sides of the '
        'digit swap correctly on at most 1.2% of changed pairs on average across seeds. '
        'The proxy did not recover the large-run transfer advantage or identify max-plus copy routing.')
    claims['LM pure circuit certification'] = grade(OVER,'The scaled run trained torch.float32 closed forms including attention matmul. The CPU random-linear-target ablation preceded certify() and timed out. Even a completed certify() would check a random tiny whole model and the trained signed4 readout on hidden states. No whole d=128 checkpoint certificate is present.')
    claims['Exp1 legacy reference'] = grade(CAVEAT,'Separate 15,380-gate CPU reverse-mode circuit timed on the GPU host. Its 520 steps, kernel throughput, validation accuracy and three exact rollouts do not benchmark the d=128 CUDA model.',record=roles_lm['exp1_pure_eml_circuit'])
    rtx = roles['exp3_continuous_rtx_tiled_summary']
    hi = rtx['render_1080p_gpu_fp32_sfu']
    img = image_check(next(RAW.glob('rtx-1080p/*1080p*.ppm')))
    claims['RTX pixels'] = grade(SOLID,'Decoded the binary P6 payload and checked its exact dimensions and length. RGB percentiles are in order 0,1,25,50,75,99,100.',**img)
    claims['RTX corruption and seams'] = grade(CAVEAT,'No black pixels or clipped channels were found. There is no strong regular seam signal in the tested grids. The grid tests compare mean absolute 8-bit RGB differences across and away from regularly spaced lines. They do not rule out isolated or irregular artifacts. Integer PPM cannot encode NaN; the exporter clips, composites, gamma-corrects and quantizes the floating image. Source RGBA and per-ray counters were not saved.')
    sec = hi['elapsed_ms']/1000
    gates = hi['active_dag_gates']*hi['rays']
    claims['RTX renderer throughput'] = grade(SOLID,'Synchronized renderer timer includes CPU candidate selection, input packing, GPU submission and readback. File encoding is outside this timer. Gate count is the logical forward DAG work.',seconds=sec,gates=gates,billion_gates_per_s=gates/sec/1e9,compute_only_frame_usd=.89*sec/3600)
    claims['CUDA kernel timing and safety'] = grade(OVER,'No CUDA events, culling timer or per-gate violation counts appear in the RTX summary. Kernel-only time is bounded above by the combined timer, so its logical throughput is at least the reported rate assuming all compiled gates executed. No exact split or strict speedup is measurable. The per-frame price excludes provisioning, encoding, storage and idle time.')
    claims['RTX 256 and culling'] = grade(CAVEAT,'Backend metadata identifies CUDA despite a Vulkan-named JSON field. PSNR uses a unit peak. 256-square precision comparison is top-five vs top-five; the separate 64-square full-scene comparison has nonzero error and top-five was slower there. Multiplication-free refers to the gate circuit; ray selection, GPU intrinsics and image postprocessing are separate.',fp64=rtx['render_256x256_vulkan_fp64'],fp32=rtx['render_256x256_fp32_sfu'],psnr_recomputed=-10*math.log10(rtx['render_256x256_fp32_sfu']['vs_fp64_mse']),culling=rtx['culling_validation_64x64'],register_reduction=18396/336)
    j = roles['exp2_jepa_stochastic_mpc_v2_summary']['round2_v2_suites']
    n = sum(v['trials'] for v in j.values())
    assert all(v['collision_free_rate']==v['success_rate']==1 for v in j.values())
    wilson = lambda trials: [trials/(trials+1.959963984540054**2),1.]
    claims['MPC success'] = grade(CAVEAT,'Success and collision-free rates both equal one in each simulated suite. Wilson intervals assume independent Bernoulli trials with a common probability. The suites reuse trial seeds 500 through 509. The pooled interval is descriptive for these five heterogeneous suites.',trials=n,pooled_wilson_95=wilson(n),per_suite_wilson_95=wilson(10),suites=j)
    local = collated['local_radeon_vulkan_baseline']['exp2_jepa_v2_local']['round2_v2_suites']
    claims['130 Hz whole controller and 5.1x improvement'] = grade(OVER,'Only two chained 6-step GPU rollout calls are timed. CPU force readout, RLS-adapted damped velocity and position integration, obstacle costs, Kalman update and control selection are outside the timer. This hybrid planner uses closed-form physical dynamics. No end-to-end control latency distribution is logged. The 2,250 ticks divided by the 20.425 s whole experiment give about 110 ticks/s including setup.',rollout_hz={k:1000/v['mean_gpu_2seg_rollout_ms'] for k,v in j.items()},matched_radeon_speedups={k:local[k]['mean_gpu_2seg_rollout_ms']/v['mean_gpu_2seg_rollout_ms'] for k,v in j.items()})
    g = roles['exp5_gate0_positive_cone_audit']
    claims['Gate-0 finite sample'] = grade(CAVEAT,'Aggregate counts cover four finite sampled operating boxes in the audit precision. The naive failure rate uses the RTX ray denominator. These counts cannot certify the native fp32 HD frame or a continuum.',rows=sum(v['samples'] for v in g['models'].values()),gates=sum(v['samples']*v['dag_gates'] for v in g['models'].values()),poles=sum(v['pole_violations'] for v in g['models'].values()),beer_lambert=g['positive_cone_corrections_verified']['beer_lambert_compositing_syzygy'],domain=g['global_gate0_metrics'])
    lns = roles['exp4_hardware_lns_stress_summary']
    claims['LNS precision'] = grade(CAVEAT,'Recorded numerical simulation across the sampled models. LNS, fixed-point and analog results are precision models, without measured silicon power, area or hardware error rates.',headline=lns['headline_findings'],invariants=lns['global_invariants'])
    suites={}
    for p in RAW.glob('*/continuous_emlrs_summary.json'):
        suite=read(p)
        suites[p.parent.name]={}
        for k,v in suite['models'].items():
            for label,r in [(k,v)]+([(k+'_rollout',v['rollout_16step'])] if 'rollout_16step' in v else []):
                suites[p.parent.name][label]=dict(Mgates_s=r['throughput_mega_eml_gates_per_sec'],cpu_max_abs_error=r['gpu_cpu_max_abs_err'])
    gr=roles['exp6_gr_joint_diff_guard_v2_summary']
    claims['L40S hardware'] = grade(SOLID,'Both role-4 artifacts and the ledger identify L40S with CUDA. The A100 label is the requested role. L40S has a 1:64 FP64:FP32 peak arithmetic ratio versus A100 1:2. The artifact establishes the selected device; availability at exactly 06:08 is not independently logged here.',gpu=gr['gpu_backend'])
    claims['L40S exact fp64 range'] = grade(OVER,'These are floating-point comparisons on separate continuous benchmarks, not an exact-arithmetic GR guard speed. The advertised error is the transformer row. Other models have larger errors and the RTX throughput exceeds the stated range.',benchmarks=suites)
    faults={}
    for name in ('off_manifold_faults','manifold_tangential_stealth_faults'):
        records=[r for regime in gr['regimes'].values() for r in regime[name].values()]
        faults[name]=[sum(r['tp_count'] for r in records),sum(r['trials'] for r in records)]
    claims['GR detection'] = grade(CAVEAT,'Hits are per injected trajectory after the known onset. Clean false positives are per frame. The clean sequences used to set the differential thresholds are reused for evaluation. Fault variants reuse trajectories. The BKL differential branch uses its explicit era map. No independent clean-set generalization or arbitrary stealth-fault guarantee follows.',metrics=gr['aggregate_metrics'],hits_and_trials=faults)
    pods=ledger['pods']
    total=sum(p['accrued_usd'] for p in pods)
    claims['Spend and runtime'] = grade(OVER,'The headline is an estimate spanning multiple attempts. The cumulative field equals LM cost plus previous runs, and the headline adds the initial tar timeout. The role table also lists RTX and JEPA. Original task-996 ledger confirms the $0.0753 includes RTX and JEPA plus the failed LM attempt. Task-1015 records $1.7928 for the LM-only retry and sets its artifacts_downloaded flag false, whereas the curated ledger says true. Do not sum these fields into a purported invoice. The reported GPU-hours match the LM alone to rounding. The Markdown cap and the active ledger cap disagree.',rows_usd=total,rows_hours=sum(p['elapsed_minutes'] for p in pods)/60,reported_hours=ledger['total_gpu_hours'],wall_minutes_from_epochs=(ledger['finished_epoch_s']-ledger['started_epoch_s'])/60,ledger_total=ledger['total_accrued_usd'],previous=ledger['previous_runs_usd'],cumulative=ledger['cumulative_campaign_usd'],initial_tar_timeout=ledger['initial_tar_timeout_pod_usd'],ledger_cap=ledger['safety_cap_usd'],markdown_cap=9.5)
    claims['Spend and runtime'].update(multi_attempt_cap=multi['safety_cap_usd'],
        multi_attempt_cost=multi['total_accrued_usd'],retry_cost=retry['total_accrued_usd'],
        accounted_GPU_hours_before_initial_timeout_and_missing_L40S=multi['total_gpu_hours']+retry['total_gpu_hours'],
        initial_upload_note='task-979.log shows a 300-second upload timeout. Its $0.064 estimate lacks an itemized receipt. At $0.89/hour five billed minutes would be $0.0742; SSH duration alone does not establish billed seconds.',
        fallback_replay=fallback_replay())
    claims['L40S zero charge'] = grade(OVER,'A successful role with timed GPU work cannot have zero runtime. The ledger serializes rounded durations, omitting start/stop timestamps. One plausible runner failure is retaining stopped_at from an over-price candidate when a later candidate starts. elapsed_hours clamps the resulting negative interval to zero, and the shutdown guard can skip that replacement. The original task-996 ledger already has the zero row, omits the L40S from shutdown_actions, and records it RUNNING in the sweep snapshot. The sweep records the pre-action status and later account snapshots omit the pod. The isolated replay reproduces both the zero and skipped termination. The actual rejected-candidate event and billed seconds remain unlogged. One minute is an illustrative assumption, not a measured billing adjustment.',role=pods[-1]['pod_id'],illustrative_one_minute_usd=pods[-1]['hourly_rate_usd']/60)
    claims['Shutdown snapshot'] = grade(CAVEAT,'The saved account snapshot lists three EXITED pods and no active campaign ID. Only the LM termination appears in shutdown_actions. This snapshot establishes reported state at capture, without proving each historical stop time or a current billing balance.',snapshot=collated['pod_shutdown_verification'])
    claims['Downloaded frames'] = grade(SOLID,'Four PPM files exist, one Full HD, one 256-square, and two small benchmark frames.',files=[dict(path=str(p.relative_to(RAW)),bytes=p.stat().st_size,header=p.read_bytes().split(b'\n',2)[1].decode(),sha256=digest(p)) for p in sorted(RAW.glob('*/*.ppm'))])
    sources=[TASK_LOGS/'task-979.log', TASK_LOGS/'task-996.log', TASK_LOGS/'task-1015.log',markdown,EXP/'runpod_10usd_collated_report.json',RAW/'execution_ledger.json',*files,
             Path(lm.__file__),EXP/'run_exp3_continuous_rtx_tiled.py',EXP/'run_exp2_jepa_stochastic_mpc_v2.py',
             EXP/'run_exp6_gr_joint_diff_guard_v2.py',ROOT/'scripts/runpod_10usd_runner.py',ROOT/'eml-core-rs/src/continuous_train.rs',
             EXP/'run_exp5_gate0_positive_cone_audit.py',EXP/'run_exp4_hardware_lns_stress.py',
             EXP/'run_exp1_continuous_eml_lm.py']
    report=dict(agent_id='codex-1',cloud_spend_usd=0,method='Local saved artifacts, implementation inspection, binary image analysis, and paired CPU experiments.',sources_sha256={str(p.relative_to(ROOT) if p.is_relative_to(ROOT) else p):digest(p) for p in sources},collated_equals_role_artifacts=matched,collated_equals_ledger=ledger==collated['execution_ledger'],claims=claims)
    path=Path(__file__).with_name('post_runpod_codex_audit.json')
    path.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(path, len(claims), 'graded claims')


if __name__=='__main__':
    main()
