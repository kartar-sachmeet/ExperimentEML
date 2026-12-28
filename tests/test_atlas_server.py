"""Tests for eml.atlas_server (Atlas Map, Function->EML Tree, Random Layer Prediction, Live Lean)."""
from __future__ import annotations

import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from eml import atlas_server as AS


@pytest.fixture(scope="module")
def atlas_url():
    cache = AS.load_atlas_data()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), AS.make_handler(cache))
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        srv.shutdown()
        srv.server_close()


def _get(url: str):
    with urllib.request.urlopen(url, timeout=15) as r:
        return r.status, r.read()


def _post(url: str, payload: dict):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.status, json.loads(r.read().decode())


def test_atlas_html_and_metadata(atlas_url):
    code, html = _get(f"{atlas_url}/")
    assert code == 200
    assert b"EML Mathematical Atlas" in html
    assert b'href="/workbench"' in html
    assert b"0.024245" in html
    assert _get(f"{atlas_url}/r2_sram_layout.png")[1].startswith(b"\x89PNG")
    assert _get(f"{atlas_url}/tt_ihp27a_layout.png")[1].startswith(b"\x89PNG")
    assert b'id="builder"' in html and b'id="hardware"' in html
    assert b"disk-plot" in _get(f"{atlas_url}/?workbench=1")[1]
    assert b"fn-input" in _get(f"{atlas_url}/workbench")[1]

    code_api, raw = _get(f"{atlas_url}/api/atlas")
    assert code_api == 200
    d = json.loads(raw.decode())
    assert len(d["layers"]) == 6
    assert d["runpod_totals"]["verified"] >= 7900


def test_inspect_function_into_huge_eml_tree(atlas_url):
    code, d = _post(f"{atlas_url}/api/inspect_function", {
        "formula": "tan(arcsin(x))",
        "x_re": 0.6,
        "x_im": 0.2,
    })
    assert code == 200
    assert d["eml_raw_gates"] > 500
    assert d["arb_256b_value"] is not None
    assert d["eml_tree_svg"]["kind"] == "eml"
    assert d["macro_hierarchy"]["op"] == "tan"

    # Also test raw eml(...) syntax
    code2, d2 = _post(f"{atlas_url}/api/inspect_function", {
        "formula": "eml(1, eml(eml(1, x), 1))",
        "x_re": 2.0,
        "x_im": 0.0,
    })
    assert code2 == 200
    assert d2["eml_raw_gates"] == 3


def test_predict_custom_and_random_layer(atlas_url):
    code, d = _post(f"{atlas_url}/api/predict_layer", {
        "random_layer": True,
        "random_op_count": 7,
        "max_ops": 2,
        "seed": 19,
        "verify_limit": 10,
    })
    assert code == 200
    assert len(d["active_ops"]) >= 4
    assert d["terms_explored"] >= 20
    assert isinstance(d["verified"], list)
    assert isinstance(d["mod2pi_identities"], list)


def test_live_lean_verification_endpoint(atlas_url):
    # Compact EML target verified live in Lean 4.19.0 kernel
    code, d = _post(f"{atlas_url}/api/lean_verify", {
        "lhs": "eml(x, 1)",
        "rhs": "exp(x)",
        "domain": "all_complex",
        "run_lake": True,
    })
    assert code == 200
    assert d["verified"] is True
    assert d["status"] == "verified"
    assert "candidate_identity" in d["source"]

    # Large macro composite renders theorem cleanly and reports deferred_large_macro
    code2, d2 = _post(f"{atlas_url}/api/lean_verify", {
        "lhs": "tan(arcsin(x))",
        "rhs": "cot(arccos(x))",
        "domain": "all_complex",
        "run_lake": True,
    })
    assert code2 == 200
    assert d2["status"] == "deferred_large_macro"
    assert d2["lhs_gates"] > 500


