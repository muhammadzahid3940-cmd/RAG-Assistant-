import json
import sqlite3
from datetime import datetime, timezone

from rag_helper.config import KB_DB


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(KB_DB))
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT,
            query TEXT,
            answer TEXT,
            sources TEXT,
            context TEXT,
            scores TEXT,
            embedding_model TEXT,
            embedding_dims INTEGER,
            vector_db TEXT,
            llm_model TEXT,
            k INTEGER,
            embed_ms REAL,
            retrieve_ms REAL,
            generate_ms REAL,
            total_ms REAL,
            mean_score REAL,
            min_score REAL,
            faithfulness REAL,
            quality_flag TEXT,
            dataset_version TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT,
            event_type TEXT,
            target TEXT,
            details TEXT,
            version TEXT
        )
        """
    )
    conn.commit()
    return conn


def save_query(record: dict) -> int:
    conn = _connect()
    cols = [
        "ts", "query", "answer", "sources", "context", "scores",
        "embedding_model", "embedding_dims", "vector_db", "llm_model", "k",
        "embed_ms", "retrieve_ms", "generate_ms", "total_ms",
        "mean_score", "min_score", "faithfulness", "quality_flag", "dataset_version",
    ]
    cur = conn.execute(
        f"INSERT INTO queries ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})",
        [record.get(c) for c in cols],
    )
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return qid


def get_queries(limit: int = 500) -> list[dict]:
    conn = _connect()
    rows = conn.execute(
        "SELECT * FROM queries ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_query(qid: int) -> int:
    conn = _connect()
    cur = conn.execute("DELETE FROM queries WHERE id = ?", (qid,))
    conn.commit()
    removed = cur.rowcount
    conn.close()
    return removed


def clear_queries() -> int:
    conn = _connect()
    cur = conn.execute("DELETE FROM queries")
    conn.commit()
    removed = cur.rowcount
    conn.close()
    return removed


def add_event(event_type: str, target: str, details: str = "", version: str = "") -> None:
    conn = _connect()
    conn.execute(
        "INSERT INTO events (ts, event_type, target, details, version) VALUES (?, ?, ?, ?, ?)",
        (now_iso(), event_type, target, details, version),
    )
    conn.commit()
    conn.close()


def get_events(limit: int = 300) -> list[dict]:
    conn = _connect()
    rows = conn.execute(
        "SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
