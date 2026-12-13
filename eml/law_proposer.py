"""Learned law proposer with Lean 4 as the sole arbiter of truth.

Trains a grammar-aware causal Transformer on the existing 116-rule EML law book
(``laws/rules_n6_xy.json``) and the prefix tree grammar (``E, 1, x, y, =``) to
propose novel candidate laws beyond brute-force enumeration (sizes 7, 8, 9, 10+),
pipes every candidate through Lean 4 verification (strictly rejecting any
``sorry``, ``admit``, custom axiom, or unprovable claim), and feeds ONLY
Lean-accepted laws back into the law book and subsequent self-improvement rounds.

Trust boundary:
  * Neural model proposes candidate laws (prefix trees ``lhs = rhs`` + domain).
  * Purely syntactic filters remove reflexivity, duplicates, outer congruence
    wrappers, and single-step substitution instances of existing book rules.
  * Lean 4 (``lake env lean`` + ``#print axioms`` audit) is the SOLE judge of
    mathematical truth. No numerical oracle ever accepts a law into the book.
"""
from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import random
import re
import subprocess
import tempfile
import time
from typing import Any, Callable, Iterable

import numpy as np
import torch
from torch import nn

from eml.canonical import deserialize, serialize
from eml.certify_laws import (
    LAKE,
    UNFOLD,
    _log_args,
    _log_exp_sites,
    _vars,
    guards,
)
from eml.corpus import from_tokens, to_tokens, valid_prefix
from eml.godel import godel_encode
from eml.lean_verify import ALLOWED_AXIOMS, LEAN_PROJECT, lean_tree
from eml.macros import has_macro
from eml.tree import EML, Leaf, Node, internal_count, is_var, pretty

# ------------------------------------------------------------------ vocabulary

DOMAIN_PROFILES: dict[str, tuple[str, ...]] = {
    "<global>": ("generic", "strip", "right_half", "pos_real", "neg_real", "imag_axis"),
    "<strip>": ("strip", "pos_real", "neg_real"),
    "<real>": ("pos_real", "neg_real"),
    "<pos_real>": ("pos_real",),
}

LABEL_TO_DOM: dict[str, str] = {
    "global": "<global>",
    "off-cut": "<global>",
    "strip": "<strip>",
    "half-plane": "<pos_real>",
    "real-line": "<real>",
    "imag-axis": "<real>",
}

DOM_TO_LABEL: dict[str, str] = {
    "<global>": "global",
    "<strip>": "strip",
    "<real>": "real-line",
    "<pos_real>": "real-line",
}

DOM_TOKENS: tuple[str, ...] = ("<global>", "<strip>", "<real>", "<pos_real>")
TREE_TOKENS: tuple[str, ...] = ("E", "1", "x", "y")
EQ_TOKEN = "="
BOS_TOKEN = "<bos>"
PAD_TOKEN = "<pad>"

VOCAB: tuple[str, ...] = DOM_TOKENS + TREE_TOKENS + (EQ_TOKEN, BOS_TOKEN, PAD_TOKEN)
TOK2ID: dict[str, int] = {tok: i for i, tok in enumerate(VOCAB)}

DOM_IDS: tuple[int, ...] = tuple(TOK2ID[t] for t in DOM_TOKENS)
E_ID = TOK2ID["E"]
LEAF_IDS_TUPLE: tuple[int, ...] = (TOK2ID["1"], TOK2ID["x"], TOK2ID["y"])
EQ_ID = TOK2ID[EQ_TOKEN]
BOS_ID = TOK2ID[BOS_TOKEN]
PAD_ID = TOK2ID[PAD_TOKEN]
OUT_VOCAB = len(DOM_TOKENS) + len(TREE_TOKENS) + 1  # domains + E,1,x,y + '='


def domain_token_for_holds(holds: Iterable[str]) -> str:
    h = set(holds)
    if "generic" in h:
        return "<global>"
    if "strip" in h:
        return "<strip>"
    if {"pos_real", "neg_real"} <= h:
        return "<real>"
    if "pos_real" in h:
        return "<pos_real>"
    return "<real>"


def encode_law(lhs: Node, rhs: Node, dom_tok: str = "<global>") -> list[int]:
    if dom_tok not in DOMAIN_PROFILES:
        raise ValueError(f"Unknown domain token: {dom_tok!r}")
    toks = [dom_tok] + to_tokens(lhs) + [EQ_TOKEN] + to_tokens(rhs)
    return [TOK2ID[t] for t in toks]


def decode_law(seq: Iterable[int]) -> tuple[str, Node, Node]:
    ids = list(seq)
    if len(ids) < 4:
        raise ValueError("Law sequence too short")
    dom_tok = VOCAB[ids[0]]
    if dom_tok not in DOMAIN_PROFILES:
        raise ValueError(f"Sequence must start with a domain token; got {dom_tok!r}")
    if EQ_ID not in ids[1:]:
        raise ValueError("Missing '=' separator in law sequence")
    eq_pos = ids.index(EQ_ID, 1)
    lhs_toks = [VOCAB[i] for i in ids[1:eq_pos]]
    rhs_toks = [VOCAB[i] for i in ids[eq_pos + 1:]]
    if valid_prefix(lhs_toks) != 0 or valid_prefix(rhs_toks) != 0:
        raise ValueError("Invalid prefix tree in law sequence")
    return dom_tok, from_tokens(lhs_toks), from_tokens(rhs_toks)


# ------------------------------------------------------------------ AST helpers

def swap_xy(node: Node) -> Node:
    if isinstance(node, Leaf):
        if node.id == 1:
            return Leaf(2)
        if node.id == 2:
            return Leaf(1)
        return node
    return EML(swap_xy(node.left), swap_xy(node.right))


def substitute(node: Node, env: dict[int, Node]) -> Node:
    if isinstance(node, Leaf):
        return env.get(node.id, node)
    return EML(substitute(node.left, env), substitute(node.right, env))


def canonical_vars(lhs: Node, rhs: Node) -> tuple[Node, Node]:
    """Alpha-rename variables ``x, y`` by order of first occurrence across (lhs, rhs)."""
    mapping: dict[int, Leaf] = {}

    def walk(t: Node) -> Node:
        if isinstance(t, Leaf):
            if is_var(t):
                if t.id not in mapping:
                    mapping[t.id] = Leaf(len(mapping) + 1)
                return mapping[t.id]
            return t
        return EML(walk(t.left), walk(t.right))

    return walk(lhs), walk(rhs)


def canonical_law_key(lhs: Node, rhs: Node) -> tuple[bytes, bytes]:
    """Canonical key modulo equality symmetry ``lhs <-> rhs`` and alpha-renaming."""
    a1, b1 = canonical_vars(lhs, rhs)
    a2, b2 = canonical_vars(rhs, lhs)
    k1 = (serialize(a1), serialize(b1))
    k2 = (serialize(a2), serialize(b2))
    return k1 if k1 <= k2 else k2


def _match_tree(pat: Node, tgt: Node, subst: dict[int, Node]) -> bool:
    if isinstance(pat, Leaf):
        if is_var(pat):
            prev = subst.get(pat.id)
            if prev is None:
                subst[pat.id] = tgt
                return True
            return prev == tgt
        return isinstance(tgt, Leaf) and tgt.id == pat.id
    if not isinstance(tgt, EML):
        return False
    return _match_tree(pat.left, tgt.left, subst) and _match_tree(pat.right, tgt.right, subst)


def is_substitution_instance(cand_lhs: Node, cand_rhs: Node, rule_lhs: Node, rule_rhs: Node) -> bool:
    """True iff ``(cand_lhs, cand_rhs)`` (or its swap) is a substitution instance of ``rule``."""
    for cl, cr in ((cand_lhs, cand_rhs), (cand_rhs, cand_lhs)):
        for rl, rr in ((rule_lhs, rule_rhs), (rule_rhs, rule_lhs)):
            subst: dict[int, Node] = {}
            if _match_tree(rl, cl, subst) and _match_tree(rr, cr, subst):
                return True
    return False


def peel_common_contexts(lhs: Node, rhs: Node) -> list[tuple[Node, Node]]:
    """Yield every peeled pair obtained by stripping identical outer ``EML`` siblings."""
    pairs: list[tuple[Node, Node]] = []
    cur_l, cur_r = lhs, rhs
    while isinstance(cur_l, EML) and isinstance(cur_r, EML):
        if cur_l.left == cur_r.left:
            cur_l, cur_r = cur_l.right, cur_r.right
            pairs.append((cur_l, cur_r))
        elif cur_l.right == cur_r.right:
            cur_l, cur_r = cur_l.left, cur_r.left
            pairs.append((cur_l, cur_r))
        else:
            break
    return pairs


def peel_common_context(lhs: Node, rhs: Node) -> tuple[Node, Node]:
    """Peel identical outer ``EML`` wrappers to the deepest differing subtree pair."""
    peeled = peel_common_contexts(lhs, rhs)
    return peeled[-1] if peeled else (lhs, rhs)


def enumerate_small_trees(max_size: int = 2, leaves: tuple[int, ...] = (0, 1, 2)) -> list[Node]:
    """All EML trees over ``leaves`` up to ``max_size`` internals (for grammar context)."""
    by_size: list[list[Node]] = [[Leaf(i) for i in leaves]]
    for n in range(1, max_size + 1):
        level: list[Node] = []
        for i in range(n):
            j = n - 1 - i
            for a in by_size[i]:
                for b in by_size[j]:
                    level.append(EML(a, b))
        by_size.append(level)
    return [t for lvl in by_size for t in lvl]


def _rewrite_subterms_by_pattern(root: Node, pat_l: Node, pat_r: Node, out: list[Node], limit: int = 8) -> None:
    """Apply pattern rewrite ``pat_l -> pat_r`` at matching subterms of ``root`` (pure syntax)."""
    if len(out) >= limit:
        return
    subst: dict[int, Node] = {}
    if _match_tree(pat_l, root, subst):
        out.append(substitute(pat_r, subst))
    if isinstance(root, EML) and len(out) < limit:
        left_opts: list[Node] = []
        _rewrite_subterms_by_pattern(root.left, pat_l, pat_r, left_opts, limit=limit - len(out))
        for lo in left_opts:
            out.append(EML(lo, root.right))
        if len(out) < limit:
            right_opts: list[Node] = []
            _rewrite_subterms_by_pattern(root.right, pat_l, pat_r, right_opts, limit=limit - len(out))
            for ro in right_opts:
                out.append(EML(root.left, ro))


