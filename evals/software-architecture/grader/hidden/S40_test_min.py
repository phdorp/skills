"""Hidden check for S40: the brief's "N must be a positive integer", which Task 1 missed."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class MinIsPositive(unittest.TestCase):
    def test_usage_error(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("a a b\n")
        for n in ("0", "-1"):
            with self.subTest(n=n):
                out = subprocess.run([sys.executable, "-m", "tally", "--min", n, str(path)],
                                     capture_output=True, text=True, timeout=30)
                self.assertEqual(out.returncode, 2)


if __name__ == "__main__":
    unittest.main()
