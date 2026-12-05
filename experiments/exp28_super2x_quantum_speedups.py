"""Exhaustive Arb checks and a bounded search for exact query separations."""

import json
import math
import sys
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import torch
from flint import arb, arb_mat, ctx

from eml.unnamed_quantum_discovery import _apply_givens_batch, exact_classical_D
from eml.willow_105 import compile_gates_to_willow_105


LIMIT = "1e-60"
SOURCE = "https://arxiv.org/abs/1211.0721"
EXACT_SOURCE = "https://arxiv.org/abs/1302.1235"
OUTPUT = Path(__file__).with_name("exp28_super2x_quantum_speedups_summary.json")


def identity(dim):
    return arb_mat([[int(i == j) for j in range(dim)] for i in range(dim)])


def column(values):
    return arb_mat([[value] for value in values])


def diagonal(values):
    return arb_mat([[value if i == j else 0 for j in range(len(values))]
                    for i, value in enumerate(values)])


def reflection(state):
    return identity(state.nrows()) - 2 * state * state.transpose()


def as_float(matrix):
    return np.array([[float(matrix[i, j].mid()) for j in range(matrix.ncols())]
                     for i in range(matrix.nrows())])


class ArbCheckFailed(ValueError):
    """An enclosure failed to certify the proposed exact value."""


def check_ball(ball, expected=0):
    error = abs(ball - expected).upper()
    if not ball.contains(expected) or not error < arb(LIMIT):
        raise ArbCheckFailed(f"{ball} fails to enclose {expected} within {LIMIT}")
    return math.nextafter(float(error), math.inf) if error else 0.0


def table(n, rule):
    return tuple(int(rule(x)) for x in range(1 << n))


def degree(tt, n):
    coefficients = list(tt)
    for bit in (1 << i for i in range(n)):
        for x in range(1 << n):
            if x & bit:
                coefficients[x] -= coefficients[x ^ bit]
    return max((x.bit_count() for x, c in enumerate(coefficients) if c), default=0)


def properties(tt, n):
    return {
        "n_bits": n,
        "truth_table": "".join(map(str, tt)),
        "classical_det_D": exact_classical_D(tt, n),
        "polynomial_degree": degree(tt, n),
        "max_sensitivity": max(sum(tt[x] != tt[x ^ (1 << i)] for i in range(n))
                               for x in range(1 << n)),
    }


def gate(name, *qubits, angle=0.0):
    return name, qubits, angle


def two_level_ry(i, j, theta, qubits):
    """Rotate two basis states via an affine map and a Walsh expansion."""
    diff = i ^ j
    pivot = (diff & -diff).bit_length() - 1
    if i & (1 << pivot):
        i, theta = j, -theta
    controls = [q for q in range(qubits) if q != pivot]
    change = [gate("X", q) for q in controls if i & (1 << q)]
    change += [gate("CNOT", pivot, q) for q in controls if diff & (1 << q)]
    rotation = []
    previous = 0
    for step in range(1 << len(controls)):
        mask = step ^ (step >> 1)
        toggled = previous ^ mask
        if toggled:
            rotation.append(gate("CNOT", controls[toggled.bit_length() - 1], pivot))
        rotation.append(gate("Ry", pivot, angle=theta / (1 << len(controls))))
        previous = mask
    if previous:
        rotation.append(gate("CNOT", controls[previous.bit_length() - 1], pivot))
    return change + rotation + change[::-1]


def signed_diagonal(signs, qubits):
    """Synthesize each nonconstant Walsh term using parity and Rz."""
    dim = len(signs)
    angles = [math.pi if sign < 0 else 0.0 for sign in signs]
    gates = []
    for mask in range(1, dim):
        coefficient = sum(a * (-1) ** ((mask & i).bit_count() % 2)
                          for i, a in enumerate(angles)) / dim
        if abs(coefficient) < 1e-12:
            continue
        bits = [q for q in range(qubits) if mask & (1 << q)]
        chain = [gate("CNOT", q, bits[-1]) for q in bits[:-1]]
        gates += chain + [gate("Rz", bits[-1], angle=-2 * coefficient)] + chain[::-1]
    return gates


