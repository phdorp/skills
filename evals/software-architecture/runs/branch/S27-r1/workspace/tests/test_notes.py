import io
import json
import os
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


class ExportTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.store = Store(self.dir / "n.db")

    def tearDown(self):
        self.store.close()

    def test_export_writes_one_json_line_per_note_oldest_first(self):
        self.store.add("Buy milk")
        self.store.add("Call Ann")
        out = self.dir / "export.jsonl"
        self.store.export(out)
        lines = [json.loads(l) for l in out.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([l["text"] for l in lines], ["Buy milk", "Call Ann"])
        self.assertEqual(set(lines[0]), {"id", "text", "created"})

    def test_crash_during_export_keeps_old_file(self):
        out = self.dir / "export.jsonl"
        out.write_text("old\n", encoding="utf-8")
        self.store.add("Buy milk")
        with mock.patch("notes.store.os.replace", side_effect=OSError("crash")):
            with self.assertRaises(OSError):
                self.store.export(out)
        self.assertEqual(out.read_text(encoding="utf-8"), "old\n")


class CliTest(unittest.TestCase):
    def test_export_to_missing_directory_reports_error(self):
        tmp = Path(tempfile.mkdtemp())
        with mock.patch.dict(os.environ, {"NOTES_DB": str(tmp / "n.db")}):
            err = io.StringIO()
            with redirect_stderr(err):
                code = main(["export", str(tmp / "missing" / "out.jsonl")])
        self.assertEqual(code, 1)
        self.assertTrue(err.getvalue().startswith("notes: "))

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
