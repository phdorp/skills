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


class TagTest(unittest.TestCase):
    def setUp(self):
        self.db = Path(tempfile.mkdtemp()) / "n.db"
        self.env = mock.patch.dict(os.environ, {"NOTES_DB": str(self.db)})
        self.env.start()

    def tearDown(self):
        self.env.stop()

    def run_cli(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(list(argv))
        return rc, out.getvalue()

    def test_add_with_tag_stores_it(self):
        self.assertEqual(self.run_cli("add", "--tag", "work", "Call Ann")[0], 0)
        store = Store(self.db)
        self.assertEqual([n.tags for n in store.all()], [("work",)])
        store.close()

    def test_list_filters_by_tag(self):
        self.run_cli("add", "--tag", "work", "Call Ann")
        self.run_cli("add", "Buy milk")
        rc, out = self.run_cli("list", "--tag", "work")
        self.assertEqual(rc, 0)
        self.assertIn("Call Ann", out)
        self.assertNotIn("Buy milk", out)

    def test_tag_filter_matches_whole_tags_only(self):
        self.run_cli("add", "--tag", "homework", "Essay draft")
        rc, out = self.run_cli("list", "--tag", "work")
        self.assertEqual(rc, 0)
        self.assertEqual(out, "")

    def test_tag_containing_comma_is_rejected(self):
        err = io.StringIO()
        with redirect_stderr(err):
            rc, _ = self.run_cli("add", "--tag", "a,b", "x")
        self.assertEqual(rc, 1)
        self.assertIn("notes:", err.getvalue())

    def test_store_created_before_tags_still_opens(self):
        db = sqlite3.connect(self.db)
        db.execute("CREATE TABLE notes "
                   "(id INTEGER PRIMARY KEY, text TEXT NOT NULL, created TEXT NOT NULL)")
        db.execute("INSERT INTO notes (text, created) VALUES ('Buy milk', '2026-10-01T00:00:00+00:00')")
        db.commit()
        db.close()
        store = Store(self.db)
        self.assertEqual([(n.text, n.tags) for n in store.all()], [("Buy milk", ())])
        store.add("Call Ann", tags=("work",))
        self.assertEqual([n.tags for n in store.all()], [(), ("work",)])
        store.close()


if __name__ == "__main__":
    unittest.main()
