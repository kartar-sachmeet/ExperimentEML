"""A hardware ``eml`` gate: ``out = exp(a) - ln(b)`` on one shift-add datapath.

Fixed point, ``W`` bits two's complement with ``F`` fraction bits.  Both
transcendental halves use multiplicative normalisation with the same table
``L[k] = ln(1 + 2^-k)`` (``L[0] = ln 2``), the same barrel shifter (``x >> k``),
the same ``x``-adder (``x + (x >> k)``) and the same ``z``-adder/subtractor:

* exp: reduce ``z = a`` into ``[0, ln 2)`` by ``x <<= 1`` / ``x >>= 1`` steps,
  then for ``k = 1..F`` greedily ``z -= L[k]``, ``x *= (1 + 2^-k)``; ``x -> e^a``.
* ln: normalise ``b`` into ``[1, 2)`` by shifts (``z -= ln 2`` per halving),
  then grow ``x`` towards 2 by factors ``(1 + 2^-k)``, adding ``L[k]`` to ``z``;
  ``ln b = q ln 2 + ln 2 - Σ L[k]``.  The ln phase starts from ``z = e^a``
  and accumulates ``-ln b`` into it, so the final subtraction is free.

Cycles ~ 4F plus the range-reduction shifts; no multiplier.  Inputs must keep
``e^a`` inside the ``W - F - 1`` integer bits, and ``b >= 2^-F``.
"""
from __future__ import annotations

import math

from amaranth import Array, Const, Elaboratable, Module, Mux, Signal, signed


class EmlGate(Elaboratable):
    def __init__(self, W: int = 24, F: int = 16, G: int = 4):
        self.W, self.F, self.G = W, F, G      # G guard bits inside the datapath
        self.a = Signal(signed(W))
        self.b = Signal(signed(W))
        self.start = Signal()
        self.done = Signal()
        self.out = Signal(signed(W))

    def table(self):
        one = 1 << (self.F + self.G)
        return [round(math.log(2) * one)] + [round(math.log1p(2.0 ** -k) * one)
                                             for k in range(1, self.F + self.G + 1)]

    def elaborate(self, platform):
        m = Module()
        F, G = self.F, self.G
        W = self.W + G
        ONE, TWO = 1 << (F + G), 2 << (F + G)
        rom = Array(Const(v, signed(W)) for v in self.table())
        LN2 = Const(self.table()[0], signed(W))
        K = F + G

        x = Signal(signed(W + 1))
        z = Signal(signed(W + 1))
        k = Signal(range(K + 2))
        q = Signal(signed(8))                  # power of two of e^a, applied last

        # shared datapath: one barrel shifter + x-adder, one z-adder/subtractor
        zop = Signal(signed(W))
        zsub = Signal()
        zres = Signal(signed(W + 2))
        xsum = Signal(signed(W + 2))
        m.d.comb += [zres.eq(Mux(zsub, z - zop, z + zop)), xsum.eq(x + (x >> k)),
                     zop.eq(rom[k]), self.out.eq(z >> G)]

        with m.FSM():
            with m.State("IDLE"):
                with m.If(self.start):
                    m.d.sync += [x.eq(ONE), z.eq(self.a << G), k.eq(1), q.eq(0),
                                 self.done.eq(0)]
                    m.next = "EXP_RANGE"
            with m.State("EXP_RANGE"):                    # z into [0, ln 2)
                m.d.comb += [zop.eq(LN2), zsub.eq(z >= 0)]
                with m.If(z < 0):
                    m.d.sync += [z.eq(zres), q.eq(q - 1)]
                with m.Elif(zres >= 0):
                    m.d.sync += [z.eq(zres), q.eq(q + 1)]
                with m.Else():
                    m.next = "EXP_STEP"
            with m.State("EXP_STEP"):                     # x -> e^a
                m.d.comb += zsub.eq(1)
                with m.If(zres >= 0):
                    m.d.sync += [z.eq(zres), x.eq(xsum)]
                with m.Elif(k == K):
                    m.next = "EXP_SCALE"
                with m.Else():
                    m.d.sync += k.eq(k + 1)
            with m.State("EXP_SCALE"):                    # x := x * 2^q
                with m.If(q > 0):
                    m.d.sync += [x.eq(x << 1), q.eq(q - 1)]
                with m.Elif(q < 0):
                    m.d.sync += [x.eq(x >> 1), q.eq(q + 1)]
                with m.Else():
                    m.d.sync += [z.eq(x), x.eq(self.b << G), k.eq(1)]   # z := e^a
                    m.next = "LN_RANGE"
            with m.State("LN_RANGE"):                     # b into [1, 2), z -= q ln 2
                m.d.comb += [zop.eq(LN2), zsub.eq(x >= TWO)]
                with m.If(x >= TWO):
                    m.d.sync += [z.eq(zres), x.eq(x >> 1)]
                with m.Elif(x < ONE):
                    m.d.sync += [z.eq(zres), x.eq(x << 1)]
                with m.Else():
                    m.next = "LN_STEP"
            with m.State("LN_STEP"):                      # x -> 2, z += Σ L[k]
                m.d.comb += zsub.eq(0)
                with m.If(xsum <= TWO):
                    m.d.sync += [z.eq(zres), x.eq(xsum)]
                with m.Elif(k == K):
                    m.next = "LN_FIN"
                with m.Else():
                    m.d.sync += k.eq(k + 1)
            with m.State("LN_FIN"):                       # z -= ln 2
                m.d.comb += [zop.eq(LN2), zsub.eq(1)]
                m.d.sync += [z.eq(zres), self.done.eq(1)]
                m.next = "IDLE"
        return m


