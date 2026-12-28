"""Offline arithmetic, traffic, capacity and report regression tests."""

import json
from dataclasses import replace

import numpy as np
import pytest

from hardware.r2_fabric import simulator as sim
from hardware.r2_fabric import verify_sharded as verify
from hardware.r2_fabric.report import OUTPUT, grid, sensitivity

DATA = json.loads(OUTPUT.read_text())
M = sim.MODELS["R1-1.5B"]
LOG = sim.FORMATS["center8"]
BF = sim.FORMATS["BF16"]


def test_product_table_and_extrema():
    x = np.arange(256, dtype=np.uint8)
    for a in range(256):
        s = ((a - 1) & 127) + ((x.astype(int) - 1) & 127)
        terms = (verify.COEFF[s % 8] >> (s // 8)) // 16
        np.testing.assert_array_equal(
            verify.PRODUCT[a], np.where((x ^ a) & 128, -terms, terms)
        )
    assert verify.PRODUCT[129, 1] == -1024
    assert verify.PRODUCT[128, 1] == 0
    # Truncating an accumulated sum would change this case.
    assert 2 * verify.PRODUCT[1, 4] != (2 * 12634) // 16
    with pytest.raises(OverflowError):
        verify.ring([np.array([2**23]), np.array([2**23])])
    assert verify.ring([np.array([-(2**23)])] * 2).min() == -(2**24)
    assert verify.ring([np.array([2**23])] * 2, bits=32).max() == 2**24


@pytest.mark.parametrize("p", [1, 2, 3, 4, 8])
def test_ring_every_rank_with_tail(p):
    parts = np.random.default_rng(1).integers(-1000, 1000, (p, 4, 17))
    for replica in verify.ring(parts):
        np.testing.assert_array_equal(replica, parts.sum(axis=0))


def test_tiled_projection_and_receipt():
    rng = np.random.default_rng(2)
    x = rng.standard_normal((4, 73), dtype=np.float32)
    x[0] = 0
    w = rng.standard_normal((128, 73), dtype=np.float32)
    w[3] = 0
    result = verify.verify(x, w)
    assert len(result["checks"]) == 3
    receipt = DATA["verification"]["projections"]
    assert len(receipt) == 3
    for row in receipt.values():
        assert row["checks"] == [
            {"tp": p, "outputs": 6144, "replicas": p, "differing_bits": 0}
            for p in (2, 4, 8)
        ]


def test_collective_units_and_mesh():
    link = sim.LINKS["NVLink4"]
    ring = sim.allreduce(4, 1024)
    assert ring == sim.Traffic(6, 6144, 24576)
    assert ring.ns(link) == pytest.approx(6 * 1500 + 6144 / 450)
    assert sim.allreduce(4, 1024, tree=True) == sim.Traffic(4, 16384, 24576)
    assert sim.allreduce(1, 123) == sim.Traffic()
    cfg = sim.Config(tiles=16)
    ns, pj = sim.mesh(cfg, 1024, 2)
    assert ns == 2 * 6 * 20 + 1024 / 16 * 10
    assert pj == pytest.approx(1024 * 15 * 8 * 0.06)
    assert sim.LINKS["NDR"].send_GBs == 50


def test_modes_and_scales():
    assert sim.kv_bytes(M, LOG) == 2 * 2 * 132
    assert sim.kv_bytes(M, sim.FORMATS["center8+k2"]) == 2 * 3 * 132
    assert sim.kv_bytes(M, BF) == 2 * 2 * 256
    assert sim.network(M, LOG, 4, 2048, 4, "PP", False).total_bytes == 3 * 4 * 1540
    assert sim.network(M, BF, 4, 2048, 4, "PP", False).total_bytes == 3 * 4 * 3072
    cp = sim.network(M, LOG, 4, 2048, 4, "CP", True)
    assert cp.total_bytes == 28 * 3 * 4 * 2048 * 528
    moe = sim.MODELS["V3-671B"]
    ep = sim.network(moe, LOG, 4, 2048, 4, "EP", False)
    assert ep.total_bytes == 58 * 2 * 4 * 8 * 7172 * 3 / 4
    assert ep.path_bytes == ep.total_bytes / 4
    assert sim.network(M, LOG, 4, 2048, 4, "TP", False).rounds == 28 * 2 * 2 * 6


@pytest.mark.parametrize("m", sim.MODELS.values())
def test_single_chip_matches_all_modes(m):
    modes = ["TP", "PP", "CP"] + (["EP"] if m.experts else [])
    assert len({sim.storage(m, LOG, 4, 2048, 1, mode) for mode in modes}) == 1
    for mode in modes:
        assert sim.network(m, LOG, 4, 2048, 1, mode, False) == sim.Traffic()


def test_hbm_boundary_and_feasibility():
    m = sim.MODELS["Llama3-70B"]
    size = sim.storage(m, BF, 1, 2048)
    cfg = sim.Config(hbm_bytes=size)
    assert sim.minimum(m, BF, 1, 2048, "TP", cfg) == 1
    assert sim.minimum(m, BF, 1, 2048, "TP", replace(cfg, hbm_bytes=size - 1)) == 2
    assert sim.simulate("Llama3-70B", "BF16", 1, 2048, 1) == {
        "fits": False,
        "rank_bytes": size,
    }
    with pytest.raises(ValueError):
        sim.simulate("R1-1.5B", "INT8", 4, 2048, 64, "PP")
    assert sim.minimum(sim.MODELS["V3-671B"], BF, 32, 32768, "TP", sim.Config()) == 128


def test_regenerate_all_scenarios():
    assert list(grid()) == DATA["grid"]
    assert list(sensitivity()) == DATA["sensitivity"]
    assert len(DATA["grid"]) == (3 * 3 + 4) * 5 * 4 * 2
    for r in DATA["grid"]:
        for p, x in r["by_chips"].items():
            if x.get("fits"):
                assert int(p) >= r["minimum_chips"]
                assert x["mJ_token"] == pytest.approx(sum(x["components"].values()))
                assert x["tokens_s"] > 0 and x["ttft_s"] > 0
                assert (x["components"]["fabric"] == 0) == (p == "1")
