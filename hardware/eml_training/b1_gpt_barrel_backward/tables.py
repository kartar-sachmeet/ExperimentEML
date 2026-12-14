"""Generate base and first differences for interpolation in Q24, and Adam bias correction."""
from pathlib import Path
import math
D = Path(__file__).parent
for name, fn in [('log', lambda x: math.log2(1+x)), ('exp',lambda x: 2**x-1)]:
    table = [round(fn(i/1024)*2**24) for i in range(1025)]
    (D/f'{name}.hex').write_text(''.join(f'{((a<<17)|(b-a)):011x}\n' for a,b in zip(table,table[1:])))
# ratio sqrt(1-beta2^t)/(1-beta1^t), expressed in log2 (epsilon handled separately).
for name,beta in [('bias1',7/8),('bias2',31/32)]:
    (D/f'{name}.hex').write_text(''.join(f'{round(-math.log2(1-beta**max(t,1))*2**24)&0xffffffff:08x}\n' for t in range(1024)))

# Byte slices of two fixed-point constant products, rounded separately to Q24.
for name, factor in [('loge', math.log2(math.e)), ('ln2', math.log(2))]:
    for k in range(5):
        vals=[]
        for digit in range(256):
            v=(digit&3) if k==4 else digit
            if k==4 and v>=2: v-=4
            vals.append(round((v<<(8*k))*factor)&((1<<34)-1))
        (D/f'{name}{k}.hex').write_text(''.join(f'{v:09x}\n' for v in vals))
