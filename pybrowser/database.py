import sqlite3
import sys
from pathlib import Path

# Keep the database beside the executable in a packaged build; in source mode,
# keep it in the project root. The database is created automatically if absent.
if getattr(sys, "frozen", False):
    DB_PATH = Path(sys.executable).resolve().parent / "pybrowser.sqlite3"
else:
    DB_PATH = Path(__file__).resolve().parent.parent / "pybrowser.sqlite3"


class BrowserDatabase:
    def __init__(self):
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT, url TEXT NOT NULL, visited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        self.conn.execute("""CREATE TABLE IF NOT EXISTS bookmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT, url TEXT NOT NULL UNIQUE,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        self.conn.commit()

    def add_history(self, title, url):
        if url.startswith(("http://", "https://")):
            self.conn.execute("INSERT INTO history(title,url) VALUES(?,?)", (title, url))
            self.conn.commit()

    def add_bookmark(self, title, url):
        cursor = self.conn.execute(
            "INSERT OR IGNORE INTO bookmarks(title,url) VALUES(?,?)", (title, url)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_bookmark(self, url):
        cursor = self.conn.execute("DELETE FROM bookmarks WHERE url = ?", (url,))
        self.conn.commit()
        return cursor.rowcount > 0

    def history(self, limit=300):
        return self.conn.execute(
            "SELECT title,url,visited_at FROM history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()

    def bookmarks(self):
        return self.conn.execute(
            "SELECT title,url FROM bookmarks ORDER BY id DESC"
        ).fetchall()

    def close(self):
        self.conn.close()
