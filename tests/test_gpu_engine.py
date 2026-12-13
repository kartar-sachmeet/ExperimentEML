"""Hardware integration tests for the GPU engine. Run after cargo build --release."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eml-core-rs"))
import eml_core_rs as rs
from eml import compact
from eml.canonical import serialize
from eml.commonalities import default_catalog
from eml.keys import value_keys


def test_live_radeon():
    info = rs.gpu_info()
    assert info["vulkan_available"], info["vulkan_error"]
    assert info["fp64"] and info["int64"]
    if not info["cuda_available"]:
        assert info["active_backend"] == "vulkan"
        assert "AMD Radeon" in info["device_name"] and "NAVI14" in info["device_name"]


@pytest.mark.parametrize("bits", [0, 12, 36, 40, 52])
def test_keys_on_live_gpu(bits):
    rng = np.random.default_rng(407)
    magnitudes = np.exp2(rng.uniform(-45, 45, (4097, 7)))
    probes = magnitudes * (rng.normal(size=magnitudes.shape) + 1j*rng.normal(size=magnitudes.shape))
    probes[0] = [-1, 1, 0, 0.5j, -1j, 2, 0.25]
    probes[1] = np.nextafter(np.exp2(np.arange(-3., 4.)), 0)
    probes[2] = 1 + np.arange(7)*2**(-bits-1)
    expected = value_keys(probes, bits=bits)
    for backend in ("cpu_soa", "vulkan", "auto"):
        np.testing.assert_array_equal(rs.gpu_value_keys(probes, bits, backend=backend), expected)


def test_subnormal_and_power_boundaries():
    powers = np.ldexp(np.ones(2098), np.arange(-1074, 1024))
    values = np.column_stack([powers, -powers, np.nextafter(powers, 0)])
    tiny = np.nextafter(0., 1.)
    cpu = rs.gpu_value_keys(values, tiny=tiny, backend="cpu_soa")
    np.testing.assert_array_equal(rs.gpu_value_keys(values, tiny=tiny, backend="vulkan"), cpu)


def test_wavefront_physics_and_phase():
    trees = [b'\x08', serialize(compact.i_compact_tree()), serialize(compact.pi_compact_tree()),
             serialize(compact.neg_pi_i_tree())]
    trees += [serialize(t) for model in default_catalog() for t in model.trees]
    x = np.linspace(.2, .4, 259)
    y, z = x+.35, x+.94
    result = rs.gpu_eval_dag_batch(trees, x, y, z, "vulkan")
    cpu = rs.gpu_eval_dag_batch(trees, x, y, z, "cpu_soa")
    vals, k, flags, stats = result
    np.testing.assert_allclose(vals, cpu[0], atol=1e-12, rtol=0)
    np.testing.assert_array_equal(k, cpu[1])
    np.testing.assert_array_equal(flags, cpu[2])
    np.testing.assert_array_equal(vals[0], vals[1])
    np.testing.assert_allclose(vals[0], 1j, atol=1e-13)
    np.testing.assert_allclose(vals[2], np.pi, atol=1e-13)
    np.testing.assert_array_equal(k[3], -1)
    np.testing.assert_array_equal(vals[3].imag, -np.pi)
    assert stats["backend_used"] == 2 and cpu[3]["backend_used"] == 3
    total = rs.analyze_commonalities_bytes([trees], top_k=0)["joint_dag_size"]
    assert total == stats["dag_gates"] and stats["max_level_width"] > 1
    assert rs.wavefront_stats([b'\xff\x01\x00', b'\xff\x02\x00', b'\xff\xff\x01\x00\xff\x02\x00']) == (3, 2, 2, 1.5)


def test_full_range_trig_and_branch_cuts():
    x = np.array([complex(.35, v) for v in [-1e300, 1e120, 1e20, -1e9, 1e6, .31]])
    for backend in ("cpu_soa", "vulkan"):
        vals = rs.gpu_eval_dag_batch(b'\xff\x01\x00', x, backend=backend)[0]
        np.testing.assert_allclose(vals[0], np.exp(x), rtol=0, atol=1e-14)
    b = np.array([-2, -2+1e-14j, 0, 1j, -2j, 1-1j])
    tree = b'\xff\x01\x02'
    gpu = rs.gpu_eval_dag_batch(tree, np.ones(6), b, backend="vulkan")
    cpu = rs.gpu_eval_dag_batch(tree, np.ones(6), b, backend="cpu_soa")
    np.testing.assert_allclose(gpu[0], cpu[0], atol=1e-14)
    np.testing.assert_array_equal(gpu[1], cpu[1])
    np.testing.assert_array_equal(gpu[2], cpu[2])
    assert gpu[1][0, 0] == -1 and gpu[2][0, 1] & 2 and gpu[2][0, 2] & 1


def test_cartesian_join_and_fused_hash():
    rng = np.random.default_rng(9)
    left = rng.uniform(-1, 1, (67, 7)) + 1j*rng.uniform(-3, 3, (67, 7))
    right = rng.uniform(.5, 2, (31, 7)) + 1j*rng.uniform(-1, 1, (31, 7))
    right[0] = -2
    v, keys, valid = rs.gpu_join_frontier(left, right, bits=24, backend="vulkan")
    cpu, cpu_keys, cpu_valid = rs.gpu_join_frontier(left, right, bits=24, backend="cpu_soa")
    assert v.shape == (67, 31, 7)
    np.testing.assert_allclose(v, cpu, rtol=0, atol=1e-12)
    np.testing.assert_array_equal(valid, cpu_valid)
    np.testing.assert_array_equal(keys, cpu_keys)
    np.testing.assert_array_equal(keys.ravel(), value_keys(v.reshape(-1, 7), bits=24))
    assert valid.all()


def test_shared_context_concurrent_submission():
    def submit(i):
        v = np.arange(1000+i, dtype=float) * (1.2-1j)
        return np.array_equal(rs.gpu_value_keys(v, backend="vulkan"), value_keys(v))
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert all(pool.map(submit, range(12)))


def test_validation_and_cuda_contract():
    src = rs.cuda_kernel_source()
    for name in ("eml_cuda_value_keys_f64", "eml_cuda_join_frontier_f64", "eml_cuda_wavefront_step_f64"):
        assert f'extern "C" __global__ void {name}(' in src
    assert "llrint" in src and "0xBF58476D1CE4E5B9ULL" in src
    if rs.gpu_info()["cuda_available"]:
        v = np.arange(128) + .33j
        np.testing.assert_array_equal(rs.gpu_value_keys(v, backend="cuda"), value_keys(v))
    else:
        with pytest.raises(RuntimeError):
            rs.gpu_value_keys([1], backend="cuda")
    for tree in (b'\xff', b'\x05'):
        with pytest.raises(ValueError):
            rs.gpu_eval_dag_batch(tree, [1])
    for options in ({"bits": -1}, {"tiny": 0}, {"backend": "wrong"}):
        with pytest.raises(ValueError):
            rs.gpu_value_keys([1], **options)
    with pytest.raises(ValueError):
        rs.gpu_join_frontier([[1, 2]], [[1]])