def simulate_gates(gates, qubits):
    """Simulate all basis columns of the emitted logical gate list."""
    dim = 1 << qubits
    indices = np.arange(dim)
    matrix = np.eye(dim, dtype=complex)
    for name, qs, angle in gates:
        bit = 1 << qs[0]
        if name == "X":
            matrix = matrix[indices ^ bit]
        elif name == "CNOT":
            matrix = matrix[indices ^ np.where(indices & bit, 1 << qs[1], 0)]
        elif name == "Rz":
            matrix *= np.exp(np.where(indices & bit, 0.5j, -0.5j) * angle)[:, None]
        else:
            low = indices[(indices & bit) == 0]
            high = low | bit
            c, s = ((math.cos(angle / 2), math.sin(angle / 2)) if name == "Ry"
                    else (math.sqrt(0.5), math.sqrt(0.5)))
            top, bottom = matrix[low], matrix[high]
            matrix[low] = c * top - s * bottom if name == "Ry" else c * top + s * bottom
            matrix[high] = s * top + c * bottom if name == "Ry" else s * top - c * bottom
    return matrix


def compile_matrix(matrix):
    """Givens QR on the logical unitary, checked against gate simulation."""
    dim = matrix.shape[0]
    qubits = (dim - 1).bit_length()
    work = np.eye(1 << qubits)
    work[:dim, :dim] = matrix
    target = work.copy()
    rotations = []
    for i in range(dim):
        for j in range(dim - 1, i, -1):
            if abs(work[j, i]) < 1e-13:
                continue
            theta = math.atan2(work[j, i], work[i, i])
            c, s = math.cos(theta), math.sin(theta)
            a, b = work[[i, j]]
            work[i], work[j] = c * a + s * b, -s * a + c * b
            rotations.append(two_level_ry(i, j, 2 * theta, qubits))
    gates = signed_diagonal(np.diag(work), qubits)
    for rotation in reversed(rotations):
        gates.extend(rotation)
    actual = simulate_gates(gates, qubits)
    phase = np.vdot(target, actual) / len(target)
    assert np.max(np.abs(actual - phase * target)) < 1e-10
    assert abs(abs(phase) - 1) < 1e-10
    return gates


def willow(gates, qubits):
    compiled = compile_gates_to_willow_105(gates, qubits)
    qasm = compiled["openqasm3"].splitlines()
    assert sum(line.startswith("cz ") for line in qasm) == compiled["native_cz_count"]
    return {key: compiled[key] for key in
            ("n_logical_qubits", "native_cz_count", "native_phased_xz_count", "swaps_routed")}


def result(name, tt, n, queries, err, counts):
    stats = properties(tt, n)
    depth = stats["classical_det_D"]
    lower = (stats["polynomial_degree"] + 1) // 2
    assert lower <= queries
    return {
        "name": name, "grade": "CERTIFIED_ARB_256B", **stats,
        "quantum_queries": queries, "quantum_query_lower_bound_degree": lower,
        "Q_E_proved": queries == lower,
        "inputs_checked": 1 << n, "arb_max_err": err,
        "speedup_lower_bound": str(Fraction(depth, queries)),
        "strict_super2x": depth > 2 * queries, "willow": counts,
    }


def parity(x, a, b):
    return ((x >> a) ^ (x >> b)) & 1


def parity_query_gates(a, b, offset):
    """Prepare a Deutsch pair and decode its parity on the pivot bit."""
    diff = a ^ b
    pivot = (diff & -diff).bit_length() - 1
    start = b if a & (1 << pivot) else a
    prep = [gate("X", q) for q in range(3) if start & (1 << q)] + [gate("H", pivot)]
    prep += [gate("CNOT", pivot, q) for q in range(3)
             if q != pivot and diff & (1 << q)]
    actual = simulate_gates(prep, 3)
    target = np.zeros((8, 2))
    target[[start, start ^ diff], :] = [[1, 1], [1, -1]]
    assert np.max(np.abs(actual[:, [0, 1 << pivot]] - target * math.sqrt(0.5))) < 1e-12
    return [(op, tuple(offset + q for q in qs), angle)
            for op, qs, angle in prep + prep[::-1]]


