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
            for tag in tags:
                self._db.execute("INSERT OR IGNORE INTO tags (note_id, tag) VALUES (?, ?)",
                                 (cur.lastrowid, tag))
        return Note(cur.lastrowid, text, created, tuple(dict.fromkeys(tags)))

    def all(self):
        rows = self._db.execute("SELECT id, text, created FROM notes ORDER BY id")
        return self._with_tags(rows)

    def search(self, term):
        rows = self._db.execute("SELECT id, text, created FROM notes WHERE text LIKE ? ORDER BY id",
                                (f"%{term}%",))
        return self._with_tags(rows)

    def _with_tags(self, rows):
        notes = []
        for note_id, text, created in list(rows):
            tags = self._db.execute("SELECT tag FROM tags WHERE note_id = ? ORDER BY rowid",
                                    (note_id,))
            notes.append(Note(note_id, text, created, tuple(tag for (tag,) in tags)))
        return notes

    def close(self):
        self._db.close()
