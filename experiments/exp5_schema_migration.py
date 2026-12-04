"""One-shot migration: registry.db token_id INTEGER -> TEXT, preserving all rows.
Idempotent: if schema_version is already 2, exits without changes.
Git holds the pre-migration db (recoverable) as the backup.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

DB = Path(__file__).parent.parent / "registry.db"

NEW_TOKENS = """
CREATE TABLE tokens_new (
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
"""

COLS = ("token_id, canonical_bytes, signature_json, name, depth, "
        "node_count, class_size, source_experiment, created_at")


def main() -> None:
    conn = sqlite3.connect(DB)
    ver = conn.execute("SELECT version FROM schema_version").fetchone()[0]
    if ver == 2:
        print("registry.db already at schema_version 2; nothing to do.")
        return
    before = conn.execute("SELECT COUNT(*) FROM tokens").fetchone()[0]
    conn.executescript(NEW_TOKENS)
    rows = conn.execute(f"SELECT {COLS} FROM tokens").fetchall()
    conn.executemany(
        "INSERT INTO tokens_new VALUES (?,?,?,?,?,?,?,?,?)",
        [(str(r[0]), *r[1:]) for r in rows],
    )
    conn.execute("DROP TABLE tokens")
    conn.execute("ALTER TABLE tokens_new RENAME TO tokens")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_signature ON tokens(signature_json)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_name ON tokens(name) WHERE name IS NOT NULL")
    conn.execute("UPDATE schema_version SET version = 2")
    conn.commit()
    after = conn.execute("SELECT COUNT(*) FROM tokens").fetchone()[0]
    # verify token_id column is now TEXT
    coltype = next(r[2] for r in conn.execute("PRAGMA table_info(tokens)") if r[1] == "token_id")
    conn.close()
    assert before == after, f"row count changed {before} -> {after}"
    assert coltype.upper() == "TEXT", f"token_id type is {coltype}, expected TEXT"
    print(f"Migrated {after} rows; token_id column now TEXT; schema_version=2.")


if __name__ == "__main__":
    main()
