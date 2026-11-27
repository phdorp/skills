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
        tags = tuple(sorted(set(tags)))
        with self._db:
            cur = self._db.execute("INSERT INTO notes (text, created) VALUES (?, ?)",
                                   (text, created))
            self._db.executemany("INSERT INTO tags (note_id, tag) VALUES (?, ?)",
                                 [(cur.lastrowid, tag) for tag in tags])
        return Note(cur.lastrowid, text, created, tags)

    def all(self, tags=()):
        """Notes that carry every tag in `tags`."""
        by_note = {}
        for note_id, tag in self._db.execute("SELECT note_id, tag FROM tags ORDER BY tag"):
            by_note.setdefault(note_id, []).append(tag)
        wanted = set(tags)
        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
        notes = [Note(id, text, created, tuple(by_note.get(id, ())))
                 for id, text, created in rows]
        return [note for note in notes if wanted <= set(note.tags)]

    def search(self, term):
        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
                                (f"%{term}%",))
        return [Note(*row) for row in rows]

    def close(self):
        self._db.close()