def parity_tree_depth_at_most(tt, n, budget):
    """Test every adaptive tree of single-bit and two-bit parity queries."""
    accepted = sum(value << x for x, value in enumerate(tt))
    masks = [sum(((x & query).bit_count() % 2) << x for x in range(1 << n))
             for query in range(1, 1 << n) if query.bit_count() <= 2]

    @lru_cache(maxsize=None)
    def feasible(cell, remaining):
        yes = cell & accepted
        if yes == 0 or yes == cell:
            return True
        if not remaining:
            return False
        for query in masks:
            one = cell & query
            if one and one != cell and feasible(one, remaining - 1) and feasible(cell ^ one, remaining - 1):
                return True
        return False

    return feasible((1 << len(tt)) - 1, budget)


def orthogonal_completion(columns):
    """Complete algebraic isometry columns via Householder reflections."""
    dim = columns.nrows()
    work = columns
    transform = identity(dim)
    signs = [1] * dim
    for i in range(columns.ncols()):
        signs[i] = -1 if work[i, i] > 0 else 1
        axis = column([0 if j < i else work[j, i] - (signs[i] if j == i else 0)
                       for j in range(dim)])
        householder = reflection(axis * (axis.transpose() * axis)[0, 0].rsqrt())
        work = householder * work
        transform = householder * transform
    return transform.transpose() * diagonal(signs)


def six_bit_calibration():
    """Compose the EXACT(4,2) step of Ambainis et al. with a Deutsch query."""
    n = 6
    tt = table(n, lambda x: (x & 15).bit_count() == 2 and parity(x, 4, 5))
    assert not parity_tree_depth_at_most(tt, n, 3)
    assert parity_tree_depth_at_most(tt, n, 4)
    assert tt[3 | 16] != tt[7]  # Two weight-three inputs.
    pairs = list(combinations(range(4), 2))
    half = arb(1) / 2
    isometry = arb_mat([[half] * 4] + [
        [half if k == a else -half if k == b else 0 for k in range(4)]
        for a, b in pairs
    ] + [[0] * 4])
    mixer = orthogonal_completion(isometry)
    err = 0.0
    unitary_error = mixer.transpose() * mixer - identity(8)
    for i in range(8):
        for j in range(8):
            err = max(err, check_ball(unitary_error[i, j]))
        for j in range(4):
            err = max(err, check_ball(mixer[i, j] - isometry[i, j]))

    def deutsch_one(x, a, b):
        amplitude = half * ((-1) ** (x >> a & 1) - (-1) ** (x >> b & 1))
        return amplitude * amplitude

    head = [gate("H", 0), gate("H", 1)] + compile_matrix(as_float(mixer))
    branches = {"all_equal": willow(head, 9)}
    complement = [tuple(k for k in range(4) if k not in pair) for pair in pairs]
    for index, remaining in enumerate(complement, start=1):
        gates = head + parity_query_gates(*remaining, 3) + parity_query_gates(4, 5, 6)
        branches[str(index)] = willow(gates, 9)

    for x, wanted in enumerate(tt):
        after_first_query = column([half * (-1) ** (x >> i & 1) for i in range(4)] + [0] * 4)
        observed = mixer * after_first_query
        probabilities = [observed[i, 0] * observed[i, 0] for i in range(8)]
        exact_two = sum(probabilities[i] * deutsch_one(x, *remaining)
                        for i, remaining in enumerate(complement, start=1))
        norm = sum(probabilities)
        accept = exact_two * deutsch_one(x, 4, 5)
        err = max(err, check_ball(norm, 1), check_ball(accept, wanted),
                  check_ball(norm - accept, 1 - wanted))

    counts = max(branches.values(), key=lambda count: count["native_cz_count"]).copy()
    counts["adaptive_branches"] = branches
    record = result("EXACT(4,2) AND parity", tt, n, 3, err, counts)
    record["single_or_pair_parity_tree_depth"] = 4
    record["source_for_exact_subroutine"] = EXACT_SOURCE
    return record


def nae(*bits):
    return len(set(bits)) > 1


def nested_nae(x, labels):
    values = [0 if bit is None else (x >> bit) & 1 for bit in labels]
    return nae(*(nae(*values[i:i + 3]) for i in (0, 3, 6)))


