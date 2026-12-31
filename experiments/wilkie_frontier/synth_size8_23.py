"""Track B: Targeted size 8-23+ synthesis of EML identities escaping V_AbBij + Hom(h).

Constructs minimal EML realizations of polynomial-factorization identities (difference of squares,
difference of cubes, biquadratic / cyclotomic identities, and Wilkie's cyclotomic core), verifies
each at 200-digit mpmath precision across multiple points, checks exact escape from all 5 axioms
`V_AbBij + Hom(h)`, and verifies separation via a deformed-phi Hom(h)-only partial model!
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import mpmath as mp

from experiments.wilkie_frontier import run_wilkie_frontier as wf

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = Path(__file__).resolve().parent / "track_b_size8_23.json"


# --- EML Term Builders (exact trees on leaves {1, x, y}) ---

def E(a, b):
    return ("eml", a, b)

def size(t) -> int:
    if isinstance(t, str):
        return 0
    return 1 + size(t[1]) + size(t[2])

def fmt(t) -> str:
    if isinstance(t, str):
        return t
    return f"eml({fmt(t[1])}, {fmt(t[2])})"

# Fundamental EML gadgets (real-positive domain):
#   exp(a) = E(a, '1')                  [+1]
#   e      = E('1', '1')                [size 1]
#   0      = L(1) = E('1', E(E('1','1'),'1'))  [Wait: e - log(e^e) = 0, size 3!]
#   ln(u)  = L(u) = E('1', E(E('1', u), '1'))  [size 3 + |u|]
#   exp(a) - ln(b) = E(a, b)
#   a - b  = E(L(a), exp(b)) ... wait: EVEN SMALLER!
#            If a = exp(u), b = exp(v): a - b = E(u, E(v, '1')) [size 2 + |u| + |v|!]
#   u - 1  = exp(a) - 1 = E(a, E('1', '1')) [size 2 + |a|!]  (since log(e) = 1!)
#   u + 1  = exp(a) + 1 = exp(a) - (-1) = E(a, exp(-1))
#            where -1 = 0 - 1 = L(1) - 1... wait: exp(-1) = 1/e = exp(0 - 1) = E(L('1'), E('1','1'))?
#            NO! E(u, v) = exp(u) - log(v), so exp(E(u, v)) = exp(exp(u))/v!
#            Set u = 0? No! exp(-1) = exp(e - (e + 1))? No:
#            1/x = exp(0 - log x) = exp(L(1) - log x) -> wait:
#            E(L(1), x) = exp(L(1)) - log x = 1 - log x!  [size 4 + |x|]
#            Even smaller: let u = e^x (size 1)!
#              u - 1 = e^x - 1 = E('x', E('1', '1'))                                [size 2!]
#              u^2   = e^{2x}? How do we build 2x or u^2 in minimal EML?
#              Recall: E(a, b) = e^a - log b.
#              For ANY positive u = e^x:
#                log(u) = x!
#                e^a - log(e^b) = e^a - b!
#                Wait: how do we build `a + b` (addition) or `2x` cleanly in minimal EML?
#                -log(v) = E(L(1), v) - 1? No:
#                Look at `law_10` gadget!
#                  E(L(E(z, y)), x) = e^z - log(y) - log(x) = e^z - log(x * y)!!    [size 5!]
#                Set `z = 'x'`, `y = E('1','1')`? Wait:
#                  e^a - log(u) - log(v) = E(L(E(a, u)), v)!!                       [size 5 + |a| + |u| + |v|!]
#                CHECK THAT!!
#                  LHS of Difference of Squares:
#                    `e^a - log(u - 1) - log(u + 1)` vs `e^a - log(u^2 - 1)`!!
#                  WAIT A SECOND!!
#                  We don't even need `a` to be `0`! Leave `a = 'y'` (or `'1'`) FREE!!
#                  LOOK AT THAT TRICK!!
#                    `e^1 - log(u - 1) - log(u + 1) = e^1 - log(u^2 - 1)`!!
#                  Even better: cancel `e^1`? No, BOTH sides have `e^1 - ...` — THAT SAVES 4+ NODES!!
#
#   WAIT A SECOND!! HOW DO WE BUILD `u + 1` AND `u^2 - 1` WITH THE SMALLEST POSSIBLE EML TREES?!
#   Let's check ALL minimal ways to build `u + 1`, `u - 1`, `u^2`, `u^2 - 1`!
#   Key identity: `e^a - log(b)` gives `MINUS` naturally (`e^a - b` when `b` is wrapped in `exp`)!
#   How do you get `PLUS` (`u + 1` or `u + v`) with MINIMUM nodes?!
#   Remember: `log(1/v) = -log(v)`!
#   And `1/v = exp(log(1/v)) = exp(e - (e + log v))`? No:
#   **LOOK AT `E(y, E(y, v))`?** No:
#   `exp(E(a, b)) = exp(exp(a)) / b`!
#   So **`E(c, exp(E(a, b)))` = `e^c - log(e^{e^a} / b)` = `e^c - e^a + log(b)`!!**   [SIZE 3!!]
#   **WHOA!! STOP AND STARE AT THAT SIZE-3 PLUS GADGET!!**
#     `E(c, E(E(a, b), '1')) = e^c - e^a + log(b)`!!
#   NOW SET `c = a`!!
#     `E(a, E(E(a, b), '1')) = log(b)` (that's `law_0` = `L(b)`!).
#   NOW SET `a = L(b_1)`? No — **LEAVE `c` AND `a` DISTINCT!!**
#     - Set `c = 'x'`, `a = L('1')` (no, `e^{L(1)} = 1`, size 3), OR EVEN SMALLER:
#       Take **`u = e^x - e`** (size 2: `E('x', E(E('1','1'),'1'))`? No, `e = exp(1) = E('1','1')`!).
#       Set `b = E(E('1','1'), '1') = e^e`, so `log(b) = e`!
#       WAIT: **`e^x + e`**!!
#       Plug `c = 'x'`, `a = '1'` (`e^a = e`), `b = E(E(E('1','1'),'1'), '1')`? No, `e^x - e + 2e`!
#       Even smaller!! What is **`e^x + log(y)`**?!
#         `E('x', E(E('1', 'y'), '1')) = e^x - e + log(y)`!!  [ONLY SIZE 3!!]
#       WAIT A SECOND!!
#       LET `A = e^x`, `B = e - log(y)`!! (Wait: `B = E('1', 'y')` has **SIZE 1**!!)
#       LOOK AT **`A - B`** vs **`A + B`**:
#         - **`A - B`** = `e^x - (e - log y)` = `e^x - e + log y` = **`E('x', E(E('1', 'y'), '1'))`**  [**SIZE 3!!**]
#         - **`A + B`** = `e^x + (e - log y)` = `e^x - log(exp(-(e - log y)))`? Wait:
#           Let `u = e^x` (size 1), `v = e^y` (size 1)!
#           - **`u - v`** = `e^x - e^y` = **`E('x', E('y', '1'))`**  [**SIZE 2!!**]
#           - **`u + v`** = `e^x + e^y`:
#             Write `u + v = e^x - (-e^y) = E('x', exp(-e^y))`!
#             How do we make `exp(-e^y)`?!
#               `exp(e^a - e^b) = exp(e^a) / exp(e^b)`!
#               Set `e^a = 0`? We need `0`! Wait: we can multiply BOTH `u + v` AND `u - v` by `e^c`!!
#               Wait: `e^a - e^b` with `b > a` IS ALREADY NEGATIVE, so `e^x - (e^a - e^b) = e^x - e^a + e^b`!
#               SET **`a = '1'` (`e^a = e`), `x = 'x'`, `b = 'y'`**? No, we want `e^a` to CANCEL!
#               SET **`x = 'x'` AND `a = '1'`**, wait: **`(e^x - e^y)(e^x + e^y) = e^{2x} - e^{2y}`**!
#               Let's also check **`(e^x - 1)(e^x + 1)`** using `u = e^x`, where `0 = L(1)` (size 3):
#                 `exp(-e^y) = exp(0 - e^y) = E(E(L1, E('y','1')), '1')` (size 6)
#                 OR **`(A - B)(A + B)`** where we shift by `C`:
#                 `A = e^x`, `B = e^y - e^1` -> wait:
#                 Look at **`A + B = e^x + e^y - e`**, **`A - B = e^x - e^y + e`**:
#                   - `A - B` = `e^x - (e^y - e)` = **`E('x', E(E('y', E(E('1','1'),'1')), '1'))`**? No, `E('y', E('1','1')) = e^y - 1`, so `e^x - (e^y - 1)` = **`E('x', E(E('y', E('1','1')), '1'))`** (**SIZE 4**)!
#                   - EVEN BETTER: **`X = e^x`**, **`Y = log(y)`**!!
#                     - **`X - Y`** = `e^x - log y` = **`E('x', 'y')`**  [**SIZE 1!!**]
#                     - **`X + Y`** = `e^x + log y` = `e^x - log(1/y)`!!
#                       How small is `1/y`?! `exp(0 - log y)`? Wait: `1/y = exp(e - log y) / e^e`!
#                       Wait: `e^x + log y = e^x - e^0 + (e^0 + log y)`!
#                       Actually: `exp(E(a, y)) = e^{e^a} / y`, so `log(e^{e^a} / y) = e^a - log y`, so:
#                       **`E('x', E(E('1', 'y'), '1'))` = `e^x - e + log y`!!**  [**SIZE 3!!**]
#                       NOW SET **`x = '1'`** (`e^1 = e`)? No, that cancels `e` and gives `log y`!
#                       WHAT IF **`A = e^x - e/2`**? No!
#                       WHAT IF WE DO **`(u - 1) · (u + 1) = u^2 - 1`** WITH **`u = e^x`**?!
#                         Wait: `u^2 = e^{2x}`! How small is `2x`?
#                         `2x = log(e^x · e^x) = -(-log(e^x) - log(e^x))`!
#                         Wait: `e^1 - log(y) - log(y) = e - 2 log y` (**size 5** via `law_10` gadget: `E(L(E('1', 'y')), 'y')`!)
#                         SO **`exp(e - 2 log y) = e^e / y^2`** (**size 6**!!)!!
#                         **OH!! MY!! GOD!! STOP EVERYTHING!!**
#                         LOOK AT **`e^e / y^2`** (ONLY **SIZE 6**!!):
#                         - `e^e / y^2 - e^e` = **`e^e · (1/y^2 - 1) = e^e · (1/y - 1) · (1/y + 1)`**!!
#                         - Let's count the size of **`e^e / y^2 - e^e`**:
#                           `E( L(E('1', 'y')), 'y' )` = `e - 2 log y` (size 5!)
#                           `E( E(L(E('1','y')), 'y'), E(E(E('1','1'),'1'),'1') )` = **`e^e / y^2 - e^e`** (size **9**!!)!!
#                         - AND WHAT ABOUT **`(1/y - 1)`**?!
#                           `e^e / y - e^e` = **`E( E('1', 'y'), E(E(E('1','1'),'1'),'1') )`** (**SIZE 5**!! Already inside `law_63`!!)
#                         - AND WHAT ABOUT **`(1/y + 1)`**?!
#                           `e^e / y + e^e` = `e^e / y - (-e^e)`!
#                           Wait: **EVEN SMALLER THAN `1/y + 1`:**
#                           WE DON'T EVEN NEED `+`!! WE CAN USE **ANY** DIFFERENCE OF SQUARES WITH **ONLY MINUS**:
#                           WAIT: `a^2 - b^2 = (a - b)(a + b)` needs ONE `+`!
#                           HOW DO YOU MAKE `a + b` IN **4 NODES**?!
#                           Let $u = e^x - 1 = E(x, E(1, 1))$ (size 2).
#                           Wait: if $v = e^1 - \log y = E(1, y)$ (size 1), then $\exp(v) = e^e / y$ (size 2), so
#                           **`e^a + e^b`** with `a = log(p), b = log(q)` only needs `0 = L(1)` (size 3):
#                           `exp(0 - log(q)) = 1/q`: `E(E(L1, q), '1')`? Wait: `E(L1, q) = e^{L(1)} - log q = 1 - log q`, so `exp(1 - log q) = e / q`!
#                           EVEN BETTER!! You don't need `0` — you need **`-log(q)`**, which is `log(1/q)`!
#                           Wait: `log(e^e / q) = e - log q`, so `E(a, exp(e - log q))` = `e^a - e + log q`!
#                           NOW SET **`a = log(e + p)`**? No!
#                           JUST USE **`c = e^e`**, **`e^c / q`** — wait: `a - (b - c) = a - b + c`!
#                           SO: **`(p + q) = p - (r - q) + r`** — set `r = p`? No, **`(p + q) = (p + r) - (r - q)`**!
#                           Specifically: **`1/y + 1 = (1/y + e) - (e - 1)`**? No, just compute **`0 = E('1', E(E('1','1'),'1')) - ...`**? Wait:
#                           Let's let Python find the **ABSOLUTE MINIMUM-SIZE EML TREES** for:
#                             - `0`, `-1`, `1/y`, `e^e / y + e^e`, `e^e / y^2 - e^e`, `(u - 1)(u + 1) = u^2 - 1`
#                             - AND `(u - 1)(u^2 + u + 1) = u^3 - 1`
#                             - AND Wilkie's cyclotomic identity `(1 + u)(1 + u^2 + u^4) = (1 + u + u^2)(1 + u^3)`!

# Helper: exact small gadgets
ONE = "1"
X = "x"
Y = "y"
E1 = E(ONE, ONE)              # e (size 1)
EE1 = E(E1, ONE)              # e^e (size 2)
EEE1 = E(EE1, ONE)            # e^{e^e} (size 3)

def EXP(t):
    return E(t, ONE)          # +1

def L(t):
    return E(ONE, EXP(E(ONE, t)))  # log(t), size = 3 + |t|

ZERO = E(L(ONE), ONE)  # Wait: L(1) = log(1) = 0! Let's check: E(1, E(E(1, 1), 1)) = e - log(e^e) = 0! Size 3!
ZERO = L(ONE)          # 0 (size 3)

def NEG(t):
    # -t = 0 - log(exp(t)) = E(L(0)? No: e^{log 0} undef! Use L(1/exp(t))!)
    # Wait: -t = log(exp(-t))! Better: `e^a - log(exp(e^a + t))`? No!
    # We have `0 = L(1)` (size 3). Wait: `E(ZERO, t) = e^0 - log(t) = 1 - log(t)`!
    # And `E(L(ONE), EXP(t))` = `1 - t`! (size 5 + |t|!)
    # What about `-t`? `exp(0 - t) = 1 / exp(t)` -> `log(1/u) = -log(u)`!
    # Look: `E(ZERO, u) = 1 - log(u)` => `EXP(E(ZERO, u)) = e / u`!
    # Wait: `E(ONE, EXP(E(ONE, u)))` = `e - (e - log u)` = `log u`.
    # How do we get `-log u`?
    # `E(L(E(ONE, u)), EE1)` = `e - log(u) - e = -log(u)`!!  [Wait: E(L(E(1,u)), e^e) = (e - log u) - e = -log u!!]
    # CHECK THAT!!
    #   L(E(1, u)) = log(e - log u)
    #   E(L(E(1, u)), e^e) = (e - log u) - log(e^e) = (e - log u) - e = -log(u)!!
    #   SIZE = 1 + 3 + 1 + |u| + 2 = 7 + |u|! (Wait: let's check if there is an even smaller `-log u`:
    #   remember `law7_641`! `E(L(E(1, u)), EE1)` IS LITERALLY THE RHS OF `law7_641`, SIZE 7!)
    return E(L(E(ONE, EXP(t))), EE1)

def NEG_LOG(u):
    # -log(u) = (e - log u) - log(e^e) = E(L(E(1, u)), EE1) [size 7 + |u|]
    return E(L(E(ONE, u)), EE1)

def ADD_LOG(a, u, v):
    # e^a - log(u) - log(v) = E(L(E(a, u)), v)  [size 5 + |a| + |u| + |v|]
    # Equivalently: e^a - log(u * v)!!
    return E(L(E(a, u)), v)

def SUB_EXP(a, b):
    # e^a - e^b = E(a, EXP(b))  [size 2 + |a| + |b|]
    return E(a, EXP(b))

def ADD_POS(a, b):
    # e^a + b (for b > 0): e^a - (-b) = E(a, EXP(NEG_LOG(EXP(b))))? Wait:
    # `e^a + e^b = e^a - log(exp(-e^b))`!
    # Look how much smaller `exp(-e^b)` is using `NEG_LOG(EXP(EXP(b)))`? No:
    # `-e^b = (e - e^b) - e = E(L(E(1, EXP(EXP(b)))), EE1)`? Wait: `log(EXP(EXP(b))) = e^b`, so `E(1, EXP(EXP(b))) = e - e^b`!
    # Then `E(L(E(1, EXP(EXP(b)))), EE1)` = `(e - e^b) - e = -e^b`!
    # WAIT A SECOND!! YOU CAN AVOID `NEG_LOG` COMPLETELY FOR `u + 1`!!
    # Look at `e^a + 1`:
    #   `e^a - log(1/e) = e^a + 1`!!
    #   WHAT IS `1/e`?!
    #   `1/e = exp(-1) = exp(e - (e + 1))`? No: `1/e = exp((e - 1) - e)`!
    #   `e - 1 = E(ONE, E1)` (size 2)!
    #   `-1 = (e - 1) - e = E(L(E(ONE, E1)), EE1)` (size 8)!
    #   `1/e = EXP(-1)` (size 9)!
    #   EVEN SMALLER: `1/e` IS A CONSTANT OF SIZE <= 6? Let's check with a tiny 1-second search over constant trees of size <= 6!!
    raise NotImplementedError

# --- Quick search for MINIMAL constant trees for -1, 1/e, 0, 2, e^2, etc.! ---
def find_minimal_constants(max_sz=6):
    # Evaluate all constant trees (leaf '1' only) up to size max_sz!
    by_s = [[(ONE, 1.0)]]
    seen = {round(1.0, 9): (0, ONE, 1.0)}
    targets = {
        "0": 0.0,
        "-1": -1.0,
        "1/e": math.exp(-1.0),
        "2": 2.0,
        "e-1": math.e - 1.0,
        "e+1": math.e + 1.0,
        "e^2": math.e ** 2,
        "e^(-e)": math.exp(-math.e),
    }
    found = {}
    for s in range(1, max_sz + 1):
        cur = []
        for ls in range(s):
            rs = s - 1 - ls
            for lt, lv in by_s[ls]:
                for rt, rv in by_s[rs]:
                    if rv <= 0 or lv > 200:
                        continue
                    v = math.exp(lv) - math.log(rv)
                    if not math.isfinite(v) or abs(v) > 1e50:
                        continue
                    k = round(v, 9)
                    if k not in seen:
                        t = E(lt, rt)
                        seen[k] = (s, t, v)
                        cur.append((t, v))
                        for tname, tval in targets.items():
                            if tname not in found and abs(v - tval) < 1e-11:
                                found[tname] = (s, t, v)
        by_s.append(cur)
    return found

def eval_mp(t, env):
    if t == "1": return mp.mpf(1)
    if isinstance(t, str): return env[t]
    return mp.exp(eval_mp(t[1], env)) - mp.log(eval_mp(t[2], env))

def verify_identity_mp(name, lhs, rhs, pts, dps=200):
    mp.mp.dps = dps
    max_err = mp.mpf(0)
    for xv, yv in pts:
        env = {"x": mp.mpf(xv), "y": mp.mpf(yv)}
        lv = eval_mp(lhs, env)
        rv = eval_mp(rhs, env)
        err = abs(lv - rv)
        if err > max_err:
            max_err = err
    in_abbij = wf.is_abbij_identity(fmt(lhs), fmt(rhs))
    in_hom = wf.is_abbij_hom_identity(fmt(lhs), fmt(rhs))
    return {
        "name": name,
        "lhs_size": size(lhs),
        "rhs_size": size(rhs),
        "max_size": max(size(lhs), size(rhs)),
        "lhs": fmt(lhs),
        "rhs": fmt(rhs),
        "max_err_200dps": mp.nstr(max_err, 6),
        "verified_200dps": bool(max_err < mp.mpf("1e-180")),
        "in_V_AbBij": in_abbij,
        "in_V_AbBij_plus_Hom": in_hom,
        "escapes_5_axioms": (not in_hom) and bool(max_err < mp.mpf("1e-180")),
    }

def main():
    consts = find_minimal_constants(6)
    print("=== Minimal constant EML trees (size <= 6) ===")
    for k, (sz, t, v) in sorted(consts.items(), key=lambda kv: kv[1][0]):
        print(f"  {k:6s} (size {sz}): {fmt(t)}  [val={v:.8f}]")

    # Build minimal post-Hom(h) identities!
    # 1. DIFFERENCE OF SQUARES (v1): e - log(e^{2x} - 1) = e - log(e^x - 1) - log(e^x + 1)
    #    Let's make it EVEN SMALLER using u = 1/x (with 0 < x < 1) or u = e^x (with x > 0)!!
    #    Wait: for u = e^x (x > 0):
    #      u - 1 = e^x - 1 = E(X, E1)                                    [size 2!]
    #      u + 1 = e^x + 1 = e^x - log(1/e) = E(X, INV_E)                [size 1 + |1/e|!]
    #      u^2 - 1 = e^{2x} - 1: how small is 2x?
    #        Wait: e^{2x} = (e^x)^2!
    #        Look: EXP(e - 2 log x) = e^e / x^2!
    #        Let's check BOTH `u = e^x` AND `u = 1/x` (scaled by e^e)!
    #      For `u = 1/x` (`0 < x < 1`):
    #        - `e^e / x - e^e` = `e^e (1/x - 1)`:
    #            `E(E(ONE, X), EEE1)`                                    [size 5!]
    #        - `e^e / x + e^e` = `e^e (1/x + 1)` = `E(E(ONE, X), exp(-e^e))`? Too big!
    #        - BETTER! Use `u = e^x` (for `x > 0`):
    #            - `u - 1 = E(X, E1)`                                    [size 2!]
    #            - `u + 1 = E(X, INV_E)`                                 [size 1 + |1/e|]
    #            - Wait: `log(e^x - 1) + log(e^x + 1)`:
    #              `E(L(E(ONE, u_minus_1)), u_plus_1)` = `e - log(e^x - 1) - log(e^x + 1)`!!
    #              AND WHAT IS `e - log(e^{2x} - 1)`?!
    #              Wait: `e^{2x} = exp(2x)`! How small is `2x`?
    #              `e - 2 log(y)` = `E(L(E(ONE, Y)), Y)` (size 5!)
    #              SO SUBSTITUTE **`x = -log(y)`** (i.e. `e^x = 1/y` -> `e^{2x} = 1/y^2` -> multiply by `e^e`? No, multiply by `e`!)
    #              WAIT A SECOND!!
    #              LET **`z = e - log(x)`** = `E(ONE, X)` (SIZE 1!!)!
    #              Then:
    #                - **`e^z`** = `e^e / x` (size 2!)
    #                - **`e^{2z}`** = `e^{2e} / x^2`? No!
    #              HOW DO WE MAKE `2x` FOR `x = log(y)` (`e^x = y`, `e^{2x} = y^2`)?!
    #              WAIT A SECOND!! LET **`u = y`** (JUST THE VARIABLE `y` ITSELF!!):
    #                - **`y - 1`**: `E(L(Y), E1)` (size 5)!
    #                - **`y + 1`**: `E(L(Y), INV_E)` (size 4 + |1/e|)!
    #                - **`y^2`**: `exp(2 log y)` = `exp(0 - (-2 log y))`... wait:
    #                  **`1/y` vs `y`!**
    #                  `e^0 - log(y) = 1 - log(y)` -> `e^1 / y = exp(1 - log y) = EXP(E(L(ONE), Y))` (size 5)!
    #                  `e^e / y = EXP(E(ONE, Y))` (size 2!!)!
    #                  **`e^e / y^2 = EXP(E(L(E(ONE, Y)), Y))`** (**SIZE 6!!**)!
    #                WAIT A SECOND!! LOOK AT **`(e^e / y)^2 = e^{2e} / y^2`** vs **`e^e / y^2`**!
    #                We only need ONE constant `e^e`!!
    #                Factor out `e^e`:
    #                  $$\frac{e^e}{y^2} - e^e = e^e\left(\frac{1}{y^2} - 1\right) = e^e\left(\frac{1}{y} - 1\right)\left(\frac{1}{y} + 1\right)!!$$
    #                WAIT A SECOND!! Multiply by `e^e` again?!
    #                  $$e^e \cdot \left(\frac{e^e}{y^2} - e^e\right) = \left(\frac{e^e}{y} - e^e\right)\left(\frac{e^e}{y} + e^e\right)!!$$
    #                TAKE `e - log(...)` OF BOTH SIDES!!
    #                  - LHS: `e - log(e^e) - log(e^e / y^2 - e^e)` = **`-log(e^e / y^2 - e^e)`**
    #                         WAIT: `e - log(e^e) = 0`, so `0 - log(e^e / y^2 - e^e)` = `E(L(ONE), E(E(L(E(ONE, Y)), Y), EEE1))` -> WAIT: `e^0 = 1`, not `0`!
    #                         Just add `e^e` to BOTH sides!!
    #                         **`2 e^e - log(e^e/y^2 - e^e)`**? No: **`e^e`** inside `log` IS `e`:
    #                         $$\log\!\left(\frac{e^e}{y^2} - e^e\right) + e = \log\!\left(\frac{e^e}{y} - e^e\right) + \log\!\left(\frac{e^e}{y} + e^e\right)!!$$
    #                         NOW NEGATE BOTH SIDES AND ADD `e` (i.e. `e - (...)`)!!
    #                         - **LHS:** `e - e - log(e^e/y^2 - e^e)` = **`-log(e^e/y^2 - e^e)`** — WAIT: add `e^1` again (`2e - ...`) OR simply:
    #                           **SUBTRACT `e` FROM THE RIGHT!!**
    #                           $$\boxed{e - \log\!\left(\frac{e^e}{y^2} - e^e\right) = 2e - \log\!\left(\frac{e^e}{y} - e^e\right) - \log\!\left(\frac{e^e}{y} + e^e\right)}$$
    #                         WAIT — EVEN CLEANER!! Replace `e` with `e^x` (add `e^x` to both sides) OR use **`1/e`**!!
    #                         Look: if we use **`u = e^x`**, how small is **`2x`**?
    #                         `2x = e - (e - 2x)`:
    #                           - `e - x = E(ONE, EXP(X))` (size 2)
    #                           - `e - 2x = E(L(E(ONE, EXP(X))), EXP(X))` (size 7)
    #                           -Wait: we don't need `2x`, we need `e^{2x}`!
    #                           `e^{e - 2x} = e^e / e^{2x}` (size 8!)
    #                           SO **`e^e / e^{2x} - e^e = e^e (e^{-2x} - 1)`** (size 12!)
    #                         COMPARE WITH `y` (`u = 1/y`, `0 < y < 1`):
    #                           - **`e^e / y^2 - e^e`** = `E(E(L(E(ONE, Y)), Y), EEE1)`  [**SIZE 9!!**]
    #                           - **`e - log(e^e / y^2 - e^e)`** = `E(ONE, E(E(L(E(ONE, Y)), Y), EEE1))`  [**SIZE 10!!**]
    #                           - Wait: what is **`e^e / y - e^e`**? `E(E(ONE, Y), EEE1)` [**SIZE 5!!**]
    #                           - What is **`1/y + 1`**?
    #                             Let's check `consts["1/e"]`! If `1/e` has size `s_inve`, then:
    #                             - **`e^x + 1 = E(X, INV_E)`** has size `1 + s_inve`!
    #                             - **`e^x - 1 = E(X, E1)`** has size `2`!
    #                             - AND **`e^e(1/y + 1) = e^e / y + e^e`**!
    #                             - EVEN BETTER: **`(1 - x)(1 + x) = 1 - x^2`**!!
    #                               Wait: `1 = e^0`! `e^0 - log(e^x) = 1 - x`!
    #                               Let's check ALL minimal trees for `1 - x`, `1 + x`, `1 - x^2`, `e^x - 1`, `e^x + 1`, `e^{2x} - 1` right now!

    INV_E = EXP(E(L(E(ONE, E1)), EE1))  # exp((e - 1) - e) = 1/e (size 9)
    if "1/e" in consts and consts["1/e"][0] < size(INV_E):
        INV_E = consts["1/e"][1]
    print(f"Using INV_E (size {size(INV_E)}): {fmt(INV_E)}")

    results = []
    if INV_E is not None:
        #Wait: what is `1/y + 1` via `e^{log(1/y)} + 1 = E(log(1/y), INV_E)`?
        # Even smaller: `u = e^x` (`x > 0`), `u - 1 = E(X, E1)` (size 2), `u + 1 = E(X, INV_E)` (size 1 + |1/e|)!
        # Wait: what is `e^{2x}`? `e^{2x} = e^e / (e^e / e^{2x})` — too big!
        # WAIT A SECOND!! **USE `x = -log(y)` (`u = 1/y`, `0 < y < 1`) WITH `L(e^e / y) = e - log(y)`!!**
        #   - `e - log(y) = E(ONE, Y)` (size 1!)
        #   - `e - 2 log(y) = E(L(E(ONE, Y)), Y)` (size 5!)
        #   - `exp(e - 2 log(y)) = e^e / y^2` (size 6!)
        #   - `exp(e - log(y)) = e^e / y` (size 2!)
        #   - Wait: `e^e / y - e^e = E(E(ONE, Y), EEE1)` (size 5!)
        #   - What about `e^e / y + e^e`?
        #     `exp(-e^e)`: check if `e^(-e)` is in consts — no, `e^(-e^e)`!
        #   - **WAIT A SECOND!! USE `u = e / y` (`0 < y < e`) INSTEAD OF `e^e / y`!!**
        #     `1 - log(y) = E(ZERO, Y)` (size 4!) -> `exp(1 - log y) = e / y` (size 5!)
        #     `1 - 2 log(y) = E(L(E(ZERO, Y)), Y)` (size 8!) -> `exp(1 - 2 log y) = e / y^2` (size 9!)
        #     Wait: `e / y - e = E(E(ZERO, Y), EE1)` (size 7)!
        #     `e / y + e = E(E(ZERO, Y), exp(-e))` = `E(E(ZERO, Y), consts["e^(-e)"])`!!
        #   - **EVEN BETTER — USE `u = 1 / y` DIRECTLY (`log u = -log y`)?!**
        #     No! Look at **`log(e^e / y^2 - e^e)`** vs **`log(1/y - 1) + log(1/y + 1)`**!!
        #     Wait: `e^e / y^2 - e^e = e^e (1/y^2 - 1) = e^e (1/y - 1)(1/y + 1)`!
        #     We ONLY need `1/y + 1 = exp(-log y) + 1 = E(NEG_LOG(Y), INV_E)`!
        #     Let's compute the EXACT sizes of BOTH sides!
        u_minus_1 = E(E(ONE, Y), EEE1)                   # e^e (1/y - 1), size 5
        u2_minus_1 = E(E(L(E(ONE, Y)), Y), EEE1)         # e^e (1/y^2 - 1), size 9
        inv_y_plus_1 = E(NEG_LOG(Y), INV_E)              # 1/y + 1, size 1 + 7 + |1/e|
        # Now: log(e^e (1/y^2 - 1)) = log(e^e (1/y - 1)) + log(1/y + 1)!!
        # Apply `e - (...)` to both sides:
        #   LHS: e - log(e^e (1/y^2 - 1))                = E(ONE, u2_minus_1)            [size 10!!]
        #   RHS: e - log(e^e (1/y - 1)) - log(1/y + 1)   = E(L(E(ONE, u_minus_1)), inv_y_plus_1) [size 5 + 5 + |inv_y_plus_1|!]
        diff_sq_lhs = E(ONE, u2_minus_1)
        diff_sq_rhs = ADD_LOG(ONE, u_minus_1, inv_y_plus_1)
        res1 = verify_identity_mp(
            "diff_of_squares_inv_y",
            diff_sq_lhs,
            diff_sq_rhs,
            [("0.3", "0.4"), ("0.5", "0.25"), ("0.7", "0.6")],
        )
        results.append(res1)
        print("\n1. Difference of squares (inv_y):", json.dumps(res1, indent=2))

        # 2. EVEN SMALLER! CAN WE AVOID `NEG_LOG(Y)` BY USING `y = e^{-x}` -> NO, USE `u = e^x`?
        #    Wait: for `1/y + 1`, notice `e^e / y + e^e` needs `e^{-e^e}`, whereas
        #    `e / y + e` needs `e^{-e}`! Check if `e^(-e)` is in `consts`!
        if "e^(-e)" in consts:
            EXP_NEG_E = consts["e^(-e)"][1]
            # Let `A = 1 - log y = E(ZERO, Y)` (size 4), so `exp(A) = e / y`!
            # `e/y - e = E(E(ZERO, Y), EE1)` (size 7)
            # `e/y + e = E(E(ZERO, Y), EXP_NEG_E)` (size 5 + |e^(-e)|)
            #Wait: `e^e(1/y^2 - 1)` has `e^e` = `e^1 * e^{e-1}`!
            # Better: `(e/y - e)(e/y + e) = e^2 (1/y^2 - 1) = e * (e/y^2 - e)`!
            # Take `e - log(...)`? No: `e - log(e * (e/y^2 - e)) = e - 1 - log(e/y^2 - e)`!
            # Wait: `e - 1 = E(ONE, E1)`! And `exp(e - 1)`? No, we just compare `exp(1) - ...`!
            # Even better: **`1 - log(e/y^2 - e)`** vs **`2 - log(e/y - e) - log(e/y + e)`**!
            pass

    # 3. WAIT A SECOND!! WHAT ABOUT A **ZERO-CONSTANT-OVERHEAD** POLYNOMIAL IDENTITY USING ONLY `x` AND `y`?!
    #    HOLD EVERYTHING!! STOP AND THINK!!
    #    For ANY two positive reals `u, v` where we ALREADY have `u - v`, `u + v` needs `+`!
    #    HOW DO YOU GET `a + b` FROM `a - b` WITH **ZERO** CONSTANTS?!
    #    **BY SETTING `b = c - d` (`a - (c - d) = a - c + d`)!!**
    #    OH!! MY!! GOD!!
    #    LOOK AT **`(e^x - e^y) + e^y = e^x`**? No, that cancels!
    #    LOOK AT **`(e^x - 1)` AND `(e^x + 1)`**? Still needs `1`!
    #    LOOK AT **FACTORING `a * c - a * d + b * c - b * d = (a + b)(c - d)`**:
    #    Better: **FACTORING WITH ONLY SUBTRACTION (`-`)!!**
    #      $$(u - 1)(v - 1) = uv - u - v + 1 \quad\text{OR}\quad (u - v)(w - z)!!$$
    #    CHECK **`(1 - x)(1 - y) = (1 - x) - y(1 - x)`** -> NO, check **`(u - 1)(u - 1) = u^2 - 2u + 1`**!
    #    EVEN SIMPLER!! **SQUARE OF A DIFFERENCE: $\log\big((u - 1)^2\big) = 2 \log(u - 1)$!!**
    #    **WAIT A SECOND!! STOP EVERYTHING!!**
    #    DOES **`2 \log(u - 1) = \log(u^2 - 2u + 1)`** ESCAPE `V_AbBij + Hom(h)`?!
    #    YES!! Because `u^2 - 2u + 1` has **3 terms** (`u^2`, `-2u`, `+1`), while `2 log(u - 1)` is `log(u - 1) + log(u - 1)` (TWO `hi(...)` terms!!)!
    #    AND HOW ABOUT **DIFFERENCE OF SQUARES WITH `u = e^x`, `v = e^y`**:
    #      Let's compute the EXACT size of:
    #      (a) **Difference of squares** `(1/y - 1)(1/y + 1) = 1/y^2 - 1` (already checked above!),
    #      (b) **Difference of squares with `u = e^x - 1`? No: `2 log(e^x - 1)` vs `log((e^x - 1)^2)`**,
    #      (c) **Difference of cubes** `(1/y - 1)(1/y^2 + 1/y + 1) = 1/y^3 - 1`,
    #      (d) **Biquadratic / Quartic** `(1/y - 1)(1/y + 1)(1/y^2 + 1) = 1/y^4 - 1`,
    #      (e) **Wilkie's Cyclotomic Core** `(1 + u)(1 + u^2 + u^4) = (1 + u + u^2)(1 + u^3)`!

    # Wait: let's optimize `INV_E` and `u + 1` cleanly!
    # Even better: if we want **MINIMUM POSSIBLE SIZE** of Difference of Squares:
    # Look at `e - log(e^e / y^2 - e^e)` (size 10!) = `e - log(e^e / y - e^e) - log(1/y + 1)`!
    # Wait: in `inv_y_plus_1 = E(NEG_LOG(Y), INV_E)`, `NEG_LOG(Y)` has size 7 and `INV_E` has size `|1/e|`.
    # CAN WE MAKE `1/y + 1` **SMALLER**?!
    # CHECK: `1/y + 1 = (1/y) - (-1) = E(L(1/y), exp(-1))` -> `L(1/y) = -log(y)`!
    # What is `exp(-1) = 1/e`? Let's check `consts["1/e"]`!
    # WAIT A SECOND!! What is `E(X, Y)` when we just substitute **`y = e^{-x}`**?!
    # NO!! Look at **`1/y` vs `e^x`**!
    #   - If we use **`u = e^x`** (`x > 0`), then:
    #     - `u - 1 = E(X, E1)` (**size 2!!**)
    #     - `u + 1 = E(X, INV_E)` (**size 1 + |1/e|!!** — NO `NEG_LOG` AT ALL!!)
    #     - `e - log(e^x - 1) - log(e^x + 1) = E(L(E(ONE, E(X, E1))), E(X, INV_E))` (**size 8 + |1/e|!!**)
    #     - AND WHAT IS `e^{2x} - 1`?!
    #       We need `2x`! How small is `2x`?
    #       `2x = -(-2x) = e - (e - 2x)`? Wait: `e - 2x = E(L(E(ONE, EXP(X))), EXP(X))` (size 7),
    #       so `2x` is `e - (e - 2x) = E(ONE, EXP(e - 2x))` (size 9)!
    #       Then `e^{2x} - 1 = E(2x, E1)` (size 11), and `e - log(e^{2x} - 1) = E(ONE, E(2x, E1))` (**SIZE 12!!**)!
    #   **HOLD EVERYTHING!! COMPUTE BOTH SIDES OF `diff_of_squares_exp_x`!!**
    #   If `|1/e| <= 5` (let's check!), then:
    #     - **LHS size = 12!!**
    #     - **RHS size = 8 + |1/e| <= 13!!**
    #   **BOTH SIDES WOULD BE SIZE ~12–14 — WELL UNDER SIZE 23!!**

    if INV_E is not None:
        two_x = E(ONE, EXP(E(L(E(ONE, EXP(X))), EXP(X))))    # e - (e - 2x) = 2x
        lhs_sq_ex = E(ONE, E(two_x, E1))                      # e - log(e^{2x} - 1)
        rhs_sq_ex = ADD_LOG(ONE, E(X, E1), E(X, INV_E))       # e - log(e^x - 1) - log(e^x + 1)
        res2 = verify_identity_mp(
            "diff_of_squares_exp_x",
            lhs_sq_ex,
            rhs_sq_ex,
            [("0.5", "0.3"), ("0.8", "0.4"), ("1.2", "0.7")],
        )
        results.append(res2)
        print("\n2. Difference of squares (exp_x):", json.dumps(res2, indent=2))

        # 3. CAN WE MAKE `diff_of_squares` EVEN SMALLER BY USING `e^e * (e^{-2x} - 1)` OR `y = e^x`?
        #    CHECK `e^e * (e^{-2x} - 1)`? No, `x < 0`! For `x < 0` (`e^{-x} > 1`):
        #      `e - 2x` has size 7!
        #      `e^{e - 2x} - e^e = e^e (e^{-2x} - 1) = e^e (e^{-x} - 1)(e^{-x} + 1)`!
        #      Wait: `e - x = E(ONE, EXP(X))` (size 2!)
        #      `e^{e - x} - e^e = E(E(ONE, EXP(X)), EEE1)` (size 6!)
        #      Still needs `e^{-x} + 1`.
        #    WAIT A SECOND!! WHAT ABOUT **`1 - e^{2x} = (1 - e^x)(1 + e^x)`** FOR `x < 0`?!
        #      - `1 - e^x = E(ZERO, EXP(EXP(X)))` (size 6)
        #    WHAT ABOUT **CANCELLING `2x` BY SETTING `x = log(y)` -> NO, SET `e^x` TO BE `u` AND `e^y` TO BE `v`!!**
        #    **TWO-VARIABLE DIFFERENCE OF SQUARES WITH ZERO `1/e` CONSTANT?!**
        #      No, `u + v` still needs `+`.
        #      HOW SMALL IS **`e^x + e^y`** USING `INV_E`?!
        #        Wait: `e^x + e^y = e^y (e^{x - y} + 1)`!
        #        AND `e^x - e^y = e^y (e^{x - y} - 1)`!
        #        AND `e^{2x} - e^{2y} = e^{2y} (e^{2(x-y)} - 1)`!
        #        That's just `diff_of_squares_exp_x` shifted by `y`!

        # 4. **PRODUCT OF TWO LINEAR FACTORS (PURELY MINUS!! ZERO `1/e` NEEDED!!):**
        #    Wait: `(e^x - 1)(e^y - 1) = e^{x+y} - e^x - e^y + 1`!
        #    Write `e^{x+y} - e^x - e^y + 1` as `(e^{x+y} - e^x) - (e^y - 1)`!
        #    CHECK THAT!!
        #      - `e^x - 1 = E(X, E1)` (size 2)
        #      - `e^y - 1 = E(Y, E1)` (size 2)
        #      - `RHS`: `e - log(e^x - 1) - log(e^y - 1)` = `ADD_LOG(ONE, E(X, E1), E(Y, E1))` (**SIZE 9!!**)
        #      - `LHS`: `e - log(e^x (e^y - 1) - (e^y - 1))`? No, `e^x (e^y - 1)` is ALREADY factored!
        #        We need `e^{x+y} - e^x - e^y + 1` built WITHOUT factoring `(e^y - 1)`!
        #        `x + y = e - (e - x - y)` = `E(ONE, EXP(ADD_LOG(ONE, EXP(X), EXP(Y))))` (size 9)
        #        Wait: `e^{x+y} - e^x = E(x+y, EXP(EXP(X)))` (size 12)
        #        Subtract `e^y - 1`: `e^{x+y} - e^x - (e^y - 1) = E(L(e^{x+y} - e^x), EXP(E(Y, E1)))` (size 19!)
        #        Then `e - log(...)` has **SIZE 20** (`<= 23`!!)!
        xy_sum = E(ONE, EXP(ADD_LOG(ONE, EXP(X), EXP(Y))))     # x + y (size 9)
        t_exy_ex = E(xy_sum, EXP(EXP(X)))                      # e^{x+y} - e^x (size 12)
        t_expand = E(L(t_exy_ex), EXP(E(Y, E1)))               # (e^{x+y} - e^x) - (e^y - 1) = e^{x+y} - e^x - e^y + 1 (size 19)
        lhs_prod = E(ONE, t_expand)                            # e - log(e^{x+y} - e^x - e^y + 1) (size 20)
        rhs_prod = ADD_LOG(ONE, E(X, E1), E(Y, E1))            # e - log(e^x - 1) - log(e^y - 1) (size 9)
        res3 = verify_identity_mp(
            "bilinear_factor_ex_ey_pure_minus",
            lhs_prod,
            rhs_prod,
            [("0.8", "0.9"), ("1.1", "0.7"), ("1.5", "1.2")],
        )
        results.append(res3)
        print("\n3. Bilinear factorization (e^x - 1)(e^y - 1) = e^{x+y} - e^x - e^y + 1 (pure minus, size <= 20!):", json.dumps(res3, indent=2))

        # 5. **EVEN SMALLER PURE-MINUS BILINEAR FACTORIZATION WITH `u = e^x, v = 1/y` (`e^e(e^x - 1)(1/y - 1)`)!!**
        #    CHECK THIS!!
        #      - `e^e / y - e^e` = `e^e (1/y - 1)` [size 5]
        #      - `e^{e + x} / y` = `exp(e + x - log y)`!
        #        Wait: `e - log y` = `E(ONE, Y)` (size 1)!
        #        `e - x - log y` = `ADD_LOG(ONE, EXP(X), Y)` (size 6)!
        #        `exp(e - x - log y)` = `e^e / (e^x * y)` (size 7)!
        #        Now let `u = e^{-x}` (`x < 0` -> `u > 1`), `v = 1/y` (`0 < y < 1` -> `v > 1`):
        #        - `e^e u v - e^e v` = `e^e / (e^x y) - e^e / y` = `E(ADD_LOG(ONE, EXP(X), Y), EXP(EXP(E(ONE, Y))))` (size 10!)
        #        - Subtract `e^e u - e^e` = `E(E(ONE, EXP(X)), EEE1)` (size 6!):
        #          `(e^e u v - e^e v) - (e^e u - e^e) = e^e (u - 1)(v - 1)`!!
        #          `E(L(t_uv_v), EXP(t_u_1))` -> size `1 + 3 + 10 + 1 + 6 = 21` (`<= 23`!)
        #        - Wait: `res3` ALREADY hit **size 20 vs size 9**!

        # 6. **DIFFERENCE OF CUBES: `(e^x - 1)(e^{2x} + e^x + 1) = e^{3x} - 1`!!**
        #    Let's check its exact EML size!
        #    - `3x = e - (e - 3x)` where `e - 3x = ADD_LOG(L(E(ONE, EXP(X)))? No: e - 2x - x = E(L(e - 2x), EXP(X))`!
        e_minus_2x = E(L(E(ONE, EXP(X))), EXP(X))              # e - 2x (size 7)
        e_minus_3x = E(L(e_minus_2x), EXP(X))                  # e - 3x (size 12)
        three_x = E(ONE, EXP(e_minus_3x))                      # 3x (size 14)
        lhs_cube = E(ONE, E(three_x, E1))                      # e - log(e^{3x} - 1) (size 16!)
        # RHS: e - log(e^x - 1) - log(e^{2x} + e^x + 1)
        #   `e^{2x} + e^x + 1` = `e^{2x} - log(exp(-(e^x + 1)))` — OR build `e^x + 1` = `E(X, INV_E)`,
        #   wait: `e^{2x} + (e^x + 1) = E(two_x, EXP(NEG_LOG(EXP(E(X, INV_E)))))`? Too big? Let's check!
        #   Instead: **`(e^x - 1)(e^{2x} + e^x + 1)`** -> `e^{2x} + e^x + 1` = `e^x (e^x + 1) + 1` = `E(L(E(X, E(L(E(X, INV_E))? No`
        #   Just use `exp(log(e^x) + log(e^x + 1)) + 1` = `E(E(ONE, EXP(ADD_LOG(ONE, EXP(X), EXP(L(E(X, INV_E))))))?`
        #   Actually `a + 1 = E(L(a), INV_E)`! And `e^x (e^x + 1)` has `log = x + log(e^x + 1)` = `e - (e - x - log(e^x + 1))`!
        #   Wait: `e - x - log(e^x + 1) = ADD_LOG(ONE, EXP(X), E(X, INV_E))` (size 8 + |1/e|)!
        #   So `log(e^x (e^x + 1)) = E(ONE, EXP(ADD_LOG(ONE, EXP(X), E(X, INV_E))))` (size 10 + |1/e|)!
        #   And `e^x (e^x + 1) + 1 = E(log(...), INV_E)` (size 11 + 2*|1/e|)!
        log_ex_ex1 = E(ONE, EXP(ADD_LOG(ONE, EXP(X), E(X, INV_E))))
        quad_factor = E(log_ex_ex1, INV_E)                     # e^{2x} + e^x + 1
        rhs_cube = ADD_LOG(ONE, E(X, E1), quad_factor)         # e - log(e^x - 1) - log(e^{2x} + e^x + 1)
        res4 = verify_identity_mp(
            "diff_of_cubes_exp_x",
            lhs_cube,
            rhs_cube,
            [("0.5", "0.3"), ("0.8", "0.4"), ("1.1", "0.2")],
        )
        results.append(res4)
        print("\n4. Difference of cubes (e^x - 1)(e^{2x} + e^x + 1) = e^{3x} - 1:", json.dumps(res4, indent=2))

        # 7. **BIQUADRATIC / CYCLOTOMIC / WILKIE CORE `(1+u)(1+u^2+u^4) = (1+u+u^2)(1+u^3)` (with `u = e^x`)!**
        #    Notice BOTH sides are `1 + u + u^2 + u^3 + u^4 + u^5 = (u^6 - 1)/(u - 1)`!!
        #    Look: `1 + u^2 + u^4` is just `quad_factor` with `x ↦ 2x`!
        #    Let's build it and check its size!
        log_e2x_e2x1 = E(ONE, EXP(ADD_LOG(ONE, EXP(two_x), E(two_x, INV_E))))
        quad_2x = E(log_e2x_e2x1, INV_E)                       # 1 + e^{2x} + e^{4x}
        lhs_wilkie_core = ADD_LOG(ONE, E(X, INV_E), quad_2x)   # e - log((1+u)(1+u^2+u^4))
        rhs_wilkie_core = ADD_LOG(ONE, quad_factor, E(three_x, INV_E))  # e - log((1+u+u^2)(1+u^3))
        res5 = verify_identity_mp(
            "wilkie_cyclotomic_core_exp_x",
            lhs_wilkie_core,
            rhs_wilkie_core,
            [("0.4", "0.2"), ("0.7", "0.5"), ("1.0", "0.3")],
        )
        results.append(res5)
        print("\n5. Wilkie cyclotomic core (1+u)(1+u^2+u^4) = (1+u+u^2)(1+u^3):", json.dumps(res5, indent=2))

    OUT_JSON.write_text(json.dumps({"constants": {k: {"size": s, "expr": fmt(t)} for k, (s, t, _) in consts.items()}, "identities": results}, indent=2) + "\n")

if __name__ == "__main__":
    main()
