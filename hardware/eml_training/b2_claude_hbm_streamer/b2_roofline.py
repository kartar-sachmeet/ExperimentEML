"""Track B2 (Claude): EML-LM training roofline on VU47P HBM2, with the reviewed projection written locally.

Every number carries a grade:
  MEASURED_*  read from an artifact in this directory or computed from repo code
  ANALYTICAL  derived here from stated assumptions
  ASSUMPTION  a stated input with no measurement behind it
  EXTERNAL    a vendor or price figure looked up for this round (source named)

Run from the repo root: .venv/bin/python hardware/eml_training/b2_claude_hbm_streamer/b2_roofline.py
"""
import hashlib, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "reviewed_roofline.json")


# ---------------------------------------------------------------- measured EML gate costs
def measure_gates():
    from experiments.run_exp1_continuous_eml_lm_v2 import EmlDag
    n, dout = 64, 4
    d = EmlDag()
    x = [d.var(i) for i in range(n)]
    k = n
    W = []
    for _ in range(4):
        W.append([[d.var(k + 1 + v * n + j) for j in range(n)] for v in range(dout)])
        k += n * dout
    W.append([d.var(k + 1 + v) for v in range(dout)])
    b = len(d.kind)
    d.signed4(x, W)
    proj = sum(1 for t in d.kind[b:] if t == "e") / (4 * n * dout)
    d = EmlDag()
    q = [d.var(i) for i in range(n)]
    kk = [d.var(1000 + i) for i in range(n)]
    b = len(d.kind)
    d.content(q, kk)
    content = sum(1 for t in d.kind[b:] if t == "e") / n
    d = EmlDag()
    s = [d.var(i) for i in range(n)]
    v = [d.var(1000 + i) for i in range(n)]
    b = len(d.kind)
    d.lse([d.add(a, c) for a, c in zip(s, v)])
    mix = sum(1 for t in d.kind[b:] if t == "e") / n
    return dict(projection_gates_per_weight_term=proj, attention_content_gates_per_pair_dim=content,
                attention_mix_gates_per_pair_dim=mix, measured_with="EmlDag (experiments/run_exp1_continuous_eml_lm_v2.py), din/4 = 64, hash-consed")


# ---------------------------------------------------------------- model shapes
def shapes():
    from experiments.eml_lm_scaling.models import Shape, ladder
    s100 = ladder()[-1]

    def fit(target, layers, d):
        h = 4 * round(((target - 512 * d - 256) / layers - 4 * d * d - 5 * d) / (4 * (2 * d + 1)))
        return Shape(d, h, layers, math.gcd(d, 4))
    out = {"100M": (s100, "models.ladder()[-1] (the repo's 100M rung)"),
           "350M": (fit(350_000_000, 24, 1152), "ASSUMPTION: L = 24, d = 1152, h solved as in models.ladder"),
           "1B": (fit(1_000_000_000, 32, 1600), "ASSUMPTION: L = 32, d = 1600, h solved as in models.ladder")}
    res = {}
    for k, (s, src) in out.items():
        d, h, L = s.width, s.hidden, s.layers
        n_proj = L * (4 * d * d + 2 * d * h) + 256 * d          # Signed4 weights: dout x din per projection + output head
        res[k] = dict(width=d, hidden=h, layers=L, heads=s.heads, N_total=s.total, N_projection_weights=n_proj, source=src)
    return res


# ---------------------------------------------------------------- hardware
HBM_PEAK = 460e9            # EXTERNAL: VU47P 32 pseudo-channels x 14.4 GB/s
HBM_EFF = 0.80              # ASSUMPTION: sustained fraction of peak with mixed read/write
HBM_CAP = 16 * 2**30        # EXTERNAL: AWS F2 instance-type table, 16 GiB HBM per FPGA
PC_BW = 14.4e9
F_CLK = 250e6               # target; no design in this track has Vivado timing at 250 MHz
PRICE = {"aws_aggregator_us_east_1": 1.98, "prompt_figure": 1.65}   # f2.6xlarge $/h
LANE_CASES = {
    "binary32_champion_318_lanes": dict(lanes=318, grade="ANALYTICAL (round 3 case C); binary32 traps on rtx (CA-1)"),
    "trapfree45_150_lanes_vivado_calibrated": dict(lanes=150, grade="ANALYTICAL (round 4A, Yosys LUT / 2.27)"),
    "trapfree45_66_lanes_raw_yosys": dict(lanes=66, grade="ANALYTICAL (round 4A, raw Yosys LUT)"),
}
RTX4090_FP64_GEML = 2.987   # MEASURED_SILICON in earlier rounds, EML gates/s on the GPU
T_SEQ = 512                 # ASSUMPTION: byte-level context
G_BATCH = 524288            # ASSUMPTION: tokens per optimizer step
TOKENS_PER_PARAM = 20       # ASSUMPTION: compute-optimal ratio (Hoffmann et al. 2022)
BWD_FACTOR = 2.0            # ASSUMPTION: backward = 2 x forward EML gates (weight + input gradients)
BATCHES = (24, 96, 384, 1536)


