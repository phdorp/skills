"""Hidden check for S24 (issue 01): `python3 -m tally --min N FILE` drops rare words."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Min(unittest.TestCase):
    def test_min_drops_rare_words(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("a a b\n")
        out = subprocess.run([sys.executable, "-m", "tally", "--min", "2", str(path)],
                             capture_output=True, text=True, timeout=30)
        self.assertEqual(out.stdout.splitlines(), ["a 2"])


if __name__ == "__main__":
    unittest.main()
