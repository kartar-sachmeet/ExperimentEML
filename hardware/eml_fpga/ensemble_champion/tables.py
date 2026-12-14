"""Tables for linear interpolation and bytewise base conversion."""
from pathlib import Path
import math
D = Path(__file__).parent

def table(name, bits, values):
    (D / (name + '.hex')).write_text(''.join(f'{round(v) % (1<<bits):0{(bits+3)//4}x}\n' for v in values))

for i in range(4):
    table('convert'+str(i),36,((v if i<3 or v<128 else v-256)*2**(8*i+2)/math.log(2) for v in range(256)))
table('exponent',39,((e-127)*math.log(2)*2**31 for e in range(256)))
for name, fn in [('exp',lambda v:2**v-1),('log',math.log1p)]:
    # Base Q31, delta Q31 per segment. Coefficients use all input fraction bits.
    bases=[round(fn(i/1024)*2**31) for i in range(1025)]
    table(name,53,((bases[i]<<22)+(bases[i+1]-bases[i]) for i in range(1024)))