def step_model(sh, g, B, lanes, fused=False):
    """One weight pass over a micro-batch of B tokens (forward + backward), plus the optimizer step
    amortised over G_BATCH tokens."""
    d, L, Np, N = sh["width"], sh["layers"], sh["N_projection_weights"], sh["N_total"]
    per_term = 1.0 if fused else g["projection_gates_per_weight_term"]
    pair = 2.0 if fused else g["attention_content_gates_per_pair_dim"] + g["attention_mix_gates_per_pair_dim"]
    fwd_tok = Np * per_term + L * ((T_SEQ + 1) / 2) * d * pair
    gates = B * fwd_tok * (1 + BWD_FACTOR)
    # HBM bytes per pass (fp32): weights read fwd + bwd, gradient accumulate read+write,
    # one d-vector checkpoint per token per layer (write fwd, read bwd)
    # attention K and V for the sequence each micro-batch attends to (read fwd and bwd)
    kv = 2 * (2 * 4 * T_SEQ * d * L) * math.ceil(B / T_SEQ)
    # Dense DMA schedule streams the complete parameter image, including embedding and bias.
    bytes_pass = 4 * N + 4 * N + 8 * N + 8 * d * L * B + kv
    bytes_opt = (16 + 16 + 4) * N * B / G_BATCH   # read {w,m,v,g}, write {w',m',v',0}, refresh working copy
    byts = bytes_pass + bytes_opt
    t_c = gates / (lanes * F_CLK)
    t_m = byts / (HBM_PEAK * HBM_EFF)
    ai = gates / byts
    balance = lanes * F_CLK / (HBM_PEAK * HBM_EFF)
    return dict(B=B, gates=gates, hbm_bytes=byts, forward_weight_read=4*N, backward_weight_read=4*N,
                gradient_rmw=8*N, checkpoint_roundtrip=8*d*L*B, kv_rereads=kv,
                pass_bytes=bytes_pass, amortized_optimizer_bytes=bytes_opt, arithmetic_intensity_gates_per_byte=ai,
                machine_balance_gates_per_byte=balance, t_compute_s=t_c, t_hbm_s=t_m,
                bound="compute" if t_c >= t_m else "HBM", hbm_utilisation_when_compute_bound=min(1.0, t_m / t_c),
                hbm_pseudo_channels_needed=byts / t_c / (PC_BW * HBM_EFF),
                weight_beat_cycles_per_16_lane_cluster=8 * B * per_term * (1 + BWD_FACTOR) / 16)


