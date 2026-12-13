"""Persistent SQLite registry of canonical EML trees keyed by Gödel integer."""
from __future__ import annotations

import json
import sqlite3
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator

from eml.canonical import canonical_of_cluster, deserialize, serialize
from eml.cluster import EquivalenceClass
from eml.godel import godel_encode
from eml.macros import expand
from eml.signature import Signature
from eml.tree import Node, depth as tree_depth, node_count


SCHEMA_VERSION = 2


@dataclass(frozen=True)
class Token:
    token_id: int
    canonical_tree: Node
    signature: Signature
    name: str | None
    depth: int
    node_count: int
    class_size: int
    source_experiment: str
    created_at: str


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tokens (
    token_id          TEXT    PRIMARY KEY,
    canonical_bytes   BLOB    NOT NULL UNIQUE,
    signature_json    TEXT    NOT NULL,
    name              TEXT,
    depth             INTEGER NOT NULL,
    node_count        INTEGER NOT NULL,
    class_size        INTEGER NOT NULL,
    source_experiment TEXT    NOT NULL,
    created_at        TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_signature ON tokens(signature_json);
CREATE INDEX IF NOT EXISTS idx_name      ON tokens(name) WHERE name IS NOT NULL;

CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY
);
"""


# ---- token_id <-> decimal TEXT ----------------------------------------------
#
# token_id is stored as decimal TEXT (schema v2).  Gadget trees such as
# ``compact.pi_compact_tree()`` have Gödel numbers of 382,421 digits, past
# CPython's default 4,300-digit int<->str limit, so large values are converted
# with the limit lifted for the duration of the call.

_DIGIT_LIMIT_SAFE = 4000
_BITS_SAFE = 13_000          # < 4000 * log2(10) ~ 13,288, so str() is always safe


@contextmanager
def _unlimited_int_digits():
    get = getattr(sys, "get_int_max_str_digits", None)
    if get is None:                       # Python < 3.11: no limit exists
        yield
        return
    old = get()
    sys.set_int_max_str_digits(0)
    try:
        yield
    finally:
        sys.set_int_max_str_digits(old)


def _int_to_dec(n: int) -> str:
    if n.bit_length() <= _BITS_SAFE:
        return str(n)
    with _unlimited_int_digits():
        return str(n)


def _dec_to_int(s: str) -> int:
    if len(s) <= _DIGIT_LIMIT_SAFE:
        return int(s)
    with _unlimited_int_digits():
        return int(s)


def _signature_to_json(sig: Signature) -> str:
    return json.dumps([[r, i] for r, i in sig], separators=(",", ":"))


def _signature_from_json(s: str) -> Signature:
    return tuple((float(r), float(i)) for r, i in json.loads(s))


class Registry:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.conn = sqlite3.connect(self.path)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.executescript(_SCHEMA_SQL)
        cur = self.conn.execute("SELECT version FROM schema_version")
        row = cur.fetchone()
        if row is None:
            self.conn.execute(
                "INSERT INTO schema_version (version) VALUES (?)", (SCHEMA_VERSION,)
            )
            self.conn.commit()
        elif row[0] != SCHEMA_VERSION:
            raise RuntimeError(
                f"registry schema version {row[0]} != expected {SCHEMA_VERSION}"
            )

    # ---- writes -----------------------------------------------------------

    def _insert(
        self,
        cluster: EquivalenceClass,
        name: str | None,
        source_experiment: str,
    ) -> int:
        """INSERT one class (no commit); return its token_id.

        Macro leaves are expanded first, so ``canonical_bytes``, ``depth`` and
        ``node_count`` describe the same pure-EML tree that ``godel_encode``
        numbers.
        """
        canon = canonical_of_cluster([expand(m) for m in cluster.members])
        canon_bytes = serialize(canon)
        token_id = godel_encode(canon)
        sig_json = _signature_to_json(cluster.signature)
        d = tree_depth(canon)
        nc = node_count(canon)
        cs = cluster.size
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")

        self.conn.execute(
            """
            INSERT INTO tokens (
                token_id, canonical_bytes, signature_json, name,
                depth, node_count, class_size, source_experiment, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(token_id) DO NOTHING
            """,
            (_int_to_dec(token_id), canon_bytes, sig_json, name, d, nc, cs,
             source_experiment, ts),
        )
        return token_id

    def mint(
        self,
        cluster: EquivalenceClass,
        name: str | None,
        source_experiment: str,
    ) -> Token:
        token_id = self._insert(cluster, name, source_experiment)
        self.conn.commit()
        return self.get(token_id)

    def mint_many(
        self,
        items: Iterable[tuple[EquivalenceClass, str | None, str]],
    ) -> list[Token]:
        """Mint ``(cluster, name, source_experiment)`` items in one transaction.

        Same per-item semantics as ``mint`` (an existing token_id is kept and
        returned unchanged); all inserts commit together or not at all.
        """
        with self.conn:
            ids = [self._insert(c, name, src) for c, name, src in items]
        return [self.get(t) for t in ids]

    def set_name(self, token_id: int, name: str) -> None:
        self.conn.execute(
            "UPDATE tokens SET name = ? WHERE token_id = ?", (name, _int_to_dec(token_id))
        )
        self.conn.commit()

    # ---- reads ------------------------------------------------------------

    def get(self, token_id: int) -> Token:
        row = self.conn.execute(
            "SELECT * FROM tokens WHERE token_id = ?", (_int_to_dec(token_id),)
        ).fetchone()
        if row is None:
            raise KeyError(f"no token with id {token_id}")
        return self._row_to_token(row)

    def lookup_by_tree(self, tree: Node) -> Token | None:
        """Token whose canonical tree is ``tree`` (macro or expanded form)."""
        canon_bytes = serialize(expand(tree))
        row = self.conn.execute(
            "SELECT * FROM tokens WHERE canonical_bytes = ?", (canon_bytes,)
        ).fetchone()
        return self._row_to_token(row) if row else None

    def lookup_by_signature(self, sig: Signature) -> Token | None:
        sig_json = _signature_to_json(sig)
        row = self.conn.execute(
            "SELECT * FROM tokens WHERE signature_json = ?", (sig_json,)
        ).fetchone()
        return self._row_to_token(row) if row else None

    def lookup_by_name(self, name: str) -> Token | None:
        row = self.conn.execute(
            "SELECT * FROM tokens WHERE name = ?", (name,)
        ).fetchone()
        return self._row_to_token(row) if row else None

    def all_tokens(self) -> Iterator[Token]:
        # token_id is decimal TEXT with no leading zeros: numeric order is
        # (length, text).
        for row in self.conn.execute(
            "SELECT * FROM tokens ORDER BY length(token_id), token_id"
        ):
            yield self._row_to_token(row)

    def stats(self) -> dict:
        n = self.conn.execute("SELECT COUNT(*) FROM tokens").fetchone()[0]
        n_named = self.conn.execute(
            "SELECT COUNT(*) FROM tokens WHERE name IS NOT NULL"
        ).fetchone()[0]
        row = self.conn.execute(
            "SELECT token_id FROM tokens "
            "ORDER BY length(token_id) DESC, token_id DESC LIMIT 1"
        ).fetchone()
        max_id = _dec_to_int(row[0]) if row else None
        depth_dist = dict(
            self.conn.execute(
                "SELECT depth, COUNT(*) FROM tokens GROUP BY depth ORDER BY depth"
            ).fetchall()
        )
        return {
            "total": n,
            "named": n_named,
            "unnamed": n - n_named,
            "max_token_id": max_id,
            "by_depth": depth_dist,
        }

    # ---- lifecycle --------------------------------------------------------

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "Registry":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # ---- internals --------------------------------------------------------

    @staticmethod
    def _row_to_token(row: tuple) -> Token:
        (
            token_id, canon_bytes, sig_json, name,
            d, nc, cs, src, created,
        ) = row
        return Token(
            token_id=_dec_to_int(token_id),
            canonical_tree=deserialize(canon_bytes),
            signature=_signature_from_json(sig_json),
            name=name,
            depth=d,
            node_count=nc,
            class_size=cs,
            source_experiment=src,
            created_at=created,
        )
