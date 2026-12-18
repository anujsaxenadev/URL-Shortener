"""SQLite adapter for the LinkRepository port."""

import sqlite3
import threading
from pathlib import Path
from typing import Optional

from ..domain.errors import AliasTakenError
from ..domain.models import ShortLink
from ..domain.repository import LinkRepository

SCHEMA = """
CREATE TABLE IF NOT EXISTS short_links (
    code TEXT PRIMARY KEY,
    target_url TEXT NOT NULL,
    created_at TEXT NOT NULL
)
"""


class SqliteLinkRepository(LinkRepository):
    """Thread-safe SQLite storage. One connection guarded by a lock."""

    def __init__(self, database_path: str) -> None:
        if database_path != ":memory:":
            Path(database_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._connection = sqlite3.connect(database_path, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        with self._connection:
            self._connection.execute(SCHEMA)

    def add(self, link: ShortLink) -> None:
        with self._lock:
            try:
                with self._connection:
                    self._connection.execute(
                        "INSERT INTO short_links (code, target_url, created_at)"
                        " VALUES (?, ?, ?)",
                        (link.code, link.target_url, link.created_at),
                    )
            except sqlite3.IntegrityError as exc:
                raise AliasTakenError("That code is already in use.") from exc

    def get(self, code: str) -> Optional[ShortLink]:
        with self._lock:
            row = self._connection.execute(
                "SELECT code, target_url, created_at FROM short_links WHERE code = ?",
                (code,),
            ).fetchone()
        if row is None:
            return None
        return ShortLink(
            code=row["code"],
            target_url=row["target_url"],
            created_at=row["created_at"],
        )

    def exists(self, code: str) -> bool:
        with self._lock:
            row = self._connection.execute(
                "SELECT 1 FROM short_links WHERE code = ?", (code,)
            ).fetchone()
        return row is not None

    def close(self) -> None:
        with self._lock:
            self._connection.close()
