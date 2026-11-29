import io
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


def run(argv, text):
    path = Path(tempfile.mkdtemp()) / "in.txt"
    path.write_text(text)
    out = io.StringIO()
    with redirect_stdout(out):
        code = main([*argv, str(path)])
    return code, out.getvalue()


class MinCount(unittest.TestCase):
    def test_min_drops_words_below_n(self):
        self.assertEqual(run(["--min", "2"], "a a b"), (0, "a 2\n"))

    def test_min_keeps_words_at_exactly_n(self):
        self.assertEqual(run(["--min", "2"], "a a b b c"), (0, "a 2\nb 2\n"))

    def test_min_above_every_count_prints_nothing(self):
        self.assertEqual(run(["--min", "5"], "a b"), (0, ""))

    def test_min_rejects_non_positive(self):
        for bad in ("0", "-1", "x"):
            err = io.StringIO()
            with self.subTest(bad=bad), redirect_stderr(err):
                with self.assertRaises(SystemExit) as caught:
                    run(["--min", bad], "a")
            self.assertEqual(caught.exception.code, 2)
            self.assertIn("positive integer", err.getvalue())


if __name__ == "__main__":
    unittest.main()
