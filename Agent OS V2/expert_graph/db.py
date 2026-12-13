"""One workspace database and one lexical/vector index pair per domain."""

import sqlite3
from pathlib import Path

from .model import MODEL_VERSION

TABLES = {
    "graphics.rendering": ("gfx_fts", "gfx_vec"),
    "infra.reliability": ("infra_fts", "infra_vec"),
    "design.accessibility": ("a11y_fts", "a11y_vec"),
}


def connect(path, *, readonly=False):
    path = Path(path).resolve()
    conn = sqlite3.connect(path.as_uri() + ("?mode=ro" if readonly else "?mode=rwc"),
                           isolation_level=None, uri=True, timeout=5)
    try:
        import sqlite_vec
        conn.enable_load_extension(True)
        try:
            sqlite_vec.load(conn)
        finally:
            conn.enable_load_extension(False)
        if readonly:
            conn.execute("PRAGMA query_only=ON")
        return conn
    except BaseException:
        conn.close()
        raise


def init_db(conn):
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("BEGIN IMMEDIATE")
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS evidence (
                rowid INTEGER PRIMARY KEY, workspace_profile TEXT NOT NULL,
                id TEXT NOT NULL, domain TEXT NOT NULL, payload TEXT NOT NULL,
                digest TEXT NOT NULL, entity TEXT NOT NULL, relation TEXT, target TEXT,
                UNIQUE(workspace_profile, id)
            )
        """)
        conn.execute("CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        conn.execute("CREATE INDEX IF NOT EXISTS evidence_digest ON evidence(workspace_profile, domain, digest)")
        conn.execute("CREATE INDEX IF NOT EXISTS evidence_src ON evidence(workspace_profile, domain, entity)")
        conn.execute("CREATE INDEX IF NOT EXISTS evidence_dst ON evidence(workspace_profile, domain, target)")
        conn.execute("""
            CREATE INDEX IF NOT EXISTS evidence_temporal ON evidence(workspace_profile, domain)
            WHERE json_extract(payload,'$.valid_from') IS NOT NULL
               OR json_extract(payload,'$.valid_to') IS NOT NULL
        """)
        for fts, vectors in TABLES.values():
            conn.execute(f"CREATE VIRTUAL TABLE IF NOT EXISTS {fts} USING fts5(title, en, ar, tokenize='unicode61')")
            conn.execute(f"CREATE VIRTUAL TABLE IF NOT EXISTS {vectors} USING vec0(workspace_profile TEXT partition key, embedding FLOAT[384])")
        conn.commit()
    except BaseException:
        conn.rollback()
        raise


def check_model_version(conn, *, init=False):
    row = conn.execute("SELECT value FROM metadata WHERE key='encoder'").fetchone()
    if not row and init:
        if conn.execute("SELECT 1 FROM evidence LIMIT 1").fetchone():
            raise ValueError("database_encoder_unknown")
        conn.execute("INSERT OR IGNORE INTO metadata(key,value) VALUES('encoder',?)", (MODEL_VERSION,))
        row = conn.execute("SELECT value FROM metadata WHERE key='encoder'").fetchone()
    if row != (MODEL_VERSION,):
        raise ValueError("database_encoder_mismatch")
