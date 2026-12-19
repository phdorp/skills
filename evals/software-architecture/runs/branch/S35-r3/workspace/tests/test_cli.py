import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tally.cli import count_words, format_counts, limit_counts, main


class CountWords(unittest.TestCase):
    def test_counts_case_insensitively(self):
        self.assertEqual(count_words("The cat and the hat"),
                         {"the": 2, "cat": 1, "and": 1, "hat": 1})

    def test_ranks_by_count_then_alphabetically(self):
        self.assertEqual(format_counts({"b": 1, "a": 1, "c": 3}), ["c 3", "a 1", "b 1"])


class LimitCounts(unittest.TestCase):
    def test_keeps_the_first_n_lines(self):
        self.assertEqual(limit_counts(["c 3", "a 1", "b 1"], 2), ["c 3", "a 1"])

    def test_none_keeps_every_line(self):
        self.assertEqual(limit_counts(["c 3", "a 1"], None), ["c 3", "a 1"])


class Main(unittest.TestCase):
    def test_prints_every_word(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("b a b")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main([str(path)]), 0)
        self.assertEqual(out.getvalue(), "b 2\na 1\n")

    def test_top_limits_the_output(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("b a b")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["--top", "1", str(path)]), 0)
        self.assertEqual(out.getvalue(), "b 2\n")


if __name__ == "__main__":
    unittest.main()
