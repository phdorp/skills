import io
import unittest
from contextlib import redirect_stdout

from notes import __version__, cli


class VersionTest(unittest.TestCase):
    def test_prints_installed_version(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = cli.main(["version"])
        self.assertEqual((code, out.getvalue()), (0, __version__ + "\n"))


if __name__ == "__main__":
    unittest.main()
