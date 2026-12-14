"""Generate near-zero residuals on adjacent, representable signed-LNS operands."""
import math
from pathlib import Path
import json,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'arch_claude_lns'))
import lns_model as m
rw=m.encode(math.e)
words=[rw+offset for offset in range(-6,7)]
gates=[(20+i,1,2+i) for i in range(len(words))]
pred=[m.eml_gate(m.encode(0),w)[0] for w in words]
ref=[1-math.log(m.decode(w)) for w in words]
(D/'cancel.txt').write_text('\n'.join([f'14 13 13',' '.join(f'{w:x}' for w in [m.encode(0)]+words),
 *[f'{d} {l} {r} 0' for d,l,r in gates],' '.join(str(d) for d,l,r in gates),' '.join(f'{w:x}' for w in pred),' '.join(map(str,ref))])+'\n')
