import pytest

from eml import ledger


def test_nested_comments_preserve_code_and_line_numbers(tmp_path):
    example = tmp_path / "Example.lean"
    example.write_text(
        "/-- Docstring about sorry\n"
        "theorem fake : False := by sorry\n"
        "/- nested -- /- deeply nested -/ -/\n"
        "axiom fakeAxiom : False -/ theorem real : True := by trivial\n"
        'def example := "-- /- sorry" -- /- ignored\n'
        "axiom realAxiom : False\n"
        "lemma unfinished : False := /- sorry -/ by sorry\n"
    )

    audit = ledger.audit_lean_codebase(tmp_path)
    assert (audit["theorems"], audit["lemmas"]) == (1, 1)
    assert audit["custom_axioms"] == [{"file": str(example), "axiom": "realAxiom"}]
    assert audit["sorry_locations"] == [{"file": str(example), "line": 7}]


@pytest.mark.parametrize("declaration", [
    """def q : Char := '"'""",
    r"""def q : Char := '\''""",
    r'''def raw := r"trailing backslash\"''',
    '''def raw := r##"a quote "# sorry /- still inside"##''',
])
def test_literals_leave_following_sorry_visible(tmp_path, declaration):
    example = tmp_path / "Literals.lean"
    example.write_text(f'{declaration}\ntheorem bad : False := sorry\ndef tail := "end"\n')

    audit = ledger.audit_lean_codebase(tmp_path)
    assert audit["theorems"] == 1
    assert audit["sorry_locations"] == [{"file": str(example), "line": 2}]
