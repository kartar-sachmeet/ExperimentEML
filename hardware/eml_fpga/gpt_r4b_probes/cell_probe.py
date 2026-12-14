"""Compare hardware output with a high precision oracle at quantized inputs."""
from pathlib import Path
import json
import subprocess
import mpmath as mp

mp.mp.dps = 85
p = Path(__file__).parent
def enc(x):
    if not x:
        return 0
    m, e = mp.frexp(abs(x))
    q = int(mp.nint(m * 2**37))
    if q == 2**37:
        q //= 2
        e += 1
    return (int(x < 0) << 44) + ((e + 126) << 36) + q - 2**36

def dec(w):
    e = (w >> 36) & 255
    if e == 0:
        return mp.mpf(0)
    return (-1 if w >> 44 else 1) * mp.ldexp(2**36 + (w % 2**36), e-163)

pairs = []
for a in (0, -.5, .25):
    center = enc(mp.exp(mp.exp(a)))
    for delta in range(-512, 513):
        b = center + delta
        u, v = mp.exp(dec(enc(a))), mp.log(dec(b))
        k = (abs(u)+abs(v))/abs(u-v)
        if 1e9 <= k <= 1e11:
            pairs.append(('cancel', enc(a), b))
for exponent in (-126, 126, 128):
    for delta in range(-2, 3):
        pairs.append(('boundary', enc(exponent*mp.log(2))+delta, enc(1)))
for b in (0, -1, mp.ldexp(1,-126), mp.ldexp(1,126)):
    pairs.append(('log', 0, enc(b)))
out = subprocess.run([p/'cell_probe'],input=''.join(f'{a} {b}\n' for _,a,b in pairs),
                     text=True,capture_output=True,check=True)
rows=[]
for (label,a,b), line in zip(pairs,out.stdout.splitlines(),strict=True):
    word,g,o,u=map(int,line.split())
    A,B=dec(a),dec(b)
    ref=mp.exp(A)-mp.log(B) if B>0 else None
    row=dict(kind=label,a=hex(a),b=hex(b),result=hex(word),flags=[g,o,u])
    if ref is not None:
        row.update(reference=float(ref),relative_error=float(abs(dec(word)-ref)/abs(ref)),
                   absolute_error=float(abs(dec(word)-ref)))
    if label=='cancel':
        row['kappa']=float((mp.exp(A)+mp.log(B))/abs(ref))
    else:
        row['expected_flags']=[int(B<=0),int(ref is not None and ref>dec((255<<36)-1)),
                               int(ref is not None and 0<abs(ref)<mp.ldexp(1,-126))]
    rows.append(row)
(p/'cell_results.json').write_text(json.dumps(rows,indent=1)+'\n')

for row in rows:
    if row["kind"] == "cancel":
        assert row["flags"] == [0, 0, 0], row
        assert row["absolute_error"] < 1e-12, row
        assert int(row["result"], 16) != 0, row
        assert bool(int(row["result"], 16) >> 44) == (row["reference"] < 0), row
    else:
        assert row["flags"] == row["expected_flags"], row
        if row["flags"] == [0, 0, 0]:
            assert row["relative_error"] < 1e-11, row
        if row["flags"][1]:
            assert int(row["result"], 16) == (255 << 36) - 1, row
        if row["flags"][2]:
            assert row["result"] == "0x0", row
