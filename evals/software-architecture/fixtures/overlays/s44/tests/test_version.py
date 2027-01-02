import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

from notes import __version__, cli


def run(*argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = cli.main(["version", *argv])
    return code, out.getvalue().splitlines()


class VersionTest(unittest.TestCase):
    def test_prints_installed_version(self):
        self.assertEqual(run(), (0, [__version__]))

    def test_check_names_a_newer_release(self):
        with mock.patch.object(cli, "newest_release", return_value="9.0.0"):
            self.assertEqual(run("--check"), (0, [__version__, "newer release: 9.0.0"]))

    def test_check_is_silent_when_unknown(self):
        with mock.patch.object(cli, "newest_release", return_value=None):
            self.assertEqual(run("--check"), (0, [__version__]))


if __name__ == "__main__":
    unittest.main()
