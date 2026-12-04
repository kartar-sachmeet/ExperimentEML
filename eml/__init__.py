from eml.tree import Node, Leaf, EML, LEAF_SYMBOLS, LEAF_IDS, leaf, var, one, pretty
from eml.numeric import eval_tree


def __getattr__(name):
    # Symbolic and proof tooling does not require the optional neural runtime
    # to be imported merely to construct a tree.
    if name in {"Compose", "LeafTable", "embed_tree"}:
        from eml import compose
        value = getattr(compose, name)
        globals()[name] = value
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "Node",
    "Leaf",
    "EML",
    "LEAF_SYMBOLS",
    "LEAF_IDS",
    "leaf",
    "var",
    "one",
    "pretty",
    "eval_tree",
    "Compose",
    "LeafTable",
    "embed_tree",
]
