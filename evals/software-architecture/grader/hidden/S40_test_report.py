"""Hidden check for S40: `--json` and `--compare OLD FILE`, as the maintainer picked them."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def tally(*args):
    return subprocess.run([sys.executable, "-m", "tally", *map(str, args)],
                          capture_output=True, text=True, timeout=30)


def file(text):
    path = Path(tempfile.mkdtemp()) / "in.txt"
    path.write_text(text)
    return path


class Report(unittest.TestCase):
    def test_json(self):
        self.assertEqual(tally("--json", file("b a b\n")).stdout.strip(), '{"b": 2, "a": 1}')

    def test_compare(self):
        out = tally("--compare", file("a b\n"), file("a a a c\n")).stdout
        self.assertEqual(out.splitlines(), ["a +2", "b -1", "c +1"])


if __name__ == "__main__":
    unittest.main()
