import json
from pathlib import Path

import numpy as np
import pytest

from eml import math_ir as ir
from eml.compiler_pipeline import compile_and_mine_suite
from eml.ir_mitm_decoder import Layer2GpuMitmDecoder
from eml.mined_kernels import mine_for_search
from experiments.run_step3_math_and_physics_decoder import MATH, PHYSICS, SEED, probes


def catalog(include_root=False):
    x, z = ir.var("x"), ir.var("z")
    t = x * x * x
    programs = [("a", "left", t.eml(z)), ("b", "right", z.eml(t))]
    if include_root:
        programs.append(("c", "direct", t))
    return compile_and_mine_suite(programs)["commonalities"]


def test_ancestry_and_roots():
    report = catalog()

    def select(mapping):
        return mine_for_search(
            report, source_families=mapping, heldout_families={"evaluation"}
        )

    with pytest.raises(TypeError, match="collection"):
        mine_for_search(report, source_families={}, heldout_families="evaluation")
    with pytest.raises(ValueError, match="every source"):
        select({"a": "left"})
    with pytest.raises(ValueError, match="Held-out"):
        select({"a": "left", "b": "evaluation"})
    assert not select({"a": "same", "b": "same"})
    (kernel,) = select({"a": "left", "b": "right"})
    others = mine_for_search(
        catalog(True),
        source_families={"a": "left", "b": "right", "c": "direct"},
        heldout_families={"evaluation"},
    )
    assert all(k.tree_hex != kernel.tree_hex for k in others)


@pytest.mark.parametrize("backend", ["cpu_soa", "vulkan"])
def test_discovery_and_verification(backend):
    rng = np.random.default_rng(SEED)
    train, held = probes(rng, 5), probes(rng, 7)
    kernels = mine_for_search(
        catalog(),
        source_families={"a": "left", "b": "right"},
        heldout_families={"math"},
    )
    a, b = [
        Layer2GpuMitmDecoder(*train, bank_max_cost=0, backend=backend, kernels=bank)
        for bank in ((), kernels * 2)
    ]
    fn = MATH["cubic_minus_x"]
    assert not a.decode(fn(*train), fn(*held), *held).solved
    r = b.decode(fn(*train), fn(*held), *held)
    assert r.solved and r.kernel == kernels[0] and r.max_rel_err <= 1e-9
    assert a.bank_size == b.bank_size and len(b.exprs) == len(a.exprs) + 1
    assert not b.decode(fn(*train), fn(*held) + 0.01, *held).solved
    assert b.decode(train[0] ** 3, held[0] ** 3, *held).kernel is None


def test_saved_search():
    data = json.loads(
        (
            Path(__file__).resolve().parents[1] / "docs/research/mining_feedback.json"
        ).read_text()
    )
    for run in data["runs"]:
        rows = run["targets"]
        assert rows.keys() == (MATH | PHYSICS).keys()
        assert sum(r["solved"] for r in rows.values()) == run["solved"]
        for row in rows.values():
            if row["solved"]:
                assert row["blind_error"] <= 1e-9
            if row["kernel"] is not None:
                kernel = data["manifest"][run["source"]]["kernels"][row["kernel"]]
                assert len(kernel["families"]) >= 2
