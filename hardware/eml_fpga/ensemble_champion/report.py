"""Verify independent measurements and assemble the Round 2 report from artifacts."""
import collections
import hashlib
import json
import math
import re
from pathlib import Path

D = Path(__file__).parent
P = D.parent
N, C, G = (P / ('arch_' + name) for name in ('neon_array', 'claude_lns', 'gpt_hybrid'))
V = D/'refined'
H = V/'physical'

def read(path):
    return json.loads(path.read_text())

def timing(report):
    p = read(report)
    path = next(t['path'] for t in p['critical_paths'] if t['from'].startswith('posedge') and t['from']==t['to'])
    return dict(fmax_mhz=next(iter(p['fmax'].values()))['achieved'],source=path[0]['from'],
                sink=path[-1]['to'],delay_ns=sum(s['delay'] for s in path),
                delay_ns_by_type={t:sum(s['delay'] for s in path if s['type']==t) for t in sorted({s['type'] for s in path})})

programs = read(P/'fixtures/wavefront_programs.json')
neon = read(N/'cxxrtl_sim_report.json')
# Verify that the read-only, flattened CXXRTL stimulus matches the original fixtures.
tokens = iter((G/'vectors.txt').read_text().split())
for name, p in programs.items():
    assert next(tokens)==name
    assert [int(next(tokens)) for _ in range(3)]==[p[k] for k in ('num_vars','num_outputs','dag_gates')]
    for key in ('sample_input','output_slots','golden_fp64_output'):
        assert [float(next(tokens)) for _ in p[key]]==p[key]
    for level in p['levels']:
        for gate in level:
            assert [int(next(tokens)) for _ in gate]==gate
assert next(tokens,None) is None
barriers={}
for name, p in programs.items():
    gates,levels=p['dag_gates'],len(p['levels'])
    clocks=gates+7*levels
    replay=read(D/f'replay_{name}.json')
    assert replay==neon[name]
    assert clocks==replay['cycles']
    old=read(G/'cycles.json')['programs'][name]
    barriers[name]=dict(gates=gates,levels=levels,cycles=clocks,issue_fraction=gates/clocks,
                        round1_GPT_contexts=8,round1_GPT_fill_and_drain_utilization=old['commits']/old['cycles_from_start_through_drain'],
                        round1_GPT_steady_state_CPI=(old['last_commit_edge']-old['first_commit_edge']+1)/old['commits'])
clamp=read(D/'clamp.json')
native_error=max(abs(a-b) for a,b,c in clamp['roots'])
assert abs(native_error-neon['rtx_spheres5']['max_abs_err_vs_fp64'])<1e-9
clamp['changed_output_count']=sum(b!=c for a,b,c in clamp['roots'])
clamp['root_columns']=['fp64','native_floor_2^-22','alternative_floor_2^-32']
claude=read(D/'claude_replay.json')
assert all(program['bit_exact_vs_model'] for program in claude)
stalls=[{k:program[k] for k in ('program','gates','issue_stall_cycles','run_cycles','cpi')} for program in claude[:2]]
mods=read(C/'synth_xcup_stat.json')['modules']
def brams(module):
    count=collections.Counter()
    for child,n in mods[module]['num_cells_by_type'].items():
        if child.startswith('RAMB'):
            count[child]+=n
        elif child in mods:
            for kind,c in brams(child).items(): count[kind]+=c*n
    return count