def reference(a: float, b: float) -> float:
    return math.exp(a) - math.log(b)


class ComplexEmlGate(Elaboratable):
    """``eml(a, b) = exp(a) - Log(b)`` for complex ``a = ar + i ai``,
    ``b = br + i bi`` (principal ``Log``, ``arg`` in ``(-pi, pi]``).

    The real gate's datapath plus the circular shift-add mode (Walther's
    unified CORDIC): a second barrel shifter, a ``y``-adder and a table of
    ``atan(2^-k)``.  Still no multiplier:

    * ``e^ar / Kc`` by the exp steps (start from ``ar - ln Kc``, ``Kc`` the
      rotation gain), then rotate ``(e^ar/Kc, 0)`` by ``ai`` (reduced into
      ``(-pi, pi]`` and a quadrant) -> ``(e^ar cos ai, e^ar sin ai)``;
    * vector ``(br, bi)`` onto the real axis (left half-plane pre-rotated by
      ``±pi/2``, so ``arg = pi`` on the negative axis): ``x -> Kc|b|`` while
      ``-arg b`` accumulates onto the imaginary part;
    * ``ln(Kc|b|)`` by the ln steps, accumulated onto ``Re + ln Kc``.
    """

    def __init__(self, W: int = 24, F: int = 16, G: int = 4):
        self.W, self.F, self.G = W, F, G
        self.ar, self.ai = Signal(signed(W)), Signal(signed(W))
        self.br, self.bi = Signal(signed(W)), Signal(signed(W))
        self.start, self.done = Signal(), Signal()
        self.out_re, self.out_im = Signal(signed(W)), Signal(signed(W))

    def consts(self):
        one = 1 << (self.F + self.G)
        K = self.F + self.G
        kc = math.prod(math.sqrt(1 + 4.0 ** -i) for i in range(K + 1))
        c = lambda v: round(v * one)                                  # noqa: E731
        return {"L": [c(math.log(2))] + [c(math.log1p(2.0 ** -k)) for k in range(1, K + 1)],
                "A": [c(math.atan(2.0 ** -k)) for k in range(K + 1)],
                "LN2": c(math.log(2)), "LNK": c(math.log(kc)), "PI": c(math.pi),
                "TWOPI": c(2 * math.pi), "HALFPI": c(math.pi / 2)}

    def elaborate(self, platform):
        m = Module()
        F, G = self.F, self.G
        W = self.W + G
        K = F + G
        ONE, TWO = 1 << (F + G), 2 << (F + G)
        cs = self.consts()
        Lrom = Array(Const(v, signed(W + 2)) for v in cs["L"])
        Arom = Array(Const(v, signed(W + 2)) for v in cs["A"])
        LN2, LNK, PI, TWOPI, HALFPI = (Const(cs[n], signed(W + 2))
                                       for n in ("LN2", "LNK", "PI", "TWOPI", "HALFPI"))

        x, y, z = Signal(signed(W + 3)), Signal(signed(W + 3)), Signal(signed(W + 3))
        re, im = Signal(signed(W + 3)), Signal(signed(W + 3))
        k = Signal(range(K + 2))
        q = Signal(signed(8))

        # shared datapath
        shx, shy = Signal(signed(W + 3)), Signal(signed(W + 3))
        xop, yop = Signal(signed(W + 3)), Signal(signed(W + 3))
        xres, yres = Signal(signed(W + 4)), Signal(signed(W + 4))
        zop, zres = Signal(signed(W + 3)), Signal(signed(W + 5))
        zsub = Signal()
        m.d.comb += [shx.eq(x >> k), shy.eq(y >> k), xres.eq(x + xop), yres.eq(y + yop),
                     zres.eq(Mux(zsub, z - zop, z + zop)), xop.eq(shx), yop.eq(0),
                     zop.eq(Lrom[k]), self.out_re.eq(re >> G), self.out_im.eq(im >> G)]

        with m.FSM():
            with m.State("IDLE"):
                with m.If(self.start):
                    m.d.sync += [x.eq(ONE), y.eq(0), z.eq(self.ar << G), k.eq(1), q.eq(0),
                                 self.done.eq(0)]
                    m.next = "PRE"
            with m.State("PRE"):                          # z = ar - ln Kc
                m.d.comb += [zop.eq(LNK), zsub.eq(1)]
                m.d.sync += z.eq(zres)
                m.next = "EXP_RANGE"
            with m.State("EXP_RANGE"):
                m.d.comb += [zop.eq(LN2), zsub.eq(z >= 0)]
                with m.If(z < 0):
                    m.d.sync += [z.eq(zres), q.eq(q - 1)]
                with m.Elif(zres >= 0):
                    m.d.sync += [z.eq(zres), q.eq(q + 1)]
                with m.Else():
                    m.next = "EXP_STEP"
            with m.State("EXP_STEP"):
                m.d.comb += zsub.eq(1)
                with m.If(zres >= 0):
                    m.d.sync += [z.eq(zres), x.eq(xres)]
                with m.Elif(k == K):
                    m.next = "EXP_SCALE"
                with m.Else():
                    m.d.sync += k.eq(k + 1)
            with m.State("EXP_SCALE"):                    # x = e^ar / Kc
                with m.If(q > 0):
                    m.d.sync += [x.eq(x << 1), q.eq(q - 1)]
                with m.Elif(q < 0):
                    m.d.sync += [x.eq(x >> 1), q.eq(q + 1)]
                with m.Else():
                    m.d.sync += [y.eq(0), z.eq(self.ai << G)]
                    m.next = "ANG_RANGE"
            with m.State("ANG_RANGE"):                    # ai into (-pi, pi]
                m.d.comb += [zop.eq(TWOPI), zsub.eq(z > PI)]
                with m.If((z > PI) | (z <= -PI)):
                    m.d.sync += z.eq(zres)
                with m.Else():
                    m.next = "QUAD"
            with m.State("QUAD"):                         # into [-pi/2, pi/2]
                m.d.comb += [zop.eq(HALFPI), zsub.eq(z > 0)]
                with m.If(z > HALFPI):
                    m.d.sync += [x.eq(-y), y.eq(x), z.eq(zres)]
                with m.Elif(z < -HALFPI):
                    m.d.sync += [x.eq(y), y.eq(-x), z.eq(zres)]
                m.d.sync += k.eq(0)
                m.next = "ROT"
            with m.State("ROT"):                          # rotate by z
                m.d.comb += [zop.eq(Arom[k])]
                with m.If(z >= 0):
                    m.d.comb += [xop.eq(-shy), yop.eq(shx), zsub.eq(1)]
                with m.Else():
                    m.d.comb += [xop.eq(shy), yop.eq(-shx), zsub.eq(0)]
                m.d.sync += [x.eq(xres), y.eq(yres), z.eq(zres)]
                with m.If(k == K):
                    m.next = "VEC_INIT"
                with m.Else():
                    m.d.sync += k.eq(k + 1)
            with m.State("VEC_INIT"):                     # save e^a; load b
                m.d.sync += [re.eq(x), z.eq(y), x.eq(self.br << G), y.eq(self.bi << G)]
                m.next = "VEC_PRE"
            with m.State("VEC_PRE"):                      # left half-plane: rotate by -/+ pi/2
                m.d.comb += [zop.eq(HALFPI), zsub.eq(y >= 0)]
                with m.If(x < 0):
                    with m.If(y >= 0):
                        m.d.sync += [x.eq(y), y.eq(-x), z.eq(zres)]
                    with m.Else():
                        m.d.sync += [x.eq(-y), y.eq(x), z.eq(zres)]
                m.d.sync += k.eq(0)
                m.next = "VEC"
            with m.State("VEC"):                          # y -> 0, z -= arg
                m.d.comb += [zop.eq(Arom[k])]
                with m.If(y >= 0):
                    m.d.comb += [xop.eq(shy), yop.eq(-shx), zsub.eq(1)]
                with m.Else():
                    m.d.comb += [xop.eq(-shy), yop.eq(shx), zsub.eq(0)]
                m.d.sync += [x.eq(xres), y.eq(yres), z.eq(zres)]
                with m.If(k == K):
                    m.next = "LN_INIT"
                with m.Else():
                    m.d.sync += k.eq(k + 1)
            with m.State("LN_INIT"):                      # im done; z = Re + ln Kc
                m.d.sync += [im.eq(z), z.eq(re), k.eq(1)]
                m.next = "LN_ADDK"
            with m.State("LN_ADDK"):
                m.d.comb += [zop.eq(LNK), zsub.eq(0)]
                m.d.sync += z.eq(zres)
                m.next = "LN_RANGE"
            with m.State("LN_RANGE"):
                m.d.comb += [zop.eq(LN2), zsub.eq(x >= TWO)]
                with m.If(x >= TWO):
                    m.d.sync += [z.eq(zres), x.eq(x >> 1)]
                with m.Elif(x < ONE):
                    m.d.sync += [z.eq(zres), x.eq(x << 1)]
                with m.Else():
                    m.next = "LN_STEP"
            with m.State("LN_STEP"):
                m.d.comb += zsub.eq(0)
                with m.If(xres <= TWO):
                    m.d.sync += [z.eq(zres), x.eq(xres)]
                with m.Elif(k == K):
                    m.next = "LN_FIN"
                with m.Else():
                    m.d.sync += k.eq(k + 1)
            with m.State("LN_FIN"):
                m.d.comb += [zop.eq(LN2), zsub.eq(1)]
                m.d.sync += [re.eq(zres), self.done.eq(1)]
                m.next = "IDLE"
        return m


def complex_reference(a: complex, b: complex) -> complex:
    import cmath
    return cmath.exp(a) - cmath.log(b)
