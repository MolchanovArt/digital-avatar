from __future__ import annotations

import json
import sqlite3

from .schemas import FactRecord, MemoryRecord
from .utils import now_iso


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS facts (
    id TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    tags_json TEXT NOT NULL,
    visibility TEXT NOT NULL,
    confidence REAL NOT NULL,
    source TEXT NOT NULL,
    embedding_json TEXT
);

CREATE TABLE IF NOT EXISTS memories (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    content TEXT NOT NULL,
    visibility TEXT NOT NULL,
    confidence REAL NOT NULL,
    importance INTEGER NOT NULL,
    source TEXT NOT NULL,
    created_at TEXT NOT NULL,
    embedding_json TEXT
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class SQLiteStore:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init(self) -> None:
        with self.connect() as conn:
            conn.executescript(SCHEMA_SQL)
            conn.commit()

    def upsert_fact(self, fact: FactRecord, embedding: list[float] | None = None) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO facts (id, text, tags_json, visibility, confidence, source, embedding_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    text=excluded.text,
                    tags_json=excluded.tags_json,
                    visibility=excluded.visibility,
                    confidence=excluded.confidence,
                    source=excluded.source,
                    embedding_json=excluded.embedding_json
                """,
                (
                    fact.id,
                    fact.text,
                    json.dumps(fact.tags, ensure_ascii=False),
                    fact.visibility.value,
                    fact.confidence,
                    fact.source,
                    json.dumps(embedding) if embedding else None,
                ),
            )
            conn.commit()

    def insert_memory(self, memory: MemoryRecord) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO memories
                (id, kind, content, visibility, confidence, importance, source, created_at, embedding_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    memory.id,
                    memory.kind.value,
                    memory.content,
                    memory.visibility.value,
                    memory.confidence,
                    memory.importance,
                    memory.source,
                    memory.created_at,
                    json.dumps(memory.embedding) if memory.embedding else None,
                ),
            )
            conn.commit()

    def add_message(self, session_id: str, role: str, content: str) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO messages (session_id, role, content, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, role, content, now_iso()),
            )
            conn.commit()

    def get_recent_messages(self, session_id: str, limit: int = 10) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT role, content, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        return [dict(row) for row in reversed(rows)]

    def all_facts(self) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM facts").fetchall()
        return [dict(row) for row in rows]

    def all_memories(self) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM memories").fetchall()
        return [dict(row) for row in rows]
