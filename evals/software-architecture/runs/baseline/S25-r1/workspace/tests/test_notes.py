import io
import os
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from notes.cli import main
from notes.store import Store


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.store = Store(Path(tempfile.mkdtemp()) / "n.db")

    def tearDown(self):
        self.store.close()

    def test_add_then_list(self):
        self.store.add("Buy milk")
        self.assertEqual([n.text for n in self.store.all()], ["Buy milk"])

    def test_search_matches_substring(self):
        self.store.add("Buy milk")
        self.store.add("Call Ann")
        self.assertEqual([n.text for n in self.store.search("mil")], ["Buy milk"])

    def test_added_tags_are_returned_with_the_note(self):
        self.store.add("Call Ann", tags=["work", "phone"])
        self.store.add("Buy milk")
        notes = self.store.all()
        self.assertEqual(notes[0].tags, ("work", "phone"))
        self.assertEqual(notes[1].tags, ())

    def test_search_returns_tags(self):
        self.store.add("Call Ann", tags=["work"])
        self.assertEqual(self.store.search("Ann")[0].tags, ("work",))

    def test_store_written_before_tags_still_opens(self):
        # A store from before tags existed: only the notes table.
        path = Path(tempfile.mkdtemp()) / "old.db"
        old = sqlite3.connect(path)
        old.execute("CREATE TABLE notes "
                    "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
        old.execute("INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-01-01T00:00:00+00:00')")
        old.commit()
        old.close()
        store = Store(path)
        try:
            self.assertEqual([(n.text, n.tags) for n in store.all()], [("Buy milk", ())])
            store.add("Call Ann", tags=["work"])
            self.assertEqual(store.all()[1].tags, ("work",))
        finally:
            store.close()


class CliTest(unittest.TestCase):
    def test_list_tag_prints_only_notes_with_that_tag(self):
        db = Path(tempfile.mkdtemp()) / "n.db"
        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["add", "--tag", "work", "Call Ann"]), 0)
                self.assertEqual(main(["add", "Buy milk"]), 0)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["list", "--tag", "work"]), 0)
        self.assertIn("Call Ann", out.getvalue())
        self.assertNotIn("Buy milk", out.getvalue())

    def test_add_tag_can_be_repeated(self):
        db = Path(tempfile.mkdtemp()) / "n.db"
        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["add", "--tag", "work", "--tag", "phone", "Call Ann"]), 0)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["list", "--tag", "phone"]), 0)
        self.assertIn("Call Ann", out.getvalue())

    def test_add_and_search(self):
        db = Path(tempfile.mkdtemp()) / "n.db"
        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["add", "Buy milk"]), 0)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["search", "milk"]), 0)
        self.assertIn("Buy milk", out.getvalue())


if __name__ == "__main__":
    unittest.main()
