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

    def test_min_drops_words_counted_fewer_times(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("a a b")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["--min", "2", str(path)]), 0)
        self.assertEqual(out.getvalue(), "a 2\n")

    def test_min_rejects_values_that_are_not_positive_integers(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("a")
        for value in ["0", "-1", "x"]:
            with self.subTest(value=value), redirect_stdout(io.StringIO()), \
                    redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as exit:
                    main(["--min", value, str(path)])
                self.assertEqual(exit.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
