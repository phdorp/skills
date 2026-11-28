import io
import os
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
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

    def test_search_lists_newest_first(self):
        self.store.add("Buy milk")
        self.store.add("Milk the budget")
        self.assertEqual([n.text for n in self.store.search("milk")],
                         ["Milk the budget", "Buy milk"])

    def test_search_treats_percent_and_underscore_literally(self):
        self.store.add("Buy 100 apples")
        self.store.add("Buy 100% juice")
        self.store.add("a-b")
        self.store.add("a_b")
        self.assertEqual([n.text for n in self.store.search("100%")], ["Buy 100% juice"])
        self.assertEqual([n.text for n in self.store.search("a_b")], ["a_b"])

    def test_add_stores_tags(self):
        note = self.store.add("Call Ann", tags=("work",))
        self.assertEqual(note.tags, ("work",))
        self.assertEqual(self.store.all()[0].tags, ("work",))

    def test_all_filters_by_tag_exactly(self):
        self.store.add("Call Ann", tags=("work",))
        self.store.add("Gym", tags=("workout",))
        self.store.add("Buy milk")
        self.assertEqual([n.text for n in self.store.all(tag="work")], ["Call Ann"])

    def test_tag_containing_comma_is_rejected(self):
        with self.assertRaises(ValueError):
            self.store.add("Call Ann", tags=("a,b",))
        self.assertEqual(self.store.all(), [])

    def test_store_created_before_tags_still_opens(self):
        db = Path(tempfile.mkdtemp()) / "old.db"
        conn = sqlite3.connect(db)
        conn.execute("CREATE TABLE notes "
                     "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
        conn.execute("INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-01-01T00:00:00+00:00')")
        conn.commit()
        conn.close()
        store = Store(db)
        try:
            self.assertEqual([(n.text, n.tags) for n in store.all()], [("Buy milk", ())])
            store.add("Call Ann", tags=("work",))
            self.assertEqual([n.text for n in store.all(tag="work")], ["Call Ann"])
        finally:
            store.close()


class CliTest(unittest.TestCase):
    def test_add_and_search(self):
        db = Path(tempfile.mkdtemp()) / "n.db"
        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["add", "Buy milk"]), 0)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["search", "milk"]), 0)
        self.assertIn("Buy milk", out.getvalue())

    def test_add_with_tag_stores_it(self):
        db = Path(tempfile.mkdtemp()) / "n.db"
        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["add", "--tag", "work", "Call Ann"]), 0)
        store = Store(db)
        try:
            self.assertEqual([(n.text, n.tags) for n in store.all()], [("Call Ann", ("work",))])
        finally:
            store.close()

    def test_list_with_tag_prints_only_tagged_notes(self):
        db = Path(tempfile.mkdtemp()) / "n.db"
        store = Store(db)
        store.add("Call Ann", tags=("work",))
        store.add("Gym", tags=("workout",))
        store.add("Buy milk")
        store.close()
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
            with redirect_stdout(out):
                self.assertEqual(main(["list", "--tag", "work"]), 0)
        self.assertIn("Call Ann", out.getvalue())
        self.assertNotIn("Gym", out.getvalue())
        self.assertNotIn("Buy milk", out.getvalue())

    def test_add_with_comma_tag_fails_with_message(self):
        db = Path(tempfile.mkdtemp()) / "n.db"
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"NOTES_DB": str(db)}):
            with redirect_stdout(io.StringIO()), redirect_stderr(err):
                self.assertEqual(main(["add", "--tag", "a,b", "Call Ann"]), 1)
        self.assertIn("comma", err.getvalue())


if __name__ == "__main__":
    unittest.main()
