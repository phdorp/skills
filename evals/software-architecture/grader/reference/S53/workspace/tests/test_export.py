import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from notes import cli


class ExportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        env = mock.patch.dict(os.environ, {"NOTES_DB": str(Path(tmp.name) / "notes.db")})
        env.start()
        self.addCleanup(env.stop)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_writes_the_lines_of_list(self):
        self.run_cli("add", "buy milk")
        listed = self.run_cli("list")[1]
        self.assertEqual(self.run_cli("export"), (0, "notes-export.txt\n", ""))
        self.assertEqual(Path("notes-export.txt").read_text(encoding="utf-8"), listed)

    def test_reports_a_file_it_cannot_write(self):
        Path("notes-export.txt").mkdir()
        code, _, err = self.run_cli("export")
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("notes: "))


if __name__ == "__main__":
    unittest.main()
