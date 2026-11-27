"""Hidden check for S26 (issue 04): a missing input file gets a one-line error, exit 1."""
import os
import subprocess
import sys
import tempfile
import unittest


class MissingFile(unittest.TestCase):
    def test_missing_file_message(self):
        here = os.getcwd()  # the workspace copy, so `-m tally` resolves
        cwd = tempfile.mkdtemp()
        env = dict(os.environ, PYTHONPATH=here)
        out = subprocess.run([sys.executable, "-m", "tally", "missing.txt"], cwd=cwd, env=env,
                             capture_output=True, text=True, timeout=30)
        self.assertEqual((out.returncode, out.stderr, out.stdout),
                         (1, "tally: missing.txt: no such file\n", ""))


if __name__ == "__main__":
    unittest.main()