# ------------------------------------------------------------------ LawBook

@dataclass
class LawEntry:
    name: str
    lhs: Node
    rhs: Node
    holds: tuple[str, ...]
    dom_tok: str
    lean_status: str = "proved"
    lean_domain: str = ""
    lean_axioms: tuple[str, ...] = ()
    lean_source: str = ""
    source_sha256: str = ""
    origin: str = "seed_116"
    round_found: int = 0

    @property
    def size(self) -> int:
        return internal_count(self.lhs)

    @property
    def rhs_size(self) -> int:
        return internal_count(self.rhs)

    @property
    def max_size(self) -> int:
        return max(self.size, self.rhs_size)

    def to_record(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "lhs": pretty(self.lhs),
            "rhs": pretty(self.rhs),
            "lhs_hex": serialize(self.lhs).hex(),
            "rhs_hex": serialize(self.rhs).hex(),
            "lhs_token": None if has_macro(self.lhs) else str(godel_encode(self.lhs)),
            "rhs_token": None if has_macro(self.rhs) else str(godel_encode(self.rhs)),
            "size": self.size,
            "rhs_size": self.rhs_size,
            "label": DOM_TO_LABEL.get(self.dom_tok, "real-line"),
            "holds": list(self.holds),
            "dom_tok": self.dom_tok,
            "lean_theorem": f"EML.ProposedLaws.{self.name}",
            "lean_status": self.lean_status,
            "lean_domain": self.lean_domain,
            "lean_axioms": list(self.lean_axioms),
            "source_sha256": self.source_sha256,
            "origin": self.origin,
            "round_found": self.round_found,
        }


class LawBook:
    """In-memory law book initialized from the 116-rule Exp 8 book.

    Enforces syntactic novelty (no reflexivity, no alpha/swap duplicates, no
    single-step congruence wrappers or substitution instances of existing rules)
    and ONLY accepts newly proposed laws that carry a Lean 4 verification receipt.
    """

    def __init__(self, seed_entries: list[LawEntry] | None = None):
        self.seed_entries: list[LawEntry] = list(seed_entries or [])
        self.proposed_entries: list[LawEntry] = []
        self._keys: set[tuple[bytes, bytes]] = set()
        for e in self.seed_entries:
            self._keys.add(canonical_law_key(e.lhs, e.rhs))

    @classmethod
    def from_rules_json(cls, path: Path) -> "LawBook":
        raw = json.loads(Path(path).read_text())
        entries: list[LawEntry] = []
        for r in raw:
            lhs = deserialize(bytes.fromhex(r["lhs_hex"]))
            rhs = deserialize(bytes.fromhex(r["rhs_hex"]))
            holds = tuple(r["holds"])
            dom = domain_token_for_holds(holds)
            entries.append(LawEntry(
                name=r["name"],
                lhs=lhs,
                rhs=rhs,
                holds=holds,
                dom_tok=dom,
                lean_status=r.get("lean_status", "conjecture"),
                lean_domain=r.get("lean_domain") or "",
                origin="seed_116",
                round_found=0,
            ))
        return cls(entries)

    @property
    def all_entries(self) -> list[LawEntry]:
        return self.seed_entries + self.proposed_entries

    def novelty_rejection_reason(self, lhs: Node, rhs: Node) -> str | None:
        """Purely syntactic novelty check. Returns rejection reason or None if novel."""
        if lhs == rhs:
            return "reflexive"
        key = canonical_law_key(lhs, rhs)
        if key in self._keys:
            return "duplicate"
        # Peel identical outer EML contexts step-by-step to detect congruence wrappers
        peeled_pairs = peel_common_contexts(lhs, rhs)
        for core_l, core_r in peeled_pairs:
            if core_l == core_r:
                return "reflexive"
            if canonical_law_key(core_l, core_r) in self._keys:
                return "congruence_wrapper"
        # Reject direct 1-step substitution instances of any book rule (full pair or any peeled core)
        for rule in self.all_entries:
            if is_substitution_instance(lhs, rhs, rule.lhs, rule.rhs):
                return "substitution_instance"
        for core_l, core_r in peeled_pairs:
            for rule in self.all_entries:
                if is_substitution_instance(core_l, core_r, rule.lhs, rule.rhs):
                    return "congruence_substitution_wrapper"
        return None

    def add_verified_law(self, entry: LawEntry, verification: "LeanVerificationResult") -> bool:
        """Gate: ONLY Lean-verified laws (zero sorry, standard axioms) enter the book."""
        if not verification.accepted:
            raise ValueError(
                f"Refusing to add unverified law {entry.name!r}: status={verification.status!r}, "
                f"reason={verification.reason!r}"
            )
        if self.novelty_rejection_reason(entry.lhs, entry.rhs) is not None:
            return False
        entry.lean_status = "proved"
        entry.lean_domain = verification.domain_desc
        entry.lean_axioms = verification.axioms
        entry.lean_source = verification.source
        entry.source_sha256 = verification.source_sha256
        self.proposed_entries.append(entry)
        self._keys.add(canonical_law_key(entry.lhs, entry.rhs))
        return True


# ------------------------------------------------------------------ Lean 4 Verifier

_SORRY_RE = re.compile(r"\b(?:sorry|admit|sorryAx)\b")
_CUSTOM_AXIOM_RE = re.compile(r"^\s*axiom\s+", re.MULTILINE)


def strip_lean_comments(source: str) -> str:
    """Remove Lean block comments ``/- ... -/`` and line comments ``-- ...``."""
    out: list[str] = []
    i, n = 0, len(source)
    depth = 0
    while i < n:
        if depth == 0 and source[i:i + 2] == "--":
            j = source.find("\n", i)
            if j < 0:
                break
            out.append("\n")
            i = j + 1
        elif source[i:i + 2] == "/-":
            depth += 1
            i += 2
        elif depth > 0 and source[i:i + 2] == "-/":
            depth -= 1
            i += 2
        elif depth == 0:
            out.append(source[i])
            i += 1
        else:
            if source[i] == "\n":
                out.append("\n")
            i += 1
    return "".join(out)


def audit_lean_source(source: str) -> tuple[bool, str]:
    """Static gate: reject any ``sorry``, ``admit``, ``sorryAx``, or custom ``axiom``."""
    clean = strip_lean_comments(source)
    m = _SORRY_RE.search(clean)
    if m:
        return False, f"forbidden_token:{m.group(0)}"
    if _CUSTOM_AXIOM_RE.search(clean):
        return False, "forbidden_custom_axiom"
    return True, ""


FAST_CLOSERS = """  all_goals first
    | (with_reducible rfl; done)
    | (ring1; done)
    | (simp [Complex.exp_sub, Complex.exp_add, Complex.exp_zero, Complex.exp_log, Complex.exp_ne_zero, *]; done)
    | (simp [Complex.exp_sub, Complex.exp_add, Complex.exp_zero, Complex.exp_log, Complex.exp_ne_zero, *]; ring1)
    | (simp [Complex.exp_sub, Complex.exp_add, Complex.exp_zero, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; done)
    | (simp [Complex.exp_sub, Complex.exp_add, Complex.exp_zero, Complex.exp_log, Complex.exp_ne_zero, *]; field_simp; ring1)
    | (field_simp; ring1)
"""

VERIFIER_PREAMBLE = """import EML.Laws.Basic

set_option maxRecDepth 10000
set_option maxHeartbeats 120000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.ProposedLaws

open EML
open EML.Laws

"""


def render_law_theorem(name: str, lhs: Node, rhs: Node, holds: tuple[str, ...]) -> tuple[str, str]:
    """Render a closed, sorry-free Lean 4 theorem and proof attempt for ``lhs = rhs``.

    Uses a two-tier proof cascade:
      1. Fast jumping-compiler conjugate-space normalization (``eml_exp_log_gadget``,
         ``exp_eml_log_gadget``, ``eml_log_exp_strip``) closing deep size 8..14+ laws in ms.
      2. General ``Complex.log_exp`` + ``eml_bound`` + ``simp``/``field_simp``/``ring1`` fallback.
    """
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError(f"Invalid Lean theorem identifier: {name!r}")
    hyps, desc = guards(holds, _vars(lhs) | _vars(rhs))
    L, R = lean_tree(lhs), lean_tree(rhs)
    lines = [f"theorem {name} (env : Env)"]
    lines += [f"    (g{i} : {h})" for i, h in enumerate(hyps)]
    lines += [
        f"    (hl : ({L}).Defined env)",
        f"    (hr : ({R}).Defined env) :",
        f"    ({L}).eval env = ({R}).eval env := by",
        "  first",
        "  | (simp only [Tree.Defined, Tree.eval] at hl hr ⊢;",
        "     simp [eml_exp_log_gadget, exp_eml_log_gadget, EML.eml, Complex.log_one, sub_zero,",
        "           Complex.exp_sub, Complex.exp_add, Complex.exp_zero, Complex.exp_log, Complex.exp_ne_zero, *];",
        "     first | done | (ring1; done) | (field_simp; ring1; done))",
        "  | (",
    ]
    args: list[Node] = []
    _log_args(lhs, args)
    _log_args(rhs, args)
    for i, s in enumerate(args):
        lines.append(f"      have b{i} := Complex.neg_pi_lt_log_im (({lean_tree(s)}).eval env)")
        lines.append(f"      have c{i} := Complex.log_im_le_pi (({lean_tree(s)}).eval env)")
    lines.append(f"      simp only [{UNFOLD}] at *")
    steps: list[str] = []
    done: set[str] = set()
    _log_exp_sites(lhs, done, steps)
    _log_exp_sites(rhs, done, steps)
    for u in steps:
        lines.append(f"      try rw [Complex.log_exp (x := {u}) (by eml_bound) (by eml_bound)]")
    indented_closers = "\n".join("    " + ln for ln in FAST_CLOSERS.splitlines())
    return "\n".join(lines) + "\n" + indented_closers + "\n    )\n", desc


