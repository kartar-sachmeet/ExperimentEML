"""Rulebooks (``laws/rules_*.json``) written by the law pipeline, and the
grade an exporter may give each rule.

Every record ``eml.laws.Identity.record`` writes carries
``verifier = eml.laws.VERIFIER_VERSION``.  A record without the current
stamp was judged by an older filter chain and may hold rules that chain
missed (the four ``{1,x,i}`` rules flagged probes refute, for one), so it is
never exported with a positive grade.

Grades are **probe** grades: evidence, never proof (a finite grid cannot
certify an unbounded stratum).  Proof is Lean's: ``evidence`` says
``lean(<theorem>)`` for a record whose exact trees a kernel-checked theorem
states (``eml.lean_laws``), else the probe grid (``eml.laws.EVIDENCE``).

Grades (positive only for exactly ``full`` / ``sampled`` verification):

* ``probes-full``       -- current stamp, alive, ``verification == "full"``:
  every flagged random point re-checked with a verdict;
* ``probes-sampled``    -- current stamp, alive, ``verification == "sampled"``:
  the ``MP_UNEVAL`` cap left flagged points unchecked, or a re-check reached
  no verdict (that stratum is then unchecked, not held);
* ``probes-only``       -- current stamp, alive, no random search ran;
* ``refuted``           -- current stamp, fails on every stratum (label
  ``rejected``): not a positive;
* ``unverified``        -- current stamp, holds on no stratum but some are
  unchecked (no verdict): not a positive, not a refutation either;
* ``stale-unverified``  -- no current stamp, or a missing / unknown
  ``verification`` value.

Consumers load rules with ``live`` (positive grades only), never by reading
the JSON directly.

Lean status is never taken from the record's stored ``lean_status``:
``lean_fields`` derives it from the exact-tree binding (``lean_binding``).
Stored theorem names, guard descriptions (``lean_domain``) and display
fields (``display_fields``) are never trusted either: exporters regenerate
them from the binding and the hex trees.
A record says ``proved`` only if a kernel-checked theorem states exactly its
trees, and then carries that theorem's hypotheses (``lean_hypotheses``,
verbatim) and their per-variable region (``lean_region``) -- what the proof
covers, which is a separate claim from the probe-held strata (``holds``).
A stored ``proved`` with no bound theorem exports as ``unbound``.  The
exp-lifted status (``lean_exp_status``: ``exp lhs = exp rhs``) is derived
the same way from a binding to the lifted statement
(``eml.lean_laws.lifted_index``), with ``lean_exp_theorem`` /
``lean_exp_file``.
"""
from __future__ import annotations

import json
from pathlib import Path

from eml.laws import VERIFIER_VERSION

POSITIVE = ("probes-full", "probes-sampled")
_BY_VERIFICATION = {"full": "probes-full", "sampled": "probes-sampled", "probes-only": "probes-only"}


def grade(rec: dict) -> str:
    if rec.get("verifier") != VERIFIER_VERSION:
        return "stale-unverified"
    if not rec.get("holds") or rec.get("label") in ("rejected", "unverified"):
        return "unverified" if rec.get("unchecked") else "refuted"
    return _BY_VERIFICATION.get(rec.get("verification"), "stale-unverified")


def evidence(rec: dict) -> str:
    """``lean(<theorem> @ <file>)`` if a kernel-checked theorem states
    exactly the record's trees; else the probe grid for a positive grade,
    ``none (<grade>)`` otherwise."""
    from eml import lean_laws
    from eml.laws import EVIDENCE
    law = lean_laws.lookup_hex(rec["lhs_hex"], rec["rhs_hex"])
    if law is not None:
        return f"lean({law.theorem} @ {law.file})"
    g = grade(rec)
    return EVIDENCE if g in POSITIVE else f"none ({g})"


VAR_NAMES = ("x", "y", "z")


def lean_binding(rec: dict):
    """The ``eml.lean_laws.LeanLaw`` stating exactly the record's trees, or None."""
    from eml import lean_laws
    return lean_laws.lookup_hex(rec["lhs_hex"], rec["rhs_hex"])


def lean_exp_binding(rec: dict):
    """The ``LeanLaw`` stating exactly ``exp lhs = exp rhs``, or None."""
    from eml import lean_laws
    return lean_laws.lookup_lifted_hex(rec["lhs_hex"], rec["rhs_hex"])


def _status(bound: bool, stored) -> str:
    if bound:
        return "proved"
    stored = stored or "not run"
    return "unbound" if stored == "proved" else stored


def lean_status(rec: dict) -> str:
    """``proved`` iff bound; a stored ``proved`` without a binding is
    ``unbound``; otherwise the stored status (``conjecture``, ...) or
    ``not run``."""
    return _status(lean_binding(rec) is not None, rec.get("lean_status"))


def lean_exp_status(rec: dict) -> str | None:
    """The same for the exp-lifted statement; None when none was attempted
    and none is bound."""
    if rec.get("lean_exp_status") is None and lean_exp_binding(rec) is None:
        return None
    return _status(lean_exp_binding(rec) is not None, rec.get("lean_exp_status"))


def lean_fields(rec: dict) -> dict:
    """``lean_status`` / ``lean_theorem`` / ``lean_file`` /
    ``lean_hypotheses`` / ``lean_region``, all from the binding.
    ``lean_region``: variable -> sorted condition names, ``{}`` for an
    unconditional theorem, ``"unparsed"`` if its hypotheses have a shape the
    region parser does not read (the hypotheses still state it), ``None``
    when unbound."""
    law, lifted = lean_binding(rec), lean_exp_binding(rec)
    out = {"lean_status": lean_status(rec), "lean_theorem": None, "lean_file": None,
           "lean_hypotheses": None, "lean_region": None,
           "lean_exp_status": lean_exp_status(rec),
           "lean_exp_theorem": None if lifted is None else lifted.theorem,
           "lean_exp_file": None if lifted is None else lifted.file}
    if law is not None:
        region = {VAR_NAMES[k]: sorted(v) for k, v in sorted(law.regions.items())}
        for g in law.joint:
            region["one sign"] = [VAR_NAMES[v] for v in g]
        out.update(lean_theorem=law.theorem, lean_file=law.file,
                   lean_hypotheses=list(law.hyps), lean_region=region)
    # the guard description, from the bound theorem (never the stored one)
    out["lean_domain"] = (None if law is None else
                          " ∧ ".join(law.hyps) if law.hyps else "all complex (where both sides are defined)")
    return out


def display_fields(rec: dict) -> dict:
    """``lhs`` / ``rhs`` (pretty), tokens and sizes, regenerated from the
    record's hex trees: stored display fields are never trusted."""
    from eml.canonical import deserialize
    from eml.laws import _token
    from eml.tree import internal_count, pretty
    lt, rt = deserialize(bytes.fromhex(rec["lhs_hex"])), deserialize(bytes.fromhex(rec["rhs_hex"]))
    return {"lhs": pretty(lt), "rhs": pretty(rt), "lhs_token": _token(lt), "rhs_token": _token(rt),
            "size": internal_count(lt), "rhs_size": internal_count(rt)}


def is_live(rec: dict) -> bool:
    return grade(rec) in POSITIVE


def load(path) -> list:
    """Every record of a rulebook, whatever its grade (for audits)."""
    data = json.loads(Path(path).read_text())
    return data.get("rules", data) if isinstance(data, dict) else data


def live(path_or_records) -> list:
    """The records a consumer may use as rules: positive grades only."""
    recs = path_or_records if isinstance(path_or_records, list) else load(path_or_records)
    return [r for r in recs if is_live(r)]