def test_predict_notation_endpoint(atlas_url):
    for notation in ("clifford", "dirac", "quantum"):
        code, d = _post(f"{atlas_url}/api/predict_notation", {
            "notation": notation,
            "max_ops": 2,
            "verify_limit": 12,
        })
        assert code == 200
        assert d["notation"] == notation
        assert len(d["verified"]) >= 6
        assert all(x["arb_256b_passed"] for x in d["verified"])


def test_discover_algorithms_endpoint(atlas_url):
    code, d = _post(f"{atlas_url}/api/discover_algorithms", {"verify_limit": 12})
    assert code == 200
    assert d["counts"]["oracle_advantage"] == 4
    assert d["counts"]["pytorch_pslq_symbolic"] == 3
    assert d["counts"]["resource_reductions"] >= 8
    assert all(x["arb_256b_passed"] for x in d["oracle_advantage"])
    assert all(x["arb_256b_passed"] for x in d["pytorch_pslq_symbolic"])
    assert all(x["arb_256b_passed"] for x in d["resource_reductions"])


def test_discover_new_math_endpoint(atlas_url):
    code, d = _post(f"{atlas_url}/api/discover_new_math", {})
    assert code == 200
    assert d["counts"]["differential_physics"] >= 8
    assert d["counts"]["special_function_pslq"] >= 6
    assert d["counts"]["fast_bilinear_algorithms"] == 3
    assert d["counts"]["lie_and_multivar"] >= 6
    assert all(x["arb_256b_passed"] for x in d["differential_physics"])
    assert all(x["arb_256b_passed"] for x in d["fast_bilinear_algorithms"])
    assert all(x["arb_256b_passed"] for x in d["lie_and_multivar"])


def test_discover_unnamed_quantum_endpoint(atlas_url):
    code, d = _post(
        f"{atlas_url}/api/discover_unnamed_quantum",
        {"n3_classes_limit": 8, "n3_symbolic_limit": 2, "n4_classes_limit": 2},
    )
    assert code == 200
    assert d["counts"]["n3_speedups"] >= 2
    assert d["counts"]["n4_speedups"] >= 1
    assert all(x["quantum_queries"] < x["classical_det_D"] for x in d["n3_discovered"])
    assert all(x["quantum_queries"] < x["classical_det_D"] for x in d["n4_discovered"])


def test_all_four_bets_endpoint(atlas_url):
    code, d = _post(f"{atlas_url}/api/run_four_bets", {})
    assert code == 200
    assert d["bet1_lie_trotter"]["counts"]["arb_256b_certified"] >= 3
    assert len(d["bet2_bilinear_live"]["discovered"]) == 1
    assert d["bet2_bilinear_live"]["discovered"][0]["arb_256b_passed"] is True
    assert d["bet3_willow_105"]["willow_surface_codes"][-1]["physical_qubits"] == 105
    assert d["bet4_quantum_attention"]["bell_kernel"]["arb_256b_passed"] is True
    assert d["bet4_quantum_attention"]["qsvt_softmax"]["qsvt_unitary_bounded_le_1"] is True


def test_ledger_and_verify_inspirations_endpoints(atlas_url):
    code, raw = _get(f"{atlas_url}/api/ledger")
    assert code == 200
    d = json.loads(raw.decode())
    assert d["epistemic_ledger"]["lean_audit"]["lean_clean"] is True
    assert len(d["epistemic_ledger"]["claims"]) >= 11

    code2, d2 = _post(f"{atlas_url}/api/verify_inspirations", {})
    assert code2 == 200
    assert d2["exp20_inspirations"]["khovanskii"]["certified_count"] == 6
    assert d2["exp20_inspirations"]["f16_compression"]["max_saving_pct"] >= 75.0
    assert d2["exp20_inspirations"]["hardware_codegen"]["c99_compiled_and_passed"] is True
    assert any(c["id"] == "C12_MONOGATE_INSPIRATIONS" for c in d2["epistemic_ledger"]["claims"])

