"""Conditional byte ledgers for a tiled LM. The RTL exercises synthetic tile gradients."""
from math import ceil
from pathlib import Path
import json

D = Path(__file__).resolve().parent
MODELS = [('EML-LM-100M',100,12,768),('EML-LM-350M',350,24,1024),('EML-LM-1B',1000,24,2048)]
# One 256-bit AXI port per traffic class at the assumed 250 MHz.
PORT_GBS = 32 * .250
EFF_GBS = .85 * PORT_GBS
COMPUTE_OPS_S = 318 * 250e6 * .95
# Eight independent optimizer lanes. Includes synchronous read/settle, launches,
# 32 shift-add square cycles, 3 64-bit divisions, 32 root cycles and retire.
OPT_CYCLES_PER_BEAT = 265

def ledger(p,layers,width,tokens,resident_tokens):
    """Token-major scheduling; partial gradients spill between token groups."""
    groups = ceil(tokens / resident_tokens)
    return {
        'weight_forward_read': 4*p*groups,
        'weight_rematerialization_read': 4*p*groups,
        'weight_backward_extra_read': 0,  # rematerialized tile stays live into its adjoint
        'adam_w_read': 4*p, 'adam_m_read': 4*p, 'adam_v_read': 4*p,
        'adam_w_write': 4*p, 'adam_m_write': 4*p, 'adam_v_write': 4*p,
        'partial_gradient_read': 4*p*(groups-1),
        'partial_gradient_write': 4*p*(groups-1),
        'boundary_write': 4*layers*width*tokens,
        'boundary_read': 4*layers*width*tokens,
    }

def estimate(p,layers,width,tokens,resident):
    b=ledger(p,layers,width,tokens,resident)
    boundary=b['boundary_read']+b['boundary_write']
    adam=sum(v for k,v in b.items() if k.startswith('adam_'))
    total=sum(b.values())
    t_math=8*p*tokens/COMPUTE_OPS_S
    # Optimizer and checkpoint phases serialize in this controller. Allow overlap
    # of weight reads with compute only. DRAM turnaround and host latency excluded.
    opt_s=ceil(p/8)*OPT_CYCLES_PER_BEAT/250e6
    step=max(t_math,(total-adam-boundary)/(EFF_GBS*1e9))+opt_s+(adam+boundary)/(EFF_GBS*1e9)
    full_tape=16*p*tokens  # two 4-byte intermediates, write and read each
    # Same grouping; full tape eliminates remat. Baseline uses a common optimizer,
    # avoiding an artificial 3x optimizer penalty in the comparison.
    naive=full_tape+3*b['weight_forward_read']+3*b['weight_rematerialization_read']+adam+b['partial_gradient_read']+b['partial_gradient_write']
    return dict(byte_ledger=b,total_bytes=total,channel0_bytes=total-boundary,channel1_bytes=boundary,
                token_groups=ceil(tokens/resident),compute_only_seconds=t_math,
                required_GB_s_at_compute_rate=total/t_math/1e9,optimizer_compute_seconds=opt_s,
                modeled_seconds=step,modeled_GB_s_over_step=total/step/1e9,
                full_spill_comparator_bytes=naive,traffic_reduction_vs_full_spill=naive/total)

def compute_model_metrics(name,params_m,n_layers,d_model,seq_len,batch_tokens,resident_tokens=384):
    if min(params_m,n_layers,d_model,seq_len,batch_tokens,resident_tokens)<=0:
        raise ValueError("Model dimensions and batch sizes must be positive")
    p=int(params_m*1e6)
    single=estimate(p,n_layers,d_model,batch_tokens,resident_tokens)
    replicas=min(8,batch_tokens)
    local=estimate(p,n_layers,d_model,ceil(batch_tokens/replicas),resident_tokens)
    # Ideal ring all-reduce on an assumed independent effective link. Each
    # replica maintains all optimizer state; only local token work is divided.
    collective=2*(replicas-1)/replicas*4*p
    multi=local['modeled_seconds']+collective/12e9
    return dict(model=name,params_M=params_m,n_layers=n_layers,d_model=d_model,seq_len=seq_len,
                batch_tokens=batch_tokens,resident_tokens=resident_tokens,single=single,
                optimistic_one_weight_pass_per_phase=estimate(p,n_layers,d_model,batch_tokens,batch_tokens),
                replicas=replicas,per_replica=local,collective_bytes_per_replica=collective,
                f2_6xlarge_step_time_ms=1000*single['modeled_seconds'],f2_48xlarge_step_time_ms=1000*multi,
                f2_48xlarge_tokens_per_s=batch_tokens/multi)

def main():
    # Logical registered payload, excluding global clock/reset. SLR2's completion
    # traverses both crossings. At SLR1->0 the two checksum returns are distinct.
    up=285+16+1+1
    down21=1+1+12+264+1+32
    down10=down21+1+32
    report={
        'vu47p_silicon_constraints':dict(slls_per_boundary=23040,upward_sll_wires=up,
            downward_sll_wires_by_boundary=[down10,down21],total_sll_wires_per_boundary=max(down10,down21)+up,
            sll_utilization_pct=100*(up+down10)/23040,
            hbm2_peak_GB_s=460,axi_peak_per_port_GB_s=PORT_GBS,assumed_effective_per_port_GB_s=EFF_GBS),
        'assumptions':[
            'Tokens are individual positions; seq_len is metadata and batch_tokens already includes sequence length.',
            'A resident group covers up to 384 token positions. 24 and 384 are sensitivity assumptions, not measured capacities.',
            'Weights are reread for remat. An immediately following backward pass uses the same tile. A separate backward traversal adds 4P bytes per token group.',
            'Global optimizer costs 24P bytes independently of batch. Partial gradients spill once per inter-group boundary. Full-spill comparator reads per-SLR forward/backward weights and uses a single global optimizer.',
            'Compute throughput of 318 lanes, 250 MHz, 95% utilization and 8 ops/param/token is hypothetical. The measured RTL models tile gradients; there is no integrated LM.',
            'Two 32-byte ports cannot sustain the entire 460 GB/s stack. 85% per-port and 12 GB/s effective inter-FPGA link are scenarios. No multi-FPGA collective was run.',
            'The 34-bit byte address interface covers 16 GiB; the 8-bit tile count requires host windowing for large model state. F2 supplies 16 GiB HBM per FPGA; HBM capacity, routing and host transfers require separate validation.',
        ],
        'eml_lm_scaling_models':[compute_model_metrics(*m,1024,4096) for m in MODELS],
        'batch_sensitivity':[compute_model_metrics(*m,1024,b,r) for m in MODELS for b in (24,48,96,192,384,4096) for r in (24,384)],
    }
    (D/'roofline_b2_report.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
