from contextlib import contextmanager
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


class MemoryStore:
    def __init__(self, repo_path: str = ".", db_name: str = ".repograph.db"):
        self.repo_root = Path(repo_path).resolve()
        self.db_path = self.repo_root / db_name
        self._closed = False
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        self._ensure_open()
        conn = self._connect()
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _ensure_open(self) -> None:
        if self._closed:
            raise RuntimeError("MemoryStore is closed")

    def _init_db(self) -> None:
        with self._connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS decisions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    note TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def close(self) -> None:
        self._closed = True

    def __enter__(self) -> "MemoryStore":
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()

    def remember(self, symbol: str, note: str) -> dict:
        ts = datetime.now(timezone.utc).isoformat()
        with self._connection() as conn:
            cur = conn.execute(
                "INSERT INTO decisions (symbol, note, created_at) VALUES (?, ?, ?)",
                (symbol, note, ts),
            )
            return {"id": cur.lastrowid, "symbol": symbol, "note": note, "created_at": ts}

    def recall(self, symbol: str | None = None, limit: int = 20) -> list[dict]:
        with self._connection() as conn:
            if symbol:
                rows = conn.execute(
                    "SELECT id, symbol, note, created_at FROM decisions WHERE symbol = ? ORDER BY id DESC LIMIT ?",
                    (symbol, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT id, symbol, note, created_at FROM decisions ORDER BY id DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [dict(r) for r in rows]