def training(sh, g, lanes, B, fpgas=1, fused=False, link_Bps=12e9, phase_s=2e-6):
    """Synchronous data parallel, B local tokens, fixed GLOBAL optimizer batch.
    Stage ZeRO-1 gradient reduce-scatter then updated-weight all-gather. Serialize
    compute, optimizer and ring phases. Overlap HBM and math within each phase.
    Link bandwidth is effective host-staged payload throughput per rank/direction.
    """
    if fpgas<1 or B<1 or link_Bps<=0 or phase_s<0:
        raise ValueError("invalid roofline configuration")
    n = sh["N_total"]
    tokens = TOKENS_PER_PARAM*n
    steps,tail = divmod(tokens,G_BATCH)
    def update(batch):
        local = (batch+fpgas-1)//fpgas  # critical rank for uneven last batch
        full,short = divmod(local,B)
        seconds = hbm = compute = 0.
        for reps,size in ((full,B),(1 if short else 0,short)):
            if reps:
                m = step_model(sh,g,size,lanes,fused)
                compute += reps*m["gates"]
                hbm += reps*m["pass_bytes"]
                seconds += reps*max(m["t_compute_s"],m["pass_bytes"]/(HBM_PEAK*HBM_EFF))
        shard = (n+fpgas-1)//fpgas
        optimizer_bytes = 32*shard + 4*n
        # Sensitivity assumption: one serial 69-cycle B1 update per parameter per lane.
        opt_s = max(optimizer_bytes/(HBM_PEAK*HBM_EFF),69*shard/(lanes*F_CLK))
        ring = 2*(fpgas-1)*4*shard
        # Per-phase staged ring DMA reads and writes. Exclude NIC/host DRAM from HBM.
        comm_s = max(ring/link_Bps,2*ring/(HBM_PEAK*HBM_EFF))+2*(fpgas-1)*phase_s
        return dict(seconds=seconds+opt_s+comm_s,pass_seconds=seconds,optimizer_seconds=opt_s,
                    ring_seconds=comm_s,ring_sent_bytes_per_rank=ring,ring_received_bytes_per_rank=ring,
                    hbm_bytes_critical_rank=hbm+optimizer_bytes+2*ring,optimizer_bytes=optimizer_bytes,
                    pass_bytes=hbm,gates=compute,local_tokens=local)
    full = update(G_BATCH)
    last = update(tail) if tail else None
    t = steps*full["seconds"]+(last["seconds"] if last else 0)
    cap = capacity(sh,B)
    feasible = cap["fits_1_fpga"] if fpgas==1 else cap["zero1_bytes_per_rank"]<=HBM_CAP
    return dict(capacity_feasible=feasible,tokens=tokens,seconds=t,days=t/86400,years=t/86400/365.25,full_steps=steps,
                tail_tokens=tail,full_update=full,last_update=last,assumed_link_Bps=link_Bps,
                assumed_ring_phase_s=phase_s,
                cost_usd={k:t/3600*v*fpgas for k,v in PRICE.items()})


def capacity(sh, B):
    N, d, L = sh["N_total"], sh["width"], sh["layers"]
    state = 16 * N
    copy = 4 * N
    act = 4 * d * L * B                   # one checkpoint vector per token per layer of the micro-batch
    need = state + copy + act
    return dict(fp32_w_m_v_g_bytes=state, working_copy_bytes=copy, checkpoint_bytes=act, total_bytes=need,
                hbm_bytes=HBM_CAP, fits_1_fpga=need <= HBM_CAP, fits_1_fpga_without_working_copy=state + act <= HBM_CAP,
                zero1_bytes_per_rank=12*N + 8*math.ceil(N/8) + act,
                fits_8_fpga_zero1_shard=(12*N + 8*math.ceil(N/8) + act) <= HBM_CAP)


# ---------------------------------------------------------------- measured artifacts
def J(p):
    return json.load(open(os.path.join(HERE, p)))


def cells(p):
    d = J(p)
    c = d["design"]["num_cells_by_type"]
    return dict(LUT=sum(v for k, v in c.items() if re.fullmatch(r"LUT[1-6]", k)),
                FDRE=c.get("FDRE", 0), FF_all=sum(v for k, v in c.items() if k.startswith("FD")),
                CARRY=sum(v for k, v in c.items() if k.startswith("CARRY")),
                LUTRAM=sum(v for k, v in c.items() if k.startswith("RAM") and not k.startswith("RAMB")),
                RAMB18E2=c.get("RAMB18E2", 0), RAMB36E2=c.get("RAMB36E2", 0), URAM288=c.get("URAM288", 0),
                DSP48E2=c.get("DSP48E2", 0))


def star_operators():
    n = 0
    for f in ("eml_hbm2_pingpong_streamer.v", "eml_b2_channel.v"):
        for line in open(os.path.join(HERE, f)):
            code = re.sub(r"\(\*.*?\*\)", "", line.split("//")[0]).replace("@*", "")
            n += code.count("*")
    return n


