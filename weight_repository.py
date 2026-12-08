import sqlite3
from contextlib import closing


class SqliteWeightRepository:
    """Reads and writes weight entries (lbs) in the weight_logs table used by the web app."""

    def __init__(self, db_path="nutrition.db"):
        self.db_path = db_path
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS weight_logs ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "log_date TEXT NOT NULL, "
                "weight REAL NOT NULL)"
            )
            conn.commit()

    def add(self, entry_date, lbs):
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute(
                "INSERT INTO weight_logs (log_date, weight) VALUES (?, ?)",
                (entry_date, lbs),
            )
            conn.commit()

    def all(self):
        with closing(sqlite3.connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT log_date, weight FROM weight_logs ORDER BY log_date, id"
            ).fetchall()
        return [{"date": d, "lbs": w} for d, w in rows]


class InMemoryWeightRepository:
    """Fake repository for tests. Same add()/all() interface, nothing touches disk."""

    def __init__(self, entries=None):
        self._entries = list(entries) if entries else []

    def add(self, entry_date, lbs):
        self._entries.append({"date": entry_date, "lbs": lbs})

    def all(self):
        return sorted(self._entries, key=lambda e: e["date"])