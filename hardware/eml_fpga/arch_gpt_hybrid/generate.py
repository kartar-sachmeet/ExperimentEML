"""Generate ROM contents and a whitespace-delimited fixture for the CXXRTL driver."""
import json
import math
from pathlib import Path
D = Path(__file__).resolve().parent

def rom(name, width, values):
    mask = (1 << width) - 1
    (D/(name+'.hex')).write_text(''.join(f'{round(v)&mask:0{(width+3)//4}x}\n' for v in values))

log2e = math.log2(math.e)
rom('intconv',30,((i if i<128 else i-256)*log2e*2**20 for i in range(256)))
rom('hiconv',21,(i*log2e*1024 for i in range(1024)))
rom('loconv',11,(i*log2e for i in range(1024)))
rom('logexp',35,((i-127)*math.log(2)*2**27 for i in range(256)))
rom('logbase',27,(math.log1p(i/1024)*2**27 for i in range(1024)))
rom('expbase',25,(2**(i/1024)*2**23 for i in range(1024)))
# Bipartite correction ROM indexed by the coarse segment and low eight bits.
for name,fn,scale in [('logcorr',math.log1p,2**27),('expcorr',lambda x:2**x,2**23)]:
    vals=[]
    for coarse in range(64):
        anchor=(coarse+.5)/64
        for fine in range(256):
            vals.append((fn(anchor+fine/262144)-fn(anchor))*scale)
    rom(name,18 if name=='logcorr' else 15,vals)

programs=json.loads((D.parent/'fixtures/wavefront_programs.json').read_text())
with (D/'vectors.txt').open('w') as f:
    for name,p in programs.items():
        print(name,p['num_vars'],p['num_outputs'],p['dag_gates'],file=f)
        print(*p['sample_input'],file=f)
        print(*p['output_slots'],file=f)
        print(*p['golden_fp64_output'],file=f)
        for level in p['levels']:
            for gate in level: print(*gate,file=f)
