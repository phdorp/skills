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


    def test_add_with_tags_and_filter_list_by_tag(self):
        self.store.add("Call Ann", tags=["work"])
        self.store.add("Buy milk")
        found = self.store.all(tag="work")
        self.assertEqual([n.text for n in found], ["Call Ann"])
        self.assertEqual(found[0].tags, ("work",))
        self.assertEqual(self.store.all()[1].tags, ())

    def test_store_written_before_tags_still_opens(self):
        db = Path(tempfile.mkdtemp()) / "old.db"
        old = sqlite3.connect(db)
        old.execute("CREATE TABLE notes "
                    "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
        old.execute("INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-10-01T00:00:00+00:00')")
        old.commit()
        old.close()
        store = Store(db)
        try:
            self.assertEqual([n.text for n in store.all()], ["Buy milk"])
            self.assertEqual(store.all()[0].tags, ())
        finally:
            store.close()


class CliTest(unittest.TestCase):
    def test_add_with_tag_then_list_by_tag(self):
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
