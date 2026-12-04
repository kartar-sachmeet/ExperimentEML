"""Structural proof plans with explicit intermediate-value obligations.

Plans suggest facts and emit proof scripts; only successful Lean checks certify
them. No numerical probe or inferred floating-point sign is used here.
"""
from __future__ import annotations

from dataclasses import dataclass

from eml.canonical import serialize
from eml.tree import EML, Leaf, Node


@dataclass(frozen=True)
class Expr:
    op: str
    args: tuple["Expr", ...] = ()
    index: int = 0

    def lean(self) -> str:
        if self.op == "one":
            return "(1 : ℂ)"
        if self.op == "var":
            return f"(env {self.index})"
        if self.op in {"log", "exp"}:
            return f"(Complex.{self.op} {self.args[0].lean()})"
        return f"(eml {self.args[0].lean()} {self.args[1].lean()})"


def _one(tree: Node) -> bool:
    return isinstance(tree, Leaf) and tree.id == 0


def log_argument(tree: Node) -> Node | None:
    """Recognize the entire log template with an arbitrary subtree argument."""
    if not (isinstance(tree, EML) and _one(tree.left)):
        return None
    right = tree.right
    if not (isinstance(right, EML) and _one(right.right)):
        return None
    middle = right.left
    if isinstance(middle, EML) and _one(middle.left):
        return middle.right
    return None


@dataclass(frozen=True)
class PlannedNode:
    tree: Node
    kind: str
    children: tuple[int, ...]
    expression: Expr


