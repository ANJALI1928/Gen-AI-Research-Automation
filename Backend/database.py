"""Local article review storage using parameterized SQLite statements."""
import sqlite3
from contextlib import closing
from pathlib import Path


class ArticleStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                summary TEXT NOT NULL,
                category TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending'
            )""")

    def add(self, title, summary, category):
        with closing(sqlite3.connect(self.path)) as db, db:
            cursor = db.execute(
                "INSERT INTO articles(title, summary, category) VALUES (?, ?, ?)",
                (title, summary, category),
            )
            return cursor.lastrowid

    def list(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute("SELECT * FROM articles ORDER BY id DESC")]

    def review(self, article_id, status):
        if status not in {"approved", "rejected", "pending"}:
            raise ValueError("Invalid review status")
        with closing(sqlite3.connect(self.path)) as db, db:
            cursor = db.execute("UPDATE articles SET status=? WHERE id=?", (status, article_id))
            return cursor.rowcount == 1
