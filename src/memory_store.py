import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class MemoryStore:
    def __init__(self, repo_path: str = ".", db_name: str = ".repograph.db"):
        self.repo_root = Path(repo_path).resolve()
        self.db_path = self.repo_root / db_name
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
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

    def remember(self, symbol: str, note: str) -> dict:
        ts = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO decisions (symbol, note, created_at) VALUES (?, ?, ?)",
                (symbol, note, ts),
            )
            return {"id": cur.lastrowid, "symbol": symbol, "note": note, "created_at": ts}

    def recall(self, symbol: str | None = None, limit: int = 20) -> list[dict]:
        with self._connect() as conn:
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
