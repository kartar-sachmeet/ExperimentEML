"""Propose mass-preserving height changes using EML log-sum-exp over near-maximal overlaps."""
import argparse
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

from eml.circuit import Circuit
from eml.constants import log_template
from eml.tree import EML, Leaf


D = 10**18
N = 9_633_792


class SmoothMaximum:
    def __init__(self):
        self.exp = Circuit()
        self.exp_root = self.exp.from_tree(EML(Leaf(1), Leaf(0)))
        self.log = Circuit()
        self.log_root = self.log.from_tree(log_template(Leaf(1)))

    @staticmethod
    def evaluate(circuit, root, x):
        values, cuts = circuit.evaluate_ball(128, env={1: float(x)})
        if cuts or not values[root].imag.is_zero():
            raise ArithmeticError("Expected a real exp/log value")
        return float(values[root].real.mid())

    def value_weights(self, scores, temperature):
        peak = np.max(scores)
        offsets = (scores-peak)/temperature
        # Omitted terms have relative weight below exp(-40). Used only for search.
        keep = offsets >= -40
        weights = np.array([self.evaluate(self.exp, self.exp_root, x) for x in offsets[keep]])
        total = weights.sum()
        value = peak + temperature*self.evaluate(self.log, self.log_root, total)
        return value, keep, weights/total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="raw little-endian uint64 heights")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    heights = np.memmap(args.baseline, '<i8', 'r', shape=(N,))
    with gzip.open(Path(__file__).with_name("baseline_peaks.json.gz"), "rt") as source:
        peaks = json.load(source)
    shifts = np.array([k for k, _ in peaks])
    unit = 10**7
    offsets = np.array([(score-peaks[0][1])/(D*unit) for _,score in peaks])
    rng = np.random.default_rng(3602)
    pairs = rng.choice(np.flatnonzero((heights>10**14)&(heights<D-10**14)),
                       size=(2,256), replace=False)

    def slopes(sites):
        left = sites-shifts[:,None]
        right = sites+shifts[:,None]
        return (np.where((0<=left)&(left<N),D-heights[np.clip(left,0,N-1)],0)
                - np.where((0<=right)&(right<N),heights[np.clip(right,0,N-1)],0))/D

    gradient = slopes(pairs[0])-slopes(pairs[1])
    smooth = SmoothMaximum()
    x = np.zeros(len(pairs[0]))
    best_gain = 0
    # Each pair moves equal mass in opposite directions. Scale variables so
    # the hottest shifts and their derivatives are of comparable magnitude.
    step = 0.08
    for temperature in (0.06,0.015,0.003,0.0007):
        def objective(variables):
            scores = offsets+gradient@(variables*step)
            value, keep, weights = smooth.value_weights(scores,temperature)
            return value, (weights@gradient[keep])*step

        result = minimize(objective,x,jac=True,method="L-BFGS-B",bounds=[(-1,1)]*len(x),
                          options={"maxiter":180,"ftol":1e-13,"gtol":1e-9})
        x = result.x
        delta = np.rint(x*step*unit).astype(np.int64)
        # Uniform bound for omitted shifts and the ignored quadratic term.
        variation = 2*sum(abs(int(d)) for d in delta)
        quadratic = variation*max(map(abs,delta))/(D*unit)
        gain = -max(max(offsets+gradient@(delta/unit)), offsets[-1]+2*variation/unit)-quadratic
        print(f"temperature={temperature} iterations={result.nit} estimated safe gain={gain*2*unit/(N*D):.6g}",flush=True)
        if gain > best_gain:
            best_gain = gain
            changes = sorted((int(i),int(v)) for i,v in zip(pairs.flat,np.r_[delta,-delta]) if v)
            args.output.write_text(json.dumps(changes))
    if best_gain <= 0:
        raise RuntimeError("No improvement inside the search budget")


if __name__ == "__main__":
    main()
