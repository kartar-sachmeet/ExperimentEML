"""Cross-check all catalog names and denominator-cleared product counts."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRODUCT = ROOT / "EML-based Products/eml-fast-bilinear"
COMPARISONS = {
    "cl20_7mult": (7, 7, "Cl(2,0) via real 2x2 Strassen"),
    "sym2_matmul_6mult": (6, 6, "2 symmetric matrix-vector products, 3 each"),
    "so3_cross_5mult": (5, 5, "3x3 determinant tensor"),
    "winograd_f23_4mult": (4, 4, "Winograd 2+3-1"),
    "winograd_f33_5mult": (5, 5, "Winograd 3+3-1"),
    "rect232_matmul_11mult": (11, 11, "Hopcroft-Kerr or Strassen plus outer product"),
    "sym3_matmul_18mult": (18, 18, "3 symmetric matrix-vector products, 6 each"),
    "cl30_21mult": (21, 21, "Cl(3,0) via complex 2x2 Strassen and Gauss"),
    "dual_quat_24mult": (24, 24, "Three quaternion products"),
    "cmat2_21mult": (21, 21, "Seven complex products at three real products each"),
    "quat_8mult": (8, 8, "Howell-Lafon"),
    "sym4_matmul_44mult": (40, 40, "4 symmetric matrix-vector products, 10 each"),
    "mat333_23mult": (
        23,
        21,
        "Laderman bilinear. Commutative Makarov 22, Rosowski 21",
    ),
}


def audit():
    report = json.loads((PRODUCT / "zk_r1cs_report.json").read_text())
    lean = (ROOT / "lean/EML/BilinearKernels.lean").read_text()
    header = (PRODUCT / "c99/fast_bilinear_kernels.h").read_text()
    assert (
        set(COMPARISONS)
        == set(re.findall(r"theorem (\w+)_exact", lean))
        == {r["kernel"] for r in report["kernels"]}
    )
    rows = {}
    for row in report["kernels"]:
        name = row["kernel"]
        n = row["num_constraints"]
        body = lean.split("theorem " + name + "_exact")[1].split("theorem")[0]
        c = header.split("void " + name + "(")[1].split("}")[0]
        assert (
            len(re.findall(r"let m\d+ ", body))
            == len(re.findall(r"__int128 m\d+ ", c))
            == n
        )
        count, comm_count, reason = COMPARISONS[name]
        assert comm_count <= count <= n
        rows[name] = {
            "naive": row["naive_constraints"],
            "products": n,
            "divisor": row["divisor"],
            "classical_upper": count,
            "commutative_upper": comm_count,
            "comparison": reason,
            "classification": "LEAN_FORMALIZATION_VALUE_ONLY"
            if count < n
            else "RECOVERED_CLASSICAL",
            "commutative_classification": "SUBOPTIMAL_COMMUTATIVE"
            if comm_count < n
            else "TEXTBOOK_KNOWN",
        }
    return rows
