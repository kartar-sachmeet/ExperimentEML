"""Integer model for the forward w+x reduction on the normalized test domain."""
import math

Q = 1 << 22


def interpolate(fn, fraction, scale):
    # Reconstruct the generator's midpoint correction without reading ROM data.
    i, r = divmod(fraction, 4096)
    left, mid, right = (fn((i + t) / 1024) for t in (0, 0.5, 1))
    base = round((left - (0.5*(left+right) - mid)/2) * scale)
    slope = round((right - left) * scale)
    return base + (slope*r + 2048)//4096


def shifted_exp(z):
    assert -4*Q <= z <= 0
    # The four signed-place contributions are rounded separately in hardware.
    t = sum(round(b * (256**i) * math.log2(math.e))
            for i, b in enumerate(z.to_bytes(4, "little", signed=True)[:3]))
    t += round((z >> 24) * (1 << 24) * math.log2(math.e))
    exponent, fraction = divmod(t, Q)
    mantissa = interpolate(lambda x: 2**x, fraction, 2*Q)
    divisor = 1 << -exponent
    return (mantissa*512 + divisor//2)//divisor


def forward_lse(pairs):
    terms = [w+x for x, w in pairs]
    peak = max(terms)
    total = (sum(shifted_exp(t-peak) for t in terms) + 512)//1024
    bit = total.bit_length()-1
    fraction = (total << 22 >> bit) - Q
    return peak + (bit-22)*round(Q*math.log(2)) + interpolate(
        lambda x: math.log(1+x), fraction, Q)
