from math import isqrt
from random import Random
from time import perf_counter

p = 3645540875029913
n = 3645540854261153
g = (0, 1)
width = 2**34
start = -width // 2

def add(left, right):
    if left is None:
        return right
    if right is None:
        return left
    x, y = left
    u, v = right
    if x == u and (y + v) % p == 0:
        return None
    slope = ((3*x*x+40)*pow(2*y,-1,p) if left == right
             else (v-y)*pow(u-x,-1,p)) % p
    z = (slope*slope-x-u) % p
    return z, (slope*(x-z)-y) % p

def negate(point):
    return None if point is None else (point[0], -point[1] % p)

def multiply(k):
    point = g if k >= 0 else negate(g)
    k = abs(k)
    result = None
    while k:
        if k & 1:
            result = add(result, point)
        point = add(point, point)
        k >>= 1
    return result

assert multiply(n) is None
rng = Random(615)
scalars = [start, start+width-1] + [rng.randrange(start,start+width) for _ in range(30)]
targets = [multiply(d) for d in scalars]
shift = negate(multiply(start))

for entries in (6100, isqrt(width//2)+1):
    begin = perf_counter()
    radius = entries-1
    stride = 2*radius+1
    table = {None: (0,None)}
    point = None
    for offset in range(1, entries):
        point = add(point,g)
        table[point[0]] = offset,point[1]
    assert len(table) == entries
    step = negate(add(add(point,point),g))
    recovered = 0
    additions = 0
    for d, target in zip(scalars, targets, strict=True):
        residual = add(target,shift)
        for center in range(0,width+radius,stride):
            hit = table.get(None if residual is None else residual[0])
            if hit is not None:
                offset,y = hit
                candidate = center + (offset if residual is None or y == residual[1] else -offset)
                if 0 <= candidate < width:
                    found = start+candidate
                    assert found == d and multiply(found) == target
                    recovered += 1
                    break
            residual = add(residual,step)
            additions += 1
        else:
            raise RuntimeError(d)
    print(f'{entries:,} entries | {recovered}/{len(targets)} | '
          f'{additions/len(targets)+entries+2:,.1f} additions incl. fresh table and target shift | '
          f'{perf_counter()-begin:.2f}s with shared table', flush=True)
