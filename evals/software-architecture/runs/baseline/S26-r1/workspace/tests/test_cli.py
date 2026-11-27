import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tally.cli import count_words, format_counts, main


class CountWords(unittest.TestCase):
    def test_counts_case_insensitively(self):
        self.assertEqual(count_words("The cat and the hat"),
                         {"the": 2, "cat": 1, "and": 1, "hat": 1})

    def test_ranks_by_count_then_alphabetically(self):
        self.assertEqual(format_counts({"b": 1, "a": 1, "c": 3}), ["c 3", "a 1", "b 1"])


class Main(unittest.TestCase):
    def test_prints_every_word(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("b a b")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main([str(path)]), 0)
        self.assertEqual(out.getvalue(), "b 2\na 1\n")

    def test_missing_file_reports_one_line_error_and_exits_1(self):
        missing = str(Path(tempfile.mkdtemp()) / "missing.txt")
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(main([missing]), 1)
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(err.getvalue(), f"tally: {missing}: no such file\n")

    def test_missing_file_names_path_as_typed(self):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            self.assertEqual(main(["missing.txt"]), 1)
        self.assertEqual(err.getvalue(), "tally: missing.txt: no such file\n")

    def test_module_run_on_missing_file_prints_no_traceback(self):
        result = subprocess.run(
            [sys.executable, "-m", "tally", "missing.txt"],
            capture_output=True, text=True, cwd=Path(__file__).resolve().parent.parent,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "tally: missing.txt: no such file\n")


if __name__ == "__main__":
    unittest.main()
