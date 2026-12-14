"""Collect Stage 4A evidence from the completed local tool runs."""
from pathlib import Path
import hashlib,json,re
D=Path(__file__).resolve().parent
P=D.parent
root=P.parent.parent
load=lambda p: json.loads(p.read_text())
rtl=[D/'champion_v2_top.v',D/'champion_v2_cell.v']
for f in rtl:
    code=re.sub(r'\(\*.*?\*\)|//[^\n]*','',f.read_text(),flags=re.S)
    assert '*' not in code
rows=[]
for n in (2,4,16):
    c=load(D/f'x{n}.json')['design']['num_cells_by_type']
    row={k:c.get(k,0) for k in ('FDRE','RAMB18E2','RAMB36E2','URAM288','DSP48E2')}
    row.update(lanes=n,LUT=sum(c.get('LUT'+str(i),0) for i in range(1,7)))
    assert row['URAM288']==5+2*n and row['DSP48E2']==0
    row['equiv_BRAM18_per_lane']=(row['RAMB18E2']+2*row['RAMB36E2'])/n
    assert row['equiv_BRAM18_per_lane']==4
    rows.append(row)
ec=load(D/'ecp5_stat_n2.json')['design']['num_cells_by_type']
ep=load(D/'ecp5_route_n2.json')
path=next(p['path'] for p in ep['critical_paths'] if p['from']==p['to'] and p['from'].startswith('posedge'))
assert ec.get('MULT18X18D',0)==0
sim=load(D/'cxxrtl.json')
assert len(sim['runs'])==24
for r in sim['runs']:
    assert r['steady_state_CPI']==1
    if r['suite'] in ('canonical','adjacent_binary32'):
        assert r['max_abs_err_vs_fp64']<=3e-6
    if r['fixture']!='rtx_spheres5':
        assert r['gate0_events']==0
# Read the expected tuples used by the CXXRTL checker, indexed by logical
# input id (lane*24 + context). Preserve the full lane/context fault oracle.
it=iter((D/'vectors.txt').read_text().split())
masks={}
for _ in range(3):
    name=next(it);nv,no,ng=(int(next(it)) for _ in range(3))
    for i in range(no+3*ng):next(it)
    for suite in ('canonical','adjacent_binary32','last_coordinate','first_coordinate'):
        for i in range(96*(nv+2*no)):next(it)
        events=int(next(it))
        by_pc={}
        for i in range(events):
            pc,token=int(next(it)),int(next(it))
            by_pc[pc]=by_pc.get(pc,0)|(1<<token)
        if name=='rtx_spheres5':
            masks[suite]={pc:f'{bits:024x}' for pc,bits in by_pc.items()}
assert next(it,None) is None
files=list(D.glob('*'))
files += [P/'fixtures/wavefront_programs.json',P/'debate/final_post_vivado_afi_blueprint.json',P/'debate/round3_post_vivado_claude.json',P/'debate/round3_post_vivado_gpt.json',P/'ensemble_champion/top.v',P/'ensemble_champion/cell.v']
files+=list((P/'ensemble_champion').glob('*.hex'))+list((P/'ensemble_champion/refined').glob('*.hex'))
def sha(f):
    with f.open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()
out=dict(stage='4A',agent='codex',architecture='ARCH_CHAMPION_V2_BINARY32_URAM',
 fixes=dict(E1='Five explicitly independent 4096x27 synchronous program banks with ram_style=ultra and cascade_height=1, registered bank selector and registered decoded instruction. Legal PC 0..18345. No synthesized program RAMB36 remains in the xcup netlist.',
 E2='NO_CHANGE port A uses a common read/write address mux with mutually exclusive write and read-enable. Port B reads independently. Both memory outputs are registered inside the bank; hostout taps only those registered values. Each adjacent pair of lanes shares one two-read-port log ROM and one exp ROM. Output-register absorption into Vivado OREGs requires vendor inspection.',
 E3='Both interpolators register four partial-product groups and the anchor, then perform the final sum and rounding. The split preserves the signed curvature bias and every accumulator bit.',
 E4='24 contexts, 17 rising edges from operand read to writeback. Bank = context modulo 2; index = 12*slot + floor(context/2). Writeback is in the sibling bank, seven edges before that context can read its immediately dependent next instruction.'),
 interface=dict(parameters='Even N_LANES from 2 through 16; synthesized 2, 4 and 16.',host='lane[3:0]; hostaddr[13:5] slot, [4:0] context (0..23); hostout valid after two rising edges with lane held. Load when idle. Inputs are finite normal binary32 or zero; subnormals flush in the arithmetic.',commit='Sample commit_valid at the write edge. commit_pc[14:0], commit_ctx[4:0], lane_gate0, lane_ovf and lane_udf identify each retiring instruction and its per-lane events. Masks are zero when commit_valid is low. Reset is synchronous.'),
 xcup=rows,equations=dict(URAM288='5 shared program + 2 per lane',RAMB18E2='1 private conversion block per lane + 6 per lane pair = 4*N',RAMB36E2=0,DSP48E2=0,active_verilog_multiply_operators=0,slot_words_per_parity=4032,source='Yosys synth_xilinx -family xcup -uram. Vivado may pack other small coefficient tables into BRAM.'),
 ecp5=dict(lanes=2,part='ECP5-85F CABGA381 speed 6',LUT4=ec['LUT4'],FF=ec['TRELLIS_FF'],DP16KD=ec['DP16KD'],MULT18X18D=0,clock=ep['fmax'],critical_source=path[0]['from'],critical_sink=path[-1]['to'],route='Unconstrained package pin placement, timing-allow-fail at 100 MHz; a resource and routing check.'),
 verification=sim,rtx_gate0_logical_token_bitsets_hex=masks,bitset_decode='At PC key, bit 24*lane+ctx identifies the logical input. For rotation r, physical token (logical-r) modulo 96 receives that input. Every PC/context mask, including zeros, was checked at retirement.',
 coverage='96 neighboring binary32 vectors use seven independently varied normal coordinates stepped by one ULP. Two additional 96-vector sweeps vary the first or last coordinate by (id-47.5)*1e-5. All three fixtures use two physical assignments, rotations 0 and 31. Independent integer-domain reference supplies bit-exact output words and gate event locations; FP64 evaluates the slot DAG on distinct inputs. The canonical run compares the supplied golden outputs.',
 limitations=['The 3e-6 maximum-error target passes on all canonical and adjacent-binary32 vectors. Wider sweeps reach 4.061e-6 on JEPA and 5.264e-6 on RTX; this target is input dependent.', 'VU47P 250 MHz setup and hold for v2 are unverified. Vivado is unavailable locally. The previous Vivado route measured v1. signoff.tcl is supplied for the v2 OOC check; deployed-shell timing requires the linked route.'],
 hashes_sha256={str(f.relative_to(root)):sha(f) for f in sorted(files) if f.is_file()})
(P/'debate/round4a_gpt_champion_v2.json').write_text(json.dumps(out,indent=2)+'\n')
