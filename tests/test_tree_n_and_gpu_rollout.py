import numpy as np
import pytest

from eml import tree_n as T
from eml.canonical import serialize
from eml import compact as C
from eml.tree import Leaf


def test_wire_legacy_extended_and_deep():
    for i in (0, 1, 2, 3, 7, 11, 127, 128, 65536, 0xffffffff):
        t = T.VarN(i)
        assert T.deserialize_tree_n(T.serialize_tree_n(t)) == t
    for i in range(3):
        assert T.serialize_tree_n(T.deserialize_tree_n(bytes([254, i]))) == bytes([1+i])
    tree = C.mul_tree(Leaf(8), Leaf(3))
    assert T.serialize_tree_n(T.from_tree3(tree)) == serialize(tree)
    assert serialize(T.to_tree3(T.from_tree3(tree))) == serialize(tree)
    with pytest.raises(ValueError):
        T.to_tree3(T.VarN(3))
    deep = b'\xff\x00'*3000 + b'\xfe\x0b'
    assert T.serialize_tree_n(T.deserialize_tree_n(deep)) == deep
    for raw in (b'', b'\x04', b'\xff\x01', b'\xfe\x80', b'\xfe\xff\xff\xff\xff\x10', b'\0\0'):
        with pytest.raises(ValueError):
            T.deserialize_tree_n(raw)
        with pytest.raises(ValueError):
            T.dagn_godel_encode([raw])


def test_godel_arity_order_sharing_and_macro():
    x = T.VarN(11)
    gate = T.EmlN(x, T.I_N)
    roots = [gate, T.EmlN(gate, gate), gate, x]
    code = T.dagn_godel_encode(roots, num_vars=15)
    result = T.dagn_godel_decode(code)
    assert result[0] is result[2] is result[1].left is result[1].right
    assert result[0].right == T.from_tree3(C.i_compact_tree())
    assert T.dagn_godel_encode(result, 15) == code
    assert T.dagn_godel_encode(roots) != code
    assert T.dagn_godel_encode(roots[::-1], 15) != code
    assert T.dagn_godel_encode([b'\xfe\0']) == T.dagn_godel_encode([b'\1'])
    assert T._native().dagn_godel_decode(code) == [T.serialize_tree_n(t) for t in result]
    for invalid in (0, -1, 1, 255):
        with pytest.raises(ValueError):
            T.dagn_godel_decode(invalid)


def test_cross_model_mining_multiword_and_holes():
    def branch(i, j):
        return T.EmlN(T.exp_n(T.VarN(i)), T.VarN(j))
    models = [[branch(i, i), T.I_N] for i in range(67)]
    models[-1] = [branch(9, 10), T.I_N]
    r = T.analyze_commonalities_n(models, top_k=80)
    motif = next(v for v in r["motifs"] if v["pattern"] == "E(E(#0,1),#0)")
    assert motif["models"] == list(range(66))
    assert len(r["pairwise_shared"]) == 67**2
    assert min(r["pairwise_shared"]) == 24
    assert all(n == 26 for n in r["model_dag_sizes"])
    kernel = next(k for k in r["kernels"] if k["sub_dag_size"] == 24)
    assert kernel["model_count"] == 67
    assert T.serialize_tree_n(T.dagn_godel_decode(int(kernel["dag_godel_hex"], 16))[0]).hex() == kernel["tree_hex"]


@pytest.mark.parametrize("backend", ["vulkan", "cpu_soa"])
def test_twelve_variable_compact_math(backend):
    rng = np.random.default_rng(123)
    data = rng.uniform(.3, .9, (13, 12))
    a, b = T.VarN(11), T.VarN(7)
    u, v = data[:, 11], data[:, 7]
    roots = [T.add_n(a,b), T.sub_n(a,b), T.mul_n(a,b), T.div_n(a,b), T.neg_n(a),
             T.inv_n(a), T.exp_n(a), T.log_n(a), T.sqr_n(a), T.sqrt_n(a), T.I_N]
    expected = np.column_stack([u+v, u-v, u*v, u/v, -u, 1/u, np.exp(u), np.log(u), u*u, np.sqrt(u), np.full(len(u), 1j)])
    np.testing.assert_allclose(T.eval_dagn_batch(roots, data, backend=backend), expected, atol=1e-12, rtol=0)
    np.testing.assert_array_equal(T.eval_dagn_batch([T.ONE_N], np.empty((3, 0)), backend=backend), np.ones((3,1)))


def test_resident_radeon_rollout_200_steps():
    info = T._native().gpu_info()
    assert info["vulkan_available"], info["vulkan_error"]
    rng = np.random.default_rng(42)
    initial = rng.uniform(.12, .88, (1024, 8))
    roots = []
    for i in range(0, 8, 2):
        roots.extend([T.VarN(i+1), T.neg_n(T.VarN(i))])
    params = rng.uniform(.5, 1.5, (1024,4))
    # Use the twelfth variable in one oscillator's conjugate update.
    roots[-1] = T.div_n(T.mul_n(roots[-1], T.VarN(11)), T.VarN(11))
    run = dict(n_steps=200, record_stride=1)
    gpu = T.rollout_dagn(roots, initial, params, backend="vulkan", **run)
    cpu = T.rollout_dagn(roots, initial, params, backend="cpu_soa", **run)
    assert gpu.shape == (201,1024,8)
    np.testing.assert_allclose(gpu, cpu, atol=1e-11, rtol=0)
    np.testing.assert_allclose(gpu[::4], np.broadcast_to(initial,gpu[::4].shape), atol=1e-11, rtol=0)
    np.testing.assert_allclose(gpu[1,:,::2], initial[:,1::2], atol=1e-11, rtol=0)
    np.testing.assert_allclose(gpu[1,:,1::2], -initial[:,::2], atol=1e-11, rtol=0)


@pytest.mark.parametrize("backend", ["cpu_soa", "vulkan"])
def test_snapshot_edges_and_aliases(backend):
    inp = np.array([[1, 2], [3, 4]], dtype=np.complex128)
    for steps, stride, times in [(0,1,[0]),(7,3,[0,3,6,7]),(5,10,[0,5]),(4,4,[0,4])]:
        out = T.rollout_dagn([T.VarN(1),T.VarN(0)], inp, n_steps=steps, record_stride=stride, backend=backend)
        np.testing.assert_array_equal(out, [inp[:, ::-1] if t%2 else inp for t in times])
    with pytest.raises(ValueError):
        T.rollout_dagn([T.VarN(2),T.VarN(0)],inp,n_steps=1,backend=backend)