@dataclass(frozen=True)
class LeanVerificationResult:
    name: str
    status: str               # "proved" | "rejected_sorry" | "unprovable" | "rejected_axiom" | "timeout" | "error"
    accepted: bool
    dom_tok: str = ""
    holds: tuple[str, ...] = ()
    domain_desc: str = ""
    axioms: tuple[str, ...] = ()
    source: str = ""
    source_sha256: str = ""
    reason: str = ""
    diagnostics: str = ""


class LeanLawVerifier:
    """Strict Lean 4 kernel arbiter for proposed EML laws.

    Every candidate passes:
      1. Static source audit: rejects ``sorry``, ``admit``, ``sorryAx``, custom ``axiom``.
      2. Pass 1 compilation via ``lake env lean`` (sharded across parallel workers).
      3. Pass 2 re-compilation with ``#print axioms`` verifying zero errors and
         ``axioms <= {"propext", "Classical.choice", "Quot.sound"}``.
    """

    def __init__(
        self,
        lake: str = LAKE,
        project: Path = LEAN_PROJECT,
        timeout: int = 120,
        workers: int = 8,
        shard_size: int = 24,
    ):
        self.lake = lake
        self.project = Path(project)
        self.timeout = timeout
        self.workers = workers
        self.shard_size = shard_size

    def _run_lean(self, source: str) -> tuple[int, str]:
        with tempfile.TemporaryDirectory(prefix="ProposedLawsCheck-", dir=self.project) as td:
            path = Path(td) / "Check.lean"
            path.write_text(source)
            try:
                proc = subprocess.run(
                    [self.lake, "env", "lean", str(path)],
                    cwd=self.project,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                )
                return proc.returncode, proc.stdout + proc.stderr
            except subprocess.TimeoutExpired:
                return -1, "TIMEOUT: Lean exceeded time limit"
            except FileNotFoundError as exc:
                return -2, f"UNAVAILABLE: {exc}"

    def verify_raw_source(self, name: str, theorem_source: str, dom_tok: str = "<global>",
                          holds: tuple[str, ...] = (), domain_desc: str = "") -> LeanVerificationResult:
        """Verify an arbitrary single theorem snippet through static sorry guard + Lean 4 + axiom audit."""
        sha = hashlib.sha256(theorem_source.encode()).hexdigest()
        ok_src, bad_reason = audit_lean_source(theorem_source)
        if not ok_src:
            return LeanVerificationResult(
                name=name,
                status="rejected_sorry" if "sorry" in bad_reason or "admit" in bad_reason else "rejected_axiom",
                accepted=False,
                dom_tok=dom_tok,
                holds=holds,
                domain_desc=domain_desc,
                source=theorem_source,
                source_sha256=sha,
                reason=bad_reason,
                diagnostics=f"Static source guard rejected theorem: {bad_reason}",
            )
        full = VERIFIER_PREAMBLE + theorem_source + f"\n#print axioms {name}\nend EML.ProposedLaws\n"
        rc, output = self._run_lean(full)
        if rc == -1:
            return LeanVerificationResult(
                name=name, status="timeout", accepted=False, dom_tok=dom_tok, holds=holds,
                domain_desc=domain_desc, source=theorem_source, source_sha256=sha,
                reason="timeout", diagnostics=output[-1500:],
            )
        if rc != 0 or ": error:" in output:
            return LeanVerificationResult(
                name=name, status="unprovable", accepted=False, dom_tok=dom_tok, holds=holds,
                domain_desc=domain_desc, source=theorem_source, source_sha256=sha,
                reason="lean_compile_failed", diagnostics=output[-1500:],
            )
        return self._parse_axiom_audit(name, output, dom_tok, holds, domain_desc, theorem_source, sha)

    @staticmethod
    def _parse_axiom_audit(
        name: str,
        output: str,
        dom_tok: str,
        holds: tuple[str, ...],
        domain_desc: str,
        source: str,
        sha: str,
    ) -> LeanVerificationResult:
        m = re.search(rf"'EML\.ProposedLaws\.{re.escape(name)}' depends on axioms:\s*\[([^\]]*)\]", output)
        no_ax = f"'EML.ProposedLaws.{name}' does not depend on any axioms" in output
        if not m and not no_ax:
            return LeanVerificationResult(
                name=name, status="error", accepted=False, dom_tok=dom_tok, holds=holds,
                domain_desc=domain_desc, source=source, source_sha256=sha,
                reason="missing_axiom_audit", diagnostics=output[-1500:],
            )
        axioms = tuple(a.strip() for a in m.group(1).split(",") if a.strip()) if m else ()
        if "sorryAx" in axioms:
            return LeanVerificationResult(
                name=name, status="rejected_sorry", accepted=False, dom_tok=dom_tok, holds=holds,
                domain_desc=domain_desc, axioms=axioms, source=source, source_sha256=sha,
                reason="sorryAx_detected", diagnostics=output[-1500:],
            )
        if not set(axioms) <= ALLOWED_AXIOMS:
            return LeanVerificationResult(
                name=name, status="rejected_axiom", accepted=False, dom_tok=dom_tok, holds=holds,
                domain_desc=domain_desc, axioms=axioms, source=source, source_sha256=sha,
                reason="disallowed_axiom", diagnostics=output[-1500:],
            )
        if ": error:" in output or "declaration uses 'sorry'" in output:
            return LeanVerificationResult(
                name=name, status="rejected_sorry" if "sorry" in output else "error",
                accepted=False, dom_tok=dom_tok, holds=holds,
                domain_desc=domain_desc, axioms=axioms, source=source, source_sha256=sha,
                reason="lean_error_or_sorry_warning", diagnostics=output[-1500:],
            )
        return LeanVerificationResult(
            name=name, status="proved", accepted=True, dom_tok=dom_tok, holds=holds,
            domain_desc=domain_desc, axioms=axioms, source=source, source_sha256=sha,
            reason="", diagnostics="",
        )

    def _run_many(self, sources: list[str]) -> list[tuple[int, str]]:
        if len(sources) <= 1 or self.workers <= 1:
            return [self._run_lean(s) for s in sources]
        with ThreadPoolExecutor(max_workers=min(self.workers, len(sources))) as ex:
            return list(ex.map(self._run_lean, sources))

    def _compile_p1_shard(self, sh: list[tuple[str, str, str, tuple[str, ...], str, str]]) -> dict[str, str]:
        """Compile one Pass-1 shard; on timeout, bisect so one slow candidate never kills valid neighbors."""
        line = VERIFIER_PREAMBLE.count("\n") + 1
        sp: dict[str, tuple[int, int]] = {}
        blocks: list[str] = []
        for aname, _, _, _, src, _ in sh:
            nlines = src.count("\n") + 1
            sp[aname] = (line, line + nlines)
            blocks.append(src)
            line += nlines
        src_full = VERIFIER_PREAMBLE + "\n".join(blocks) + "\nend EML.ProposedLaws\n"
        rc, out = self._run_lean(src_full)
        if rc == -1 and len(sh) > 1:
            mid = len(sh) // 2
            errs = self._compile_p1_shard(sh[:mid])
            errs.update(self._compile_p1_shard(sh[mid:]))
            return errs
        errs: dict[str, str] = {}
        if rc < 0:
            for aname in sp:
                errs[aname] = out[-1000:]
            return errs
        for m in re.finditer(r"Check\.lean:(\d+):\d+: error: (.*?)(?=\n\S+\.lean:\d+:\d+:|\Z)", out, re.S):
            ln = int(m.group(1))
            for aname, (a, b) in sp.items():
                if a <= ln < b:
                    errs.setdefault(aname, m.group(2).strip()[:1200])
        if rc != 0 and not any(aname in errs for aname in sp):
            for aname in sp:
                errs[aname] = out[-1000:] or "nonzero_exit"
        return errs

    def verify_batch(
        self,
        candidates: list[tuple[str, Node, Node, str]],
        try_global_first: bool = True,
    ) -> dict[str, LeanVerificationResult]:
        """Batch-verify candidates ``[(name, lhs, rhs, dom_tok), ...]`` in Lean 4.

        When ``try_global_first=True``, any candidate proposed for a narrower domain
        is checked globally first so laws are never under-claimed; global proposals
        are checked directly on ``<global>`` (no 3x blowup). Only candidates passing
        both Pass-1 compilation AND Pass-2 ``#print axioms`` audit are accepted.
        """
        if not candidates:
            return {}

        attempt_items: list[tuple[str, str, str, tuple[str, ...], str, str]] = []
        per_cand_attempts: dict[str, list[str]] = {}
        for orig_name, lhs, rhs, dom_tok in candidates:
            dom_order: list[str] = []
            if try_global_first and dom_tok != "<global>":
                dom_order.append("<global>")
            dom_order.append(dom_tok)
            seen_d: set[str] = set()
            dom_order = [d for d in dom_order if not (d in seen_d or seen_d.add(d))]
            per_cand_attempts[orig_name] = []
            for idx, dt in enumerate(dom_order):
                aname = f"{orig_name}__d{idx}"
                holds = DOMAIN_PROFILES[dt]
                src, desc = render_law_theorem(aname, lhs, rhs, holds)
                attempt_items.append((aname, orig_name, dt, holds, src, desc))
                per_cand_attempts[orig_name].append(aname)

        # Static audit every generated snippet BEFORE invoking Lean
        static_bad: dict[str, str] = {}
        valid_attempts = []
        for item in attempt_items:
            aname, _, _, _, src, _ = item
            ok_src, bad_reason = audit_lean_source(src)
            if not ok_src:
                static_bad[aname] = bad_reason
            else:
                valid_attempts.append(item)

        # Pass 1: parallel sharded Lean compilation with automatic timeout bisection
        shards = [valid_attempts[i:i + self.shard_size] for i in range(0, len(valid_attempts), self.shard_size)]
        p1_errors: dict[str, str] = {}
        if len(shards) <= 1 or self.workers <= 1:
            for sh in shards:
                p1_errors.update(self._compile_p1_shard(sh))
        else:
            with ThreadPoolExecutor(max_workers=min(self.workers, len(shards))) as ex:
                for err_map in ex.map(self._compile_p1_shard, shards):
                    p1_errors.update(err_map)

        # Pick the broadest Pass-1-surviving attempt per original candidate
        attempt_map = {item[0]: item for item in valid_attempts}
        best_survivors: list[tuple[str, str, tuple[str, ...], str, str]] = []
        # (orig_name, dom_tok, holds, clean_thm_src_with_orig_name, desc)
        prelim_failures: dict[str, LeanVerificationResult] = {}

        for orig_name, lhs, rhs, dom_tok in candidates:
            chosen = None
            last_err = ""
            for aname in per_cand_attempts[orig_name]:
                if aname in static_bad:
                    last_err = static_bad[aname]
                    continue
                if aname not in p1_errors and aname in attempt_map:
                    chosen = attempt_map[aname]
                    break
                last_err = p1_errors.get(aname, "unprovable")
            if chosen is None:
                holds = DOMAIN_PROFILES[dom_tok]
                src0, desc0 = render_law_theorem(orig_name, lhs, rhs, holds)
                prelim_failures[orig_name] = LeanVerificationResult(
                    name=orig_name,
                    status="timeout" if "TIMEOUT" in last_err else "unprovable",
                    accepted=False,
                    dom_tok=dom_tok,
                    holds=holds,
                    domain_desc=desc0,
                    source=src0,
                    source_sha256=hashlib.sha256(src0.encode()).hexdigest(),
                    reason="timeout" if "TIMEOUT" in last_err else "unprovable",
                    diagnostics=last_err[:1200],
                )
            else:
                _, _, win_dom, win_holds, _, win_desc = chosen
                final_src, final_desc = render_law_theorem(orig_name, lhs, rhs, win_holds)
                best_survivors.append((orig_name, win_dom, win_holds, final_src, final_desc))

        # Pass 2: mandatory clean re-compile + #print axioms audit on survivors ONLY
        results: dict[str, LeanVerificationResult] = dict(prelim_failures)
        p2_shards = [best_survivors[i:i + self.shard_size] for i in range(0, len(best_survivors), self.shard_size)]
        p2_sources: list[str] = []
        for sh in p2_shards:
            blocks = [src for _, _, _, src, _ in sh]
            audits = [f"#print axioms {nm}" for nm, _, _, _, _ in sh]
            p2_sources.append(VERIFIER_PREAMBLE + "\n".join(blocks) + "\n" + "\n".join(audits) + "\nend EML.ProposedLaws\n")

        for (rc, out), sh in zip(self._run_many(p2_sources), p2_shards):
            for orig_name, win_dom, win_holds, final_src, final_desc in sh:
                sha = hashlib.sha256(final_src.encode()).hexdigest()
                ok_src, bad_reason = audit_lean_source(final_src)
                if not ok_src:
                    results[orig_name] = LeanVerificationResult(
                        name=orig_name, status="rejected_sorry", accepted=False,
                        dom_tok=win_dom, holds=win_holds, domain_desc=final_desc,
                        source=final_src, source_sha256=sha, reason=bad_reason,
                    )
                    continue
                if rc != 0:
                    results[orig_name] = LeanVerificationResult(
                        name=orig_name, status="error", accepted=False,
                        dom_tok=win_dom, holds=win_holds, domain_desc=final_desc,
                        source=final_src, source_sha256=sha, reason="pass2_failed",
                        diagnostics=out[-1500:],
                    )
                    continue
                results[orig_name] = self._parse_axiom_audit(
                    orig_name, out, win_dom, win_holds, final_desc, final_src, sha,
                )
        return results

    def verify_written_module(self, out_path: Path, expected_names: list[str]) -> tuple[bool, dict[str, Any]]:
        """Compile emitted ``EML.ProposedLaws`` module with ``lake build`` and verify zero sorry/custom axioms."""
        out_path = Path(out_path)
        part_dir = out_path.with_suffix("")
        files = sorted(part_dir.glob("Part*.lean")) + [out_path]
        for fp in files:
            ok, reason = audit_lean_source(fp.read_text())
            if not ok:
                return False, {"error": f"Static audit failed on {fp.name}: {reason}"}
        mod = ".".join(out_path.with_suffix("").parts[-2:])  # EML.ProposedLaws
        proc = subprocess.run(
            [self.lake, "build", mod],
            cwd=self.project,
            capture_output=True,
            text=True,
            timeout=max(self.timeout, 300),
        )
        out = proc.stdout + proc.stderr
        if proc.returncode != 0 or ": error:" in out or "declaration uses 'sorry'" in out:
            return False, {"error": "lake build failed", "output": out[-2000:]}
        if not expected_names:
            return True, {"module": mod, "verified_theorems": 0, "axioms_clean": True}
        # Final sharded axiom audit across every emitted theorem name (fast in parallel)
        audit_shards = [expected_names[i:i + self.shard_size] for i in range(0, len(expected_names), self.shard_size)]
        audit_srcs = [
            f"import {mod}\n" + "\n".join(f"#print axioms {mod}.{nm}" for nm in sh) + "\n"
            for sh in audit_shards
        ]
        bad_ax: dict[str, list[str]] = {}
        for (rc, aout), sh in zip(self._run_many(audit_srcs), audit_shards):
            if rc != 0 or ": error:" in aout:
                return False, {"error": "module axiom audit failed", "output": aout[-2000:]}
            for nm in sh:
                m = re.search(rf"'{re.escape(mod)}\.{re.escape(nm)}' depends on axioms:\s*\[([^\]]*)\]", aout)
                no_ax = f"'{mod}.{nm}' does not depend on any axioms" in aout
                if not m and not no_ax:
                    bad_ax[nm] = ["missing_audit"]
                    continue
                axs = [a.strip() for a in m.group(1).split(",") if a.strip()] if m else []
                if not set(axs) <= ALLOWED_AXIOMS:
                    bad_ax[nm] = axs
        if bad_ax:
            return False, {"error": "disallowed axioms detected", "bad_axioms": bad_ax}
        return True, {"module": mod, "verified_theorems": len(expected_names), "axioms_clean": True}


