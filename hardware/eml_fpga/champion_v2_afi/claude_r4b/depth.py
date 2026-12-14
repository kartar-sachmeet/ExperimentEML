"""Register-to-register logic depth of a flattened yosys xcup netlist.

Start/end points: FD*, RAMB*, URAM288 cells and top ports. Combinational cells:
LUT1-6, CARRY4/CARRY8, MUXF7/8/9. Reports per endpoint the worst path as
(LUT levels, carry cells, mux cells) plus a weighted estimate:
LUT 0.40 ns, MUXF 0.15 ns, first CARRY4 0.25 ns then 0.05 ns per chained CARRY4.
These weights are a coarse proxy, not Vivado timing.
"""
import json, sys, collections, re
net = json.load(open(sys.argv[1]))
mods = net['modules']
top = [m for m in mods if mods[m].get('attributes', {}).get('top')]
top = top[0] if top else max(mods, key=lambda m: len(mods[m].get('cells', {})))
M = mods[top]
SEQ = ('FD', 'RAMB', 'URAM', 'SRL')
def kind(t):
    if t.startswith(SEQ): return 'seq'
    if t.startswith('LUT'): return 'lut'
    if t.startswith('CARRY'): return 'carry'
    if t.startswith('MUXF'): return 'mux'
    return 'other'
drv = {}; sinks = collections.defaultdict(list)
cells = M['cells']
for name, c in cells.items():
    dirs = c.get('port_directions', {})
    for p, bits in c['connections'].items():
        for b in bits:
            if isinstance(b, str): continue
            if dirs.get(p) == 'output': drv[b] = (name, p)
            else: sinks[b].append((name, p))
for pname, p in M['ports'].items():
    for b in p['bits']:
        if isinstance(b, str): continue
        if p['direction'] == 'input': drv[b] = ('<port>' + pname, 'O')
W = {'lut': 0.40, 'mux': 0.15}
bitname = {}
for nn, nd in M['netnames'].items():
    if nd.get('hide_name'): continue
    for i, b in enumerate(nd['bits']):
        if isinstance(b, str): continue
        if b not in bitname or len(nn) < len(bitname[b]): bitname[b] = nn + ('[%d]' % i if len(nd['bits']) > 1 else '')
def label(cell):
    if cell is None or cell.startswith('<port>') or not cell.startswith('$'): return cell
    c = cells[cell]; dirs = c.get('port_directions', {})
    for p in ('Q', 'D'):
        for b in c['connections'].get(p, []):
            if b in bitname: return ('Q:' if p == 'Q' else 'D:') + bitname[b]
    return cell
memo = {}
import sys as _s; _s.setrecursionlimit(100000)
def arrival(cell):
    """Worst (delay, luts, carries, muxes, start, prevcarry) at the output of a comb cell."""
    if cell in memo: return memo[cell]
    c = cells[cell]; k = kind(c['type']); dirs = c.get('port_directions', {})
    best = (0.0, 0, 0, 0, None)
    for p, bits in c['connections'].items():
        if dirs.get(p) == 'output': continue
        for b in bits:
            if isinstance(b, str) or b not in drv: continue
            src, sp = drv[b]
            if src.startswith('<port>'): cand = (0.0, 0, 0, 0, src)
            else:
                sk = kind(cells[src]['type'])
                if sk == 'seq' or sk == 'other': cand = (0.0, 0, 0, 0, src)
                else: cand = arrival(src)
            if k == 'carry':
                chained = src in cells and kind(cells[src]['type']) == 'carry' and p == 'CI'
                d = cand[0] + (0.05 if chained else 0.25)
                cand = (d, cand[1], cand[2] + 1, cand[3], cand[4])
            elif k == 'lut': cand = (cand[0] + W['lut'], cand[1] + 1, cand[2], cand[3], cand[4])
            elif k == 'mux': cand = (cand[0] + W['mux'], cand[1], cand[2], cand[3] + 1, cand[4])
            if cand[0] > best[0]: best = cand
    memo[cell] = best
    return best
ends = []
for name, c in cells.items():
    if kind(c['type']) != 'seq': continue
    dirs = c.get('port_directions', {})
    worst = (0.0, 0, 0, 0, None)
    for p, bits in c['connections'].items():
        if dirs.get(p) == 'output' or p in ('C', 'CLK', 'CLKARDCLK', 'CLKBWRCLK'): continue
        for b in bits:
            if isinstance(b, str) or b not in drv: continue
            src, _ = drv[b]
            if src.startswith('<port>') or kind(cells[src]['type']) in ('seq', 'other'): continue
            a = arrival(src)
            if a[0] > worst[0]: worst = a
    if worst[4]: ends.append((worst[0], worst[1], worst[2], worst[3], worst[4], name, c['type']))
ends.sort(reverse=True)
def short(n): return re.sub(r'\[\d+\]','',label(n) or '')[:70]
seen = set(); out = []
for e in ends:
    key = (short(e[4]), short(e[5]))
    if key in seen: continue
    seen.add(key); out.append(e)
    if len(out) >= int(sys.argv[2] if len(sys.argv) > 2 else 15): break
res = [dict(est_ns=round(e[0], 2), lut_levels=e[1], carry_cells=e[2], muxf=e[3],
            start=label(e[4]), end=label(e[5]), end_type=e[6]) for e in out]
print(json.dumps(res, indent=1))