class ProofPlan:
    def __init__(self, trees: list[Node], domain: str):
        self.domain = domain
        self.nodes: list[PlannedNode] = []
        self.seen: dict[bytes, int] = {}
        self.obligations: list[dict] = []
        self.fact_cache: dict[tuple[Expr, str], str | None] = {}
        self.roots = [self._visit(t) for t in trees]

    def _visit(self, tree: Node) -> int:
        key = serialize(tree)
        if key in self.seen:
            return self.seen[key]
        arg = log_argument(tree)
        if isinstance(tree, Leaf):
            if tree.id > 3:
                raise ValueError("Structural markers have no mathematical semantics")
            kind, children = "leaf", ()
            expr = Expr("one") if tree.id == 0 else Expr("var", index=tree.id - 1)
        elif arg is not None:
            child = self._visit(arg)
            kind, children = "log", (child,)
            expr = Expr("log", (self.nodes[child].expression,))
        elif _one(tree.right):
            child = self._visit(tree.left)
            kind, children = "exp", (child,)
            expr = Expr("exp", (self.nodes[child].expression,))
        else:
            children = (self._visit(tree.left), self._visit(tree.right))
            kind = "eml"
            expr = Expr("eml", tuple(self.nodes[c].expression for c in children))
        index = len(self.nodes)
        self.nodes.append(PlannedNode(tree, kind, children, expr))
        self.seen[key] = index
        return index

    def domain_fact(self, expr: Expr, kind: str) -> str | None:
        key = (expr, kind)
        if key not in self.fact_cache:
            self.fact_cache[key] = self._domain_fact(expr, kind)
        return self.fact_cache[key]

    def _domain_fact(self, expr: Expr, kind: str) -> str | None:
        """Compose generic domain lemmas over symbolic intermediate values.

        Each result is a Lean proof term, not an assumed numeric classification.
        Recursion always moves to a smaller expression or a stronger fact kind.
        """
        def apply(lemma: str, child: Expr, required: str) -> str | None:
            fact = self.domain_fact(child, required)
            return f"{lemma} ({fact})" if fact else None

        if expr.op == "one":
            if kind == "real":
                return "by simp [RealValue]"
            if kind == "positive":
                return "by constructor <;> simp"
        if expr.op == "var" and expr.index == 0:
            if kind == "real":
                if self.domain == "x_real":
                    return "hdomain"
                if self.domain in {"x_positive", "x_gt_one", "x_gt_e"}:
                    return "hdomain.1"
            if kind == "positive":
                return {"x_positive": "hdomain",
                        "x_gt_one": "positiveReal_of_realGtOne hdomain",
                        "x_gt_e": "positiveReal_of_realGtExpOne hdomain"}.get(self.domain)
            if kind == "gt_one":
                return {"x_gt_one": "hdomain",
                        "x_gt_e": "realGtOne_of_realGtExpOne hdomain"}.get(self.domain)
            if kind == "gt_e" and self.domain == "x_gt_e":
                return "hdomain"
        if expr.op == "exp":
            lemma, required = {"real": (None, "positive"),
                "positive": ("positiveReal_exp_of_real", "real"),
                "gt_one": ("realGtOne_exp_of_positiveReal", "positive"),
                "gt_e": ("realGtExpOne_exp_of_realGtOne", "gt_one")}.get(kind, (None, ""))
            if kind == "real":
                positive = self.domain_fact(expr, "positive")
                return f"({positive}).1" if positive else None
            return apply(lemma, expr.args[0], required) if lemma else None
        if expr.op == "log":
            lemma, required = {"real": ("real_log_of_positiveReal", "positive"),
                "positive": ("positiveReal_log_of_realGtOne", "gt_one"),
                "gt_one": ("realGtOne_log_of_realGtExpOne", "gt_e")}.get(kind, (None, ""))
            return apply(lemma, expr.args[0], required) if lemma else None
        if expr.op == "eml" and kind == "real":
            left = self.domain_fact(expr.args[0], "real")
            right = self.domain_fact(expr.args[1], "positive")
            if left and right:
                return f"real_eml_of_real_of_positive ({left}) ({right})"
        return None

    def cut_fact(self, expr: Expr) -> tuple[str | None, str]:
        """Return a checked-lemma application, or an unresolved obligation."""
        if expr.op == "var" and self.domain == "off_cut":
            return f"hdomain ({expr.index} : Fin 3)", "input off-cut assumption"
        positive = self.domain_fact(expr, "positive")
        if positive:
            return f"offCut_of_positiveReal ({positive})", "positive real intermediate, by reusable domain lemmas"
        if expr.op == "exp":
            arg = expr.args[0]
            if arg.op == "var" and self.domain == "principal_strip":
                i = arg.index
                return (f"by refine ⟨Complex.exp_ne_zero _, ?_⟩; "
                        f"rw [Complex.log_exp (hdomain {i}).1 (hdomain {i}).2.le]; "
                        f"exact (hdomain {i}).2"), "input principal-strip assumption"
        return None, f"No rule currently establishes OffCut {expr.lean()} under {self.domain}"

    def nonzero_fact(self, expr: Expr) -> str | None:
        if expr.op == "one":
            return "by simp"
        if expr.op == "exp":
            return "Complex.exp_ne_zero _"
        cut, _ = self.cut_fact(expr)
        return f"({cut}).1" if cut else None

    def roundtrip_rules(self) -> list[str]:
        """Checked exp/log cancellation rules for every known real intermediate."""
        rules = []
        for node in self.nodes:
            if node.expression.op == "exp":
                real = self.domain_fact(node.expression.args[0], "real")
                if real:
                    rules.append(f"log_exp_of_real (z := {node.expression.args[0].lean()}) ({real})")
        return list(dict.fromkeys(rules))

    def emit(self) -> tuple[str, list[str]]:
        """Emit one reusable local certificate per distinct semantic subtree."""
        self.obligations = []
        lines: list[str] = []
        nonzero_facts: list[str] = []
        for i, node in enumerate(self.nodes):
            name, cert = f"subtree_{i}", f"cert_{i}"
            expr = node.expression.lean()
            if node.kind == "leaf":
                tree = "Tree.one" if _one(node.tree) else f"(Tree.var {node.tree.id - 1})"
            elif node.kind == "log":
                tree = f"logTree subtree_{node.children[0]}"
            elif node.kind == "exp":
                tree = f"Tree.eml subtree_{node.children[0]} Tree.one"
            else:
                tree = f"Tree.eml subtree_{node.children[0]} subtree_{node.children[1]}"
            lines.append(f"  let {name} : Tree := {tree}")
            if node.kind == "log":
                child = node.children[0]
                argument = self.nodes[child].expression
                fact, reason = self.cut_fact(argument)
                condition = f"OffCut {argument.lean()}"
                self.obligations.append({"condition": condition,
                    "subtree_hex": serialize(self.nodes[child].tree).hex(),
                    "status": "available_fact" if fact else "unresolved", "reason": reason})
                if fact is None:
                    fact = "by simp [OffCut, *]"
                lines.append(f"  have cut_{i} : {condition} := {fact}")
                nonzero_facts.append(f"cut_{i}.1")
                lines.extend([
                    f"  have tree_cut_{i} : OffCut (subtree_{child}.eval env) := by",
                    f"    rw [cert_{child}.2]",
                    f"    exact cut_{i}",
                    f"  have {cert} : {name}.Defined env ∧ {name}.eval env = {expr} := by",
                    "    constructor",
                    f"    · exact defined_logTree_of_offCut subtree_{child} env cert_{child}.1 tree_cut_{i}",
                    f"    · exact (logTree_eval subtree_{child} env tree_cut_{i}).trans",
                    f"        (congrArg Complex.log cert_{child}.2)",
                ])
            elif node.kind == "leaf":
                lines.extend([
                    f"  have {cert} : {name}.Defined env ∧ {name}.eval env = {expr} := by",
                    f"    simp [{name}, Tree.Defined, Tree.eval]",
                ])
            else:
                left = node.children[0]
                simp_facts = [f"cert_{c}.1" for c in node.children]
                simp_facts += [f"cert_{c}.2" for c in node.children]
                simp_facts += nonzero_facts
                if self.domain == "off_cut":
                    simp_facts += [f"(hdomain {j}).1" for j in range(3)]
                rhs_expr = (Expr("one") if node.kind == "exp"
                            else self.nodes[node.children[1]].expression)
                nz_fact = self.nonzero_fact(rhs_expr)
                nz = nz_fact or "by simp [Complex.exp_ne_zero, " + ", ".join(simp_facts) + "]"
                self.obligations.append({"condition": f"{rhs_expr.lean()} ≠ 0",
                    "subtree_hex": serialize(Leaf(0) if node.kind == "exp" else
                                             self.nodes[node.children[1]].tree).hex(),
                    "status": "available_fact" if nz_fact else "unresolved",
                    "reason": "EML logarithm argument must be nonzero"})
                lines.append(f"  have nonzero_{i} : {rhs_expr.lean()} ≠ 0 := {nz}")
                nonzero_facts.append(f"nonzero_{i}")
                lines.extend([
                    f"  have {cert} : {name}.Defined env ∧ {name}.eval env = {expr} := by",
                    "    constructor",
                    (f"    · change subtree_{left}.Defined env ∧ True ∧ (1 : ℂ) ≠ 0" if node.kind == "exp" else
                     f"    · change subtree_{left}.Defined env ∧ subtree_{node.children[1]}.Defined env ∧ subtree_{node.children[1]}.eval env ≠ 0"),
                    "      exact ⟨" + f"cert_{left}.1, " +
                    (f"True.intro, nonzero_{i}" if node.kind == "exp" else
                     f"cert_{node.children[1]}.1, by rw [cert_{node.children[1]}.2]; exact nonzero_{i}") + "⟩",
                    (f"    · change eml (subtree_{left}.eval env) 1 = {expr}" if node.kind == "exp" else
                     f"    · change eml (subtree_{left}.eval env) (subtree_{node.children[1]}.eval env) = {expr}"),
                    "      rw [" + ", ".join(f"cert_{c}.2" for c in node.children) + "]",
                    "      all_goals simp [eml]",
                ])
        return "\n".join(lines), nonzero_facts
