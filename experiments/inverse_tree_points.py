"""Reproduce inverse-tree coverage using affine points on three toy curves."""
from argparse import ArgumentParser
from math import isqrt
from time import perf_counter
from experiments.secp256k1_rho_benchmark import CURVES


def measure(p, n, g, early_exit=False):
    def add(left, right):
        if left is None:
            return right
        if right is None:
            return left
        x, y = left
        u, v = right
        if x == u and (y + v) % p == 0:
            return None
        slope = (3*x*x*pow(2*y, -1, p) if left == right
                 else (v-y)*pow(u-x, -1, p)) % p
        z = (slope*slope-x-u) % p
        return z, (slope*(x-z)-y) % p

    def scale(point, k):
        result = None
        while k:
            if k & 1:
                result = add(result, point)
            k >>= 1
            if k:
                point = add(point, point)
        return result

    beta = next(x for x in range(2, p) if (x*x+x+1) % p == 0)
    image = (beta*g[0] % p, g[1])
    roots = [x for x in range(2, n) if (x*x+x+1) % n == 0]
    lam = next(x for x in roots if scale(g, x) == image)

    def normalize(point):
        if point is None:
            return None, 1
        x, y = point
        x, unit = min((x, 1), (x*beta % p, lam),
                      (x*beta*beta % p, lam*lam % n))
        return (x, min(y, p-y)), unit if y < p-y else -unit

    width = 1
    while 4*width-1 <= isqrt(n):
        width *= 2
    a = pow(width, -1, n)
    steps = {w: scale(g, -pow(w, -1, n) % n)
             for w in (1 << i for i in range(width.bit_length()))}
    quotients = {}
    point = None
    for q in range((n+width-1)//width):
        quotients[point] = q
        point = add(point, g)

    if early_exit:
        targets = [None]
        for _ in range(1, n):
            targets.append(add(targets[-1], g))

        def solve(target, mode):
            point = scale(target, a)
            cost = a.bit_count() + a.bit_length() - 1
            origins = {width: point}
            if mode != "leaves":
                w = width
                while w > 1:
                    origins[w//2] = add(origins[w], origins[w])
                    cost += 1
                    w //= 2
            seen = {}
            answer = None
            for w in sorted(origins):
                pending = []
                point = origins[w]
                coeff = pow(w, -1, n)
                for r in range(w):
                    if mode != "leaves":
                        key, unit = normalize(point)
                        ca = unit * coeff % n
                        cb = -ca * r % n
                        for old_a, old_b in seen.get(key, ()):
                            if ca != old_a:
                                candidate = (old_b-cb)*pow((ca-old_a) % n, -1, n) % n
                                if mode == "early":
                                    return candidate, cost, True
                                answer = candidate
                                break
                        pending.append((key, ca, cb))
                    if w == width and point in quotients:
                        candidate = r + w*quotients[point]
                        if candidate < n:
                            if mode != "full":
                                return candidate, cost, False
                            answer = candidate
                    if r+1 < w:
                        point = add(point, steps[w])
                        cost += 1
                for key, ca, cb in pending:
                    seen.setdefault(key, []).append((ca, cb))
            assert answer is not None
            return answer, cost, False

        for mode in ("full", "early", "leaves"):
            started = perf_counter()
            total = hits = 0
            for expected, target in enumerate(targets):
                candidate, cost, orbit_hit = solve(target, mode)
                assert candidate == expected and scale(g, candidate) == target
                total += cost + candidate.bit_count() + max(0, candidate.bit_length()-1)
                hits += orbit_hit
            print(f"{n=} {mode=} additions={total/n:.2f} {hits=} "
                  f"seconds={perf_counter()-started:.3f}", flush=True)
        return

    exact = symmetric = additions = 0
    target = None
    for expected in range(n):
        # Compute the deepest level origin once. Doubling it yields the
        # preceding level's origin. Each other node costs one addition.
        origins = {width: scale(target, a)}
        w = width
        while w > 1:
            origins[w//2] = add(origins[w], origins[w])
            w //= 2
        seen = {}
        exact_seen = set()
        exact_hit = orbit_hit = False
        accepted = []
        for w in sorted(origins):
            pending = []
            point = origins[w]
            coeff = pow(w, -1, n)
            for r in range(w):
                key, unit = normalize(point)
                ca = unit*coeff % n
                cb = -ca*r % n
                exact_hit |= point in exact_seen
                for old_a, old_b in seen.get(key, ()):
                    if ca != old_a:
                        found = (old_b-cb)*pow((ca-old_a) % n, -1, n) % n
                        assert found == expected
                        orbit_hit = True
                        break
                pending.append((point, key, ca, cb))
                if w == width and point in quotients:
                    candidate = r+w*quotients[point]
                    if candidate < n:
                        accepted.append(candidate)
                if r+1 < w:
                    point = add(point, steps[w])
            for point, key, ca, cb in pending:
                exact_seen.add(point)
                seen.setdefault(key, []).append((ca, cb))
        assert accepted == [expected]
        exact += exact_hit
        symmetric += orbit_hit
        # Includes both additions and doublings in scale and the level sweep.
        additions += a.bit_count()+a.bit_length()-1 + 2*width-2
        target = add(target, g)
    assert target is None
    print(n, exact, symmetric, len(quotients), additions//n, flush=True)


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument("--early-exit", action="store_true")
    args = parser.parse_args()
    for curve in CURVES:
        measure(*curve, early_exit=args.early_exit)
