"""Exact small-group coverage of inverse-tree matches and quotient pruning."""
from math import isqrt
from experiments.secp256k1_rho_benchmark import CURVES


def measure(n):
    # Each entry records which targets produce an orbit match across depths.
    # Solve the two affine node expressions for the target label directly.
    root = next(k for k in range(2, n) if (k*k+k+1) % n == 0)
    units = (1, -1, root, -root, root*root % n, -root*root % n)
    older = []
    covered = set()
    matched = set()
    width = 1
    while 2*width-1 <= isqrt(n):
        a = pow(width, -1, n)
        for r in range(width):
            for old_width in older:
                c = pow(old_width, -1, n)
                for u in units:
                    denominator = (a-u*c) % n
                    if not denominator:
                        continue
                    inverse = pow(denominator, -1, n)
                    for s in range(old_width):
                        d = (a*r-u*c*s)*inverse % n
                        assert a*(d-r) % n == u*c*(d-s) % n
                        covered.add(d)
                        if u == 1:
                            matched.add(d)
        older.append(width)
        width *= 2
    width //= 2
    # At this depth there are width residue branches and a shared quotient table.
    table_size = (n+width-1)//width
    # For each residue, enumerate exactly the accepted quotients. Multiplication
    # by width is invertible, so every other target misses or exceeds its bound.
    accepted = []
    for r in range(width):
        accepted.extend(r+width*q for q in range(table_size) if r+width*q < n)
    assert sorted(accepted) == list(range(n))
    print(f'{n=} nodes={2*width-1} exact={len(matched)} orbit={len(covered)} '
          f'branches={width} table={table_size} misses_per_target={width-1}')


if __name__ == '__main__':
    for _, order, _ in CURVES:
        measure(order)
