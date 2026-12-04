"""Compare plain and orbit-normalized Pollard rho on small y² = x³ + 7 curves."""

from math import isqrt
from random import Random
from time import perf_counter

# Field prime, prime group order, generator.
CURVES = ((1051, 1093, (3, 666)), (4159, 4243, (1, 3162)), (16477, 16693, (4, 12430)))


def benchmark(p, n, generator):
    def add(left, right):
        if left is None:
            return right
        if right is None:
            return left
        x, y = left
        u, v = right
        if x == u:
            if (y + v) % p == 0:
                return None
            slope = 3 * x * x * pow(2 * y, -1, p) % p
        else:
            slope = (v - y) * pow(u - x, -1, p) % p
        out_x = (slope * slope - x - u) % p
        return out_x, (slope * (x - out_x) - y) % p

    # Exhaustively verify the claimed generator order and index the small
    # group for fixture setup and independent checks of the walk invariant.
    multiples = [None]
    for _ in range(1, n):
        multiples.append(add(multiples[-1], generator))
    assert len(set(multiples)) == n and add(multiples[-1], generator) is None
    assert all(pt is None or (pt[1] ** 2 - pt[0] ** 3 - 7) % p == 0 for pt in multiples)

    beta = next(root for root in range(2, p) if (root * root + root + 1) % p == 0)
    eigenvalue = multiples.index((beta * generator[0] % p, generator[1]))
    assert (eigenvalue * eigenvalue + eigenvalue + 1) % n == 0
    beta_squared = beta * beta % p
    eigenvalue_squared = eigenvalue * eigenvalue % n

    def normalize(point, a, b):
        if point is None:
            return point, a, b
        x, y = point
        x, factor = min((x, 1), (beta * x % p, eigenvalue),
                        (beta_squared * x % p, eigenvalue_squared))
        if y > p - y:
            y = p - y
            factor = -factor
        return (x, y), factor * a % n, factor * b % n

    assert len({normalize(point, i, 0)[0] for i, point in enumerate(multiples)}) == 1 + (n - 1) // 6
    for i, point in enumerate(multiples):
        representative, a, _ = normalize(point, i, 0)
        assert representative == multiples[a]

    def recover(target, seed, use_orbits):
        rng = Random(seed)
        operations = 0
        for restarts in range(64):
            # Setup uses the fixture table. Its cost is excluded from both
            # modes' walk-addition count.
            increments = []
            for _ in range(32):
                a, b = rng.randrange(n), rng.randrange(n)
                increments.append((add(multiples[a], multiply(b, target)), a, b))
            a, b = rng.randrange(n), rng.randrange(n)
            start = (add(multiples[a], multiply(b, target)), a, b)

            def step(state):
                nonlocal operations
                point, a, b = state
                index = 0 if point is None else hash(point) % len(increments)
                jump, c, e = increments[index]
                point = add(point, jump)
                operations += 1
                a, b = (a + c) % n, (b + e) % n
                return normalize(point, a, b) if use_orbits else (point, a, b)

            slow = fast = normalize(*start) if use_orbits else start
            for _ in range(16 * isqrt(n)):
                slow = step(slow)
                fast = step(step(fast))
                if slow[0] == fast[0]:
                    denominator = (slow[2] - fast[2]) % n
                    if denominator:
                        scalar = (fast[1] - slow[1]) * pow(denominator, -1, n) % n
                        assert multiples[scalar] == target
                        return scalar, operations, restarts
                    break
        raise RuntimeError("walk exhausted its retry budget")

    def multiply(scalar, point):
        result = None
        while scalar:
            if scalar & 1:
                result = add(result, point)
            point = add(point, point)
            scalar >>= 1
        return result

    fixtures = [0, 1, n - 1] + Random(p).sample(range(2, n - 1), 97)
    for use_orbits in (False, True):
        started = perf_counter()
        additions = restarts = 0
        for seed, expected in enumerate(fixtures):
            found, count, retries = recover(multiples[expected], seed, use_orbits)
            assert found == expected
            additions += count
            restarts += retries
        elapsed = perf_counter() - started
        mode = "orbit" if use_orbits else "plain"
        print(f"p={p:5} n={n:5} {mode:5} {len(fixtures)}/100 recovered, "
              f"{additions / len(fixtures):6.1f} walk additions/target, "
              f"{restarts} restarts, {elapsed:.3f}s including setup")

    # Match the fraction of secp256k1 scalars with 78 decimal digits.
    secp_order = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
    width = n * (secp_order - 10**77) // secp_order
    lower = n - width
    targets = [lower, lower + 1, n - 1] + Random(n).sample(range(lower + 2, n - 1), 97)

    def search_interval(target, start, size, signed):
        half_step = isqrt((size + 1) // 2) if signed else isqrt(size - 1) + 1
        stride = 2 * half_step + 1 if signed else half_step
        table = {}
        operations = 0

        def counted_add(left, right):
            nonlocal operations
            operations += 1
            return add(left, right)

        def negate(point):
            return None if point is None else (point[0], -point[1] % p)

        def key(point):
            return point if not signed or point is None else point[0]

        point = None
        baby_count = half_step + int(signed)
        for offset in range(baby_count):
            table[key(point)] = offset, point
            if offset + 1 < baby_count:
                point = counted_add(point, generator)
        if signed:
            step = counted_add(counted_add(point, point), generator)
        else:
            step = counted_add(point, generator)

        # Compute the public interval shift with counted group operations.
        shift, power = None, generator
        remaining = start
        while remaining:
            if remaining & 1:
                shift = counted_add(shift, power)
            remaining >>= 1
            if remaining:
                power = counted_add(power, power)
        residual = counted_add(target, negate(shift)) if start else target
        limit = size - 1 + (half_step if signed else 0)
        for center in range(0, limit + 1, stride):
            match = table.get(key(residual))
            if match is not None:
                offset, baby = match
                candidate = center + (offset if residual == baby else -offset)
                if 0 <= candidate < size:
                    return start + candidate, operations, len(table)
            if center + stride <= limit:
                residual = counted_add(residual, negate(step))
        raise RuntimeError("no solution found in interval")

    for label, start, size, signed in (
        ("full", 0, n, False),
        ("interval", lower, width, False),
        ("interval + negation", lower, width, True),
    ):
        # Verify coverage for every scalar in the planted interval.
        for expected in range(lower, n):
            assert search_interval(multiples[expected], start, size, signed)[0] == expected
        started = perf_counter()
        additions = 0
        for expected in targets:
            found, count, entries = search_interval(multiples[expected], start, size, signed)
            assert found == expected
            additions += count
        elapsed = perf_counter() - started
        print(f"n={n:5} width={size:5} {label:20} "
              f"{additions / len(targets):6.1f} additions/target, "
              f"{entries:3} table entries, {elapsed:.3f}s")


if __name__ == "__main__":
    for curve in CURVES:
        benchmark(*curve)