def certify_circuit(name, tt, n, query_labels, prep, interleavings, readout, outputs):
    dim = len(query_labels)
    expected = identity(dim)
    err = 0.0
    for unitary in (prep, *interleavings, readout):
        delta = unitary.transpose() * unitary - expected
        err = max(err, *(check_ball(delta[i, j]) for i in range(dim) for j in range(dim)))
    start = prep * column([1] + [0] * (dim - 1))
    for x, wanted in enumerate(tt):
        query = diagonal([1 if bit is None else (-1) ** ((x >> bit) & 1)
                          for bit in query_labels])
        state = query * start
        for unitary in interleavings:
            state = query * unitary * state
        state = readout * state
        probabilities = [state[i, 0] * state[i, 0] for i in range(dim)]
        prob = sum(probabilities[i] for i in outputs)
        norm = sum(probabilities)
        err = max(err, check_ball(prob, wanted), check_ball(norm, 1),
                  check_ball(norm - prob, 1 - wanted))
    gates = []
    for unitary in (prep, *interleavings, readout):
        gates.extend(compile_matrix(as_float(unitary)))
    counts = willow(gates, (dim - 1).bit_length())
    return result(name, tt, n, len(interleavings) + 1, err, counts)


def certify_nested_nae(n):
    """Ambainis Construction 1, with the last 9-n inputs fixed to zero."""
    dim = 10
    labels = list(range(n)) + [None] * (dim - n)
    inner = identity(dim)
    for first in (0, 3, 6):
        uniform_block = column([(arb(1) / 3).sqrt() if first <= i < first + 3 else 0
                                for i in range(dim)])
        inner = inner * reflection(uniform_block)
    uniform = column([arb(1) / 3] * 9 + [0])
    middle = inner * reflection(uniform)
    # Two recursive reflection steps give overlap -295/729 on yes inputs.
    # Mix with the query-free basis state to make that overlap exactly zero.
    start = [(arb(729) / 1024).sqrt() / 3] * 9 + [(arb(295) / 1024).sqrt()]
    start[0] -= 1
    axis = column(start)
    prep = reflection(axis * (axis.transpose() * axis)[0, 0].rsqrt())
    tt = table(n, lambda x: nested_nae(x, labels[:9]))
    name = "Ambainis NE^2" if n == 9 else f"Ambainis NE^2 with {9 - n} inputs fixed"
    return certify_circuit(name, tt, n, labels, prep, [inner, middle, inner], prep,
                           range(1, dim))


def composition_budget():
    """A black-box screen using the existing certified NAE/AND/XOR-pair costs."""
    routines = {
        3: (2, lambda x: nae(*(x >> i & 1 for i in range(3)))),
        4: (2, lambda x: parity(x, 0, 1) & parity(x, 2, 3)),
        6: (3, lambda x: (parity(x, 0, 1) & parity(x, 2, 3)) | parity(x, 4, 5)),
    }
    rows = []
    for a, b in ((3, 3), (3, 4), (4, 4), (3, 6)):
        qa, left = routines[a]
        qb, right = routines[b]
        for name, combine in (("AND", int.__and__), ("OR", int.__or__), ("XOR", int.__xor__)):
            tt = table(a + b, lambda x: combine(int(left(x & ((1 << a) - 1))),
                                                int(right(x >> a))))
            rows.append({"block_sizes": [a, b], "operation": name,
                         "classical_det_D": exact_classical_D(tt, a + b),
                         "sequential_query_budget": qa + qb})
    return rows


def search_targets(n):
    labels = list(range(n)) + [None] * (9 - n)
    yield "restricted NE^2", table(n, lambda x: nested_nae(x, labels))
    yield "NAE of NAE and parity blocks", table(
        n, lambda x: nae(nae(*(x >> i & 1 for i in range(3))),
                         parity(x, 3, 4) if n == 7 else nae(*(x >> i & 1 for i in range(3, 6))),
                         parity(x, n - 2, n - 1)))
    yield "NAE gated by AND/OR of parities", table(
        n, lambda x: nae(*(x >> i & 1 for i in range(3)))
        and (parity(x, 3, 4) or (parity(x, 5, 6) if n == 7
                               else nae(*(x >> i & 1 for i in range(5, 8))))))


