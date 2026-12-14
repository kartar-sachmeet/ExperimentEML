"""Assemble the Round 1 thesis from final implementation and simulation evidence."""
from pathlib import Path
import hashlib
import json
import math
import re

D=Path(__file__).resolve().parent
root=D.parents[2]
fixture=D.parent/'fixtures/wavefront_programs.json'
read=lambda path:json.loads(path.read_text())
prog=read(fixture)
p=read(D/'ecp5_pnr.json')
pair=read(D/'pair_pnr.json')
ec=read(D/'ecp5_stat.json')['design']['num_cells_by_type']
xc=read(D/'xcup_stat.json')['design']['num_cells_by_type']
cycles=read(D/'cycles.json')
host=read(D/'host_reference.json')
bit=D/'eml_gpt_ecp5.bit'
def freq(p):
    return next(iter(p['fmax'].values()))['achieved']
def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
assert '*' not in (D/'top.v').read_text() and '*' not in (D/'pair.v').read_text()
assert p['utilization']['MULT18X18D']['used']==ec.get('MULT18X18D',0)==xc.get('DSP48E2',0)==0
assert freq(pair)>25 and freq(p)>25
assert 'program DONE' in (D/'unpack.log').read_text()
assert 'passed' in (D/'bridge_result.txt').read_text()
slot_blocks=p['utilization']['DP16KD']['used']
pair_blocks=pair['utilization']['DP16KD']['used']
assert pair_blocks==2*slot_blocks and slot_blocks*3>208
occupied=set()
for line in (D/'ecp5.config').read_text().splitlines():
    if line.startswith('.tile '): tile=line.split()[1]
    m=re.match(r'(?:word|enum): (SLICE[A-D])\.',line)
    if m: occupied.add((tile,m[1]))

# Collect fp64 right operands for each CXXRTL domain violation.
flags={int(i):float(r) for i,r in re.findall(r'flag gate (\d+) l=1 r=([-+.\de]+)',(D/'cycles.log').read_text())}
rtx=prog['rtx_spheres5']
reg=[1.,*rtx['sample_input']]+[0.]*336
witness=[]
for i,(dst,l,r) in enumerate(g for wave in rtx['levels'] for g in wave):
    if i in flags: witness.append(dict(zero_based_gate=i,fp64_rhs=reg[r],rtl_rhs=flags[i]))
    reg[dst]=math.exp(reg[l])-math.log(reg[r])
assert len(witness)*8==cycles['programs']['rtx_spheres5']['trap_count']
for name,m in cycles['programs'].items():
    q=prog[name]
    assert m['commits']==q['dag_gates']*8==m['last_commit_edge']-m['first_commit_edge']+1
    m.update(slots=q['physical_slots_required'],depth=q['wavefront_levels'],golden=q['golden_fp64_output'],
             flagged_batch=bool(m['trap_count']),steady_state_CPI=1.0)
total=sum(m['commits'] for m in cycles['programs'].values())
assert total==191776

# Capacity in 18-Kibit halves, preserving integral tile budgets.
half=xc['RAMB18E2']+2*xc['RAMB36E2']
def progblocks(filename):
    return sum('engine.prog.' in line for line in (D/filename).read_text().splitlines())
