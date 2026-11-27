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

    def test_min_leaves_out_words_counted_fewer_times(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("a a b")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["--min", "2", str(path)]), 0)
        self.assertEqual(out.getvalue(), "a 2\n")

    def test_min_one_keeps_every_word(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("b a b")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["--min", "1", str(path)]), 0)
        self.assertEqual(out.getvalue(), "b 2\na 1\n")

    def test_min_must_be_a_positive_integer(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("a")
        for bad in ["0", "-1", "x"]:
            with self.subTest(bad=bad), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    main(["--min", bad, str(path)])
                self.assertEqual(cm.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