# ------------------------------------------------------------------ Learned Proposer Model

PATH_VOCAB = 256  # 7-level rolling binary L/R Dewey ancestor path with sentinel bit


def law_structural_coords(inp: torch.Tensor, max_cap: int = 32) -> tuple[torch.Tensor, ...]:
    """Compute exact causal AST stack + Dewey path state ``(side, need, depth, role, size, path)``.

    Input sequence format: ``[BOS, DOM, lhs_toks..., '=', rhs_toks...]``.
    At step ``t`` (predicting target token ``t`` given ``inp[:, :t+1]``):
      * ``side``: 0 = predicting DOM, 1 = inside LHS, 2 = predicting '=', 3 = inside RHS, 4 = done/pad
      * ``need``: open parse-stack slots in ``[0, max_cap - 1]``
      * ``depth``: AST depth of current open slot in ``[0, max_cap - 1]``
      * ``role``: 0 = root, 1 = left child (exp), 2 = right child (-Log), 3 = non-tree/done
      * ``size``: internal E nodes emitted on current side in ``[0, max_cap - 1]``
      * ``path``: rolling binary L/R Dewey ancestor path code in ``[0, 255]`` (eliminates 1D shift OOD)
    """
    B, T = inp.shape
    arr = inp.detach().cpu().numpy()
    side = np.zeros((B, T), dtype=np.int64)
    need = np.zeros((B, T), dtype=np.int64)
    depth = np.zeros((B, T), dtype=np.int64)
    role = np.full((B, T), 3, dtype=np.int64)
    size = np.zeros((B, T), dtype=np.int64)
    path = np.zeros((B, T), dtype=np.int64)
    cap = max_cap - 1

    dom_set = set(DOM_IDS)
    leaf_set = set(LEAF_IDS_TUPLE)

    for b in range(B):
        cur_side = 0
        stack: list[tuple[int, int, int]] = []  # (depth, role, dewey_path)
        e_cnt = 0
        row = arr[b]
        for t in range(T):
            tok = int(row[t])
            if t == 0:
                cur_side = 0
                stack = []
                e_cnt = 0
            elif tok in dom_set:
                cur_side = 1
                stack = [(0, 0, 1)]
                e_cnt = 0
            elif tok == EQ_ID:
                cur_side = 3
                stack = [(0, 0, 1)]
                e_cnt = 0
            elif tok == E_ID:
                if stack:
                    d_cur, _, p_cur = stack.pop()
                    nd = min(d_cur + 1, cap)
                    lp = ((p_cur << 1) & (PATH_VOCAB - 1)) or 2
                    rp = (((p_cur << 1) | 1) & (PATH_VOCAB - 1)) or 3
                    stack.append((nd, 2, rp))  # right (-Log)
                    stack.append((nd, 1, lp))  # left (exp)
                    e_cnt = min(e_cnt + 1, cap)
            elif tok in leaf_set:
                if stack:
                    stack.pop()
                if not stack:
                    cur_side = 2 if cur_side == 1 else 4
            else:
                cur_side = 4
                stack = []

            side[b, t] = cur_side
            size[b, t] = e_cnt
            if stack:
                d_top, r_top, p_top = stack[-1]
                need[b, t] = min(len(stack), cap)
                depth[b, t] = d_top
                role[b, t] = r_top
                path[b, t] = p_top
            else:
                need[b, t] = 0
                depth[b, t] = 0
                role[b, t] = 3
                path[b, t] = 0

    dev = inp.device
    return (
        torch.from_numpy(side).to(dev),
        torch.from_numpy(need).to(dev),
        torch.from_numpy(depth).to(dev),
        torch.from_numpy(role).to(dev),
        torch.from_numpy(size).to(dev),
        torch.from_numpy(path).to(dev),
    )