ihalf=progblocks('xprog18.txt')+2*progblocks('xprog36.txt')
assert ihalf>=27
full_cap=4032//half
slr_cap=1344//half
shared_cap=(1344-ihalf)//(half-ihalf)
power_assumptions={'ECP5':[3,5],'F2':[75,150],'RTX4090':[200,450],'cpu_soa':[45,90]}
f2_rate=36*.150
ratio4090=27.9257837244
measured=cycles['programs']['rtx_spheres5']
throughput={'ECP5':.025,'F2':f2_rate,'RTX4090':ratio4090,'cpu_soa':host['cpu_soa']['GEML_s']}
sensitivity={name:{f'at_{w}W':rate/w for w in power_assumptions[name]} for name,rate in throughput.items()}
report={
 'round':1,'agent_id':'codex-1','architecture':'ARCH_GPT_C_INTERLEAVED_LNS',
 'decision':'Eight-context scheduling survived the feedback test. The FPGA is a domain-flagged approximate engine. The supplied RTX ray requires higher-precision replay. Single-core timing misses 150 MHz. Measured wattage and F2 placement remain open.',
 'artifacts':{name:fingerprint(D/name) for name in ['top.v','pair.v','ulx3s.lpf','eml_gpt_ecp5.bit','ecp5_pnr.json','pair_pnr.json','xcup_stat.json','cycles.json','host_reference.json']},
 'fixture_sha256':fingerprint(fixture),
 'implementation':{'grade':'BOUNDED_FINITE_CHECK','word':'29 bits with sign, excess-127 binary exponent and 20 explicit significand bits. Zero is exponent zero. Finite normal exponents -126 through +126. Internal exponential range reduction uses signed Q8.20. The slot format uses the exponent-mantissa option in the brief.',
  'math':'Synchronous bipartite tables approximate exp2 and ln(1+m); constant tables implement base conversion. Float subtraction uses exponent alignment, magnitude comparison, a signed-result path, leading-one normalization and final ties-to-even rounding. Intermediate truncations bound attainable accuracy. Numerical ROM generation runs offline.',
  'scheduler':'PC reads one 27-bit instruction for eight contexts. Each 9-bit slot is concatenated with a 3-bit context. Two coherent 2688x29 synchronous block memories supply two reads and the same write. PC capacity is 18,346 instructions. There is no per-level stall. Load and drain are outside the steady interval.',
  'operand_read_to_write_edges':7,'issue_fetch_to_write_edges':8,'latency_definition':'Accepted start is edge 1, first instruction fetch edge 2, first slot read edge 3, first write edge 10. Next same-context slot read is edge 11.',
  'physical_io':'ULX3S ECP5U-85F-6 CABGA381. Onboard 25 MHz oscillator at G2, active-low reset at D6, gp0..4 for shift, latch, serial input, serial output and active. Command layout is in top.v; the serial bridge was simulated. Bitstream packed and unpacked locally. Physical flashing and board measurements were outside this run.',
  'multiplier_operator_count_RTL':0,'domain':'Pulse trap on nonpositive RHS, exponential range flags or out-of-range normalization. Board latches the flag until reset or next run. Results from a flagged batch are diagnostics and require replay. Numeric flags are conservative near underflow.'},
 'cycle_simulation':{'grade':'BOUNDED_FINITE_CHECK','total_commits':total,'simulator':'Yosys CXXRTL, g++ -O3; fetch, RAM reads, writeback and host readback in RTL. Each program used eight copies of the supplied ray; an independent two-instruction RAW probe used different values in every context. Driver asserts every write address, contiguous commits and all eight output copies.',
  **cycles,'rtx_domain_witnesses':witness,'accuracy_scope':'JEPA and transformer produced unflagged finite outputs. The RTX max error is the observed final output after invalid intermediate operands. It is not an accuracy guarantee. No epsilon replacement or fixture-specific recovery is hidden in the test.'},
 'ecp5':{'grade':'EMPIRICAL_BENCHMARK','measurement':'nextpnr post-route STA, commercial speed grade 6, single seed, no silicon timing measurement','single_core_routed_MHz':freq(p),'target_MHz':150,'timing_pass_at_target':freq(p)>=150,'critical_path_ns':1000/freq(p),
  'critical_start':p['critical_paths'][0]['path'][0]['from'],'critical_end':p['critical_paths'][0]['path'][-1]['to'],'synthesis_cell_counts':ec,'MULT18X18D':0,
  'routed_logic_elements':p['utilization']['TRELLIS_COMB'],'configured_slice_sites':len(occupied),'configured_slice_count_method':'Distinct tile and SLICE A/B/C/D with an explicit word or enum in the routed configuration. Includes register-only sites.',
  'ebr':slot_blocks,'bitstream_bytes':bit.stat().st_size,'clock_in_bitstream_MHz':25,'bitstream_decode':'ecpunpack completed with DONE',
  'packing':{'independent_cores_exact':2,'pair_routed_MHz':freq(pair),'pair_EBR':pair_blocks,'pair_logic':pair['utilization']['TRELLIS_COMB'],'proof':'Two independently programmable, independently observable cores routed at the 25 MHz board clock. Three independent mapped copies exceed the 208 EBR budget.',
             'shared_instruction_analytical_bound':(208-27)//(slot_blocks-27),'assumption':'One 27-EBR program shared by lockstep cores. Data-dependent LUT ROM addresses and 2R1W slots remain private. Shared-program variant has no routed result.'}},
 'vu47p':{'grade':'ANALYTICAL_HARDWARE_MODEL','synthesis':'YoWASP Yosys synth_xilinx -family xcup -flatten on same board top; primitive counts are measured. AWS Shell integration, timing and power are unverified. No Vivado or F2 allocation used.',
  'cells':xc,'LUT6':xc.get('LUT6',0),'CARRY8':xc.get('CARRY8',0),'CARRY4':xc.get('CARRY4',0),'RAMB18E2':xc['RAMB18E2'],'RAMB36E2':xc['RAMB36E2'],'DSP48E2':xc.get('DSP48E2',0),
  'packing':{'per_copy_BRAM18_equivalents':half,'program_BRAM18_equivalents':ihalf,'device_raw_RAM36_tiles':2016,'bare_die_aggregate_upper_bound':full_cap,'equal_672_tile_SLR_upper_bound_each':slr_cap,'sum_of_local_bounds':3*slr_cap,
  'lockstep_shared_program_per_SLR_raw_upper_bound':shared_cap,'lockstep_shared_program_three_SLR_upper_bound':3*shared_cap,'exact_deployable_F2_count':None,
  'conditions':'Bounds assume ideal 18K pairing and identical mapped cores. Shell, clock regions, DMA, floorplan shape, independent controls and routing reduce availability. Keep each pipeline and its slot banks inside one SLR. Broadcast instructions via registered replicas, one ROM per SLR, with aligned context and valid tags. Isolate host/HBM endpoints near shell ports; register both ends of each die crossing.',
  'candidate':'Model 12 private cores per SLR at 150 MHz. Both count and clock are hypotheses. The bound is resource arithmetic, not an AFI.'}},
 'performance':{'grade':'ANALYTICAL_HARDWARE_MODEL','metric':'Billions of completed logical gates per second. FPGA rates count flagged gates and exclude serial I/O unless indicated.',
  'ECP5_board_1core_GEML_s':.025,'ECP5_1core_at_STA_ceiling':freq(p)/1000,'ECP5_board_2core_GEML_s':.050,'ECP5_pair_STA_ceiling':2*freq(pair)/1000,
  'F2_36cores_150MHz_GEML_s':f2_rate,'F2_match_4090_MHz_at_bare_die_private_cap':ratio4090/full_cap*1000,'RTX4090_RunPod_end_to_end_GEML_s':ratio4090,
  'local_fp64_baselines':host,'comparison_scope':'Local CPU and Radeon used the same RTX-5 inputs, 2048 rows per call, tagged fp64, under concurrent toolchain load. RTX 4090 campaign includes ray selection and transfers, 1080p, real fp32. FPGA board is a compute-only 25 MHz core with distinct accuracy.',
  'GEML_s_per_W':{'measured_Radeon_GPU_PPT_only':host['vulkan']['GEML_s_per_gpu_sensor_W'],'actual_other_platforms':None,'scenario_only':sensitivity,'scope':'Scenario powers are sensitivity inputs. ECP5 board power, F2 loaded power, RTX4090 power and CPU package watts were not recorded; GPU PPT excludes host power.'},
  'economics':{'user_assumptions_usd':{'ECP5_purchase':300,'F2_hour':1.65,'4090_hour':.89},'ECP5_1core_GEML_s_per_capex_dollar':.025/300,'ECP5_2core_GEML_s_per_capex_dollar':.05/300,
  'cloud_GEML_s_per_USD_per_hour':{'F2_projected':f2_rate/1.65,'4090_campaign':ratio4090/.89},'billion_gates_per_rental_dollar':{'F2_projected':f2_rate*3600/1.65,'4090_campaign':ratio4090*3600/.89},'CPU_and_Radeon_cost_efficiency':'No comparable host purchase price or hourly charge provided. Divide reported rates by a like-for-like price to compare. Capital and hourly rates have different dimensions.'}},
 'bandwidth':{'grade':'ANALYTICAL_HARDWARE_MODEL','HBM2_all_channels_peak_GB_s':460,'external_two_reads_one_write_padded_bytes_per_gate':12,'HBM_spill_roof_GEML_s':460/12,
  'PCIe_Gen3x16_or_Gen4x8_encoding_only_GB_s_per_direction':16*128/130,'RTX5_padded_bytes_in_per_ray':196,'RTX5_padded_bytes_out_per_ray':16,
  'F2_candidate_RTX5_host_input_GB_s':f2_rate*196/18346,'F2_candidate_RTX5_host_output_GB_s':f2_rate*16/18346,
  'host_framing':'Stream inputs and outputs, amortize a resident program, and batch DMA commands. HBM traffic is zero for resident slots. Spilling all slots changes the roof; random accesses, headers and partial bursts lower it.',
  'board_bridge':'Serial GPIO is a bring-up transport. board_test.cc uses 608 board clocks per 50-bit command. Per eight RTX rays: 400 slot writes, one start, and three commands per 32 output words. With a resident program the driver-style non-overlapped frame costs about 497*608 plus 146777 clocks; program loading costs another 18346*608 clocks once.',
  'board_serial_RTX_example_GEML_s':146768*.025/(497*608+146777)},
 'falsification':[
 'The anchor encoded and evaluated near 2.62e-7. Rounding it to ordinary linear Q8.20 gives zero.',
 'Scheduling one context at width one leaves a feedback hazard. The eight-context RAW probe and contiguous address assertions test the interleave directly.',
 'Timing refutes a guaranteed 200–400 MHz clock. ROM output, conversion and routing limit this implementation. The brief’s 25–40 MHz unpipelined figure is an untested comparison.',
 'The 12 erroneous right operands per RTX context were positive in fp64. Broad exponent range preserves representability but cannot recover significance lost to cancellation. An application accepting this batch without inspecting the sticky bit is unsafe numerically.'],
 'references':{'board_pinout':'https://github.com/emard/ulx3s/blob/master/doc/constraints/ulx3s_v20.lpf','VU47P_resources':'https://www.mouser.com/pdfDocs/ds890-ultrascale-overview-2.pdf','F2_shell':'https://awsdocs-fpga-f2.readthedocs-hosted.com/latest/hdk/README.html','F2_HBM':'https://awsdocs-fpga-f2.readthedocs-hosted.com/latest/hdk/cl/examples/cl-mem-perf/README.html','SLRs':'https://github.com/aws/aws-fpga/blob/f2/hdk/docs/shell_floorplan.md','4090':'experiments/runpod_results/rtx-1080p/exp3_continuous_rtx_tiled_summary.json'},
 'reproduce':'From the repository root run make -j3 -f hardware/eml_fpga/arch_gpt_hybrid/Makefile evidence.'}
out=D.parent/'debate/round1_gpt_rtl_thesis.json'
out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
print(out)
