"""Collect mapped primitives, routed timing, training and projection assumptions."""
from pathlib import Path
import hashlib
import json
import re

D=Path(__file__).resolve().parent
ROOT=D.parents[2]
read=lambda path:json.loads(path.read_text())
training=read(D/'training.json')
x=read(D/'xcup.json')['design']['num_cells_by_type']
e=read(D/'ecp5_stat.json')['design']['num_cells_by_type']
route=read(D/'route.json')
clock=next(iter(route['fmax'].values()))
logic_luts=sum(n for k,n in x.items() if re.fullmatch('LUT[1-6]',k))
# The emitted RAM32M16 and RAM64M8 macros each occupy eight physical LUTs.
distributed_luts=8*(x.get('RAM32M16',0)+x.get('RAM64M8',0))
lut=logic_luts+distributed_luts
bram=x.get('RAMB36E2',0)+x.get('RAMB18E2',0)/2
resources=dict(LUT=lut,URAM288=x['URAM288'],BRAM36_equivalent=bram)
budget=dict(LUT=1303680,URAM288=960,BRAM36_equivalent=2016)
gpu_path='experiments/runpod_results/eml-lm-cuda/exp1_continuous_eml_lm_v2_runpod_cuda.json'
baseline=read(ROOT/gpu_path)['exp1_pure_eml_circuit']
companion='experiments/exp1_continuous_eml_lm_summary.json'
batch=read(ROOT/companion)['training']['batch_size']
gpu_tps=batch*baseline['steps']/baseline['wall_sec']
cycles=training['cycles']
hz=250_000_000
lm_gates=baseline['dag_gates']
lm_parameters=read(ROOT/companion)['circuit']['trainable_parameters']
def estimate(lanes):
    per_reverse=24*64*hz/cycles['reverse']
    block_rate=lanes*24*hz/sum(cycles.values())
    # Every sweep includes three pipeline drain clocks. Each PC also needs one program fetch.
    batches=(lm_gates+127)//128
    lm_cycles=110*lm_gates+2*batches+69*lm_parameters
    lm_rate=lanes*24*hz/lm_cycles
    return dict(lanes=lanes,reverse_G_EML_bwd_s=lanes*per_reverse/1e9,
                complete_training_G_EML_bwd_s=block_rate*64/1e9,
                complete_fixture_examples_per_s=block_rate,
                eml_lm_predicted_tokens_per_s_compute_ceiling=lm_rate,
                conditional_compute_ceiling_over_4090_wall_rate=lm_rate/gpu_tps,
                projected_resource_use={k:v*lanes for k,v in resources.items()})
