"""The only module that knows how notes are stored (ADR-0001, ADR-0003)."""
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from notes.model import Note


def default_path():
    return Path(os.environ.get("NOTES_DB", Path.home() / ".notes.db"))


class Store:
    def __init__(self, path):
        self._db = sqlite3.connect(path)
        self._db.execute("CREATE TABLE IF NOT EXISTS notes "
                         "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
        self._db.execute("CREATE TABLE IF NOT EXISTS tags "
                         "(note_id INTEGER NOT NULL REFERENCES notes(id), tag TEXT NOT NULL, "
                         "PRIMARY KEY (note_id, tag))")

    def add(self, text, tags=()):
        created = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._db:
            cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
                                   (text, created))
            tags = tuple(dict.fromkeys(tags))
            self._db.executemany("INSERT INTO tags (note_id, tag) VALUES (?, ?)",
                                 [(cur.lastrowid, t) for t in tags])
        return Note(cur.lastrowid, text, created, tags)

    def all(self, tag=None):
        if tag is None:
            rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
        else:
            rows = self._db.execute("SELECT id, text, created FROM notes WHERE id IN "
                                    "(SELECT note_id FROM tags WHERE tag = ?) ORDER BY id", (tag,))
        return [Note(*row, self._tags(row[0])) for row in rows.fetchall()]

    def _tags(self, note_id):
        rows = self._db.execute("SELECT tag FROM tags WHERE note_id = ? ORDER BY rowid", (note_id,))
        return tuple(tag for (tag,) in rows)

    def search(self, term):
        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
                                (f"%{term}%",))
        return [Note(*row) for row in rows]

    def close(self):
        self._db.close()
