"""Independent numerical interpreter. Reads tree IDs, never symbolic values."""
import gzip
import json
from pathlib import Path

from flint import acb, arb, ctx

HERE = Path(__file__).parent


def direct(dag, logs, principal):
    def value(i):
        t = dag[i]
        if isinstance(t, int):
            return logs[t].exp()
        l, r = t
        if principal:
            w = value(r).log()
        elif isinstance(dag[r], int):
            w = logs[dag[r]]
        else:
            # The only constructed lifts consumed by these candidates
            # belong to E(u,1). Do not silently fall back to principal.
            u, one = dag[r]
            if dag[one] != 0:
                raise ValueError("no induced lift")
            w = value(u)
        return value(l).exp() - w
    return value


def inputs(n):
    t = arb(n)
    yield "decay", [acb(0), acb(-t.sqrt()), acb(-1/t), acb(-t.log())]
    yield "winding", [acb(0), acb(-1/t, t*t), acb(-t.log(), -t),
                      acb(-t.sqrt(), t.sqrt())]
    yield "mixed", [acb(0), acb(1, t.sin()), acb(-t, t.cos()), acb(1/t, -t*t)]


def checks(data):
    out = []
    dag = data["trees"]
    with ctx.workprec(256):
        for n in (2, 5, 11):
            for family, logs in inputs(n):
                for mode in ("lifted", "principal"):
                    value = direct(dag, logs, mode == "principal")
                    errors = []
                    for ids in data["shared"][mode]:
                        ref = value(ids[0])
                        for i in ids[1:]:
                            diff = value(i) - ref
                            if not diff.contains(0) or not abs(diff) < arb(2)**-150:
                                raise ArithmeticError((mode, n, family, i, diff))
                            errors.append(abs(diff).upper())
                    out.append(dict(mode=mode, family=family, t=n,
                                    comparisons=len(errors), max_upper=str(max(errors).upper())))
        # At exp(a) = 4i the principal recovery of log(1) fails.
        a = acb(0, 4).log()
        p = a.exp() - a.exp().exp().log()
        if not (p.imag > 6 and p.imag < 7 and p.real.contains(0)):
            raise ArithmeticError(p)
        probes = []
        for n in (2, 8, 32):
            d = (-arb(n)).exp()
            r = d*d
            gap = acb(0, r).log() - acb(-d, r).log()
            if not gap.real < -1:
                raise ArithmeticError(gap)
            probes.append([n, str(gap)])
        return dict(precision=256, comparisons=out, wrap=str(p), probe=probes)


if __name__ == "__main__":
    data = json.loads(gzip.decompress((HERE / "eml_search.json.gz").read_bytes()))
    result = checks(data)
    (HERE / "eml_balls.json").write_text(json.dumps(result, indent=2) + "\n")
    print(sum(r["comparisons"] for r in result["comparisons"]), "ball comparisons")
