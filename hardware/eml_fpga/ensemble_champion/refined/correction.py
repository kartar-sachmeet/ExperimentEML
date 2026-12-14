"""Mid-bin estimate of the second-order error of segmented linear interpolation."""
import math
from pathlib import Path
D=Path(__file__).parent
for name in ('exp','log'):
    vals=[]
    for segment in range(16):
        x=(segment+.5)/16
        second=math.log(2)**2*2**x if name=='exp' else -1/(1+x)**2
        for bin in range(32):
            f=(bin+.5)/32
            vals.append(round(-second*f*(1-f)*1024))
    (D/(name+'bias.hex')).write_text(''.join(f'{v&511:03x}\n' for v in vals))
