"""Test orbit pruning and its full-range limitation on secp256k1.

Run with python -m experiments.secp256k1_orbit. Uses generated points only.
"""

from math import isqrt

P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)
# Paired roots from libsecp256k1's sage/secp256k1_params.sage.
BETA = pow(2, (P - 1) // 3, P)
LAMBDA = pow(3, (N - 1) // 3, N)
Point = tuple[int, int] | None


def negate(point: Point) -> Point:
    if point is None:
        return None
    x, y = point
    return x, -y % P


def add(left: Point, right: Point) -> Point:
    if left is None:
        return right
    if right is None:
        return left
    x, y = left
    u, v = right
    if x == u:
        if (y + v) % P == 0:
            return None
        slope = 3 * x * x * pow(2 * y, -1, P) % P
    else:
        slope = (v - y) * pow(u - x, -1, P) % P
    out_x = (slope * slope - x - u) % P
    return out_x, (slope * (x - out_x) - y) % P


def multiply(scalar: int) -> Point:
    point = G
    result = None
    scalar %= N
    while scalar:
        if scalar & 1:
            result = add(result, point)
        point = add(point, point)
        scalar >>= 1
    return result


def orbit_key(point: Point) -> int | None:
    """Equal keys identify exactly one orbit among valid curve points."""
    if point is None:
        return None
    return pow(point[0], 3, P)


def orbit_factor(representative: Point, point: Point) -> int:
    """Return the scalar multiplier relating two points with the same key."""
    if representative is None and point is None:
        return 1
    if representative is None or point is None:
        raise ValueError("points belong to different orbits")
    x, y = representative
    factor = 1
    for _ in range(3):
        if point == (x, y):
            return factor
        if point == (x, -y % P):
            return -factor
        x = BETA * x % P
        factor = LAMBDA * factor % N
    raise ValueError("points belong to different orbits")


def main() -> None:
    assert BETA != 1 and pow(BETA, 3, P) == 1
    assert LAMBDA != 1 and pow(LAMBDA, 3, N) == 1
    assert multiply(LAMBDA) == (BETA * G[0] % P, G[1])

    # The left branch explicitly admits all six variants of each seed.
    seeds = range(1, 65)
    index = {orbit_key(point): (seed, point) for seed in seeds
             if (point := multiply(seed)) is not None}
    factors = [sign * pow(LAMBDA, power, N)
               for power in range(3) for sign in (1, -1)]
    expanded = {multiply(seed * factor) for seed in seeds for factor in factors}
    assert len(index) == len(seeds)
    assert len(expanded) == 6 * len(index)
    assert orbit_key(None) is None and orbit_factor(None, None) == 1

    # Fix the right child and query the left-child orbit of Q - right.
    right_scalar = 1009
    right = multiply(right_scalar)
    recovered = 0
    for seed in seeds:
        for factor in factors:
            expected = (right_scalar + seed * factor) % N
            target = multiply(expected)
            residual = add(target, negate(right))
            match_seed, representative = index[orbit_key(residual)]
            found = (right_scalar + match_seed * orbit_factor(representative, residual)) % N
            assert found == expected and multiply(found) == target
            recovered += 1

    # An orbit key hit alone would admit scalars outside a seed-only branch.
    outside_seed_branch = multiply(-1)
    assert orbit_key(outside_seed_branch) == orbit_key(G)
    assert orbit_factor(G, outside_seed_branch) == -1
    assert N - 1 not in seeds
    assert orbit_key(multiply(65)) not in index

    # Equal orbit keys are valid at a lookup, but they cannot replace a
    # child point that will be added to another child at a higher node.
    assert orbit_key(G) == orbit_key(negate(G))
    assert orbit_key(add(G, G)) != orbit_key(add(negate(G), G))

    # Every nonidentity point has six variants because the group has prime
    # order and no nontrivial orbit multiplier is 1 modulo that order.
    orbit_count = 1 + (N - 1) // len(factors)
    print(f"Verified {recovered} synthetic splits on secp256k1.")
    print(f"Orbit-closed left branch: {len(expanded)} points, {len(index)} keys.")
    print(f"Full-range orbit count: {orbit_count}")
    print(f"Square root of orbit count (rounded down): {isqrt(orbit_count)}")


if __name__ == "__main__":
    main()