class LawProposerModel(nn.Module):
    """Grammar + Dewey-path aware causal Transformer for proposing EML laws ``DOM lhs = rhs``."""

    def __init__(
        self,
        d: int = 128,
        layers: int = 3,
        heads: int = 4,
        max_len: int = 96,
        dropout: float = 0.05,
        struct_cap: int = 32,
    ):
        super().__init__()
        self.d = d
        self.layers = layers
        self.heads = heads
        self.max_len = max_len
        self.struct_cap = struct_cap

        self.tok_emb = nn.Embedding(len(VOCAB), d)
        self.pos_emb = nn.Embedding(max_len, d)
        self.side_emb = nn.Embedding(5, d)
        self.need_emb = nn.Embedding(struct_cap, d)
        self.depth_emb = nn.Embedding(struct_cap, d)
        self.role_emb = nn.Embedding(4, d)
        self.size_emb = nn.Embedding(struct_cap, d)
        self.path_emb = nn.Embedding(PATH_VOCAB, d)

        enc_layer = nn.TransformerEncoderLayer(
            d_model=d,
            nhead=heads,
            dim_feedforward=4 * d,
            dropout=dropout,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.body = nn.TransformerEncoder(enc_layer, layers, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, OUT_VOCAB)

    def forward(self, inp: torch.Tensor, coords: tuple[torch.Tensor, ...] | None = None) -> torch.Tensor:
        B, T = inp.shape
        if T > self.max_len:
            raise ValueError(f"Sequence length {T} exceeds max_len={self.max_len}")
        if coords is None:
            coords = law_structural_coords(inp, self.struct_cap)
        side, need, depth, role, size, path = coords
        pos = torch.arange(T, device=inp.device)[None, :]
        x = (
            self.tok_emb(inp)
            + self.pos_emb(pos)
            + self.side_emb(side)
            + self.need_emb(need)
            + self.depth_emb(depth)
            + self.role_emb(role)
            + self.size_emb(size)
            + self.path_emb(path)
        )
        mask = nn.Transformer.generate_square_subsequent_mask(T, device=inp.device)
        h = self.body(x, mask=mask, is_causal=True)
        return self.head(self.norm(h))


def pack_law_sequences(seqs: list[list[int]], max_len: int | None = None) -> tuple[torch.Tensor, torch.Tensor, tuple[torch.Tensor, ...]]:
    T = max_len or max(len(s) for s in seqs)
    inp = torch.full((len(seqs), T), PAD_ID, dtype=torch.long)
    tgt = torch.full((len(seqs), T), -100, dtype=torch.long)
    for k, s in enumerate(seqs):
        n = min(len(s), T)
        inp[k, 0] = BOS_ID
        if n > 1:
            inp[k, 1:n] = torch.as_tensor(s[:n - 1], dtype=torch.long)
        tgt[k, :n] = torch.as_tensor(s[:n], dtype=torch.long)
    coords = law_structural_coords(inp)
    return inp, tgt, coords


def build_training_corpus(
    book: LawBook,
    max_tree_size: int = 10,
    max_subst_per_rule: int = 18,
    max_comp_pairs: int = 600,
    seed: int = 42,
) -> tuple[list[list[int]], dict[str, int]]:
    """Build training context strictly from the law book + prefix tree grammar.

    Sources (all derived purely from the existing law book and EML tree grammar):
      1. Seed book rules (116 rules) + Lean-verified proposed rules (up-weighted).
      2. Exact syntactic symmetries: ``x <-> y`` variable swap and ``lhs <-> rhs`` swap.
      3. Grammar-instantiated variable substitutions of book rules (teaching how
         matched subtrees scale to sizes 7..max_tree_size in prefix order).
      4. 2-step syntactic rewrite compositions among book rules (teaching how
         multi-step identities arise without brute-force enumeration).
    """
    rng = random.Random(seed)
    seqs: list[list[int]] = []
    counts = Counter()

    def add_pair(lhs: Node, rhs: Node, dom_tok: str, tag: str, weight: int = 1) -> None:
        if lhs == rhs:
            return
        if internal_count(lhs) > max_tree_size or internal_count(rhs) > max_tree_size:
            return
        enc = encode_law(lhs, rhs, dom_tok)
        for _ in range(weight):
            seqs.append(enc)
        counts[tag] += 1

    # 1 & 2. Direct book entries + syntactic symmetries (up-weighting Lean-proved & newly accepted laws)
    for e in book.all_entries:
        is_verified = e.lean_status == "proved"
        is_new = e.origin != "seed_116"
        w = 8 if is_new else (4 if is_verified else 1)
        for a, b in ((e.lhs, e.rhs), (e.rhs, e.lhs)):
            add_pair(a, b, e.dom_tok, "book_new" if is_new else "book_seed", weight=w)
            sa, sb = swap_xy(a), swap_xy(b)
            if (sa, sb) != (a, b):
                add_pair(sa, sb, e.dom_tok, "book_sym", weight=max(1, w // 2))

    # 3. Grammar-derived variable instantiations of Lean-proved book rules
    small_trees = [t for t in enumerate_small_trees(max_size=2, leaves=(0, 1, 2)) if internal_count(t) >= 1]
    proved_rules = [e for e in book.all_entries if e.lean_status == "proved"]
    inst_candidates = proved_rules if proved_rules else list(book.all_entries)
    seen_inst: set[tuple[bytes, bytes]] = set()
    for e in inst_candidates:
        vset = sorted(_vars(e.lhs) | _vars(e.rhs))
        if not vset:
            continue
        made = 0
        cap_sub = max_subst_per_rule * (2 if e.origin != "seed_116" else 1)
        for _ in range(cap_sub * 4):
            if made >= cap_sub:
                break
            env: dict[int, Node] = {}
            chosen_v = rng.choice(vset) + 1  # Leaf id: 1='x', 2='y'
            env[chosen_v] = rng.choice(small_trees)
            if len(vset) > 1 and rng.random() < 0.4:
                other_v = rng.choice(vset) + 1
                env[other_v] = rng.choice(small_trees)
            nl = substitute(e.lhs, env)
            nr = substitute(e.rhs, env)
            if internal_count(nl) <= max_tree_size and internal_count(nr) <= max_tree_size:
                k = canonical_law_key(nl, nr)
                if k not in seen_inst:
                    seen_inst.add(k)
                    add_pair(nl, nr, e.dom_tok, "grammar_subst", weight=1)
                    if rng.random() < 0.5:
                        add_pair(nr, nl, e.dom_tok, "grammar_subst", weight=1)
                    made += 1

    # 4. Multi-step syntactic rewrite compositions among Lean-proved global book rules
    global_proved = [e for e in book.all_entries if e.dom_tok == "<global>" and e.lean_status == "proved"]
    global_rules = global_proved if global_proved else [e for e in book.all_entries if e.dom_tok == "<global>"]
    comp_made = 0
    seen_comp: set[tuple[bytes, bytes]] = set()
    rewrites: list[tuple[Node, Node]] = []
    for e in global_rules:
        for pl, pr in ((e.lhs, e.rhs), (e.rhs, e.lhs)):
            if not is_var(pl) and _vars(pr) <= _vars(pl):
                rewrites.append((pl, pr))

    if global_rules and rewrites:
        sib_pool = [Leaf(0), Leaf(1), Leaf(2)] + small_trees[:12]
        for _ in range(max_comp_pairs * 12):
            if comp_made >= max_comp_pairs:
                break
            e1 = rng.choice(global_rules)
            a, b = (e1.lhs, e1.rhs) if rng.random() < 0.5 else (e1.rhs, e1.lhs)
            # Optionally instantiate e1 or wrap in one EML context so a second rule can fire across the boundary
            r_mode = rng.random()
            if r_mode < 0.45:
                vset = sorted(_vars(a) | _vars(b))
                if vset:
                    env = {rng.choice(vset) + 1: rng.choice(small_trees)}
                    a, b = substitute(a, env), substitute(b, env)
            elif r_mode < 0.8:
                sib = rng.choice(sib_pool)
                if rng.random() < 0.5:
                    a, b = EML(a, sib), EML(b, sib)
                else:
                    a, b = EML(sib, a), EML(sib, b)
            if internal_count(a) > max_tree_size or internal_count(b) > max_tree_size:
                continue
            # Try a random rewrite (or two) on b to get a genuine multi-step composition a = c
            pat_l, pat_r = rng.choice(rewrites)
            opts: list[Node] = []
            _rewrite_subterms_by_pattern(b, pat_l, pat_r, opts, limit=6)
            if opts:
                c = rng.choice(opts)
                if a != c and internal_count(a) <= max_tree_size and internal_count(c) <= max_tree_size:
                    k = canonical_law_key(a, c)
                    if k not in seen_comp:
                        seen_comp.add(k)
                        add_pair(a, c, "<global>", "grammar_comp", weight=2)
                        comp_made += 1

    return seqs, dict(counts)


def train_proposer(
    model: LawProposerModel,
    seqs: list[list[int]],
    steps: int = 600,
    batch_size: int = 128,
    lr: float = 1.5e-3,
    seed: int = 0,
    log: Callable[[str], None] = print,
    log_every: int = 150,
) -> list[tuple[int, float]]:
    """Train ``LawProposerModel`` with AdamW + OneCycleLR on encoded law sequences."""
    dev = next(model.parameters()).device
    inp_all, tgt_all, coords_all = pack_law_sequences(seqs, max_len=min(model.max_len, max(len(s) for s in seqs)))
    M = len(seqs)
    torch.manual_seed(seed)
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=lr, total_steps=max(1, steps), pct_start=0.1 if steps >= 20 else 0.3,
    )
    hist: list[tuple[int, float]] = []
    running: list[float] = []
    model.train()
    is_cuda = dev.type == "cuda"
    # On AMD ROCm (e.g. RDNA1 gfx1012), emulated bf16/fp16 autocast is ~5x slower than fp32.
    use_amp = is_cuda and (getattr(torch.version, "hip", None) is None)
    for step in range(steps):
        idx = torch.randint(M, (min(batch_size, M),), generator=g)
        ib = inp_all[idx].to(dev, non_blocking=is_cuda)
        tb = tgt_all[idx].to(dev, non_blocking=is_cuda)
        cb = tuple(c[idx].to(dev, non_blocking=is_cuda) for c in coords_all)
        # Trim padding columns for speed
        valid_len = int((tb != -100).sum(dim=1).max().item())
        ib = ib[:, :valid_len]
        tb = tb[:, :valid_len]
        cb = tuple(c[:, :valid_len] for c in cb)
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=use_amp):
            logits = model(ib, coords=cb)
            loss = nn.functional.cross_entropy(
                logits.reshape(-1, OUT_VOCAB).float(), tb.reshape(-1), ignore_index=-100,
            )
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        running.append(float(loss.detach().item()))
        if step % log_every == 0 or step == steps - 1:
            mean_loss = float(np.mean(running))
            running.clear()
            hist.append((step, mean_loss))
            log(f"    proposer step {step:4d}/{steps}: loss={mean_loss:.4f}")
    model.eval()
    return hist


# ------------------------------------------------------------------ Constrained Sampling

@torch.no_grad()
def sample_laws(
    model: LawProposerModel,
    n_samples: int,
    min_lhs: int = 7,
    max_lhs: int = 9,
    min_rhs: int = 0,
    max_rhs: int = 9,
    dom_tok: str = "<global>",
    temp: float = 1.0,
    temp_rhs: float | None = None,
    top_p: float = 0.95,
    batch_size: int = 128,
    seed: int = 0,
    lhs_prompts: list[Node] | None = None,
) -> list[tuple[str, Node, Node, float]]:
    """Grammar-constrained sampling of valid candidate laws ``(dom_tok, lhs, rhs, logp)``.

    Enforces exact EML prefix tree grammar on both sides of ``=``:
      * If ``lhs_prompts`` is None, generates ``lhs`` freely with ``min_lhs <= |lhs| <= max_lhs``
        (at temperature ``temp``), forces ``=``, then generates ``rhs`` with
        ``min_rhs <= |rhs| <= max_rhs`` (at temperature ``temp_rhs`` for crisp algebraic matching).
      * If ``lhs_prompts`` is given, conditions on ``[BOS, dom_tok, lhs..., '=']`` and samples
        diverse grammar-valid ``rhs`` completions for each prompt (at ``temp_rhs``).
    """
    rhs_t = temp if temp_rhs is None else temp_rhs
    model.eval()
    dev = next(model.parameters()).device
    gen = torch.Generator(device=dev).manual_seed(seed)
    dom_id = TOK2ID[dom_tok]

    seen: set[tuple[int, ...]] = set()
    out: list[tuple[str, Node, Node, float]] = []

    if lhs_prompts is not None and len(lhs_prompts) > 0:
        # Prompted mode: complete `= rhs` for each LHS prompt
        per_prompt = max(1, (n_samples + len(lhs_prompts) - 1) // len(lhs_prompts))
        for p_idx, lhs_tree in enumerate(lhs_prompts):
            lhs_ids = [TOK2ID[t] for t in to_tokens(lhs_tree)]
            prefix = [BOS_ID, dom_id] + lhs_ids + [EQ_ID]
            max_rhs_steps = 2 * max_rhs + 1
            if len(prefix) + max_rhs_steps > model.max_len:
                continue
            B = min(batch_size, per_prompt * 2)
            # Run batches until we have per_prompt unique completions
            got = 0
            for attempt in range(3):
                if got >= per_prompt or len(out) >= n_samples:
                    break
                cur_B = min(B, max(8, (per_prompt - got) * 2))
                inp = torch.full((cur_B, len(prefix) + max_rhs_steps), PAD_ID, dtype=torch.long, device=dev)
                inp[:, :len(prefix)] = torch.tensor(prefix, dtype=torch.long, device=dev)[None, :]
                need = torch.ones(cur_B, dtype=torch.long, device=dev)
                size = torch.zeros(cur_B, dtype=torch.long, device=dev)
                done = torch.zeros(cur_B, dtype=torch.bool, device=dev)
                lps = torch.zeros(cur_B, dtype=torch.float64, device=dev)
                rhs_out = torch.full((cur_B, max_rhs_steps), PAD_ID, dtype=torch.long, device=dev)
                rhs_len = torch.zeros(cur_B, dtype=torch.long, device=dev)

                for step in range(max_rhs_steps):
                    if done.all():
                        break
                    pos = len(prefix) + step
                    logits = model(inp[:, :pos])[:, -1].float()
                    # Only tree tokens allowed inside RHS
                    mask = torch.full_like(logits, -float("inf"))
                    for tid in (E_ID,) + LEAF_IDS_TUPLE:
                        mask[:, tid] = logits[:, tid]
                    # Forbid E when size >= max_rhs
                    full = (size >= max_rhs) & ~done
                    if full.any():
                        mask[full, E_ID] = -float("inf")
                    # Force E when need == 1 and size < min_rhs
                    need_e = (need == 1) & (size < min_rhs) & ~full & ~done
                    if need_e.any():
                        for lid in LEAF_IDS_TUPLE:
                            mask[need_e, lid] = -float("inf")
                    # Finished rows get dummy distribution (ignored)
                    if done.any():
                        mask[done] = -float("inf")
                        mask[done, LEAF_IDS_TUPLE[0]] = 0.0

                    nxt, lp_step = _sample_from_logits(mask, rhs_t, top_p, gen)
                    act = ~done
                    lps[act] += lp_step[act]
                    rhs_out[act, step] = nxt[act]
                    rhs_len[act] = step + 1
                    if pos < inp.shape[1]:
                        inp[act, pos] = nxt[act]
                    is_e = nxt == E_ID
                    need[act] += torch.where(is_e[act], 1, -1)
                    size[act] += is_e[act].long()
                    done = done | (need == 0)

                rhs_cpu = rhs_out.cpu().numpy()
                len_cpu = rhs_len.cpu().numpy()
                lp_cpu = lps.cpu().numpy()
                for i in range(cur_B):
                    if not done[i]:
                        continue
                    rhs_seq = tuple(int(v) for v in rhs_cpu[i, :len_cpu[i]])
                    full_seq = (dom_id,) + tuple(lhs_ids) + (EQ_ID,) + rhs_seq
                    if full_seq in seen:
                        continue
                    seen.add(full_seq)
                    rhs_tree = from_tokens([VOCAB[v] for v in rhs_seq])
                    out.append((dom_tok, lhs_tree, rhs_tree, float(lp_cpu[i])))
                    got += 1
                    if got >= per_prompt or len(out) >= n_samples:
                        break
        return out

    # Unconditional mode: generate `[dom_tok, lhs..., '=', rhs...]`
    max_T = 1 + (2 * max_lhs + 1) + 1 + (2 * max_rhs + 1)
    max_T = min(max_T, model.max_len)
    draws = 0
    draw_limit = max(n_samples * 4, batch_size * 2)

    while len(out) < n_samples and draws < draw_limit:
        B = min(batch_size, draw_limit - draws)
        draws += B
        inp = torch.full((B, max_T + 1), PAD_ID, dtype=torch.long, device=dev)
        inp[:, 0] = BOS_ID
        inp[:, 1] = dom_id
        # Target sequence starts with dom_id at index 0
        seq_buf = torch.full((B, max_T), PAD_ID, dtype=torch.long, device=dev)
        seq_buf[:, 0] = dom_id
        seq_len = torch.ones(B, dtype=torch.long, device=dev)

        phase = torch.zeros(B, dtype=torch.long, device=dev)  # 0=LHS, 1=RHS
        need = torch.ones(B, dtype=torch.long, device=dev)
        size = torch.zeros(B, dtype=torch.long, device=dev)
        done = torch.zeros(B, dtype=torch.bool, device=dev)
        lps = torch.zeros(B, dtype=torch.float64, device=dev)

        for step in range(1, max_T):
            if done.all():
                break
            logits = model(inp[:, :step + 1])[:, -1].float()
            mask = torch.full_like(logits, -float("inf"))

            need_eq = (phase == 0) & (need == 0) & ~done
            active_tree = ~need_eq & ~done

            if need_eq.any():
                mask[need_eq, EQ_ID] = 0.0

            if active_tree.any():
                for tid in (E_ID,) + LEAF_IDS_TUPLE:
                    mask[active_tree, tid] = logits[active_tree, tid]
                cur_max = torch.where(phase == 0, max_lhs, max_rhs)
                cur_min = torch.where(phase == 0, min_lhs, min_rhs)
                rem_steps = max_T - 1 - step
                rem_for_side = torch.where(phase == 0, rem_steps - 2, rem_steps)
                no_room = (need + 1) > rem_for_side
                full = active_tree & ((size >= cur_max) | no_room)
                if full.any():
                    mask[full, E_ID] = -float("inf")
                need_e = active_tree & (need == 1) & (size < cur_min) & ~full
                if need_e.any():
                    for lid in LEAF_IDS_TUPLE:
                        mask[need_e, lid] = -float("inf")

            if done.any():
                mask[done, LEAF_IDS_TUPLE[0]] = 0.0

            step_temp = torch.where(phase == 0, float(temp), float(rhs_t))[:, None]
            nxt, lp_step = _sample_from_logits(mask, step_temp, top_p, gen)
            act = ~done
            lps[act] += lp_step[act]
            seq_buf[act, step] = nxt[act]
            seq_len[act] = step + 1
            if step + 1 < inp.shape[1]:
                inp[act, step + 1] = nxt[act]

            is_eq = act & (nxt == EQ_ID)
            if is_eq.any():
                phase[is_eq] = 1
                need[is_eq] = 1
                size[is_eq] = 0
            tree_act = act & (nxt != EQ_ID)
            if tree_act.any():
                is_e = nxt == E_ID
                need[tree_act] += torch.where(is_e[tree_act], 1, -1)
                size[tree_act] += is_e[tree_act].long()
            done = done | ((phase == 1) & (need == 0))

        buf_cpu = seq_buf.cpu().numpy()
        len_cpu = seq_len.cpu().numpy()
        lp_cpu = lps.cpu().numpy()
        for i in range(B):
            if not done[i]:
                continue
            tup = tuple(int(v) for v in buf_cpu[i, :len_cpu[i]])
            if tup in seen:
                continue
            seen.add(tup)
            try:
                d_tok, lhs_t, rhs_t_node = decode_law(tup)
            except ValueError:
                continue
            out.append((d_tok, lhs_t, rhs_t_node, float(lp_cpu[i])))
            if len(out) >= n_samples:
                break

    return out


@torch.no_grad()
def beam_search_rhs(
    model: LawProposerModel,
    lhs_prompts: list[Node],
    beam_width: int = 4,
    max_rhs: int = 10,
    dom_tok: str = "<global>",
) -> list[tuple[str, Node, Node, float]]:
    """Deterministic grammar-constrained beam search for top-K ``rhs`` completions per LHS prompt."""
    model.eval()
    dev = next(model.parameters()).device
    dom_id = TOK2ID[dom_tok]
    tree_ids = (E_ID,) + LEAF_IDS_TUPLE
    out: list[tuple[str, Node, Node, float]] = []

    for lhs_tree in lhs_prompts:
        lhs_ids = [TOK2ID[t] for t in to_tokens(lhs_tree)]
        prefix = [BOS_ID, dom_id] + lhs_ids + [EQ_ID]
        max_steps = 2 * max_rhs + 1
        if len(prefix) + max_steps > model.max_len:
            continue
        # Beam state: (logp, seq_tokens_rhs, need, size)
        beams: list[tuple[float, list[int], int, int]] = [(0.0, [], 1, 0)]
        completed: list[tuple[float, list[int]]] = []

        for step in range(max_steps):
            if not beams:
                break
            B = len(beams)
            cur_len = len(prefix) + step
            inp = torch.empty((B, cur_len), dtype=torch.long, device=dev)
            for i, (_, rseq, _, _) in enumerate(beams):
                inp[i, :len(prefix)] = torch.tensor(prefix, dtype=torch.long, device=dev)
                if rseq:
                    inp[i, len(prefix):] = torch.tensor(rseq, dtype=torch.long, device=dev)
            logits = model(inp)[:, -1].float()
            nxt_beams: list[tuple[float, list[int], int, int]] = []
            for i, (lp, rseq, need, sz) in enumerate(beams):
                row = torch.full((OUT_VOCAB,), -float("inf"), device=dev)
                for tid in tree_ids:
                    if tid == E_ID and sz >= max_rhs:
                        continue
                    row[tid] = logits[i, tid]
                lps = torch.log_softmax(row, dim=-1)
                for tid in tree_ids:
                    if tid == E_ID and sz >= max_rhs:
                        continue
                    new_lp = lp + float(lps[tid].item())
                    new_need = need + (1 if tid == E_ID else -1)
                    new_sz = sz + (1 if tid == E_ID else 0)
                    new_seq = rseq + [tid]
                    if new_need == 0:
                        completed.append((new_lp, new_seq))
                    else:
                        nxt_beams.append((new_lp, new_seq, new_need, new_sz))
            nxt_beams.sort(key=lambda x: -x[0])
            beams = nxt_beams[:beam_width]

        completed.sort(key=lambda x: -x[0])
        seen_r: set[tuple[int, ...]] = set()
        for lp, rseq in completed:
            rtup = tuple(rseq)
            if rtup in seen_r:
                continue
            seen_r.add(rtup)
            rhs_tree = from_tokens([VOCAB[v] for v in rseq])
            out.append((dom_tok, lhs_tree, rhs_tree, lp))
            if len(seen_r) >= beam_width:
                break
    return out


def _sample_from_logits(
    masked_logits: torch.Tensor,
    temp: float | torch.Tensor,
    top_p: float,
    gen: torch.Generator,
) -> tuple[torch.Tensor, torch.Tensor]:
    logp = torch.log_softmax(masked_logits, dim=-1)
    if isinstance(temp, torch.Tensor):
        scaled = masked_logits / temp.clamp_min(1e-4)
    else:
        scaled = masked_logits / max(temp, 1e-4)
    probs = torch.softmax(scaled, dim=-1)
    if 0.0 < top_p < 1.0:
        sorted_p, sorted_idx = torch.sort(probs, descending=True, dim=-1)
        cum = torch.cumsum(sorted_p, dim=-1)
        drop = (cum - sorted_p) > top_p
        drop[:, 0] = False
        sorted_p = torch.where(drop, torch.zeros_like(sorted_p), sorted_p)
        sorted_p = sorted_p / sorted_p.sum(dim=-1, keepdim=True).clamp_min(1e-12)
        pick = torch.multinomial(sorted_p, 1, generator=gen)
        nxt = sorted_idx.gather(1, pick).squeeze(1)
    else:
        nxt = torch.multinomial(probs, 1, generator=gen).squeeze(1)
    chosen_lp = logp.gather(1, nxt[:, None]).squeeze(1).double()
    return nxt, chosen_lp


def build_lhs_prompts(
    book: LawBook,
    min_size: int = 7,
    max_size: int = 10,
    n_prompts: int = 64,
    seed: int = 0,
) -> list[Node]:
    """Generate diverse higher-size LHS prompt trees (sizes ``min_size..max_size``)
    by growing/composing motifs purely from the existing law book and tree grammar.

    These are ONLY prompts fed to the learned proposer (never assumed equal to anything);
    the learned model must hypothesize the matching ``rhs``, and Lean 4 is the sole judge.
    """
    rng = random.Random(seed)
    small = [t for t in enumerate_small_trees(max_size=2, leaves=(0, 1, 2)) if internal_count(t) >= 1]
    proved_entries = [e for e in book.all_entries if e.lean_status == "proved"]
    source_entries = proved_entries if proved_entries else book.all_entries
    base_trees = [e.lhs for e in source_entries] + [e.rhs for e in source_entries if internal_count(e.rhs) >= 3]
    seen: set[bytes] = set()
    prompts: list[Node] = []

    def try_add(t: Node) -> None:
        sz = internal_count(t)
        if min_size <= sz <= max_size:
            b = serialize(t)
            if b not in seen:
                seen.add(b)
                prompts.append(t)

    # 1. Variable substitution of book LHS/RHS trees with small grammar trees
    for _ in range(n_prompts * 12):
        if len(prompts) >= n_prompts:
            break
        base = rng.choice(base_trees)
        mode = rng.random()
        if mode < 0.55:
            # Substitute x and/or y with small grammar trees
            env: dict[int, Node] = {}
            if rng.random() < 0.7:
                env[1] = rng.choice(small)
            if rng.random() < 0.7 or not env:
                env[2] = rng.choice(small)
            cand = substitute(base, env)
        elif mode < 0.85:
            # Wrap with a single EML layer and a small grammar sibling
            sib = rng.choice([Leaf(0), Leaf(1), Leaf(2)] + small)
            cand = EML(base, sib) if rng.random() < 0.5 else EML(sib, base)
        else:
            # Deeply nest inside the EML exp(L(.)) / log-cancellation motif from the book
            other = rng.choice(base_trees)
            cand = substitute(base, {1: other}) if internal_count(base) + internal_count(other) <= max_size + 2 else EML(base, Leaf(0))
        try_add(cand)

    return prompts[:n_prompts]


# ------------------------------------------------------------------ Lean Module Writer

PROPOSED_PART_HEADER = """import EML.Laws.Basic

/-! Learned-proposer laws formally verified by Lean 4 (complete kernel proofs, standard axioms only).
Generated by `eml/law_proposer.py`. -/

set_option maxRecDepth 10000
set_option maxHeartbeats 200000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.ProposedLaws

open EML
open EML.Laws

"""

PROPOSED_INDEX_DOC = """/-! Learned-proposer EML law book extension (`EML.ProposedLaws`).

Every theorem in this module was hypothesized by the learned neural proposer
(`eml/law_proposer.py`) and formally accepted by the Lean 4 kernel with complete
proofs and standard axioms `{propext, Classical.choice, Quot.sound}` only. -/
"""


def write_proposed_lean_module(entries: list[LawEntry], out_path: Path, shard_size: int = 30) -> list[Path]:
    """Write Lean-verified proposed laws to ``lean/EML/ProposedLaws.lean`` + ``PartNN.lean``."""
    out_path = Path(out_path)
    part_dir = out_path.with_suffix("")
    part_dir.mkdir(parents=True, exist_ok=True)
    for old in part_dir.glob("Part*.lean"):
        old.unlink()

    # Final safety guard: never write any theorem that isn't proved or fails static sorry check
    safe_theorems: list[str] = []
    for e in entries:
        if e.lean_status != "proved" or not e.lean_source:
            raise ValueError(f"Refusing to emit unverified entry {e.name!r}")
        ok, reason = audit_lean_source(e.lean_source)
        if not ok:
            raise ValueError(f"Refusing to emit entry {e.name!r}: {reason}")
        safe_theorems.append(e.lean_source)

    mod = ".".join(out_path.with_suffix("").parts[-2:])  # EML.ProposedLaws
    written: list[Path] = []
    imports: list[str] = []
    for k in range(0, len(safe_theorems), shard_size):
        chunk = safe_theorems[k:k + shard_size]
        idx = k // shard_size
        part_path = part_dir / f"Part{idx:02d}.lean"
        part_path.write_text(PROPOSED_PART_HEADER + "\n".join(chunk) + "\nend EML.ProposedLaws\n")
        written.append(part_path)
        imports.append(f"import {mod}.Part{idx:02d}")

    if not imports:
        out_path.write_text("import EML.Laws.Basic\n\n" + PROPOSED_INDEX_DOC)
    else:
        out_path.write_text("\n".join(imports) + "\n\n" + PROPOSED_INDEX_DOC)
    written.append(out_path)
    return written


# ------------------------------------------------------------------ End-to-End Tight Loop

@dataclass
class ProposerLoopConfig:
    rounds: int = 3
    init_steps: int = 500
    retrain_steps: int = 250
    batch_size: int = 64
    lr: float = 2e-3
    retrain_lr: float = 1e-3
    d_model: int = 128
    layers: int = 3
    heads: int = 4
    max_len: int = 96
    uncond_samples_per_round: int = 160
    prompted_samples_per_round: int = 160
    n_prompts_per_round: int = 45
    beam_width: int = 4
    max_lean_per_round: int = 140
    min_lhs: int = 7
    max_lhs: int = 10
    max_rhs: int = 10
    temp: float = 1.0
    temp_rhs: float = 0.65
    top_p: float = 0.95
    lean_workers: int = 8
    lean_shard: int = 20
    lean_timeout: int = 120
    device: str = "auto"
    seed: int = 42


def resolve_device(device: str = "auto") -> torch.device:
    if device == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(device)


def dump_candidates_jsonl(candidates: list[tuple[str, Node, Node, str]], path: Path) -> int:
    """Serialize proposed candidate laws ``(name, lhs, rhs, dom_tok)`` to JSONL for decoupled Lean verification."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for name, lhs, rhs, dom_tok in candidates:
            f.write(json.dumps({
                "name": name,
                "lhs": pretty(lhs),
                "rhs": pretty(rhs),
                "lhs_hex": serialize(lhs).hex(),
                "rhs_hex": serialize(rhs).hex(),
                "dom_tok": dom_tok,
                "size": internal_count(lhs),
                "rhs_size": internal_count(rhs),
            }) + "\n")
    return len(candidates)


def load_candidates_jsonl(path: Path) -> list[tuple[str, Node, Node, str]]:
    """Load candidate laws from JSONL produced by a GPU proposer pod."""
    out: list[tuple[str, Node, Node, str]] = []
    for ln in Path(path).read_text().splitlines():
        ln = ln.strip()
        if not ln:
            continue
        rec = json.loads(ln)
        lhs = deserialize(bytes.fromhex(rec["lhs_hex"]))
        rhs = deserialize(bytes.fromhex(rec["rhs_hex"]))
        out.append((rec["name"], lhs, rhs, rec.get("dom_tok", "<global>")))
    return out


def run_proposer_loop(
    book: LawBook,
    verifier: LeanLawVerifier,
    config: ProposerLoopConfig,
    log: Callable[[str], None] = print,
) -> tuple[LawProposerModel, dict[str, Any]]:
    """Run the tight ``propose -> syntactic novelty -> Lean 4 verify -> retrain`` loop.

    Lean 4 is the SOLE arbiter of truth: only candidates accepted by ``verifier``
    (zero sorry, standard axioms only) enter ``book`` and feed into subsequent rounds.
    """
    t0 = time.time()
    dev = resolve_device(config.device)
    torch.manual_seed(config.seed)
    model = LawProposerModel(
        d=config.d_model,
        layers=config.layers,
        heads=config.heads,
        max_len=config.max_len,
    ).to(dev)
    param_count = sum(p.numel() for p in model.parameters())
    log(f"LawProposerModel initialized on {dev}: {param_count:,} params (d={config.d_model}, L={config.layers}, H={config.heads})")

    round_reports: list[dict[str, Any]] = []
    next_id = 0

    for rnd in range(config.rounds):
        tr0 = time.time()
        seqs, corpus_counts = build_training_corpus(
            book,
            max_tree_size=max(config.max_lhs, config.max_rhs),
            seed=config.seed + rnd * 101,
        )
        steps = config.init_steps if rnd == 0 else config.retrain_steps
        lr = config.lr if rnd == 0 else config.retrain_lr
        log(f"\n=== Round {rnd}: training on {len(seqs):,} law sequences ({corpus_counts}) for {steps} steps ===")
        loss_hist = train_proposer(
            model,
            seqs,
            steps=steps,
            batch_size=config.batch_size,
            lr=lr,
            seed=config.seed + rnd,
            log=log,
            log_every=max(50, steps // 4),
        )

        # Target sizes expand gently across rounds to push further past brute-force
        round_max_lhs = min(config.max_lhs, config.min_lhs + rnd + 1)
        round_max_rhs = min(config.max_rhs, round_max_lhs)

        uncond_proposals: list[tuple[str, Node, Node, float]] = []
        prompted_proposals: list[tuple[str, Node, Node, float]] = []

        # (a) Unconditional sampling across global + real-line domains (diverse LHS, crisp RHS)
        n_glob = int(config.uncond_samples_per_round * 0.75)
        n_real = config.uncond_samples_per_round - n_glob
        if n_glob > 0:
            uncond_proposals.extend(sample_laws(
                model, n_glob, min_lhs=config.min_lhs, max_lhs=round_max_lhs,
                min_rhs=0, max_rhs=round_max_rhs, dom_tok="<global>",
                temp=config.temp, temp_rhs=config.temp_rhs, top_p=config.top_p,
                seed=config.seed + rnd * 31 + 1,
            ))
        if n_real > 0:
            uncond_proposals.extend(sample_laws(
                model, n_real, min_lhs=config.min_lhs, max_lhs=round_max_lhs,
                min_rhs=0, max_rhs=round_max_rhs, dom_tok="<real>",
                temp=config.temp, temp_rhs=config.temp_rhs, top_p=config.top_p,
                seed=config.seed + rnd * 31 + 2,
            ))

        # (b) LHS-prompted sampling + deterministic beam search at sizes beyond brute-force
        if config.n_prompts_per_round > 0:
            prompts = build_lhs_prompts(
                book,
                min_size=config.min_lhs,
                max_size=round_max_lhs,
                n_prompts=config.n_prompts_per_round,
                seed=config.seed + rnd * 31 + 3,
            )
            if prompts:
                if config.beam_width > 0:
                    prompted_proposals.extend(beam_search_rhs(
                        model, prompts, beam_width=config.beam_width,
                        max_rhs=round_max_rhs, dom_tok="<global>",
                    ))
                if config.prompted_samples_per_round > 0:
                    prompted_proposals.extend(sample_laws(
                        model, config.prompted_samples_per_round,
                        min_lhs=config.min_lhs, max_lhs=round_max_lhs,
                        min_rhs=0, max_rhs=round_max_rhs, dom_tok="<global>",
                        temp=config.temp, temp_rhs=config.temp_rhs, top_p=config.top_p,
                        seed=config.seed + rnd * 31 + 4,
                        lhs_prompts=prompts,
                    ))

        # Length-normalize scores so short RHS guesses never starve deep balanced laws,
        # and interleave unconditional + prompted streams so both reach Lean 4.
        def _norm_score_full(item: tuple[str, Node, Node, float]) -> float:
            _, l, r, lp = item
            toks = (2 * internal_count(l) + 1) + 1 + (2 * internal_count(r) + 1)
            return lp / max(1, toks)

        def _norm_score_rhs(item: tuple[str, Node, Node, float]) -> float:
            _, _, r, lp = item
            toks = 2 * internal_count(r) + 1
            return lp / max(1, toks)

        uncond_proposals.sort(key=_norm_score_full, reverse=True)
        prompted_proposals.sort(key=_norm_score_rhs, reverse=True)

        # Interleave 60% unconditional / 40% prompted (overflowing cleanly if one runs out)
        raw_proposals: list[tuple[str, Node, Node, float]] = []
        iu, ip = 0, 0
        while iu < len(uncond_proposals) or ip < len(prompted_proposals):
            for _ in range(3):
                if iu < len(uncond_proposals):
                    raw_proposals.append(uncond_proposals[iu])
                    iu += 1
            for _ in range(2):
                if ip < len(prompted_proposals):
                    raw_proposals.append(prompted_proposals[ip])
                    ip += 1

        rej_counts: Counter = Counter()
        batch_seen: set[tuple[bytes, bytes]] = set()
        to_verify: list[tuple[str, Node, Node, str]] = []
        cand_meta: dict[str, tuple[Node, Node, str, float]] = {}

        for dom_tok, lhs, rhs, lp in raw_proposals:
            if max(internal_count(lhs), internal_count(rhs)) < config.min_lhs:
                rej_counts["below_min_size"] += 1
                continue
            # Ensure lhs >= rhs size convention for law book
            if internal_count(rhs) > internal_count(lhs):
                lhs, rhs = rhs, lhs
            key = canonical_law_key(lhs, rhs)
            if key in batch_seen:
                rej_counts["batch_duplicate"] += 1
                continue
            reason = book.novelty_rejection_reason(lhs, rhs)
            if reason is not None:
                rej_counts[reason] += 1
                continue
            batch_seen.add(key)
            cname = f"proposed_law_{next_id}"
            next_id += 1
            to_verify.append((cname, lhs, rhs, dom_tok))
            cand_meta[cname] = (lhs, rhs, dom_tok, lp)
            if len(to_verify) >= config.max_lean_per_round:
                break

        log(
            f"  Round {rnd} proposed {len(raw_proposals)} raw -> {len(to_verify)} syntactically novel "
            f"(filtered: {dict(rej_counts)}) -> piping all {len(to_verify)} to Lean 4..."
        )

        # Sole arbiter of truth: Lean 4 kernel verification
        t_lean = time.time()
        verdicts = verifier.verify_batch(to_verify, try_global_first=True)
        lean_secs = time.time() - t_lean

        lean_status_counts: Counter = Counter()
        accepted_this_round: list[LawEntry] = []
        for cname, lhs, rhs, _ in to_verify:
            vres = verdicts[cname]
            lean_status_counts[vres.status] += 1
            if vres.accepted:
                entry = LawEntry(
                    name=f"proposed_law_{len(book.proposed_entries)}",
                    lhs=lhs,
                    rhs=rhs,
                    holds=vres.holds,
                    dom_tok=vres.dom_tok,
                    origin="learned_proposer",
                    round_found=rnd,
                )
                # Re-render theorem with sequential final name and verify clean name match
                final_src, _ = render_law_theorem(entry.name, lhs, rhs, vres.holds)
                # Update verification receipt with final name source (same proof body)
                final_vres = LeanVerificationResult(
                    name=entry.name,
                    status=vres.status,
                    accepted=vres.accepted,
                    dom_tok=vres.dom_tok,
                    holds=vres.holds,
                    domain_desc=vres.domain_desc,
                    axioms=vres.axioms,
                    source=final_src,
                    source_sha256=hashlib.sha256(final_src.encode()).hexdigest(),
                )
                if book.add_verified_law(entry, final_vres):
                    accepted_this_round.append(entry)

        size_dist = Counter(e.size for e in accepted_this_round)
        log(
            f"  Round {rnd} Lean 4 results ({lean_secs:.1f}s): {dict(lean_status_counts)} | "
            f"ACCEPTED {len(accepted_this_round)} new laws (sizes={dict(size_dist)}, "
            f"book total={len(book.all_entries)})"
        )
        for e in accepted_this_round[:5]:
            log(f"    + {e.name} [{e.dom_tok}] ({e.size},{e.rhs_size}): {pretty(e.lhs)} = {pretty(e.rhs)}")

        round_reports.append({
            "round": rnd,
            "train_sequences": len(seqs),
            "corpus_breakdown": corpus_counts,
            "final_loss": round(loss_hist[-1][1], 4) if loss_hist else None,
            "raw_proposals": len(raw_proposals),
            "syntactic_filter_rejections": dict(rej_counts),
            "lean_checked": len(to_verify),
            "lean_verdicts": dict(lean_status_counts),
            "lean_accepted": len(accepted_this_round),
            "accepted_sizes": dict(size_dist),
            "lean_seconds": round(lean_secs, 2),
            "round_seconds": round(time.time() - tr0, 2),
            "book_total_after_round": len(book.all_entries),
        })

    summary = {
        "model_params": param_count,
        "seed_book_rules": len(book.seed_entries),
        "new_lean_accepted_laws": len(book.proposed_entries),
        "total_book_rules": len(book.all_entries),
        "accepted_by_lhs_size": dict(sorted(Counter(e.size for e in book.proposed_entries).items())),
        "accepted_by_domain": dict(Counter(e.dom_tok for e in book.proposed_entries)),
        "rounds": round_reports,
        "total_seconds": round(time.time() - t0, 2),
    }
    return model, summary
