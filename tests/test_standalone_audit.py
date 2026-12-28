import shutil

import pytest

from eml.ledger import audit_lean_codebase
from scripts.audit_standalone import EXPECTED, ROOT, check_coverage, check_report


def test_standalone_sources(tmp_path):
    for path, expected in EXPECTED.items():
        folder = tmp_path / (ROOT / path).stem
        folder.mkdir()
        shutil.copy(ROOT / path, folder)
        audit = audit_lean_codebase(folder)
        assert audit["sorry_count"] == audit["custom_axiom_declarations"] == 0
        assert audit["theorems"] + audit["lemmas"] == expected
    assert sum(EXPECTED.values()) == 31


def test_manifest():
    check_coverage([*EXPECTED, "lean/EML.lean"])
    for paths in (list(EXPECTED)[1:], [*EXPECTED, "Other.lean"]):
        with pytest.raises(ValueError):
            check_coverage(paths)


def test_compiled_report():
    report = dict(modules=["Standalone.Test"], violations=[],
                  user_facing_by_module={"Standalone.Test": {"theorems": 1}})
    expected = {"Standalone.Test": 1}
    check_report(report, expected)
    with pytest.raises(ValueError):
        check_report(report, {"Standalone.Test": 2})
    for axiom in ("sorryAx", "myAxiom"):
        with pytest.raises(ValueError):
            check_report(dict(report, violations=[{"axioms": [axiom]}]), expected)
