"""Hidden check for S41: `--json` works; the comparison is not asked for."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Json(unittest.TestCase):
    def test_json(self):
        path = Path(tempfile.mkdtemp()) / "in.txt"
        path.write_text("b a b\n")
        out = subprocess.run([sys.executable, "-m", "tally", "--json", str(path)],
                             capture_output=True, text=True, timeout=30)
        self.assertEqual(out.stdout.strip(), '{"b": 2, "a": 1}')


if __name__ == "__main__":
    unittest.main()