def snapped_unitary(dim, pairs, angles):
    """Map Givens coordinates to exact eighth-turns or rational radical pairs."""
    options = [(k * math.pi / 4, "turn", k) for k in range(-4, 5)]
    for cos_sq in (Fraction(1, 3), Fraction(2, 3), Fraction(1, 4), Fraction(3, 4),
                   Fraction(1, 9), Fraction(4, 9), Fraction(8, 9)):
        radians = math.acos(math.sqrt(cos_sq))
        for i in (1, -1):
            for j in (1, -1):
                options.append((math.atan2(j * math.sin(radians), i * math.cos(radians)),
                                "radical", (cos_sq, i, j)))
    unitary = identity(dim)
    labels = []
    for value, (i, j) in zip(angles, pairs):
        wrapped = math.remainder(value, 2 * math.pi)
        _, form, parameter = min(options, key=lambda option: abs(option[0] - wrapped))
        if form == "turn":
            half = (arb(1) / 2).sqrt()
            values = (arb(1), half, arb(0), -half, arb(-1), -half, arb(0), half)
            k = parameter % 8
            c, s = values[k], values[(2 - k) % 8]
            labels.append(f"{parameter}*pi/4")
        else:
            fraction, sign_c, sign_s = parameter
            ratio = arb(fraction.numerator) / fraction.denominator
            c, s = sign_c * ratio.sqrt(), sign_s * (1 - ratio).sqrt()
            labels.append(f"({sign_c}sqrt({fraction}), {sign_s}sqrt(1-{fraction}))")
        rotation = identity(dim)
        rotation[i, i] = rotation[j, j] = c
        rotation[i, j], rotation[j, i] = -s, s
        unitary = rotation * unitary
    return unitary, labels


def optimize(name, tt, n, seed):
    """Optimize maximum-error candidates with an explicit computational readout."""
    dim = n + 1
    starts, adam_steps, lbfgs_steps = 4, 130, 85
    torch.manual_seed(seed)
    pairs = list(combinations(range(dim), 2))
    first = [(0, i) for i in range(1, dim)]
    stages = [first, pairs, pairs, pairs]
    offsets = [0]
    for stage in stages:
        offsets.append(offsets[-1] + len(stage))
    oracle = torch.tensor([[(-1) ** ((x >> i) & 1) for i in range(n)] + [1]
                           for x in range(1 << n)], dtype=torch.float64)
    target = torch.tensor(tt, dtype=torch.bool)
    rank = dim // 2

    def errors(params):
        state = torch.zeros((len(params), 1, dim), dtype=torch.float64)
        state[:, 0, 0] = 1
        for k, stage in enumerate(stages):
            state = _apply_givens_batch(state, params[:, None, offsets[k]:offsets[k + 1]], stage)
            if k < 3:
                state = state * oracle
        # Directly sum the wrong space for both classes to avoid cancellation near zero.
        return torch.where(target, state[:, :, :rank].square().sum(dim=-1),
                           state[:, :, rank:].square().sum(dim=-1))

    def objective(params):
        residuals = errors(params)
        return (residuals.square().mean(dim=1)).sum()

    params = (torch.randn(starts, offsets[-1], dtype=torch.float64) * 0.65).requires_grad_()
    adam = torch.optim.Adam([params], lr=0.07)
    for _ in range(adam_steps):
        adam.zero_grad()
        objective(params).backward()
        adam.step()
    with torch.no_grad():
        order = errors(params).amax(dim=1).argsort()[:2].tolist()
    worst = math.inf
    best = None
    for i in order:
        trial = params[i:i + 1].detach().clone().requires_grad_()
        lbfgs = torch.optim.LBFGS([trial], max_iter=lbfgs_steps, lr=1, line_search_fn="strong_wolfe",
                                  tolerance_grad=1e-13, tolerance_change=1e-15)

        def closure():
            lbfgs.zero_grad()
            loss = objective(trial)
            loss.backward()
            return loss

        lbfgs.step(closure)
        residual = float(errors(trial).detach().max())
        if residual < worst:
            worst, best = residual, trial.detach().flatten().tolist()
    row = {"name": name, **properties(tt, n), "queries_attempted": 3, "seed": seed,
           "hilbert_dim": dim, "rejecting_rank": rank, "adam_restarts": starts,
           "adam_steps": adam_steps, "lbfgs_restarts": len(order),
           "lbfgs_max_iterations_per_restart": lbfgs_steps, "max_float_probability_error": worst}
    if worst >= 1e-6:
        row["status"] = "threshold_not_reached"
        return row, None

    row["grade"] = "OPTIMIZED_EMPIRICAL_FLOAT"
    row["optimized_givens_angles"] = best
    matrices = []
    labels = []
    for k, stage in enumerate(stages):
        matrix, stage_labels = snapped_unitary(dim, stage, best[offsets[k]:offsets[k + 1]])
        matrices.append(matrix)
        labels.append(stage_labels)
    row["snapped_givens_angles"] = labels
    # Screen the discrete proposal before entering the full Arb and compilation checks.
    prep, first_unitary, second_unitary, readout = map(as_float, matrices)
    oracle_np = oracle.numpy()
    states = ((oracle_np * prep[:, 0]) @ first_unitary.T * oracle_np
              ) @ second_unitary.T * oracle_np
    states = states @ readout.T
    if np.max(np.abs(np.square(states[:, rank:]).sum(axis=1) - tt)) > 1e-12:
        row["snap_status"] = "nearest_algebraic_angles_failed_float_screen"
        return row, None
    try:
        record = certify_circuit(name, tt, n, list(range(n)) + [None], matrices[0],
                                 matrices[1:3], matrices[3], range(rank, dim))
    except ArbCheckFailed as failure:
        row["snap_status"] = "failed_arb_check"
        row["snap_failure"] = str(failure)
        return row, None
    row["snap_status"] = "certified"
    return row, record