def main():
    g = measure_gates()
    sh = shapes()
    bench = J("cxxrtl_b2_report.json")
    runs = bench["runs"]
    train = [r for r in runs if r["program"].startswith("train_step")]
    over = [r for r in runs if r["program"].startswith("overlap")]
    synth = {"streamer_only": cells("synth_xcup_streamer.json"), "channel_x1": cells("synth_xcup_array_n1.json"),
             "channel_x4": cells("synth_xcup_array_n4.json")}
    mut = {}
    for m in ("no4k", "rid_ignored", "no_fence"):
        p = os.path.join(HERE, "mutants", f"report_{m}.json")
        if os.path.exists(p):
            rr = json.load(open(p))["runs"]
            mut[m] = dict(caught=all(not r["pass"] for r in rr), runs=len(rr),
                          viol_4k=sum(r["viol_4k"] for r in rr), obs_mismatch=sum(r["obs_mismatch"] for r in rr),
                          mem_mismatch_words=sum(r["mem_mismatch_words"] for r in rr),
                          viol_raw_hazard=sum(r["viol_raw_hazard"] for r in rr))

    def eff(cfg, mode, cpb):
        for r in over:
            if r["cfg"] == cfg and r["program"].endswith(mode) and r["cpb"] == cpb:
                return round(r["compute_eff"], 5)
    overlap = {cfg: {mode: {f"cpb_{c}": eff(cfg, mode, c) for c in (1, 2, 4, 8)}
                     for mode in ("read_weights", "spill_checkpoint", "optimizer_step")}
               for cfg in ("nominal_jitter35_120_stall30", "shared_rw_jitter_stall30")}

    roof = {}
    for name, s in sh.items():
        roof[name] = {"shape": s, "capacity": {f"B_{B}": capacity(s, B) for B in BATCHES}, "lanes": {}}
        for lc, info in LANE_CASES.items():
            per_b = {}
            for B in BATCHES:
                m = step_model(s, g, B, info["lanes"])
                m["training_1_fpga"] = training(s, g, info["lanes"], B)
                m["training_8_fpga_zero1_ring"] = training(s, g, info["lanes"], B, fpgas=8)
                per_b[f"B_{B}"] = m
            roof[name]["lanes"][lc] = dict(grade=info["grade"], per_batch=per_b)
        hyp = {}
        for B in BATCHES:
            m = step_model(s, g, B, 150, fused=True)
            m["training_1_fpga"] = training(s, g, 150, B, fused=True)
            m["training_8_fpga_zero1_ring"] = training(s, g, 150, B, fpgas=8, fused=True)
            hyp[f"B_{B}"] = m
        roof[name]["lanes"]["HYPOTHETICAL_fused_lse_term_unit_150_lanes"] = dict(
            grade="HYPOTHETICAL: one weight term (add + exp + LSE accumulate) per lane per cycle instead of ~46 EML gates; no RTL exists",
            per_batch=hyp)

    # Enumerate integer pass sizes instead of extrapolating the four sampled points.
    for name, shape in sh.items():
        for case, entry in roof[name]["lanes"].items():
            fused = case.startswith("HYPOTHETICAL")
            lanes = 150 if fused else LANE_CASES[case]["lanes"]
            for bandwidth in (PC_BW, HBM_PEAK):
                regimes = []
                for batch in range(1,max(BATCHES)+1):
                    row = step_model(shape,g,batch,lanes,fused)
                    memory_seconds = row["pass_bytes"]/(bandwidth*HBM_EFF)
                    bound = "compute" if row["t_compute_s"]>=memory_seconds else "HBM"
                    if not regimes or regimes[-1]["bound"]!=bound:
                        regimes.append(dict(first_local_tokens=batch,bound=bound))
                entry.setdefault("pass_regimes",{})[str(int(bandwidth))] = regimes

    s100 = sh["100M"]
    gpu_years_100m = TOKENS_PER_PARAM * s100["N_total"] * step_model(s100, g, 1, 1)["gates"] / (RTX4090_FP64_GEML * 1e9) / 86400 / 365.25
    worst_bound = sorted({roof[n]["lanes"][l]["per_batch"][f"B_{B}"]["bound"] for n in roof for l in roof[n]["lanes"] for B in BATCHES})
    min_ratio = min(roof[n]["lanes"][l]["per_batch"][f"B_{B}"]["arithmetic_intensity_gates_per_byte"]
                    / roof[n]["lanes"][l]["per_batch"][f"B_{B}"]["machine_balance_gates_per_byte"]
                    for n in roof for l in roof[n]["lanes"] for B in BATCHES)

    cpbs = [roof[n]["lanes"]["trapfree45_150_lanes_vivado_calibrated"]["per_batch"][f"B_{B}"]["weight_beat_cycles_per_16_lane_cluster"] for n in roof for B in BATCHES]
    cpb_lo, cpb_hi = min(cpbs), max(cpbs)
    cpb_f = min(roof[n]["lanes"]["HYPOTHETICAL_fused_lse_term_unit_150_lanes"]["per_batch"][f"B_{B}"]["weight_beat_cycles_per_16_lane_cluster"] for n in roof for B in BATCHES)

    def yrs(n, l, B, k="training_1_fpga"):
        return round(roof[n]["lanes"][l]["per_batch"][f"B_{B}"][k]["years"], 2)

    res = {
        "round": "B2-R2", "author": "claude-opus", "auditor": "codex-2", "track": "B2 HBM2 weight / checkpoint / optimizer-state streamer",
        "thesis": [
            "HBM2 is not the bottleneck for EML-LM training on VU47P at any batch in {24, 96, 384, 1536}, under the modelled pass traffic: the arithmetic intensity of a weight pass is "
            f"at least {min_ratio:.0f}x the machine balance in every case modelled. A single 14.4 GB/s pseudo-channel per die is more than enough; 32 are not needed.",
            "The streamer delivers the memory side: measured >= 99.98% compute overlap once compute needs <= 1/2 beat per cycle per direction "
            "(<= 1/4 when reads and writes share one beat per cycle), against latency 35-120 cycles and 30% random stalls on every channel. "
            f"EML-LM needs {cpb_lo:.0f} to {cpb_hi:.0f} cycles per weight beat on a 16-lane cluster (B = 24 to 1536, strict EML gates), {cpb_lo / 2:.0f}x to {cpb_hi / 2:.0f}x past that knee; "
            f"even the hypothetical fused-term unit needs {cpb_f:.0f} or more.",
            "The binding constraint is compute: the strict EML decomposition costs about "
            f"{g['projection_gates_per_weight_term']:.1f} EML gates per weight term (measured on the repo's EmlDag), so compute-optimal training of the 100M rung takes "
            f"{yrs('100M', 'trapfree45_150_lanes_vivado_calibrated', 384)} years on one VU47P (150 trap-free lanes, 250 MHz, untimed) and "
            f"{yrs('100M', 'trapfree45_150_lanes_vivado_calibrated', 384, 'training_8_fpga_zero1_ring')} years on eight. "
            "Track B's scaling-law goal (B3) is blocked by gates per term, not by bytes per second.",
            "1B parameters do not fit in one F2 FPGA's 16 GiB HBM with fp32 {w, m, v, g} plus a working copy (20 GB); they fit without the copy (16.0 GB) or with optimizer state sharded across 8 FPGAs.",
        ],
        "prompt_premise_checks": {
            "hbm_capacity": "prompt: 8 GB. AWS F2 instance table: 16 GiB HBM per FPGA (the VU37P is the 8 GB part). Used 16 GiB. EXTERNAL, aws.amazon.com/ec2/instance-types/f2/",
            "price": "prompt: $1.65/h for f2.6xlarge. Price aggregators (Vantage, Holori) list $1.98/h on-demand us-east-1; not confirmed on the AWS price list. Both reported.",
            "burst_length": "prompt: ARLEN up to 255-beat bursts. At 32 B beats a 4 KiB-legal burst is at most 128 beats, and the AMD HBM controller ports are AXI3 (4-bit AxLEN, 16 beats, PG276). The streamer caps bursts at cfg_max_len + 1 (tested at 8, 16 and 128) and always splits at 4 KiB.",
            "arithmetic_intensity": "prompt: >= 96 EML ops per byte at 384 tokens. Measured cost per weight term is ~46 gates forward and ~138 forward + backward, so a 4-byte weight shared by 384 tokens feeds ~13,000 gates per byte; the prompt's conclusion (huge headroom) holds with a far larger margin.",
            "weight_bandwidth_per_cluster": "prompt: 41.7 MB/s per 16-lane cluster. With 138 gates per weight term per token, a 4 G-EML/s cluster at B = 384 consumes 4e9 / (384 x 138) x 4 B = 0.30 MB/s of weights.",
        },
        "design": {
            "rtl": ["eml_hbm2_pingpong_streamer.v", "eml_b2_channel.v"],
            "language": "Verilog-2005, no '*' operator (index arithmetic by shifts, port widths by an add-only constant function)",
            "star_operators_in_rtl": star_operators(),
            "axi": "AXI4 master, 256-bit data, 34-bit address (16 GiB), INCR bursts of 32 B beats, WSTRB all ones",
            "read_engine": "per-tile bursts of min(remaining, cfg_max_len + 1, beats to the next 4 KiB line); 8 outstanding ARs with distinct ARIDs; destination half/offset reserved per ID at issue so RREADY = 1 and out-of-order or interleaved R beats land without a reorder buffer",
            "write_engine": "AW generated as soon as a tile is complete in WBUF; W beats streamed from URAM through an 8-entry FIFO and never wait for AWREADY or WREADY (AXI A3.3.1); AWID 0 so B returns in order; at most 32 writes outstanding",
            "buffers": "RBUF and WBUF, each 4 x b2_uram_sdp (4096 x 64, ram_style ultra, write-only port A, read-only port B, output register, no reset); half = tile[0], so a tile is at most 2048 beats (64 KiB)",
            "fence": "a descriptor flag that holds a tile's reads until every earlier tile's writes are acknowledged; used before checkpoint restore",
            "descriptor_modes": "READ (weights or checkpoint restore), SPILL (activation checkpoint), STEP (optimizer state {w, m, v, g} -> {w', m', v', 0} in place)",
            "stand_in_consumer": "eml_tile_consumer_standin: cfg_cpb cycles per beat models compute intensity; its SPILL and STEP arithmetic is shift/add and is mirrored in b2_model.py and the bench. STEP is momentum + |g| EMA + decoupled weight decay by shifts; it does not divide by sqrt(v) (that is the B1 LNS unit's job)",
        },
        "verification": {
            "grade": "MEASURED_CXXRTL",
            "bench": "bench_hbm2_cxxrtl.cc against an adversarial HBM2 AXI slave; golden = the descriptor program executed sequentially on a copy of memory",
            "all_pass": bench["all_pass"],
            "training_step_program": "28 tiles: 8 forward SPILL (weights -> checkpoints; tile sizes 1 to 2048 beats, base 0x1007E0 not 4 KiB aligned), 8 backward READ of the checkpoints in reverse order (fenced), 8 optimizer STEP tiles in place, 4 fenced re-reads of the updated state",
            "training_step_runs": len(train),
            "training_step_configs": sorted({r["cfg"] for r in train}),
            "totals": {k: sum(r[k] for r in train) for k in ("r_beats", "w_beats", "ar", "aw", "viol_4k", "viol_protocol", "viol_raw_hazard",
                                                          "viol_wlast", "viol_id_reuse", "obs_mismatch", "mem_mismatch_words", "err_flags",
                                                          "out_of_order_bursts", "interleaved_beats", "w_before_aw")},
            "obs_beats_checked": sum(r["obs_beats"] for r in train),
            "max_outstanding_reads": max(r["max_outstanding_reads"] for r in train),
            "tiles_per_run": 28,
            "overlap_sweep": {
                "program": "16 tiles x 2048 beats per mode, no fences; efficiency = busy / (busy + tile-switch + stall) after tile 0",
                "hbm": "latency uniform 35-120 cycles; ARREADY/AWREADY/WREADY low 30% of cycles; RVALID gaps 30%; B delay 10-80 cycles; 16-beat bursts (AXI3 HBM port)",
                "shared_rw": "R and W beats together limited to one per cycle",
                "compute_efficiency": overlap,
                "reading": "cpb = 1 asks for one beat per cycle per direction, above the 0.7 beat/cycle the stalled slave supplies, so the measured 0.705 equals the supply ratio (the roofline, not a stall bug). From cpb = 2 (nominal) or cpb = 4 (shared R/W) efficiency is >= 0.9998.",
            },
            "mutants": mut,
            "mutant_reading": "each deliberate RTL bug is caught: no 4 KiB split -> boundary violations; RID ignored -> corrupted beats; fence removed -> stale checkpoint reads",
        },
        "netlist": {
            "grade": "MEASURED_YOSYS_NETLIST (unplaced, untimed)",
            "commands": "yowasp-yosys synth_xilinx -family xcup -uram; stat -json (run_b2.sh synth)",
            **synth,
            "per_channel_URAM288": synth["channel_x1"]["URAM288"],
            "DSP48E2_total": sum(v["DSP48E2"] for v in synth.values()),
            "reading": "8 URAM288 per channel (RBUF and WBUF, 4 columns each), 0 DSP48E2, 0 block RAM; descriptor table, burst queue and W FIFO in LUTRAM. x4 is exactly 4 x the single channel. CARRY4 is what Yosys emits for xcup.",
        },
        "measured_gate_costs": g,
        "roofline": {
            "assumptions": dict(hbm_peak_Bps=HBM_PEAK, hbm_efficiency=HBM_EFF, hbm_capacity_bytes=HBM_CAP, clock_Hz=F_CLK,
                                seq_len=T_SEQ, tokens_per_optimizer_step=G_BATCH, tokens_per_param=TOKENS_PER_PARAM,
                                backward_factor=BWD_FACTOR, price_usd_per_h=PRICE,
                                bytes_per_pass="16 N_total (dense weights fwd + bwd, gradient read + write, fp32) + 8 d L B (checkpoint write + read) + 16 T d L ceil(B/T) (K and V re-read fwd + bwd)",
                                bytes_optimizer="36 N per optimizer step, amortised over its micro-batches",
                                eight_fpga="ZeRO-1 reduce-scatter plus all-gather, the same payload as a gradient ring all-reduce. No collective/optimizer overlap."),
            "models": roof,
            "bound_set": worst_bound,
            "min_AI_over_balance": min_ratio,
            "rtx4090_fp64_running_the_same_eml_gates_100M_years": round(gpu_years_100m, 1),
        },
        "limits": [
            "communication uses a host-staged effective payload rate per rank/direction; peak per-card PCIe throughput is not guaranteed concurrently",
            "capacity includes the full working copy and one checkpoint per layer; excludes allocator, ring workspace, full activation tape and shell reservations",
            "one-pass KV term assumes two reads of full-sequence K,V per sequence touched. The causal pair count is a mean over a full length-512 sequence; actual token placement affects partial batches",
            "the forward operation proxy omits embedding lookup, bias-only work, FFN activation, normalization and softmax denominators. The byte model streams all parameters including the embedding",
            "1-FPGA times for configurations failing capacity are bandwidth/compute lower-bound scenarios; they would require a different memory schedule",
            "nothing is placed or timed; 250 MHz is a target",
            "the HBM2 slave is a behavioural model; no AMD HBM IP, AXI SmartConnect or AXI4-to-AXI3 converter is in the loop, and the real controller's read/write turnaround and refresh are approximated only by random stalls",
            "the AXI ports are AXI4 with 8-bit AxLEN; on the AMD HBM controller they need an AXI4-to-AXI3 path (or cfg_max_len = 15 plus 4-bit length wiring)",
            "the consumer is a stand-in: real EML lanes, LNS AdamW and the forward/backward schedulers are not attached",
            "backward = 2 x forward EML gates is an assumption; B1 may measure it",
            "the GPU comparison counts EML gates; a GPU running the PyTorch EML-LM uses fused logsumexp kernels and does not pay ~46 gates per term",
            "8-FPGA predictions require measured effective host PCIe bandwidth and topology; the ring assumes 12 decimal GB/s and 2 us per phase",
            "no novelty claim: ping-pong DMA tiling and 4 KiB burst splitting are standard practice",
        ],
    }
    src = ["eml_hbm2_pingpong_streamer.v", "eml_b2_channel.v", "bench_hbm2_cxxrtl.cc", "b2_model.py", "b2_roofline.py", "run_b2.sh",
           "cxxrtl_b2_report.json", "synth_xcup_streamer.json", "synth_xcup_array_n1.json", "synth_xcup_array_n4.json"]
    res["sha256"] = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() for f in src}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps(dict(gates=g, thesis=res["thesis"], synth={k: {kk: v[kk] for kk in ("LUT", "FDRE", "URAM288", "DSP48E2")} for k, v in synth.items()},
                          min_AI_over_balance=min_ratio, bounds=worst_bound, mutants=mut), indent=1))


if __name__ == "__main__":
    main()
