"""Two-block product formulas with optional SDK integrations."""
from operator import index

from eml_integrators import get_scheme


def trotter_schedule(scheme, dt, reps=1):
    """Return application-ordered (block, time) pairs for total time dt."""
    reps = index(reps)
    if reps < 1:
        raise ValueError("reps must be positive")
    sc = get_scheme(scheme) if isinstance(scheme, str) else scheme
    stages = [(block, weight) for a, b in zip(sc.a, sc.b)
              for block, weight in (("A", a), ("B", b))]
    stages.append(("A", sc.a[-1]))
    merged = []
    for block, weight in stages * reps:
        if weight == 0:
            continue
        if merged and merged[-1][0] == block:
            weight += merged.pop()[1]
        if weight != 0:
            merged.append((block, weight))
    return [(block, (weight / reps) * dt) for block, weight in merged]


class QiskitEMLProductFormula:
    """Pass as PauliEvolutionGate's synthesis for two commuting Pauli blocks.

    Each block must consist of internally commuting Pauli terms. Pass the
    SparsePauliOp blocks as a list in A/B order.
    """

    def __init__(self, scheme="EML-5S", reps=1):
        self.scheme = scheme
        self.reps = reps

    @property
    def settings(self):
        return {"scheme": self.scheme, "reps": self.reps}

    def expand(self, evolution):
        blocks = evolution.operator
        if not isinstance(blocks, list) or len(blocks) != 2:
            raise ValueError("Pass two Pauli blocks as [A, B]")
        terms = {}
        for label, block in zip(("A", "B"), blocks):
            if len(block.group_commuting()) > 1:
                raise ValueError(f"Pauli terms within block {label} must commute")
            terms[label] = block.to_sparse_list()
        return [
            (pauli, qubits, 2 * float(coeff.real) * time)
            for label, time in trotter_schedule(self.scheme, evolution.time, self.reps)
            for pauli, qubits, coeff in terms[label]
        ]

    def synthesize(self, evolution):
        from qiskit.synthesis import ProductFormula

        adapter = self

        class Formula(ProductFormula):
            def expand(self, gate):
                return adapter.expand(gate)

        return Formula(get_scheme(self.scheme).order, reps=self.reps).synthesize(evolution)


class PennyLaneEMLTrotter:
    """Build PennyLane Exp stages from two Hermitian operator blocks."""

    def __init__(self, scheme="EML-5S", reps=1):
        self.scheme = scheme
        self.reps = reps

    def compute_decomposition(self, h_a, h_b, time):
        """Return stages for exp(+i*time*H), following TrotterProduct."""
        import pennylane as qml

        blocks = {"A": h_a, "B": h_b}
        with qml.QueuingManager.stop_recording():
            return [qml.exp(blocks[block], coeff=1j * stage_time)
                    for block, stage_time in trotter_schedule(self.scheme, time, self.reps)]

    def __call__(self, h_a, h_b, time):
        """Queue the product as one PennyLane operator."""
        import pennylane as qml

        stages = self.compute_decomposition(h_a, h_b, time)
        qml.QueuingManager.remove(h_a)
        qml.QueuingManager.remove(h_b)
        return qml.prod(*reversed(stages))
