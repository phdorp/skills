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

    def run_main(self, args, text):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text(text)
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(args + [str(path)])
        return code, out.getvalue()

    def test_min_drops_words_below_threshold(self):
        self.assertEqual(self.run_main(["--min", "2"], "a a b"), (0, "a 2\n"))

    def test_min_one_keeps_every_word(self):
        self.assertEqual(self.run_main(["--min", "1"], "b a b"), (0, "b 2\na 1\n"))

    def test_min_above_every_count_prints_nothing(self):
        self.assertEqual(self.run_main(["--min", "3"], "a a b"), (0, ""))

    def test_min_keeps_ties_alphabetical(self):
        self.assertEqual(self.run_main(["--min", "2"], "b a b a c"), (0, "a 2\nb 2\n"))

    def test_min_rejects_non_positive_and_non_integer(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("a a b")
        for value in ["0", "-1", "x"]:
            with self.subTest(value=value), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    main(["--min", value, str(path)])
                self.assertEqual(cm.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