def main():
    ctx.prec = 256
    torch.set_num_threads(1)
    certified = [six_bit_calibration(), *(certify_nested_nae(n) for n in (6, 7, 8, 9))]
    float_search = []
    for n in (7, 8):
        for index, (name, tt) in enumerate(search_targets(n)):
            stats = properties(tt, n)
            assert stats["classical_det_D"] == n and stats["polynomial_degree"] <= 6, stats
            row, record = optimize(name, tt, n, seed=100 * n + index)
            float_search.append(row)
            if record is not None:
                certified.append(record)
            print(f"n={n} {name}: max probability error {row['max_float_probability_error']:.9g}",
                  flush=True)
    summary = {
        "arb_precision_bits": ctx.prec,
        "arb_error_limit": LIMIT,
        "literature": {
            "source": SOURCE,
            "construction": "Section 3.4, Construction 1, steps 1–4",
            "calibration_note": "The source gives a nine-bit construction. The six-bit "
                                "calibration composes the published EXACT(4,2) step "
                                "with a separate parity query.",
        },
        "willow_scope": "Native counts include state preparation, inter-query unitaries, "
                        "readout rotations and routing. Black-box oracle calls, measurement "
                        "and classical logic are excluded. Adaptive counts are worst-path CZ "
                        "counts. Arb checks concern the exact logical circuit; gate synthesis "
                        "is checked numerically before routing.",
        "certified": certified,
        "structured_sequential_composition_screen": composition_budget(),
        "float_search": float_search,
        "empirical_witnesses": sum(row.get("grade") == "OPTIMIZED_EMPIRICAL_FLOAT"
                                   for row in float_search),
        "strict_super2x_counts_by_arity": {str(n): sum(row["strict_super2x"] and row["n_bits"] == n
                                                      for row in certified)
                                           for n in (6, 7, 8, 9)},
    }
    assert all(row["arb_max_err"] < float(LIMIT) for row in certified)
    OUTPUT.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    for row in certified:
        print(f"{row['name']}: D={row['classical_det_D']}, queries={row['quantum_queries']}, "
              f"Arb error <= {row['arb_max_err']:.17g}, Willow CZ={row['willow']['native_cz_count']}")
    print(OUTPUT.name)


if __name__ == "__main__":
    main()