roms={}
log=(C/'synth_xcup.log').read_text()
for bits,mod in re.findall(r"Parameter \\NAME = \d+'([01]+)\nGenerating RTLIL representation for module `([^`']+)'",log):
    name=int(bits,2).to_bytes(len(bits)//8,'big').decode().split('/')[-1].removeprefix('rom_')
    if name in ('phim','phip'):
        counts=brams(mod)
        roms[name]=dict(counts,equivalent_RAMB18=counts['RAMB18E2']+2*counts['RAMB36E2'])
assert set(roms)=={'phip','phim'}
ca=[
 dict(id='CA-1',target='Neon sequencer',finding='A counter initialized to six consumes seven non-issue edges per level including final drain.',witness=barriers),
 dict(id='CA-2',target='Neon datapath and RTX clamp',critical_path_N8=timing(N/'ecp5_pnr_n8.json'),
      finding='Register-file read, FL32 conversion and 13 shifted terms of a 57-bit sum share a stage. The path endpoints include the conversion before the CSD sum. The 8-lane routed board has a 2048-entry instruction memory; the full RTX replay uses a deeper simulation configuration.',
      csd_implementation_width_bits=57,csd_shifted_terms=13,
      native_RTX_max_abs_error=native_error,ratio_to_gpt_R1=native_error/read(G/'cycles.json')['programs']['rtx_spheres5']['max_abs_error'],
      clamp_replay=clamp),
 dict(id='CA-3',target='Claude single-context scoreboard',issued_program_replay=stalls,
      finding='CPI includes fill and drain. Independent contexts hide the RAW latency when enough independent work is available.'),
 dict(id='CA-4',target='Claude Gaussian subtraction',per_lane_mapped_ROM=roms,
      cancellation=claude[-1],finding='Golden values use the decoded representable RHS. One negative residual rounds to exact zero. The auxiliary near-zero correction table is additional to the two reported ROMs.')]
xcup=[]
for mapping,n in [(m,n) for m in ('m','u','x') for n in (1,4,8)]:
    cells=read(H/f'{mapping}{n}.json')['design']['num_cells_by_type']
    row={k:cells.get(k,0) for k in ('FDRE','RAMB18E2','RAMB36E2','URAM288','DSP48E2')}
    row.update(mapping={'m':'split block RAM and UltraRAM slot banks','u':'UltraRAM slots and program','x':'block RAM slots and distributed program'}[mapping],n_lanes=n,LUT=sum(cells.get(f'LUT{i}',0) for i in range(1,7)),distributed_ram_cells={k:v for k,v in cells.items() if k.startswith('RAM') and not k.startswith('RAMB')})
    row['equiv_ramb18_per_lane']=(row['RAMB18E2']+2*row['RAMB36E2'])/n
    row['equiv_18k_including_URAM_per_lane']=(row['RAMB18E2']+2*row['RAMB36E2']+16*row['URAM288'])/n
    assert row['DSP48E2']==0
    xcup.append(row)
ecp5=[]
for n in (1,4):
    cells=read(H/f'es{n}.json')['design']['num_cells_by_type']
    route=H/f'p{n}.json'
    if n==1:
        route=max([route,H/'seed3.json',H/'seed11.json'],key=lambda f:timing(f)['fmax_mhz'])
    utilization=read(route)['utilization']
    row=dict(n_lanes=n,LUT4=cells['LUT4'],DP16KD=cells['DP16KD'],MULT18X18D=cells.get('MULT18X18D',0),
             placed_TRELLIS_COMB=utilization['TRELLIS_COMB']['used'],placed_TRELLIS_FF=utilization['TRELLIS_FF']['used'],
             route_report=route.name, **timing(route))
    row['peak_million_gates_per_second_at_routed_fmax']=row['fmax_mhz']*n
    assert row['MULT18X18D']==0
    ecp5.append(row)
sim=read(V/'simulation.json')
witness=read(D/'precision.json')['as_built']
for name,run in sim['programs'].items():
    run['utilization_including_fill_and_drain']=run['effective_gates_per_cycle']/4
    run['gate0_events_per_input']=run['gate0_trap_count']/64
    assert run['utilization_including_fill_and_drain']>.999
    assert len(witness[name]['flags'])*64==run['gate0_trap_count']
    assert math.isclose(witness[name]['max_abs_err'],run['max_abs_err_vs_fp64'],rel_tol=1e-10)
assert all(v['permuted_distinct_vectors_checked']==64 and v['steady_state_CPI']==1 for v in sim['programs'].values())
assert all(sim['programs'][k]['max_abs_err_vs_fp64']<1e-4 and sim['programs'][k]['gate0_trap_count']==0 for k in ('jepa_dim4','transformer_s3'))
assert all('*' not in re.sub(r'//[^\n]*','',p.read_text()) for p in [V/'top.v', V/'cell.v'])
assert (D/'eml_champion_ecp5.bit').read_bytes()==(D/'repacked.bit').read_bytes()
assert (D/'decoded.config').stat().st_size>100000 and (D/'eml_champion_ecp5.bit').stat().st_size>100000
inputs=[P/'fixtures/wavefront_programs.json',*sorted((P/'debate').glob('round1*rtl_thesis.json')), N/'ecp5_pnr_n8.json',N/'sim_driver',N/'jepa_dim4.prog.txt',N/'transformer_s3.prog.txt',N/'eml_neon_simd_cluster.v',N/'cxxrtl_sim_report.json',N/'rtx_spheres5.prog.txt',N/'exp2_lut.hex',N/'log2_lut.hex',G/'cycles.json',G/'vectors.txt',G/'ulx3s.lpf',C/'eml_lns_core.v',C/'rtl_sim.cc',C/'lns_model.py',C/'sim_main.cc',C/'prog_jepa_dim4.txt',C/'prog_transformer_s3.txt',C/'synth_xcup_stat.json',C/'synth_xcup.log']
artifacts=[p for p in D.rglob('*') if p.is_file()]
def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
# Whole-device arithmetic only, using budgets given in the Round 1 Neon thesis.
mixed=[r for r in xcup if r['mapping'].startswith('split')]
def scaled(key,n):
    r4,r8=mixed[1:]
    slope=(r8[key]-r4[key])/4
    return math.ceil(r8[key]+(n-8)*slope)
projection={n:{k:scaled(k,n) for k in ('LUT','FDRE','RAMB18E2','RAMB36E2','URAM288')} for n in (250,300,336,350)}
for row in projection.values():
    row['within_stated_LUT_BRAM_URAM_budgets']=(row['LUT']<=1304000 and row['RAMB18E2']+2*row['RAMB36E2']<=4032 and row['URAM288']<=960)
report=dict(architecture='ARCH_ENSEMBLE_BARREL_SIMD_EML',agent_id='codex-1',contexts=16,physical_slots_per_context=336,
 instruction_capacity=18346,slot_read_to_write_edges=15,simd_instruction_memories=1,
 implementation='One host-loaded, shared program. Slot context parity separates two reads from the concurrent write. Binary32 normal numbers with 23 fraction bits, Q31 interpolation, round-to-nearest-even packing, sticky domain/underflow/overflow. Invalid log operands use a flagged 2^-22 fallback. Subnormals flush to zero.',
 cross_model_counterarguments=ca,xcup=xcup,unrouted_mixed_mapping_extrapolation=projection,ecp5=ecp5,cxxrtl=sim, rtx_domain_witness=witness['rtx_spheres5']['flags'],
 bitstream=dict(path='hardware/eml_fpga/ensemble_champion/eml_champion_ecp5.bit',lanes=1,board_clock_mhz=25,unpacked_and_repacked_byte_identical=True,physical_board_tested=False),
 serial_bridge=(V/'board_check.txt').read_text().strip(),
 tradeoffs=['The UltraRAM mapping uses dedicated UltraRAM for slots and instructions. The second Xilinx mapping uses distributed writable program RAM and logic for the coefficients. LUT count is LUT1 through LUT6 only. Distributed RAM primitives are itemized separately. ECP5 uses block RAM for the program and coefficients.',
 'The split mapping assigns one parity bank to UltraRAM and the other to block RAM using copies of the same slot-bank RTL. Program storage uses UltraRAM. UltraRAM is accounted separately and also converted at sixteen 18-Kib units per block.',
 'Whole-device extrapolation uses the 4-to-8-lane incremental slope and Round 1 Neon budgets of 1,304,000 LUTs, 4,032 RAMB18 equivalents and 960 UltraRAM blocks. It excludes shell reservations, inter-SLR routing and timing closure.',
 'RTX domain flag counts include all 64 inputs. Finite outputs after invalid log operands depend on the specified guard convention.',
 'Routed Fmax is static timing on ECP5-85F speed grade 6. The produced single-lane ULX3S bitstream was decoded, with no physical-board run. VU47P lane capacity beyond eight has not been placed or routed.'],
 one_lane_seed_sweep={f.name:timing(f)['fmax_mhz'] for f in [H/'p1.json',H/'seed3.json',H/'seed11.json']},
 retiming_experiments={str(n):timing(D/'retiming'/str(n)/'p1.json') for n in (14,16)},
 targets=dict(memory_le12_all_n4_n8=all(r['equiv_ramb18_per_lane']<=12 for r in xcup if r['n_lanes']>=4),ecp5_80MHz_all_routes=all(r['fmax_mhz']>=80 for r in ecp5),RTX_zero_gate0=not sim['programs']['rtx_spheres5']['gate0_trap_count']),
 sha256={str(p.relative_to(D.parents[2])):digest(p) for p in sorted(set(inputs+artifacts))})
(P/'debate/round2_gpt_champion_and_audit.json').write_text(json.dumps(report,indent=2)+'\n')