limits={k:int(budget[k]//v) for k,v in resources.items() if v}
src=[*D.glob('*.v'),*D.glob('*.hex'),D/'bench.cc',D/'oracle.py',D/'train.py',D/'tables.py',D/'build.sh',
     D/'xcup.json',D/'ecp5_stat.json',D/'route.json',D/'training.json']
critical=next((p for p in route['critical_paths'] if p['from']==p['to']), None)
r={
'round':'B1-B R1','agent_id':'codex','architecture':'Binary32 barrel-SIMD forward, taped log-domain adjoints, binary32 gradient storage and dyadic AdamW',
'scope':'A local training tile, validated in CXXRTL and an ECP5 routed netlist. Ports carry native binary32 words. HBM controller/DMA, full language-model training and neural scaling laws are outside this experiment.',
'architectural_thesis':{'choice':'Keep weights, moments, activations and accumulated cotangents in binary32; use fixed-point log2 only for fractional products and quotients. Native host words and a conventional signed adder simplify cancellation and accumulation at fan-out nodes.',
'cost':'Each forward evaluation writes 68 tape bits per gate/context. A backward gate consumes three sweeps and one fetch. Log/antilog table area and quantization replace dedicated multipliers. A signed-LNS design can store narrower tape but needs its own signed-add correction when contributions cancel; no rival throughput number is assumed.',
'falsification':'The training claim fails if any checked hardware word differs from the integer model, if FP64 gradient or forward relative error reaches 5e-5, if loss reduction is at most 5x, or if final loss differs from AdamW by 2 percent or more. Device-speed projections require a separate routed VU47P build and tiled end-to-end timings.'},
'instruction_interface':{'contexts':24,'maximum_gates':128,'slots':128,'program':'21-bit {dst[6:0], left[6:0], right[6:0]}. Instructions broadcast across lockstep lanes. Each lane serves a distinct 24-example group and parameter state.',
'host':'While idle, kind 0/1 writes binary32 activation/gradient; 2 writes instruction; 3/4/5 write binary32 parameter/m/v. Single synchronous read. Start command 0 executes forward, 1 reverse, 2 reduces and updates the selected parameter slot. Seed output bars between forward and reverse. Initialize input bars before backward. Each optimizer command clears its 24 consumed bars and broadcasts the new weight.',
'step_index':'Host supplies min(positive_step,1023) for LUT bias correction; beyond this index the beta2 tail is below binary32 precision.',
'precision':'Normal finite binary32 interface. Arithmetic flushes underflow and saturates overflow. ROM interpolation and intermediate rounding make these approximate transcendental operations. IEEE NaN, infinity and subnormal propagation are outside the numeric contract. Forward flags nonpositive or nonnormal-small y. Recorded domain faults invalidate a batch.'},
'math':{'forward':'Use equivalent Q10.24 log2 coordinates: byte-slice constant tables convert x to log2(e)*x. Decode y exponent and interpolate log2 mantissa; convert to natural log for forward subtraction. Tape both 34-bit coordinates at forward retirement.',
'reverse':'Interpolate log2(abs(g_z)); add taped x*log2(e) or subtract taped log2(y). Interpolated exp2 restores binary32 deltas with sign, including exact zero seed. No separately stored exp tensor or reciprocal.',
'optimizer':'Binary32 adjacent pair reduction 24->12->6->3, then (a+b)+c. m uses beta1=7/8, v uses beta2=31/32. Form g squared by doubling its log. LUTs hold -log2(1-beta^t). Form corrected sqrt(vhat) first, add epsilon 2^-24 in value space, then divide mhat via a log difference. Decoupled weight decay and learning rate are exponent shifts. This preserves standard epsilon placement.',
'operator_use':'No Verilog multiplication operators, DSP48E2 or MULT18X18D. Interpolation computes partial products by shifted conditional additions; the algorithm still performs numerical products through log-domain arithmetic.'},
'reverse_hazard_proof':{'layout':'Two parity banks each store 128 slots x 12 context pairs. Bank=ctx[0], address=12*slot+floor(ctx/2). Both operands are read in the active parity bank; the other bank can accept a write. All array ports are synchronous. Port A holds its output while writing.',
'cycle_invariant':'Read at edge i. Cell captures the log argument at i+1 and its total at i+2. Commit at i+3 uses the delayed context tag. Three is odd and less than 24. Cycles 24..26 drain before a new phase accesses those slots.',
'alias_and_fanout':'SAVE copies bar[dst,ctx] into a context register before clearing that slot. LEFT reads the prior left bar and commits one addition per context. RIGHT begins after all left commits, so an equal right operand observes the updated left result. Each preceding reverse PC begins after all right commits. This also preserves gradients when dst aliases one or both sources.',
'stress':'Separate directed test reuses slot 127 for 128 PCs; last gate has dst=left=right. Two lanes, positive/zero/negative seeds and distinct context inputs are compared bit by bit.'},
'training':{k:v for k,v in training.items() if k!='trace'},
'fixture':'Two independent 64-gate scalar recurrent EML blocks. Each has one learned shared binary32 weight used at 62 gates. Gate 63 injects a context-specific input; gate 64 uses equal operands. All 64 instructions are live. Targets come from a separate teacher weight. Host computes mean-squared loss and supplies its output cotangent. All gate derivatives, context reductions, moments, bias corrections and parameter updates run in RTL.',
'cancellation_limit':{'a':0.0,'b':2.7182817459106445,'rtl_fixture_word_as_float':5.960464477539063e-8,'fp64':3.0367860004432146e-8,'interpretation':'Directed range regression compares this input to the bit model. Its residual loses relative accuracy. The 5e-5 tolerance is a measured result for the training block, not a uniform relative-error bound on EML.'},
'references':'Integer ROM/quantization oracle for bitwise checks. Separate torch.float64 analytic graph and autograd at observed weights for forward and per-example gradients. Stock torch.optim.AdamW evolves its own weights from the same initialization, lr=1/128, beta1=7/8, beta2=31/32, eps=2^-24, weight_decay=2^-9.',
'mapping':{'one_lane_xcup':dict(**resources,logic_LUT=logic_luts,distributed_RAM_LUT=distributed_luts,DSP48E2=x.get('DSP48E2',0),RAMB18E2=x.get('RAMB18E2',0),RAMB36E2=x.get('RAMB36E2',0)),
'memories':'Four 1536x32 parity arrays (two activation, two bar), one 3072x68 tape, and three 128x32 parameter state arrays. Depth <=4096, width <=72.',
'ecp5_85k_speed6':{'clock_MHz':clock,'utilization':route['utilization'],'synth_MULT18X18D':e.get('MULT18X18D',0),
'critical_path':None if not critical else [critical['path'][0]['from'],critical['path'][-1]['to']],
'reverse_Mgates_s_at_routed_fmax':clock['achieved']*24*64/cycles['reverse'],
'fixture_examples_s_at_routed_fmax':clock['achieved']*1e6*24/sum(cycles.values()),
'conditions':'One lane, CABGA381, unconstrained pin locations, timing-allow-fail. Routed Fmax is a static timing estimate.'}},
'vu47p_250MHz_projection':{'device_budget':budget,'budget_source':'https://docs.amd.com/api/khub/documents/dGU6Y~1b8XPqDFk5ulti6g/content#page=17',
'resource_only_lane_limits':limits,'single_lane':estimate(1),'whole_die_capacity':estimate(min(limits.values())),
'assumptions':'Uses a hypothetical 250 MHz clock and replication of the one-lane mapping. No AWS shell reservation, HBM traffic, placement congestion, inter-lane reduction or host overhead included. Whole-die rate describes independent parameter shards or replicas. Shared-weight data parallelism needs another reduction stage. No VU47P timing closure measured.',
'lm_token_model':f'{lm_gates} gates and {lm_parameters} parameter updates per predicted token, 24 tokens per group. Compute-only mapping requires tiled execution, off-chip tape, live-slot spills and cross-tile gradient transport. Those mechanisms and costs are not measured.'},
'rtx4090_comparison':{'source':gpu_path,'batch_source':companion,'batch_size':batch,'steps':baseline['steps'],'wall_s_rounded':baseline['wall_sec'],
'derived_predicted_tokens_per_s_wall':gpu_tps,'reported_forward_plus_backward_Mgates_s':baseline['throughput_mega_eml_fwd_bwd_gates_per_sec'],
'metric':'One supervised predicted token per example. GPU wall throughput is derived from its rounded runtime. The FPGA language-model figures are modeled compute ceilings; the measured FPGA fixture is smaller and has no vocabulary head. A matched FPGA/GPU LM speedup has not been measured.'},
'reproduction':['.venv/bin/python '+str((D/'tables.py').relative_to(ROOT)),
'bash hardware/eml_training/b1_gpt_barrel_backward/build.sh sim',
'.venv/bin/python hardware/eml_training/b1_gpt_barrel_backward/train.py',
'bash hardware/eml_training/b1_gpt_barrel_backward/build.sh x',
'bash hardware/eml_training/b1_gpt_barrel_backward/build.sh e',
'.venv/bin/python hardware/eml_training/b1_gpt_barrel_backward/thesis.py',
'.venv/bin/pytest tests/test_b1_gpt_barrel_backward.py -v'],
'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(src)}}
(D.parent/'debate'/'r1_b1_gpt_thesis.json').write_text(json.dumps(r,indent=2)+'\n')
